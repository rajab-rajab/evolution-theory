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

Usage:
    python name_run_data.py                       # the full grid -> name_runs.csv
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


def grid(args):
    rows, stuck_rows = [], []
    print(f"{'L':>3} {'mu':>5} {'N':>4}  {'mean G':>7}  stuck  (L_max = ln3/mu)")
    for mu in MUTATIONS:
        for pop in POPULATIONS:
            for letters in LENGTHS:
                done, stuck = measure(letters, mu, pop, args.runs, args.max)
                limit = math.log(3) / mu
                mean = sum(done) / len(done) if done else float("nan")
                print(f"{letters:3d} {mu:5.2f} {pop:4d}  {mean:7.1f}  "
                      f"{stuck:2d}/{args.runs}  ({limit:.0f})", flush=True)
                if stuck:
                    stuck_rows.append((letters, mu, pop, stuck, limit))
                else:
                    rows.append({"L": letters, "mu": mu, "N": pop, "G": mean})
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["L", "mu", "N", "G"])
        writer.writeheader()
        writer.writerows(rows)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--max", type=int, default=2000,
                        help="generations before a run counts as stuck")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", default="name_runs.csv")
    parser.add_argument("--threshold", action="store_true")
    args = parser.parse_args()
    random.seed(args.seed)
    start = time.time()
    threshold(args) if args.threshold else grid(args)
    print(f"Time: {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
