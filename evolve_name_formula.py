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

The --predict option prints what formula H5 expects before the run and
compares it with the real result afterwards. H4 and H5 were built and tested
in name_run_data.py (see the paper Evolving Formulas from Data, Test 6):
    p  = 1 - (1 - mutation/26) ** population    chance a missing letter appears
                                                by mutation in one generation
    k  = letters still wrong in the best of the random starting names
    H4 = (1.19 k + ln(1 + k0 + 9.1 L / N) / p) * e^(0.62 * mutation * L)
         k0 = L (25/26)^N letters missing from every starting name;
         9.1 L / N letters lost by chance (drift) while assembling
    m  = 2.04 + 0.28 ln(N / 100)                threshold load: names get
                                                stuck when mutation * L >= m
    H5 = H4 / (1 - (mutation * L / m)^10)       H4 plus the error threshold
H5 predicts a TYPICAL run: it was fitted to averages of 10-30 runs, and
single runs often differ from it by half or more. It was tested for
populations 50-200 and mutation 1-10%.
The old best-case formula, G = (ln k + 0.5772) / p with the warning
L_max = ln(3) / mutation, is printed for comparison: it ignored crossover,
drift and mutation damage, and its limit was about half the real one.

Needs name_run_data.py and evolve_name.py in the same folder.
"""
import argparse
import math
import random
import string

import name_run_data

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


def threshold_load(pop_size):
    """Load mutation * L at which names get stuck (fitted in name_run_data.py)."""
    return 2.04 + 0.28 * math.log(pop_size / 100)


def print_prediction(letters, wrong, mutation_rate, pop_size):
    """Print H5's prediction (and the old formula's) before the run."""
    if mutation_rate <= 0:
        print("Prediction: with no mutation, letters missing from every "
              "starting name can never appear; no formula prediction.\n")
        return None
    h5 = name_run_data.hand_formulas(letters, mutation_rate, pop_size)["H5"]
    m = threshold_load(pop_size)
    limit = m / mutation_rate
    load = mutation_rate * letters
    old = predict_generations(wrong, mutation_rate, pop_size)
    if math.isinf(h5):
        print(f"Prediction (formula H5): STUCK. {letters} letters at "
              f"{mutation_rate:.0%} mutation is a load of {load:.2f}, at or above "
              f"the threshold load {m:.2f} for population {pop_size} (about "
              f"{limit:.0f} letters), so the name will probably never be completed.")
    else:
        print(f"Prediction (formula H5): about {h5:.0f} generations for a typical "
              f"run; single runs often differ by half or more.")
        print(f"Error threshold: at this population and mutation rate names get "
              f"stuck from about {limit:.0f} letters (load {m:.2f}); this name's "
              f"load is {load:.2f}.")
        if load > 0.8 * m:
            print("Close to the threshold: expect a slow run that varies a lot.")
    print(f"(The old best-case formula said {old:.0f} generations, with a limit of "
          f"{error_threshold(mutation_rate):.0f} letters.)")
    if not (50 <= pop_size <= 200 and 0.01 <= mutation_rate <= 0.1):
        print("Note: H5 was only tested for populations 50-200 and mutation "
              "1-10%; outside that it is a guess.")
    print()
    return h5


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
            predicted = print_prediction(letters, letters - score,
                                         mutation_rate, pop_size)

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
                        help="print formula H5's prediction and compare it "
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
            if math.isinf(predicted):
                print("Formula H5 predicted this: the name is past the error "
                      "threshold.")
            else:
                print(f"Formula H5 predicted about {predicted:.0f} generations.")
        return
    letters = sum(ch != " " for ch in target)
    births = (generation + 1) * args.population
    pure_chance = 26 ** letters
    print(f"Evolved '{target.title()}' in {generation} generations "
          f"({births:,} individuals).")
    print(f"Pure random guessing would need about {pure_chance:,} tries on average,")
    print(f"so selection was roughly {pure_chance // births:,} times faster.")
    if predicted is not None:
        if math.isinf(predicted):
            print("Formula H5 predicted STUCK, but this run finished: the name "
                  "is right at the edge of the error threshold.")
        else:
            ratio = (f", {generation / predicted:.1f} times the prediction"
                     if predicted >= 1 else "")
            print(f"Formula H5 predicted about {predicted:.0f} generations; "
                  f"the actual run took {generation}{ratio}.")


if __name__ == "__main__":
    main()
