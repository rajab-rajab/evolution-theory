---
title: 'Evolution teaching models: eight reproducible Python lessons, from a target-based toy to a world with no target'
tags:
  - Python
  - evolution education
  - population genetics
  - individual-based model
  - simulation
authors:
  - name: Rajab Ali Baig
    affiliation: 1
affiliations:
  - name: Government Boys Higher Secondary School Ghourghushti (Tech), Hazro, District Attock, Punjab, Pakistan
    index: 1
date: 7 December 2026
bibliography: paper.bib
---

# Summary

*Evolution teaching models* is a set of three Python programs and a teaching
guide with eight lessons. Students run a command, read the numbers it prints,
and discuss what the model can and cannot show. The programs need only
Python 3.10 or later, with no extra packages, so they run on an ordinary
school computer without internet access.

The three models grow in biological detail:

1. `evolve_name.py` evolves a name from random letters toward a fixed target,
   like Dawkins's "weasel" program [@dawkins1986]. It is labelled as a toy:
   it shows why keeping small improvements beats random guessing, but it has
   a target and nature does not.
2. `evolve_world.py` places simple animals on a strip with a warm south and a
   cold north, with options for sex, separate sexes, parasites and asexual
   clones.
3. `evolve_nature.py` is the main model. Diploid animals carry genes on four
   chromosomes with crossing over, traits made by several genes, and
   partially recessive harmful mutations. They live on a grid with seasons,
   an optional ice age, parasites and optional predators. Nothing in this
   model scores animals against a target; they survive or fail through
   explicit rules for embryo viability, feeding, temperature and ageing.

`validate_nature.py` checks the genetics code of the main model against
eight results from population genetics, including Hardy-Weinberg
proportions, Haldane's map function [@haldane1919], drift, fixation
probabilities [@kimura1962], mutation-selection balance and the breeder's
equation [@falconer1996]. All eight pass under their stated assumptions.

# Statement of need

A common misconception is that evolution works toward a goal
[@gregory2009]. Target-based classroom programs can strengthen it, even
when the teacher explains that the target is only a device. Richer tools
exist: NetLogo is a general platform for agent-based models
[@wilensky1999], and Avida-ED offers digital evolution with a published
curriculum [@smith2016]. These need installation or an internet connection,
and they hide much of the genetics from the learner.

These models aim at a different gap: small, readable programs whose every
rule is in plain Python, with lessons that state, for each result, the
exact command and seed, what was measured, the assumptions behind it, and
what it cannot show. A teacher can check every number in the guide by
running the same command.

The lessons also keep the results that did not go as expected. Body size
in the main model fell from south to north, the reverse of Bergmann's rule
[@bergmann1847]. Predators rarely persisted under baseline settings. Hybrid
offspring between two long-separated groups lost a little viability to
Dobzhansky-Muller incompatibilities [@orr1995] but still had higher total
embryo viability in four of five simulated worlds, consistent with
heterosis. These results are useful in class: they make students ask what
the model leaves out.

# Learning objectives and content

After working through the lessons, students should be able to:

- explain why cumulative selection differs from random guessing, and why a
  target-based program is only a toy (Lesson 1);
- describe how a model's genetics can be checked against theory (Lesson 2);
- describe adaptation to climate without a target, and the lag after a
  climate change (Lesson 3);
- discuss the costs of sex and the role of parasites, using single-seed
  demonstrations (Lessons 4 and 5);
- compare prey evolving with and without predators, and treat extinction as
  a normal outcome (Lessons 6 and 7);
- explain hybrid incompatibility and hybrid vigour in the same experiment
  (Lesson 8);
- separate what was measured from how it is explained.

| Lesson | Command (from the repository root) | Time |
|---|---|---|
| 1. Cumulative selection vs guessing | `python evolve_name.py Rajab Ali Baig --seed 7` | seconds |
| 2. Eight genetics benchmarks | `python validate_nature.py` | about 2 min |
| 3. Adaptation, ice age, harmful mutations | `python evolve_nature.py --seed 7` | about 2 min |
| 4. Recombination and reproductive costs | `python evolve_world.py --seed 7 --steps 6000 --genes 1000 --mutation 5`, then with `--sex` and `--males` | seconds to minutes |
| 5. Parasites and asexual clones | `python evolve_world.py --seed 7 --steps 6000 --compete`, then with `--parasites` | seconds to minutes |
| 6. Prey with and without predators | `python evolve_nature.py --seed 10 --climate stable`, then with `--predators` | about 2 min |
| 7. Extinction | `python evolve_nature.py --seed 7 --predators` | about 2 min |
| 8. Hybrid incompatibility and vigour | `python experiments/round6_dmi.py checks` | about 3 min |

Each lesson in `TEACHING_GUIDE.md` follows the same pattern: command,
measured result, what it shows, assumptions, and what it cannot show. A
closing section asks teachers to show the seed and environment, to separate
measurement from explanation, and to rely on the multi-seed evidence in
`experiments/` rather than one run. It also notes that the models describe
how populations change and do not answer questions of meaning or purpose.

# Instructional design

The lessons are built for a teacher-led discussion. The teacher runs a
command in front of the class, or students run it in pairs, and the class
compares the output with the guide. Because the same code, Python version
and seed give the same numbers, a student whose result differs has found
something worth discussing. Lessons 1-7 and the Lesson 8 checks each take
from seconds to about three minutes; the longer Lesson 8 batches (about 45
minutes each) are already saved, so the class does not have to run them.

# Experience of use

The models and guide were tested from a fresh copy of the repository on
Windows 11 with CPython 3.12.11, and the lesson commands were reproduced in
AI-assisted review on CPython 3.12.10. They have not yet been evaluated with
learners.

<!-- TO FILL IN BY THE AUTHOR after using the lessons with a class:
     which lessons, with how many students and at what level, how long they
     took, what students found hard or surprising, and what you changed.
     JOSE reviewers expect this; do not invent it.
     Optional, also only if true: why you built it for your own students
     (for example the computers and internet at your school). -->

# Story of the project

The project began in November 2026 with the name evolver, written while
discussing how evolution works. Because that program has a target, the
later models were built to remove the target and to make every rule
visible. They were developed in rounds; each round's design,
checks and corrections are recorded in the repository. Review found real
errors, for example a model that chose mates from a map built before
animals had moved, and each was fixed and documented.

# Use of AI tools

The code, the experiments and a first draft of the documentation were
produced with large language model assistance under my direction. Claude
(Anthropic) wrote the code, ran the simulations and drafted text;
ChatGPT/Codex (OpenAI) reviewed designs, code, results and the teaching
guide. I set the goals, chose each experiment, relayed reviews between the
two systems, approved every release, and am responsible for the content.

# Availability

The code is released under the MIT License and the lesson text in
`TEACHING_GUIDE.md` under CC BY 4.0, at
<https://github.com/rajab-rajab/evolution-theory> (code: tag v1.2). Version 1.2,
with its full Git history, is archived on Figshare [@baig2026].

# References
