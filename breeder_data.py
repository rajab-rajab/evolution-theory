"""
Measure how one generation of selection changes the next, and save it as a
CSV for evolve_formula.py: can evolution find the breeder's equation
R = h^2 * S by itself?

Each row is one experiment with evolve_nature.py's own genetics (the
Genetics class: diploid, 12 genes on 4 chromosomes, crossing over):
  1. A population of N animals; a trait z = genes + environment (luck).
  2. Selection: only the top (or bottom) fraction of animals breed.
  3. Their children grow up (genes from meiosis + new luck), and the
     change in the average trait is measured.

Columns written to breeder_runs.csv:
  h2    heritability = genetic variance / total variance of the trait,
        in the parents' generation. (Known exactly in a simulation; with
        real animals it is estimated from parents and their offspring.)
  S     selection difference = average of the breeders - average of all
  N     population size (should matter only through chance)
  zbar  the generation's average trait (should not matter)
  R     response = children's average - parents' generation average

Theory (the breeder's equation): R = h2 * S.

With --raw, h2 is NOT given. Instead the file has its two parts,
  Vg    genetic variance of the trait (differences caused by genes)
  Ve    environmental variance (differences caused by luck)
so evolution must also find h2 = Vg / (Vg + Ve):  R = Vg / (Vg + Ve) * S.
Written to breeder_runs_raw.csv.

Usage:  python breeder_data.py [--rows 60] [--seed 1] [--raw]
"""
import argparse
import csv
import math
import random
import statistics

from evolve_nature import Genetics

LOCI = 12


def experiment(gen):
    n = random.randint(200, 1000)
    offset = random.uniform(-3, 3)                   # where the trait starts
    pop = [(gen.haplotype([random.gauss(offset / LOCI / 2, 0.5) for _ in range(LOCI)]),
            gen.haplotype([random.gauss(offset / LOCI / 2, 0.5) for _ in range(LOCI)]))
           for _ in range(n)]
    g = [sum(h1[0]) + sum(h2[0]) for h1, h2 in pop]  # genetic value
    vg = statistics.pvariance(g)
    target_h2 = random.uniform(0.1, 0.9)
    ve = vg * (1 / target_h2 - 1)                    # size of luck
    z = [x + random.gauss(0, math.sqrt(ve)) for x in g]
    h2 = vg / statistics.pvariance(z)
    ve_real = statistics.pvariance(z) - vg              # so h2 = vg / (vg + ve_real)

    keep = random.uniform(0.1, 0.8)                  # fraction that breeds
    order = sorted(range(n), key=lambda i: z[i])
    k = max(2, int(keep * n))
    chosen = order[-k:] if random.random() < 0.5 else order[:k]
    s_diff = statistics.mean(z[i] for i in chosen) - statistics.mean(z)

    parents = random.choices(chosen, k=2 * n)        # random mating
    kids = [(gen.gamete(*pop[parents[2 * i]]), gen.gamete(*pop[parents[2 * i + 1]]))
            for i in range(n)]
    kz = [sum(a[0]) + sum(b[0]) + random.gauss(0, math.sqrt(ve)) for a, b in kids]
    r = statistics.mean(kz) - statistics.mean(z)
    return {"h2": round(h2, 4), "Vg": round(vg, 4), "Ve": round(ve_real, 4),
            "S": round(s_diff, 4), "N": n,
            "zbar": round(statistics.mean(z), 4), "R": round(r, 4)}


def main():
    parser = argparse.ArgumentParser(description="Breeder's-equation data.")
    parser.add_argument("--rows", type=int, default=60)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--raw", action="store_true",
                        help="give Vg and Ve instead of h2")
    parser.add_argument("--out")
    args = parser.parse_args()
    args.out = args.out or ("breeder_runs_raw.csv" if args.raw else "breeder_runs.csv")
    random.seed(args.seed)
    gen = Genetics([("z", i % 4, random.Random(i).random()) for i in range(LOCI)],
                   [1.0] * 4, {"z": (0, None)})
    rows = [experiment(gen) for _ in range(args.rows)]
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        if args.raw:
            names = ["Vg", "Ve", "S", "N", "zbar", "R"]
        else:
            names = ["h2", "S", "N", "zbar", "R"]
        w = csv.DictWriter(f, fieldnames=names, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    pred = [r["h2"] * r["S"] for r in rows]
    got = [r["R"] for r in rows]
    miss = math.sqrt(statistics.mean((p - g) ** 2 for p, g in zip(pred, got)))
    print(f"Wrote {len(rows)} experiments to {args.out}")
    print(f"Breeder's equation R = h2 * S: typical miss {miss:.4f} "
          f"(R ranges {min(got):.2f} to {max(got):.2f})")


if __name__ == "__main__":
    main()
