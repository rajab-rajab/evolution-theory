"""
Evolve a name out of random letters, using the same ingredients as biological
evolution: variation, inheritance, mutation and selection.

Only the 26 letters evolve. Spaces between words stay in place, like fixed
gaps between genes.

Usage:
    python evolve_name.py                          # evolves "Rajab"
    python evolve_name.py Rajab Ali Baig           # full names work too
    python evolve_name.py Rajab Ali Baig --seed 7  # repeatable run
"""
import argparse
import random
import string

ALPHABET = string.ascii_lowercase  # the 26 letters are the "genetic code"


def random_dna(target):
    """A brand-new random individual, like the first random molecules."""
    return "".join(" " if t == " " else random.choice(ALPHABET) for t in target)


def fitness(dna, target):
    """How well an individual fits its 'environment': matching letters."""
    return sum(a == b for a, b in zip(dna, target) if b != " ")


def mutate(dna, rate):
    """Copying errors: each letter has a small chance to change at random."""
    return "".join(random.choice(ALPHABET)
                   if ch != " " and random.random() < rate else ch
                   for ch in dna)


def crossover(mother, father):
    """Sexual reproduction: the child gets part of each parent's DNA."""
    if len(mother) < 2:
        return mother
    cut = random.randint(1, len(mother) - 1)
    return mother[:cut] + father[cut:]


def pick_parent(population, target, contestants=3):
    """Natural selection: fitter individuals are more likely to reproduce."""
    return max(random.sample(population, contestants),
               key=lambda d: fitness(d, target))


def evolve(target, pop_size, mutation_rate, max_generations):
    letters = sum(ch != " " for ch in target)
    population = [random_dna(target) for _ in range(pop_size)]
    best_score = -1

    for generation in range(max_generations + 1):
        best = max(population, key=lambda d: fitness(d, target))
        score = fitness(best, target)

        if score > best_score:  # report each step forward
            best_score = score
            bar = "#" * score + "." * (letters - score)
            print(f"Generation {generation:4d}  {best.title():<{len(target) + 2}} "
                  f"[{bar}] {score}/{letters} letters correct")

        if score == letters:
            return generation

        # The next generation: children of selected parents, with mutations.
        population = [mutate(crossover(pick_parent(population, target),
                                       pick_parent(population, target)),
                             mutation_rate)
                      for _ in range(pop_size)]
    return None


def main():
    parser = argparse.ArgumentParser(description="Evolve a name from random letters.")
    parser.add_argument("name", nargs="*", default=["Rajab"])
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--mutation", type=float, default=0.05,
                        help="chance each letter mutates per generation")
    parser.add_argument("--generations", type=int, default=2000)
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()

    target = " ".join(" ".join(args.name).lower().split())
    if not target.replace(" ", "").isalpha() or not target.isascii():
        parser.error("the name must use only the letters A-Z and spaces")
    if args.seed is not None:
        random.seed(args.seed)

    print(f"Target: {target.title()}   population: {args.population}   "
          f"mutation rate: {args.mutation:.0%}\n")
    generation = evolve(target, args.population, args.mutation, args.generations)

    print()
    if generation is None:
        print(f"Not reached within {args.generations} generations; try again.")
        return
    letters = sum(ch != " " for ch in target)
    births = (generation + 1) * args.population
    pure_chance = 26 ** letters
    print(f"Evolved '{target.title()}' in {generation} generations "
          f"({births:,} individuals).")
    print(f"Pure random guessing would need about {pure_chance:,} tries on average,")
    print(f"so selection was roughly {pure_chance // births:,} times faster.")


if __name__ == "__main__":
    main()
