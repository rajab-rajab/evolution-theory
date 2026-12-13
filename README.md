# Evolution Theory

Teaching models of evolution, written in plain Python (3.10+, no extra packages).

**Start here: [TEACHING_GUIDE.md](TEACHING_GUIDE.md).** It has 8 lessons, each with the exact command, the measured result, the model's assumptions and what it cannot show. Version: `v1.2`. The code is licensed under the MIT License (see `LICENSE`); the lesson text in `TEACHING_GUIDE.md` is licensed under CC BY 4.0 (see `LICENSE-lessons.md`).

For a hands-on lesson in which students discover the pendulum law from their own measurements, see `Lesson_Discover_a_Law_from_Your_Measurements.pdf` (English) or `..._Urdu.pdf`. A follow-up lesson on plant growth, `Lesson_Plant_Growth_and_Sunlight.pdf` (and `..._Urdu.pdf`), shows how formulas for living things differ from laws.

| File | What it is |
|---|---|
| `evolve_name.py` | Version 1: evolves a name from random letters (has a target). |
| `evolve_name_formula.py` | Version 1 with `--predict`: prints formula H5's estimate of the generations a typical run needs and the error threshold (where names get stuck), then compares them with the actual run. The old best-case formula from `Formula_for_Evolution_Name_Program.*` is shown for comparison. H5 comes from `name_run_data.py` (see the Evolving Formulas paper, Test 6); keep both files and `evolve_name.py` in the same folder. |
| `evolve_free_name.py` | Evolves new, name-like names with no target. Fitness comes from letter patterns learned from 177 real names (or your own list with `--names`). Options: `--count`, `--new-only`, `--meaning` (rewards roots such as *noor*, light, and *salam*, peace). |
| `evolve_formula.py` | Evolves a formula from data (genetic programming). Built-in problems: the pendulum law T = 2.006 × √L from noisy measurements (default); free fall d = 4.905 × t², ignoring the ball's mass (`--problem fall`); Ohm's law I = 1000 × V / R in milliamps, ignoring room temperature (`--problem ohm`, best with `--generations 200`); Kepler's third law T = a × √a from real data for 14 bodies of the Solar System, ignoring their mass (`--problem kepler`); and a formula for how many generations `evolve_name.py` needs (`--problem names`). Or fit your own CSV data (`--data`). A quarter of the data is held back to test the result. The final formula is also printed simplified, e.g. (53.47 / R) * (V * 18.9) as 1010 * V / R, but only if it gives the same answers on the data. |
| `name_run_data.py` | Runs `evolve_name.py`'s rules silently for every mix of name length (4–20), mutation rate (1–10%) and population (50–200), and saves the average generations to `name_runs.csv` for `evolve_formula.py --data name_runs.csv --target G`. `--threshold` tests the error-threshold prediction (22 letters at 5% mutation); in practice runs got stuck only between 40 and 50 letters. |
| `evolve_world.py` | Version 2: creatures on a 40-cell strip with an ice age, no target. Options for genome size, sex, males, parasites, competition. |
| `evolve_nature.py` | Version 3: built to follow real biology - diploid genes on chromosomes with crossing over, traits from many genes, realistic harmful mutations, a 20 x 30 map with seasons and an ice age, parasites, and evolving predators (`--predators`). |
| `validate_nature.py` | Checks version 3's genetics against 8 laws of population genetics (Hardy-Weinberg, Haldane's map law, drift, fixation, mutation load, breeder's equation, molecular clock). |
| `session_to_text.py` | Turns an exported Claude session transcript into a text file. |
| `next-session.txt` | Results so far, known limits and ideas for next time. |
| `Evolution Theory Session.txt`, `EVOLUTION THEORY.txt` | The conversations these models came from. |

```
python evolve_nature.py --seed 7
python evolve_nature.py --seed 7 --predators --climate stable
python evolve_nature.py --seeds 5 --steps 2000
python validate_nature.py
```

## Research papers

Review papers in English, each as Word (`.docx`), PDF (`.pdf`) and text (`.txt`), dated 4 December 2026. The three papers on the evolution programs also have Urdu versions (`_Urdu`).

| Paper | Files | What it covers |
|---|---|---|
| The Origin of the Universe: A Review | `Origin_of_the_Universe_Research_Paper.*` | The Big Bang 13.8 billion years ago: Einstein, Friedmann, Lemaitre and Hubble, the defeat of the steady-state theory, the three pillars of evidence, the history of the universe, open questions, and faith. |
| The Origin of Life on Earth: A Review | `Origin_of_Life_Research_Paper.*` | From spontaneous generation and Pasteur to the primordial soup, Miller–Urey, the RNA world, vents versus land pools, and protocells to LUCA; open questions; and the origin of life and faith, including Adam and Eve in Islam, Judaism and Christianity. |
| Sixteen Factors of Life on Earth: A Review | `Sixteen_Factors_of_Life_Research_Paper.*` | Fifteen measurable factors (the Sun, Earth, water, air, energy, protection, gravity, DNA/RNA, cells, bacteria, plants, food and soil, time, fire, semen) and Spirit, held by faith: whether each helped life begin and whether it is needed today. |
| A Formula for Evolution: Testing It with the Name Program | `Formula_for_Evolution_Name_Program.*`, `Formula_for_Evolution_Name_Program_Urdu.*` | Formulas for pure chance (26^L), cumulative selection (G ≈ (ln k + 0.5772) / p) and the error threshold, tested against a real run of `evolve_name_formula.py`, and linked to the Price equation. |
| Evolving Names Without a Target: Selection by the Environment | `Evolving_Names_Without_a_Target.*`, `Evolving_Names_Without_a_Target_Urdu.*` | How `evolve_free_name.py` evolves new names with no answer set in advance: the letter-pattern fitness formula, real runs, three problems found while building it, and its limits. |
| Evolving Formulas from Data: Genetic Programming | `Evolving_Formulas_from_Data.*`, `Evolving_Formulas_from_Data_Urdu.*` | How `evolve_formula.py` evolves formulas: it rediscovered the pendulum law (T = 2.013 × √L against the true 2.006 × √L), free fall, Ohm's law with two variables and Kepler's third law from real Solar System data, leaving out variables that have no effect; found G ≈ 2.29 × L − 4.25 for the name program, more accurate than the hand-made formula; and showed the error-threshold prediction was about half the real limit. Later tests: Newton's gravity, Einstein's time dilation and E = mc², the breeder's equation, and the Fibonacci numbers with the golden ratio (where it is real and where it is a myth). With limits and real-world examples. |
| The Universe Created by God and Governed by Natural Laws | `Universe_Created_by_God_Natural_Laws_Research_Paper.*` | How observation overturned the stationary Earth (Copernicus to Foucault), and the scientific, moral and social laws that govern the universe and human life. |
| From the Creation of the Universe to Adam, Eve and Their Children (13 December 2026) | `From_Creation_of_the_Universe_to_Adam_and_Eve_Research_Paper.*`, `..._Urdu.*`, `..._Arabic.*` | One continuous story from the Big Bang, stars and the elements, the Earth from gas and dust, the origin of life and LUCA, complex life and the hominins, to modern humans, read from the Islamic belief that God created every thing. Gives the Quranic account of Adam and Eve and their generations in detail, and compares five Muslim positions on Adam and the scientific evidence. Also in Urdu and Arabic, with the Quranic verses in Arabic. Source and build script in `creation_paper/` (`node creation_paper/build.js [ur|ar]`). |
| Biological Evolution: How Species Change, Form and Diversify (14 December 2026) | `Biological_Evolution_Research_Paper.*`, `..._Urdu.*`, `..._Arabic.*` | A stand-alone paper on biological evolution only, from LUCA to today: the history of the idea (from Anaximander and al-Jahiz to Darwin, Wallace, Mendel and the modern synthesis), heredity and mutation, the mechanisms (selection, sexual selection, drift, gene flow), the evidence (fossils and dating, transitional series, anatomy, embryos, biogeography, DNA, chromosome 2), evolution observed in real time (peppered moth, Darwin's finches, Lenski's *E. coli*, resistance, lizards, guppies, elephants), how species form, the history of life, the five mass extinctions, the major transitions (fish to land, reptiles to mammals, dinosaurs to birds, whales, horses), human evolution, patterns, applications, misunderstandings and open questions. 87 references. Source and build script in `evolution_paper/` (`node evolution_paper/build.js`). |
| Chemical Evolution: From Atoms to the First Living Cells (14 December 2026) | `Chemical_Evolution_Research_Paper.*`, `..._Urdu.*`, `..._Arabic.*` | How the chemistry of the stars and the early Earth built the molecules of life: the end of spontaneous generation (Redi, Pasteur), Wöhler's urea, Darwin's warm little pond, Oparin and Haldane; the elements made in stars, molecules in space, and amino acids, sugars and nucleobases in Murchison, Ryugu and Bennu; Miller–Urey, cyanosulfidic chemistry, chains on clay and in drying pools, the RNA world and ribozymes, metabolism-first at hydrothermal vents, handedness, protocells, the genetic code and LUCA; the search on Mars, Enceladus, Europa and Titan; problems, criticisms and open questions. Sources in `chemical_paper/`. |
| Cosmic Evolution: From the Big Bang to Stars, Galaxies and Planets (14 December 2026) | `Cosmic_Evolution_Research_Paper.*`, `..._Urdu.*`, `..._Arabic.*` | How the universe has changed over 13.8 billion years: astronomy from Babylon, Ptolemy and the Islamic observatories to Copernicus, Kepler, Galileo and Newton; Leavitt, Slipher, Hubble and Lemaître and the expanding universe; the Big Bang versus the steady state, the cosmic microwave background (COBE, WMAP, Planck) and the light elements; inflation, dark matter and dark energy; cosmic dawn, the first stars and the galaxies seen by JWST; galaxies, black holes and the Milky Way; the life and death of stars and the making of the elements (B²FH, kilonovae); the formation of the Sun, Earth and Moon and planets around other stars; the future of the Sun, the Milky Way and the universe; open problems, misunderstandings, and cosmology and faith. Sources in `cosmic_paper/`. |

Other documents:

| File | What it is |
|---|---|
| `Factors_of_Life.*`, `Factors_of_Life_Diagram.png` | A shorter explainer of the sixteen factors of life, with a diagram. |
| `Evolution_of_Life_Discussion_2026-12-04.*` | The full discussion the papers above grew from: evolution, the origin of life, the RNA world, LUCA, the Cambrian explosion, mass extinctions and human evolution. |
| `Lesson_Discover_a_Law_from_Your_Measurements.*`, `..._Urdu.*` | A classroom lesson for classes 9 and 10 (English and Urdu, `.docx`, `.pdf`, `.txt`): students time a pendulum, type their measurements into a CSV file, and `evolve_formula.py` finds T = k × √L and leaves out the mass. Includes a prediction step, discussion questions, honest-testing rules, projects, teacher notes and a one-page worksheet. Data files are in [lesson_discover/](lesson_discover/README.md). |
| `Lesson_Plant_Growth_and_Sunlight.*`, `..._Urdu.*` | A three-week classroom lesson (English and Urdu): bean plants in three places with about 6, 3 and 1 hours of sun, measured every two days, as a fair test. Students draw S-shaped growth curves, run `evolve_formula.py` and compare it with a straight line (`plan_b/check_marks.py`), and learn why a formula for living things is a rough trend, valid only inside the measured range, not a law. Data files in [lesson_discover/](lesson_discover/README.md). |
| `paper/` | Journal manuscript about the evolution models in this repository, prepared for *Developmental Biology Advances*. See [paper/README.md](paper/README.md). |

## Papers: Muslim scholars and evolution

Two short papers, each in Urdu and English, as Word (`.docx`), PDF (`.pdf`) and text (`.txt`).

| Paper | Files | What it covers |
|---|---|---|
| Evolution Theory and the Work of Muslim Scholars | `Muslim_Scholars_Evolution_Theory_English.*`, `Muslim_Scholars_Evolution_Theory_Urdu.*` | Classical thinkers (al-Jahiz, Ikhwan al-Safa, Ibn Miskawayh, al-Tusi, Rumi, Ibn Khaldun), the response to Darwin (Sir Sayyid, al-Afghani, al-Jisr, Iqbal, Maududi), contemporary scholars, the Quranic verses most discussed, and the four main positions today. |
| Al-Farabi, Ibn Sina, Ikhwan al-Safa, Ibn Miskawayh and Ibn Khaldun | `Farabi_Ibn_Sina_Ikhwan_Miskawayh_Ibn_Khaldun_English.*`, `Farabi_Ibn_Sina_Ikhwan_Miskawayh_Ibn_Khaldun_Urdu.*` | Al-Farabi's ladder of beings and how the four later thinkers built on it: Ibn Sina on fossils and deep time, the Ikhwan's linking beings, Ibn Miskawayh's detailed steps, and Ibn Khaldun's "preparedness" and environment. Each section notes where these ideas differ from modern evolution. |
