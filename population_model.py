"""
Can one pair become today's population? A three-stage population model.

    Stage 1  Hunter-gatherers   start - 10,000 BCE   growth limited by a ceiling
    Stage 2  Farming            10,000 BCE - 1804    the ceiling rises steadily
    Stage 3  Modern age         1804 - 2026          steady fast growth

It tests whether a timeline is POSSIBLE. It cannot prove that it happened:
the ceilings are assumptions, and other starting points fit equally well
(the scenarios below show this).

Rules
    Up to 1,000 people: each woman, if there is at least one man, leaves a
    random (Poisson) number of children who reach adulthood, half of them
    girls on average. A small family can therefore die out by bad luck.
    Above 1,000: the same growth with the matching random variation.
    Growth slows as the population nears its ceiling (logistic growth).
    Good and bad times: random variation every generation.
    Disasters (stage 1): on average one in 10,000 years, killing 50-95%.
    The Flood (section 4 only): in one generation everyone is lost except three
    couples, Noah's three sons and their wives, from whom all later people come.
    Not included: harm from marriage between close relatives, migration,
    separate branches of the family.

Fair test
    Only three figures set the model: 10,000 BCE, 1804 and 2026.
    The other known figures are held back and used only for scoring.
    Score = typical error factor (1.0 is perfect, 2.0 is wrong by double).

Usage:
    python population_model.py                 # all scenarios, 100 runs each
    python population_model.py --runs 20 --seed 5
    python population_model.py --flood-runs 200    # fewer runs of the Flood part
    python population_model.py --check         # test the program itself
"""
import argparse
import csv
import math
import os
import random
from concurrent.futures import ProcessPoolExecutor
from operator import mul

GEN = 25                          # years per generation
FARMING, MODERN, END = -10000, 1804, 2026
SET_BY = {FARMING: 4e6, MODERN: 1e9, END: 8.3e9}
HELD_BACK = {1: 230e6, 1000: 300e6, 1500: 475e6, 1927: 2e9, 1960: 3e9,
             1974: 4e9, 1987: 5e9, 1999: 6e9, 2011: 7e9}     # paper, 7.3

GROWTH = 0.01                     # most a small group can grow, per year
SMALL_CEILING = 30_000            # hunter-gatherer ceiling at the start
LATE_RISE = -100_000              # "late" ceiling starts to rise here
NOISE = 0.10                      # good and bad times, per generation
DISASTER = GEN / 10_000           # chance per generation
SQUEEZE = (-930_000, -813_000, 1_280)   # Hu et al. 2023, breeding individuals
BREEDING_SHARE = 1 / 3            # breeding individuals / all people (assumed)

# name: (people at start, start year, ceiling shape, squeeze?)
SCENARIOS = {
    "A pair, 2.3 Ma, gradual ceiling": (2, -2_300_000, "gradual", False),
    "B pair, 2.3 Ma, late ceiling": (2, -2_300_000, "late", False),
    "C pair, 2.3 Ma, late + squeeze": (2, -2_300_000, "late", True),
    "D pair, 2.1 Ma, late ceiling": (2, -2_100_000, "late", False),
    "E pair, 0.3 Ma, late ceiling": (2, -300_000, "late", False),
    "F 10,000 people, 2.3 Ma, late": (10_000, -2_300_000, "late", False),
}

# The paper's view (12.7): the Flood came about 1.9-2.0 million years ago.
COUPLES = 3                       # Noah's sons and their wives
# name: (people at start, start year, ceiling shape, squeeze?, Flood year)
FLOOD_SCENARIOS = {
    "G pair, 2.3 Ma, no Flood": (2, -2_300_000, "late", False, None),
    "H pair, 2.3 Ma, Flood 2.0 Ma": (2, -2_300_000, "late", False, -2_000_000),
    "I pair, 2.3 Ma, Flood 1.9 Ma": (2, -2_300_000, "late", False, -1_900_000),
    "J pair, 2.1 Ma, Flood 1.9 Ma": (2, -2_100_000, "late", False, -1_900_000),
    "K three couples only, 1.9 Ma": (2 * COUPLES, -1_900_000, "late", False, None),
}


def poisson(rng, mean):
    if mean > 50:
        return max(0, round(rng.gauss(mean, math.sqrt(mean))))
    limit, k, p = math.exp(-mean), 0, rng.random()
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def ceiling(year, shape, squeeze):
    if squeeze and SQUEEZE[0] <= year < SQUEEZE[1]:
        return SQUEEZE[2] / BREEDING_SHARE
    if year >= FARMING:           # stage 2: 4 million to 1 billion
        part = (year - FARMING) / (MODERN - FARMING)
        return SET_BY[FARMING] * (SET_BY[MODERN] / SET_BY[FARMING]) ** part
    begin = -2_300_000 if shape == "gradual" else LATE_RISE
    part = max(0.0, (year - begin) / (FARMING - begin))
    return SMALL_CEILING * (SET_BY[FARMING] / SMALL_CEILING) ** part


def next_generation(rng, women, men, factor):
    """Women and men of the next generation; factor = growth multiplier."""
    if women == 0 or men == 0:
        return 0, 0
    if women + men <= 1000:
        # sum of Poisson families = one Poisson draw; each child boy or girl
        return poisson(rng, women * factor), poisson(rng, women * factor)
    total = poisson(rng, (women + men) * factor)
    return total // 2, total - total // 2


def run(people, start, shape, squeeze, seed, growth=GROWTH, flood=None):
    """One history. Returns None if the family dies out."""
    rng = random.Random(seed)
    women, men = people // 2, people - people // 2
    lowest, inverse, gens = None, 0.0, 0
    for year in range(start, FARMING, GEN):
        if year == flood:
            women, men = min(women, COUPLES), min(men, COUPLES)
        n = women + men
        inverse += 1 / n
        gens += 1
        if year - start > 5000:
            lowest = n if lowest is None else min(lowest, n)
        rate = growth * GEN * (1 - n / ceiling(year, shape, squeeze))
        factor = math.exp(max(rate, -2.0) + rng.gauss(0, NOISE))
        if rng.random() < DISASTER:
            factor *= 1 - rng.uniform(0.50, 0.95)
        women, men = next_generation(rng, women, men, factor)
        if women == 0 or men == 0:
            return None
    n = float(women + men)
    seen = {FARMING: n}
    yearly = NOISE / math.sqrt(GEN)
    modern_rate = math.log(SET_BY[END] / SET_BY[MODERN]) / (END - MODERN)
    for year in range(FARMING, END):
        if year < MODERN:
            n *= math.exp(growth * (1 - n / ceiling(year, shape, False))
                          + rng.gauss(0, yearly))
        else:
            n *= math.exp(modern_rate + rng.gauss(0, 0.003))
        if year + 1 in HELD_BACK or year + 1 in SET_BY:
            seen[year + 1] = n
    return {"seen": seen, "lowest": lowest, "harmonic": gens / inverse}


def error_factor(seen, years):
    logs = [math.log(seen[y] / HELD_BACK[y]) ** 2 for y in years]
    return math.exp(math.sqrt(sum(logs) / len(logs)))


def steady(start, years):
    """One unchanging growth rate from 2 people to today."""
    rate = math.log(SET_BY[END] / 2) / (END - start)
    return {y: 2 * math.exp(rate * (y - start)) for y in years}


def family_survives(growth, seed, couples=1):
    """Does the family of one couple, or more, reach 1,000 people? (no disasters)"""
    rng = random.Random(seed)
    women = men = couples
    while 0 < women + men < 1000:
        factor = math.exp(growth * GEN + rng.gauss(0, NOISE))
        women, men = next_generation(rng, women, men, factor)
    return women + men >= 1000


def exact_survival(growth, most=150, women=1):
    """The same chance worked out exactly, without random trials.

    h[w] = chance that a family with w women (and a man) survives. The next
    generation has Poisson(w x factor) women and as many men on average, and
    needs at least one of each. From `most` women on, survival is taken as sure.
    The good and bad times are averaged with a 3-point Gauss-Hermite rule.
    """
    times = [(math.exp(growth * GEN + NOISE * x), p) for x, p in
             ((-math.sqrt(3), 1 / 6), (0.0, 2 / 3), (math.sqrt(3), 1 / 6))]
    table = []
    for w in range(1, most):
        row, sure = [0.0] * most, 0.0
        for factor, p in times:
            mean = w * factor
            some_man, total = 1 - math.exp(-mean), 0.0
            for k in range(most):
                chance = math.exp(k * math.log(mean) - mean - math.lgamma(k + 1))
                row[k] += p * some_man * chance
                total += chance
            sure += p * some_man * (1 - total)
        table.append((row, sure))
    h = [0.0] + [1.0] * (most - 1)
    for _ in range(5000):
        new = [0.0] + [sum(map(mul, row, h)) + sure for row, sure in table]
        change = max(abs(x - y) for x, y in zip(new, h))
        h = new
        if change < 1e-7:
            break
    return h[women]


def middle(values):
    values = sorted(values)
    k = len(values)
    return (values[k // 2] if k % 2 else (values[k // 2 - 1] + values[k // 2]) / 2)


def short(n):
    for size, word in ((1e9, "billion"), (1e6, "million")):
        if n >= size:
            return f"{n / size:.3g} {word}"
    return f"{n:,.0f}"


def job(args):
    return run(*args)


def flood_job(args):
    *scenario, flood, seed = args
    return run(*scenario, seed, flood=flood)


def check():
    ok = True

    def test(name, passed, detail):
        nonlocal ok
        ok &= passed
        print(f"{'PASS' if passed else 'FAIL'}  {name}: {detail}")

    a = run(2, -100_000, "late", False, 3)
    test("same seed, same history", a == run(2, -100_000, "late", False, 3), "seed 3")
    for g in (0.0025, 0.01, 0.03):
        exact, trials = exact_survival(g), 20_000
        m = sum(family_survives(g, i) for i in range(trials)) / trials
        margin = 4 * math.sqrt(exact * (1 - exact) / trials)
        test(f"survival of one couple at {g:.2%}", abs(m - exact) < margin,
             f"model {m:.4f}, exact calculation {exact:.4f}, allowed +/-{margin:.4f}")
    exact, trials = exact_survival(GROWTH, women=COUPLES), 20_000
    m = sum(family_survives(GROWTH, i, COUPLES) for i in range(trials)) / trials
    margin = 4 * math.sqrt(exact * (1 - exact) / trials)
    test(f"survival of {COUPLES} couples at {GROWTH:.2%}", abs(m - exact) < margin,
         f"model {m:.4f}, exact calculation {exact:.4f}, allowed +/-{margin:.4f}")
    alive = [x for x in (run(10_000, -200_000, "late", False, i, flood=-150_000)
                         for i in range(20)) if x]
    test("the Flood leaves three couples", bool(alive)
         and all(x["lowest"] <= 2 * COUPLES for x in alive), f"{len(alive)} of 20 came through")
    low = sum(family_survives(-0.01, i) for i in range(500))
    test("a shrinking family always dies out", low == 0, f"{low} of 500 survived")
    test("ceiling meets the set figures",
         abs(ceiling(FARMING - 1, "late", False) / 4e6 - 1) < 0.01
         and abs(ceiling(MODERN, "late", False) / 1e9 - 1) < 1e-9, "4 million, 1 billion")
    test("steady growth ends at today's figure",
         abs(steady(-2_300_000, [END])[END] / 8.3e9 - 1) < 1e-9, "8.3 billion")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--flood-runs", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--csv", help="also save every run to this file")
    a = ap.parse_args()
    if a.check:
        raise SystemExit(0 if check() else 1)

    print("1. CHANCE THAT ONE COUPLE'S FAMILY SURVIVES (4,000 trials, no disasters)")
    for g in (0.0025, 0.005, 0.01, 0.02, 0.03):
        s = sum(family_survives(g, a.seed * 100_000 + i) for i in range(4000)) / 40
        print(f"   growth {g:.2%} a year ({2 * math.exp(g * GEN):.1f} grown children"
              f" per couple): {s:.0f}%")

    old, new = [1, 1000, 1500], [y for y in HELD_BACK if y > MODERN]
    print("\n2. ONE STEADY GROWTH RATE from 2 people (no stages)")
    s = steady(-2_300_000, [FARMING, *HELD_BACK])
    print(f"   10,000 BCE: {short(s[FARMING])}  (known: about 4 million)")
    print(f"   error factor: before 1804 {error_factor(s, old):.1f}, "
          f"after 1804 {error_factor(s, new):.1f}")

    print(f"\n3. THREE STAGES ({a.runs} runs each; middle value of the surviving runs)")
    rows = []
    jobs = [(*sc, a.seed * 100_000 + i) for sc in SCENARIOS.values() for i in range(a.runs)]
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as pool:
        done = list(pool.map(job, jobs, chunksize=5))
    for k, name in enumerate(SCENARIOS):
        got = done[k * a.runs:(k + 1) * a.runs]
        alive = [r for r in got if r]
        print(f"\n   {name}")
        print(f"      families that survived: {len(alive)} of {a.runs}")
        for i, r in enumerate(got):
            rows.append([name, i, bool(r)] + ([r["lowest"], round(r["harmonic"])]
                        + [round(r["seen"][y]) for y in sorted(r["seen"])] if r else []))
        if not alive:
            continue
        mid = {y: middle([r["seen"][y] for r in alive]) for y in alive[0]["seen"]}
        print("      " + "; ".join(f"{'10,000 BCE' if y == FARMING else y}: {short(mid[y])}"
                                  for y in (FARMING, 1, 1000, 1500, 1804, 1927, 1999, 2026)))
        print(f"      error factor on held-back figures: before 1804 "
              f"{middle([error_factor(r['seen'], old) for r in alive]):.2f}, after 1804 "
              f"{middle([error_factor(r['seen'], new) for r in alive]):.2f}")
        print(f"      fewest people after the first 5,000 years: "
              f"{short(middle([r['lowest'] for r in alive]))}")
        print(f"      long-term breeding size (harmonic mean x {BREEDING_SHARE:.2f}): "
              f"{short(BREEDING_SHARE * middle([r['harmonic'] for r in alive]))}"
              f"  (DNA studies: roughly 10,000)")

    print(f"\n4. WITH THE FLOOD OF NOAH ({a.flood_runs} runs each)")
    print(f"   At the Flood only {COUPLES} couples are left to have children.")
    jobs = [(*sc, a.seed * 100_000 + i) for sc in FLOOD_SCENARIOS.values()
            for i in range(a.flood_runs)]
    with ProcessPoolExecutor(max(1, min(6, (os.cpu_count() or 2) - 2))) as pool:
        done = list(pool.map(flood_job, jobs, chunksize=20))
    for k, name in enumerate(FLOOD_SCENARIOS):
        alive = [r for r in done[k * a.flood_runs:(k + 1) * a.flood_runs] if r]
        share = len(alive) / a.flood_runs
        margin = 196 * math.sqrt(share * (1 - share) / a.flood_runs)
        print(f"\n   {name}")
        print(f"      families that survived: {len(alive)} of {a.flood_runs}"
              f" ({100 * share:.1f}%, give or take {margin:.1f})")
        if alive:
            print(f"      2026: {short(middle([r['seen'][END] for r in alive]))}; "
                  f"error factor before 1804 "
                  f"{middle([error_factor(r['seen'], old) for r in alive]):.2f}; "
                  f"long-term breeding size "
                  f"{short(BREEDING_SHARE * middle([r['harmonic'] for r in alive]))}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["scenario", "run", "survived", "lowest", "harmonic_mean"]
                       + sorted([*HELD_BACK, *SET_BY]))
            w.writerows(rows)


if __name__ == "__main__":
    main()
