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

**Proof that diagnostics change nothing.** The world state must match at every checkpoint and the random-number generator must match at the end:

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
