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

## Lines of descent - mitochondrial Eve, Y-chromosomal Adam, a first pair and Noah's Ark

`evolve_nature.py` now follows two single-parent lines of descent (the `Line` class): the mother-to-child line, like mitochondrial DNA, and the father-to-son line, like the Y chromosome. Every report says where the lines of all living animals meet. Tracking them draws no random numbers, so earlier runs are unchanged: seed 7 (600 steps) and seed 3 `--hermaphrodite` (400 steps) gave the same output as before apart from the new lines, and `validate_nature.py` still passes 8 of 8.

New options: `--start 2` (one first pair on one patch, no harmful mutations), `--noah STEP` (only a father, up to 3 of his grown sons and a wife for each son survive), `--bottleneck STEP,N`, and `--width N` (map width, to change the population size).

**Normal population** (300 founders, ice age):

```
python evolve_nature.py --seed 7 --steps 4000 --report 500
```

Raw output: `results/lines_normal_seed7.txt`.

**Noah's Ark** (the same world, flood at step 2000):

```
python evolve_nature.py --seed 7 --steps 4000 --report 500 --noah 2000
```

Raw output: `results/lines_noah_seed7.txt`.

**A single first pair**, 24 worlds with a stable climate:

```
python evolve_nature.py --start 2 --seed N --steps 3000 --report 300 --climate stable
```

Which seeds survived: `results/lines_pairs_24.txt`. Full output of the two survivors: `results/lines_pair_seed2.txt`, `results/lines_pair_seed21.txt`.

**Population size and the age of the mother-lines' meeting point:**

```
python experiments/lines_vs_population.py
python evolve_formula.py --data experiments/results/lines_vs_population.csv
```

Raw data: `results/lines_vs_population.csv` (columns `females`, `generations`).

Summary of that run: `results/lines_vs_population.txt`. The mother-lines meet further back in larger populations (about 20 generations with 50-60 females, 35-50 with about 115, 100-150 with about 330). At width 40 the lines often had not met in 8000 steps, so its few readings are biased low. Without width 40, a straight line `generations = 0.35 x females` fits slightly better than the formula `evolve_formula.py` evolved (`sqrt(females) x log(females)`, errors 0.52 and 0.55); with it, the evolved formula fits better (0.50 against 0.58). The data are too noisy to decide between them. Both are far below the ideal-population value of 2 x females, because a few mothers leave many children.

## Population model - can one pair become 8.3 billion?

```
python population_model.py --check
python population_model.py --runs 100 --csv experiments/results/population_model_runs.csv
```

Raw output: `results/population_model_check.txt`, `results/population_model.txt`, `results/population_model_runs.csv` (seed 1).

- **Set by hand:** the 10,000 BCE, 1804 and 2026 populations; the hunter-gatherer ceiling, growth limit, disasters and breeding share are assumptions. All were fixed before the first run.
- **Held back for scoring:** nine other known figures, from 1 CE to 2011.
- **Result:** possible, not proved. A pair at 2.3, 2.1 or 0.3 million years ago, and a group of 10,000, all give nearly the same error, so the head counts cannot tell them apart.
- **Weakness:** the model gives nearly twice the known population between 1 CE and 1500.
- **Read with care:** scenarios A to E use the same random seeds, so their equal survival (21 of 100) is one result, not five.
- **With the Flood of Noah (section 4 of the output, 1,000 runs each):** if only three couples have children after 1.9 or 2.0 million years ago, 13-14% of families survive, against 19% without the Flood. The population of 2026 and the error do not change, so the head counts say nothing for or against the Flood. Added later; sections 1 to 3 give exactly the same results as before.
- **Changed after the first trial run:** the survival check only. It compared the model with a theory that ignored the need for a man; it now uses an exact calculation. The model's rules were not changed.
