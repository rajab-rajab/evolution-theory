"""Draws the three figures of the paper on human beings, animals and common ancestry with Microsoft Edge.

Usage: python build_figures.py [ur|ar]       (figure 2 reads gene_compare.json, written by gene_compare.py)
"""
import json, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BLUE, ORANGE, INK, GREY = "#257de0", "#f47230", "#191919", "#666666"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
T = {
    "en": dict(bio="Most biologists", author="The author", names=["Plants", "Fish", "Monkeys", "Chimpanzee"], human="Human",
               first="first life on the earth", anc1="common ancestor of", anc2="human and chimpanzee",
               adam1="Adam and Eve,", adam2="from Paradise", species=None,
               axis="Amino acids that are the same as in the human protein (median of the genes compared)",
               chimp="Chimpanzee: two chromosomes", a="chromosome 2A", b="chromosome 2B", hum="Human being: chromosome 2",
               used="centromere in use", ends="end pieces, now in the middle", old="remnant of the second centromere"),
    "ur": dict(bio="اکثر ماہرینِ حیاتیات", author="مصنف", names=["نباتات", "مچھلیاں", "بندر", "چمپینزی"], human="انسان",
               first="زمین پر پہلی زندگی", anc1="انسان اور چمپینزی", anc2="کا مشترک جد",
               adam1="آدم و حوا،", adam2="جنت سے",
               species=["چمپینزی", "گوریلا", "ریسس بندر", "کتا", "گائے", "چوہا", "مرغی", "زیبرا مچھلی"],
               axis="امینو ایسڈ جو انسانی پروٹین جیسے ہی ہیں (موازنہ کیے گئے جینوں کا وسطانیہ)",
               chimp="چمپینزی: دو کروموسوم", a="کروموسوم 2A", b="کروموسوم 2B", hum="انسان: کروموسوم 2",
               used="کام کرنے والا سینٹرومیئر", ends="سروں کے ٹکڑے، اب بیچ میں", old="دوسرے سینٹرومیئر کی باقیات"),
    "ar": dict(bio="أكثر علماء الأحياء", author="المؤلف", names=["النبات", "الأسماك", "القرود", "الشمبانزي"], human="الإنسان",
               first="أول حياة على الأرض", anc1="السلف المشترك", anc2="للإنسان والشمبانزي",
               adam1="آدم وحواء،", adam2="من الجنة",
               species=["الشمبانزي", "الغوريلا", "قرد الريسوس", "الكلب", "البقرة", "الفأر", "الدجاجة", "سمكة الزيبرا"],
               axis="الأحماض الأمينية المطابقة لما في البروتين البشري (وسيط الجينات المقارنة)",
               chimp="الشمبانزي: كروموسومان", a="الكروموسوم 2A", b="الكروموسوم 2B", hum="الإنسان: الكروموسوم 2",
               used="السنترومير العامل", ends="القطع الطرفية، وهي الآن في الوسط", old="بقية السنترومير الثاني"),
}[LANG]
s = []

def text(x, y, t, size=20, weight="normal", fill=INK, anchor="middle"):
    extra = ""
    if any("\u0600" <= c <= "\u06ff" for c in t):
        extra = ' direction="rtl"' + (' word-spacing="5"' if LANG == "ur" else "")
        anchor = {"start": "end", "end": "start"}.get(anchor, anchor)
    elif LANG == "ur":
        extra = ' style="font-family:Times New Roman"'   # plain numbers and the usual % sign
    s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{t}</text>')
def path(d, color, w=5, extra=""):
    s.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" {extra}/>')
def dot(x, y, color, r=8):
    s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')
def rect(x, y, w, h, fill, rx=0, extra=""):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>')

def accounts():
    for x0, title in ((10, T["bio"]), (510, T["author"])):
        rect(x0, 10, 480, 500, "#fafafa", 12, 'stroke="#ccc" stroke-width="1.5"')
        text(x0 + 240, 48, title, 25, "bold")
    names = T["names"]
    for x0, human in ((10, True), (510, False)):
        xs = [60, 145, 235, 330]
        path(f"M{x0 + 60} 470 L{x0 + 60} 135", BLUE)
        path(f"M{x0 + 60} 430 Q{x0 + 145} 400 {x0 + xs[1]} 135", BLUE)
        path(f"M{x0 + 114.4} 368.4 Q{x0 + 205} 320 {x0 + xs[2]} 135", BLUE)
        path(f"M{x0 + 189.9} 285.9 Q{x0 + 290} 250 {x0 + xs[3]} 135", BLUE)
        for n, x in zip(names, xs):
            dot(x0 + x, 135, BLUE)
            text(x0 + x, 113, n, 17)
        dot(x0 + 60, 470, BLUE)
        text(x0 + 75, 478, T["first"], 18, fill=GREY, anchor="start")
        if human:
            path(f"M{x0 + 288.4} 214.4 Q{x0 + 395} 195 {x0 + 430} 135", ORANGE)
            dot(x0 + 288.4, 214.4, INK, 9)
            text(x0 + 302, 252, T["anc1"], 18, anchor="start")
            text(x0 + 302, 274, T["anc2"], 18, anchor="start")
        else:
            path(f"M{x0 + 430} 330 L{x0 + 430} 135", ORANGE)
            dot(x0 + 430, 330, ORANGE, 11)
            text(x0 + 405, 362, T["adam1"], 19, "bold")
            text(x0 + 405, 386, T["adam2"], 19, "bold")
        dot(x0 + 430, 135, ORANGE)
        text(x0 + 430, 113, T["human"], 17, "bold")
    return "Figure_Two_Accounts_of_Human_Origin.png", 1000, 520

def likeness():
    d = json.loads((HERE / "gene_compare.json").read_text(encoding="utf-8"))["species"]
    X0, W = 190, 700
    for v in range(0, 101, 20):
        path(f"M{X0 + v / 100 * W} 20 L{X0 + v / 100 * W} 372", "#e2e2e2", 1.5)
        text(X0 + v / 100 * W, 398, f"{v}%", 18, fill=GREY)
    for i, (n, r) in enumerate(d.items()):
        y, w = 28 + i * 43, r["median"] / 100 * W
        text(X0 - 14, y + 21, T["species"][i] if T["species"] else n, 20, anchor="end")
        s.append(f'<path d="M{X0} {y} H{X0 + w - 4} q4 0 4 4 V{y + 24} q0 4 -4 4 H{X0}Z" fill="{BLUE}"/>')
        text(X0 + w + 10, y + 21, f'{r["median"]:.1f}%', 20, "bold", anchor="start")
    path(f"M{X0} 20 L{X0} 372", "#777", 2)
    text(X0 + W / 2, 432, T["axis"], 19)
    return "Figure_Likeness_of_Proteins.png", 1000, 450

def chromosome():
    def chrom(x, y, w, color, cen, old=None):
        rect(x, y, w, 40, color, 20)
        rect(x, y, 26, 40, INK, 13); rect(x + w - 26, y, 26, 40, INK, 13)
        s.append(f'<ellipse cx="{x + cen}" cy="{y + 20}" rx="13" ry="25" fill="#fff" stroke="{INK}" stroke-width="4"/>')
    text(500, 34, T["chimp"], 23, "bold")
    chrom(80, 66, 330, BLUE, 215); chrom(500, 66, 420, ORANGE, 110)
    text(245, 140, T["a"], 20); text(710, 140, T["b"], 20)
    path("M245 158 L275 206", GREY, 3, 'marker-end="url(#a)"'); path("M710 158 L650 206", GREY, 3, 'marker-end="url(#a)"')
    text(500, 238, T["hum"], 23, "bold")
    x, y = 125, 266
    rect(x, y, 330, 40, BLUE, 20); rect(x + 330, y, 420, 40, ORANGE, 20)
    rect(x + 300, y, 60, 40, INK)
    rect(x, y, 26, 40, INK, 13); rect(x + 724, y, 26, 40, INK, 13)
    s.append(f'<ellipse cx="{x + 215}" cy="{y + 20}" rx="13" ry="25" fill="#fff" stroke="{INK}" stroke-width="4"/>')
    s.append(f'<ellipse cx="{x + 440}" cy="{y + 20}" rx="13" ry="25" fill="#fff" stroke="{INK}" stroke-width="3" stroke-dasharray="5 5"/>')
    path(f"M{x + 215} 316 L{x + 170} 352", GREY, 2); text(x + 130, 376, T["used"], 19)
    path(f"M{x + 330} 312 L{x + 330} 400", GREY, 2); text(x + 330, 424, T["ends"], 19)
    path(f"M{x + 440} 316 L{x + 500} 352", GREY, 2); text(x + 560, 376, T["old"], 19)
    return "Figure_Chromosome_2.png", 1000, 440

def shoot(job):
    svg, name, W, H = job
    html = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff}text{font-family:' + FONT + '}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{GREY}"/></marker></defs>{svg}</svg>')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d) / "figure.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={W},{H}", f"--screenshot={HERE / name}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
    return name

jobs = []
for f in (accounts, likeness, chromosome):
    s.clear()
    name, W, H = f()
    name = name.replace(".png", SUFFIX + ".png")
    jobs.append(("".join(s), name, W, H))
with ThreadPoolExecutor(3) as pool:
    for n in pool.map(shoot, jobs):
        print("wrote", n)
