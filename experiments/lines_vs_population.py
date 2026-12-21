"""
How long ago do the mother-lines meet, in populations of different size?

Runs evolve_nature.py on maps of different width (--width), so that the
population settles at different sizes, and reads its reports: the number
of females and how many generations back all mother-lines meet (the
simulated "mitochondrial Eve"). Theory for an ideal population says the
lines meet on average about 2 x (number of females) generations back.
Real populations, and this simulation, have an "effective" size smaller
than the head count, because some mothers leave many children and most
leave few, so the constant should come out smaller than 2.

Writes experiments/results/lines_vs_population.csv with the columns
females, generations; give that file to evolve_formula.py to find the rule:

    python experiments/lines_vs_population.py
    python evolve_formula.py --data experiments/results/lines_vs_population.csv
"""
import csv
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "results", "lines_vs_population.csv")
WIDTHS = [5, 10, 20, 40]
SEEDS = [1, 2]
STEPS, REPORT, FROM = 8000, 250, 3000     # read reports from step FROM on
START = 20                                # founders

STEP_RE = re.compile(r"^Step\s+(\d+)\s.*population (\d+)\s+\((\d+) males\)")
# only meeting points in animals born in the run: once the lines meet in a
# founder, the founders still shape the answer, so those reports are skipped
MT_RE = re.compile(r"Mother-lines .*animal born at step \d+ \(\d+ steps, (\d+) generations back")


def one(width, seed):
    cmd = [sys.executable, os.path.join(ROOT, "evolve_nature.py"), "--width", str(width),
           "--seed", str(seed), "--steps", str(STEPS), "--report", str(REPORT),
           "--climate", "stable", "--start", str(START)]
    text = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    rows, step, females = [], None, None
    for line in text.splitlines():
        m = STEP_RE.match(line)
        if m:
            step, females = int(m.group(1)), int(m.group(2)) - int(m.group(3))
            continue
        m = MT_RE.search(line)
        if m and step is not None and step >= FROM:
            rows.append((width, seed, step, females, int(m.group(1))))
    return rows


def main():
    jobs = [(w, s) for w in WIDTHS for s in SEEDS]
    with ThreadPoolExecutor(max_workers=os.cpu_count() or 4) as pool:
        results = list(pool.map(lambda j: one(*j), jobs))
    rows = [r for res in results for r in res]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["females", "generations"])
        for r in rows:
            w.writerow([r[3], r[4]])
    print(f"{'width':>5}{'seed':>5}{'reports':>8}{'females':>9}{'gens back':>10}{'ratio':>7}")
    for (width, seed), res in zip(jobs, results):
        if not res:
            print(f"{width:>5}{seed:>5}{0:>8}   (lines had not met)")
            continue
        fem = sum(r[3] for r in res) / len(res)
        gen = sum(r[4] for r in res) / len(res)
        print(f"{width:>5}{seed:>5}{len(res):>8}{fem:>9.0f}{gen:>10.0f}{gen / fem:>7.2f}")
    print(f"\nWrote {len(rows)} rows to {OUT}")


if __name__ == "__main__":
    main()
