"""One pair, 100 generations forward, then back again (section 10.5 of the paper).

  1. Forward: a world starts from one pair (or, to compare, from 50 couples who are
     not related). People marry one partner, not a brother or sister if this can be
     avoided. The number of children is a matter of chance, 4 per couple on average
     until the land is full.
  2. Back: from the living people only, follow mothers' mothers and fathers' fathers
     until each set of lines meets: the "mitochondrial mother" and "Y father".
  3. Further back: follow the same two lines to the people who had no parents, and
     count the founding copies left at places on the other chromosomes. One pair
     brings at most 4 copies (2 from each); a larger beginning can leave more.

Usage: python human_pair_paper/pair_simulation.py [--worlds 200]
"""
import argparse, csv, math, pathlib, random, statistics
from concurrent.futures import ProcessPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
GENERATIONS, CHILDREN = 100, 4.0
SCENARIOS = {"pair, 100 people": (1, 100), "pair, 1,000 people": (1, 1000),
             "50 couples, 100 people": (50, 100), "50 couples, 1,000 people": (50, 1000)}


def poisson(rng, mean):
    limit, k, p = math.exp(-mean), 0, rng.random()
    while p > limit:
        k += 1
        p *= rng.random()
    return k


def forward(rng, couples, room):
    """Generations as lists of (sex, mother, father); None if the family dies out."""
    world = [[("F", None, None)] * couples + [("M", None, None)] * couples]
    for _ in range(GENERATIONS):
        now = world[-1]
        women = [i for i, p in enumerate(now) if p[0] == "F"]
        men = [i for i, p in enumerate(now) if p[0] == "M"]
        rng.shuffle(women)
        rng.shuffle(men)
        marriages = []
        for w in women:
            if not men:
                break
            mother = now[w][1]
            pick = next((j for j in range(len(men) - 1, -1, -1) if mother is None or now[men[j]][1] != mother), len(men) - 1)
            marriages.append((w, men.pop(pick)))
        if not marriages:
            return None
        mean = min(CHILDREN, room / len(marriages))
        world.append([(rng.choice("FM"), w, m) for w, m in marriages for _ in range(poisson(rng, mean))])
    sexes = {p[0] for p in world[-1]}
    return world if sexes == {"F", "M"} else None


def lines_back(world, parent):
    """Sets of ancestors on one line (1 = mothers, 2 = fathers), youngest first."""
    last = world[-1]
    line = set(range(len(last))) if parent == 1 else {i for i, p in enumerate(last) if p[0] == "M"}
    sets = [line]
    for g in range(GENERATIONS, 0, -1):
        line = {world[g][i][parent] for i in line}
        sets.append(line)
    return sets


def meeting(sets):
    """(generation, person) of the most recent single ancestor, or None."""
    for back, s in enumerate(sets):
        if len(s) == 1 and back:
            return GENERATIONS - back, next(iter(s))
    return None


def founding_copies(rng, world):
    """At one place on an ordinary chromosome: founders' copies left among the living."""
    copies = {(i, side) for i in range(len(world[-1])) for side in (1, 2)}
    for g in range(GENERATIONS, 0, -1):
        copies = {(world[g][i][side], rng.choice((1, 2))) for i, side in copies}
    return len(copies)


def everyones_ancestors(world):
    """How many founders are ancestors, by any line, of every living person?"""
    n = len(world[0])
    has = [1 << i for i in range(n)]
    for g in range(1, GENERATIONS + 1):
        has = [has[m] | has[f] for _, m, f in world[g]]
    everyone = (1 << n) - 1
    for h in has:
        everyone &= h
    return bin(everyone).count("1")


def one(job):
    name, seed = job
    couples, room = SCENARIOS[name]
    rng = random.Random(f"{name} {seed}")
    world = forward(rng, couples, room)
    if world is None:
        return dict(scenario=name, seed=seed, survived=0)
    mothers, fathers = lines_back(world, 1), lines_back(world, 2)
    m, f = meeting(mothers), meeting(fathers)
    return dict(scenario=name, seed=seed, survived=1, living=len(world[-1]),
                mother_met=m[0] if m else "", father_met=f[0] if f else "",
                first_mothers=len(mothers[-1]), first_fathers=len(fathers[-1]),
                founders_of_all=everyones_ancestors(world),
                copies=max(founding_copies(rng, world) for _ in range(20)))


def show(name, rows):
    ok = [r for r in rows if r["survived"]]
    print(f"\n{name}: {len(ok)} of {len(rows)} worlds survived 100 generations")
    for who, met, first in (("mothers", "mother_met", "first_mothers"), ("fathers", "father_met", "first_fathers")):
        g = [r[met] for r in ok if r[met] != ""]
        print(f"  {who}: lines met in one person in {len(g)} of {len(ok)}; "
              f"at the first generation in {sum(x == 0 for x in g)}, later in {sum(x > 0 for x in g)}"
              + (f"; middle generation {statistics.median(g):g}" if g else ""))
        print(f"    followed to the start they reach one person in {sum(r[first] == 1 for r in ok)}, more than one in {sum(r[first] > 1 for r in ok)}")
    both = [r for r in ok if r["mother_met"] != "" and r["father_met"] != ""]
    print(f"  mother and father met in the same generation: {sum(r['mother_met'] == r['father_met'] for r in both)} of {len(both)}")
    print(f"  founders who are ancestors of everyone: middle {statistics.median(r['founders_of_all'] for r in ok):g}")
    c = [r["copies"] for r in ok]
    print(f"  most founding copies at any of 20 places: {min(c)} to {max(c)}; more than 4 in {sum(x > 4 for x in c)} of {len(c)}")


def example():
    """The first surviving pair world of 100 people, in full."""
    name = "pair, 100 people"
    for seed in range(1000):
        world = forward(random.Random(f"{name} {seed}"), 1, 100)
        if world:
            break
    mothers, fathers = lines_back(world, 1), lines_back(world, 2)
    m, f = meeting(mothers), meeting(fathers)
    print(f"\nExample (seed {seed}): {sum(map(len, world)):,} people in all, {len(world[-1])} in generation 100")
    print("  size of generations 0 to 8:", [len(g) for g in world[:9]])
    for who, sets, (g, i) in (("mitochondrial mother", mothers, m), ("Y-chromosome father", fathers, f)):
        print(f"  {who}: generation {g}, person {i}; {g} steps further back to the first {'mother' if 'mother' in who else 'father'}")
        print("    lines left, every 10 generations back:", [len(s) for s in sets[::10]])
    with open(HERE / "example_lines.csv", "w", newline="", encoding="utf-8") as out:
        w = csv.writer(out)
        w.writerow(["generation", "people", "mother_lines", "father_lines"])
        for g in range(GENERATIONS + 1):
            w.writerow([g, len(world[g]), len(mothers[GENERATIONS - g]), len(fathers[GENERATIONS - g])])


def main():
    parser = argparse.ArgumentParser(description="One pair, 100 generations forward and back.")
    parser.add_argument("--worlds", type=int, default=200)
    args = parser.parse_args()
    example()
    jobs = [(n, s) for n in SCENARIOS for s in range(args.worlds)]
    with ProcessPoolExecutor(6) as pool:
        rows = list(pool.map(one, jobs, chunksize=5))
    for n in SCENARIOS:
        show(n, [r for r in rows if r["scenario"] == n])
    with open(HERE / "pair_simulation.csv", "w", newline="", encoding="utf-8") as out:
        w = csv.DictWriter(out, ["scenario", "seed", "survived", "living", "mother_met", "father_met",
                                 "first_mothers", "first_fathers", "founders_of_all", "copies"])
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
