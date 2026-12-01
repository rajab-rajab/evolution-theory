# Round 6 design: hybrid incompatibility (Dobzhansky-Muller)

**Status: FINAL.** Reviewed once by Codex; all of its changes are included. No further design review. The design is fixed before the evolutionary runs.

## Question

When a sea barrier splits the prey, do incompatible gene combinations arise on the two sides, so that offspring of crosses between the sides survive less often than offspring within a side, at the moment the barrier opens and 1,500 steps later? Without this feature, the sides fully interbred within about 300 steps (session 2).

## Genetics (prey only)

- **Gene pairs:** 10 Dobzhansky-Muller pairs (X1/Y1 ... X10/Y10), 20 new loci at random positions on the 4 chromosomes, from a separate fixed layout generator. Existing loci keep their positions.
- **Alleles:** 0 = ancestral, 1 = derived. **Every DMI locus starts ancestral** in every founder; no derived alleles are planted on either side.
- **Mutation:** a symmetric `0 <-> 1` flip at `DMI_MU = 0.001` per locus per gamete, scaled by `--mutation`. This is an abstract functional-state model, not a measured nucleotide rate. With 20 diploid loci it gives about 0.04 events per offspring, and it allows reversions and repeated origins.
- **Inheritance:** Mendelian, through the existing meiosis with crossing over. **No meiotic drive** (`DMI_DRIVE = 0`). Drive is a legitimate hypothesis but would change the biology; it is not used here to speed things up.
- **Rule, exactly:** for pair i, if an offspring carries at least one derived allele at X_i **and** at least one at Y_i (from either parental chromosome), its embryo viability is multiplied by `(1 - DMI_S)`, with `DMI_S = 0.5`.
  - This is dominant x dominant, so first-generation hybrids are affected.
  - The rule applies to **every** offspring, including within-side offspring. Geography, ancestry labels or "hybrid" status never determine viability directly.
  - It is multiplicative with the existing harmful-mutation viability. With k active pairs the DMI factor is 0.5^k; 10 active pairs leave about 0.098% viability, a strong-effect scenario.
- **Interpretation:** derived alleles are neutral in compatible genetic backgrounds, not universally neutral. Dominant x dominant is one legitimate architecture, not more realistic than recessive or mixed dominance, which affect different hybrid generations (Turelli & Orr 2000). This rule does not implement Haldane's rule.
- **Constants:** 10 pairs, `DMI_S` 0.5 and `DMI_MU` 0.001 are illustrative assumptions, fixed for all of round 6. Conclusions apply to these settings only, not to how fast real species form.

## Timing

No timescale is promised. The often-quoted ~4N_e generations applies only to a new neutral allele that eventually fixes, under simplified assumptions. Most new neutral alleles are lost. Census size, overlapping generations, recurrent mutation, linkage and selection all make any conversion to steps unreliable. If little or no incompatibility evolves in 9,000 steps, that is a valid result. Constructed crosses demonstrate the mechanism without claiming those genotypes evolved.

## Experiment

| | D0 | D1 |
|---|---|---|
| DMI genes | off | on |

- **Shared settings:** stable climate, no predators, no colour-based mate choice, a sea barrier from 5% to 75% of a 9,000-step run (steps 450-6,750), seeds 1-5. 10 runs, all reported as exploratory evidence.

## Measurements

**Primary:** expected embryo viability of offspring from four cross types: west female x west male, east female x east male, west female x east male, and east female x west male.

- **When measured:** when the barrier opens (step 6,750) and 1,500 steps later (step 8,250).
- **Sampling:** equal sampling effort for each cross type. Adults are sampled by their current side.
- **What is reported:** the total expected viability (harmful mutations x DMI) **and** the DMI factor separately, so that harmful mutations or hybrid vigour cannot hide or exaggerate the DMI effect.
- **Missing cases:** if a side has no adult females or males, or a reference viability is zero, the comparison is reported as **unavailable**.
- **Isolation of the assay:** it uses its own random generator, and its gametes are made without mutation, so the simulation's random stream, mutation registry and genetic state are untouched. This is checked: the run must be identical with and without the assays.

**Secondary:**

- the number of derived alleles at each DMI locus on each side
- active incompatible pairs per animal
- mixed-ancestry share; this pedigree statistic is not a measure of genomic introgression
- actual cross-lineage matings, births and miscarriages
- population sizes per side and spatial overlap

**Wording:** reduced hybrid viability, persistent reproductive isolation after renewed contact, and the loss of a lineage are kept apart. None is automatically called "a new species".

## Checks before the long runs (all must pass)

1. Ancestral genotypes, and genotypes with only one derived member of a pair, receive no DMI penalty.
2. A constructed `AAbb x aaBB` cross gives `AaBb` offspring with a DMI factor of 0.5 (one pair).
3. For an unlinked, mutation-free single pair, random F1 x F1 offspring have a mean DMI factor of 0.71875, and either backcross to a parental type gives 0.75.
4. The penalty is multiplicative across pairs; with mutation set to 0, nothing mutates; linkage between DMI loci behaves as specified.
5. With DMI off, runs reproduce the previous implementation exactly, and existing loci keep their positions.
6. Cross assays leave the simulation's random generator and genetic state unchanged.
