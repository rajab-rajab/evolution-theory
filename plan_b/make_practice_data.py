"""Make a MADE-UP practice file for Plan B (no real students).

The marks come from a rule chosen here, plus random noise, so we know the
right answer and can check whether evolve_formula.py finds it before it is
used on real data:

    marks = 20 + 5 * hours + 0.3 * attendance + noise   (capped at 0-100)

hours      = study hours per week (0-10)
attendance = attendance in per cent (50-100)
noise      = normal, standard deviation 6 marks (everything the rule leaves out)

Usage:  python plan_b/make_practice_data.py [--rows 60] [--seed 1]
Writes plan_b/practice_marks_MADE_UP.csv
"""
import argparse
import csv
import os
import random


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rows", type=int, default=60)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    random.seed(args.seed)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "practice_marks_MADE_UP.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hours", "attendance", "marks"])
        for _ in range(args.rows):
            hours = round(random.uniform(0, 10), 1)
            attendance = random.randint(50, 100)
            marks = 20 + 5 * hours + 0.3 * attendance + random.gauss(0, 6)
            w.writerow([hours, attendance, round(min(100, max(0, marks)))])
    print(f"Wrote {args.rows} MADE-UP rows to {path}")


if __name__ == "__main__":
    main()
