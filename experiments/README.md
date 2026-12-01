# Experiments

Scripts, exact commands and raw results behind the claims in `next-session.txt`.
Run all commands from the repository folder (`Evolution Theory`).

## Round 1 - fixes from ChatGPT's first review (commit `edca58a`)

The "old" version is the code before the fixes (commit `5a9934b`):

```
mkdir old
git show 5a9934b:evolve_nature.py > old/evolve_nature.py
```

**Direct checks** (mate validity, `--mutation 0`, catch chance):

```
python experiments/round1_check_fix.py old
python experiments/round1_check_fix.py .
```

Raw output: `results/round1_check_fix_old.txt`, `results/round1_check_fix_new.txt`.

**Old vs new**: seeds 1-5, stable and ice-age climates, 3000 steps, predators on. Each call prints one line:

```
python experiments/round1_compare.py <folder> <old|new> <seed> <stable|iceage>
```

Raw output: `results/round1_old_vs_new.tsv`. Columns:

- `prey_extinct_step` and `pred_extinct_step`: `-` means the species never died out.
- `pred_speed`: `nan` when no predators are left.

## Round 2 - why do predators die out? (ChatGPT proposal 2)

These are observe-only diagnostics (the `Diag` class in `evolve_nature.py`). They never draw a random number and never change an animal.

**Evidence that diagnostics change nothing.** Selected totals must match at every 100-step checkpoint and the random-number generator must match at the end. The totals are prey and predator counts, kills, births and summed energy. This compares selected totals, not the entire world state.

```
python experiments/round2_identical.py 3 stable 1500
python experiments/round2_identical.py 4 iceage 1200
```

**The diagnostic runs**: one CSV per run, one row per 50 steps:

```
python experiments/round2_diagnose.py <seed> <stable|iceage>
python experiments/round2_diagnose.py summary
```

Raw output: `results/round2/diag_<climate>_<seed>.csv`; summary in `results/round2_summary.txt`.

CSV columns:

| Column | Meaning |
|---|---|
| `death_ageing`, `death_starvation` (`_juvenile`, `_adult`) | Predator deaths by cause |
| `energy_gain_offered`, `energy_gain_kept` | Energy from kills: before and after the fat-store cap |
| `cost_metabolism`, `cost_temperature`, `cost_movement`, `cost_speed` | Energy spent |
| `hunting_steps`, `handling_steps` | Steps spent hunting or eating |
| `prey_present`, `prey_all_hidden` | Whether prey were in the patch, and whether all were hidden |
| `attacks`, `kills`, `catch_chance_sum`, `rivals_sum` | Hunt outcomes |
| `female_*` | Why each adult or juvenile female did or did not breed that step |
| `offspring_attempted`, `offspring_embryo_lost`, `offspring_born`, `reached_maturity` | Offspring outcomes |
| `invalid_prey_mate`, `invalid_predator_mate` | Mates that were not alive or not in range (should be 0) |
| `pred_*`, `prey*` | Population snapshots at the end of each window |

Note: `reached_maturity` includes the founders, and births and maturations in one window need not belong to the same cohort. For birth-to-maturity tracking, use round 3's `cohort_*` counters.

## Round 3 - does restricted mate access cause poor predator replacement? (ChatGPT proposal 3)

Predator mate-search radius is now its own setting (`--mate-radius`, constant `PRED_MATE_RADIUS`). It used to be the territory radius. The default stays 1: three round 2 runs were re-run with it, and all 45 earlier CSV columns matched exactly.

Predeclared design:

- Seeds 6-15, stable and ice-age climates.
- Mate radius 1 vs 2. Radius 2 is a diagnostic perturbation, not a biological estimate, and mating over it costs nothing extra.
- Territory radius and every other rule unchanged.

```
python experiments/round3_mate_radius.py all
python experiments/round3_mate_radius.py summary
```

New counters:

| Column | Meaning |
|---|---|
| `female_no_male_in_radius` | Mature males exist on her side of the map, but none within the radius |
| `nearest_male_distance_sum` | Sum of the distance to the nearest mature male in those cases |
| `female_no_male_anywhere` | No mature male in the whole population |
| `cohort_matured`, `cohort_died_juvenile` | Offspring born in the world, founders excluded |
| `cohort_unfinished` | Offspring still juvenile at the end, fate unknown |
| `energy_to_litters` | Energy mothers gave to their young |

Raw output: `results/round3/run_*.csv` (one row per run) and `results/round3/diag_*.csv` (50-step windows); summary in `results/round3_summary.txt`.
