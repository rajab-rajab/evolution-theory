"""
Evolve a formula from data: genetic programming (symbolic regression).

The same rules as the name programs - random start, selection, crossover and
mutation - but each individual is a formula such as  2.01 * sqrt(L), and the
"environment" is a table of measurements. A formula is fitter the closer its
answers are to the data, and the shorter it is (Occam's razor):

    Fitness (lower is better) = error + 0.003 * size
    error = root-mean-square error / spread (standard deviation) of the data
    size  = number of parts (numbers, variables, operators) in the formula

A quarter of the data is held back and never used for selection. At the end
the formula is tested on it, to check that it explains the data rather than
memorising it.

Usage:
    python evolve_formula.py                      # pendulum: rediscover T = 2*pi*sqrt(L/g)
    python evolve_formula.py --problem fall       # free fall, with an unused variable
    python evolve_formula.py --problem kepler     # real planets: Kepler's third law
    python evolve_formula.py --problem ohm        # Ohm's law in mA, with an unused variable
    python evolve_formula.py --problem gravity    # Newton's law of gravity, three variables
    python evolve_formula.py --problem einstein   # Einstein: clocks run slow near a mass
        (add --ratio to give x = M / r as a variable, --close to put half
         the clocks very near the black hole)
    python evolve_formula.py --problem emc2       # Einstein: E = m c^2 / sqrt(1 - v^2/c^2)
        (add --rest for bodies at rest: E = m c^2)
    python evolve_formula.py --problem fibonacci  # Fibonacci: F(n) = F(n-1) + F(n-2)
        (--fib ratio: from F(n-1) only; --fib closed: from n only; --fib log)
    python evolve_formula.py --problem names      # a formula for evolve_name.py itself
    python evolve_formula.py --data my.csv        # your own data (header row,
                                                  # last column is the answer)
    python evolve_formula.py --data my.csv --target marks
    python evolve_formula.py --seed 3 --generations 80
"""
import argparse
import csv
import math
import random
import time

import evolve_name

BINARY = ["+", "-", "*", "/"]
UNARY = ["sqrt", "log"]
SIZE_PENALTY = 0.003
MAX_SIZE = 40


# ---------- formulas as trees ----------------------------------------------
# A formula is a tuple:  ("const", 2.0)  ("var", "L")  ("sqrt", child)
#                        ("+", left, right)

def random_formula(variables, depth):
    if depth == 0 or random.random() < 0.3:
        if random.random() < 0.7:
            return ("var", random.choice(variables))
        return ("const", round(random.uniform(-5, 5), 2))
    if random.random() < 0.2:
        return (random.choice(UNARY), random_formula(variables, depth - 1))
    return (random.choice(BINARY), random_formula(variables, depth - 1),
            random_formula(variables, depth - 1))


def calculate(f, row):
    kind = f[0]
    if kind == "const":
        return f[1]
    if kind == "var":
        return row[f[1]]
    if kind == "sqrt":
        return math.sqrt(calculate(f[1], row))    # negative: invalid formula
    if kind == "log":
        return math.log(calculate(f[1], row))     # zero or negative: invalid
    a, b = calculate(f[1], row), calculate(f[2], row)
    if kind == "+":
        return a + b
    if kind == "-":
        return a - b
    if kind == "*":
        return a * b
    return a / b if abs(b) > 1e-9 else 1.0      # protected division


def size(f):
    return 1 if f[0] in ("const", "var") else 1 + sum(size(c) for c in f[1:])


def paths(f, path=()):
    """Every position in the formula, so a random part can be picked."""
    yield path
    if f[0] not in ("const", "var"):
        for i, child in enumerate(f[1:], 1):
            yield from paths(child, path + (i,))


def get(f, path):
    for i in path:
        f = f[i]
    return f


def put(f, path, new):
    if not path:
        return new
    i = path[0]
    return f[:i] + (put(f[i], path[1:], new),) + f[i + 1:]


def fold(f):
    """Work out parts that contain only numbers, e.g. (2 * 3) becomes 6."""
    if f[0] in ("const", "var"):
        return f
    children = tuple(fold(c) for c in f[1:])
    f = (f[0],) + children
    if all(c[0] == "const" for c in children):
        try:
            value = calculate(f, {})
            if math.isfinite(value):
                return ("const", value)
        except (OverflowError, ValueError):
            pass
    return f


def show(f, top=True):
    kind = f[0]
    if kind == "const":
        return f"{f[1]:.4g}"
    if kind == "var":
        return f[1]
    if kind in UNARY:
        return f"{kind}({show(f[1], True)})"
    text = f"{show(f[1], False)} {kind} {show(f[2], False)}"
    return text if top else f"({text})"


# ---------- simplifying a formula for printing -------------------------------
# A formula is turned into a sum of terms, each a number times a product of
# variables (or other parts) raised to powers: e.g. (53.48 / R) * (V * 18.89)
# becomes 1010 * V / R. Parts that cannot be expanded, such as log(...) or
# division by a sum, are kept whole (and simplified inside). The simplified
# formula is only used if it gives the same answers on the data.

MAX_TERMS = 12


def _add(p, q, sign=1.0):
    out = dict(p)
    for m, c in q.items():
        out[m] = out.get(m, 0.0) + sign * c
    return {m: c for m, c in out.items() if abs(c) > 1e-12}


def _monomial(*factors):
    powers = {}
    for atom, n in factors:
        powers[atom] = powers.get(atom, 0.0) + n
    return tuple(sorted((a, round(n, 9)) for a, n in powers.items() if abs(n) > 1e-12))


def _mul(p, q):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m = _monomial(*m1, *m2)
            out[m] = out.get(m, 0.0) + c1 * c2
    out = {m: c for m, c in out.items() if abs(c) > 1e-12}
    if len(out) > MAX_TERMS:
        raise ValueError("too many terms")
    return out


def _single(p):
    """The one term of p as (monomial, coefficient), or None."""
    return next(iter(p.items())) if len(p) == 1 else None


def _atom(text, poly, kind, power=1.0):
    """A part kept whole, e.g. log(...): stored with what it contains."""
    _ATOMS[text] = (kind, poly)
    return {((text, power),): 1.0}


_ATOMS = {}


def to_poly(f):
    kind = f[0]
    if kind == "const":
        return {(): f[1]} if f[1] != 0 else {}
    if kind == "var":
        return {((f[1], 1.0),): 1.0}
    if kind == "sqrt":
        inner = to_poly(f[1])
        term = _single(inner)
        if term and term[1] > 0:
            m, c = term
            return {tuple((a, round(n / 2, 9)) for a, n in m): math.sqrt(c)}
        return _atom(f"sqrt({poly_text(inner)})", inner, "sqrt")
    if kind == "log":
        inner = to_poly(f[1])
        return _atom(f"log({poly_text(inner)})", inner, "log")
    a, b = to_poly(f[1]), to_poly(f[2])
    if kind == "+":
        return _add(a, b)
    if kind == "-":
        return _add(a, b, -1.0)
    if kind == "*":
        return _mul(a, b)
    term = _single(b)                       # division
    if term:
        m, c = term
        return _mul(a, {tuple((x, -n) for x, n in m): 1.0 / c})
    if not b:
        raise ValueError("division by zero")
    return _mul(a, _atom(f"({poly_text(b)})", b, "group", -1.0))


def _number(c):
    return f"{c:.4g}"


def _factor(atom, n):
    if n == 1:
        return atom
    if n == 0.5:
        return f"sqrt({atom})"
    return f"{atom}^{n:g}"


def poly_text(p):
    if not p:
        return "0"
    def degree(item):
        return -sum(abs(n) for _, n in item[0])
    parts = []
    for m, c in sorted(p.items(), key=degree):
        top = [_factor(a, n) for a, n in m if n > 0]
        bottom = [_factor(a, -n) for a, n in m if n < 0]
        body = " * ".join(top)
        size = abs(c)
        if body and abs(size - 1) < 1e-9:
            text = body
        else:
            text = _number(size) + (f" * {body}" if body else "")
        if bottom:
            text += " / " + (bottom[0] if len(bottom) == 1 else "(" + " * ".join(bottom) + ")")
        parts.append(("-" if c < 0 else "+", text))
    sign, first = parts[0]
    out = ("-" if sign == "-" else "") + first
    for sign, text in parts[1:]:
        out += f" {sign} {text}"
    return out


def poly_value(p, row):
    total = 0.0
    for m, c in p.items():
        term = c
        for atom, n in m:
            if atom in row:
                value = row[atom]
            else:
                kind, inner = _ATOMS[atom]
                x = poly_value(inner, row)
                value = math.sqrt(x) if kind == "sqrt" else \
                    math.log(x) if kind == "log" else x
            term *= value ** n
        total += term
    return total


def simplify(f, rows):
    """Simplified text of formula f, or None if it is no simpler or does not
    give the same answers on the data rows."""
    try:
        _ATOMS.clear()
        p = to_poly(f)
        text = poly_text(p)
        for row in rows:
            a, b = calculate(f, row), poly_value(p, row)
            if abs(a - b) > 1e-6 * max(1.0, abs(a)):
                return None
    except (ValueError, OverflowError, ZeroDivisionError, TypeError):
        return None
    return text if text != show(f) else None


# ---------- evolution --------------------------------------------------------

def error(f, rows, target, spread):
    try:
        total = 0.0
        for row in rows:
            total += (calculate(f, row) - row[target]) ** 2
        rmse = math.sqrt(total / len(rows))
    except (OverflowError, ValueError, ZeroDivisionError):
        return math.inf
    return rmse / spread if math.isfinite(rmse) else math.inf


def score(f, rows, target, spread):
    s = size(f)
    return error(f, rows, target, spread) + SIZE_PENALTY * s + \
        (10 if s > MAX_SIZE else 0)


def mutate(f, variables):
    """Copying errors: change a number, swap an operator, or regrow a part."""
    path = random.choice(list(paths(f)))
    part = get(f, path)
    roll = random.random()
    if part[0] == "const" and roll < 0.6:
        v = part[1]
        return put(f, path, ("const", v + random.gauss(0, 0.1 * abs(v) + 0.1)))
    if part[0] in BINARY and roll < 0.3:
        return put(f, path, (random.choice(BINARY),) + part[1:])
    return put(f, path, random_formula(variables, 2))


def crossover(mother, father):
    """The child is the mother with one part replaced by a part of the father."""
    donor = get(father, random.choice(list(paths(father))))
    return put(mother, random.choice(list(paths(mother))), donor)


def tune_numbers(f, rows, target, spread, tries=20):
    """Small hill-climb on the numbers of the best formula."""
    best, best_score = f, score(f, rows, target, spread)
    for _ in range(tries):
        consts = [p for p in paths(best) if get(best, p)[0] == "const"]
        if not consts:
            break
        p = random.choice(consts)
        v = get(best, p)[1]
        trial = put(best, p, ("const", v + random.gauss(0, 0.05 * abs(v) + 0.01)))
        s = score(trial, rows, target, spread)
        if s < best_score:
            best, best_score = trial, s
    return best


def evolve(rows, variables, target, args):
    spread = statistics_spread([r[target] for r in rows])
    population = [fold(random_formula(variables, random.randint(1, 4)))
                  for _ in range(args.population)]
    best, best_score = None, math.inf
    for generation in range(args.generations + 1):
        scored = sorted(((score(f, rows, target, spread), i, f)
                         for i, f in enumerate(population)))
        if scored[0][0] < best_score:
            best_score, best = scored[0][0], scored[0][2]
            print(f"Generation {generation:3d}  error {error(best, rows, target, spread):.4f}"
                  f"  size {size(best):2d}  {target} = {show(best)}")
        if generation == args.generations:
            break
        best = tune_numbers(best, rows, target, spread)
        best_score = score(best, rows, target, spread)

        def parent():
            return min(random.sample(scored, 5))[2]
        children = [best]                                   # keep the best
        while len(children) < args.population:
            r = random.random()
            if r < 0.6:
                child = crossover(parent(), parent())
            else:
                child = parent()
            if r >= 0.6 or random.random() < 0.3:
                child = mutate(child, variables)
            children.append(fold(child))
        population = children
    return best


def statistics_spread(values):
    mean = sum(values) / len(values)
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
    return sd if sd > 0 else 1.0


# ---------- data -------------------------------------------------------------

def pendulum_data():
    """Swing time T of pendulums of length L (metres), with 1% measuring error."""
    rows = []
    for i in range(1, 31):
        length = i * 0.1
        t = 2 * math.pi * math.sqrt(length / 9.81)
        rows.append({"L": round(length, 2), "T": t * (1 + random.gauss(0, 0.01))})
    return rows, ["L"], "T", "T = 2 * pi * sqrt(L / 9.81) = 2.006 * sqrt(L)"


def fall_data():
    """Distance d (metres) a ball falls from rest in time t (seconds), with
    1% measuring error: 40 drops. The ball's mass m (0.1-10 kg) is also
    recorded but has no effect (Galileo): evolution must learn to leave it out."""
    rows = []
    for _ in range(40):
        t = round(random.uniform(0.2, 3.0), 2)
        m = round(random.uniform(0.1, 10), 1)
        rows.append({"t": t, "m": m,
                     "d": 0.5 * 9.81 * t * t * (1 + random.gauss(0, 0.01))})
    return rows, ["t", "m"], "d",         "d = 0.5 * 9.81 * t^2 = 4.905 * t * t   (m has no effect)"


# name, a = average distance from the Sun (AU), T = orbit time (years),
# M = mass (Earth masses). Standard published values, rounded.
SOLAR_SYSTEM = [
    ("Mercury", 0.3871, 0.2408, 0.0553), ("Venus", 0.7233, 0.6152, 0.815),
    ("Earth", 1.0000, 1.0000, 1.0), ("Mars", 1.5237, 1.8809, 0.107),
    ("Ceres", 2.7675, 4.60, 0.000157), ("Jupiter", 5.2034, 11.862, 317.8),
    ("Saturn", 9.5371, 29.457, 95.2), ("Halley's comet", 17.834, 75.32, 3.7e-11),
    ("Uranus", 19.191, 84.011, 14.5), ("Neptune", 30.069, 164.79, 17.1),
    ("Pluto", 39.482, 247.94, 0.0022), ("Haumea", 43.218, 284.12, 0.00067),
    ("Makemake", 45.430, 306.21, 0.0005), ("Eris", 67.864, 559.07, 0.0028),
]


def kepler_data():
    """Real orbits of 14 bodies around the Sun. Their own mass M has almost
    no effect on the orbit time: evolution must learn to leave it out."""
    rows = [{"a": a, "M": m, "T": t} for _, a, t, m in SOLAR_SYSTEM]
    return rows, ["a", "M"], "T",         "T = a * sqrt(a) = a^1.5   (Kepler's third law, T^2 = a^3; M no effect)"


def ohm_data():
    """Current I in milliamps through resistors R (ohms) at voltages V (volts):
    40 random circuits, with 1% measuring error. Room temperature C (15-35)
    is also recorded but has no effect: evolution must learn to leave it out."""
    rows = []
    for _ in range(40):
        v = round(random.uniform(1, 12), 1)
        r = round(random.uniform(10, 200), 0)
        c = round(random.uniform(15, 35), 1)
        rows.append({"V": v, "R": r, "C": c,
                     "I": 1000 * v / r * (1 + random.gauss(0, 0.01))})
    return rows, ["V", "R", "C"], "I",         "I = 1000 * V / R   (Ohm's law in milliamps; C has no effect)"


def gravity_data():
    """Newton's law of gravity, F = G * M * m / d^2, measured in friendly
    units: the pull F (newtons) of a planet of mass M (Earth masses, 0.1-10)
    on an object of mass m (kg, 1-100) at distance r from the planet's
    centre (Earth radii, 1-10). 40 random cases, with 1% measuring error.
    In these units G * (Earth mass) / (Earth radius)^2 = 9.82, so
    F = 9.82 * M * m / r^2 (at the Earth's surface, M = r = 1: weight = 9.82 m)."""
    k = 6.674e-11 * 5.972e24 / 6.371e6 ** 2          # = 9.82
    rows = []
    for _ in range(40):
        big = round(random.uniform(0.1, 10), 2)
        small = round(random.uniform(1, 100), 1)
        r = round(random.uniform(1, 10), 2)
        rows.append({"M": big, "m": small, "r": r,
                     "F": k * big * small / r ** 2 * (1 + random.gauss(0, 0.01))})
    return rows, ["M", "m", "r"], "F",         f"F = {k:.2f} * M * m / r^2   (Newton: F = G * M * m / d^2)"


def einstein_data(ratio=False, close=False):
    """Einstein's gravitational time dilation (general relativity): a clock
    at distance r from the centre of a mass M runs slow, compared with a
    clock far away, by  rate = sqrt(1 - 2 G M / (r c^2)).
    M in solar masses (1-10: neutron stars and small black holes), r in km.
    2 G M_sun / c^2 = 2.954 km (the Schwarzschild radius of the Sun), so
    rate = sqrt(1 - 2.954 * M / r). 40 random clocks between 1.5 and 30
    Schwarzschild radii, with 0.1% measuring error. Newton's gravity gives
    no slowing at all; its weak-field version is rate = 1 - 1.477 * M / r.
    ratio: also record x = M / r, so the formula can be sqrt(1 - 2.954 * x).
    close: put every second clock at 1.05-3 Schwarzschild radii, where the
    square root bends most."""
    rs = 2 * 6.674e-11 * 1.989e30 / 2.998e8 ** 2 / 1000   # km per solar mass
    rows = []
    for i in range(40):
        big = round(random.uniform(1, 10), 2)
        if close and i % 2 == 0:
            far = random.uniform(1.05, 3)
        else:
            far = random.uniform(1.5, 30)
        r = round(rs * big * far, 1)
        rate = math.sqrt(1 - rs * big / r)
        row = {"M": big, "r": r}
        if ratio:
            row["x"] = big / r
        row["rate"] = rate * (1 + random.gauss(0, 0.001))
        rows.append(row)
    variables = ["M", "r", "x"] if ratio else ["M", "r"]
    return rows, variables, "rate", f"rate = sqrt(1 - {rs:.3f} * M / r)   (Einstein; weak-field: 1 - {rs / 2:.3f} * M / r)"


def emc2_data(rest=False):
    """Einstein's E = m c^2 (special relativity). The total energy E of a
    body of mass m moving at speed v is  E = m c^2 / sqrt(1 - v^2 / c^2);
    at rest (v = 0) this is E = m c^2. Friendly units: m in grams (0.1-10),
    b = v / c (the speed as a fraction of light, 0-0.95), E in terajoules.
    c^2 = 8.988e16 J/kg = 89.88 TJ per gram, so
    E = 89.88 * m / sqrt(1 - b^2). 40 random bodies, 0.1% measuring error.
    Newton's physics gives no rest energy and E = (1/2) m v^2 for motion;
    even adding the rest energy, Newton gives E = 89.88 * m * (1 + b^2 / 2),
    which is wrong at high speed.
    rest: every body at rest (b = 0, not recorded), so the law is just
    E = 89.88 * m: can evolution find the size of c^2?"""
    c2 = 2.998e8 ** 2 * 1e-3 / 1e12                    # TJ per gram = 89.88
    rows = []
    for _ in range(40):
        m = round(random.uniform(0.1, 10), 2)
        b = 0.0 if rest else round(random.uniform(0, 0.95), 3)
        e = c2 * m / math.sqrt(1 - b * b)
        row = {"m": m} if rest else {"m": m, "b": b}
        row["E"] = e * (1 + random.gauss(0, 0.001))
        rows.append(row)
    if rest:
        return rows, ["m"], "E", f"E = {c2:.2f} * m   (E = m c^2, c = 2.998e8 m/s)"
    return rows, ["m", "b"], "E", \
        f"E = {c2:.2f} * m / sqrt(1 - b^2)   (Einstein; Newton: {c2:.2f} * m * (1 + b^2 / 2))"


def fibonacci_data(mode="recurrence"):
    """The Fibonacci sequence 1, 1, 2, 3, 5, 8, 13, ... (each number is the
    sum of the two before it), for n = 3 to 30. Four versions:
      recurrence  a = F(n-1), b = F(n-2), and n (no effect): F = a + b
      ratio       only a = F(n-1) and n: F is about 1.618 * a, the golden
                  ratio phi = (1 + sqrt 5) / 2 = 1.618
      closed      only n: F = phi^n / sqrt 5 (Binet's formula). The building
                  blocks have no power or exp, so this should be impossible.
      log         only n, predicting L = ln F: L = 0.4812 * n - 0.8047,
                  a straight line whose slope is ln(phi)."""
    f = [0, 1, 1]
    while len(f) < 31:
        f.append(f[-1] + f[-2])
    rows = []
    for n in range(3, 31):
        if mode == "recurrence":
            rows.append({"a": f[n - 1], "b": f[n - 2], "n": n, "F": f[n]})
        elif mode == "ratio":
            rows.append({"a": f[n - 1], "n": n, "F": f[n]})
        elif mode == "closed":
            rows.append({"n": n, "F": f[n]})
        else:
            rows.append({"n": n, "L": math.log(f[n])})
    phi = (1 + math.sqrt(5)) / 2
    return {"recurrence": (rows, ["a", "b", "n"], "F", "F = a + b   (n has no effect)"),
            "ratio": (rows, ["a", "n"], "F", f"F = {phi:.4f} * a   (golden ratio; rounded to whole numbers)"),
            "closed": (rows, ["n"], "F", "F = 1.618^n / sqrt(5)   (Binet; needs a power the program does not have)"),
            "log": (rows, ["n"], "L", f"L = {math.log(phi):.4f} * n - {math.log(math.sqrt(5)):.4f}   (slope = ln of the golden ratio)"),
            }[mode]


def quiet_name_run(letters):
    """One silent run of evolve_name.py's evolution; returns generations."""
    target = "".join(random.choice(evolve_name.ALPHABET) for _ in range(letters))
    population = [evolve_name.random_dna(target) for _ in range(100)]
    for generation in range(2000):
        if max(evolve_name.fitness(d, target) for d in population) == letters:
            return generation
        population = [evolve_name.mutate(evolve_name.crossover(
            evolve_name.pick_parent(population, target),
            evolve_name.pick_parent(population, target)), 0.05)
            for _ in range(100)]
    return 2000


def names_data(runs):
    """Average generations evolve_name.py needs for names of 2 to 16 letters."""
    print(f"Running evolve_name.py {runs} times for each name length 2 to 16 "
          f"(population 100, mutation 5%)...")
    rows = []
    for letters in range(2, 17):
        gens = [quiet_name_run(letters) for _ in range(runs)]
        rows.append({"L": letters, "G": sum(gens) / runs})
    print("  " + "  ".join(f"L={r['L']}: {r['G']:.1f}" for r in rows) + "\n")
    p = 1 - (1 - 0.05 / 26) ** 100
    hand = f"G = (ln L + 0.5772) / {p:.3f}   (hand-made best-case formula, k = L)"
    return rows, ["L"], "G", hand


def csv_data(path, target):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        rows = [{k: float(v) for k, v in row.items()} for row in reader]
    target = target or columns[-1]
    variables = [c for c in columns if c != target]
    return rows, variables, target, None


# ---------- main -------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Evolve a formula from data.")
    parser.add_argument("--problem", choices=["pendulum", "fall", "kepler", "ohm", "gravity", "einstein", "emc2", "fibonacci", "names"],
                        default="pendulum")
    parser.add_argument("--data", help="CSV file with a header row")
    parser.add_argument("--target", help="column to predict (default: last)")
    parser.add_argument("--population", type=int, default=300)
    parser.add_argument("--generations", type=int, default=60)
    parser.add_argument("--runs", type=int, default=30,
                        help="runs per name length for --problem names")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--ratio", action="store_true",
                        help="einstein: also give x = M / r as a variable")
    parser.add_argument("--close", action="store_true",
                        help="einstein: half the clocks very near the black hole")
    parser.add_argument("--rest", action="store_true",
                        help="emc2: every body at rest, so E = m c^2 only")
    parser.add_argument("--fib", choices=["recurrence", "ratio", "closed", "log"],
                        default="recurrence", help="fibonacci: which version")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)

    if args.data:
        rows, variables, target, known = csv_data(args.data, args.target)
    elif args.problem == "names":
        rows, variables, target, known = names_data(args.runs)
    elif args.problem == "fall":
        rows, variables, target, known = fall_data()
    elif args.problem == "kepler":
        rows, variables, target, known = kepler_data()
    elif args.problem == "ohm":
        rows, variables, target, known = ohm_data()
    elif args.problem == "gravity":
        rows, variables, target, known = gravity_data()
    elif args.problem == "einstein":
        rows, variables, target, known = einstein_data(args.ratio, args.close)
    elif args.problem == "emc2":
        rows, variables, target, known = emc2_data(args.rest)
    elif args.problem == "fibonacci":
        rows, variables, target, known = fibonacci_data(args.fib)
    else:
        rows, variables, target, known = pendulum_data()

    random.shuffle(rows)
    cut = max(1, len(rows) * 3 // 4)
    train, test = rows[:cut], rows[cut:] or rows[:1]
    print(f"Data: {len(rows)} rows, variables {', '.join(variables)}, "
          f"predicting {target}. {len(train)} rows used for evolution, "
          f"{len(test)} held back for testing.")
    print(f"Population {args.population}, {args.generations} generations.\n")

    start = time.time()
    best = evolve(train, variables, target, args)
    spread = statistics_spread([r[target] for r in rows])

    print(f"\nEvolved formula:  {target} = {show(best)}")
    simpler = simplify(best, rows)
    if simpler:
        print(f"Simplified:       {target} = {simpler}")
    print(f"Error on the {len(train)} rows used: "
          f"{error(best, train, target, spread):.4f}   "
          f"error on the {len(test)} held-back rows: "
          f"{error(best, test, target, spread):.4f}")
    print("(error is the typical miss divided by the spread of the data; "
          "0 is perfect)")
    if known:
        print(f"For comparison:   {known}")
        if args.problem == "names" and not args.data:
            p = 1 - (1 - 0.05 / 26) ** 100
            hand = ("/", ("+", ("log", ("var", "L")), ("const", 0.5772)),
                    ("const", p))
            print(f"Hand-made formula's error on all rows: "
                  f"{error(hand, rows, target, spread):.4f}")
    print(f"Time: {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()
