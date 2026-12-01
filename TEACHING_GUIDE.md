# Teaching Guide - Evolution Models v1.0

Eight lessons. Each one gives the exact command, what it measured when tested, the assumptions built into the model, and what it **cannot** show.

**Version.** Tag `v1.0`. Every command was run on 2026-12-02 from a fresh clone of this repository at commit `142a951`. The code in `v1.0` is identical to that commit; only this guide and the README were added. Python 3.10 or later, no extra packages.

**Same seed, same result.** A run with the same seed and settings gives the same numbers every time. A different seed is a different "history" and can turn out differently, so do not draw conclusions from one seed. The `experiments/` folder holds the multi-seed evidence, and `next-session.txt` records the full history.

**General limits of all lessons**

- These are models: the rules and numbers were chosen by people, and many are **not calibrated** to any real species.
- Populations are a few hundred animals, and runs are a few thousand steps. The number of generations was not measured, so time is given in steps.
- A model can show that a mechanism **can** produce a pattern. It cannot prove that the same mechanism caused that pattern in nature. That proof comes from fossils, DNA and field observation.

---

## Lesson 1 - Selection is not random guessing

```
python evolve_name.py Rajab Ali Baig --seed 7
```

**Measured:** "Rajab Ali Baig" evolved from random letters in **23 generations** (2,400 individuals). Pure random guessing would need about 9.5 x 10^16 tries.

**Shows:** keeping the small improvements in each generation is vastly faster than chance. That answers the claim that evolution is "too improbable".

**Assumptions:** there is a fixed **target**, and the program scores every string against it.

**Cannot show:** that evolution works. Nature has no target, so this is the weakest lesson. Lessons 3-8 use models without a target.

---

## Lesson 2 - The genetics follows real laws

```
python validate_nature.py
```

(about 2 minutes)

**Measured: 8 of 8 laws reproduced.**

| Law | What it says |
|---|---|
| Hardy-Weinberg | gene shares after random mating |
| Haldane's map law | how often genes are shuffled by crossing over |
| Genetic drift | diversity is lost by chance at the rate 1/(2N) |
| Neutral fixation | a new neutral mutation takes over with chance 1/(2N) |
| Helpful-mutation fixation | a helpful mutation takes over with chance about 2s |
| Mutation load | average fitness settles at e^-U |
| Breeder's equation | response to selection R = h^2 S |
| Molecular clock | neutral changes accumulate at the mutation rate |

**Shows:** the inheritance code behaves like real genetics in these textbook situations.

**Cannot show:** that the **ecology** (food, temperature, predators) is realistic. These checks test the genetics only.

---

## Lesson 3 - Adaptation without a target, the ice age, and hidden mutations

```
python evolve_nature.py --seed 7
```

(about 2 minutes; ice age from 30% to 85% of the run)

**Measured:**

- **Preferred temperature tracks the climate.** It starts at 20 C everywhere. By step 1,500, deep in the ice age, it is about 15 C. At the end it differs by zone: about 14 C in the south, 10 C in the middle and 9 C in the north. Correlation with latitude **-0.61**: a cline, colder-tolerant animals further north.
- **Evolution lags behind the climate.** After warming, southern animals still prefer about 14 C while living at about 24 C.
- **Hidden harmful mutations:** about **31 per animal**, causing **7,382 miscarriages** in total. Viability is about 0.80.
- **Body size was smaller in the cold** (correlation -0.65), the opposite of Bergmann's rule. The cold north grows less food in this model. This was deliberately **not** tuned away.

**Shows:** no gene value was ever chosen as "correct", yet the population adapted. It also shows how genetic load and miscarriage arise from partially recessive harmful mutations.

**Assumptions:**

- Two copies of every gene, on chromosomes with crossing over.
- Traits are made of several genes.
- Harmful mutations follow a gamma distribution, with serious ones recessive.
- Physics rules: Kleiber's law for metabolism, heat loss through the skin, fat stores in proportion to mass.

**Cannot show:**

- that this cline is local adaptation in the strict sense; that would need a reciprocal-transplant test, which was not done;
- why comfort lags (gene flow is a hypothesis only);
- how fast real species adapt.

---

## Lesson 4 - Why sex exists: shuffling genes, and the twofold cost of males

Version 2 model, same seed:

```
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --sex
python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5 --males
```

**Measured:**

| Run | Outcome |
|---|---|
| Asexual | **extinct at step 3,532**; broken genes pile up (error catastrophe) |
| Sexual hermaphrodites | **survived** (204 at step 6,000) |
| Males and females | **extinct at step 3,426**, even earlier than asexual: only half the population gives birth |

**Shows:**

- Sex can rescue a population from a heavy mutation load, because shuffling genes can produce children with fewer broken genes than either parent.
- Males impose a "twofold cost" that sex must pay for.

**Assumptions:** version 2 uses simplified genetics (one copy of each gene). Every broken gene costs the same 15%. Males give no help.

**Cannot show:** the real-world size of these effects. Earlier sessions tested this on 1-3 seeds (see `next-session.txt`).

---

## Lesson 5 - The Red Queen: parasites and the value of sex

```
python evolve_world.py --seed 7 --steps 6000 --compete
python evolve_world.py --seed 7 --steps 6000 --compete --parasites
```

**Measured:**

- **Without parasites:** asexual clones appeared from step 500 and **replaced the sexual animals by about step 2,100**.
- **With parasites:** sexual animals held out **until about step 4,200**. Clones were usually about **2-3 times more often infected** than sexual animals (for example 77% vs 26%, and 59% vs 20%). In the end the clones still won, here during the ice-age crash.

**Shows:** parasites that adapt to the most common immune types favour genetic variety, so sex holds on longer (the Red Queen hypothesis).

**Assumptions:** 256 immune types; parasites shared across the whole world in version 2; one parasite species.

**Cannot show:** that parasites are *the* reason sex exists in nature. It is one well-supported hypothesis among several.

---

## Lesson 6 - Predators and prey shape each other

Same seed, without and with predators:

```
python evolve_nature.py --seed 10 --climate stable
python evolve_nature.py --seed 10 --climate stable --predators
```

**Measured at step 3,000:**

| | Without predators | With predators |
|---|---|---|
| Prey average size | 0.57 | **0.72** |
| Prey average speed | 0.63 | **0.88** |
| Predators | - | 73 alive (about 1 per 6 prey); predator speed rose from 1.2 to **1.66** |

**Shows:** where predators persist, prey evolve to be bigger and faster, and the predators get faster too. This is consistent with coevolution.

**Assumptions:**

- Catch chance: 17.5% for an equal match.
- Predators must defend territories and need a male within 1 patch to breed.
- 20% of patches have hiding places.
- These constants were chosen so that predators and prey **can** coexist.

**Cannot show:**

- **An arms race:** that would need a comparison with predators whose traits are held fixed.
- **Typical outcomes.** Seed 10 is one where predators survive. With the default settings, predators survived the full run in only about 1-2 of every 10 stable-climate seeds (`experiments/`, rounds 3-4).

---

## Lesson 7 - Extinction is a normal outcome

```
python evolve_nature.py --seed 7 --predators
```

(with an ice age)

**Measured:** predators arrived at step 300 and peaked early. They fell to 26 by step 600 and 5 by step 900, and were **extinct before step 1,200**, during the early cooling. Prey survived (576 at the end).

**Shows:** populations can die out even though nothing "wanted" them to.

**Cannot show:** **why** they died out. In this seed the decline began before the cooling did. Across many seeds, predators rarely survived the full run in this model even in a stable climate (`experiments/` rounds 2-5). The diagnostics pointed to difficulty finding mates when numbers were low. Cold, food supply and breeding were not separated, so the ice age is **not** established as the cause.

---

## Lesson 8 - The first step toward new species: hybrid incompatibility and hybrid vigour

**Check the mechanism** (about 3 minutes):

```
python experiments/round6_dmi.py checks
```

12 of 12 checks passed. For example:

- crossing `AAbb x aaBB` gives offspring with viability factor 0.5;
- hybrid x hybrid offspring average 0.71875, matching theory.

**The full experiment** (about 45 minutes; results already saved in `experiments/results/round6b_summary.txt`):

```
python experiments/round6_dmi.py all
python experiments/round6_dmi.py reassay_all
python experiments/round6_dmi.py reassay_summary
```

**Measured:** a sea split the prey for steps 450-6,750. The prey carried 10 gene pairs; each changed gene is harmless alone, but changed genes at both loci of a pair cut embryo survival in half. All genes started in their original form, and nothing was planted.

- After the first step without the sea, cross-side offspring had a lower gene-clash survival factor than within-side offspring in **all five simulated worlds**: between -0.08 and -4.8 percentage points, with assay intervals excluding zero. The effect was very small in one world.
- Cross-side offspring also had **higher** survival from the point of view of harmful mutations, by +2 to +4.6 points. This is **hybrid vigour**, consistent with each side's recessive harmful mutations being masked in hybrids.
- Total survival remained higher across sides in **four of five** worlds.
- After contact, the sides mixed widely.

**Shows:** while two groups are apart, barriers to interbreeding can begin to build up from ordinary mutation, drift and selection, with no planning. Hybrids may still be **fitter** at first.

**Assumptions:** 10 gene pairs; a 50% cost per clashing pair; a 0.001 flip rate. All are illustrative, not calibrated.

**Cannot show:** that **new species formed**. They did not; the sides merged again. It also says nothing about how fast real species form, because real isolation usually lasts far longer.

---

## For teachers: how to use the results honestly

1. Show the **command and seed**, so anyone can check.
2. Separate **what was measured** from **how it is explained**.
3. Mention the **assumption** behind each lesson.
4. For big conclusions, point to the **multi-seed** evidence in `experiments/`, not one run.
5. Faith questions are separate from these mechanisms. The models describe *how* populations change; they do not answer questions of meaning or purpose.
