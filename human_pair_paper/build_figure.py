"""Draws Figure 1 of the paper (23 + 23 chromosomes) as a PNG with Microsoft Edge.

Usage: python human_pair_paper/build_figure.py [ur|ar]
"""
import pathlib, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1000, 830
F, M, INK = "#2f6fae", "#c8642b", "#222"
# Approximate relative lengths of chromosomes 1 to 22 (chromosome 1 = 100).
LEN = [100, 97, 80, 76, 73, 69, 64, 58, 56, 54, 54, 54, 46, 43, 41, 36, 33, 32, 24, 26, 19, 20]
X, Y = 62, 23
s = []
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
LIFT = 6 if LANG == "ar" else 0                    # Amiri letters reach lower
T = {
    "en": {"father": "Father (male)", "mother": "Mother (female)", "cells": "46 chromosomes in each body cell",
           "xy": "22 pairs + X and Y", "xx": "22 pairs + X and X", "sperm": "Sperm: 23 chromosomes", "egg": "Egg: 23 chromosomes",
           "s_note": "one of each, and X or Y", "e_note": "one of each, and X", "join": "join",
           "first": "First cell of the child: 23 + 23 = 46 chromosomes, in 23 pairs",
           "pairs": "In every pair, one came from the father and one from the mother", "child": "A human child",
           "boy": "Y from the father: usually a boy, as drawn here", "girl": "X from the father: usually a girl"},
    "ur": {"father": "باپ (مرد)", "mother": "ماں (عورت)", "cells": "جسم کے ہر خلیے میں 46 کروموسوم",
           "xy": "22 جوڑے + X اور Y", "xx": "22 جوڑے + X اور X", "sperm": "سپرم: 23 کروموسوم", "egg": "بیضہ: 23 کروموسوم",
           "s_note": "ہر جوڑے کا ایک، اور X یا Y", "e_note": "ہر جوڑے کا ایک، اور X", "join": "ملاپ",
           "first": "بچے کا پہلا خلیہ: 23 اور 23 مل کر 46 کروموسوم، 23 جوڑوں میں",
           "pairs": "ہر جوڑے میں ایک باپ سے آیا اور ایک ماں سے", "child": "انسانی بچہ",
           "boy": "باپ سے Y: عام طور پر لڑکا، جیسا یہاں دکھایا گیا", "girl": "باپ سے X: عام طور پر لڑکی"},
    "ar": {"father": "الأب (ذكر)", "mother": "الأم (أنثى)", "cells": "46 كروموسومًا في كل خلية من خلايا الجسم",
           "xy": "22 زوجًا + X وY", "xx": "22 زوجًا + X وX", "sperm": "الحيوان المنوي: 23 كروموسومًا", "egg": "البويضة: 23 كروموسومًا",
           "s_note": "واحد من كل زوج، مع X أو Y", "e_note": "واحد من كل زوج، مع X", "join": "التحام",
           "first": "الخلية الأولى للطفل: 23 مع 23 تساوي 46 كروموسومًا، في 23 زوجًا",
           "pairs": "في كل زوج واحد من الأب وواحد من الأم", "child": "طفل بشري",
           "boy": "Y من الأب: صبي في العادة، كما في هذا الرسم", "girl": "X من الأب: بنت في العادة"},
}[LANG]

def text(x, y, t, size=21, weight="normal", fill=INK, style="normal"):
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" font-style="{style}" fill="{fill}" text-anchor="middle" direction="{"ltr" if LANG == "en" or t == "Y X" else "rtl"}">{t}</text>')

def bar(x, base, length, colour, k, w):
    h = length * k
    s.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{w}" height="{h:.1f}" rx="{w / 2}" fill="{colour}"/>')

def box(x, y, w, h, colour):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{colour}" fill-opacity="0.08" stroke="{colour}" stroke-width="2.5"/>')

def arrow(x1, y1, x2, y2):
    s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#555" stroke-width="3" marker-end="url(#a)"/>')

# Row 1: the two parents
for cx, who, colour, sexes in ((250, T["father"], F, T["xy"]), (750, T["mother"], M, T["xx"])):
    box(cx - 170, 12, 340, 104, colour)
    text(cx, 45, who, 25, "bold", colour)
    text(cx, 74, T["cells"], 20)
    text(cx, 101, sexes, 20)
    arrow(cx, 120, cx, 156)

# Row 2: one set of 23 in each germ cell
for cx, who, colour, last, note in ((250, T["sperm"], F, None, T["s_note"]), (750, T["egg"], M, X, T["e_note"])):
    box(cx - 225, 164, 450, 196, colour)
    text(cx, 197, who, 24, "bold", colour)
    for i, n in enumerate(LEN + [X if last else Y]):
        bar(cx - 206 + i * 18, 322, n, colour, 1.0, 10)
    text(cx, 349 - LIFT, note, 20)
arrow(300, 366, 400, 420)
arrow(700, 366, 600, 420)
text(500, 398, T["join"], 22, "bold")

# Row 3: 23 pairs in the first cell of the child
box(60, 430, 880, 230, "#4b7a3a")
text(500, 465, T["first"], 25, "bold", "#35602a")
for i, n in enumerate(LEN + [None]):
    x = 84 + i * 36.6
    bar(x, 600, n if n else Y, F, 1.12, 11)
    bar(x + 13, 600, n if n else X, M, 1.12, 11)
    text(x + 12, 624, i + 1 if n else "Y X", 17)
text(500, 650 - LIFT, T["pairs"], 20)
arrow(500, 666, 500, 702)

# Row 4: the child
box(250, 710, 500, 104, "#4b7a3a")
text(500, 743, T["child"], 25, "bold", "#35602a")
text(500, 772, T["boy"], 20)
text(500, 799, T["girl"], 20)

html = (f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#fff}}text{{font-family:{FONT};word-spacing:{5 if LANG == 'ur' else 0}px}}</style>'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" '
        f'markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#555"/></marker></defs>{"".join(s)}</svg>')
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    page = pathlib.Path(d) / "figure.html"
    page.write_text(html, encoding="utf-8")
    out = HERE / f"Figure_23_plus_23_Chromosomes{SUFFIX}.png"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={W},{H}", f"--screenshot={out}", page.as_uri()],
                   check=True, capture_output=True, timeout=240)
    print("wrote", out.name)
