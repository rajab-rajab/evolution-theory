"""
Evolution with NO target - version 3, built to follow real biology.

Version 2 (evolve_world.py) used shortcuts: one copy of each gene, each trait
set by a single gene, every broken gene costing the same 15%. Version 3
replaces those shortcuts with the rules real organisms follow. Nothing in
this file says what the "best" creature is.

GENETICS (how real animals and plants work)
    Two copies of every gene (diploid)
        One copy from the mother, one from the father, like humans.
    Chromosomes and crossing over (meiosis)
        Genes sit at fixed places on 4 chromosomes. When an egg or sperm is
        made, the two copies of each chromosome swap pieces at random points
        (about one swap per chromosome, as in humans). Genes close together
        are usually inherited together; genes far apart are shuffled. This
        is Mendel's law plus genetic linkage.
    Traits built from many genes (polygenic)
        Each trait (comfort temperature, body size, speed, litter size,
        colour) is the sum of 6 genes plus a little chance from the
        environment, like human height. So traits are only partly heritable.
    Harmful mutations like real ones
        About 0.5 new harmful mutations per child (fruit-fly level). Most do
        almost no harm, a few are serious, a very few are lethal (a gamma
        distribution, as measured in real species). Serious ones are mostly
        recessive: one bad copy is hidden, two bad copies hurt. A child whose
        mutations add up badly dies before birth (miscarriage). This gives
        real effects for free: inbreeding depression, hidden carriers,
        mutational meltdown in small groups.
    Neutral DNA markers
        16 marker genes that do nothing. They change only by mutation and
        chance (genetic drift), like the DNA used in ancestry tests. They
        measure genetic diversity and how different two regions have become.
    Immune genes (like human HLA/MHC)
        3 linked immune genes. Parasites live in local regions and adapt to
        the most common immune types there (the Red Queen).

ECOLOGY
    A 20 x 30 map: warm south (about 30 C), cold north (about -10 C).
    Seasons: summer and winter every 24 steps, stronger in the north.
    An ice age in the middle of the run (switch off with --climate stable).
    Plants regrow by logistic growth (fast when half eaten, slow when bare).
    Body size follows real physics:
        metabolism grows as size^0.75 (Kleiber's law),
        heat flows through the skin, surface ~ size^(2/3), in proportion to
        the temperature gap (Newton's law of cooling). Bergmann's rule
        (bigger in the cold) is NOT built in; it may or may not emerge.
        fat reserves grow with mass, so big bodies outlast hungry winters,
        bigger animals usually win contests over food (with some luck).
    Animals see only a few nearby patches of food, not the whole map.
    Young animals eat less until grown, so a big litter means weaker young
    (the real trade-off between many small and few strong offspring).
    Ageing: the risk of death rises with age (Gompertz law, as in humans).
    Separate males and females; only females give birth.

OPTIONS
    --asexual / --hermaphrodite / --compete     how reproduction works
    --choosy X      females prefer males of similar colour (X = how
                    different a male may look; smaller = pickier)
    --barrier A,B   a sea splits the map west/east from fraction A to B of
                    the run (e.g. 0.2,0.7). Watch the two sides drift apart
                    and see whether they still interbreed when it goes.
    --predators     40 predators arrive at step 300. They have their own
                    genes (comfort, size, speed) and evolve too. A hunt
                    works best on slower, smaller prey (17.5% for an equal
                    match, about 32% at the start, up to 70%). Predators eat for
                    a few steps after a kill, grow up later and breed less
                    often than prey, and a female needs her own territory
                    to breed. 20% of patches have hiding places for 2
                    animals; prey favour them once predators exist.
                    Keeping fast muscles costs every animal energy.
    --no-parasites  --no-seasons  --climate stable|iceage
    --seeds N       repeat the whole run for N seeds and print averages

LINES OF DESCENT (mitochondrial Eve and Y-chromosomal Adam)
    Every report shows where the mother-to-child lines of all living animals
    meet (like mitochondrial DNA) and where the father-to-son lines of all
    living males meet (like the Y chromosome): in a founder, in an animal
    born later, or not yet.
    --start 2       one first pair (a female and a male) on one patch, with
                    no harmful mutations; any --start up to 10 starts together
    --noah STEP     a flood: only one father, up to 3 of his grown sons and
                    one wife for each son survive
    --bottleneck STEP,N   only N grown animals survive, half of them male
    --width N       map width west to east (default 20): more land, more animals

Usage:
    python evolve_nature.py --seed 7
    python evolve_nature.py --seed 7 --barrier 0.2,0.8 --choosy 1.0
    python evolve_nature.py --seeds 5 --steps 2000
    python evolve_nature.py --start 2 --seed 2 --climate stable
    python evolve_nature.py --seed 7 --noah 2000 --steps 4000 --report 500
    python validate_nature.py          (checks the genetics against theory)
"""
import argparse
import bisect
import heapq
import itertools
import math
import random

# ------------------------------------------------------------------ settings

W, H = 20, 30            # map: x = west..east (--width), y = 0 warm south .. 29 cold north
MAX_FOOD = 15.0          # most food one patch can hold
FEW_FOUNDERS = 10        # --start at or below this: founders begin on one patch
PLANT_RATE = 0.60        # plant regrowth rate in warm weather
YEAR = 24                # steps per year (summer and winter)
MATURE = 12              # age at which animals can breed
REST = 3                 # steps a mother rests after giving birth
LOOK = 6                 # food patches an animal checks each step
GOMPERTZ_A, GOMPERTZ_B = 0.002, 0.05   # death risk = A * e^(B * age)
FAT = 8.0                # most energy a body can store, per unit of size
HEAT_COST = 0.012        # energy per degree of mismatch per unit of skin
CONTEST = 0.5           # luck in contests over food (0 = biggest always wins)

N_CHROM, CHROM_LEN = 4, 1.0   # 4 chromosomes, about 1 crossover each (Morgans)
LOCI_PER_TRAIT = 6
N_NEUTRAL = 16
IMMUNE_LOCI, IMMUNE_ALLELES = 3, 4    # 4^3 = 64 immune types per chromosome

# trait: (starting value, mutation effect size, environmental noise)
TRAITS = {
    "comfort": (20.0, 1.0, 1.0),   # preferred temperature, C
    "size":    (0.0, 0.05, 0.05),  # log body size (size = e^value, starts at 1)
    "speed":   (1.0, 0.10, 0.10),  # patches it can travel per step
    "litter":  (2.0, 0.20, 0.30),  # young per birth
    "colour":  (0.0, 0.30, 0.20),  # does nothing except in mate choice
}
TRAIT_MU = 0.004         # mutation chance per trait gene per egg/sperm
NEUTRAL_MU = 0.002       # per marker gene per egg/sperm
IMMUNE_MU = 0.002        # per immune gene per egg/sperm
HARMFUL_U = 0.5          # new harmful mutations per child (both parents)
DFE_SHAPE, DFE_MEAN = 0.3, 0.05   # gamma distribution of harm (s)
DOMINANCE_K = 7.0        # dominance h = 0.5 * e^(-K s): serious = recessive

PARASITE_HALF = 10.0     # local parasite load at which half the hosts are ill
PARASITE_GROWTH = 1.0
PARASITE_DECAY = 0.1
PARASITE_SPREAD = 0.02   # share that mutate to a neighbouring strain
PARASITE_MOVE = 0.05     # share that move to neighbouring regions
PARASITE_SEED = 0.2
REGION = 5               # parasite regions are 5 x 5 patches
CLONE_START, CLONE_CHANCE = 500, 0.002
SPEED_COST = 0.02        # keeping fast muscles costs energy, used or not

# predators (--predators)
PRED_TRAITS = {"comfort": 20.0, "size": math.log(1.5), "speed": 1.2}  # start values
PRED_START, PRED_COUNT = 300, 40   # step they arrive, how many
PRED_CATCH = 0.35       # scales the catch chance; see catch_chance() for
                         # what it means in practice (17.5% equal match)
HANDLING = 5             # steps spent eating after a kill (no hunting meanwhile)
BODY_ENERGY = 15.0       # energy in a prey body, per unit of size
PRED_GAIN = 0.3          # share of that energy the predator gets
PRED_LITTER = 2
PRED_MATURE = 24         # predators grow up later than prey
PRED_REST = 12           # and breed less often
TERRITORY = 1            # a female breeds only with no other adult female
                         # within 1 patch (a 3 x 3 territory)
PRED_MATE_RADIUS = 1     # how far (patches) a female looks for a mature male;
                         # separate from TERRITORY since round 3. Default 1
                         # keeps all earlier results identical.
DMI_PAIRS = 10           # --dmi: Dobzhansky-Muller gene pairs (round 6)
DMI_S = 0.5              # --dmi: viability cost per incompatible pair
DMI_MU = 0.001           # --dmi: 0 <-> 1 flips per locus per gamete
                         # (all three illustrative, NOT calibrated)
SCENT_RETENTION = 0.5   # --mate-search: share of female scent left after a step
SCENT_MIN = 0.01         # --mate-search: weakest scent a male can detect
                         # (both are model assumptions, NOT calibrated)
INTERFERE = 0          # rivals within this many patches spoil a hunt
COVER_FRAC = 0.2         # share of patches with hiding places (burrows, thickets)
COVER_SLOTS = 2          # animals that can hide in one such patch
FEAR = 1.3               # once predators exist, prey value covered patches
                         # this much more (the "landscape of fear")


def poisson(lam):
    """Random count of rare events with average lam."""
    if lam <= 0:
        return 0
    limit, k, p = math.exp(-lam), 0, random.random()
    while p > limit:
        k += 1
        p *= random.random()
    return k


# ------------------------------------------------------------------ genetics

class Genetics:
    """Diploid genetics: chromosomes, crossing over, mutation, harmful load.

    A haplotype (one set of chromosomes, as in one egg or sperm) is a pair:
        (alleles, harmful) - alleles is a tuple with one value per locus,
        harmful is a tuple of frozensets of harmful-mutation ids, one per
        chromosome.
    """

    def __init__(self, loci, chrom_len, models, harmful_u=0.0,
                 dfe_shape=DFE_SHAPE, dfe_mean=DFE_MEAN, dominance_k=DOMINANCE_K):
        # loci: list of (name, chromosome, position in Morgans)
        order = sorted(range(len(loci)), key=lambda i: (loci[i][1], loci[i][2]))
        self.slot_of = [0] * len(loci)       # input locus number -> allele slot
        for slot, i in enumerate(order):
            self.slot_of[i] = slot
        self.names = [loci[i][0] for i in order]
        self.chrom = [loci[i][1] for i in order]
        self.pos = [loci[i][2] for i in order]
        self.chrom_len = list(chrom_len)
        self.n_chrom = len(chrom_len)
        self.slices = []
        for c in range(self.n_chrom):
            idx = [i for i, ch in enumerate(self.chrom) if ch == c]
            self.slices.append((idx[0], idx[-1] + 1) if idx else (0, 0))
        self.index = {}
        for i, name in enumerate(self.names):
            self.index.setdefault(name, []).append(i)
        self.models = models          # name -> (mutation chance, fn(old) -> new)
        self.harmful_u = harmful_u
        self.dfe_shape, self.dfe_mean, self.dominance_k = dfe_shape, dfe_mean, dominance_k
        self.s, self.h, self.where = {}, {}, {}
        self.ids = itertools.count()
        self.fixed_w = 1.0            # harm from mutations everyone now carries
        self.substitutions = 0        # harmful mutations that reached 100%

    def haplotype(self, alleles):
        return tuple(alleles), (frozenset(),) * self.n_chrom

    def new_harmful(self, chrom, pos, s=None, h=None):
        if s is None:
            s = min(1.0, random.gammavariate(self.dfe_shape,
                                             self.dfe_mean / self.dfe_shape))
        if h is None:
            h = 0.5 * math.exp(-self.dominance_k * s)
        x = next(self.ids)
        self.s[x], self.h[x], self.where[x] = s, h, pos
        return x

    def mutate(self, alleles, harmful, rate=1.0):
        """New mutations in one egg or sperm. Returns a finished haplotype."""
        for name, (mu, fn) in self.models.items():
            idx = self.index.get(name)
            if idx and mu > 0:
                for _ in range(poisson(len(idx) * mu * rate)):
                    i = random.choice(idx)
                    alleles[i] = fn(alleles[i])
        for _ in range(poisson(self.harmful_u / 2 * rate)):
            c = random.randrange(self.n_chrom)
            x = self.new_harmful(c, random.random() * self.chrom_len[c])
            harmful[c] = harmful[c] | {x}
        return tuple(alleles), tuple(harmful)

    def gamete(self, h1, h2, rate=1.0):
        """Meiosis: one egg or sperm made from a parent's two haplotypes."""
        a1, m1 = h1
        a2, m2 = h2
        alleles, harmful = [], []
        pos, where = self.pos, self.where
        for c in range(self.n_chrom):
            lo, hi = self.slices[c]
            first = random.random() < 0.5        # which copy we start on
            k = poisson(self.chrom_len[c])        # number of crossovers
            if k == 0:
                a, m = (a1, m1) if first else (a2, m2)
                alleles.extend(a[lo:hi])
                harmful.append(m[c])
                continue
            pts = sorted(random.random() * self.chrom_len[c] for _ in range(k))
            for i in range(lo, hi):
                odd = bisect.bisect(pts, pos[i]) & 1
                alleles.append(a1[i] if first != bool(odd) else a2[i])
            pick = [x for x in m1[c] if first != bool(bisect.bisect(pts, where[x]) & 1)]
            pick += [x for x in m2[c] if first == bool(bisect.bisect(pts, where[x]) & 1)]
            harmful.append(frozenset(pick))
        return self.mutate(alleles, harmful, rate)

    def assay_gamete(self, h1, h2, rng):
        """Meiosis for MEASUREMENT only: uses its own random generator `rng`,
        makes no mutations and changes no shared state (read-only)."""
        a1, m1 = h1
        a2, m2 = h2
        alleles, harmful = [], []
        for c in range(self.n_chrom):
            lo, hi = self.slices[c]
            first = rng.random() < 0.5
            lam, k, p = math.exp(-self.chrom_len[c]), 0, rng.random()
            while p > lam:                          # Poisson crossovers
                k += 1
                p *= rng.random()
            if k == 0:
                a, m = (a1, m1) if first else (a2, m2)
                alleles.extend(a[lo:hi])
                harmful.append(m[c])
                continue
            pts = sorted(rng.random() * self.chrom_len[c] for _ in range(k))
            for i in range(lo, hi):
                odd = bisect.bisect(pts, self.pos[i]) & 1
                alleles.append(a1[i] if first != bool(odd) else a2[i])
            pick = [x for x in m1[c] if first != bool(bisect.bisect(pts, self.where[x]) & 1)]
            pick += [x for x in m2[c] if first == bool(bisect.bisect(pts, self.where[x]) & 1)]
            harmful.append(frozenset(pick))
        return tuple(alleles), tuple(harmful)

    def copy(self, h, rate=1.0):
        """Copy a haplotype with new mutations (asexual reproduction)."""
        return self.mutate(list(h[0]), list(h[1]), rate)

    def viability(self, h1, h2):
        """Chance a child with these two haplotypes survives to birth,
        counting only mutations that still vary in the population."""
        w = 1.0
        s, h = self.s, self.h
        for c in range(self.n_chrom):
            s1, s2 = h1[1][c], h2[1][c]
            for x in s1:
                w *= (1 - s[x]) if x in s2 else (1 - h[x] * s[x])
            for x in s2:
                if x not in s1:
                    w *= 1 - h[x] * s[x]
        return w

    def tidy(self, haplotypes):
        """Forget mutations nobody carries; move mutations EVERYONE carries
        into fixed_w (they no longer differ between individuals).
        Returns the set of newly fixed mutation ids."""
        count = {}
        for hap in haplotypes:
            for part in hap[1]:
                for x in part:
                    count[x] = count.get(x, 0) + 1
        n = len(haplotypes)
        fixed = {x for x, k in count.items() if k == n} if n else set()
        for x in fixed:
            self.fixed_w *= 1 - self.s[x]
            self.substitutions += 1
        for x in list(self.s):
            if x not in count or x in fixed:
                del self.s[x], self.h[x], self.where[x]
        return fixed

    @staticmethod
    def strip(hap, fixed):
        return hap[0], tuple(part - fixed if part & fixed else part for part in hap[1])


def dmi_factor(a1, a2, pairs, cost=None):
    """Dobzhansky-Muller viability factor. For each pair (x, y) of allele
    slots: at least one derived allele (1) at x AND at least one at y,
    from either chromosome -> multiply by (1 - cost). Applies to every
    offspring; ancestry or geography never enter."""
    cost = DMI_S if cost is None else cost
    w = 1.0
    for x, y in pairs:
        if (a1[x] or a2[x]) and (a1[y] or a2[y]):
            w *= 1.0 - cost
    return w


def build_genetics(rate_scale=1.0, harmful_u=HARMFUL_U, dmi=False):
    """The genome used by the world: same layout every run. With dmi=True,
    DMI_PAIRS pairs of incompatibility loci are added from a SEPARATE layout
    generator, so every existing locus keeps its position."""
    layout = random.Random(12345)     # fixed gene positions, not the run seed
    loci = []

    def place(name):
        loci.append((name, layout.randrange(N_CHROM), layout.random() * CHROM_LEN))

    for trait in TRAITS:
        for _ in range(LOCI_PER_TRAIT):
            place(trait)
    for _ in range(N_NEUTRAL):
        place("neutral")
    start = layout.random() * 0.9       # immune genes in one tight block (like MHC)
    for j in range(IMMUNE_LOCI):
        loci.append(("immune", 0, start + 0.02 * j))

    new_allele = itertools.count(100)
    models = {"neutral": (NEUTRAL_MU, lambda old: next(new_allele)),
              "immune": (IMMUNE_MU, lambda old: random.randrange(IMMUNE_ALLELES))}
    for trait, (_, effect, _) in TRAITS.items():
        models[trait] = (TRAIT_MU, lambda old, e=effect: old + random.gauss(0, e))
    first_dmi = len(loci)
    if dmi:
        dmi_layout = random.Random(2468)          # separate: existing loci unmoved
        for _ in range(2 * DMI_PAIRS):            # X0, Y0, X1, Y1, ...
            loci.append(("dmi", dmi_layout.randrange(N_CHROM),
                         dmi_layout.random() * CHROM_LEN))
        models["dmi"] = (DMI_MU, lambda old: 1 - old)   # functional-state flip 0 <-> 1
    gen = Genetics(loci, [CHROM_LEN] * N_CHROM, models, harmful_u * rate_scale)
    gen.dmi_pairs = [(gen.slot_of[first_dmi + 2 * i], gen.slot_of[first_dmi + 2 * i + 1])
                     for i in range(DMI_PAIRS)] if dmi else []
    return gen


def build_predator_genetics(rate_scale=1.0, harmful_u=HARMFUL_U):
    """Predators: same kind of genetics, with genes for comfort, size, speed."""
    layout = random.Random(54321)
    loci = [(t, layout.randrange(N_CHROM), layout.random() * CHROM_LEN)
            for t in PRED_TRAITS for _ in range(LOCI_PER_TRAIT)]
    models = {t: (TRAIT_MU, lambda old, e=TRAITS[t][1]: old + random.gauss(0, e))
              for t in PRED_TRAITS}
    return Genetics(loci, [CHROM_LEN] * N_CHROM, models, harmful_u * rate_scale)


# ------------------------------------------------------------------ the world

def climate_shift(step, steps, mode):
    if mode == "stable":
        return 0.0
    t = step / steps
    if t < 0.30:
        return 0.0
    if t < 0.45:
        return -15.0 * (t - 0.30) / 0.15
    if t < 0.70:
        return -15.0
    if t < 0.85:
        return -15.0 + 15.0 * (t - 0.70) / 0.15
    return 0.0


def row_temperatures(step, shift, seasons):
    season = math.sin(2 * math.pi * step / YEAR) if seasons else 0.0
    return [30.0 - 40.0 * y / (H - 1) + shift + (2.0 + 10.0 * y / (H - 1)) * season
            for y in range(H)]


def plant_rate(temp):
    return PLANT_RATE * min(1.0, max(0.0, (temp + 5.0) / 30.0))


class Creature:
    __slots__ = ("x", "y", "energy", "age", "rest", "h1", "h2", "w", "male",
                 "asex", "anc", "comfort", "size", "speed", "litter", "colour",
                 "m75", "surf", "imm1", "imm2", "eaten", "mt", "yl")


class Line:
    """One animal's place on a single-parent line of descent.
    mt: the mother-to-child line, like mitochondrial DNA (every child gets
        its mother's; only daughters pass it on).
    yl: the father-to-son line, like the Y chromosome (sons only).
    Each animal gets its own Line pointing up to its parent's, so following
    the pointers from every living animal shows where the lines meet: the
    "mitochondrial Eve" and "Y-chromosomal Adam" of the simulated world.
    Lines of animals that left no descendants on that line are forgotten
    automatically. No random numbers are used, so runs are unchanged."""
    __slots__ = ("up", "step", "fid")

    def __init__(self, up, step, fid):
        self.up, self.step, self.fid = up, step, fid


def line_meeting(nodes):
    """The most recent Line that every given Line descends from (None if the
    lines go back to different founders), and the average number of
    generations from the given animals back to it."""
    nodes = [n for n in nodes if n is not None]
    if not nodes:
        return None, 0.0
    heap, seen, k = [], set(), 0
    for n in nodes:
        if id(n) not in seen:
            seen.add(id(n))
            heap.append((-n.step, k, n))
            k += 1
    heapq.heapify(heap)
    while len(heap) > 1:                     # replace the youngest by its parent
        _, _, n = heapq.heappop(heap)
        if n.up is None:
            return None, 0.0
        if id(n.up) not in seen:
            seen.add(id(n.up))
            heapq.heappush(heap, (-n.up.step, k, n.up))
            k += 1
    top = heap[0][2]
    gens = 0
    for n in nodes:
        while n is not top:
            n = n.up
            gens += 1
    return top, gens / len(nodes)


class Predator:
    __slots__ = ("x", "y", "energy", "age", "rest", "full", "h1", "h2", "male",
                 "comfort", "size", "speed", "m75", "surf", "born_step", "searched")


def make_predator(world, x, y, energy, h1, h2, male):
    p = Predator()
    p.x, p.y, p.energy, p.age, p.rest, p.full = x, y, energy, 0, 0, 0
    p.h1, p.h2, p.male = h1, h2, male
    p.born_step = None            # set for predators born in the world; None = founder
    p.searched = False            # True in a step where he searched for mates
    g = {t: sum(h1[0][i] + h2[0][i] for i in idx) for t, idx in world.pred_idx.items()}
    p.comfort = PRED_TRAITS["comfort"] + g["comfort"] + random.gauss(0, TRAITS["comfort"][2])
    p.size = math.exp(PRED_TRAITS["size"] + g["size"] + random.gauss(0, TRAITS["size"][2]))
    p.speed = max(0.0, PRED_TRAITS["speed"] + g["speed"] + random.gauss(0, TRAITS["speed"][2]))
    p.m75, p.surf = p.size ** 0.75, p.size ** (2 / 3)
    return p


def catch_chance(pred, prey):
    """Faster prey escape more often; prey much bigger than the predator
    are hard to bring down (why adult elephants are rarely hunted).
    With PRED_CATCH = 0.35: equal speed and equal size -> 17.5%;
    a starting predator (size 1.5, speed 1.2) on a starting prey
    (size 1, speed 1) -> about 32%; slow tiny prey -> up to 70%."""
    run = 1 / (1 + math.exp(2.0 * (prey.speed - pred.speed)))
    fight = 1 / (1 + (prey.size / pred.size) ** 3)
    return PRED_CATCH * 2 * run * fight


def make_creature(world, x, y, energy, h1, h2, w, male, asex, anc):
    c = Creature()
    c.x, c.y, c.energy, c.age, c.rest = x, y, energy, 0, 0
    c.h1, c.h2, c.w, c.male, c.asex, c.anc = h1, h2, w, male, asex, anc
    c.eaten = False
    a1, a2 = h1[0], h2[0]
    g = {t: sum(a1[i] + a2[i] for i in idx) for t, idx in world.trait_idx.items()}
    c.comfort = TRAITS["comfort"][0] + g["comfort"] + random.gauss(0, TRAITS["comfort"][2])
    c.size = math.exp(g["size"] + random.gauss(0, TRAITS["size"][2]))
    c.speed = max(0.0, TRAITS["speed"][0] + g["speed"] + random.gauss(0, TRAITS["speed"][2]))
    c.litter = TRAITS["litter"][0] + g["litter"] + random.gauss(0, TRAITS["litter"][2])
    c.colour = g["colour"] + random.gauss(0, TRAITS["colour"][2])
    c.m75 = c.size ** 0.75               # Kleiber's law
    c.surf = c.size ** (2 / 3)           # skin area
    imm = world.immune_idx
    c.imm1 = tuple(a1[i] for i in imm)
    c.imm2 = tuple(a2[i] for i in imm)
    c.mt = c.yl = None
    return c


class Diag:
    """Observe-only counters for diagnosing predator decline.

    It never calls the random number generator and never changes an animal,
    so a run gives exactly the same results with or without it. Counters are
    summed over windows of `window` steps; at the end of each window one row
    is stored, with population snapshots taken at that moment."""

    def __init__(self, window):
        self.window, self.rows, self.c = window, [], {}

    def add(self, key, value=1):
        self.c[key] = self.c.get(key, 0) + value

    def finish(self, step, world):
        """Save the last, partial window (call once when a run stops)."""
        if self.c:
            self.end_step(step, world, force=True)

    def end_step(self, step, world, force=False):
        if step % self.window and not force:
            return
        row = {"step": step}
        row.update(self.c)
        pr, prey = world.preds, world.pop
        row["prey"] = len(prey)
        row["predators"] = len(pr)
        row["pred_adult_f"] = sum(not p.male and p.age >= PRED_MATURE for p in pr)
        row["pred_adult_m"] = sum(p.male and p.age >= PRED_MATURE for p in pr)
        row["pred_juvenile"] = sum(p.age < PRED_MATURE for p in pr)
        if pr:
            n = len(pr)
            row["pred_mean_y"] = sum(p.y for p in pr) / n
            row["pred_mean_energy"] = sum(p.energy for p in pr) / n
            row["pred_mean_fat_cap"] = sum(FAT * p.size for p in pr) / n
            row["pred_mean_speed"] = sum(p.speed for p in pr) / n
            row["pred_mean_size"] = sum(p.size for p in pr) / n
            row["pred_mean_comfort"] = sum(p.comfort for p in pr) / n
        if prey:
            row["prey_mean_y"] = sum(c.y for c in prey) / len(prey)
            row["prey_mean_speed"] = sum(c.speed for c in prey) / len(prey)
            row["prey_mean_size"] = sum(c.size for c in prey) / len(prey)
        self.rows.append(row)
        self.c = {}


class World:
    def __init__(self, args):
        self.args = args
        window = getattr(args, "diagnose", 0)
        self.diag = Diag(window) if window else None
        self.gen = build_genetics(dmi=getattr(args, "dmi", False))  # --mutation: per gamete
        self.trait_idx = {t: self.gen.index[t] for t in TRAITS}
        self.immune_idx = self.gen.index["immune"]
        self.neutral_idx = self.gen.index["neutral"]
        self.food = [[MAX_FOOD] * W for _ in range(H)]
        self.loads = {}          # (region) -> {immune type: parasite load}
        self.births = self.deaths = self.miscarried = 0
        self.no_mate = self.rejected = 0
        # matings after the barrier starts, by PEDIGREE lineage (anc < 0.5 = west):
        # (same-lineage, cross-lineage) counts of matings, births, miscarriages
        self.lineage = {"same": [0, 0, 0], "cross": [0, 0, 0]}
        self.death_ages = []
        self.barrier_on = False
        self.barrier_started = False
        self.pop = [self.founder(i) for i in range(args.start)]
        self.preds, self.kills, self.pred_births = [], 0, 0
        self.scent = {}          # female scent per patch (only with --mate-search)
        cover_map = random.Random(777)            # same hiding places every run
        self.cover = {(x, y) for x in range(W) for y in range(H)
                      if cover_map.random() < COVER_FRAC}
        if args.predators:
            self.pgen = build_predator_genetics()
            self.pred_idx = {t: self.pgen.index[t] for t in PRED_TRAITS}

    def release_predators(self):
        """Predators arrive (e.g. across a land bridge) where the prey live."""
        for i in range(PRED_COUNT):
            home = random.choice(self.pop)
            haps = [self.pgen.haplotype(
                [random.gauss(0, 0.5 * TRAITS[t][1] / math.sqrt(LOCI_PER_TRAIT))
                 for t in self.pgen.names]) for _ in range(2)]
            self.preds.append(make_predator(self, home.x, home.y, 4.0, haps[0], haps[1],
                                            i % 2 == 1))

    # ---------------------------------------------- male mate search (round 4)
    def update_scent(self):
        """scent_new = retention x scent_old + adult females in the patch now.
        No diffusion; old scent stays after females move or die."""
        keep = getattr(self.args, "scent_retention", SCENT_RETENTION)
        scent = {k: v * keep for k, v in self.scent.items() if v * keep > 1e-6}
        for p in self.preds:
            if not p.male and p.age >= PRED_MATURE:
                scent[(p.x, p.y)] = scent.get((p.x, p.y), 0.0) + 1.0
        self.scent = scent

    def female_near(self, p, pred_cell):
        """Is any adult female (in any state) within 1 patch, on his side?"""
        return any(not q.male and q.age >= PRED_MATURE and self.same_side(p.x, q.x)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                   for q in pred_cell.get((p.x + dx, p.y + dy), ()))

    def wants_to_search(self, p, pred_cell):
        """Fixed rule: adult male, well fed, no adult female within 1 patch.
        (Handling a kill is checked before this is called.)"""
        return (p.male and p.age >= PRED_MATURE and p.energy > 4.0 * p.m75
                and not self.female_near(p, pred_cell))

    def search_move(self, p, reach, pred_cell):
        """One search step: sample own patch + LOOK random patches in reach,
        go to the one with most (frozen) scent; no attack this step."""
        scent = self.scent
        bx, by = p.x, p.y
        best = scent.get((p.x, p.y), 0.0)
        first_valid = None
        for _ in range(LOOK):
            nx = p.x + random.randint(-reach, reach)
            ny = p.y + random.randint(-reach, reach)
            if 0 <= nx < W and 0 <= ny < H and not self.sea(nx) and self.same_side(p.x, nx):
                if first_valid is None:
                    first_valid = (nx, ny)
                s = scent.get((nx, ny), 0.0)
                if s > best:                      # ties keep the earlier candidate
                    bx, by, best = nx, ny, s
        if best <= SCENT_MIN:                     # no scent signal: random sampled patch
            bx, by = first_valid if first_valid else (p.x, p.y)
        moved = math.hypot(bx - p.x, by - p.y)
        if moved > reach * math.sqrt(2) + 1e-9 or not self.same_side(p.x, bx) or self.sea(bx):
            raise RuntimeError("search move broke a physical constraint")
        pred_cell[(p.x, p.y)].remove(p)
        p.x, p.y = bx, by
        pred_cell.setdefault((p.x, p.y), []).append(p)
        p.searched = True
        d = self.diag
        if d:
            d.add("search_steps")                 # = hunting opportunities forgone
            d.add("search_distance", moved)
            d.add("search_energy", 0.05 * moved * p.m75)
            if best <= SCENT_MIN:
                d.add("search_no_scent")
        return moved

    def hunt_step(self, temps, prey_cell):
        """Phase 1: every predator moves, hunts and pays its costs.
        Breeding comes later (breed_predators), once we know who is alive."""
        random.shuffle(self.preds)
        pred_cell = {}
        for p in self.preds:
            pred_cell.setdefault((p.x, p.y), []).append(p)
        alive = []
        d = self.diag                     # observe-only counters (or None)
        search_on = getattr(self.args, "mate_search", False)
        if search_on:
            self.update_scent()           # frozen for the rest of this phase
        for p in self.preds:
            if random.random() < GOMPERTZ_A * math.exp(GOMPERTZ_B * p.age):
                pred_cell[(p.x, p.y)].remove(p)            # died: no longer a rival
                if d:
                    d.add("death_ageing")
                    if p.born_step is not None and p.age < PRED_MATURE:
                        d.add("cohort_died_juvenile")
                continue
            moved = 0.0
            p.searched = False
            if not p.full:     # same random draw, same moment as before round 4
                reach = int(p.speed) + (1 if random.random() < p.speed % 1 else 0)
            if p.full:
                p.full -= 1                                # still eating
                if d:
                    d.add("handling_steps")
            elif search_on and self.wants_to_search(p, pred_cell):
                moved = self.search_move(p, reach, pred_cell)   # instead of hunting
            else:
                if d:
                    d.add("hunting_steps")
                bx, by = p.x, p.y
                best = len(prey_cell.get((p.x, p.y), ()))
                for _ in range(LOOK):                      # look for prey
                    nx = p.x + random.randint(-reach, reach)
                    ny = p.y + random.randint(-reach, reach)
                    if 0 <= nx < W and 0 <= ny < H and not self.sea(nx) \
                            and self.same_side(p.x, nx):
                        n = len(prey_cell.get((nx, ny), ()))
                        if n > best:
                            bx, by, best = nx, ny, n
                moved = math.hypot(bx - p.x, by - p.y)
                pred_cell[(p.x, p.y)].remove(p)            # keep the rival map current
                p.x, p.y = bx, by
                pred_cell.setdefault((p.x, p.y), []).append(p)
                here = [c for c in prey_cell.get((p.x, p.y), ()) if not c.eaten]
                if d and here:
                    d.add("prey_present")
                if (p.x, p.y) in self.cover:      # the first few are safely hidden
                    here = here[COVER_SLOTS:]
                    if d and not here and prey_cell.get((p.x, p.y)):
                        d.add("prey_all_hidden")
                # Other predators nearby get in the way and scare prey off
                # (interference, territories).
                r = INTERFERE
                rivals = sum(q is not p for dx in range(-r, r + 1) for dy in range(-r, r + 1)
                             for q in pred_cell.get((p.x + dx, p.y + dy), ()))
                if here:
                    prey = random.choice(here)
                    chance = catch_chance(p, prey) / (1 + max(0, rivals))
                    if d:
                        d.add("attacks")
                        d.add("catch_chance_sum", chance)
                        d.add("rivals_sum", rivals)
                    if random.random() < chance:
                        prey.eaten = True
                        self.kills += 1
                        gain = PRED_GAIN * (BODY_ENERGY * prey.size + max(0.0, prey.energy))
                        before = p.energy
                        p.energy += gain
                        p.energy = min(p.energy, FAT * p.size)
                        p.full = HANDLING
                        if d:
                            d.add("kills")
                            d.add("energy_gain_offered", gain)
                            d.add("energy_gain_kept", p.energy - before)
            # Energy costs. Summed in the same order as before, so the
            # numbers are bit-for-bit identical with or without diagnostics.
            meta = 0.10 * p.m75
            stress = HEAT_COST * abs(temps[p.y] - p.comfort) * p.surf
            walk = 0.05 * moved * p.m75
            muscle = SPEED_COST * p.speed * p.m75
            p.energy -= (meta + stress + walk + muscle)
            if d:
                d.add("cost_metabolism", meta)
                d.add("cost_temperature", stress)
                d.add("cost_movement", walk)
                d.add("cost_speed", muscle)
                d.add("predator_steps")
            p.age += 1
            if p.rest:
                p.rest -= 1
            if p.energy <= 0:
                pred_cell[(p.x, p.y)].remove(p)            # starved
                if d:
                    # Definition: an animal "reaches maturity" only by SURVIVING
                    # the step in which its age becomes PRED_MATURE. Dying in
                    # that step (age now == PRED_MATURE) counts as juvenile.
                    juvenile = p.age <= PRED_MATURE
                    d.add("death_starvation")
                    d.add("death_starvation_juvenile" if juvenile
                          else "death_starvation_adult")
                    if p.born_step is not None and juvenile:
                        d.add("cohort_died_juvenile")
                continue
            if d and p.age == PRED_MATURE:
                d.add("reached_maturity")              # includes founders
                if p.born_step is not None:
                    d.add("cohort_matured")            # born here, reached maturity
            alive.append(p)
        self.preds = alive

    def breed_predators(self, step=0):
        """Phase 3: surviving predators breed. Territories and mates are
        looked up among LIVING predators at their CURRENT positions."""
        pred_cell = {}
        for p in self.preds:
            pred_cell.setdefault((p.x, p.y), []).append(p)
        rate = self.args.mutation
        mate_r = getattr(self.args, "mate_radius", PRED_MATE_RADIUS)
        born = []
        d = self.diag
        living = {id(p) for p in self.preds} if d else None
        adult_males = [m for m in self.preds if m.male and m.age >= PRED_MATURE] if d else None
        if d:      # encounters: after everyone moved and survived, before breeding
            for m in self.preds:
                if m.searched:
                    d.add("searchers_alive")
                    if self.female_near(m, pred_cell):
                        d.add("search_encounters")
        for p in self.preds:
            if d and not p.male:          # why each female did or did not breed
                if p.age < PRED_MATURE:
                    d.add("female_immature")
                elif p.rest:
                    d.add("female_resting")
                elif p.energy <= 4.0 * p.m75:
                    d.add("female_low_energy")
            if not p.male and p.age >= PRED_MATURE and not p.rest and p.energy > 4.0 * p.m75:
                rivals = [m for dx in range(-TERRITORY, TERRITORY + 1)
                          for dy in range(-TERRITORY, TERRITORY + 1)
                          for m in pred_cell.get((p.x + dx, p.y + dy), ())
                          if m is not p and not m.male and m.age >= PRED_MATURE
                          and self.same_side(p.x, m.x)]
                if rivals:
                    if d:
                        d.add("female_no_territory")
                    continue               # no territory of her own: no young
                males = [m for dx in range(-mate_r, mate_r + 1)
                         for dy in range(-mate_r, mate_r + 1)
                         for m in pred_cell.get((p.x + dx, p.y + dy), ())
                         if m.male and m.age >= PRED_MATURE and self.same_side(p.x, m.x)]
                if not males:
                    if d:
                        d.add("female_no_male")
                        reachable = [m for m in adult_males if self.same_side(p.x, m.x)]
                        if reachable:   # males exist, just out of range
                            d.add("female_no_male_in_radius")
                            d.add("nearest_male_distance_sum",
                                  min(max(abs(m.x - p.x), abs(m.y - p.y)) for m in reachable))
                        else:           # no mature male in the whole population
                            d.add("female_no_male_anywhere")
                    continue
                mate = random.choice(males)
                if d:
                    d.add("female_bred")
                    if mate.searched:
                        d.add("matings_with_searcher")
                    if id(mate) not in living or max(abs(mate.x - p.x), abs(mate.y - p.y)) > mate_r:
                        d.add("invalid_predator_mate")
                give = 0.5 * p.energy
                p.energy -= give
                p.rest = PRED_REST
                if d:
                    d.add("energy_to_litters", give)
                for _ in range(PRED_LITTER):
                    h1 = self.pgen.gamete(p.h1, p.h2, rate)
                    h2 = self.pgen.gamete(mate.h1, mate.h2, rate)
                    if d:
                        d.add("offspring_attempted")
                    if random.random() > self.pgen.viability(h1, h2) * self.pgen.fixed_w:
                        if d:
                            d.add("offspring_embryo_lost")
                        continue
                    kid = make_predator(self, p.x, p.y, give / PRED_LITTER,
                                        h1, h2, random.random() < 0.5)
                    kid.born_step = step
                    born.append(kid)
                    self.pred_births += 1
                    if d:
                        d.add("offspring_born")
        self.preds += born

    def founder(self, i):
        """Starting animals: a natural population already has some variety."""
        gen = self.gen

        def hap():
            a = [0.0] * len(gen.names)
            for t, idx in self.trait_idx.items():
                for j in idx:
                    a[j] = random.gauss(0, 0.5 * TRAITS[t][1] / math.sqrt(LOCI_PER_TRAIT))
            for j in self.neutral_idx:
                a[j] = random.randrange(1, 6)
            for j in self.immune_idx:
                a[j] = random.randrange(IMMUNE_ALLELES)
            return gen.haplotype(a)

        male = self.args.sexes and i % 2 == 1
        if self.args.start <= FEW_FOUNDERS:
            # A few founders (--start 2: one first pair) begin together on one
            # patch, so that they can find each other. They carry no harmful
            # mutations, and their 4 sets of genes (2 each) are all the
            # variety the population starts with.
            x, y = W // 2, 2
        else:
            x, y = random.randrange(W), random.randrange(0, 6)
        c = make_creature(self, x, y, 3.0, hap(), hap(), 1.0, male, False, 0.5)
        c.mt = Line(None, 0, i)
        c.yl = Line(None, 0, i) if male else None
        return c

    # -------------------------------------------------- barrier (sea)
    def sea(self, x):
        return self.barrier_on and x == W // 2

    def same_side(self, x1, x2):
        return not self.barrier_on or (x1 < W // 2) == (x2 < W // 2)

    # -------------------------------------------------- parasites
    @staticmethod
    def region(c):
        return (c.x // REGION, c.y // REGION)

    def infection(self, c):
        load = self.loads.get(self.region(c))
        if not load:
            return 0.0
        l1, l2 = load.get(c.imm1, 0.0), load.get(c.imm2, 0.0)
        return 0.5 * (l1 / (l1 + PARASITE_HALF) + l2 / (l2 + PARASITE_HALF))

    def update_parasites(self):
        hosts = {}
        for c in self.pop:
            r = hosts.setdefault(self.region(c), {})
            r[c.imm1] = r.get(c.imm1, 0.0) + 0.5
            r[c.imm2] = r.get(c.imm2, 0.0) + 0.5
        n_near = IMMUNE_LOCI * (IMMUNE_ALLELES - 1)
        new = {}
        for reg in set(self.loads) | set(hosts):
            load, here = self.loads.get(reg, {}), hosts.get(reg, {})
            rx, ry = reg
            nbrs = [(rx + dx, ry + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if 0 <= rx + dx < (W + REGION - 1) // REGION
                    and 0 <= ry + dy < (H + REGION - 1) // REGION]
            out = new.setdefault(reg, {})
            for g in set(load) | set(here):
                L, n = load.get(g, 0.0), here.get(g, 0.0)
                made = PARASITE_GROWTH * n * L / (L + PARASITE_HALF) + (PARASITE_SEED if n else 0)
                out[g] = out.get(g, 0.0) + L * (1 - PARASITE_DECAY - PARASITE_SPREAD
                                                - PARASITE_MOVE) + made
                if L > 0.01:
                    share = L * PARASITE_SPREAD / n_near
                    for i in range(IMMUNE_LOCI):
                        for a in range(IMMUNE_ALLELES):
                            if a != g[i]:
                                h = g[:i] + (a,) + g[i + 1:]
                                out[h] = out.get(h, 0.0) + share
                    for nb in nbrs:
                        dst = new.setdefault(nb, {})
                        dst[g] = dst.get(g, 0.0) + L * PARASITE_MOVE / len(nbrs)
        self.loads = {r: {g: v for g, v in d.items() if v > 0.01} for r, d in new.items()}

    # -------------------------------------------------- one animal, one step
    def live(self, c, temps):
        if random.random() < GOMPERTZ_A * math.exp(GOMPERTZ_B * c.age):
            return False                                   # old age / accident
        reach = int(c.speed) + (1 if random.random() < c.speed % 1 else 0)
        food = self.food
        fear = FEAR if self.preds else 1.0
        cover = self.cover

        def value(x, y):
            return food[y][x] * (fear if (x, y) in cover else 1.0)

        bx, by, best = c.x, c.y, value(c.x, c.y)
        if reach:
            for _ in range(LOOK):                          # look at a few patches
                nx = c.x + random.randint(-reach, reach)
                ny = c.y + random.randint(-reach, reach)
                if 0 <= nx < W and 0 <= ny < H and not self.sea(nx) \
                        and self.same_side(c.x, nx):
                    v = value(nx, ny)
                    if v > best:
                        bx, by, best = nx, ny, v
        moved = math.hypot(bx - c.x, by - c.y)
        c.x, c.y = bx, by

        grown = 0.3 + 0.7 * min(1.0, c.age / MATURE)       # young eat less
        bite = min(food[c.y][c.x], 0.9 * c.m75 * grown)
        food[c.y][c.x] -= bite
        # Fat reserves scale with body mass, but burning them scales with
        # size^0.75 - so big animals last longer through a hungry winter.
        c.energy = min(c.energy + bite, FAT * c.size)

        # Heat flows in or out through the skin in proportion to the
        # temperature gap (Newton's law of cooling). Making or shedding that
        # heat costs energy. Skin area grows slower than mass, so a big body
        # pays less per kilo - in the cold AND in the heat.
        stress = HEAT_COST * abs(temps[c.y] - c.comfort) * c.surf
        sick = self.args.virulence * self.infection(c) if self.args.parasites else 0.0
        c.energy -= (0.10 * c.m75 + stress + 0.05 * moved * c.m75 + sick
                     + SPEED_COST * c.speed * c.m75)
        c.age += 1
        if c.rest:
            c.rest -= 1
        return c.energy > 0

    def find_mate(self, c, by_cell):
        nearby = [m for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                  for m in by_cell.get((c.x + dx, c.y + dy), ())
                  if m is not c and m.age >= MATURE and not m.asex
                  and (m.male or not self.args.sexes) and self.same_side(c.x, m.x)]
        if not nearby:
            self.no_mate += 1
            return None
        if self.args.choosy <= 0:
            return random.choice(nearby)
        random.shuffle(nearby)
        sd2 = 2 * self.args.choosy ** 2
        for m in nearby:
            if random.random() < math.exp(-(m.colour - c.colour) ** 2 / sd2):
                return m
        self.rejected += 1
        return None

    def breed(self, c, mate, step):
        gen, rate = self.gen, self.args.mutation   # scales ALL kinds of mutation
        n = max(1, min(8, round(c.litter)))
        give = 0.5 * c.energy
        c.energy -= give
        c.rest = REST
        kids = []
        clone_ok = self.args.compete and step >= CLONE_START
        for _ in range(n):
            if mate is None:                                  # asexual: a copy
                h1, h2 = gen.copy(c.h1, rate), gen.copy(c.h2, rate)
            else:
                h1, h2 = gen.gamete(c.h1, c.h2, rate), gen.gamete(mate.h1, mate.h2, rate)
            w = gen.viability(h1, h2)
            if gen.dmi_pairs:              # Dobzhansky-Muller incompatibilities
                w *= dmi_factor(h1[0], h2[0], gen.dmi_pairs)
            if random.random() > w * gen.fixed_w:
                self.miscarried += 1
                continue
            male = self.args.sexes and not c.asex and random.random() < 0.5
            asex = c.asex or (clone_ok and not male and random.random() < CLONE_CHANCE)
            anc = c.anc if mate is None else (c.anc + mate.anc) / 2
            kid = make_creature(self, c.x, c.y, give / n, h1, h2, w, male, asex, anc)
            kid.mt = Line(c.mt, step, c.mt.fid)               # mother's line
            if male and mate is not None and mate.yl is not None:
                kid.yl = Line(mate.yl, step, mate.yl.fid)     # father's line
            kids.append(kid)
            self.births += 1
        return kids

    # -------------------------------------------------- bottlenecks
    def ark(self, step):
        """--noah STEP: a flood that only an Ark survives. On board: one
        father ("Noah"), up to 3 of his grown sons, and one unrelated grown
        woman for each son (not the sons' mother or sister). Everyone else
        dies."""
        pop = self.pop
        grown = [c for c in pop if c.age >= MATURE]
        sons_of = {}
        for c in grown:
            if c.male and c.yl is not None and c.yl.up is not None:
                sons_of.setdefault(id(c.yl.up), []).append(c)
        fathers = [c for c in grown if c.male and id(c.yl) in sons_of]
        if not fathers:
            print(f"\nStep {step}: no grown man with a grown son; no Ark.")
            return
        most = max(len(sons_of[id(f.yl)]) for f in fathers)
        noah = random.choice([f for f in fathers if len(sons_of[id(f.yl)]) == most])
        sons = sons_of[id(noah.yl)]
        sons = random.sample(sons, min(3, len(sons)))
        mothers = {id(s.mt.up) for s in sons}
        # not the sons' mother or their sisters by her (half-sisters by Noah
        # cannot be told apart: a daughter carries no father-line)
        women = [c for c in grown if not c.male and id(c.mt) not in mothers
                 and id(c.mt.up) not in mothers]
        wives = random.sample(women, min(len(sons), len(women)))
        ark = [noah] + sons + wives
        for c in ark:
            c.x, c.y = noah.x, noah.y
        self.deaths += len(pop) - len(ark)
        self.pop = ark
        print(f"\nStep {step}: THE ARK. Of {len(pop)} animals, {len(ark)} survive:"
              f" Noah, {len(sons)} of his sons and {len(wives)} wives for them.")

    def squeeze(self, step, n):
        """--bottleneck STEP,N: only N grown animals survive (half of them
        male), brought together on one patch."""
        grown = [c for c in self.pop if c.age >= MATURE] or self.pop
        males = [c for c in grown if c.male]
        females = [c for c in grown if not c.male]
        k = min(n // 2, len(males)) if self.args.sexes else 0
        keep = random.sample(males, k) + random.sample(females, min(n - k, len(females)))
        for c in keep:
            c.x, c.y = keep[0].x, keep[0].y
        print(f"\nStep {step}: BOTTLENECK. Of {len(self.pop)} animals, {len(keep)} survive.")
        self.deaths += len(self.pop) - len(keep)
        self.pop = keep

    # -------------------------------------------------- the whole world, one step
    def step(self, step):
        a = self.args
        shift = climate_shift(step, a.steps, a.climate)
        temps = row_temperatures(step, shift, a.seasons)
        if a.barrier:
            on = a.barrier[0] * a.steps <= step < a.barrier[1] * a.steps
            if on and not self.barrier_started:      # tag each side's ancestry
                self.barrier_started = True
                for c in self.pop:
                    c.anc = 0.0 if c.x < W // 2 else 1.0
            self.barrier_on = on
        for y in range(H):
            r = plant_rate(temps[y])
            row = self.food[y]
            for x in range(W):
                if self.sea(x):
                    row[x] = 0.0
                    continue
                f = row[x]
                row[x] = min(MAX_FOOD, f + r * max(f, 1.0) * (1 - f / MAX_FOOD))

        # Who feeds first: bigger animals usually win contests over food
        # (a pecking order), but luck plays a part.
        self.pop.sort(key=lambda c: -c.size * math.exp(random.gauss(0, CONTEST)))
        # Phase 1: predators hunt prey where the prey are right now.
        by_cell = {}
        if a.predators:
            for c in self.pop:
                by_cell.setdefault((c.x, c.y), []).append(c)
            if step == PRED_START:
                self.release_predators()
            if self.preds:
                self.hunt_step(temps, by_cell)
        # Phase 2: prey move, eat and pay their costs. Some die.
        survivors = []
        for c in self.pop:
            if c.eaten:
                self.deaths += 1
                continue
            if not self.live(c, temps):
                self.deaths += 1
                self.death_ages.append(c.age)
                continue
            survivors.append(c)
        # Phase 3: breeding. Mates are looked up among LIVING animals at
        # their CURRENT positions (a fresh map, built after everyone moved).
        if self.preds:
            self.breed_predators(step)
        mates = {}
        if a.sexual:
            for c in survivors:
                mates.setdefault((c.x, c.y), []).append(c)
        newborn = []
        d = self.diag
        living = {id(c) for c in survivors} if d else None
        for c in survivors:
            if (not c.male and c.age >= MATURE and not c.rest
                    and c.energy > 4.0 * c.m75):
                mate = None
                if a.sexual and not c.asex:
                    mate = self.find_mate(c, mates)
                    if mate is None:
                        continue
                    if d:
                        d.add("prey_matings")
                        if id(mate) not in living or mate.eaten \
                                or max(abs(mate.x - c.x), abs(mate.y - c.y)) > 1:
                            d.add("invalid_prey_mate")
                if self.barrier_started and mate is not None:   # bookkeeping only
                    rec = self.lineage["same" if (c.anc < 0.5) == (mate.anc < 0.5) else "cross"]
                    b0, m0 = self.births, self.miscarried
                    newborn.extend(self.breed(c, mate, step))
                    rec[0] += 1
                    rec[1] += self.births - b0
                    rec[2] += self.miscarried - m0
                else:
                    newborn.extend(self.breed(c, mate, step))
        self.pop = survivors + newborn
        if getattr(a, "noah", 0) and step == a.noah:
            self.ark(step)
        neck = getattr(a, "bottleneck", None)
        if neck and step == neck[0]:
            self.squeeze(step, neck[1])
        if d:
            d.end_step(step, self)
        if a.parasites:
            self.update_parasites()
        if step % 100 == 0 and self.pop:
            haps = [h for c in self.pop for h in (c.h1, c.h2)]
            fixed = self.gen.tidy(haps)
            if fixed:
                for c in self.pop:
                    c.h1 = Genetics.strip(c.h1, fixed)
                    c.h2 = Genetics.strip(c.h2, fixed)
            if self.preds:
                fixed = self.pgen.tidy([h for p in self.preds for h in (p.h1, p.h2)])
                if fixed:
                    for p in self.preds:
                        p.h1 = Genetics.strip(p.h1, fixed)
                        p.h2 = Genetics.strip(p.h2, fixed)
        return shift, temps


# ------------------------------------------------------------------ measuring

def neutral_stats(world, groups):
    """Observed heterozygosity per group, and Fst between groups (Nei's Gst)."""
    idx = world.neutral_idx
    groups = [g for g in groups if len(g) >= 2]
    if not groups:
        return [], 0.0
    ho = [sum(c.h1[0][i] != c.h2[0][i] for c in g for i in idx) / (len(g) * len(idx))
          for g in groups]
    if len(groups) < 2:
        return ho, 0.0
    fst = []
    for i in idx:
        freqs = []
        for g in groups:
            f = {}
            for c in g:
                f[c.h1[0][i]] = f.get(c.h1[0][i], 0) + 1
                f[c.h2[0][i]] = f.get(c.h2[0][i], 0) + 1
            freqs.append({k: v / (2 * len(g)) for k, v in f.items()})
        hs = sum(1 - sum(p * p for p in f.values()) for f in freqs) / len(freqs)
        alleles = set().union(*freqs)
        mean = {k: sum(f.get(k, 0) for f in freqs) / len(freqs) for k in alleles}
        ht = 1 - sum(p * p for p in mean.values())
        if ht > 0:
            fst.append((ht - hs) / ht)
    return ho, (sum(fst) / len(fst) if fst else 0.0)


def correlation(xs, ys):
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx = sum((a - mx) ** 2 for a in xs)
    syy = sum((b - my) ** 2 for b in ys)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else 0.0


ZONES = [("South (warm)", 0, 10), ("Middle", 10, 20), ("North (cold)", 20, 30)]


def lines_of_descent(world):
    """Where the mother-lines and the father-lines of the living meet."""
    pop = world.pop
    out = {}
    for key, nodes in (("mt", [c.mt for c in pop]),
                       ("y", [c.yl for c in pop if c.male])):
        top, gens = line_meeting(nodes)
        out[key] = (top, gens, len({n.fid for n in nodes if n is not None}))
    return out


def lines_text(world, step):
    if not world.pop:
        return ""
    parts = []
    for key, name in (("mt", "Mother-lines ('mitochondrial Eve')"),
                      ("y", "father-lines ('Y-chromosomal Adam')")):
        top, gens, left = lines_of_descent(world)[key]
        if key == "y" and not world.args.sexes:
            continue
        if top is None:
            parts.append(f"{name}: not met yet, {left} founders' lines left")
        elif top.up is None and top.step == 0:
            parts.append(f"{name}: meet in founder {top.fid} (step 0, "
                         f"{gens:.0f} generations back)")
        else:
            parts.append(f"{name}: meet in an animal born at step {top.step}"
                         f" ({step - top.step} steps, {gens:.0f} generations back)")
    return "  " + ";\n  ".join(parts)


def summary(world):
    pop = world.pop
    zones = [[c for c in pop if a <= c.y < b] for _, a, b in ZONES]
    _, fst = neutral_stats(world, zones)
    ho, _ = neutral_stats(world, [pop])
    return {
        "pop": len(pop),
        "size_lat": correlation([c.y for c in pop], [math.log(c.size) for c in pop]),
        "comfort_lat": correlation([c.y for c in pop], [c.comfort for c in pop]),
        "fst": fst,
        "ho": ho[0] if ho else 0.0,
        "load": sum(len(p) for c in pop for h in (c.h1, c.h2) for p in h[1]) / max(1, len(pop)),
        "asex": sum(c.asex for c in pop) / max(1, len(pop)),
        "litter": sum(c.litter for c in pop) / max(1, len(pop)),
        "size": sum(c.size for c in pop) / max(1, len(pop)),
        "speed": sum(c.speed for c in pop) / max(1, len(pop)),
        "preds": len(world.preds),
        "lines": lines_of_descent(world) if pop else None,
    }


def report(world, step, shift, temps):
    pop, a = world.pop, world.args
    line = f"\nStep {step:5d}   climate {shift:+5.1f} C   population {len(pop)}"
    if a.sexes:
        line += f"   ({sum(c.male for c in pop)} males)"
    if a.compete:
        line += f"   asexual {sum(c.asex for c in pop)}"
    print(line)
    zones = [[c for c in pop if lo <= c.y < hi] for _, lo, hi in ZONES]
    ho, fst = neutral_stats(world, zones)
    extra = f"  DNA markers: diversity {neutral_stats(world, [pop])[0][0]:.2f}" if pop else ""
    extra += f"   difference between zones (Fst) {fst:.3f}"
    extra += f"   miscarriages {world.miscarried:,}"
    if a.parasites and pop:
        extra += f"   infected {sum(world.infection(c) for c in pop) / len(pop):4.0%}"
    print(extra)
    print(lines_text(world, step))
    if a.predators and step >= PRED_START:
        pr = world.preds
        if pr:
            n = len(pr)
            print(f"  PREDATORS {n}   comfort {sum(p.comfort for p in pr) / n:.1f} C"
                  f"   size {sum(p.size for p in pr) / n:.2f}"
                  f"   speed {sum(p.speed for p in pr) / n:.2f}"
                  f"   kills so far {world.kills:,}"
                  f"   north half {sum(p.y >= H // 2 for p in pr) / n:.0%}")
        else:
            print(f"  PREDATORS: extinct   (kills before dying out {world.kills:,})")
    print(f"  {'zone':<13}{'temp':>7}{'count':>7}{'comfort':>9}{'size':>7}{'speed':>7}"
          f"{'litter':>8}{'colour':>8}{'harmful':>9}{'viab.':>7}")
    for (name, lo, hi), group in zip(ZONES, zones):
        t = sum(temps[lo:hi]) / (hi - lo)
        if not group:
            print(f"  {name:<13}{t:>6.1f}C{0:>7}")
            continue
        n = len(group)
        load = sum(len(p) for c in group for h in (c.h1, c.h2) for p in h[1]) / n
        print(f"  {name:<13}{t:>6.1f}C{n:>7}"
              f"{sum(c.comfort for c in group) / n:>7.1f} C"
              f"{sum(c.size for c in group) / n:>7.2f}"
              f"{sum(c.speed for c in group) / n:>7.2f}"
              f"{sum(c.litter for c in group) / n:>8.2f}"
              f"{sum(c.colour for c in group) / n:>8.2f}"
              f"{load:>9.1f}{sum(c.w for c in group) / n:>7.2f}")
    if a.barrier and world.barrier_started:
        west = [c for c in pop if c.x < W // 2]
        east = [c for c in pop if c.x >= W // 2]
        _, f_we = neutral_stats(world, [west, east])
        hybrid = sum(0.2 < c.anc < 0.8 for c in pop) / max(1, len(pop))
        state = "SEA (no contact)" if world.barrier_on else "open land"
        print(f"  West/East: {state}   colour west {sum(c.colour for c in west) / max(1, len(west)):+.2f}"
              f"  east {sum(c.colour for c in east) / max(1, len(east)):+.2f}"
              f"   Fst {f_we:.3f}   mixed ancestry {hybrid:.0%}")


# ------------------------------------------------------------------ running

def run(args, seed, quiet=False):
    random.seed(seed)
    world = World(args)
    if not quiet:
        kind = ("asexual" if not args.sexual else
                "hermaphrodite" if not args.sexes else "males and females")
        print(f"Seed {seed}. {args.start} founders in the warm south, a natural "
              "mix of genes. Reproduction: " + kind
              + (" (asexual clones may appear)" if args.compete else "") + ".")
        print(f"Genome: 2 copies of {len(world.gen.names)} genes on {N_CHROM} chromosomes"
              f", about {HARMFUL_U * args.mutation:.2f} new harmful mutations per child.")
    shift, temps = 0.0, row_temperatures(0, 0.0, args.seasons)
    if not quiet:
        report(world, 0, shift, temps)
    for step in range(1, args.steps + 1):
        shift, temps = world.step(step)
        if not world.pop:
            if not quiet:
                print(f"\nStep {step}: every creature died. Extinction.")
            return {"pop": 0, "extinct_at": step}
        if not quiet and (step % args.report == 0 or step == args.steps):
            report(world, step, shift, temps)
    s = summary(world)
    if not quiet:
        print(f"\n{world.births:,} births, {world.miscarried:,} miscarriages, "
              f"{world.deaths:,} deaths.")
        if world.death_ages:
            print(f"Average age at death {sum(world.death_ages) / len(world.death_ages):.1f}"
                  f" steps; harmful mutations that spread to everyone: "
                  f"{world.gen.substitutions} (fitness cost {1 - world.gen.fixed_w:.1%}).")
        if args.sexual:
            print(f"{world.no_mate:,} times a ready female found no mate"
                  + (f"; {world.rejected:,} times she rejected every male nearby."
                     if args.choosy > 0 else "."))
        print("\nPatterns to compare with nature:")
        print(f"  Bergmann's rule (bigger bodies in the cold): size-latitude "
              f"correlation {s['size_lat']:+.2f}"
              + ("  -> yes" if s["size_lat"] > 0.1 else "  -> not seen"))
        print(f"  Comfort cline (lower preferred temperature further north): "
              f"comfort-latitude correlation {s['comfort_lat']:+.2f}"
              + ("  -> cline present" if s["comfort_lat"] < -0.1 else "  -> no cline")
              + " (a cline alone does not prove local adaptation)")
        print(f"  Between-zone genetic differentiation (Fst, neutral markers): {s['fst']:.3f}")
        print(f"  Segregating harmful-allele copies per animal: {s['load']:.1f}"
              " (both copies counted, recessive or not)")
        if args.predators:
            print(f"  Prey: average size {s['size']:.2f}, speed {s['speed']:.2f}"
                  f" (compare with a run without --predators)")
            print(f"  Predators alive {s['preds']}, prey {s['pop']}: "
                  + (f"about 1 predator per {s['pop'] / s['preds']:.0f} prey"
                     if s["preds"] else "the predators died out"))
    s["extinct_at"] = None
    return s


def main():
    global W
    p = argparse.ArgumentParser(description="Evolution without a target, version 3.")
    p.add_argument("--steps", type=int, default=3000)
    p.add_argument("--start", type=int, default=300)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--seeds", type=int, default=0,
                   help="run this many seeds (from --seed on) and print averages")
    p.add_argument("--report", type=int, default=300)
    p.add_argument("--mutation", type=float, default=1.0,
                   help="scales ALL mutation rates: trait, marker, immune and "
                        "harmful (0 = no new mutations, 1 = normal)")
    p.add_argument("--asexual", action="store_true")
    p.add_argument("--hermaphrodite", action="store_true")
    p.add_argument("--compete", action="store_true",
                   help="sexual at first; asexual clones can appear from step 500")
    p.add_argument("--choosy", type=float, default=0.0,
                   help="mate choice by colour (smaller = pickier, 0 = off)")
    p.add_argument("--barrier", type=str, default="",
                   help="sea from fraction A to B of the run, e.g. 0.2,0.8")
    p.add_argument("--predators", action="store_true",
                   help=f"predators that also evolve arrive at step {PRED_START}")
    p.add_argument("--mate-radius", dest="mate_radius", type=int, default=PRED_MATE_RADIUS,
                   help="patches a predator female searches for a mature male "
                        f"(default {PRED_MATE_RADIUS}; territory stays {TERRITORY})")
    p.add_argument("--dmi", action="store_true",
                   help=f"{DMI_PAIRS} Dobzhansky-Muller gene pairs in prey: derived alleles "
                        "at both loci of a pair cut embryo viability (round 6)")
    p.add_argument("--mate-search", dest="mate_search", action="store_true",
                   help="well-fed adult male predators follow female scent instead "
                        "of hunting when no adult female is within 1 patch (round 4)")
    p.add_argument("--scent-retention", dest="scent_retention", type=float,
                   default=SCENT_RETENTION, help="share of scent left after a step")
    p.add_argument("--noah", type=int, default=0,
                   help="at this step a flood: only one father, up to 3 of his "
                        "grown sons and a wife for each son survive")
    p.add_argument("--bottleneck", type=str, default="",
                   help="STEP,N: at STEP only N grown animals survive")
    p.add_argument("--width", type=int, default=W,
                   help=f"map width, west to east (default {W}); more land, more animals")
    p.add_argument("--no-parasites", dest="parasites", action="store_false")
    p.add_argument("--virulence", type=float, default=0.15)
    p.add_argument("--no-seasons", dest="seasons", action="store_false")
    p.add_argument("--climate", choices=["iceage", "stable"], default="iceage")
    args = p.parse_args()
    if args.asexual and (args.hermaphrodite or args.compete):
        p.error("--asexual cannot be combined with --hermaphrodite or --compete")
    args.sexual = not args.asexual
    args.sexes = args.sexual and not args.hermaphrodite
    if args.barrier:
        try:
            a, b = (float(v) for v in args.barrier.split(","))
        except ValueError:
            p.error("--barrier needs two fractions, e.g. 0.2,0.8")
        args.barrier = (a, b)
    if args.bottleneck:
        try:
            a, b = (int(v) for v in args.bottleneck.split(","))
        except ValueError:
            p.error("--bottleneck needs a step and a number, e.g. 1500,8")
        args.bottleneck = (a, b)
    W = args.width

    if not args.seeds:
        run(args, args.seed)
        return
    rows = []
    print(f"{'seed':>5}{'pop':>6}{'extinct':>9}{'size~lat':>10}{'comf~lat':>10}"
          f"{'Fst':>7}{'divers.':>8}{'harmful':>8}{'litter':>8}{'asex':>6}"
          f"{'size':>6}{'speed':>6}{'preds':>6}")
    for seed in range(args.seed, args.seed + args.seeds):
        s = run(args, seed, quiet=True)
        rows.append(s)
        if s["extinct_at"]:
            print(f"{seed:>5}{0:>6}{s['extinct_at']:>9}")
        else:
            print(f"{seed:>5}{s['pop']:>6}{'-':>9}{s['size_lat']:>+10.2f}"
                  f"{s['comfort_lat']:>+10.2f}{s['fst']:>7.3f}{s['ho']:>8.2f}"
                  f"{s['load']:>8.1f}{s['litter']:>8.2f}{s['asex']:>6.0%}"
                  f"{s['size']:>6.2f}{s['speed']:>6.2f}{s['preds']:>6}")
    alive = [r for r in rows if not r["extinct_at"]]
    print(f"\n{len(rows) - len(alive)} of {len(rows)} runs went extinct.")
    if alive:
        def avg(k):
            v = [r[k] for r in alive]
            m = sum(v) / len(v)
            sd = math.sqrt(sum((x - m) ** 2 for x in v) / max(1, len(v) - 1))
            return f"{m:.3f} +/- {sd:.3f}"
        for k, label in (("pop", "population"), ("size_lat", "size-latitude"),
                         ("comfort_lat", "comfort-latitude"), ("fst", "Fst"),
                         ("ho", "diversity"), ("load", "harmful per animal"),
                         ("asex", "asexual share"), ("size", "prey size"),
                         ("speed", "prey speed"), ("preds", "predators")):
            print(f"  average {label:<20} {avg(k)}")


if __name__ == "__main__":
    main()
