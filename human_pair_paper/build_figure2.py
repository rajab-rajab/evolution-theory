"""Draws Figure 2: the mother-lines and father-lines of the simulated example family.

Usage: python human_pair_paper/build_figure2.py [ur|ar]
"""
import pathlib, random, subprocess, sys, tempfile
from pair_simulation import GENERATIONS as G, forward, lines_back, meeting

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H, TOP, ROW = 1000, 860, 120, 6.6
FATHER, MOTHER, INK, SOFT = "#2f6fae", "#c8642b", "#222", "#666"
s = []
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
T = {
    "en": {"m": "Mother to child", "f": "Father to son", "people": "{} living people, followed back", "men": "{} living men, followed back",
           "gen": "Generation", "at": "{}, generation {}", "m0": "First mother", "f0": "First father",
           "mt": "Mitochondrial mother", "y": "Y-chromosome father",
           "note": "The people of generation 100. Simulated family; each line joins a child to one parent."},
    "ur": {"m": "ماں سے بچے تک", "f": "باپ سے بیٹے تک", "people": "{} زندہ لوگ، پیچھے کی طرف", "men": "{} زندہ مرد، پیچھے کی طرف",
           "gen": "نسل", "at": "{}، نسل {}", "m0": "پہلی ماں", "f0": "پہلا باپ",
           "mt": "مائٹوکونڈریائی ماں", "y": "وائی کروموسومی باپ",
           "note": "نسل 100 کے لوگ۔ فرضی خاندان؛ ہر لکیر بچے کو ماں یا باپ میں سے ایک سے ملاتی ہے۔"},
    "ar": {"m": "من الأم إلى الولد", "f": "من الأب إلى الابن", "people": "الناس الأحياء الـ{}، رجوعًا إلى الوراء", "men": "الرجال الأحياء الـ{}، رجوعًا إلى الوراء",
           "gen": "الجيل", "at": "{}، الجيل {}", "m0": "الأم الأولى", "f0": "الأب الأول",
           "mt": "الأم الميتوكوندرية", "y": "أبو الكروموسوم Y",
           "note": "أهل الجيل 100. عائلة محاكاة؛ وكل خط يصل ولدًا بأحد والديه."},
}[LANG]


def text(x, y, t, size=20, weight="normal", fill=INK, anchor="start"):
    if LANG != "en":                                    # right-to-left text starts at its right edge
        anchor = {"start": "end", "end": "start"}.get(anchor, anchor)
    s.append(f'<text direction="{"ltr" if LANG == "en" else "rtl"}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{t}</text>')


def tree(world, parent, left, width, colour, title, who, first, met_name, side):
    sets = lines_back(world, parent)[::-1]              # generation 0 first
    met, _ = meeting(sets[::-1])
    children = [{} for _ in range(G + 1)]
    for g in range(1, G + 1):
        for i in sorted(sets[g]):
            children[g - 1].setdefault(world[g][i][parent], []).append(i)
    order, stack = [], [(0, next(iter(sets[0])))]       # depth first, so lines never cross
    while stack:
        g, i = stack.pop()
        if g == G:
            order.append(i)
        else:
            stack.extend((g + 1, c) for c in reversed(children[g][i]))
    x = {(G, i): left + width * (k + 0.5) / len(order) for k, i in enumerate(order)}
    y = lambda g: TOP + g * ROW
    for g in range(G - 1, -1, -1):
        for i in sets[g]:
            xs = [x[g + 1, c] for c in children[g][i]]
            x[g, i] = (min(xs) + max(xs)) / 2
            for a in xs:
                s.append(f'<path d="M{x[g, i]:.1f} {y(g):.1f}L{a:.1f} {y(g + 1):.1f}" stroke="{colour}" stroke-width="2" stroke-linecap="round"/>')
    mid = left + width / 2
    text(mid, 34, title, 24, "bold", anchor="middle")
    text(mid, 62, T[who].format(len(order)), 19, fill=SOFT, anchor="middle")
    for g, name in ((0, first), (met, met_name)):
        px, py = x[g, next(iter(sets[g]))], y(g)
        s.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="9" fill="{colour}" stroke="#fff" stroke-width="2"/>')
        text(px + 17 * side, py - 12, T["at"].format(name, g) if g else name, 20, "bold", anchor="start" if side > 0 else "end")


seed = 0
while (world := forward(random.Random(f"pair, 100 people {seed}"), 1, 100)) is None:
    seed += 1
for g in range(0, G + 1, 20):
    yy = TOP + g * ROW
    s.append(f'<line x1="70" y1="{yy}" x2="{W - 10}" y2="{yy}" stroke="#e2e2e2" stroke-width="1"/>')
    text(58, yy + 6, g, 18, fill=SOFT, anchor="end")
text(10, TOP - 26, T["gen"], 18, fill=SOFT)
tree(world, 1, 90, 420, MOTHER, T["m"], "people", T["m0"], T["mt"], 1)
tree(world, 2, 560, 420, FATHER, T["f"], "men", T["f0"], T["y"], -1)
text(W / 2, TOP + G * ROW + 40, T["note"], 19, fill=SOFT, anchor="middle")

html = (f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#fff}}text{{font-family:{FONT};word-spacing:{5 if LANG == 'ur' else 0}px}}</style>'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" fill="none">{"".join(s)}</svg>')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    page = pathlib.Path(d) / "figure.html"
    page.write_text(html, encoding="utf-8")
    out = HERE / f"Figure_Lines_Back_to_the_First_Pair{SUFFIX}.png"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={W},{H}", f"--screenshot={out}", page.as_uri()],
                   check=True, capture_output=True, timeout=240)
    print("wrote", out.name)
