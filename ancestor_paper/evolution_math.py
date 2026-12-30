"""Two small calculations for the paper on human beings, animals and common ancestry.

1. Do ordinary mutations give about as many letter differences as are found between human beings
   and chimpanzees, in the time that biologists allow?
2. If an animal line had to repeat a fixed list of human letter changes, how likely would that be?

Usage: python evolution_math.py      (also reads gene_compare.csv if it is there)
"""
import csv, math, pathlib

# --- 1. Number of differences -------------------------------------------------
NEW_PER_CHILD = 70          # Jonsson et al., 2017 (both copies of the genome together)
PER_COPY = NEW_PER_CHILD / 2
YEARS = 12.1e6              # average time back to the common copy of a piece of DNA (Moorjani et al., 2016)
GENERATION = 28             # years; an assumption between the figures for chimpanzees and human beings
gens = YEARS / GENERATION
print(f"1. {gens:,.0f} generations x {PER_COPY:.0f} changes x 2 lines = {gens * PER_COPY * 2 / 1e6:.0f} million differences expected; about 35 million found")

# --- 2. Repeating a fixed list --------------------------------------------------
MU = 1.2e-8                 # mutations per letter per generation
g = 7e6 / 25                # generations in 7 million years
one = MU / 3 * g            # one given letter changed to one given other letter, and settled by chance
print(f"2. generations {g:,.0f}; one given change: {one:.5f}, about 1 in {1 / one:,.0f}")
for k in (1, 2, 5, 10, 100, 1000):
    print(f"   all of {k:>5} given changes: 1 in 10^{-k * math.log10(one):.0f}")
for boost in (10, 100, 800):
    p = min(one * boost, 0.9)
    print(f"   each change {boost} times easier (p = {p:.3f}): 100 changes 1 in 10^{-100 * math.log10(p):.0f}; 1000 changes 1 in 10^{-1000 * math.log10(p):.0f}")

# --- 3. Which animal is nearest, gene by gene ------------------------------------
f = pathlib.Path(__file__).with_name("gene_compare.csv")
if f.exists():
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    def cmp(a, b):
        r = [(float(x[a]), float(x[b])) for x in rows if x[a] and x[b]]
        return len(r), sum(x > y for x, y in r), sum(x == y for x, y in r), sum(x < y for x, y in r)
    for a, b in (("pan_troglodytes", "gorilla_gorilla"), ("pan_troglodytes", "macaca_mulatta"), ("macaca_mulatta", "mus_musculus"), ("mus_musculus", "gallus_gallus"), ("gallus_gallus", "danio_rerio")):
        print("3.", a, "against", b, "genes %d: nearer %d, equal %d, further %d" % cmp(a, b))
    hbb = [r for r in rows if r["gene"] in ("HBB", "FOXP2", "CYCS")]
    print("rows", len(rows), "in at least one animal", sum(any(r[s] for s in list(r)[2:]) for r in rows),
          "no chimpanzee match", sum(not r["pan_troglodytes"] for r in rows), hbb)
