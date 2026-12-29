"""Checks the mathematics of section 10 of the human pair paper.

  python human_pair_paper/pair_math.py          the calculations and simulations
  python human_pair_paper/pair_math.py --data   also writes mother_lines.csv for
      python evolve_formula.py --data human_pair_paper/mother_lines.csv --target T

Mother-lines: N women in every generation; each woman's mother is any woman of the
generation before, by chance. Looking back, lines join and never divide. Theory:
the lines of all N women meet after about 2 x N generations on average.
"""
import csv, math, pathlib, random, statistics, sys

HERE = pathlib.Path(__file__).resolve().parent


def meeting_time(rng, women):
    """Generations back until the mother-lines of all the women meet in one."""
    lines, back = women, 0
    while lines > 1:
        lines = len({rng.randrange(women) for _ in range(lines)})
        back += 1
    return back


def founders_left(rng, women, generations):
    """Start with unrelated women; how many founders' mother-lines remain?"""
    line = list(range(women))
    for _ in range(generations):
        line = [line[rng.randrange(women)] for _ in range(women)]
    return len(set(line))


def main():
    rng = random.Random(1)
    print("1. One pair is enough: P = 2 x (c / 2)^g")
    print(f"   c = 4, g = 32: {2 * 2 ** 32:,}")
    print("2. Nothing found among N people: (1 - p)^N = 0.05, so p = about 3 / N")
    for n in (1000, 490_640):
        print(f"   N = {n:,}: exact {1 - 0.05 ** (1 / n):.3g}, 3 / N = {3 / n:.3g}, one in {1 / (1 - 0.05 ** (1 / n)):,.0f}")
    print("3. Mother-lines meet after about 2 x N generations (2,000 runs each)")
    for n in (10, 50, 100, 200):
        t = [meeting_time(rng, n) for _ in range(2000)]
        print(f"   N = {n}: mean {statistics.mean(t):.1f}, 2N = {2 * n}, middle 90% {sorted(t)[100]} to {sorted(t)[1899]}")
    print("4. Does one mother-line prove one first mother? 50 unrelated women at the start, 200 runs")
    for g in (50, 100, 200, 400):
        print(f"   after {g} generations: one line left in {sum(founders_left(rng, 50, g) == 1 for _ in range(200))} of 200")
    print(f"5. Women for a meeting 150,000 years ago at 25 years a generation: {150_000 / 25 / 2:,.0f}")
    if "--data" in sys.argv:
        with open(HERE / "mother_lines.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["N", "c", "T"])      # c, sons per woman, should not matter
            for _ in range(40):
                n = rng.randrange(10, 151)
                w.writerow([n, round(rng.uniform(1, 4), 2), round(statistics.mean(meeting_time(rng, n) for _ in range(400)), 2)])
        print("wrote mother_lines.csv")


if __name__ == "__main__":
    main()
