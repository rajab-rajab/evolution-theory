# Plan B: study hours, attendance and marks

Goal: use `evolve_formula.py` to look for a rough rule linking students'
study hours and attendance to their marks.

**No real student data is in this repository.** `practice_marks_MADE_UP.csv`
is invented by `make_practice_data.py` from a known rule, only to test the
method. Real data goes in `plan_b/real/`, which git ignores, so it is never
committed or pushed.

## Files

| File | What it is |
|---|---|
| `marks_template.csv` | Empty template: `hours,attendance,marks` |
| `make_practice_data.py` | Makes 60 MADE-UP rows: marks = 20 + 5·hours + 0.3·attendance + noise (sd 6), capped 0–100 |
| `practice_marks_MADE_UP.csv` | Its output (seed 1). Not real students. |
| `check_marks.py` | Checks a CSV (numbers only, no name/roll columns, 20+ rows) and prints two baselines on the same held-back rows that `evolve_formula.py` uses |
| `real/` | Put the real, anonymous file here (ignored by git) |

## Steps with real data

1. Fill in the template, one row per student, **no names or roll numbers**.
   Hours = study hours per week; attendance in per cent; marks out of 100.
   Save it as `plan_b/real/marks.csv`.
2. `python plan_b/check_marks.py plan_b/real/marks.csv --seed 1`
3. `python evolve_formula.py --data plan_b/real/marks.csv --target marks --seed 1 --generations 200`
   and repeat with seeds 2–5.
4. Compare each evolved formula's held-back error with the straight line's
   from step 2 (same seed = same held-back rows).

## Test on the made-up data (7 December 2026)

True rule: marks = 20 + 5·hours + 0.3·attendance, plus noise.
Held-back error (typical miss ÷ spread of marks; 0 is perfect, guessing the
average gives about 1). 200 generations, population 300.

| Seed | Evolved formula (simplified) | Evolved | Straight line |
|---|---|---|---|
| 1 | 4·hours + 0.3224·attendance + 24.81 | 0.472 | 0.453 |
| 2 | 1.269·√hours·√(3·hours + attendance) + 4.527·√(3·hours + attendance) | 0.497 | 0.483 |
| 3 | 4.548·hours + 0.4254·attendance + 13.53 | 0.492 | 0.465 |
| 4 | a longer formula with hours^1.5 and √attendance | 0.668 | 0.547 |
| 5 | 4·hours + 0.3709·attendance − √attendance + 28.68 | 0.555 | 0.537 |

What this shows:

- Evolution found the right shape (a straight line in hours and attendance)
  in seeds 1 and 3, with numbers near the true ones (4–4.5 per hour against
  5; 0.32–0.43 per attendance point against 0.3).
- **It never beat the plain straight line** on the held-back rows. With
  noisy data such as marks there is no hidden exact law to find, and the
  extra freedom of evolved formulas fits some of the noise.
- Seeds 2 and 4 gave curved formulas that look meaningful but are not
  (the true rule is straight). Never report one seed's formula alone.
- At the default 60 generations, seed 3 used √(√attendance − 7.383), which
  has no value for attendance below about 54%, so its held-back error was
  infinite. Use `--generations 200`.

So with real data, report the straight line alongside any evolved formula,
and trust an evolved formula only if it beats the line on held-back rows
for most seeds. Correlation in such data is not proof that study hours
*cause* higher marks.
