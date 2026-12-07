# An individual-based evolution model for teaching: genetic benchmarks, negative results and reproducible lessons

**Article type:** Research

**Author:** Rajab Ali Baig

**Affiliation:** Government Boys Higher Secondary School Ghourghushti (Tech), Hazro, District Attock, Punjab, Pakistan

**Corresponding author:** Rajab Ali Baig, rajab.baig@gmail.com

## Abstract

**Background:** Classroom simulations of evolution can mislead when they hide their assumptions or optimise toward a target. We describe a publicly available, MIT-licensed, individual-based model intended as a teaching resource. Its main ecological model has no externally specified target phenotype. Diploid animals with recombining chromosomes, polygenic traits and partially recessive harmful mutations live on a grid with seasons, an optional ice age, parasites and optional evolving predators. Selection acts only through explicit rules for embryo viability, survival and reproduction. Optional Dobzhansky-Muller gene pairs model hybrid incompatibility. We report the model's verification against population-genetics theory, multi-seed experiments, and the corrections made during development, which used AI-assisted review by a second AI system.

**Results:** The genetics code passed eight population-genetics benchmarks under their stated assumptions. Eight classroom lessons are tied to specified commands and seeds. Several results were negative or mixed. Body size declined with latitude, the reverse of Bergmann's rule. Predator persistence was poor under baseline settings, and survival through an ice age was rare in every setting tested. After 6,300 steps of isolation, offspring of crosses between subpopulations showed a small reduction in a Dobzhansky-Muller viability component in all five simulated worlds. Their total expected embryo viability was nevertheless higher in four of five, consistent with heterosis. Review found and corrected several implementation errors, including mate selection from outdated position maps.

**Conclusions:** The model provides reproducible demonstrations of evolutionary mechanisms, with results stated as conditional on explicit, mostly uncalibrated assumptions. Its negative results may serve as prompts for discussing what models leave out. The proposed classroom activities have not yet been evaluated with learners.

**Keywords:** Evolution education, Individual-based model, Population genetics, Simulation, Dobzhansky-Muller incompatibility, Heterosis, Reproducibility

## Background

Simulations can help students see evolution happen, but a simulation can also teach the wrong lesson. A common misconception is that evolution works toward a goal [1]. Dawkins's well-known "weasel" program evolves letters toward a fixed target phrase [2]. Dawkins presented it as an illustration of cumulative selection, not as a model of nature, yet it can be misread as one.

Richer tools exist. NetLogo is a general agent-based modelling platform used for many teaching models [3]. Avida-ED is a digital-evolution platform with a published undergraduate curriculum, classroom implementation and preliminary learning assessment [4]. In Avida-ED, outcomes emerge from replication, mutation and competition rather than from a target string.

The present work does not claim to be the first target-free teaching model, and it does not report a learning assessment. Its aim is to provide a population-genetic model for biology teaching that:

1. **Has no externally specified target phenotype.** Selection acts only through explicit rules for viability, survival and reproduction.
2. **Is checked against theory.** The inheritance code is compared with eight textbook population-genetics results before it is used for teaching.
3. **Documents each lesson.** Every lesson comes with specified commands and seeds, its assumptions, what it cannot show, and multi-seed evidence where it exists. Negative results are reported rather than tuned away.

We also describe how the model was developed and checked, including AI-assisted review by a second AI system. We list the implementation errors that review found, because they illustrate checks any teaching model could use.

## Methods

### Design and software

This is a computational methodology study. It describes three simulation models of increasing biological detail (Table 1), verifies the genetics code against theory, and reports predeclared multi-seed experiments. The models are written in plain Python 3 (version 3.10 or later) with no external dependencies, and are released under the MIT License at tag v1.2 [5].

**Table 1. The three models**

| Model | File | Purpose |
| --- | --- | --- |
| 1. Name evolver | evolve_name.py | Deliberately target-based toy: cumulative selection toward a target string, like the weasel program |
| 2. Simple world | evolve_world.py | 40-cell strip, haploid genes; options for sex, separate sexes, parasites and clone competition |
| 3. Nature model | evolve_nature.py | The main model, described below |

### Genetics (model 3)

Each animal is diploid. Its loci lie at fixed positions on four chromosomes of 1 Morgan each. Gametes form by meiosis with a Poisson number of crossovers per chromosome and no interference. Mutations are drawn as Poisson event counts per gamete, so a locus can be hit more than once; the rates below are event rates per locus per gamete.

- **Polygenic traits.** Five traits (preferred temperature, log body size, speed, litter size and colour) are each the sum of six additive loci over both copies, plus environmental noise. Trait loci mutate at 0.004, with a Gaussian effect.
- **Neutral markers.** Sixteen infinite-allele loci (rate 0.002) measure diversity and between-zone differentiation (Fst).
- **Immune genes.** Three tightly linked loci with four alleles each (rate 0.002) form a block like the major histocompatibility complex (MHC).
- **Harmful mutations.** New harmful mutations are drawn per gamete from a Poisson distribution with mean 0.25, giving a mean of 0.5 per newly formed diploid offspring. Effects s follow a gamma distribution (shape 0.3, mean 0.05, capped at 1), and dominance falls with effect size, h = 0.5 e^(-7s). These numbers are uncalibrated illustrative choices. Their qualitative forms are biologically motivated: distributions of fitness effects are commonly modelled as gamma-shaped [6], and strongly harmful mutations tend to be more recessive [7]. Neither study calibrates these particular values. Harmful mutations act multiplicatively on embryo viability, so unlucky combinations appear as embryo losses.

### Ecology and update order (model 3)

The world is a 20 x 30 grid, from about 30 C in the south to -10 C in the north. Seasons cycle every 24 steps, with larger swings further north. In ice-age runs, temperatures fall linearly by 15 C between 30% and 45% of the run, stay 15 C lower until 70%, and recover linearly by 85%. Plants regrow logistically, faster when warm.

Each step runs in a fixed order:

1. Climate update and plant regrowth.
2. If predators are present: the scent map is updated (only when physical search is enabled). Each predator first faces ageing mortality; survivors then handle an existing kill, search or hunt, pay their costs, and face starvation.
3. Prey that were eaten are removed. Each remaining prey animal first faces ageing mortality; survivors then move, feed, pay their costs, and face starvation.
4. Breeding: predators first, then prey, using the surviving animals at their current positions.
5. Parasite update.

Other rules:

- **Physiology.** Metabolism scales as size^0.75 [8]. The temperature cost is 0.012 x |local temperature - preferred temperature| x size^(2/3) per step. This is a heuristic inspired by heat flow through a surface area; preferred temperature is not a skin temperature, so it is not a calibrated application of Newton's law of cooling. Fat stores are capped at 8 x size.
- **Prey movement.** Each prey animal compares its current patch with six random patches within its speed range and moves to the one with most food. While predators are alive, patches with cover count 1.3 times their food. Larger prey usually feed first.
- **Life history.** Juveniles eat less until maturity at age 12. Mothers give half their energy to the litter. Ageing mortality follows a Gompertz curve [9].
- **Parasites.** Parasite strains live in 5 x 5 regions and infect hosts whose immune haplotype they match, so they build up on common types.

### Predators (optional)

Forty predators arrive at step 300, with their own diploid genes for preferred temperature, size (starting at 1.5) and speed (starting at 1.2). Their rules are given in Table 2. "Within 1 patch" means the surrounding 3 x 3 square, including diagonals. The constants were chosen so that predators and prey can coexist, and they are not calibrated to any species.

**Table 2. Predator rules**

| Rule | Implementation |
| --- | --- |
| Hunting movement | Move to the patch with most prey among the current patch and six random patches within speed range |
| Catch chance | Falls with prey speed relative to predator speed, and with prey size relative to predator size; 17.5% for an equal match, before a reduction for other predators in the same patch |
| Cover | 20% of patches hide up to two prey from attack |
| Handling | After a kill, five steps eating; no hunting or searching meanwhile |
| Breeding | Maturity at age 24; 12 steps' rest between litters of two |
| Territory | A female breeds only if no other adult female is within 1 patch |
| Mates | An adult male within the mate-search radius: 1 patch by default, 2 in one experimental setting |
| Physical mate search (optional) | An adult male searches instead of hunting when he is not handling a kill, his energy exceeds 4 x size^0.75, and no adult female is within 1 patch |
| Scent | Existing scent is multiplied by the retention factor (default 0.5), then each adult female deposits one unit in her patch. The resulting map remains fixed during predator actions. Old scent remains after a female moves or dies |
| Search move | Candidates are the current patch plus six random draws within reach; the male moves to the strongest scent. If no candidate exceeds 0.01, he takes the first valid random draw, or stays if none is valid. He pays the normal movement cost and makes no attack that step |

### Dobzhansky-Muller incompatibilities (optional)

Ten pairs of Dobzhansky-Muller incompatibility (DMI) loci follow the classic two-locus model [10, 11]. All start in the ancestral state and flip between states at an event rate of 0.001 per locus per gamete. A derived allele at one locus of a pair is harmless. An offspring carrying a derived allele at both loci of a pair, from either parent, has its embryo viability multiplied by 0.5. The rule applies to every offspring, never by ancestry or location. Inheritance is Mendelian. Meiotic drive, which can accompany hybrid incompatibility in nature [12], was deliberately not modelled.

### Main parameters

Table 3 lists the main parameters. None of these values is calibrated to a species; all are illustrative choices, set in evolve_nature.py at tag v1.2 [5].

**Table 3. Main parameters (all uncalibrated)**

| Parameter | Value |
| --- | --- |
| Grid; climate range | 20 x 30; about 30 C to -10 C |
| Harmful mutations per gamete | Poisson, mean 0.25 |
| Gamma shape and mean effect of harmful mutations; dominance | 0.3; 0.05; h = 0.5 e^(-7s) |
| Trait / marker / immune mutation event rate per locus per gamete | 0.004 / 0.002 / 0.002 |
| Prey maturity; predator maturity | 12; 24 steps |
| Predator catch chance (equal match, before interference) | 17.5% |
| Predator territory; default mate radius | 1 patch; 1 patch (3 x 3 squares) |
| Cover patches; prey hidden per patch | 20%; 2 |
| DMI pairs; cost per pair; flip event rate | 10; 0.5; 0.001 |

### Verification of the genetics code

Eight benchmarks ran the model's own meiosis, mutation and viability code inside a Wright-Fisher population (validate_nature.py, seed 1). The tests were: Hardy-Weinberg genotype proportions; recombination against map distance [13]; loss of heterozygosity by drift; fixation probabilities of neutral and beneficial mutations [14]; mean relative viability at mutation-selection balance [15, 16]; the breeder's equation [17]; and the molecular clock [18]. The script exits with a non-zero status if any benchmark fails.

### Experiments

**Predator persistence.** Settings were compared over predeclared seed sets of 10, in a stable climate and with an ice age, for 3,000 steps:

- baseline (mate radius 1) and cost-free mate radius 2, on seeds 6-15 and 16-25;
- physical male search, on seeds 16-25, with scent retention 0.25, 0.5 and 0.75.

The outcome was survival of predators to step 3,000.

**Hybrid incompatibility.** A sea barrier split the prey from step 450 to step 6,750 of a 9,000-step run (seeds 1-5; stable climate; no predators), with DMI loci off and on. Expected embryo viability was assayed after the first barrier-open step (step 6,750) and at step 8,250.

At each assay, adults were grouped by their current side (west or east). For each of the four cross types (west female x west male, east x east, west x east, east x west), 20,000 offspring were formed. Each offspring had a mother and a father drawn with replacement from that cross type's adults, mutation-free assay gametes, and a separate assay random-number generator (RNG) that leaves the simulation unchanged. For each offspring, the assay recorded the DMI viability factor, harmful-mutation-only viability, and total viability (their product).

### Statistical analysis

The ecological treatment comparisons were descriptive, without additional hypothesis tests or formal power calculations. Genetics verification used the benchmark-specific acceptance criteria, including the Hardy-Weinberg chi-square test. Predator outcomes are reported as counts of seeds surviving to step 3,000; settings run on the same seeds are compared as pairs. For the DMI assay, the cross-side contrast and its standard error (SE) are:

$$\Delta = (\bar{x}_{WE} + \bar{x}_{EW} - \bar{x}_{WW} - \bar{x}_{EE}) / 2, \quad SE(\Delta) = \tfrac{1}{2}\sqrt{\textstyle\sum_i s_i^2 / n_i}$$

The 95% confidence intervals (CI) are plus or minus 1.96 SE. They describe assay uncertainty within each simulated population; the five seeds are the evolutionary replicates.

### Development process and checks

The model was developed in rounds. Each round's design, settings, checks and corrections are recorded in the repository [5] and summarised in Table 4.

**Table 4. Development rounds, checks and reruns**

| Round | Commits | Settings and seeds | Checks applied | Corrections and reruns |
| --- | --- | --- | --- | --- |
| 1 | edca58a | old vs new code; seeds 1-5; both climates; predators | separate mate-validity check | step order, mutation scaling and catch label fixed; 20 runs |
| 2 | 37c1454 | observe-only diagnostics; seeds 1-5 | diagnostics on vs off: selected totals and final RNG state | none; 10 runs |
| 3 | e5877bf, 9ddc7d3 | mate radius 1 vs 2; seeds 6-15 | accounting identity printed, not enforced | maturity-boundary fix; 40 runs re-run, outcomes identical |
| 4 | design 0002de3, results a43ad5f | baseline, radius 2, physical search; seeds 16-25 | controls; enforced accounting, mate and search checks | partial-window fix; 60 runs re-run |
| 5 | 19f5aa7 | scent retention 0.25 and 0.75; seeds 16-25 | 3-run reproduction of the 0.5 setting; enforced checks | none; 40 runs |
| 6 | design and code 30345f5, results b4f0e51, reassay c98aaf3 | DMI off vs on; seeds 1-5; barrier | 12 mechanism, control and assay checks; control pinned to 19f5aa7; exact reproduction of saved assays | control pinned; 10 worlds rebuilt for the larger assay |

### Use of large language models

The code, the experiments and a first draft of this manuscript were produced with large language model (LLM) assistance under the author's direction.

- **Claude (Anthropic)** wrote the code, ran the simulations and drafted the text. Claude Opus 5.5 is the recorded model for the later sessions; earlier versions were not recorded.
- **ChatGPT/Codex (OpenAI)** reviewed the designs, code, results, teaching guide and manuscript; its model version was not recorded. This was AI-assisted review, not human peer review.
- **The author** set the goals, chose each experiment, relayed reviews between the systems, approved every release, and is responsible for the content.

The repository archives the code, commit history, design documents, experiment scripts, raw results, and running notes that summarise each review and the response; the full text of every review exchange is not archived.

## Results

### Verification of the genetics code

All eight benchmarks passed under their stated assumptions (Table 5). In v1.1.1 and earlier releases, the Hardy-Weinberg threshold was wrongly set at 5.99 (two degrees of freedom); the observed statistic of 0.71 passes either threshold.

**Table 5. Genetics benchmarks (seed 1, tag v1.2)**

| Benchmark | Test setting | Model | Theory |
| --- | --- | --- | --- |
| Hardy-Weinberg genotype proportions | N = 4000; one generation from 30% AA / 70% aa; allele frequency estimated from the offspring | chi-square 0.71 | < 3.84 (df 1, 5% level) |
| Recombination vs map distance | 20000 gametes at 0.5 M | 0.316 | 0.316 |
| Drift: heterozygosity retained | N = 50, 60 generations | 0.561 | (1 - 1/2N)^60 = 0.547 |
| Neutral fixation probability | N = 25 | 0.0225 | 1/(2N) = 0.0200 |
| Beneficial fixation probability | N = 25, s = 0.05, additive | 0.0903 | 0.0958 |
| Mean relative viability at mutation-selection balance | U = 0.5; s = 0.05 and 0.2; h = 0.5 | 0.598, 0.606 | e^-U = 0.607 (load = 1 - e^-U) |
| Breeder's equation | truncation selection, top 20% | R = 2.382 | h^2 S = 2.398 |
| Molecular clock | mu = 0.002; N = 10 and 30 | 0.00185, 0.00194 | mu = 0.00200 |

The DMI mechanism checks also passed. For example, an F1 x F1 cross gave a mean DMI viability factor of 0.71906 against the theoretical 0.71875, and backcrosses gave 0.75012 and 0.74964 against 0.75.

### Classroom lessons

Each lesson has specified commands and seeds, listed in Additional file 1. The numbers in Table 6 were obtained from a fresh clone on CPython 3.12.11 (Windows 11) and reproduced in AI-assisted review on CPython 3.12.10. Identical numbers are expected only in a matching code and Python environment. Lessons 4-7 are single-seed demonstrations, not general findings.

**Table 6. Classroom lessons and measured outcomes**

| Lesson | Measured outcome |
| --- | --- |
| 1. Cumulative selection vs guessing (toy, target-based) | Target reached in 23 generations; independent uniform guessing would need about 26^12 (9.5 x 10^16) tries |
| 2. Genetics benchmarks | 8 of 8 passed (Table 5) |
| 3. Adaptation and climate | Comfort-latitude correlation -0.61; southern comfort about 14 C at about 24 C after warming; 7382 embryo losses over the run; about 31 segregating harmful-allele copies per animal at the end |
| 4. Recombination and reproductive costs (model 2) | Asexual population extinct at step 4125; hermaphrodites persisted (160 at step 6000); separate sexes extinct at step 3666 |
| 5. Parasites and clones (model 2) | Sexual animals lost by step 1800 without parasites and by step 2700 with them; no consistent ratio between clone and sexual infection rates |
| 6. Prey with and without predators (seed selected because predators persist) | At step 3000, prey size 0.72 vs 0.57 and speed 0.88 vs 0.63 with vs without predators; both below the founders' values of about 1 |
| 7. Extinction | Predators extinct before step 1200; decline began before cooling; cause not established |
| 8. Hybrid incompatibility and heterosis | See "Hybrid incompatibility and heterosis" below |

### Predator persistence

Predator persistence was poor under the baseline settings (Table 7). Cost-free radius-2 mating produced survival to step 3,000 in all tested stable-climate runs, whereas ice-age survival remained rare: one survivor in the seeds 6-15 cohort and none in seeds 16-25. Survival to step 3,000 shows persistence over that period, not indefinite coexistence.

Diagnostics (seeds 1-5) suggested where breeding failed. When predator numbers at the start of a 50-step reporting window were 1-15, 82% of ready female-steps found no adult male within one patch. Territory was checked before mates, so this share is conditional on that checking order. On average, adult food intake exceeded upkeep, but that does not show food was irrelevant to reproduction, juvenile survival or extinction.

**Table 7. Predators surviving to step 3000 (of 10 seeds)**

| Setting | Seeds | Stable climate | Ice age |
| --- | --- | --- | --- |
| Baseline (mate radius 1) | 6-15 | 2 | 0 |
| Cost-free mate radius 2 | 6-15 | 10 | 1 |
| Baseline | 16-25 | 1 | 0 |
| Cost-free mate radius 2 | 16-25 | 10 | 0 |
| Physical male search, scent retention 0.5 | 16-25 | 5 | 0 |
| Physical male search, retention 0.25 | 16-25 | 2 | 0 |
| Physical male search, retention 0.75 | 16-25 | 5 | 0 |

Settings tested on the same seeds are paired comparisons, not independent replications. The retention-0.5 row is the round 4 search treatment, reused in round 5 after three runs reproduced it exactly. Persistence was highly sensitive to mate access and to the uncalibrated scent parameter. The cause of ice-age extinction was not isolated: cooling changes plants and prey as well as predator temperature costs.

### Hybrid incompatibility and heterosis

Table 8 gives the cross-side contrasts in the five DMI-on worlds after the first barrier-open step (step 6,750).

**Table 8. Cross-side minus within-side expected embryo viability, DMI-on worlds, step 6750**

| Seed | DMI viability factor | Harmful-mutation-only viability | Total embryo viability |
| --- | --- | --- | --- |
| 1 | -4.84 [-5.05, -4.64] | +2.11 [+2.03, +2.18] | -1.44 [-1.60, -1.27] |
| 2 | -2.28 [-2.39, -2.17] | +2.71 [+2.63, +2.79] | +0.91 [+0.80, +1.03] |
| 3 | -0.08 [-0.13, -0.04] | +2.39 [+2.32, +2.47] | +2.33 [+2.25, +2.41] |
| 4 | -1.96 [-2.11, -1.81] | +2.18 [+2.10, +2.25] | +0.70 [+0.56, +0.83] |
| 5 | -1.08 [-1.20, -0.97] | +2.08 [+1.99, +2.17] | +1.22 [+1.09, +1.34] |

Table legend: values are percentage points with 95% confidence intervals, which represent assay uncertainty conditional on each simulated world (20000 sampled offspring per cross type).

After isolation, cross-side offspring had a lower DMI viability factor in all five simulated worlds; the effect was very small in seed 3. This column is one component of viability, not total viability. Cross-side offspring also had higher harmful-mutation-only viability, consistent with complementation of partially recessive harmful alleles (the dominance explanation of heterosis; for biological context see [19]). That mechanism's contribution was not separately quantified. Total viability is a per-offspring product, not a difference of columns, and it stayed higher across sides in four of five worlds.

In control runs without DMI loci, the DMI factor was 1.000 everywhere. At step 8,250, all contrasts were within about 0.3 percentage points of zero. By then, though, parents were grouped by current side rather than original lineage, so this does not show that the original incompatibilities disappeared. After contact, pedigree mixing became widespread in every run. No persistent reproductive isolation was demonstrated, and genomic ancestry was not measured. These experiments compare cross-side and within-side offspring after isolation; they do not isolate the causal effect of the barrier itself.

### Implementation errors found by review

Table 9 lists the errors found during development and how they were corrected.

**Table 9. Errors found and corrected**

| When | Error | How found | Effect |
| --- | --- | --- | --- |
| Round 1 | Model 3 chose mates from a map built before hunting and movement. In a 500-step check, 877 of 5283 chosen mates were out of range; separately, 24 chosen mates had already been eaten | AI-assisted review, confirmed by instrumentation | Step order changed. This removed invalid mates and altered breeding timing; the comparison measured their combined effect, not their separate contributions |
| Round 1 | Catch probability described as 35%; the formula gives 17.5% for an equal match | AI-assisted review | Description corrected; formula unchanged |
| Round 1 | The mutation-strength option scaled only harmful mutations | AI-assisted review | Now scales all mutation classes |
| Round 3 | Offspring dying in the step they matured were counted in neither category (16, 207, 10 and 96 cases across four groups) | AI-assisted review | Definition fixed; identity checked, and all saved runs satisfied it |
| Round 3 | Medians miscomputed for even counts; nonzero "no adult male anywhere" counts hidden by rounding to 0% | AI-assisted review | Counts shown beside percentages; survival to step 3000 made the primary outcome; medians reported among extinct runs only, not as survival-analysis medians that account for censoring |
| Round 4 | A run stopped at prey extinction lost its last partial window (accounting gap of 19) | The batch's own enforced check | Last window saved; runs continue after prey extinction |
| Round 6 | The historical control compared the current code with itself once committed | AI-assisted review | Pinned to commit 19f5aa7 |
| v1.0 | Model 2 chose mates from a stale map: 61 dead and 2245 out-of-range mates among 29936 matings in one lesson run | AI-assisted review, confirmed by instrumentation | Fixed in v1.1; lesson 5 changed from about 2100 vs 4200 steps to about 1800 vs 2700 |
| Manuscript draft | Hardy-Weinberg threshold used df 2; mutation-load benchmark mislabelled; benchmark script exited 0 on failure | AI-assisted review | Fixed in v1.2; all benchmarks still pass |

Review also narrowed several claims:

- "local adaptation" became "comfort cline", since no reciprocal-transplant test was done;
- "gene swamping" became a hypothesis;
- "arms race" now requires a fixed-trait control that was not run;
- "not food" became "adult food limitation appears less prominent";
- "first step toward new species" became "hybrid incompatibility and heterosis";
- "clones 2-3 times more infected" was withdrawn after the model 2 fix.

## Discussion

The model's proposed teaching value is that it shows evolutionary patterns arising without an externally specified target, under rules that are stated and checked. Students can watch a population's preferred temperature track a climate it was never told about. A population-level genetic load emerges under explicitly programmed mutation, dominance and viability rules. After isolation, a small DMI component of postzygotic viability reduction appears alongside heterosis.

We propose that the negative and mixed results are useful teaching material too. Bergmann's rule [20] did not appear, predators rarely persisted under baseline settings, and heterosis outweighed incompatibility. Each is a concrete prompt to discuss what a model includes, and what nature includes that the model leaves out. This is a teaching rationale, not a measured comparison.

Lessons 4 and 5 touch classic questions about the cost of sex [21] and parasite-driven selection for variation [22]. Here they are single-seed demonstrations in a simplified model, not tests of those hypotheses.

### Suggested classroom use

The lessons assume students can run a Python command and read a short table of numbers, which suggests upper secondary or introductory undergraduate biology. They are designed to be used as follows:

- **Pair lessons.** Run lesson 1 (a target) beside lesson 3 (no target), so the difference between a toy and a model becomes the discussion.
- **Make seed variation visible.** Have groups run the same command with different seeds and compare.
- **Read the teaching guide's "cannot show" lines.** Ask students what evidence from nature would test each claim.
- **Keep the purpose clear.** The models describe how populations change. They do not address questions of meaning or purpose, which belong to separate discussions.

The proposed classroom activities have not been evaluated with learners. Usability, learning gains and effects on misconceptions remain unmeasured.

### Practical and operational issues

- **Runtime.** Most lessons take seconds to a few minutes on a desktop computer, but regenerating the hybrid-incompatibility experiment takes about 45 minutes per batch on the test machine.
- **Exact reproduction.** Identical numbers require a matching code version and Python environment. Python's random-number functions may differ between versions.
- **Repository history.** The historical-control check needs a full Git clone that includes commit 19f5aa7; a ZIP download or shallow clone is not enough.

### Limitations

- **Uncalibrated parameters.** Many constants (predator catch rate, territories, scent retention, DMI cost) were chosen by hand, and some were tuned so that predators could coexist. Outcomes changed with such choices, for example with scent retention (Table 7).
- **Scale and time.** Populations held a few hundred animals, and runs lasted 3,000-9,000 steps. These runs cannot estimate real speciation timescales, because generation length was not measured and the parameters were not calibrated to a species.
- **Few seeds.** Classroom lessons use one seed each. Multi-seed evidence exists only for the predator and DMI experiments, with 5-10 seeds per setting, and some settings share seeds.
- **Partial verification.** The benchmarks test the genetics only. The ecology (temperature cost, plant growth, predation) was not compared with field data.
- **Measurement limits.** Pedigree ancestry is not genomic ancestry. The DMI assay measures expected embryo viability, not lifetime reproductive success.

Future work could separate the direct temperature cost of cooling from its effects on plants and prey, test reinforcement through evolving mate choice, calibrate the predator constants to a named species, and evaluate the lessons with learners.

## Conclusions

A population-genetic teaching model can show evolutionary change without an externally specified target while stating its rules, verifying its genetics against theory, and reporting results that did not match expectations. In this model:

- adaptation to climate, genetic load and a small hybrid-incompatibility component all emerged under explicit rules;
- several expected patterns did not appear;
- review found errors that would otherwise have shaped the lessons.

We offer the model, its lessons and its documented development record as a resource for teaching evolution as a testable, assumption-dependent process. Its effect on learning remains to be evaluated.

## Availability and requirements

- **Project name:** Evolution teaching models
- **Project home page:** https://github.com/rajab-rajab/evolution-theory [5]
- **Archived version:** v1.2 (commit ef484aefb1e4a9db60d0077dbe7bca2d176d0208); Figshare, https://doi.org/10.6084/m9.figshare.35241208
- **Operating system(s):** Platform independent; tested on Windows 11
- **Programming language:** Python (3.10 or later; reported numbers obtained with CPython 3.12.11)
- **Other requirements:** None for the models. A full Git clone with history is needed for the historical-control check
- **License:** MIT
- **Any restrictions to use by non-academics:** None

## List of abbreviations

- CI: Confidence interval
- DMI: Dobzhansky-Muller incompatibility
- Fst: Fixation index (between-group genetic differentiation)
- LLM: Large language model
- MHC: Major histocompatibility complex
- RNG: Random-number generator
- SE: Standard error

## Declarations

### Ethics approval and consent to participate

Not applicable. The study uses simulated populations only and involves no human participants, human data or tissue, or animals.

### Consent for publication

Not applicable.

### Availability of data and materials

The source code, analysis scripts and supporting datasets (CSV and JSON results, saved genome snapshots, experiment scripts, design documents and the teaching guide) are publicly available in Figshare, version 1.2, at https://doi.org/10.6084/m9.figshare.35241208. The software corresponds to v1.2, commit ef484aefb1e4a9db60d0077dbe7bca2d176d0208, also available on GitHub [5]. The lesson commands are given in Additional file 1.

### Competing interests

The author declares that they have no competing interests.

### Funding

This work received no specific funding.

### Authors' contributions

RAB conceived the project, set its goals, chose each experiment, relayed reviews between the large language models, approved every software release, and takes responsibility for the content. The use of large language models in coding, analysis, drafting and review is described in Methods. The author read and approved the final manuscript.

### Acknowledgements

Not applicable. The use of large language models is documented in Methods.

## References

1. Gregory TR. Understanding natural selection: essential concepts and common misconceptions. Evol Educ Outreach. 2009;2:156-75.
2. Dawkins R. The blind watchmaker. Harlow: Longman; 1986.
3. Wilensky U. NetLogo. Evanston, IL: Center for Connected Learning and Computer-Based Modeling, Northwestern University; 1999. http://ccl.northwestern.edu/netlogo/. Accessed 2 Dec 2026.
4. Smith JJ, Johnson WR, Lark AM, Mead LS, Wiser MJ, Pennock RT. An Avida-ED digital evolution curriculum for undergraduate biology. Evol Educ Outreach. 2016;9:9.
5. Baig RA. Evolution teaching models, version 1.2. GitHub. 2026. https://github.com/rajab-rajab/evolution-theory/tree/v1.2. Accessed 2 Dec 2026.
6. Eyre-Walker A, Keightley PD. The distribution of fitness effects of new mutations. Nat Rev Genet. 2007;8:610-8.
7. Agrawal AF, Whitlock MC. Inferences about the distribution of dominance drawn from yeast gene knockout data. Genetics. 2011;187:553-66.
8. Kleiber M. Body size and metabolism. Hilgardia. 1932;6:315-53.
9. Gompertz B. On the nature of the function expressive of the law of human mortality, and on a new mode of determining the value of life contingencies. Philos Trans R Soc Lond. 1825;115:513-83.
10. Orr HA. The population genetics of speciation: the evolution of hybrid incompatibilities. Genetics. 1995;139:1805-13.
11. Turelli M, Orr HA. Dominance, epistasis and the genetics of postzygotic isolation. Genetics. 2000;154:1663-79.
12. Phadnis N, Orr HA. A single gene causes both male sterility and segregation distortion in Drosophila hybrids. Science. 2009;323:376-9.
13. Haldane JBS. The combination of linkage values and the calculation of distances between the loci of linked factors. J Genet. 1919;8:299-309.
14. Kimura M. On the probability of fixation of mutant genes in a population. Genetics. 1962;47:713-9.
15. Haldane JBS. The effect of variation on fitness. Am Nat. 1937;71:337-49.
16. Muller HJ. Our load of mutations. Am J Hum Genet. 1950;2:111-76.
17. Falconer DS, Mackay TFC. Introduction to quantitative genetics. 4th ed. Harlow: Longman; 1996.
18. Kimura M. Evolutionary rate at the molecular level. Nature. 1968;217:624-6.
19. Yang J, Mezmouk S, Baumgarten A, Buckler ES, Guill KE, McMullen MD, Mumm RH, Ross-Ibarra J. Incomplete dominance of deleterious alleles contributes substantially to trait variation and heterosis in maize. PLoS Genet. 2017;13(9):e1007019. doi:10.1371/journal.pgen.1007019.
20. Bergmann C. Über die Verhältnisse der Wärmeökonomie der Thiere zu ihrer Grösse. Göttinger Studien. 1847;3:595-708.
21. Maynard Smith J. The evolution of sex. Cambridge: Cambridge University Press; 1978.
22. Van Valen L. A new evolutionary law. Evol Theory. 1973;1:1-30.

## Additional files

**Additional file 1** (additional_file_1.txt). Format: TXT. Title: Lesson commands for tag v1.2. Description: exact set-up and run commands for all eight lessons.
