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

--kind class makes a STAND-IN for a real class (still MADE UP), with five
columns and a curved effect of study hours (each extra hour helps less):

    marks = 0.5 * previous + 8 * sqrt(hours) + 0.15 * attendance
            + 0.1 * homework + noise (sd 5), capped at 0-100

previous = last term's marks (30-95), homework = per cent of homework done
(20-100). Default 45 rows (one class). Writes plan_b/standin_class_MADE_UP.csv
"""
import argparse
import csv
import os
import random


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kind", choices=["simple", "class"], default="simple")
    parser.add_argument("--rows", type=int)
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    random.seed(args.seed)
    if args.kind == "class":
        return make_class(args.rows or 45)
    args.rows = args.rows or 60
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


def make_class(rows):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "standin_class_MADE_UP.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["hours", "attendance", "homework", "previous", "marks"])
        for _ in range(rows):
            previous = random.randint(30, 95)
            # better students tend to study, attend and do homework more
            keen = (previous - 62) / 33
            hours = round(min(14, max(0, random.gauss(5 + 3 * keen, 2.5))), 1)
            attendance = round(min(100, max(40, random.gauss(82 + 8 * keen, 9))))
            homework = round(min(100, max(20, random.gauss(70 + 15 * keen, 15))))
            marks = (0.5 * previous + 8 * hours ** 0.5 + 0.15 * attendance
                     + 0.1 * homework + random.gauss(0, 5))
            w.writerow([hours, attendance, homework, previous,
                        round(min(100, max(0, marks)))])
    print(f"Wrote {rows} MADE-UP rows (stand-in class) to {path}")


if __name__ == "__main__":
    main()
