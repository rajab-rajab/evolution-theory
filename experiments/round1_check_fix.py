"""Checks for ChatGPT's findings. Usage: python check_fix.py <folder with evolve_nature.py>"""
import importlib.util, sys, types, random, math

spec = importlib.util.spec_from_file_location("E", sys.argv[1] + "/evolve_nature.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)
E.PRED_START = 50                         # predators early, so eaten mates can happen


def args(mutation=1.0, predators=True):
    return types.SimpleNamespace(steps=500, start=300, mutation=mutation, sexual=True,
                                 sexes=True, compete=False, choosy=0.0, barrier=None,
                                 parasites=True, virulence=0.15, seasons=True,
                                 climate="stable", predators=predators)


# 1. Every chosen mate must be alive, not eaten, and within 1 patch NOW.
random.seed(5)
w = E.World(args())
bad = {"eaten": 0, "dead": 0, "out of range": 0}
chosen = 0
orig = w.find_mate


def checked(c, by_cell):
    global chosen
    m = orig(c, by_cell)
    if m is not None:
        chosen += 1
        if m.eaten:
            bad["eaten"] += 1
        elif m.energy <= 0:
            bad["dead"] += 1
        elif max(abs(m.x - c.x), abs(m.y - c.y)) > 1:
            bad["out of range"] += 1
    return m


w.find_mate = checked
for s in range(1, 501):
    w.step(s)
print(f"1. mates chosen {chosen}: invalid -> {bad}")

# 2. --mutation 0 should stop ALL new mutations.
for mu in (0.0, 1.0):
    random.seed(5)
    w = E.World(args(mutation=mu, predators=False))
    founders = {a for c in w.pop for h in (c.h1, c.h2) for a in h[0]}
    for s in range(1, 301):
        w.step(s)
    alleles = {a for c in w.pop for h in (c.h1, c.h2) for a in h[0]}
    harmful = sum(len(p) for c in w.pop for h in (c.h1, c.h2) for p in h[1])
    print(f"2. --mutation {mu}: new allele values {len(alleles - founders)}, "
          f"harmful mutations carried {harmful}")

# 3. Catch chance in practice.
P = types.SimpleNamespace
print("3. catch chance: equal match %.3f, start predator vs start prey %.3f, "
      "slow tiny prey %.3f" % (
          E.catch_chance(P(speed=1, size=1), P(speed=1, size=1)),
          E.catch_chance(P(speed=1.2, size=1.5), P(speed=1, size=1)),
          E.catch_chance(P(speed=3, size=3), P(speed=0, size=0.1))))
