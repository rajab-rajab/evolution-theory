"""Check a Plan B CSV before evolving a formula, and give a baseline to beat.

1. Checks the file: a header row, numbers only, no empty cells, and no column
   that looks like a name or roll number (the file must be anonymous).
2. Uses the SAME split as evolve_formula.py with the same --seed (3/4 of the
   rows for fitting, 1/4 held back), and prints the held-back error of two
   simple baselines, measured the same way (typical miss / spread of marks):
     - always guess the average mark            (error about 1)
     - a straight line, marks = a + b*x1 + c*x2 ... (least squares)
   An evolved formula is only worth reporting if its held-back error is
   clearly lower than the straight line's.

Usage:  python plan_b/check_marks.py FILE.csv [--target marks] [--seed 1]
"""
import argparse
import csv
import math
import random

NAME_WORDS = ("name", "roll", "id", "cnic", "phone", "father", "student")


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []
        raw = list(reader)
    problems = []
    for c in columns:
        if any(w in c.lower() for w in NAME_WORDS):
            problems.append(f"column '{c}' may identify students: remove it")
    rows = []
    for n, r in enumerate(raw, start=2):
        try:
            rows.append({k: float(v) for k, v in r.items()})
        except (TypeError, ValueError):
            problems.append(f"line {n}: not all numbers ({dict(r)})")
    return columns, rows, problems


def spread(values):
    m = sum(values) / len(values)
    sd = math.sqrt(sum((v - m) ** 2 for v in values) / len(values))
    return sd if sd > 0 else 1.0


def solve(a, b):
    """Solve a x = b by Gaussian elimination (small systems only)."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        if abs(m[i][i]) < 1e-12:
            raise ValueError("variables are not independent")
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


def fit_line(rows, variables, target):
    xs = [[1.0] + [r[v] for v in variables] for r in rows]
    ys = [r[target] for r in rows]
    k = len(xs[0])
    a = [[sum(x[i] * x[j] for x in xs) for j in range(k)] for i in range(k)]
    b = [sum(x[i] * y for x, y in zip(xs, ys)) for i in range(k)]
    return solve(a, b)


def err(predict, rows, target, sd):
    return math.sqrt(sum((predict(r) - r[target]) ** 2 for r in rows)
                     / len(rows)) / sd


def main():
    parser = argparse.ArgumentParser(description="Check a Plan B CSV.")
    parser.add_argument("file")
    parser.add_argument("--target", help="column to predict (default: last)")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()

    columns, rows, problems = load(args.file)
    target = args.target or (columns[-1] if columns else None)
    if target not in columns:
        problems.append(f"no column '{target}'")
    if len(rows) < 20:
        problems.append(f"only {len(rows)} rows; at least 20, better 40+")
    if problems:
        print("PROBLEMS - fix these first:")
        for p in problems:
            print("  -", p)
        return
    variables = [c for c in columns if c != target]
    print(f"OK: {len(rows)} rows, variables {', '.join(variables)}, "
          f"predicting {target}.")

    # Same split as evolve_formula.py --data FILE --seed N
    random.seed(args.seed)
    random.shuffle(rows)
    cut = max(1, len(rows) * 3 // 4)
    train, test = rows[:cut], rows[cut:] or rows[:1]
    sd = spread([r[target] for r in rows])

    mean = sum(r[target] for r in train) / len(train)
    print(f"Held-back error, always guess the average ({mean:.1f}): "
          f"{err(lambda r: mean, test, target, sd):.4f}")
    coef = fit_line(train, variables, target)
    line = lambda r: coef[0] + sum(c * r[v] for c, v in zip(coef[1:], variables))
    text = " + ".join([f"{coef[0]:.3g}"] +
                      [f"{c:.3g}*{v}" for c, v in zip(coef[1:], variables)])
    print(f"Straight line:  {target} = {text}")
    print(f"Held-back error, straight line: {err(line, test, target, sd):.4f}  "
          f"(error on fitted rows {err(line, train, target, sd):.4f})")
    print(f"\nNext: python evolve_formula.py --data {args.file} "
          f"--target {target} --seed {args.seed}")


if __name__ == "__main__":
    main()
