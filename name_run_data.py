"""
Measure how many generations evolve_name.py needs, for many settings, and
save the averages as a CSV for evolve_formula.py.

Each setting is: name length L, mutation rate mu, population N. For each,
evolve_name.py's own rules are run several times on random target names
(silently) and the average number of generations G is recorded.

A run that has not reached the name after --max generations counts as STUCK.
Settings with any stuck run are left out of the CSV (their average would be
cut short) and listed separately: they test Eigen's error threshold
L_max = ln(3) / mu from evolve_name_formula.py.

Hand-made formulas compared by --compare (fixed before the 30-run data was seen):
    p  = 1 - (1 - mu/26)^N         chance a missing letter appears by mutation
                                   somewhere in one generation
    H0 = (ln L + 0.5772) / p       the original best-case formula
    H1 = H0 * e^(mu*L)             + mutation loss: a child copies all L letters
                                   unchanged with chance about e^(-mu*L)
    H2 = (t_a + (ln(1 + k0) + 0.5772) / p) * e^(mu*L)
         t_a = pi * sqrt(L) / (2 * 0.85)   + assembly: selection and crossover
                                   gather letters already in the population
                                   (OneMax result; 0.85 = selection intensity
                                   of a tournament of 3)
         k0  = L * (25/26)^N       letters missing from the whole starting
                                   population, which only mutation can supply
    H3 = (1.40 * L + ln(1 + k0) / p) * e^(0.45 * mu * L)
         assembly grows in a straight line with L; waiting for mutation only
         when letters are missing (ln(1 + k0) -> 0 when none are); milder
         mutation loss. The two numbers 1.40 and 0.45 were fitted on
         name_runs30.csv (seed 1, mu * L <= 1), so H3 must be judged on
         other data (e.g. --seed 2).
    H4 = (1.19 * k + ln(1 + k0 + 9.1 * L / N) / p) * e^(0.62 * mu * L)
         k = L - (correct letters in the best of the N random starting names),
         so only the letters still wrong need assembling;
         9.1 * L / N = letters lost by chance (drift) while assembling, which
         small populations must wait for mutation to bring back.
         1.19, 0.62 and 9.1 were fitted on name_runs30.csv + name_runs30_s2.csv
         (seeds 1 and 2), so H4 must be judged on other data (e.g. --seed 3).
    H5 = H4 / (1 - (mu * L / m)^10),  m = 2.04 + 0.28 * ln(N / 100)
         the error threshold: a wall at load mu * L = m (1.85 at N 50, 2.04 at
         N 100, 2.23 at N 200); at or past it H5 predicts STUCK. Below the
         threshold (mu * L <= 1) the wall changes H4 by under 0.1%.
         2.04, 0.28 and 10 were fitted on name_near_s4_all.csv (seed 4), so H5
         must be judged on other data (e.g. --seed 5).

Usage:
    python name_run_data.py                       # the full grid -> name_runs.csv
    python name_run_data.py --compare name_runs30.csv --max-load 1
    python name_run_data.py --mutations 0.05,0.1 --loads 1.2,1.6,2.0 --runs 10
                                                  # near the threshold
Each grid also writes <out>_all.csv with every setting and its stuck runs.
    python name_run_data.py --threshold           # error-threshold test only
    python name_run_data.py --runs 10 --seed 1 --out name_runs.csv
"""
import argparse
import csv
import math
import random
import time

import evolve_name

LENGTHS = [4, 8, 12, 16, 20]
MUTATIONS = [0.01, 0.02, 0.05, 0.1]
POPULATIONS = [50, 100, 200]


def one_run(letters, mu, pop, max_gen):
    """One silent run with evolve_name.py's rules; generations, or None if stuck."""
    target = "".join(random.choice(evolve_name.ALPHABET) for _ in range(letters))
    population = [evolve_name.random_dna(target) for _ in range(pop)]
    for generation in range(max_gen + 1):
        if max(evolve_name.fitness(d, target) for d in population) == letters:
            return generation
        population = [evolve_name.mutate(evolve_name.crossover(
            evolve_name.pick_parent(population, target),
            evolve_name.pick_parent(population, target)), mu)
            for _ in range(pop)]
    return None


def measure(letters, mu, pop, runs, max_gen):
    results = [one_run(letters, mu, pop, max_gen) for _ in range(runs)]
    done = [g for g in results if g is not None]
    return done, runs - len(done)


def settings(args):
    """(L, mu, N) for the grid. --loads gives L = load / mu for each mu, to put
    names at a chosen distance from the error threshold."""
    mutations = args.mutations or MUTATIONS
    pops = args.populations or POPULATIONS
    for mu in mutations:
        lengths = ([round(x / mu) for x in args.loads] if args.loads
                   else args.lengths or LENGTHS)
        for pop in pops:
            for letters in lengths:
                yield letters, mu, pop


def grid(args):
    rows, stuck_rows, every = [], [], []
    print(f"{'L':>3} {'mu':>5} {'N':>4}  {'mean G':>7}  {'+/- SE':>6}  stuck  (L_max = ln3/mu)")
    for letters, mu, pop in settings(args):
        done, stuck = measure(letters, mu, pop, args.runs, args.max)
        limit = math.log(3) / mu
        mean = sum(done) / len(done) if done else float("nan")
        se = (math.sqrt(sum((g - mean) ** 2 for g in done) / (len(done) - 1))
              / math.sqrt(len(done))) if len(done) > 1 else float("nan")
        print(f"{letters:3d} {mu:5.2f} {pop:4d}  {mean:7.1f}  {se:6.1f}  "
              f"{stuck:2d}/{args.runs}  ({limit:.0f})", flush=True)
        every.append({"L": letters, "mu": mu, "N": pop, "runs": args.runs,
                      "stuck": stuck, "G_finished": round(mean, 2) if done else ""})
        if stuck:
            stuck_rows.append((letters, mu, pop, stuck, limit))
        else:
            rows.append({"L": letters, "mu": mu, "N": pop, "G": mean})
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["L", "mu", "N", "G"])
        writer.writeheader()
        writer.writerows(rows)
    # every setting, stuck ones included (not for evolve_formula.py)
    with open(args.out.replace(".csv", "_all.csv"), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["L", "mu", "N", "runs", "stuck", "G_finished"])
        writer.writeheader()
        writer.writerows(every)
    print(f"\n{len(rows)} settings saved to {args.out}; "
          f"{len(stuck_rows)} left out because some runs were stuck:")
    for letters, mu, pop, stuck, limit in stuck_rows:
        side = "above" if letters > limit else "below"
        print(f"  L={letters} mu={mu} N={pop}: {stuck}/{args.runs} stuck "
              f"(L is {side} L_max = {limit:.0f})")


def threshold(args):
    """Names around L_max = ln(3)/0.05 = 22 letters at 5% mutation, N = 100."""
    mu, pop = 0.05, 100
    print(f"Error threshold test: mutation {mu:.0%}, population {pop}, "
          f"{args.runs} runs each, stuck = not reached in {args.max} generations.")
    print(f"Formula: L_max = ln(3) / {mu} = {math.log(3) / mu:.1f} letters\n")
    print(f"{'L':>3}  {'reached':>7}  {'mean G of reached':>17}")
    for letters in [16, 18, 20, 22, 24, 26, 28, 32]:
        done, stuck = measure(letters, mu, pop, args.runs, args.max)
        mean = f"{sum(done) / len(done):.0f}" if done else "-"
        print(f"{letters:3d}  {len(done):3d}/{args.runs:<3d}  {mean:>17}", flush=True)


def best_start(L, n):
    """Expected correct letters in the best of n random names of L letters."""
    q, cdf, total = 1 / 26, 0.0, 0.0
    for j in range(1, int(L) + 1):
        cdf += math.comb(int(L), j - 1) * q ** (j - 1) * (1 - q) ** (L - j + 1)
        total += 1 - cdf ** n
    return total


def hand_formulas(L, mu, n):
    p = 1 - (1 - mu / 26) ** n
    h0 = (math.log(L) + 0.5772) / p
    loss = math.exp(mu * L)
    t_a = math.pi * math.sqrt(L) / (2 * 0.85)
    k0 = L * (25 / 26) ** n
    out = {"H0": h0, "H1": h0 * loss,
            "H2": (t_a + (math.log(1 + k0) + 0.5772) / p) * loss,
            "H3": (1.40 * L + math.log(1 + k0) / p) * math.exp(0.45 * mu * L),
            "H4": (1.19 * (L - best_start(L, int(n)))
                   + math.log(1 + k0 + 9.1 * L / n) / p) * math.exp(0.62 * mu * L)}
    m = 2.04 + 0.28 * math.log(n / 100)
    x = mu * L / m
    out["H5"] = out["H4"] / (1 - x ** 10) if x < 1 else math.inf
    return out


def compare(args):
    """Error of each hand formula on log G (so a miss by 2x counts the same
    at 5 or at 500 generations)."""
    with open(args.compare, newline="", encoding="utf-8") as f:
        rows = [{k: float(v) if v != "" else None for k, v in r.items()}
                for r in csv.DictReader(f)]
    if "stuck" in rows[0]:              # an _all.csv file: also judge STUCK
        return compare_all(rows, args)
    if args.max_load:
        rows = [r for r in rows if r["mu"] * r["L"] <= args.max_load + 1e-9]
    logs = [math.log(r["G"]) for r in rows]
    mean = sum(logs) / len(logs)
    spread = math.sqrt(sum((v - mean) ** 2 for v in logs) / len(logs))
    print(f"{len(rows)} settings from {args.compare}"
          + (f" with mu * L <= {args.max_load}" if args.max_load else "") + ".")
    print("Error on log G = root-mean-square of ln(predicted / actual) / spread "
          "of ln G (0 perfect, 1 = no better than the average).\n")
    for name in ("H0", "H1", "H2", "H3", "H4", "H5"):
        misses = [math.log(hand_formulas(r["L"], r["mu"], r["N"])[name] / r["G"])
                  for r in rows]
        rmse = math.sqrt(sum(m * m for m in misses) / len(misses))
        ratios = sorted(math.exp(-m) for m in misses)
        print(f"  {name}: error {rmse / spread:.3f}   actual / predicted from "
              f"{ratios[0]:.2f} to {ratios[-1]:.2f}, median "
              f"{ratios[len(ratios) // 2]:.2f}")


def compare_all(rows, args):
    """For an _all.csv grid: log-G error on settings where every run finished,
    and how often each formula is right about which settings get STUCK
    (half or more of the runs not finished in --max generations)."""
    fin = [r for r in rows if r["stuck"] == 0]
    logs = [math.log(r["G_finished"]) for r in fin]
    mean = sum(logs) / len(logs)
    spread = math.sqrt(sum((v - mean) ** 2 for v in logs) / len(logs))
    print(f"{len(rows)} settings from {args.compare}; {len(fin)} with every run "
          f"finished, {sum(r['stuck'] * 2 >= r['runs'] for r in rows)} stuck "
          f"(half or more of the runs).\n")
    for name in ("H4", "H5"):
        preds = {id(r): hand_formulas(r["L"], r["mu"], r["N"])[name] for r in rows}
        # a STUCK prediction counts as --max generations, the program's own limit
        misses = [math.log(min(preds[id(r)], args.max) / r["G_finished"]) for r in fin]
        rmse = math.sqrt(sum(m * m for m in misses) / len(misses))
        right = sum((preds[id(r)] > args.max) == (r["stuck"] * 2 >= r["runs"])
                    for r in rows)
        print(f"  {name}: error on log G {rmse / spread:.3f}   right about STUCK "
              f"in {right} of {len(rows)} settings")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--max", type=int, default=2000,
                        help="generations before a run counts as stuck")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", default="name_runs.csv")
    parser.add_argument("--threshold", action="store_true")
    lists = lambda t: (lambda s: [t(x) for x in s.split(",")])
    parser.add_argument("--mutations", type=lists(float), help="e.g. 0.05,0.1")
    parser.add_argument("--populations", type=lists(int), help="e.g. 50,100,200")
    parser.add_argument("--lengths", type=lists(int), help="e.g. 4,8,12")
    parser.add_argument("--loads", type=lists(float),
                        help="mu * L values; L = load / mu (near the threshold)")
    parser.add_argument("--compare", metavar="CSV",
                        help="compare the hand-made formulas with saved data")
    parser.add_argument("--max-load", type=float,
                        help="with --compare: keep only settings with mu * L "
                             "at most this (below the error threshold)")
    args = parser.parse_args()
    random.seed(args.seed)
    start = time.time()
    if args.compare:
        compare(args)
    elif args.threshold:
        threshold(args)
    else:
        grid(args)
    print(f"Time: {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
