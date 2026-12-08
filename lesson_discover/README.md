# Data files for the classroom lessons

The lessons are in the repository root, in English and Urdu (`_Urdu`):

- `Lesson_Discover_a_Law_from_Your_Measurements.pdf`: the pendulum law (files `pendulum_*` and `example_MADE_UP.csv`).
- `Lesson_Plant_Growth_and_Sunlight.pdf`: plant growth and sunlight (files `plants_*`).

## Pendulum lesson

| File | What it is |
|---|---|
| `pendulum_template.csv` | Empty file with the header line `L,m,T`: length in metres, mass in grams, time of one swing in seconds. Students add one line per measurement. |
| `example_MADE_UP.csv` | 24 **made-up** measurements that look like a class's (lengths to about 1 cm, stopwatch reaction time about 0.15 s, swings of about 15°), for trying the lesson before class. Not real student data. |

Run from the repository root:

```
python evolve_formula.py --data lesson_discover/example_MADE_UP.csv --target T --seed 1
```

Results on the example file (60 generations, the default), seeds 1-5: T = 2.009 √L, a wrong shape (held-back error 0.142), 2 √L, 2 √L, 2.005 √L. Held-back error 0.049-0.064 for the four that found the law; no seed used the mass.

## Plant growth lesson

| File | What it is |
|---|---|
| `plants_template.csv` | Empty file with the header line `day,sun,height`: day since planting, hours of direct sun at that place (6, 3 or 1; not 0, which a formula might divide by), height in cm. One line per plant per measuring day. |
| `plants_example_MADE_UP.csv` | **Made-up** data, not real: 9 plants (3 each at 6, 3 and 1 hours of sun), days 4-22 every two days (90 rows). S-shaped (logistic) growth, plants differing by about 12%, measuring error about 3 mm, shaded plants stretching taller. |

```
python evolve_formula.py --data lesson_discover/plants_example_MADE_UP.csv --target height --seed 1
python plan_b/check_marks.py lesson_discover/plants_example_MADE_UP.csv --target height --seed 1
```

Results on the example file (60 generations), seeds 1-5, held-back error evolved / straight line: 0.174 / 0.177, 0.209 / 0.186, 0.187 / 0.177, 0.239 / 0.199, 0.212 / 0.205. Every seed found about 1.5 cm a day and taller plants with less sun; only seed 1 beat the straight line (by 0.003), and its formula is itself a straight line, 1.537 day - 0.463 sun - 4.38.

Keep real class data anonymous (no names) and do not commit it to this public repository.
