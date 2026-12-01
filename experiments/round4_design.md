# Round 4 design: physical mate search (Proposal 4)

**Status: FINAL, predeclared.** Reviewed by Codex at commit `9ddc7d3`, and all of its clarifications are included. This file is committed before any round 4 code is written or run. Nothing below may be changed after seeing results.

## Question

Cost-free radius 2 let predators persist (round 3). Does a male mate-search policy that costs movement energy and hunting opportunities change predator persistence compared with the baseline?

## Treatments (the same code; only switches differ)

| Name | Mate radius | Male search | Role |
|---|---|---|---|
| A. Baseline | 1 | off | the current default, unchanged |
| B. Cost-free benchmark | 2 | off | context only; its outcomes need not bound C's |
| C. Search | 1 | **on** | the treatment |

- **Main comparison:** C against A. B gives context.
- C tests the **combined** male-search policy: scent, movement and opportunity cost together. There is no unguided-search control, so the benefit of scent itself cannot be isolated.
- Territory, catch probability, reproduction, mortality and every other constant are unchanged.

## Behaviour in treatment C

1. **Who searches:** adult males only. This is a simplifying assumption for this experiment, not a universal biological default: male pumas respond to female scent marks (Allen et al. 2016), but female brown bears also move a lot during mating (Penteriani et al. 2025). Females keep their existing movement and hunting behaviour. Female searching is to be tested separately later.

2. **Scent map.** At the start of each step, before predators move:

   `scent_new(patch) = SCENT_RETENTION x scent_old(patch) + number of adult females in that patch now`

   - `SCENT_RETENTION = 0.5`.
   - The map is frozen for the whole predator movement phase.
   - There is no diffusion between patches.
   - Old scent stays after females move or die.
   - The scent measures accumulated female occupancy. It does **not** tell a male whether a female is receptive.
   - Neither the retention factor nor the detection threshold (`SCENT_MIN = 0.01`) is empirically calibrated. The puma evidence supports scent communication, not these numbers.

3. **When a male searches instead of hunting.** All of these must hold:
   - he is adult (age at least 24);
   - he is **not** handling a kill (handling still prevents searching);
   - his energy is above `4 x size^0.75`, the existing female breeding threshold reused; this avoids a new coefficient but is not validated;
   - no adult female (any state) is within 1 patch on his side of any barrier, using current positions. He gets no hidden knowledge of a female's energy, recovery timer or territory eligibility.

   Otherwise he hunts exactly as now. The rule is fixed in advance and does not evolve.

4. **What a search step does:**
   - **Reach:** drawn exactly as when hunting (`int(speed)` plus a chance of one more patch).
   - **Sampling:** the candidates are his own patch first, then `LOOK` = 6 random draws of (dx, dy) in [-reach, reach]. Draws are made with replacement, so duplicates are allowed.
   - **Invalid destinations** (off the map, the sea, the other side of a barrier) are skipped.
   - **Choice:** the candidate with the highest frozen scent, judged only on sampled patches (no access to unsampled values). Ties keep the earlier candidate, so the own patch wins a tie; staying in place is allowed.
   - **No scent signal:** if the best scent is at most `SCENT_MIN`, he moves to the first valid sampled patch, which is random because the draws are random. If no draw is valid, he stays.
   - **Costs:** movement cost `0.05 x distance x size^0.75` is charged exactly once, plus the usual upkeep. There is no attack and no second move that step.

5. **Breeding** is unchanged: fresh survivor maps, mate radius 1, territory radius 1.

## Measurements (observe-only)

- **Search:** search steps (= **hunting opportunities forgone**; a search step does not establish that an attack or kill would otherwise have happened), distance moved while searching, and energy spent on that movement.
- **Encounters:** measured after all predators have moved and survived, before breeding. A searching male ending within 1 patch of an adult female is an encounter. Proximity is reported separately from actual matings with males that searched that step.
- **Breeding:** female breeding outcomes as counts **and** percentages. Territory is checked first, so the shares are not causal weights.
- **Offspring:** born = matured + died before maturity + still juvenile.

## Hard checks (a failure stops the experiment)

- **Accounting:** any offspring accounting gap raises an error.
- **Invalid mates:** any invalid mate, prey or predator, raises an error.
- **Physical constraints during search:** distance moved is at most reach x sqrt(2); no attack occurs; no barrier is crossed.
- **Batch runner:** any failed run fails the whole batch.
- **Controls:** with search off, treatments A and B must reproduce round 3 trajectories exactly. This is checked on round 3 seeds before the round 4 runs.

## Analysis

- Fresh seeds **16-25**, stable and ice-age climates, treatments A, B and C: 60 runs. Every run is reported, and climates are analysed separately.
- **Primary outcome:** predators surviving to step 3,000, out of 10.
- **Extinction timing:** extinction is an observed event; survivors are **censored** at 3,000 and never assigned a fake extinction step.
- **Paired comparisons by seed** (C vs A, and B vs A) use these categories:
  - both survived
  - only one survived
  - both died out, compared by extinction step
- No setting is chosen afterward because it produced the most survivors. The default stays A until the results are assessed.

## Predeclared follow-up (round 5), run regardless of the round 4 outcome

Scent retention 0.25, 0.5 and 0.75 with the detection threshold fixed. These are sensitivity settings, not a biological range. Every setting will be reported, and the best-surviving one will **not** be chosen as a new default.
