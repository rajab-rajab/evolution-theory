# Round 4 design: physical mate search (Proposal 4)

**Status: DRAFT for review.** Nothing below has been implemented or run. The design is fixed here before any comparison, so it cannot be adjusted after seeing results.

## Question

Cost-free radius 2 let predators persist (round 3). Do predators that must physically travel to find mates persist better than the baseline? Travel costs movement energy and lost hunting steps.

## Treatments (the same code; only switches differ)

| Name | Mate radius | Physical search | Purpose |
|---|---|---|---|
| A. Baseline | 1 | off | the current default, unchanged |
| B. Benchmark | 2 | off | the cost-free upper reference from round 3 |
| C. Search | 1 | **on** | the treatment |

Territory, catch probability, reproduction, mortality and all other constants are unchanged in every treatment.

## The search behaviour (treatment C)

1. **Who searches:** adult males only. Females keep their current behaviour: they stay, hunt, and breed when a mature male is within 1 patch and no other adult female is within 1 patch. This follows a common pattern in solitary carnivores (males range to find females; for example, male pumas responding to female scent marks, Allen et al. 2016). It does not calibrate distances or costs.
2. **What they can sense (no global knowledge):** each step, every adult female leaves scent of strength 1 in her patch. Scent in every patch decays by half each step (`SCENT_DECAY = 0.5`) and is not blocked by cover. A male samples the same `LOOK` = 6 random patches within his movement reach that he would sample when hunting, plus his own patch. He only knows the scent in those patches.
3. **When a male searches instead of hunting:** only if all of these hold:
   - he is adult and not handling a kill;
   - his energy is above the breeding-readiness level used for females (`4 x size^0.75`);
   - no adult female is within 1 patch.

   Otherwise he hunts exactly as now. The rule is fixed in advance and does not evolve.
4. **What a search step does:** the male moves to the sampled patch with the most scent. If no sampled patch has scent above 0.01, he moves to one random sampled patch. The move uses the existing reach limit and the existing movement cost (`0.05 x distance x size^0.75`). He does **not** hunt in that step: no second free move, and no attack.
5. **Breeding** is unchanged: the same fresh survivor maps, mate radius 1, and territory radius 1.

## New constants (not calibrated)

- `SCENT_DECAY = 0.5`
- Scent detection threshold 0.01

These are model assumptions. If round 4 is promising, a later round should test sensitivity to them.

## Measurements (observe-only, as in rounds 2-3)

- **Search:** search steps (= hunting steps given up), distance moved while searching, energy spent on search movement.
- **Encounters:** steps where a searching male ends within 1 patch of an adult female.
- **Breeding:** female breeding outcomes with counts **and** percentages. Territory is checked first, so the shares are not causal weights.
- **Offspring:** born = matured + died before maturity + still juvenile. This identity is checked in every run.
- **Primary outcome:** predators surviving to step 3,000, out of 10. **Secondary:** extinction step among extinct runs, labelled as censored, plus prey numbers.

## Seeds and analysis

- Fresh seeds **16-25**, stable and ice-age climates, all 3 treatments: 60 runs.
- Every run is reported; climates are analysed separately; each seed is a replicate, paired across treatments.
- No setting is chosen afterward because it produced the most survivors.
- The default stays at treatment A until the results are assessed.
