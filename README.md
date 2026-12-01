# Evolution Theory

Teaching models of evolution, written in plain Python (3.10+, no extra packages).

**Start here: [TEACHING_GUIDE.md](TEACHING_GUIDE.md).** It has 8 lessons, each with the exact command, the measured result, the model's assumptions and what it cannot show. Version: `v1.2`. Licensed under the MIT License (see `LICENSE`).

| File | What it is |
|---|---|
| `evolve_name.py` | Version 1: evolves a name from random letters (has a target). |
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
