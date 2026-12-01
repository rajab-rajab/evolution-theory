"""Round 2: does predator breeding or survival change with predator numbers?

Pools all 50-step windows from results/round2/*.csv and groups them by how
many predators were alive at the START of the window (the previous row's
count). Per group it reports per-capita births and deaths and why ready
females did not breed.

    python experiments/round2_density.py
"""
import csv
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BANDS = [(1, 15), (16, 30), (31, 50), (51, 200)]


def f(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", None) else 0.0


groups = {b: {} for b in BANDS}
for path in sorted(glob.glob(os.path.join(HERE, "results", "round2", "diag_*.csv"))):
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    for prev, row in zip(rows, rows[1:]):
        n0 = f(prev, "predators")
        if n0 <= 0:
            continue
        for b in BANDS:
            if b[0] <= n0 <= b[1]:
                g = groups[b]
                for k in ("predator_steps", "offspring_born", "death_ageing", "death_starvation",
                          "female_no_territory", "female_no_male", "female_bred",
                          "female_low_energy", "reached_maturity"):
                    g[k] = g.get(k, 0) + f(row, k)
                g["windows"] = g.get("windows", 0) + 1
                g["adult_f"] = g.get("adult_f", 0) + f(prev, "pred_adult_f")
                g["adult_m"] = g.get("adult_m", 0) + f(prev, "pred_adult_m")

print("predators at   windows  births per   deaths per   net per    ready females that bred /"
      " no territory / no male    adult males per female")
print("window start            100 pred-steps 100 pred-steps 100")
for b in BANDS:
    g = groups[b]
    ps = g.get("predator_steps", 0)
    if not ps:
        continue
    births = 100 * g["offspring_born"] / ps
    deaths = 100 * (g["death_ageing"] + g["death_starvation"]) / ps
    ready = g["female_bred"] + g["female_no_territory"] + g["female_no_male"]
    print(f"{b[0]:>4}-{b[1]:<6}{g['windows']:>10}{births:>12.2f}{deaths:>14.2f}{births - deaths:>+10.2f}"
          f"      {g['female_bred'] / ready:>5.0%} / {g['female_no_territory'] / ready:>5.0%}"
          f" / {g['female_no_male'] / ready:>5.0%}"
          f"          {g['adult_m'] / max(1, g['adult_f']):.2f}")
