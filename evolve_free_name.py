"""
Evolve new, name-like names with NO target name set in advance.

The evolution rules are the same as in evolve_name.py (random start,
tournament selection, crossover, mutation), but fitness no longer counts
letters matching a fixed answer. Instead the "environment" is a list of real
names. From it the program learns which letter tends to follow the two
letters before it, and a candidate is fitter the more its letter patterns look
like those in real names:

    P2(c | b)    = (count of "bc" + 1) / (count of "b" + 27)
    P3(c | a, b) = (count of "abc" + 1) / (count of "ab" + 27)
    P(c)         = 0.6 * P3 + 0.4 * P2
    Fitness  = average of log P(next letter) over the name,
               counting the start and the end of the name
               - 0.5 for every run of 3 consonants
               - 0.5 for every 2-letter chunk that repeats (stops "anana")
               - 0.5 for every letter below 4 or above 9 letters
               + 0.4 if the name contains a root with a known meaning
                 (only with --meaning)
               - 10 if the name is taken: already evolved by an earlier
                 population, or one letter away from such a name

The populations evolve one after another. Like species filling different
niches, each one has to find a name that is not already taken, so several
populations give several different names.

Usage:
    python evolve_free_name.py                    # 5 names
    python evolve_free_name.py --count 10 --seed 3
    python evolve_free_name.py --new-only         # skip names already in the list
    python evolve_free_name.py --meaning          # reward meaningful roots
    python evolve_free_name.py --names my_names.txt   # your own list, one per line
"""
import argparse
import math
import random
import string

ALPHABET = string.ascii_lowercase
VOWELS = set("aeiou")
START, END = "^", "$"
MIN_LEN, MAX_LEN = 4, 9

# The "environment": common Muslim and Pakistani names, written in English letters.
DEFAULT_NAMES = """
abdullah adeel adnan afzal ahmad akbar akram ali amir amjad anwar arif arshad
asad asif aslam ayaz azhar aziz babar bilal danish ehsan faisal faraz farhan
farooq fawad fazal ghulam habib hafeez hamid hamza haris haroon hassan hussain
ibrahim idrees ijaz imran iqbal irfan ismail jabbar jalal jamal jamil javed
kamran kareem kashif khalid khurram latif mahmood majid mansoor masood mohsin
moin muneer murtaza mustafa nadeem naeem nasir naveed nawaz nouman omar qasim
rafiq rahim rajab rashid rauf rehan rizwan saad sabir sadiq saeed sajid salman
saqib sarfraz shahid shakeel shams sharif shoaib sohail sultan tahir talha tariq
taufeeq umair usman waqar waseem yasir younis yousaf zafar zahid zubair zulfiqar
aisha alina amina amna anam aneela asma ayesha bushra fatima farah fariha
farzana ghazala hafsa hina huma humaira iqra iram javeria khadija kiran laiba
lubna madiha maham maria maryam mehwish mehreen misbah nadia naila nargis
nasreen nazia noor nosheen rabia rafia rahila rida rubina saba sadia saima
sakina salma samina sana sara shabana shagufta shazia shumaila sidra sobia
sumaira tahira tayyaba uzma yasmin zahra zainab zara zubaida
""".split()

# Roots with a known meaning, rewarded only with --meaning.
MEANING_ROOTS = {
    "noor": "light", "kareem": "generous", "rahim": "merciful",
    "rahma": "mercy", "deen": "faith", "aziz": "dear, mighty",
    "jamil": "beautiful", "amin": "trustworthy", "hamid": "praising",
    "nasir": "helper", "saad": "good fortune", "iqbal": "prosperity",
    "zahra": "radiant", "huda": "guidance", "sabr": "patience",
    "shams": "sun", "qamar": "moon", "iman": "faith", "salam": "peace",
    "hasan": "good", "karim": "generous", "latif": "gentle",
    "nadi": "caller", "sami": "exalted", "rafi": "high",
}


def learn_pairs(names):
    """Count which letter follows one letter, and which follows two letters."""
    counts = {}
    for name in names:
        seq = START + START + name + END
        for i in range(2, len(seq)):
            for context in (seq[i - 1], seq[i - 2:i]):
                counts[context] = counts.get(context, 0) + 1
                counts[context + seq[i]] = counts.get(context + seq[i], 0) + 1
    return counts


def letter_probability(a, b, c, counts):
    """P(c | a, b): mix of the 3-letter and 2-letter patterns, each with +1
    so unseen patterns are unlikely but not impossible."""
    p2 = (counts.get(b + c, 0) + 1) / (counts.get(b, 0) + 27)
    p3 = (counts.get(a + b + c, 0) + 1) / (counts.get(a + b, 0) + 27)
    return 0.6 * p3 + 0.4 * p2


def roots_in(name):
    return [root for root in MEANING_ROOTS if root in name]


def one_letter_apart(a, b):
    """True if a and b are the same or differ by one changed, added or lost letter."""
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    short, long_ = (a, b) if len(a) < len(b) else (b, a)
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def fitness(name, pairs, use_meaning, known, new_only, taken=()):
    seq = START + START + name + END
    score = sum(math.log(letter_probability(seq[i - 2], seq[i - 1], seq[i], pairs))
                for i in range(2, len(seq))) / (len(seq) - 2)
    chunks = [name[i:i + 2] for i in range(len(name) - 1)]
    score -= 0.5 * (len(chunks) - len(set(chunks)))
    run = 0
    for ch in name:
        run = 0 if ch in VOWELS else run + 1
        if run >= 3:
            score -= 0.5
    if len(name) < MIN_LEN:
        score -= 0.5 * (MIN_LEN - len(name))
    if len(name) > MAX_LEN:
        score -= 0.5 * (len(name) - MAX_LEN)
    if use_meaning and roots_in(name):
        score += 0.4
    if new_only and name in known:
        score -= 10
    if any(one_letter_apart(name, t) for t in taken):
        score -= 10
    return score


def random_name():
    """A brand-new random individual: 4 to 9 random letters."""
    return "".join(random.choice(ALPHABET)
                   for _ in range(random.randint(MIN_LEN, MAX_LEN)))


def mutate(name, rate):
    """Copying errors: letters can change, and a letter can be added or lost."""
    letters = [random.choice(ALPHABET) if random.random() < rate else ch
               for ch in name]
    if random.random() < rate and len(letters) < MAX_LEN + 2:
        letters.insert(random.randint(0, len(letters)), random.choice(ALPHABET))
    if random.random() < rate and len(letters) > 2:
        letters.pop(random.randrange(len(letters)))
    return "".join(letters)


def crossover(mother, father):
    """The child takes the start of one parent and the end of the other."""
    return mother[:random.randint(1, len(mother))] + \
        father[random.randint(0, len(father) - 1):]


def evolve_one(pairs, args, known, show, taken):
    score_of = lambda n: fitness(n, pairs, args.meaning, known, args.new_only,
                                 taken)
    population = [random_name() for _ in range(args.population)]
    best_ever, best_score = None, None
    for generation in range(args.generations + 1):
        best = max(population, key=score_of)
        if best_score is None or score_of(best) > best_score:
            best_ever, best_score = best, score_of(best)
            if show:
                print(f"  Generation {generation:4d}  {best.title():<12} "
                      f"fitness {best_score:6.2f}")
        if generation == args.generations:
            return best_ever, best_score

        def parent():
            return max(random.sample(population, 3), key=score_of)
        population = [mutate(crossover(parent(), parent()), args.mutation)
                      for _ in range(args.population)]


def main():
    parser = argparse.ArgumentParser(
        description="Evolve new name-like names with no target name.")
    parser.add_argument("--count", type=int, default=5,
                        help="how many separate populations (names) to evolve")
    parser.add_argument("--population", type=int, default=200)
    parser.add_argument("--generations", type=int, default=150)
    parser.add_argument("--mutation", type=float, default=0.08,
                        help="chance each letter changes when copied")
    parser.add_argument("--names", help="text file of real names, one per line")
    parser.add_argument("--meaning", action="store_true",
                        help="reward names that contain a root with a known meaning")
    parser.add_argument("--new-only", action="store_true",
                        help="penalise names that are already in the list")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()

    if args.names:
        with open(args.names, encoding="utf-8") as f:
            names = [w.strip().lower() for w in f if w.strip()]
        names = [n for n in names if n.isascii() and n.isalpha()]
        if not names:
            parser.error("the names file has no names written with A-Z")
    else:
        names = DEFAULT_NAMES
    if args.seed is not None:
        random.seed(args.seed)

    pairs = learn_pairs(names)
    known = set(names)
    real_scores = sorted(fitness(n, pairs, False, set(), False) for n in names)
    typical = real_scores[len(real_scores) // 2]

    print(f"Environment: {len(names)} real names. A typical real name scores "
          f"{typical:.2f}.")
    print(f"{args.count} populations of {args.population}, "
          f"{args.generations} generations each, mutation {args.mutation:.0%}"
          f"{', meaning bonus on' if args.meaning else ''}"
          f"{', new names only' if args.new_only else ''}.\n")
    print("Population 1, step by step:")

    results = []
    for i in range(args.count):
        best, score = evolve_one(pairs, args, known, show=(i == 0),
                                 taken=[r[0] for r in results])
        results.append((best, score))

    print("\nEvolved names:")
    for i, (best, score) in enumerate(results, 1):
        status = "already in the list" if best in known else "new"
        roots = roots_in(best)
        meaning = ("  contains " + ", ".join(f"'{r}' ({MEANING_ROOTS[r]})"
                                             for r in roots)) if roots else ""
        print(f"  {i:2d}. {best.title():<12} fitness {score:6.2f}  "
              f"{status}{meaning}")
    print("\nHigher fitness means more like the real names. Each population "
          "had no target;\nthe names come only from selection by the "
          "environment.")


if __name__ == "__main__":
    main()
