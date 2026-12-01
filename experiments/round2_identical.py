"""Round 2: prove the diagnostics only observe.

Runs the same seed twice, with diagnostics off and on, and compares the state
of the world every 100 steps and the random-number generator at the end.
If logging changed anything (or used a random number), they would differ.

    python experiments/round2_identical.py [seed] [climate] [steps]
"""
import os
import random
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import evolve_nature as E  # noqa: E402

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 3
climate = sys.argv[2] if len(sys.argv) > 2 else "stable"
steps = int(sys.argv[3]) if len(sys.argv) > 3 else 1500


def run(diagnose):
    args = types.SimpleNamespace(steps=steps, start=300, mutation=1.0, sexual=True,
                                 sexes=True, compete=False, choosy=0.0, barrier=None,
                                 parasites=True, virulence=0.15, seasons=True,
                                 climate=climate, predators=True, diagnose=diagnose)
    random.seed(seed)
    w = E.World(args)
    trace = []
    for s in range(1, steps + 1):
        w.step(s)
        if s % 100 == 0:
            trace.append((s, len(w.pop), len(w.preds), w.kills, w.births,
                          repr(sum(c.energy for c in w.pop)),
                          repr(sum(p.energy for p in w.preds))))
        if not w.pop:
            break
    return trace, random.getstate(), (w.diag.rows if w.diag else None)


off, rng_off, _ = run(0)
on, rng_on, rows = run(50)
print(f"seed {seed}, {climate}, {steps} steps")
print(f"  world state identical at all {len(off)} checkpoints: {off == on}")
print(f"  random generator identical at the end: {rng_off == rng_on}")
print(f"  diagnostic rows recorded: {len(rows)}")
print(f"  last checkpoint: prey {off[-1][1]}, predators {off[-1][2]}, kills {off[-1][3]}")
sys.exit(0 if off == on and rng_off == rng_on else 1)
