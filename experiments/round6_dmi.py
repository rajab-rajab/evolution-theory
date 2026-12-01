"""Round 6: Dobzhansky-Muller hybrid incompatibility. Design: round6_design.md.

    python experiments/round6_dmi.py checks        mechanism + control checks (must pass)
    python experiments/round6_dmi.py all           10 runs: seeds 1-5, DMI off (D0) / on (D1)
    python experiments/round6_dmi.py summary
"""
import concurrent.futures as cf
import csv
import importlib.util
import json
import math
import os
import random
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("EVOLVE_DIR", os.path.join(HERE, ".."))
sys.path.insert(0, REPO)
import evolve_nature as E  # noqa: E402

OUT = os.path.join(HERE, "results", "round6")
OUT_B = os.path.join(HERE, "results", "round6b")      # precision reassay
PRE_DMI_COMMIT = "19f5aa7"                            # last commit before --dmi existed
BIG_N = 20_000                                        # offspring per cross type (reassay)
STEPS, BARRIER = 9000, (0.05, 0.75)
OPEN = int(BARRIER[1] * STEPS)            # 6750: first step without the sea
ASSAY_STEPS = (OPEN, OPEN + 1500)
SNAP_EVERY = 750
ASSAY_N = 500                             # offspring sampled per cross type
SEEDS = range(1, 6)
CROSSES = (("W", "W"), ("E", "E"), ("W", "E"), ("E", "W"))   # (female side, male side)


def make_args(dmi, steps=STEPS, barrier=BARRIER, predators=False):
    return types.SimpleNamespace(steps=steps, start=300, mutation=1.0, sexual=True, sexes=True,
                                 compete=False, choosy=0.0, barrier=barrier, parasites=True,
                                 virulence=0.15, seasons=True, climate="stable",
                                 predators=predators, dmi=dmi)


def side(c):
    return "W" if c.x < E.W // 2 else "E"


# ------------------------------------------------------------------ measurements
def cross_assay(w, rng):
    """Expected embryo viability of offspring of each cross type (read-only)."""
    gen = w.gen
    adults = {(s, sex): [c for c in w.pop if c.age >= E.MATURE and side(c) == s and c.male == sex]
              for s in "WE" for sex in (False, True)}
    out = {}
    for fs, ms in CROSSES:
        fem, mal = adults[(fs, False)], adults[(ms, True)]
        key = f"{fs}f_x_{ms}m"
        if not fem or not mal:
            out[key] = None                       # unavailable
            continue
        tot = dmi = 0.0
        for _ in range(ASSAY_N):
            f, m = rng.choice(fem), rng.choice(mal)
            h1, h2 = gen.assay_gamete(f.h1, f.h2, rng), gen.assay_gamete(m.h1, m.h2, rng)
            d = E.dmi_factor(h1[0], h2[0], gen.dmi_pairs) if gen.dmi_pairs else 1.0
            tot += gen.fixed_w * gen.viability(h1, h2) * d
            dmi += d
        out[key] = {"total": tot / ASSAY_N, "dmi": dmi / ASSAY_N,
                    "n_female": len(fem), "n_male": len(mal)}
    return out


def snapshot(w, step):
    gen = w.gen
    snap = {"step": step, "barrier": w.barrier_on,
            "lineage": {k: list(v) for k, v in w.lineage.items()}}
    for s in "WE":
        g = [c for c in w.pop if side(c) == s]
        snap[f"n_{s}"] = len(g)
        if gen.dmi_pairs and g:
            freq = []
            for x, y in gen.dmi_pairs:
                for i in (x, y):
                    freq.append(round(sum(c.h1[0][i] + c.h2[0][i] for c in g) / (2 * len(g)), 3))
            snap[f"derived_freq_{s}"] = freq        # X0, Y0, X1, Y1, ...
            snap[f"active_pairs_{s}"] = round(sum(
                sum(1 for x, y in gen.dmi_pairs
                    if (c.h1[0][x] or c.h2[0][x]) and (c.h1[0][y] or c.h2[0][y]))
                for c in g) / len(g), 3)
    if w.barrier_started and w.pop:
        snap["mixed_ancestry"] = round(sum(0.2 < c.anc < 0.8 for c in w.pop) / len(w.pop), 3)
        cells_w = {(c.x, c.y) for c in w.pop if c.anc < 0.5}
        cells_e = {(c.x, c.y) for c in w.pop if c.anc >= 0.5}
        both = cells_w & cells_e
        snap["overlap"] = round(len(both) / max(1, len(cells_w | cells_e)), 3)
    return snap


def simulate(seed, dmi, tag):
    random.seed(seed)
    w = E.World(make_args(dmi))
    rng = random.Random(10_000 + seed)            # assay-only random generator
    record = {"seed": seed, "dmi": dmi, "snaps": [], "assays": {}}
    for s in range(1, STEPS + 1):
        w.step(s)
        if s % SNAP_EVERY == 0 or s in ASSAY_STEPS:
            record["snaps"].append(snapshot(w, s))
        if s in ASSAY_STEPS:
            record["assays"][s] = cross_assay(w, rng)
        if not w.pop:
            record["prey_extinct_step"] = s
            break
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"run_seed{seed}_{tag}.json"), "w") as f:
        json.dump(record, f, indent=1)
    return record


# ------------------------------------------------------------------ checks
def checks():
    ok = True

    def report(name, passed, detail=""):
        nonlocal ok
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'}  {name}  {detail}")

    # mini genome: one pair, loci on different chromosomes (unlinked)
    g = E.Genetics([("dmi", 0, 0.5), ("dmi", 1, 0.5)], [1.0, 1.0], {"dmi": (0.0, None)})
    pair = [(g.slot_of[0], g.slot_of[1])]

    def hap(x, y):
        a = [0, 0]
        a[g.slot_of[0]], a[g.slot_of[1]] = x, y
        return g.haplotype(a)

    f = lambda h1, h2: E.dmi_factor(h1[0], h2[0], pair, 0.5)  # noqa: E731
    report("1 no penalty: ancestral / one derived member only",
           f(hap(0, 0), hap(0, 0)) == 1 and f(hap(1, 0), hap(1, 0)) == 1 and f(hap(0, 1), hap(0, 0)) == 1)
    rng = random.Random(1)
    AAbb, aaBB = (hap(1, 0), hap(1, 0)), (hap(0, 1), hap(0, 1))
    f1 = (g.assay_gamete(*AAbb, rng), g.assay_gamete(*aaBB, rng))
    report("2 AAbb x aaBB -> AaBb F1 factor 0.5", f(*f1) == 0.5, f"(got {f(*f1)})")
    n = 200_000
    inter = sum(f(g.assay_gamete(*f1, rng), g.assay_gamete(*f1, rng)) for _ in range(n)) / n
    back1 = sum(f(g.assay_gamete(*f1, rng), g.assay_gamete(*AAbb, rng)) for _ in range(n)) / n
    back2 = sum(f(g.assay_gamete(*f1, rng), g.assay_gamete(*aaBB, rng)) for _ in range(n)) / n
    se = 0.5 * math.sqrt(0.25 / n) * 2
    report("3 F1 x F1 mean factor 0.71875", abs(inter - 0.71875) < 4 * se, f"(got {inter:.5f})")
    report("3 backcrosses 0.75", abs(back1 - 0.75) < 4 * se and abs(back2 - 0.75) < 4 * se,
           f"(got {back1:.5f}, {back2:.5f})")
    report("4 multiplicative: two active pairs -> 0.25",
           E.dmi_factor((1, 1, 1, 1), (0, 0, 0, 0), [(0, 1), (2, 3)], 0.5) == 0.25)
    # mutation off, using the world genome and the real gamete function
    random.seed(3)
    gw = E.build_genetics(dmi=True)
    anc = gw.haplotype([0] * len(gw.names))
    flips = sum(gw.gamete(anc, anc, 0.0)[0][i] for _ in range(5000) for x, y in gw.dmi_pairs
                for i in (x, y))
    report("4 mutation 0: no DMI allele ever changes", flips == 0)
    flips1 = sum(gw.gamete(anc, anc, 1.0)[0][i] for _ in range(5000) for x, y in gw.dmi_pairs
                 for i in (x, y))
    report("4 mutation 1: about 0.02 flips per gamete (20 loci x 0.001)",
           abs(flips1 / 5000 - 0.02) < 0.01, f"(got {flips1 / 5000:.4f})")
    # linkage between two DMI loci 0.1 Morgans apart
    gl = E.Genetics([("dmi", 0, 0.3), ("dmi", 0, 0.4)], [1.0], {"dmi": (0.0, None)})
    a, b = gl.haplotype([1, 1]), gl.haplotype([0, 0])
    rec = sum(len(set(gl.assay_gamete(a, b, rng)[0])) == 2 for _ in range(n)) / n
    theory = (1 - math.exp(-0.2)) / 2
    report("4 linkage: recombination at 0.1 M matches Haldane",
           abs(rec - theory) < 4 * math.sqrt(theory * (1 - theory) / n),
           f"(got {rec:.4f}, theory {theory:.4f})")
    # existing loci keep their positions
    g0, g1 = E.build_genetics(dmi=False), E.build_genetics(dmi=True)
    old = sorted(zip(g0.names, g0.chrom, g0.pos))
    new = sorted((n_, c, p) for n_, c, p in zip(g1.names, g1.chrom, g1.pos) if n_ != "dmi")
    report("5 existing loci keep their positions with DMI on", old == new)
    # DMI off reproduces the previous implementation (committed code)
    # pinned pre-DMI commit (HEAD would compare the code with itself once committed)
    git = subprocess.run(["git", "show", f"{PRE_DMI_COMMIT}:evolve_nature.py"], capture_output=True,
                         text=True, cwd=os.path.join(HERE, ".."))
    if git.returncode or "class World" not in git.stdout:
        raise SystemExit(f"could not load evolve_nature.py from commit {PRE_DMI_COMMIT}")
    prev = git.stdout
    spec_dir = os.path.join(OUT, "_prev")
    os.makedirs(spec_dir, exist_ok=True)
    with open(os.path.join(spec_dir, "evolve_nature_prev.py"), "w") as fh:
        fh.write(prev)
    spec = importlib.util.spec_from_file_location("prev", os.path.join(spec_dir, "evolve_nature_prev.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)

    def trace(mod, args, steps):
        random.seed(11)
        w = mod.World(args)
        t = []
        for s in range(1, steps + 1):
            w.step(s)
            if s % 100 == 0:
                t.append((len(w.pop), len(w.preds), w.births, w.kills,
                          repr(sum(c.energy for c in w.pop))))
        return t, random.getstate()

    for label, kw in (("barrier, no predators", dict(steps=900, barrier=(0.1, 0.6))),
                      ("predators", dict(steps=700, barrier=None, predators=True))):
        a1 = make_args(False, **kw)
        report(f"5 DMI off = previous code ({label})", trace(E, a1, kw["steps"]) == trace(P, a1, kw["steps"]))
    # cross assays leave RNG and genetic state unchanged
    def run_with(assay):
        random.seed(5)
        w = E.World(make_args(True, steps=900, barrier=(0.1, 0.9)))
        for s in range(1, 901):
            w.step(s)
            if assay and s == 450:
                cross_assay(w, random.Random(99))
        return (len(w.pop), w.births, w.miscarried, len(w.gen.s), repr(sum(c.energy for c in w.pop)),
                random.getstate())
    report("6 cross assay leaves the simulation unchanged", run_with(False) == run_with(True))
    if not ok:
        raise SystemExit("CHECKS FAILED")


# ------------------------------------------------------------------ precision reassay
def big_assay(w, rng, n=BIG_N):
    """Like cross_assay, but keeps per-offspring sums of squares so means AND
    variances are saved, for three quantities on the SAME offspring:
    dmi = DMI factor, harm = harmful-mutation viability only, total = harm x dmi."""
    gen = w.gen
    adults = {(s, sex): [c for c in w.pop if c.age >= E.MATURE and side(c) == s and c.male == sex]
              for s in "WE" for sex in (False, True)}
    out = {}
    for fs, ms in CROSSES:
        fem, mal = adults[(fs, False)], adults[(ms, True)]
        key = f"{fs}f_x_{ms}m"
        if not fem or not mal:
            out[key] = None
            continue
        acc = {q: [0.0, 0.0] for q in ("dmi", "harm", "total")}
        for _ in range(n):
            f, m = rng.choice(fem), rng.choice(mal)
            h1, h2 = gen.assay_gamete(f.h1, f.h2, rng), gen.assay_gamete(m.h1, m.h2, rng)
            d = E.dmi_factor(h1[0], h2[0], gen.dmi_pairs) if gen.dmi_pairs else 1.0
            hv = gen.fixed_w * gen.viability(h1, h2)
            for q, v in (("dmi", d), ("harm", hv), ("total", hv * d)):
                acc[q][0] += v
                acc[q][1] += v * v
        stats = {"n": n, "n_female": len(fem), "n_male": len(mal)}
        for q, (s1, s2) in acc.items():
            mean = s1 / n
            stats[q] = {"mean": mean, "var": max(0.0, (s2 - n * mean * mean) / (n - 1))}
        out[key] = stats
    return out


def save_genomes(w, path):
    """Immutable copy of every adult's genome plus the genetic information
    needed to assay them again without re-running the world."""
    import gzip
    import pickle
    gen = w.gen
    data = {"adults": [(side(c), c.male, c.h1, c.h2) for c in w.pop if c.age >= E.MATURE],
            "s": dict(gen.s), "h": dict(gen.h), "where": dict(gen.where),
            "fixed_w": gen.fixed_w, "dmi_pairs": gen.dmi_pairs, "slices": gen.slices,
            "pos": gen.pos, "chrom_len": gen.chrom_len, "names": gen.names}
    with gzip.open(path, "wb") as f:
        pickle.dump(data, f)


def reassay(seed, tag):
    """Rebuild the world (deterministic), confirm the original 500-offspring
    assays reproduce EXACTLY, then run the 20,000-offspring assay."""
    with open(os.path.join(OUT, f"run_seed{seed}_{tag}.json")) as f:
        saved = json.load(f)
    random.seed(seed)
    w = E.World(make_args(tag == "D1"))
    rng_orig = random.Random(10_000 + seed)      # same assay generator as round 6
    rec = {"seed": seed, "tag": tag, "assays": {}}
    os.makedirs(OUT_B, exist_ok=True)
    for s in range(1, STEPS + 1):
        w.step(s)
        if s in ASSAY_STEPS:
            orig = cross_assay(w, rng_orig)
            if json.loads(json.dumps(orig)) != saved["assays"][str(s)]:
                raise SystemExit(f"seed {seed} {tag} step {s}: original assay NOT reproduced")
            big = big_assay(w, random.Random(1_000_000 * seed + 10 * s + (tag == "D1")))
            rec["assays"][s] = {"original_reproduced": True, "big": big}
            save_genomes(w, os.path.join(OUT_B, f"genomes_seed{seed}_{tag}_step{s}.pkl.gz"))
    with open(os.path.join(OUT_B, f"reassay_seed{seed}_{tag}.json"), "w") as f:
        json.dump(rec, f, indent=1)
    print(f"seed {seed} {tag}: original assays reproduced exactly; 20,000-offspring assay saved")


def contrast(big, q):
    """Cross-side mean minus within-side mean, with SE = 1/2 sqrt(sum var_j/n_j)."""
    if any(big[f"{a}f_x_{b}m"] is None for a, b in CROSSES):
        return None
    g = {k: big[k][q] for k in big}
    n = {k: big[k]["n"] for k in big}
    delta = (g["Wf_x_Em"]["mean"] + g["Ef_x_Wm"]["mean"]
             - g["Wf_x_Wm"]["mean"] - g["Ef_x_Em"]["mean"]) / 2
    se = 0.5 * math.sqrt(sum(g[k]["var"] / n[k] for k in g))
    return delta, se


def reassay_all():
    jobs = [(s, d) for s in SEEDS for d in ("D0", "D1")]

    def one(j):
        p = subprocess.run([sys.executable, __file__, "reassay", str(j[0]), j[1]],
                           capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"reassay {j} FAILED:\n{p.stdout}{p.stderr}")
        return p.stdout.strip()

    with cf.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(one, jobs):
            print(line, flush=True)


def reassay_summary():
    print(f"Precision reassay: {BIG_N:,} offspring per cross type, parents redrawn for each"
          " offspring. Contrast = cross-side mean - within-side mean, in percentage points,"
          " with 95% CI (+/- 1.96 SE). CIs are CONDITIONAL on each simulated population;"
          " the 5 seeds remain the only evolutionary replicates.")
    print("Assay 1 runs after the first barrier-open step (6750); assay 2 at step 8250,"
          " with parents grouped by CURRENT geographic side.")
    for step in ASSAY_STEPS:
        print(f"\n=== step {step}")
        print("seed tag | DMI factor             | harmful-only viability | total viability")
        for seed in SEEDS:
            for tag in ("D0", "D1"):
                with open(os.path.join(OUT_B, f"reassay_seed{seed}_{tag}.json")) as f:
                    r = json.load(f)
                big = r["assays"][str(step)]["big"]
                cells = []
                for q in ("dmi", "harm", "total"):
                    c = contrast(big, q)
                    cells.append("unavailable" if c is None else
                                 f"{100 * c[0]:+6.2f} [{100 * (c[0] - 1.96 * c[1]):+6.2f},"
                                 f"{100 * (c[0] + 1.96 * c[1]):+6.2f}]")
                print(f"{seed:>4} {tag}  | " + " | ".join(cells))


# ------------------------------------------------------------------ batch + summary
def run_all():
    jobs = [(s, d) for s in SEEDS for d in ("D0", "D1")]

    def one(j):
        p = subprocess.run([sys.executable, __file__, "run", str(j[0]), j[1]],
                           capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"run {j} FAILED:\n{p.stdout}{p.stderr}")
        return p.stdout.strip()

    with cf.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(one, jobs):
            print(line, flush=True)


def summary():
    for tag in ("D0", "D1"):
        print(f"\n=== {tag}: DMI {'on' if tag == 'D1' else 'off'}; barrier steps "
              f"{int(BARRIER[0] * STEPS)}-{OPEN}; assays at {ASSAY_STEPS}")
        for seed in SEEDS:
            with open(os.path.join(OUT, f"run_seed{seed}_{tag}.json")) as f:
                r = json.load(f)
            print(f"seed {seed}" + (f"  PREY EXTINCT at {r['prey_extinct_step']}"
                                    if r.get("prey_extinct_step") else ""))
            for step, a in r["assays"].items():
                cells = []
                for fs, ms in CROSSES:
                    v = a[f"{fs}f_x_{ms}m"]
                    cells.append(f"{fs}fx{ms}m " + ("unavailable" if v is None else
                                 f"total {v['total']:.3f} dmi {v['dmi']:.3f}"))
                print(f"   assay step {step}: " + " | ".join(cells))
            open_snap = next((s for s in r["snaps"] if s["step"] == OPEN), None)
            late = next((s for s in r["snaps"] if s["step"] == OPEN + 1500), None)
            for label, s in (("at opening", open_snap), ("+1500", late)):
                if not s:
                    continue
                line = f"   {label}: west {s['n_W']}, east {s['n_E']}"
                if "active_pairs_W" in s:
                    dw, de = s["derived_freq_W"], s["derived_freq_E"]
                    fixed_w = sum(v > 0.9 for v in dw)
                    fixed_e = sum(v > 0.9 for v in de)
                    line += (f"; DMI loci >90% derived: west {fixed_w}, east {fixed_e};"
                             f" active pairs per animal west {s['active_pairs_W']}, east {s['active_pairs_E']}")
                if "mixed_ancestry" in s:
                    line += f"; mixed ancestry {s['mixed_ancestry']:.0%}, cell overlap {s['overlap']:.0%}"
                print(line)
            lin = r["snaps"][-1]["lineage"]
            print(f"   matings after barrier start (pedigree lineage): same {lin['same'][0]:,}"
                  f" (births {lin['same'][1]:,}, miscarried {lin['same'][2]:,}); cross {lin['cross'][0]:,}"
                  f" (births {lin['cross'][1]:,}, miscarried {lin['cross'][2]:,})")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "checks":
        checks()
    elif cmd == "run":
        r = simulate(int(sys.argv[2]), sys.argv[3] == "D1", sys.argv[3])
        s = r["snaps"][-1]
        print(f"seed {sys.argv[2]} {sys.argv[3]}: done; final west {s['n_W']}, east {s['n_E']}"
              + (f"; PREY EXTINCT at {r['prey_extinct_step']}" if r.get("prey_extinct_step") else ""))
    elif cmd == "all":
        run_all()
    elif cmd == "reassay":
        reassay(int(sys.argv[2]), sys.argv[3])
    elif cmd == "reassay_all":
        reassay_all()
    elif cmd == "reassay_summary":
        reassay_summary()
    else:
        summary()
