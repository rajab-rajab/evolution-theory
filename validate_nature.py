"""
Checks the genetics in evolve_nature.py against laws of population genetics
that have been measured in real organisms and proved mathematically.

Each test runs the SAME genetics code the world uses (meiosis, crossing over,
mutation, harmful mutations) in a simple textbook population, and compares
the result with the number theory predicts. If the code had a bug, or broke
a law of nature, a test would fail.

    python validate_nature.py            all tests (about 1-2 minutes)
    python validate_nature.py --seed 3   same tests, different random numbers
"""
import argparse
import itertools
import math
import random
import statistics

from evolve_nature import Genetics


def generation(gen, pop, weights=None):
    """One Wright-Fisher generation: every child has two random parents
    (chosen in proportion to fitness if weights are given)."""
    parents = random.choices(pop, weights=weights, k=2 * len(pop))
    return [(gen.gamete(*parents[2 * i]), gen.gamete(*parents[2 * i + 1]))
            for i in range(len(pop))]


def one_locus(mu=0.0, fn=None):
    return Genetics([("a", 0, 0.5)], [1.0], {"a": (mu, fn)})


def verdict(ok):
    return "PASS" if ok else "FAIL"


# ---------------------------------------------------------------- the tests

def test_hardy_weinberg():
    """Mendel + random mating -> genotype shares p^2, 2pq, q^2 in ONE generation."""
    gen = one_locus()
    n = 4000
    # Start far from equilibrium: only pure AA (30%) and pure aa (70%), no Aa.
    pop = [(gen.haplotype([1]), gen.haplotype([1])) if i < 0.3 * n
           else (gen.haplotype([0]), gen.haplotype([0])) for i in range(n)]
    pop = generation(gen, pop)
    counts = [0, 0, 0]
    for h1, h2 in pop:
        counts[h1[0][0] + h2[0][0]] += 1
    p = (2 * counts[2] + counts[1]) / (2 * n)
    expected = [(1 - p) ** 2 * n, 2 * p * (1 - p) * n, p * p * n]
    chi2 = sum((o - e) ** 2 / e for o, e in zip(counts, expected))
    detail = (f"aa/Aa/AA observed {counts[0]}/{counts[1]}/{counts[2]}, expected "
              f"{expected[0]:.0f}/{expected[1]:.0f}/{expected[2]:.0f}  (chi2 {chi2:.2f})")
    # p is estimated from the offspring themselves, so 3 classes - 1 - 1 = 1 degree
    # of freedom; the 5% critical value is 3.84.
    return chi2 < 3.84, detail + " vs critical 3.84 (df 1)"


def test_recombination():
    """Crossing over: share of recombinant eggs vs distance (Haldane's map law)."""
    lines, ok = [], True
    for d in (0.05, 0.2, 0.5, 1.0):
        gen = Genetics([("a", 0, 0.0), ("b", 0, min(d, 0.999))], [1.0],
                       {"a": (0, None), "b": (0, None)})
        h1, h2 = gen.haplotype([1, 1]), gen.haplotype([0, 0])
        n = 20000
        rec = sum(g[0][0] != g[0][1] for g in (gen.gamete(h1, h2) for _ in range(n))) / n
        theory = (1 - math.exp(-2 * min(d, 0.999))) / 2
        se = math.sqrt(theory * (1 - theory) / n)
        ok &= abs(rec - theory) < 4 * se
        lines.append(f"{d:.2f} M: {rec:.3f} vs {theory:.3f}")
    return ok, "; ".join(lines)


def test_drift():
    """Genetic drift: diversity falls by 1/(2N) per generation."""
    n, gens, loci, reps = 50, 60, 20, 10
    gen = Genetics([(f"L{i}", i, 0.5) for i in range(loci)], [1.0] * loci,
                   {f"L{i}": (0, None) for i in range(loci)})

    def he(pop):
        tot = 0.0
        for i in range(loci):
            f = {}
            for h1, h2 in pop:
                for h in (h1, h2):
                    f[h[0][i]] = f.get(h[0][i], 0) + 1
            tot += 1 - sum((v / (2 * n)) ** 2 for v in f.values())
        return tot / loci

    ratios = []
    for _ in range(reps):
        pop = [(gen.haplotype([random.randrange(10) for _ in range(loci)]),
                gen.haplotype([random.randrange(10) for _ in range(loci)]))
               for _ in range(n)]
        h0 = he(pop)
        for _ in range(gens):
            pop = generation(gen, pop)
        ratios.append(he(pop) / h0)
    got = statistics.mean(ratios)
    theory = (1 - 1 / (2 * n)) ** gens
    se = statistics.stdev(ratios) / math.sqrt(reps)
    return abs(got - theory) < 3 * se + 0.02, \
        f"after {gens} generations of N={n}: diversity kept {got:.3f}, theory {theory:.3f}"


def fixation(n, s, reps):
    """Fraction of single new mutations that take over the population.
    Fitness: aa 1, Aa 1+s, AA 1+2s (additive)."""
    gen = one_locus()
    fixed = 0
    for _ in range(reps):
        pop = [(gen.haplotype([0]), gen.haplotype([0])) for _ in range(n)]
        pop[0] = (gen.haplotype([1]), gen.haplotype([0]))
        while True:
            k = [h1[0][0] + h2[0][0] for h1, h2 in pop]
            total = sum(k)
            if total == 0:
                break
            if total == 2 * n:
                fixed += 1
                break
            pop = generation(gen, pop, [1 + s * x for x in k] if s else None)
    return fixed / reps


def test_fixation_neutral():
    """A new neutral mutation takes over with chance 1/(2N) (Kimura)."""
    n, reps = 25, 6000
    got = fixation(n, 0.0, reps)
    theory = 1 / (2 * n)
    se = math.sqrt(theory * (1 - theory) / reps)
    return abs(got - theory) < 3 * se, \
        f"N={n}: {got:.4f} of new mutations fixed, theory {theory:.4f}"


def test_fixation_beneficial():
    """A helpful mutation (s) fixes with chance about 2s, not 100% (Haldane/Kimura)."""
    n, s, reps = 25, 0.05, 3000
    got = fixation(n, s, reps)
    theory = (1 - math.exp(-2 * s)) / (1 - math.exp(-4 * n * s))
    se = math.sqrt(theory * (1 - theory) / reps)
    return abs(got - theory) < 3 * se, \
        f"N={n}, s={s}: {got:.4f} fixed, theory {theory:.4f} (most good mutations are lost by chance)"


def test_mutation_load():
    """Haldane-Muller: with harmful mutation rate U, MEAN RELATIVE VIABILITY at
    mutation-selection balance settles at e^-U (the load is 1 - e^-U),
    whatever the size of each mutation's effect."""
    n, gens, u = 400, 200, 0.5
    results = []
    for s in (0.05, 0.2):
        gen = Genetics([("x", c, 0.5) for c in range(4)], [1.0] * 4,
                       {"x": (0, None)}, harmful_u=u,
                       dfe_shape=1e9, dfe_mean=s, dominance_k=0.0)  # every s equal, h = 0.5
        pop = [(gen.haplotype([0] * 4), gen.haplotype([0] * 4)) for _ in range(n)]
        means = []
        for g in range(gens):
            w = [gen.viability(h1, h2) for h1, h2 in pop]
            if g >= gens // 2:
                means.append(gen.fixed_w * sum(w) / n)
            pop = generation(gen, pop, w)
            if g % 20 == 0:
                fixed = gen.tidy([h for ind in pop for h in ind])
                pop = [(Genetics.strip(a, fixed), Genetics.strip(b, fixed)) for a, b in pop]
        results.append((s, statistics.mean(means)))
    theory = math.exp(-u)
    ok = all(abs(m - theory) < 0.05 for _, m in results)
    return ok, "; ".join(f"s={s}: fitness {m:.3f}" for s, m in results) + \
        f"  vs theory e^-{u} = {theory:.3f}"


def test_breeders_equation():
    """Breeder's equation R = h^2 S: selection response from heritability."""
    loci, n, reps = 12, 2000, 5
    gen = Genetics([("z", i % 4, random.Random(i).random()) for i in range(loci)],
                   [1.0] * 4, {"z": (0, None)})
    got, pred = [], []
    for _ in range(reps):
        pop = [(gen.haplotype([random.gauss(0, 0.5) for _ in range(loci)]),
                gen.haplotype([random.gauss(0, 0.5) for _ in range(loci)]))
               for _ in range(n)]
        g = [sum(h1[0]) + sum(h2[0]) for h1, h2 in pop]
        ve = statistics.pvariance(g)              # environment as big as genes
        z = [x + random.gauss(0, math.sqrt(ve)) for x in g]
        h2 = statistics.pvariance(g) / statistics.pvariance(z)
        cut = sorted(z)[int(0.8 * n)]             # keep the top 20%
        chosen = [ind for ind, v in zip(pop, z) if v >= cut]
        s_diff = statistics.mean(v for v in z if v >= cut) - statistics.mean(z)
        kids = generation(gen, chosen * (n // len(chosen) + 1))[:n]
        kz = [sum(a[0]) + sum(b[0]) + random.gauss(0, math.sqrt(ve)) for a, b in kids]
        got.append(statistics.mean(kz) - statistics.mean(z))
        pred.append(h2 * s_diff)
    r, p = statistics.mean(got), statistics.mean(pred)
    return abs(r - p) / p < 0.12, f"response {r:.3f} vs predicted h2*S = {p:.3f}"


def test_molecular_clock():
    """Kimura's molecular clock: neutral changes become permanent at a rate equal
    to the mutation rate, whatever the population size."""
    loci, gens, mu = 20, 4000, 0.002
    out = []
    ok = True
    for n in (10, 30):
        ids = itertools.count(1000)
        depth = {0: 0}       # how many mutations separate an allele from the start

        def mutate(old):
            new = next(ids)
            depth[new] = depth[old] + 1
            return new

        gen = Genetics([("m", i, 0.5) for i in range(loci)], [1.0] * loci,
                       {"m": (mu, mutate)})
        pop = [(gen.haplotype([0] * loci), gen.haplotype([0] * loci)) for _ in range(n)]
        current = [0] * loci
        subs = 0
        for _ in range(gens):
            pop = generation(gen, pop)
            for i in range(loci):
                a = pop[0][0][0][i]
                if a != current[i] and all(h1[0][i] == a and h2[0][i] == a for h1, h2 in pop):
                    # count every mutation on the line from the old fixed
                    # allele to the new one (some replaced each other quickly)
                    subs += depth[a] - depth[current[i]]
                    current[i] = a
        rate = subs / (loci * gens)
        se = math.sqrt(mu / (loci * gens))
        ok &= abs(rate - mu) < 3 * se
        out.append(f"N={n}: {rate:.5f}")
    return ok, "; ".join(out) + f" per gene per generation, theory {mu:.5f} for any N"


TESTS = [
    ("Mendel / Hardy-Weinberg", test_hardy_weinberg),
    ("Crossing over (Haldane map law)", test_recombination),
    ("Genetic drift", test_drift),
    ("Neutral fixation 1/(2N)", test_fixation_neutral),
    ("Helpful mutation fixation ~2s", test_fixation_beneficial),
    ("Mean viability at mutation-selection balance e^-U", test_mutation_load),
    ("Breeder's equation R = h2 S", test_breeders_equation),
    ("Molecular clock (rate = mu)", test_molecular_clock),
]


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--seed", type=int, default=1)
    args = p.parse_args()
    random.seed(args.seed)
    passed = 0
    for name, test in TESTS:
        ok, detail = test()
        passed += ok
        print(f"{verdict(ok)}  {name}\n      {detail}")
    print(f"\n{passed} of {len(TESTS)} benchmarks passed under their stated assumptions.")
    if passed < len(TESTS):
        raise SystemExit(1)          # a failed benchmark gives a non-zero exit status


if __name__ == "__main__":
    main()
