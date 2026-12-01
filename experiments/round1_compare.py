"""One run of one version, one seed, one climate; prints one result line.
Usage: python compare.py <folder> <label> <seed> <climate>"""
import importlib.util, sys, types, random

folder, label, seed, climate = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
spec = importlib.util.spec_from_file_location("E", folder + "/evolve_nature.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

args = types.SimpleNamespace(steps=3000, start=300, mutation=1.0, sexual=True, sexes=True,
                             compete=False, choosy=0.0, barrier=None, parasites=True,
                             virulence=0.15, seasons=True, climate=climate, predators=True)
random.seed(seed)
w = E.World(args)
prey_out = pred_out = None
peak_pred = 0
for s in range(1, args.steps + 1):
    w.step(s)
    peak_pred = max(peak_pred, len(w.preds))
    if s > E.PRED_START and not w.preds and pred_out is None:
        pred_out = s
    if not w.pop:
        prey_out = s
        break
pop = w.pop
n = max(1, len(pop))
size = sum(c.size for c in pop) / n if pop else float("nan")
speed = sum(c.speed for c in pop) / n if pop else float("nan")
psp = (sum(p.speed for p in w.preds) / len(w.preds)) if w.preds else float("nan")
print(f"{label}\t{climate}\t{seed}\t{prey_out or '-'}\t{pred_out or '-'}\t{len(pop)}\t"
      f"{len(w.preds)}\t{peak_pred}\t{size:.2f}\t{speed:.2f}\t{psp:.2f}")
