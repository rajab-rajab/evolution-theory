"""
Evolve a name out of random letters, using the same ingredients as biological
evolution: variation, inheritance, mutation and selection.

Only the 26 letters evolve. Spaces between words stay in place, like fixed
gaps between genes.

Usage:
    python evolve_name_formula.py                          # evolves "Rajab"
    python evolve_name_formula.py Rajab Ali Baig           # full names work too
    python evolve_name_formula.py Rajab Ali Baig --seed 7  # repeatable run
    python evolve_name_formula.py Rajab --predict          # compare with the formula

The --predict option prints what a simple formula expects before the run and
compares it with the real result afterwards:
    p = 1 - (1 - mutation/26) ** population     chance a wrong letter is fixed
                                                in one generation
    G = (ln k + 0.5772) / p                     generations to fix all k
                                                wrong letters (best case)
    L_max = ln(3) / mutation                    longest name selection can
                                                hold (Eigen's error threshold)
"""
import argparse
import math
import random
import string

ALPHABET = string.ascii_lowercase  # the 26 letters are the "genetic code"
EULER_GAMMA = 0.5772   # from the "collect every item" waiting-time formula
SELECTION_EDGE = 3     # rough extra offspring of the best (tournament of 3)


def predict_generations(wrong, mutation_rate, pop_size):
    """Best-case generations to fix `wrong` letters by cumulative selection."""
    if wrong == 0:
        return 0.0
    p = 1 - (1 - mutation_rate / len(ALPHABET)) ** pop_size
    if p <= 0:
        return math.inf
    return (math.log(wrong) + EULER_GAMMA) / p


def error_threshold(mutation_rate):
    """Longest name selection can keep before copying errors win (Eigen)."""
    if mutation_rate <= 0:
        return math.inf
    return math.log(SELECTION_EDGE) / mutation_rate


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


def evolve(target, pop_size, mutation_rate, max_generations, predict=False):
    """Returns (generation reached or None, predicted generations or None)."""
    letters = sum(ch != " " for ch in target)
    population = [random_dna(target) for _ in range(pop_size)]
    best_score = -1
    predicted = None

    for generation in range(max_generations + 1):
        best = max(population, key=lambda d: fitness(d, target))
        score = fitness(best, target)

        if predict and generation == 0:
            wrong = letters - score
            predicted = predict_generations(wrong, mutation_rate, pop_size)
            limit = error_threshold(mutation_rate)
            print(f"Prediction: best start has {wrong} wrong letters, so the "
                  f"formula expects about {predicted:.0f} generations "
                  f"(best case).")
            if letters > limit:
                print(f"Warning: {letters} letters is above the estimated "
                      f"limit of about {limit:.0f} letters at this mutation "
                      f"rate, so the name may never be completed.")
            print()

        if score > best_score:  # report each step forward
            best_score = score
            bar = "#" * score + "." * (letters - score)
            print(f"Generation {generation:4d}  {best.title():<{len(target) + 2}} "
                  f"[{bar}] {score}/{letters} letters correct")

        if score == letters:
            return generation, predicted

        # The next generation: children of selected parents, with mutations.
        population = [mutate(crossover(pick_parent(population, target),
                                       pick_parent(population, target)),
                             mutation_rate)
                      for _ in range(pop_size)]
    return None, predicted


def main():
    parser = argparse.ArgumentParser(description="Evolve a name from random letters.")
    parser.add_argument("name", nargs="*", default=["Rajab"])
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--mutation", type=float, default=0.05,
                        help="chance each letter mutates per generation")
    parser.add_argument("--generations", type=int, default=2000)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--predict", action="store_true",
                        help="print the formula's prediction and compare it "
                             "with the actual result")
    args = parser.parse_args()

    target = " ".join(" ".join(args.name).lower().split())
    if not target.replace(" ", "").isalpha() or not target.isascii():
        parser.error("the name must use only the letters A-Z and spaces")
    if args.seed is not None:
        random.seed(args.seed)

    print(f"Target: {target.title()}   population: {args.population}   "
          f"mutation rate: {args.mutation:.0%}\n")
    generation, predicted = evolve(target, args.population, args.mutation,
                                   args.generations, args.predict)

    print()
    if generation is None:
        print(f"Not reached within {args.generations} generations; try again.")
        if predicted is not None:
            print(f"The formula predicted about {predicted:.0f} generations "
                  f"(best case).")
        return
    letters = sum(ch != " " for ch in target)
    births = (generation + 1) * args.population
    pure_chance = 26 ** letters
    print(f"Evolved '{target.title()}' in {generation} generations "
          f"({births:,} individuals).")
    print(f"Pure random guessing would need about {pure_chance:,} tries on average,")
    print(f"so selection was roughly {pure_chance // births:,} times faster.")
    if predicted is not None:
        if predicted >= 1:
            ratio = f", {generation / predicted:.1f} times the prediction"
        else:
            ratio = ""
        print(f"The formula predicted about {predicted:.0f} generations "
              f"(best case); the actual run took {generation}{ratio}.")


if __name__ == "__main__":
    main()
