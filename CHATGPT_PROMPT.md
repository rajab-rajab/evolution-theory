# Prompt for ChatGPT

Copy everything between the two lines below into a new ChatGPT chat.
If ChatGPT can read GitHub (GitHub connector, or the repo made public), also
give it the link https://github.com/rajab-rajab/evolution-theory; otherwise
paste `evolve_nature.py` after the prompt when it asks for code.

---

I am building a teaching model of evolution in plain Python (no extra
packages). My goal is to make it as close to real nature as possible, so that
it reproduces patterns seen in real organisms - without ever building the
answer in. I work on the code with Claude (Claude Code, on my computer), which
writes and runs the code. I would like you to be the second expert: the
reviewer and research adviser. Please read this summary of where the project
is now.

## Files
- `evolve_name.py` - version 1: evolves a name from random letters (has a target; only answers the "too improbable" objection).
- `evolve_world.py` - version 2: no target. Creatures on a 40-cell strip with an ice age. One copy of each gene, simplified rules. Kept unchanged so old results reproduce.
- `evolve_nature.py` - version 3, the main model (below).
- `validate_nature.py` - runs version 3's genetics code in textbook populations and checks it against theory.

## Version 3: what is in it
Genetics:
- Diploid. 4 chromosomes of 1 Morgan; crossovers are Poisson (no interference).
- Traits are polygenic: comfort temperature, log body size, speed, litter size and colour each come from 6 additive loci, plus environmental noise. Trait mutation: 0.004 per locus per gamete, Gaussian effect.
- Harmful mutations: U = 0.5 per diploid genome per generation. Effects s come from a gamma distribution (shape 0.3, mean 0.05, capped at 1). Dominance h = 0.5 * e^(-7s), so serious mutations are recessive. They act as embryo viability, so they show up as miscarriages. Mutations everyone carries are counted as fixed load.
- 16 neutral markers (infinite alleles) are used for diversity and Fst. 3 tightly linked immune loci (4 alleles each) act like MHC.
- Mating: separate sexes, a mate within 1 patch. Optional female choice by colour similarity. Optional asexual, hermaphrodite and clone-competition modes.

Ecology:
- 20 x 30 grid, from 30 C in the south to -10 C in the north. Seasons every 24 steps (stronger in the north). An optional ice age (-15 C from 45% to 70% of the run).
- Plants regrow logistically, faster when warm.
- Metabolism ~ size^0.75 (Kleiber). Heat cost = 0.012 x |temperature - comfort| x size^(2/3) (Newton's cooling through the skin).
- Fat stores max 8 x size. Bigger animals usually feed first.
- Juveniles eat less until mature (age 12), which creates a litter-size trade-off. Mothers give half their energy to the litter.
- Gompertz ageing. Animals look at 6 random patches within their speed range.
- A small energy cost for speed (muscle upkeep).
- Parasites per 5x5 region, matching-allele on immune haplotypes (Red Queen).
- Optional sea barrier (west/east) for speciation tests.

Predators (`--predators`):
- A second species that evolves too (own genes for comfort, size, speed). 40 arrive at step 300.
- Catch chance = 0.35 x 2 x logistic(speed difference) x 1/(1 + (prey size / predator size)^3). In practice: 17.5% for an equal match, about 32% for a starting predator against a starting prey, up to 70% for slow tiny prey.
- 5 steps eating after a kill. They gain 30% of a prey body worth 15 x size. Maturity at 24, rest 12 steps between litters.
- A female breeds only if no other adult female is within her 3x3 territory.
- 20% of patches are cover that hides 2 prey. Prey value cover 1.3x once predators exist.

## Validation (all pass, 8 of 8)
These checks validate the genetics engine in these specific textbook scenarios. They do NOT validate the ecology (predators, thermal physiology, plant growth) or the whole simulation.

| Law | Model | Theory |
|---|---|---|
| Hardy-Weinberg after one generation | chi2 0.71 | < 5.99 |
| Haldane's map law at 0.5 M | 0.316 | 0.316 |
| Drift, diversity kept after 60 generations (N = 50) | 0.561 | 0.547 |
| Fixation of a new neutral mutation (N = 25) | 0.0225 | 0.0200 |
| Fixation of a helpful mutation (N = 25, s = 0.05) | 0.090 | 0.096 |
| Mutation load (U = 0.5) | 0.598 / 0.606 | e^-U = 0.607 |
| Breeder's equation | 2.38 | 2.40 |
| Molecular clock (mu = 0.002) | 0.00185 / 0.00194 | 0.00200 |

## Results so far (3000 steps; seeds 1, 3, 7 unless stated)
- **A comfort cline every time:** the comfort-latitude correlation was -0.2 to -0.7. That is a cline, not yet proof of local adaptation; a reciprocal-transplant test (Kawecki & Ebert 2004) is still to do. During the ice age, comfort fell from 20 C to about 5-14 C, and it lagged behind when the climate warmed.
- **Comfort drift:** comfort stays below the southern temperature even in a stable climate. One HYPOTHESIS is gene flow from the colder middle zone ("gene swamping"). It is not tested: removing seasons made the drift smaller (17 C south, 13.5 C middle), but that does not isolate migration as the cause.
- **Body size:** without predators it shrinks from 1.0 to about 0.4-0.6, and is SMALLER in the cold (the reverse of Bergmann's rule). The cold north grows less food (a resource rule). We did not tune this away.
- **Genetic load:** about 30-39 harmful mutations per animal; viability about 0.78.
- **Fst between zones:** about 0.01.
- **Barrier:** under the sea, Fst between west and east rose to 0.16. Once the sea went, the two sides fully interbred within about 300 steps. No speciation (there are no Dobzhansky-Muller incompatibilities yet).
- **Predators, stable climate, seed 7:** predators coexisted for the whole run (85-110 of them). Prey size 0.55 -> 0.93 and prey speed 0.63 -> 1.03 compared with no predators. Predators sped up from 1.2 to about 1.4. This is consistent with an arms race but does not prove one; the proper test compares evolving predators with predators whose traits are held fixed. On seed 3 they lasted to about step 2700; on seed 1 they died out at about step 900.
- **Predators with an ice age:** they died out in all 3 seeds. They never followed the prey north.
- **Without territories and hiding places**, predators either ate every prey animal or starved (classic predator-prey instability).

## Known limits
- Populations are small: about 300-1100 prey and 40-110 predators.
- Runs cover only about 100 generations.
- Most comparisons use 3 seeds.
- Harmful mutations are not at equilibrium by the end of a run.
- Prey do not flee; they only favour cover.
- There is one predator species.
- Many constants were chosen by hand. Some (catch rate, territories, hiding places) were tuned until predators and prey could coexist.

## What I would like from you
1. **Realism review.** Which rules or numbers above are furthest from real biology? Rank the top 5 problems by how much they could distort the results.
2. **Real-world numbers.** For each constant you think is wrong, give a realistic value or range from published studies. Say what kind of organism it applies to and how sure you are. Name the source (author and year) only if you are confident it exists. Otherwise say "from general knowledge".
3. **Tests against nature.** Suggest new checks like `validate_nature.py`: patterns that real data show, and that the model could reproduce or fail. Examples might be predator-prey cycle periods, clines, or the latitudinal diversity gradient.
4. **Next features.** Suggest the next 3 features (for example Dobzhansky-Muller incompatibilities, prey escape behaviour, predators that track prey north). Explain what each would teach.
5. **Honesty check.** Tell me where my conclusions above go further than the evidence supports.

Please answer in this format, so I can pass it straight to Claude to build:

```
PROPOSAL <n>: <short title>
Problem: <what is unrealistic now>
Change: <exact rule or constant, with new values>
Evidence: <real-world basis and confidence: high / medium / low>
Prediction: <what should change in the results if the change is right>
How to test: <a run or check that would confirm or refute it>
```

Rules for working together:
- You review, research and propose. Claude writes and runs the code, then reports the measured results. I bring those results back to you.
- Never claim a result the code has not produced. If you predict something, label it as a prediction.
- Do not tune a number just to make a desired pattern appear (for example forcing Bergmann's rule). Only use values justified by real biology.

---

## How Claude and ChatGPT can work together

| Step | Who | What |
|---|---|---|
| 1 | ChatGPT | Reviews the model and sends PROPOSALs (in the format above) |
| 2 | You | Paste the proposals you like into Claude Code |
| 3 | Claude | Checks each proposal against the code, implements it, runs the seeds and validation, and reports the numbers |
| 4 | Claude | Updates `next-session.txt`, commits and pushes to GitHub |
| 5 | You | Paste Claude's results back to ChatGPT for the next review |

- **Single source of truth:** the GitHub repo plus `next-session.txt`. Whenever you start a new chat with either assistant, point it at those.
- **Split by strength:** ChatGPT handles a second opinion, literature values and teaching explanations. Claude handles editing, running and measuring the code on your computer and keeping git up to date.
- **When they disagree:** settle it with a run. Ask Claude for a with/without comparison over several seeds (`--seeds 5`), and let the numbers decide.
- **Keep changes small:** one proposal per round, so you always know which change caused which result.
