# Teaching Guide - Evolution Models v1.2

*This guide is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (see `LICENSE-lessons.md`); the code is under the MIT License.*

Eight lessons. Each one gives the exact command, what it measured when tested, the assumptions built into the model, and what it **cannot** show. v1.1 replaces v1.0 after Codex's review: it fixes a mating bug in version 2 and tightens the wording.

## Setup

Clone the **full** repository; the round-6 checks need its history:

```
git clone https://github.com/rajab-rajab/evolution-theory.git
cd evolution-theory
git checkout v1.2
```

Run every command from this repository root.

- **Requirements:** Python 3.10 or later, no extra packages. Lesson 8's checks also need Git and a clone whose history includes commit `19f5aa7`. A ZIP download or a shallow clone is **not** enough for that check.
- **Tested environment:** Windows 11 with CPython 3.12.11, on 2026-12-02. Codex independently reproduced the v1.0 commands with CPython 3.12.10.

**Same seed, same result, only in a matching environment.** With the same code, Python version and seed, a run gives the same numbers. Python does not guarantee identical random results across versions. Version 2 also uses `random.binomialvariate` on Python 3.12+ and a different method on older versions. A different seed is a different "history" and can turn out differently, so do not draw conclusions from one seed. The `experiments/` folder holds the multi-seed evidence, and `next-session.txt` records the full history.

**Two kinds of commands:**

- **Classroom commands:** Lessons 1-7, and the checks in Lesson 8. Each takes seconds to about 3 minutes.
- **Regeneration commands:** Lesson 8's full batches, about 45 minutes each. Their results are already saved.

**General limits**

- These are models. The rules and numbers were chosen by people, and many are **not calibrated** to any real species.
- Populations are a few hundred animals, and runs are a few thousand steps. The number of generations was not measured, so time is given in steps.
- A model can show that a mechanism **can** produce a pattern under its rules. Explanations of real living things have to be tested against independent evidence from nature: fossils, DNA and field observation.

---

## Lesson 1 - Cumulative selection vs random guessing (a toy problem)

```
python evolve_name.py Rajab Ali Baig --seed 7
```

**Measured:** "Rajab Ali Baig" was reached from random letters in **23 generations** (2,400 individuals in total). The comparison figure, about 9.5 x 10^16, is 26^12: the expected number of independent uniform guesses for the 12 letters, with the spaces held fixed.

**Shows:** this illustrates why cumulative selection, which keeps small improvements each generation, differs from independent random guessing, **in a target-based toy problem**.

**Assumptions:** there is a fixed **target**, and every string is scored against it.

**Cannot show:** that evolution works in nature. Nature has no target. Lessons 3-8 use models without one.

---

## Lesson 2 - Eight genetics benchmarks

```
python validate_nature.py
```

(about 2 minutes)

**Measured: "8 of 8 benchmarks passed under their stated assumptions."** The script exits with an error status if any benchmark fails.

| Benchmark | What it checks |
|---|---|
| Hardy-Weinberg | genotype proportions after random mating |
| Haldane's map law | recombination fraction vs map distance |
| Drift | loss of diversity at the rate 1/(2N) |
| Neutral fixation | a new neutral mutation fixes with chance 1/(2N) |
| Helpful-mutation fixation | a beneficial mutation fixes with chance about 2s |
| Mutation-selection balance | mean relative viability settles at about e^-U (the load is 1 - e^-U) |
| Breeder's equation | response to selection R = h^2 S |
| Molecular clock | neutral substitutions occur at the mutation rate |

**Shows:** the inheritance code matches these textbook results in the test populations used. The formulas (1/(2N), about 2s, e^-U and so on) hold only under the particular population-size and selection assumptions of each test.

**Cannot show:** that every genetic scenario is implemented correctly, or that the **ecology** (food, temperature, predators) is realistic.

---

## Lesson 3 - Adaptation without a target, the ice age, and harmful mutations

```
python evolve_nature.py --seed 7
```

(about 2 minutes; ice age from 30% to 85% of the run)

**Measured:**

- **Comfort cline.** Founders begin in the warm south, with preferred temperatures centred around 20 C. Preferred temperature was about 15 C at step 1,500, deep in the ice age. At the end it was about 14 C in the south, 10 C in the middle and 9 C in the north. The program reports a comfort-latitude correlation of **-0.61**: a cline.
- **Lag.** After warming, southern animals still preferred about 14 C while living at about 24 C.
- **Harmful mutations.**
  - **Cumulative embryo losses** over the run: **7,382** miscarriages.
  - **In the final population:** about **31 segregating harmful-allele copies per animal**, counting both copies of a gene and whether or not they are recessive. Mean viability was about 0.80.
- **Body size was smaller further north** (correlation -0.65), the opposite of Bergmann's rule. The cold north grows less food in this model. This was deliberately not tuned away.

**Shows:** no gene value was ever chosen as "correct", yet the population changed with the climate. Genetic load and embryo loss arise from the harmful-mutation rules.

**Assumptions:**

- Two copies of every gene, on chromosomes with crossing over.
- Traits are made of several genes.
- Harmful mutations follow a gamma distribution, with serious ones mostly recessive.
- Physics rules: Kleiber's law for metabolism, heat loss through the skin, fat stores in proportion to mass.

**Cannot show:**

- that the cline is local adaptation in the strict sense; that needs a reciprocal-transplant test, not done;
- why comfort lags (gene flow is only a hypothesis);
- how fast real species adapt.

---

## Lesson 4 - Recombination and reproductive costs in a simplified model

Version 2 model, one seed:

```
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --sex
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --males
```

**Measured (v1.1 code):**

| Run | Outcome |
|---|---|
| Asexual | **died out at step 4,125**, with about 26 broken genes per animal shortly before |
| Sexual hermaphrodites | **survived** (160 at step 6,000), with about 10-19 broken genes per animal |
| Males and females | **died out at step 3,666**, earlier than the asexual run |

**Shows:** in this seed and model, recombination kept the number of broken genes lower, and the hermaphrodite population persisted while the asexual one did not. The male/female population, where only females give birth, died out earliest.

**Assumptions:**

- One copy of each gene (simplified genetics).
- Each broken gene adds **15% of the baseline maintenance (energy) cost**; it is not a direct reduction in survival.
- Males give no help.
- The climate includes an ice age.

**Cannot show:**

- **why sex evolved in nature;**
- that the male/female extinction was caused specifically by the twofold cost (mate availability, climate and other factors also act);
- anything general from a **single seed**.

**v1.1 note:** v1.0 and earlier sessions used code that could pair animals with mates that had already died or moved out of range. v1.1 fixed this, which changed the numbers (asexual 3,532 -> 4,125, males 3,426 -> 3,666) but not the pattern for this seed.

---

## Lesson 5 - Parasites and asexual clones (Red Queen idea), one seed

```
python evolve_world.py --seed 7 --steps 6000 --compete
python evolve_world.py --seed 7 --steps 6000 --compete --parasites
```

**Measured (v1.1 code):**

- **Without parasites:** asexual clones appeared from step 500. The sexual animals were **gone by step 1,800**.
- **With parasites:** the sexual animals lasted **until about step 2,700**.
- **Infection rates** of clones vs sexual animals varied between reports. For example, 7% vs 30% at step 600 and 78% vs 9% at step 2,400. There is no consistent ratio.

**Shows:** in this seed, sexual animals persisted longer when parasites that track common immune types were present.

**Assumptions:** 256 immune types; parasites shared across the whole world; one parasite species; an ice age during the run.

**Cannot show:**

- that parasites are *the* reason sex exists in nature (the Red Queen is one hypothesis among several);
- any general rule from one seed.

**v1.1 note:** v1.0 reported about 2,100 vs about 4,200 steps and clones "2-3 times more infected". Those numbers came from the mating bug fixed in v1.1.

---

## Lesson 6 - Prey with and without predators (one selected seed)

```
python evolve_nature.py --seed 10 --climate stable
python evolve_nature.py --seed 10 --climate stable --predators
```

**Measured at step 3,000:**

| | Without predators | With predators |
|---|---|---|
| Prey average size | 0.57 | 0.72 |
| Prey average speed | 0.63 | 0.88 |
| Predators | - | 73 alive (about 1 per 6 prey); mean predator speed 1.66, from a starting value near 1.2 |

**Shows:** in this selected seed, prey were larger and faster at step 3,000 than in the run without predators. Both runs ended **below** the founders' starting size and speed of about 1, so prey did not become larger or faster than their ancestors. The comparison is consistent with predator-associated evolutionary change.

**Assumptions:**

- Catch chance: 17.5% for an equal match.
- Predators must defend territories and need a male within 1 patch to breed.
- 20% of patches have hiding places.
- These constants were chosen so that predators and prey **can** coexist.

**Cannot show:**

- reciprocal coevolution or an arms race (that would need predators whose traits are held fixed);
- typical outcomes. Seed 10 was **chosen** because its predators survive; with default settings, predators survived the full run in about 1-2 of every 10 stable-climate seeds (`experiments/`, rounds 3-4).

---

## Lesson 7 - Extinction is a normal outcome

```
python evolve_nature.py --seed 7 --predators
```

(with an ice age)

**Measured:** predators arrived at step 300. There were 26 at step 600 and 5 at step 900, and they were extinct before step 1,200. The prey survived (576 at the end).

**Shows:** populations can die out even though nothing "wanted" them to.

**Cannot show:** **why** they died out. The decline began before the cooling did. Across many seeds, predators rarely survived the full run in this model even in a stable climate. The diagnostics pointed to difficulty finding mates at low numbers. Cold, food supply and breeding were not separated, so the ice age is **not** established as the cause.

---

## Lesson 8 - Hybrid incompatibility and hybrid vigour

**Classroom check of the mechanism** (about 3 minutes; needs a full Git clone):

```
python experiments/round6_dmi.py checks
```

12 of 12 checks passed. For example:

- crossing `AAbb x aaBB` gives offspring with DMI viability factor 0.5;
- hybrid x hybrid offspring average 0.71875, matching theory.

**Regeneration commands** (about 45 minutes each; results already saved in `experiments/results/round6b_summary.txt`):

```
python experiments/round6_dmi.py all
python experiments/round6_dmi.py reassay_all
python experiments/round6_dmi.py reassay_summary
```

**Measured:** a sea split the prey for steps 450-6,750. They carried 10 Dobzhansky-Muller gene pairs.

- **Starting state:** all DMI loci start in the ancestral state; no derived DMI alleles were planted.
- **The rule:** an imposed, multiplicative **embryo-viability** rule halves survival for each pair where both loci carry a changed allele. It applies to **within-side and cross-side offspring alike**.
- **Incompatibility:** after the first step without the sea, cross-side offspring had a lower DMI viability factor than within-side offspring in **all five simulated worlds**: from -0.08 to -4.8 percentage points. The effect was very small in one world. The confidence intervals excluded zero, but they describe **assay uncertainty within these five simulated populations**, nothing wider.
- **Hybrid vigour:** cross-side offspring had **higher** harmful-mutation-only viability, by +2 to +4.6 points. This is consistent with complementation of partially recessive harmful alleles, the dominance explanation of heterosis. It emerged under the model's programmed harmful-mutation rules; its contribution was not separately measured.
- **Net effect:** total expected embryo viability remained higher across sides in **four of five** worlds.

**Shows:** while two groups are apart, combinations that lower hybrid embryo viability can build up under mutation, drift and selection, with no planning. Meanwhile, cross-side offspring may still have **higher expected embryo viability** overall.

**Assumptions:** 10 gene pairs, a 50% cost per active pair and a 0.001 flip rate, all illustrative and not calibrated.

**Cannot show:**

- **Persistent isolation.** These runs did not demonstrate persistent reproductive isolation. They showed widespread pedigree mixing after contact; genomic ancestry was not measured.
- **Lifetime fitness.** The assay measures embryo viability only, not lifetime reproductive success.
- **Real-world timescales.** The parameters are uncalibrated, and the conversion from steps to generations was not measured.

---

## For teachers: how to use the results honestly

1. Show the **command, seed and environment**, so anyone can check.
2. Separate **what was measured** from **how it is explained**.
3. Mention the **assumptions** behind each lesson.
4. For big conclusions, point to the **multi-seed** evidence in `experiments/`, not one run. Lessons 4-7 are single-seed demonstrations.
5. Faith questions are separate from these mechanisms. The models describe *how* populations change; they do not answer questions of meaning or purpose.
