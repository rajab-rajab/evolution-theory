"""
Evolution with NO target.

Nobody tells the organisms what to become. There is no score and no "right
answer". Creatures live in a world, eat, spend energy, reproduce and die.
Children inherit their parent's genes with small random mutations.
Whatever helps survival spreads on its own - that is natural selection.

The world
    A strip of land 40 cells long. The south end is warm (about 30 C), the
    north end is cold (about -10 C). Plants grow in every cell, more slowly
    where it is cold. Halfway through, an ice age cools the whole world,
    then it warms again.

Each creature has three genes
    comfort  - the temperature its body works best at (C)
    size     - bigger creatures eat more per bite but burn more energy
    speed    - how far it can travel to find food; moving costs energy

Nothing in this file says what the "best" genes are. Watch what happens.

Optional: a bigger genome (--genes N)
    Real organisms need thousands of genes that all keep working (to digest
    food, copy DNA, build cells). With --genes N each creature also carries
    N such "housekeeping" genes. A mutation can break one, and each broken
    gene makes the body a little less efficient. Broken genes are passed on
    to children. This lets you look for an "error catastrophe": the point
    where mutations break genes faster than selection can weed them out.

Optional: sexual reproduction (--sex)
    Without it, a creature copies itself. With it, a creature needs a mate
    in its own or a neighbouring cell, and the child gets a mix of both
    parents' genes. Mixing can produce children with FEWER broken genes
    than either parent. Without a mate nearby there is no child.

Optional: males and females (--males, implies --sex)
    With --sex alone every creature is a hermaphrodite that can give birth.
    With --males, half of all children are sons. Males eat and mate but
    never give birth, so only half the population produces offspring. This
    is the "twofold cost of males" that sex has to pay for in real life.

Optional: parasites (--parasites)
    Each creature carries 4 immune genes, each with 4 possible versions, so
    there are 256 immune types. Parasites also come in 256 types, and each
    one can only infect hosts of the matching immune type. Parasites multiply
    inside the hosts they infect, so the COMMON immune types get the most
    parasites. Being rare is an advantage - until you become common. Infected
    creatures lose energy. This is the "Red Queen": hosts must keep changing
    just to stay ahead of their parasites.

Optional: competition (--compete, implies --males)
    Everyone starts sexual (males and females). From step 500 onward, now and
    then a daughter is born as an asexual clone that copies herself, as
    happens in real species. Clones have only daughters, so they should
    multiply twice as fast. Do the clones take over, or does sex hold on?

Usage:
    python evolve_world.py
    python evolve_world.py --seed 7 --steps 4000
    python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5
    python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --sex
    python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --males
    python evolve_world.py --seed 7 --steps 6000 --compete
    python evolve_world.py --seed 7 --steps 6000 --compete --parasites
"""
import argparse
import math
import random

WORLD = 40            # number of cells, 0 = warm south, 39 = cold north
MAX_FOOD = 15.0       # most food one cell can hold
BREAK_CHANCE = 0.0002 # chance a working gene breaks per birth (at mutation 1)
REPAIR_CHANCE = 0.01  # chance a broken gene is fixed by a lucky back-mutation
BROKEN_COST = 0.15    # each broken gene adds 15% to the cost of staying alive

IMMUNE_LOCI = 4       # immune genes per creature
IMMUNE_ALLELES = 4    # versions of each immune gene (4 x 4 x 4 x 4 = 256 types)
IMMUNE_MUTATION = 0.002  # chance an immune gene changes per birth (mutation 1)
PARASITE_HALF = 40.0  # parasite load at which half the hosts are infected
PARASITE_GROWTH = 1.0 # new parasites made per infected host per step
PARASITE_DECAY = 0.1  # share of parasites that die each step
PARASITE_SPREAD = 0.02  # share that mutate to a neighbouring parasite type
PARASITE_SEED = 0.2   # background parasites arriving on any host type per step
CLONE_START = 500     # --compete: step from which asexual clones can appear
CLONE_CHANCE = 0.002  # --compete: chance a sexual mother's daughter is a clone


def count_hits(n, p):
    """How many of n genes are hit, each with chance p."""
    if n <= 0 or p <= 0:
        return 0
    if hasattr(random, "binomialvariate"):      # Python 3.12+
        return random.binomialvariate(n, min(1.0, p))
    return sum(random.random() < p for _ in range(n))


# ---------------------------------------------------------------- the world

def climate_shift(step, steps):
    """Global temperature change: normal, then an ice age, then warming."""
    t = step / steps
    if t < 0.30:
        return 0.0
    if t < 0.45:                       # cooling into the ice age
        return -15.0 * (t - 0.30) / 0.15
    if t < 0.70:                       # deep ice age
        return -15.0
    if t < 0.85:                       # warming again
        return -15.0 + 15.0 * (t - 0.70) / 0.15
    return 0.0


def temperature(cell, shift):
    return 30.0 - 40.0 * cell / (WORLD - 1) + shift


def plant_growth(temp):
    """Plants grow well when warm, barely at all when frozen."""
    return 2.5 * min(1.0, max(0.05, (temp + 5.0) / 30.0))


# ---------------------------------------------------------------- creatures

NO_BROKEN = frozenset()


class Creature:
    __slots__ = ("cell", "energy", "age", "comfort", "size", "speed", "broken",
                 "male", "asex", "immune")

    def __init__(self, cell, energy, comfort, size, speed, broken=NO_BROKEN,
                 male=False, asex=False, immune=()):
        self.cell, self.energy, self.age = cell, energy, 0
        self.comfort, self.size, self.speed = comfort, size, speed
        self.broken = broken  # which housekeeping genes no longer work
        self.male = male      # males mate but never give birth
        self.asex = asex      # True: clones itself (in --compete mode)
        self.immune = immune  # immune type, e.g. (2, 0, 3, 1)

    def child(self, rate, genes, mate=None, males=False, parasites=False,
              clone_chance=0.0):
        """Make one child. With a mate, the genes are mixed (sex)."""
        comfort, size, speed, broken = (self.comfort, self.size, self.speed,
                                        self.broken)
        if mate is not None:
            # Each trait comes from one parent or the other, like a coin toss.
            if random.random() < 0.5:
                comfort = mate.comfort
            if random.random() < 0.5:
                size = mate.size
            if random.random() < 0.5:
                speed = mate.speed
            # For each housekeeping gene the child gets one parent's copy.
            # Broken in both parents: always broken. Broken in one: 50/50.
            broken = frozenset(g for g in self.broken | mate.broken
                               if (g in self.broken and g in mate.broken)
                               or random.random() < 0.5)

        if genes:
            broken = set(broken)
            for _ in range(count_hits(genes - len(broken), BREAK_CHANCE * rate)):
                broken.add(random.randrange(genes))       # a new copying error
            for _ in range(count_hits(len(broken), BREAK_CHANCE * rate * REPAIR_CHANCE)):
                broken.discard(random.choice(sorted(broken)))  # rare lucky repair
            broken = frozenset(broken)

        kid = Creature(self.cell, self.energy / 2,
                       comfort + random.gauss(0, 1.0 * rate),
                       max(0.3, size + random.gauss(0, 0.08 * rate)),
                       max(0.0, speed + random.gauss(0, 0.15 * rate)),
                       broken, asex=self.asex)
        if males and not self.asex:
            kid.male = random.random() < 0.5   # half the children are sons
        if clone_chance and not self.asex and not kid.male:
            if random.random() < clone_chance:  # a daughter born asexual
                kid.asex = True

        if parasites:
            # Immune genes: from either parent (sex) or copied (asexual),
            # with a small chance that each one mutates.
            immune = list(self.immune)
            for i in range(IMMUNE_LOCI):
                if mate is not None and random.random() < 0.5:
                    immune[i] = mate.immune[i]
                if random.random() < IMMUNE_MUTATION * rate:
                    immune[i] = random.randrange(IMMUNE_ALLELES)
            kid.immune = tuple(immune)

        self.energy /= 2
        return kid


def live_one_step(c, food, shift, sickness=0.0):
    """Move, eat and pay energy costs. Returns False if the creature dies."""
    # Look for food within reach; faster creatures can reach further.
    reach = int(c.speed) + (1 if random.random() < c.speed % 1 else 0)
    lo, hi = max(0, c.cell - reach), min(WORLD - 1, c.cell + reach)
    best = max(range(lo, hi + 1), key=lambda x: (food[x], random.random()))
    moved = abs(best - c.cell)
    c.cell = best

    bite = min(food[c.cell], 0.9 * c.size)
    food[c.cell] -= bite
    c.energy += bite

    # Wrong temperature costs energy. A big body holds heat: it suffers less
    # in the cold but overheats more in the warm (like real animals).
    gap = temperature(c.cell, shift) - c.comfort
    stress = 0.006 * abs(gap) ** 1.5
    stress = stress * c.size if gap > 0 else stress / c.size
    c.energy -= (0.12 * c.size * (1 + BROKEN_COST * len(c.broken))  # staying alive
                 + stress                       # wrong temperature for its body
                 + 0.06 * moved * c.size        # walking
                 + sickness)                    # fighting off parasites
    c.age += 1
    return c.energy > 0 and c.age < random.randint(60, 90)


# ---------------------------------------------------------------- parasites

def infection_rate(load):
    """Share of hosts of one immune type that are infected."""
    return load / (load + PARASITE_HALF)


def neighbours(immune):
    """Immune types that differ from this one in a single gene."""
    for i in range(IMMUNE_LOCI):
        for a in range(IMMUNE_ALLELES):
            if a != immune[i]:
                yield immune[:i] + (a,) + immune[i + 1:]


def update_parasites(loads, pop):
    """Parasites multiply in matching hosts, die off, and slowly mutate."""
    hosts = {}
    for c in pop:
        hosts[c.immune] = hosts.get(c.immune, 0) + 1
    new = {}
    for g in set(loads) | set(hosts):
        load = loads.get(g, 0.0)
        n = hosts.get(g, 0)
        made = PARASITE_GROWTH * n * infection_rate(load) + (PARASITE_SEED if n else 0)
        new[g] = new.get(g, 0.0) + load * (1 - PARASITE_DECAY - PARASITE_SPREAD) + made
        if load > 0.01:
            share = load * PARASITE_SPREAD / (IMMUNE_LOCI * (IMMUNE_ALLELES - 1))
            for h in neighbours(g):
                new[h] = new.get(h, 0.0) + share
    return {g: v for g, v in new.items() if v > 0.01}


# ---------------------------------------------------------------- reporting

ZONES = [("South (warm)", 0, 13), ("Middle", 13, 27), ("North (cold)", 27, 40)]


def report(step, shift, pop, genes, args, loads=None):
    line = f"\nStep {step:5d}   climate {shift:+5.1f} C   population {len(pop)}"
    if args.compete:
        asex = sum(c.asex for c in pop)
        line += f"   asexual {asex}  sexual {len(pop) - asex}"
    elif args.males:
        line += f"   ({sum(c.male for c in pop)} males)"
    print(line)
    if args.parasites and pop:
        types = len({c.immune for c in pop})
        sick = sum(infection_rate(loads.get(c.immune, 0.0)) for c in pop) / len(pop)
        line = f"  immune types {types:3d}   infected {sick:4.0%}"
        if args.compete:
            for label, flag in (("asexual", True), ("sexual", False)):
                group = [c for c in pop if c.asex == flag]
                if group:
                    s = sum(infection_rate(loads.get(c.immune, 0.0))
                            for c in group) / len(group)
                    line += f"   {label} infected {s:4.0%}"
        print(line)
    print(f"  {'zone':<13}{'local temp':>11}{'count':>7}"
          f"{'comfort':>9}{'size':>7}{'speed':>7}"
          + (f"{'broken genes':>14}" if genes else ""))
    for name, a, b in ZONES:
        group = [c for c in pop if a <= c.cell < b]
        local = sum(temperature(x, shift) for x in range(a, b)) / (b - a)
        if not group:
            print(f"  {name:<13}{local:>9.1f} C{0:>7}{'-':>9}{'-':>7}{'-':>7}"
                  + (f"{'-':>14}" if genes else ""))
            continue
        n = len(group)
        print(f"  {name:<13}{local:>9.1f} C{n:>7}"
              f"{sum(c.comfort for c in group) / n:>7.1f} C"
              f"{sum(c.size for c in group) / n:>7.2f}"
              f"{sum(c.speed for c in group) / n:>7.2f}"
              + (f"{sum(len(c.broken) for c in group) / n:>9.1f} of {genes}"
                 if genes else ""))


# ---------------------------------------------------------------- main loop

def main():
    p = argparse.ArgumentParser(description="Evolution without a target.")
    p.add_argument("--steps", type=int, default=3000)
    p.add_argument("--start", type=int, default=200, help="starting creatures")
    p.add_argument("--mutation", type=float, default=1.0,
                   help="mutation strength (1.0 = normal)")
    p.add_argument("--genes", type=int, default=0,
                   help="housekeeping genes per creature (0 = off, try 1000)")
    p.add_argument("--sex", action="store_true",
                   help="sexual reproduction: children mix two parents' genes")
    p.add_argument("--males", action="store_true",
                   help="sex with separate males and females (implies --sex): "
                        "only females give birth - the twofold cost of males")
    p.add_argument("--parasites", action="store_true",
                   help="parasites that attack the most common immune types")
    p.add_argument("--virulence", type=float, default=0.15,
                   help="energy an infected creature loses per step")
    p.add_argument("--compete", action="store_true",
                   help="asexual and sexual (with males) creatures share one world")
    p.add_argument("--report", type=int, default=300, help="steps between reports")
    p.add_argument("--seed", type=int)
    args = p.parse_args()
    if args.genes < 0:
        p.error("--genes cannot be negative")
    if args.compete:
        args.males = True
    if args.males:
        args.sex = True
    if args.seed is not None:
        random.seed(args.seed)

    # Every creature starts identical: comfortable at 20 C, size 1, speed 1,
    # all living in the warm south.
    food = [MAX_FOOD] * WORLD
    pop = [Creature(random.randrange(0, 8), 3.0, 20.0, 1.0, 1.0,
                    male=args.males and i % 2 == 1)
           for i in range(args.start)]
    loads = {}
    if args.parasites:
        for c in pop:
            c.immune = tuple(random.randrange(IMMUNE_ALLELES)
                             for _ in range(IMMUNE_LOCI))
    births = deaths = no_mate = 0

    print("Every creature starts the same: comfort 20 C, size 1.00, speed 1.00,")
    print("living in the warm south. Nothing tells them what to become.")
    if args.compete:
        kind = (f"COMPETITION - all sexual at first; from step {CLONE_START} "
                "asexual clones can appear.")
    elif args.males:
        kind = "sexual with males and females (only females give birth)."
    elif args.sex:
        kind = "sexual, hermaphrodites (two parents, genes mixed, anyone can give birth)."
    else:
        kind = "asexual (one parent, copied)."
    print("Reproduction: " + kind)
    if args.genes:
        per_birth = args.genes * BREAK_CHANCE * args.mutation
        print(f"Each also has {args.genes:,} housekeeping genes, all working at the start."
              f"\nAbout {per_birth:.2f} new broken genes per birth on average.")
    if args.parasites:
        print(f"Parasites: on. Infected creatures lose {args.virulence} energy per step.")
    report(0, 0.0, pop, args.genes, args, loads)

    for step in range(1, args.steps + 1):
        shift = climate_shift(step, args.steps)
        for x in range(WORLD):
            food[x] = min(MAX_FOOD, food[x] + plant_growth(temperature(x, shift)))

        random.shuffle(pop)  # nobody always eats first
        clone_chance = CLONE_CHANCE if args.compete and step >= CLONE_START else 0.0
        # Phase 1: everyone moves, eats and may die.
        survivors = []
        for c in pop:
            sickness = (args.virulence * infection_rate(loads.get(c.immune, 0.0))
                        if args.parasites else 0.0)
            if not live_one_step(c, food, shift, sickness):
                deaths += 1
                continue
            survivors.append(c)
        # Phase 2: breeding. Mates are found among LIVING creatures at their
        # CURRENT cells (fixed in v1.1; before, a map made at the start of the
        # step could pick mates that had died or moved away).
        if args.sex:
            by_cell = [[] for _ in range(WORLD)]
            for c in survivors:
                by_cell[c.cell].append(c)
        parents = list(survivors)
        for c in parents:
            if c.energy > 4.0 * c.size and not c.male:   # well fed: reproduce
                mate = None
                if args.sex and not c.asex:
                    nearby = [m for x in range(max(0, c.cell - 1),
                                               min(WORLD, c.cell + 2))
                              for m in by_cell[x] if m is not c and m.energy > 0
                              and (m.male or not args.males) and not m.asex]
                    if not nearby:
                        no_mate += 1
                        continue                 # nobody to mate with
                    mate = random.choice(nearby)
                survivors.append(c.child(args.mutation, args.genes, mate,
                                         args.males, args.parasites, clone_chance))
                births += 1
        pop = survivors
        if args.parasites:
            loads = update_parasites(loads, pop)

        if not pop:
            print(f"\nStep {step}: every creature died. The population went extinct.")
            print("Extinction is a real outcome of evolution too - try another --seed.")
            return
        if step % args.report == 0 or step == args.steps:
            report(step, shift, pop, args.genes, args, loads)

    print(f"\n{births:,} births and {deaths:,} deaths in {args.steps:,} steps.")
    if args.sex:
        print(f"{no_mate:,} times a well-fed {'female' if args.males else 'creature'}"
              " found no mate nearby.")
    if args.compete:
        asex = sum(c.asex for c in pop)
        if asex == len(pop):
            print("The sexual creatures died out. The asexual clones took over.")
        elif asex == 0:
            print("No asexual clones are left. Sex held on.")
        else:
            print(f"Both kinds survived: {asex} asexual, {len(pop) - asex} sexual.")
    print("No gene values were ever chosen as 'correct'. Any pattern above came")
    print("from which creatures happened to survive and reproduce.")


if __name__ == "__main__":
    main()
