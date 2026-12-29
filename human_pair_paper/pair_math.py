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
# Usual number of chromosomes in a body cell
ANIMALS = [("chimpanzee", 48), ("rhesus monkey", 42), ("Reeves's muntjac", 46), ("mouse", 40), ("cat", 38), ("sheep", 54),
           ("cow", 60), ("donkey", 62), ("horse", 64), ("dog", 78)]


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
    print("6. A human being and an animal (section 10.8): 23 chromosomes from the human side, half the animal's number from the other")
    for name, whole in ANIMALS:
        n = 23 + whole // 2
        print(f"   {name} ({whole}): 23 + {whole // 2} = {n}, without a partner at least {abs(23 - whole // 2)}, "
              f"complete set by chance one in {2 ** (n - 1):,}")
    print("7. All of k gene partnerships work, if each works with chance q: W = q^k")
    for q in (0.999, 0.99, 0.95):
        print(f"   k = 1,000, q = {q}: {q ** 1000:.3g}, one in {1 / q ** 1000:,.0f}")
    print(f"   pairs among K = 35,000,000 differences: {35_000_000 * 34_999_999 // 2:,}")
    trials = 200_000                         # check of the rule in 6 with a number small enough to simulate
    hits = sum(rng.getrandbits(10) in (0b1111100000, 0b0000011111) for _ in range(trials))
    print(f"   simulated: 5 + 5 chromosomes, complete set in {hits:,} of {trials:,}; rule gives {trials * 2 / 2 ** 10:,.0f}")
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
