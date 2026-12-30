"""Calculations for the paper on DNA, RNA and proteins. Plain Python, no extra packages.

Usage: python dna_paper/dna_tools.py          (about a minute; the test of the code uses 1,000,000 random codes)
       python dna_paper/dna_tools.py --quick  (100,000 random codes)

The gene is read from HBB_mRNA_NM_000518.5.fasta, the messenger RNA of human beta-globin
as NCBI publishes it (written, as is usual, with T in place of U).
"""
import json, pathlib, random, sys
from collections import Counter
from multiprocessing import Pool

HERE = pathlib.Path(__file__).resolve().parent
BASES = "TCAG"
AMINO = "FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG"   # NCBI table 1, the standard code
CODE = {a + b + c: AMINO[16 * i + 4 * j + k] for i, a in enumerate(BASES) for j, b in enumerate(BASES) for k, c in enumerate(BASES)}
# Polar requirement of Woese: how strongly an amino acid prefers water. Used by Haig and Hurst (1991).
POLAR = dict(F=5.0, L=4.9, I=4.9, M=5.3, V=5.6, S=7.5, P=6.6, T=6.6, A=7.0, Y=5.4, H=8.4, Q=8.6, N=10.0, K=10.1,
             D=13.0, E=12.5, C=4.8, W=5.2, R=9.1, G=7.9)
START = 50          # the coding part begins at base 51 of the messenger (NCBI record)


def gene():
    return "".join((HERE / "HBB_mRNA_NM_000518.5.fasta").read_text().split("\n")[1:]).strip()


def translate(s):
    out = ""
    for i in range(0, len(s) - 2, 3):
        a = CODE[s[i:i + 3]]
        if a == "*":
            return out
        out += a
    raise ValueError("no stop codon found")


def neighbours(c):
    return [c[:i] + b + c[i + 1:] for i in range(3) for b in BASES if b != c[i]]


def single_changes():
    n = Counter()
    for c, a in CODE.items():
        if a == "*":
            continue
        for d in neighbours(c):
            n["stop" if CODE[d] == "*" else "same" if CODE[d] == a else "other"] += 1
    return n


LETTERS = "ACDEFGHIKLMNPQRSTVWY"
PAIRS = Counter()                 # how often a one-letter change joins two blocks of the code
for _c, _a in CODE.items():
    for _d in neighbours(_c):
        if _a != "*" and CODE[_d] != "*":
            PAIRS[tuple(sorted((LETTERS.index(_a), LETTERS.index(CODE[_d]))))] += 1
LINKS = [(a, b, n) for (a, b), n in PAIRS.items() if a != b]
TOTAL = sum(PAIRS.values())


def cost(v):
    """Mean squared change of polar requirement over all one-letter changes that do not touch a stop."""
    return sum(n * (v[a] - v[b]) ** 2 for a, b, n in LINKS) / TOTAL


REAL = cost([POLAR[x] for x in LETTERS])


def trial(job):
    seed, n = job
    rnd, v, better, hist = random.Random(seed), [POLAR[x] for x in LETTERS], 0, Counter()
    for _ in range(n):
        rnd.shuffle(v)
        c = cost(v)
        better += c <= REAL
        hist[int(c * 2)] += 1     # bars half a unit wide
    return better, hist


def main():
    m = gene()
    cds, p = m[START:], translate(m[START:])
    print(f"beta-globin: messenger {len(m)} bases, coding part {3 * len(p) + 3} bases with the stop, protein {len(p)} amino acids")
    print("  first codons:", " ".join(cds[i:i + 3] for i in range(0, 30, 3)), "->", p[:10])
    assert cds[18:21] == "GAG"
    sick = cds[:19] + "T" + cds[20:]
    q = translate(sick)
    print("  change A to T in codon 7:", cds[18:21], "->", sick[18:21], [(i + 1, a, b) for i, (a, b) in enumerate(zip(p, q)) if a != b])
    n = Counter(CODE[d] if CODE[d] in "*" else "same" if CODE[d] == CODE[c] else "other"
                for c in (cds[i:i + 3] for i in range(0, 3 * len(p), 3)) for d in neighbours(c))
    print("  every possible one-letter change in the coding part:", dict(n), "total", sum(n.values()))
    s = single_changes(); t = sum(s.values())
    print("one-letter changes in the whole code:", {k: f"{v} ({v / t:.1%})" for k, v in s.items()}, "total", t)
    pos = [sum(CODE[c[:i] + b + c[i + 1:]] == a for c, a in CODE.items() if a != "*" for b in BASES if b != c[i]) for i in range(3)]
    print("  silent changes by position 1, 2, 3 of 183 each:", pos)
    print("codons per amino acid:", sorted(Counter(x for x in AMINO if x != "*").items(), key=lambda z: -z[1]))

    runs = 10 if "--quick" in sys.argv else 100
    with Pool(4) as pool:
        r = pool.map(trial, [(k, 10_000) for k in range(runs)])
    better, hist = sum(x[0] for x in r), sum((x[1] for x in r), Counter())
    total = runs * 10_000
    mean = sum((k + .5) / 2 * v for k, v in hist.items()) / total
    print(f"code test: real code {REAL:.2f}, random mean {mean:.2f}; {better} of {total:,} random codes as good or better")
    if runs == 100:
        (HERE / "code_test.json").write_text(json.dumps({"real": REAL, "better": better, "total": total, "hist": sorted(hist.items())}))

    bp, dip = 3.055e9, 6.27e9
    print(f"bits in one genome: {2 * bp:.3g} = {2 * bp / 8e6:.0f} million bytes")
    print(f"base spacing implied by 205.00 cm / 6.27 Gbp: {2.05 / dip * 1e9:.3f} nm")
    km = 3e12 * 2.05 / 1000
    print(f"DNA of 3 trillion cells with a nucleus: {km:.3g} km = {km / 149.6e6:.0f} times the distance to the Sun")
    print(f"pairs from 40.9% G+C: G = C = {40.9 / 2:.2f}%, A = T = {59.1 / 2:.2f}%")
    print(f"time at 5.6 amino acids a second: beta-globin {len(p) / 5.6:.0f} s, titin {34350 / 5.6 / 60:.0f} min")
    print(f"new changes per child: 108,778 / 1,548 = {108778 / 1548:.1f}; one letter in {dip / (108778 / 1548):.3g}")
    print(f"errors per copying of 6.27e9 letters at 1 in 10^9: {dip / 1e9:.1f}; at 1 in 10^5: {dip / 1e5:,.0f}")
    print(f"possible chains of 100 amino acids: {20 ** 100:.2e}; shapes at 3 per link: {3 ** 100:.2e}, "
          f"at 10^13 a second {3 ** 100 / 1e13 / 3.156e7:.1e} years")
    print(f"typical genome differs at 4.1 to 5.0 million of {bp:.3g}: {4.1e6 / bp:.2%} to {5e6 / bp:.2%}")


if __name__ == "__main__":
    main()
