"""Round 3 (ChatGPT proposal 3): does restricted mate access cause poor
predator replacement?

Predeclared design: seeds 6-15, climates stable and iceage, predator
mate-search radius 1 (default) vs 2 (a DIAGNOSTIC perturbation, not a
biological estimate). Territory radius and every other rule unchanged.
Mating over the larger radius costs nothing extra (a simplification).

    python experiments/round3_mate_radius.py run <seed> <climate> <radius>
    python experiments/round3_mate_radius.py all          (all 40 runs, parallel)
    python experiments/round3_mate_radius.py summary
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

OUT = os.path.join(HERE, "results", "round3")
SEEDS = range(6, 16)
CLIMATES = ("stable", "iceage")
RADII = (1, 2)
STEPS = 3000
SUM_KEYS = ("female_bred", "female_no_territory", "female_no_male", "female_no_male_in_radius",
            "female_no_male_anywhere", "nearest_male_distance_sum", "female_low_energy",
            "offspring_born", "cohort_matured", "cohort_died_juvenile", "kills",
            "death_ageing", "death_starvation", "invalid_predator_mate", "invalid_prey_mate")


def run(seed, climate, radius):
    args = types.SimpleNamespace(steps=STEPS, start=300, mutation=1.0, sexual=True,
                                 sexes=True, compete=False, choosy=0.0, barrier=None,
                                 parasites=True, virulence=0.15, seasons=True,
                                 climate=climate, predators=True, diagnose=50,
                                 mate_radius=radius)
    random.seed(seed)
    w = E.World(args)
    pred_out = prey_out = None
    peak = 0
    for s in range(1, STEPS + 1):
        w.step(s)
        peak = max(peak, len(w.preds))
        if s > E.PRED_START and not w.preds and pred_out is None:
            pred_out = s
        if not w.pop:
            prey_out = s
            break
    totals = {k: 0.0 for k in SUM_KEYS}
    for r in w.diag.rows:
        for k in SUM_KEYS:
            totals[k] += r.get(k, 0)
    # offspring still juvenile when the run ended: their fate is unknown
    unfinished = sum(p.born_step is not None and p.age < E.PRED_MATURE for p in w.preds)
    gap = totals["offspring_born"] - totals["cohort_matured"] - totals["cohort_died_juvenile"] - unfinished
    if gap:
        print(f"ACCOUNTING ERROR {climate} seed {seed} radius {radius}: "
              f"born != matured + died young + still juvenile (off by {gap:.0f})")
    row = {"climate": climate, "seed": seed, "radius": radius,
           "pred_extinct_step": pred_out or "", "pred_survived": int(pred_out is None),
           "prey_extinct_step": prey_out or "", "peak_preds": peak,
           "final_preds": len(w.preds), "final_prey": len(w.pop),
           "cohort_unfinished": unfinished}
    row.update({k: round(v, 3) for k, v in totals.items()})
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"run_{climate}_{seed}_r{radius}.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(row))
        wr.writeheader()
        wr.writerow(row)
    with open(os.path.join(OUT, f"diag_{climate}_{seed}_r{radius}.csv"), "w", newline="") as f:
        keys = sorted({k for r in w.diag.rows for k in r}, key=lambda k: (k != "step", k))
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(w.diag.rows)
    print(f"{climate} seed {seed} radius {radius}: predators "
          + (f"died out at {pred_out}" if pred_out else f"survived ({len(w.preds)} left)"))


def run_all():
    jobs = [(s, c, r) for c in CLIMATES for s in SEEDS for r in RADII]

    def one(j):
        p = subprocess.run([sys.executable, __file__, "run", *map(str, j)],
                           capture_output=True, text=True)
        return (p.stdout + p.stderr).strip()

    with cf.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(one, jobs):
            print(line, flush=True)


def summary():
    rows = []
    for path in glob.glob(os.path.join(OUT, "run_*.csv")):
        with open(path) as f:
            rows.extend(csv.DictReader(f))

    def num(r, k):
        return float(r[k]) if r[k] not in ("", None) else None

    def share(a, b):
        return f"{a / b:.0%}" if b else "-"

    def count_share(a, b):
        return f"{a:,.0f} ({a / b:.1%})" if b else f"{a:,.0f}"

    for climate in CLIMATES:
        print(f"\n=== {climate.upper()} (seeds {SEEDS[0]}-{SEEDS[-1]}, each seed a replicate)")
        print("seed | radius 1: extinct  peak  bred/ready  matured  |  radius 2: extinct  peak"
              "  bred/ready  matured")
        for seed in SEEDS:
            line = f"{seed:>4} |"
            for radius in RADII:
                r = next(x for x in rows if x["climate"] == climate and int(x["seed"]) == seed
                         and int(x["radius"]) == radius)
                ready = num(r, "female_bred") + num(r, "female_no_territory") + num(r, "female_no_male")
                done = num(r, "cohort_matured") + num(r, "cohort_died_juvenile")
                ext = r["pred_extinct_step"] or f"never({r['final_preds']})"
                line += (f" {ext:>14} {r['peak_preds']:>5}"
                         f" {share(num(r, 'female_bred'), ready):>10}"
                         f" {share(num(r, 'cohort_matured'), done):>8}  |")
            print(line.rstrip("|"))
        for radius in RADII:
            sel = [x for x in rows if x["climate"] == climate and int(x["radius"]) == radius]
            surv = sum(int(x["pred_survived"]) for x in sel)
            ext = [int(x["pred_extinct_step"]) for x in sel if x["pred_extinct_step"]]
            med = statistics.median(ext) if ext else None
            tot = {k: sum(num(x, k) for x in sel) for k in SUM_KEYS}
            ready = tot["female_bred"] + tot["female_no_territory"] + tot["female_no_male"]
            done = tot["cohort_matured"] + tot["cohort_died_juvenile"]
            unfinished = sum(int(x["cohort_unfinished"]) for x in sel)
            gap = tot["offspring_born"] - done - unfinished
            print(f"  radius {radius}: PRIMARY - predators survived to {STEPS} in {surv} of {len(sel)}."
                  f" Median extinction step among the {len(ext)} extinct runs: {med}"
                  f" (survivors are censored at {STEPS} and NOT included)")
            print(f"    ready female-steps {ready:,.0f}: bred {count_share(tot['female_bred'], ready)},"
                  f" blocked by territory {count_share(tot['female_no_territory'], ready)},"
                  f" no male in radius {count_share(tot['female_no_male_in_radius'], ready)},"
                  f" no adult male anywhere {count_share(tot['female_no_male_anywhere'], ready)}")
            print("    (territory is checked FIRST, so territory-blocked females never reach"
                  " the mate check: the shares are not causal weights)")
            nm = tot["female_no_male_in_radius"]
            print(f"    when males were out of range, nearest was {tot['nearest_male_distance_sum'] / nm:.1f}"
                  f" patches away on average" if nm else "    no out-of-range cases")
            print(f"    offspring born {tot['offspring_born']:,.0f} = matured {tot['cohort_matured']:,.0f}"
                  f" + died before maturity {tot['cohort_died_juvenile']:,.0f}"
                  f" + still juvenile at the end {unfinished}"
                  + ("  [identity holds]" if gap == 0 else f"  [ACCOUNTING GAP {gap:,.0f}]")
                  + f"; of those with a known fate {share(tot['cohort_matured'], done)} matured")
            print(f"    invalid mates: predators {tot['invalid_predator_mate']:.0f},"
                  f" prey {tot['invalid_prey_mate']:.0f}")
        # paired comparison, seed by seed
        later = earlier = same = 0
        for seed in SEEDS:
            def t(radius):
                r = next(x for x in rows if x["climate"] == climate and int(x["seed"]) == seed
                         and int(x["radius"]) == radius)
                return int(r["pred_extinct_step"]) if r["pred_extinct_step"] else STEPS + 1
            a, b = t(1), t(2)
            later += b > a
            earlier += b < a
            same += a == b
        print(f"  paired by seed: radius 2 lasted longer in {later}, shorter in {earlier},"
              f" same in {same} (survivors counted as lasting to step {STEPS + 1})")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
    elif sys.argv[1] == "all":
        run_all()
    else:
        summary()
