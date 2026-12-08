# Data files for the lesson "Discover a Law of Nature from Your Own Measurements"

The lesson itself is `Lesson_Discover_a_Law_from_Your_Measurements.pdf` (English) or `Lesson_Discover_a_Law_from_Your_Measurements_Urdu.pdf` (Urdu), in the repository root.

| File | What it is |
|---|---|
| `pendulum_template.csv` | Empty file with the header line `L,m,T`: length in metres, mass in grams, time of one swing in seconds. Students add one line per measurement. |
| `example_MADE_UP.csv` | 24 **made-up** measurements that look like a class's (lengths to about 1 cm, stopwatch reaction time about 0.15 s, swings of about 15°), for trying the lesson before class. Not real student data. |

Run from the repository root:

```
python evolve_formula.py --data lesson_discover/example_MADE_UP.csv --target T --seed 1
```

Results on the example file (60 generations, the default), seeds 1-5: T = 2.009 √L, a wrong shape (held-back error 0.142), 2 √L, 2 √L, 2.005 √L. Held-back error 0.049-0.064 for the four that found the law; no seed used the mass.

Keep real class data anonymous (no names) and do not commit it to this public repository.
