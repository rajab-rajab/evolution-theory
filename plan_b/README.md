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
| `standin_class_MADE_UP.csv` | `make_practice_data.py --kind class`: a MADE-UP stand-in class of 45, used until real data arrives. Not real students. |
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

## Stand-in class until real data arrives (7 December 2026)

Everything in this section is **MADE UP**. It is a dress rehearsal of the
real analysis, not a finding about students.

`python plan_b/make_practice_data.py --kind class` makes 45 students with
five columns. Students with higher previous marks also tend to study,
attend and do homework more, as in a real class. Hidden rule:

    marks = 0.5·previous + 8·√hours + 0.15·attendance + 0.1·homework + noise (sd 5)

Held-back error (12 held-back students), 200 generations:

| Seed | Evolved formula (simplified) | Evolved | Straight line | True rule |
|---|---|---|---|---|
| 1 | attendance·hours/previous + 0.811·previous + 8.964 | 0.296 | 0.311 | 0.310 |
| 2 | previous + (attendance − previous)/√(hours^0.125·previous/hours) | 0.378 | 0.307 | 0.201 |
| 3 | previous + √hours | 0.598 | 0.393 | 0.263 |
| 4 | previous + (attendance − previous)·hours²/(attendance + previous) | 0.337 | 0.328 | 0.215 |
| 5 | hours + 0.7796·previous + 11.95 | 0.294 | 0.250 | 0.245 |

Straight line (seed 1): marks = −5.63 + 1.85·hours + 0.241·attendance +
0.0576·homework + 0.622·previous.

What this rehearsal shows:

- The evolved formula beat the straight line in 1 of 5 seeds (seed 1, by
  0.015, on 12 students: within noise). The straight line was as good or
  better in the other four.
- **Previous marks dominate.** Every evolved formula is built around
  `previous`; homework was never used. When the columns move together,
  the search cannot tell which one matters, and neither can the straight
  line (it gave attendance 0.24 against a true 0.15).
- The curve in study hours (√hours) appeared only in seed 3, in a formula
  that dropped everything else and was the worst of all (0.598).
- Seed 1's formula, attendance·hours/previous, looks like an insight but
  is not in the rule. Odd-looking formulas from 45 students are most
  likely fitting the noise.
- Even the true rule scores 0.20–0.31, because of the noise. With one
  class, no method can do much better than about 0.25.

Lesson for the real data: use a straight line as the main result, check
the evolved formulas against it for all five seeds, ask for more students
(several classes) if possible, and do not read cause and effect into it.
Previous marks should be in the file, or the effect of hours will be
overstated.

## Real public data: UCI Student Performance (8 December 2026)

Data: the UCI Student Performance dataset, Cortez, P. & Silva, A. (2008),
"Using data mining to predict secondary school student performance",
<https://archive.ics.uci.edu/dataset/320/student+performance>, CC BY 4.0.
1044 records (395 maths + 649 Portuguese) from two Portuguese secondary
schools; some students appear in both courses. These are real students,
but not the author's own class. The converted file is kept locally in
`plan_b/real/` and is not committed.

The conversion to the Plan B columns: hours = weekly study-time band
(1.5 / 3.5 / 7.5 / 11), attendance = from the number of absences,
**homework = first-period grade G1 × 5, previous = second-period grade
G2 × 5**, marks = final grade G3 × 5. So this mostly tests predicting the
final grade from the two earlier grades of the same year. 53 students
have a final mark of 0 (did not sit the final); the analysis was run with
and without them.

Held-back error, 200 generations (261 or 248 held-back students):

| Seed | All 1044: evolved | All 1044: line | Without zeros (991): evolved | Without zeros: line |
|---|---|---|---|---|
| 1 | 0.451 | 0.441 | 0.279 | 0.273 |
| 2 | 0.430 | 0.421 | 0.298 | 0.280 |
| 3 | 0.423 | 0.418 | 0.301 | 0.291 |
| 4 | 0.390 | 0.385 | 0.326 | 0.316 |
| 5 | 0.395 | 0.390 | 0.302 | 0.294 |

Evolved formula: **marks = previous** in all five seeds with the zeros,
and **marks = previous + 1.6 to 1.8** in all five without them. Straight
line without zeros (seed 1): marks = −4.31 + 0.053·hours +
0.0768·attendance + 0.166·homework + 0.809·previous.

What it shows:

- Unlike the made-up class, all ten runs agree: the final grade is about
  the second-period grade (plus about 1.7 marks out of 100 for students
  who sat the final). With real data and 1000 students, the search gives
  a stable, simple answer.
- The straight line was a little better in every seed (by 0.005 to
  0.018), because it also uses the first-period grade and attendance.
  The evolved formula is simpler and almost as good.
- Study hours add almost nothing once the earlier grades are known
  (line coefficients −0.18 to +0.05). This does not mean study does not
  matter: its effect is already inside the earlier grades.
- With the zeros, attendance gets a negative coefficient: the students
  who did not sit the final have no absences recorded. Zero marks should
  be checked, not fitted.
- Students in both courses appear twice, so held-back rows are not fully
  independent of the rows used; the errors may be slightly optimistic.
