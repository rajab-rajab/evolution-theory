"""Round 4 (Proposal 4): physical male mate search. Design: round4_design.md.

    python experiments/round4_mate_search.py control      A/B must reproduce round 3
    python experiments/round4_mate_search.py all          60 runs, seeds 16-25
    python experiments/round4_mate_search.py summary
    python experiments/round4_mate_search.py run <seed> <climate> <A|B|C>

Any accounting gap, invalid mate or failed run stops the experiment.
"""
import concurrent.futures as cf
import csv
import glob
import os
import random
import statistics
import subprocess
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import evolve_nature as E  # noqa: E402

OUT = os.path.join(HERE, "results", "round4")
SEEDS = range(16, 26)
CLIMATES = ("stable", "iceage")
TREATMENTS = {"A": dict(mate_radius=1, mate_search=False),      # baseline
              "B": dict(mate_radius=2, mate_search=False),      # cost-free benchmark
              "C": dict(mate_radius=1, mate_search=True)}       # physical search
STEPS = 3000
SUM_KEYS = ("female_bred", "female_no_territory", "female_no_male", "female_no_male_in_radius",
            "female_no_male_anywhere", "female_low_energy", "offspring_born", "cohort_matured",
            "cohort_died_juvenile", "kills", "hunting_steps", "search_steps", "search_distance",
            "search_energy", "search_no_scent", "searchers_alive", "search_encounters",
            "matings_with_searcher", "death_ageing", "death_starvation",
            "invalid_predator_mate", "invalid_prey_mate", "predator_steps")


def simulate(seed, climate, settings, out_dir=OUT, tag=None):
    args = types.SimpleNamespace(steps=STEPS, start=300, mutation=1.0, sexual=True,
                                 sexes=True, compete=False, choosy=0.0, barrier=None,
                                 parasites=True, virulence=0.15, seasons=True,
                                 climate=climate, predators=True, diagnose=50,
                                 scent_retention=E.SCENT_RETENTION, **settings)
    random.seed(seed)
    w = E.World(args)
    pred_out = prey_out = None
    peak = 0
    for s in range(1, STEPS + 1):
        w.step(s)
        peak = max(peak, len(w.preds))
        if s > E.PRED_START and not w.preds and pred_out is None:
            pred_out = s
        if not w.pop and prey_out is None:
            prey_out = s          # keep running: see what the predators do next
        if not w.pop and not w.preds:
            break                 # nothing left alive
    w.diag.finish(s, w)           # save the last partial window
    totals = {k: 0.0 for k in SUM_KEYS}
    for r in w.diag.rows:
        for k in SUM_KEYS:
            totals[k] += r.get(k, 0)
    unfinished = sum(p.born_step is not None and p.age < E.PRED_MATURE for p in w.preds)
    gap = totals["offspring_born"] - totals["cohort_matured"] - totals["cohort_died_juvenile"] - unfinished
    # ---- hard checks: stop the experiment on any failure
    if gap:
        raise SystemExit(f"ACCOUNTING GAP {gap} ({climate} seed {seed} {settings})")
    if totals["invalid_predator_mate"] or totals["invalid_prey_mate"]:
        raise SystemExit(f"INVALID MATES ({climate} seed {seed} {settings})")
    if not settings.get("mate_search") and totals["search_steps"]:
        raise SystemExit("search happened with search switched off")
    row = {"climate": climate, "seed": seed, **settings,
           "pred_extinct_step": pred_out or "", "pred_survived": int(pred_out is None),
           "prey_extinct_step": prey_out or "", "peak_preds": peak,
           "final_preds": len(w.preds), "final_prey": len(w.pop), "cohort_unfinished": unfinished}
    row.update({k: round(v, 3) for k, v in totals.items()})
    if tag:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, f"run_{climate}_{seed}_{tag}.csv"), "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(row))
            wr.writeheader()
            wr.writerow(row)
        with open(os.path.join(out_dir, f"diag_{climate}_{seed}_{tag}.csv"), "w", newline="") as f:
            keys = sorted({k for r in w.diag.rows for k in r}, key=lambda k: (k != "step", k))
            wr = csv.DictWriter(f, fieldnames=keys)
            wr.writeheader()
            wr.writerows(w.diag.rows)
    return row


def control():
    """With search off, A and B must reproduce the saved round 3 runs exactly."""
    ok = True
    for climate, seed, radius in (("stable", 6, 1), ("stable", 6, 2), ("iceage", 9, 1), ("iceage", 9, 2)):
        new = simulate(seed, climate, dict(mate_radius=radius, mate_search=False))
        with open(os.path.join(HERE, "results", "round3", f"run_{climate}_{seed}_r{radius}.csv")) as f:
            old = next(csv.DictReader(f))
        diffs = [k for k in old if k in new and str(new[k]) != old[k]
                 and not (old[k] in ("", "0", "0.0") and str(new[k]) in ("", "0", "0.0"))]
        print(f"control {climate} seed {seed} radius {radius}: "
              + ("identical to round 3" if not diffs else f"DIFFERS in {diffs}"))
        ok &= not diffs
    if not ok:
        raise SystemExit("CONTROL FAILED")


def run_all():
    jobs = [(s, c, t) for c in CLIMATES for s in SEEDS for t in TREATMENTS]

    def one(j):
        p = subprocess.run([sys.executable, __file__, "run", *map(str, j)],
                           capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"run {j} FAILED:\n{p.stdout}{p.stderr}")
        return p.stdout.strip()

    with cf.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(one, jobs):        # any failure propagates and stops the batch
            print(line, flush=True)


def summary():
    rows = []
    for path in glob.glob(os.path.join(OUT, "run_*.csv")):
        with open(path) as f:
            for r in csv.DictReader(f):
                r["treatment"] = os.path.basename(path)[:-4].split("_")[-1]
                rows.append(r)

    def num(r, k):
        return float(r[k]) if r.get(k) not in ("", None) else 0.0

    def get(climate, seed, t):
        return next(x for x in rows if x["climate"] == climate and int(x["seed"]) == seed
                    and x["treatment"] == t)

    def cs(a, b):
        return f"{a:,.0f} ({a / b:.1%})" if b else f"{a:,.0f}"

    for climate in CLIMATES:
        print(f"\n=== {climate.upper()} - seeds {SEEDS[0]}-{SEEDS[-1]}; A baseline, "
              "B cost-free benchmark (radius 2), C physical male search")
        print("seed |    A: extinct  peak |    B: extinct  peak |    C: extinct  peak")
        for seed in SEEDS:
            cells = []
            for t in TREATMENTS:
                r = get(climate, seed, t)
                ext = r["pred_extinct_step"] or f"survived({r['final_preds']})"
                if r["prey_extinct_step"]:
                    ext = f"PREY {r['prey_extinct_step']}/{ext}"
                cells.append(f"{ext:>14} {r['peak_preds']:>5}")
            print(f"{seed:>4} | " + " | ".join(cells))
        for t in TREATMENTS:
            sel = [x for x in rows if x["climate"] == climate and x["treatment"] == t]
            surv = sum(int(x["pred_survived"]) for x in sel)
            ext = [int(x["pred_extinct_step"]) for x in sel if x["pred_extinct_step"]]
            tot = {k: sum(num(x, k) for x in sel) for k in SUM_KEYS}
            ready = tot["female_bred"] + tot["female_no_territory"] + tot["female_no_male"]
            done = tot["cohort_matured"] + tot["cohort_died_juvenile"]
            unfinished = sum(int(x["cohort_unfinished"]) for x in sel)
            prey = sorted(int(x["final_prey"]) for x in sel)
            prey_gone = [x["seed"] for x in sel if x["prey_extinct_step"]]
            print(f"  {t}: prey went extinct (predators ate them all) in {len(prey_gone)} runs"
                  + (f" (seeds {', '.join(prey_gone)})" if prey_gone else ""))
            print(f"  {t}: PRIMARY survived to {STEPS}: {surv}/10. Extinction step, extinct runs"
                  f" only (survivors censored): median {statistics.median(ext) if ext else '-'}"
                  f" (n={len(ext)}). Final prey median {statistics.median(prey)}")
            print(f"     ready female-steps {ready:,.0f}: bred {cs(tot['female_bred'], ready)},"
                  f" territory {cs(tot['female_no_territory'], ready)}, no male in radius"
                  f" {cs(tot['female_no_male_in_radius'], ready)}, no adult male anywhere"
                  f" {cs(tot['female_no_male_anywhere'], ready)}")
            print(f"     offspring {tot['offspring_born']:,.0f} = matured {tot['cohort_matured']:,.0f}"
                  f" + died young {tot['cohort_died_juvenile']:,.0f} + still juvenile {unfinished};"
                  f" matured of known fate {tot['cohort_matured'] / done:.0%}" if done else "")
            if t == "C":
                ss = tot["search_steps"]
                print(f"     search: {ss:,.0f} search steps = hunting opportunities forgone"
                      f" ({ss / tot['predator_steps']:.1%} of predator-steps; hunting steps"
                      f" {tot['hunting_steps']:,.0f}); mean distance {tot['search_distance'] / ss:.2f};"
                      f" energy {tot['search_energy']:,.1f} ({tot['search_energy'] / ss:.3f} per search);"
                      f" no scent found {cs(tot['search_no_scent'], ss)}" if ss else "     no searches")
                if ss:
                    print(f"     encounters: {cs(tot['search_encounters'], tot['searchers_alive'])}"
                          f" of surviving searchers ended within 1 patch of an adult female;"
                          f" matings with a male who searched that step:"
                          f" {cs(tot['matings_with_searcher'], tot['female_bred'])} of all matings")
        for t in ("C", "B"):
            both_s = only_t = only_a = both_e = t_later = a_later = tie = 0
            for seed in SEEDS:
                a, b = get(climate, seed, "A"), get(climate, seed, t)
                sa, sb = int(a["pred_survived"]), int(b["pred_survived"])
                if sa and sb:
                    both_s += 1
                elif sb:
                    only_t += 1
                elif sa:
                    only_a += 1
                else:
                    both_e += 1
                    ea, eb = int(a["pred_extinct_step"]), int(b["pred_extinct_step"])
                    t_later += eb > ea
                    a_later += ea > eb
                    tie += ea == eb
            print(f"  paired {t} vs A: both survived {both_s}; only {t} survived {only_t};"
                  f" only A survived {only_a}; both died out {both_e}"
                  f" ({t} later {t_later}, A later {a_later}, same {tie})")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        seed, climate, t = int(sys.argv[2]), sys.argv[3], sys.argv[4]
        r = simulate(seed, climate, TREATMENTS[t], tag=t)
        print(f"{climate} seed {seed} {t}: predators "
              + (f"died out at {r['pred_extinct_step']}" if r["pred_extinct_step"]
                 else f"survived ({r['final_preds']} left)"))
    elif cmd == "control":
        control()
    elif cmd == "all":
        run_all()
    else:
        summary()
