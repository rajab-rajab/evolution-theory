"""Round 2: record why predators decline (observe-only diagnostics).

    python experiments/round2_diagnose.py <seed> <climate>      one run -> CSV
    python experiments/round2_diagnose.py summary               read all CSVs

Each run writes experiments/results/round2/diag_<climate>_<seed>.csv with one
row per 50 steps (counters summed over the window, populations at its end).
"""
import csv
import glob
import os
import random
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import evolve_nature as E  # noqa: E402

OUT = os.path.join(HERE, "results", "round2")
WINDOW = 50


def run(seed, climate, steps=3000):
    args = types.SimpleNamespace(steps=steps, start=300, mutation=1.0, sexual=True,
                                 sexes=True, compete=False, choosy=0.0, barrier=None,
                                 parasites=True, virulence=0.15, seasons=True,
                                 climate=climate, predators=True, diagnose=WINDOW)
    random.seed(seed)
    w = E.World(args)
    pred_out = None
    for s in range(1, steps + 1):
        w.step(s)
        if s > E.PRED_START and not w.preds and pred_out is None:
            pred_out = s
        if not w.pop:
            break
    os.makedirs(OUT, exist_ok=True)
    rows = w.diag.rows
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != "step", k))
    path = os.path.join(OUT, f"diag_{climate}_{seed}.csv")
    with open(path, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=keys)
        wr.writeheader()
        wr.writerows(rows)
    print(f"{climate} seed {seed}: predators died out at step {pred_out or 'never'} -> {path}")


def phase_stats(rows):
    t = {}
    for r in rows:
        for k, v in r.items():
            if k != "step" and not k.startswith(("pred_", "prey_mean")) and v != "":
                t[k] = t.get(k, 0.0) + float(v)
    return t


def fmt_phase(name, rows):
    t = phase_stats(rows)
    g = t.get
    ps = g("predator_steps", 0) or 1
    hunt = g("hunting_steps", 0) or 1
    att = g("attacks", 0) or 1
    deaths = g("death_ageing", 0) + g("death_starvation", 0)
    female = sum(g(k, 0) for k in ("female_immature", "female_resting", "female_low_energy",
                                   "female_no_territory", "female_no_male", "female_bred")) or 1
    cost = sum(g(k, 0) for k in ("cost_metabolism", "cost_temperature",
                                 "cost_movement", "cost_speed"))
    lines = [f"  {name} ({len(rows) * WINDOW} steps, {g('predator_steps', 0):.0f} predator-steps)"]
    lines.append(f"    deaths: ageing {g('death_ageing', 0):.0f}, starvation "
                 f"{g('death_starvation', 0):.0f} (juvenile {g('death_starvation_juvenile', 0):.0f},"
                 f" adult {g('death_starvation_adult', 0):.0f})"
                 + (f"  -> {g('death_starvation', 0) / deaths:.0%} starved" if deaths else ""))
    lines.append(f"    energy per predator-step: kept from kills {g('energy_gain_kept', 0) / ps:.3f}"
                 f" (offered {g('energy_gain_offered', 0) / ps:.3f}); spent {cost / ps:.3f} ="
                 f" metabolism {g('cost_metabolism', 0) / ps:.3f} + temperature"
                 f" {g('cost_temperature', 0) / ps:.3f} + movement {g('cost_movement', 0) / ps:.3f}"
                 f" + speed {g('cost_speed', 0) / ps:.3f}")
    lines.append(f"    hunting: {g('hunting_steps', 0) / ps:.0%} of steps hunting; prey in patch"
                 f" {g('prey_present', 0) / hunt:.0%} of hunts (all hidden {g('prey_all_hidden', 0) / hunt:.0%});"
                 f" attacks {g('attacks', 0) / hunt:.0%}; kills per attack {g('kills', 0) / att:.0%}"
                 f" (mean chance {g('catch_chance_sum', 0) / att:.0%}, rivals {g('rivals_sum', 0) / att:.2f})")
    lines.append("    females (share of female-steps): "
                 + ", ".join(f"{k[7:]} {g(k, 0) / female:.0%}" for k in (
                     "female_immature", "female_resting", "female_low_energy",
                     "female_no_territory", "female_no_male", "female_bred")))
    lines.append(f"    offspring: attempted {g('offspring_attempted', 0):.0f}, embryo lost"
                 f" {g('offspring_embryo_lost', 0):.0f}, born {g('offspring_born', 0):.0f},"
                 f" reached maturity {g('reached_maturity', 0):.0f}")
    lines.append(f"    invalid mates: prey {g('invalid_prey_mate', 0):.0f} of"
                 f" {g('prey_matings', 0):.0f}, predators {g('invalid_predator_mate', 0):.0f}")
    return "\n".join(lines)


def summary():
    for path in sorted(glob.glob(os.path.join(OUT, "diag_*.csv"))):
        with open(path) as f:
            rows = [r for r in csv.DictReader(f)]
        name = os.path.basename(path)[5:-4]
        live = [r for r in rows if float(r.get("predators") or 0) > 0
                or float(r.get("predator_steps") or 0) > 0]
        if not live:
            print(f"\n=== {name}: no predator data")
            continue
        counts = [int(float(r["predators"])) for r in live]
        peak = counts.index(max(counts))
        traj = " ".join(f"{int(r['step'])}:{int(float(r['predators']))}"
                        f"({int(float(r['pred_adult_f']))}f/{int(float(r['pred_adult_m']))}m/"
                        f"{int(float(r['pred_juvenile']))}j)" for r in live[::2])
        print(f"\n=== {name}: peak {max(counts)} predators at step {live[peak]['step']},"
              f" last predator window ends step {live[-1]['step']}")
        print(f"  predators every 100 steps (adult females/adult males/juveniles): {traj}")
        print(fmt_phase("RISE (arrival to peak)", live[:peak + 1]))
        print(fmt_phase("DECLINE (after peak to extinction)", live[peak + 1:]))


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary()
    else:
        run(int(sys.argv[1]), sys.argv[2])
