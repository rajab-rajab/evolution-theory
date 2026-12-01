"""Round 5 (predeclared in round4_design.md): sensitivity of physical male
mate search to scent retention 0.25 / 0.5 / 0.75.

Everything else as round 4 treatment C: search on, mate radius 1, detection
threshold 0.01. SAME seeds 16-25 and both climates: this is SENSITIVITY ON
THE EXISTING SEED SET, not independent replication. Retention 0.5 is round 4
C; its saved results are reused only after `check` confirms they reproduce.
With additive deposition, retention changes both how long scent lasts AND
how strong it accumulates - not memory duration alone.

    python experiments/round5_scent_retention.py check     0.5 reproduces round 4 C
    python experiments/round5_scent_retention.py all       0.25 and 0.75, 40 runs
    python experiments/round5_scent_retention.py summary
"""
import concurrent.futures as cf
import csv
import os
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import round4_mate_search as R4  # noqa: E402

OUT = os.path.join(HERE, "results", "round5")
R4_OUT = os.path.join(HERE, "results", "round4")
SETTINGS = {"0.25": 0.25, "0.5": 0.5, "0.75": 0.75}


def settings(ret):
    return dict(mate_radius=1, mate_search=True, scent_retention=ret)


def check():
    ok = True
    for climate, seed in (("stable", 16), ("iceage", 19), ("stable", 24)):
        new = R4.simulate(seed, climate, settings(0.5))
        with open(os.path.join(R4_OUT, f"run_{climate}_{seed}_C.csv")) as f:
            old = next(csv.DictReader(f))
        diffs = [k for k in old if k in new and str(new[k]) != old[k]]
        print(f"retention 0.5 {climate} seed {seed}: "
              + ("identical to round 4 C" if not diffs else f"DIFFERS in {diffs}"))
        ok &= not diffs
    if not ok:
        raise SystemExit("COMPATIBILITY FAILED: rerun retention 0.5 instead of reusing round 4")


def run_one(seed, climate, label):
    r = R4.simulate(int(seed), climate, settings(SETTINGS[label]), out_dir=OUT, tag=f"ret{label}")
    print(f"{climate} seed {seed} retention {label}: predators "
          + (f"died out at {r['pred_extinct_step']}" if r["pred_extinct_step"]
             else f"survived ({r['final_preds']} left)")
          + (f"; prey extinct at {r['prey_extinct_step']}" if r["prey_extinct_step"] else ""))


def run_all():
    jobs = [(s, c, lab) for c in R4.CLIMATES for s in R4.SEEDS for lab in ("0.25", "0.75")]

    def one(j):
        p = subprocess.run([sys.executable, __file__, "run", *map(str, j)],
                           capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError(f"run {j} FAILED:\n{p.stdout}{p.stderr}")
        return p.stdout.strip()

    with cf.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(one, jobs):
            print(line, flush=True)


def load(climate, seed, label):
    path = (os.path.join(R4_OUT, f"run_{climate}_{seed}_C.csv") if label == "0.5"
            else os.path.join(OUT, f"run_{climate}_{seed}_ret{label}.csv"))
    with open(path) as f:
        return next(csv.DictReader(f))


def summary():
    def num(r, k):
        return float(r[k]) if r.get(k) not in ("", None) else 0.0

    def cs(a, b):
        return f"{a:,.0f} ({a / b:.1%})" if b else f"{a:,.0f}"

    for climate in R4.CLIMATES:
        print(f"\n=== {climate.upper()} - seeds 16-25 (sensitivity on the round 4 seed set,"
              " not independent replication); search on, radius 1")
        print("seed | retention 0.25: extinct  peak | 0.5 (=round 4 C): extinct  peak |"
              " 0.75: extinct  peak")
        for seed in R4.SEEDS:
            cells = []
            for lab in SETTINGS:
                r = load(climate, seed, lab)
                ext = r["pred_extinct_step"] or f"survived({r['final_preds']})"
                if r["prey_extinct_step"]:
                    ext = f"PREY {r['prey_extinct_step']}/{ext}"
                cells.append(f"{ext:>22} {r['peak_preds']:>5}")
            print(f"{seed:>4} | " + " | ".join(cells))
        for lab in SETTINGS:
            sel = [load(climate, s, lab) for s in R4.SEEDS]
            surv = sum(int(x["pred_survived"]) for x in sel)
            ext = [int(x["pred_extinct_step"]) for x in sel if x["pred_extinct_step"]]
            prey_gone = sum(1 for x in sel if x["prey_extinct_step"])
            tot = {k: sum(num(x, k) for x in sel) for k in R4.SUM_KEYS}
            ready = tot["female_bred"] + tot["female_no_territory"] + tot["female_no_male"]
            done = tot["cohort_matured"] + tot["cohort_died_juvenile"]
            ss = tot["search_steps"]
            prey = statistics.median(int(x["final_prey"]) for x in sel)
            print(f"  retention {lab}: PRIMARY survived to 3000: {surv}/10; extinct runs only"
                  f" (survivors censored) median step {statistics.median(ext) if ext else '-'}"
                  f" (n={len(ext)}); prey became extinct in {prey_gone}; final prey median {prey}")
            print(f"     ready female-steps {ready:,.0f}: bred {cs(tot['female_bred'], ready)};"
                  f" offspring {tot['offspring_born']:,.0f}, matured of known fate"
                  f" {tot['cohort_matured'] / done:.0%}" if done else "")
            if ss:
                print(f"     search effort: {ss:,.0f} search steps ({ss / tot['predator_steps']:.1%} of"
                      f" predator-steps, = hunting opportunities forgone); no scent found"
                      f" {cs(tot['search_no_scent'], ss)}; mean move {tot['search_distance'] / ss:.2f}")
                print(f"     encounters {cs(tot['search_encounters'], tot['searchers_alive'])} of"
                      f" surviving searchers; matings with a searcher {cs(tot['matings_with_searcher'], tot['female_bred'])}"
                      " (association only)")
        for lab in ("0.25", "0.75"):
            both_s = only_x = only_mid = both_e = x_later = mid_later = tie = 0
            for seed in R4.SEEDS:
                m, x = load(climate, seed, "0.5"), load(climate, seed, lab)
                sm, sx = int(m["pred_survived"]), int(x["pred_survived"])
                if sm and sx:
                    both_s += 1
                elif sx:
                    only_x += 1
                elif sm:
                    only_mid += 1
                else:
                    both_e += 1
                    em, ex = int(m["pred_extinct_step"]), int(x["pred_extinct_step"])
                    x_later += ex > em
                    mid_later += em > ex
                    tie += em == ex
            print(f"  paired {lab} vs 0.5: both survived {both_s}; only {lab} survived {only_x};"
                  f" only 0.5 survived {only_mid}; both died out {both_e}"
                  f" ({lab} later {x_later}, 0.5 later {mid_later}, same {tie})")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        check()
    elif cmd == "run":
        run_one(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "all":
        run_all()
    else:
        summary()
