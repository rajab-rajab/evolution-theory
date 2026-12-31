"""Draws the two figures of the paper on the creation of the jinn with Microsoft Edge.

Usage: python jinn_paper/build_figures.py [ur|ar]
In Urdu and Arabic the order of the panels and the direction of the time line run from right to left.
"""
import pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
INK, GREY = "#191919", "#555555"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
RTL = LANG != "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
T = {
    "en": dict(cols=[("Angels", "from light", "Muslim 2996", "They do not", "disobey God (66:6)"),
                     ("Jinn", "from a flame of fire", "15:27; 55:15", "Created before Adam", "Hidden from us (7:27)"),
                     ("Adam", "from clay", "15:26; 55:14", "Given the spirit (15:29)", "Father of mankind")],
               band=("Created to worship (51:56); can obey or disobey;", "will be judged (6:130)"),
               angels=("Angels", "time not stated"), jinn=("Jinn", "before Adam (15:27)"),
               gap=("unknown time", "no number of years", "in the Quran"),
               events=("Creation of Adam", "Refusal of Iblis", "Children of Adam")),
    "ur": dict(cols=[("فرشتے", "نور سے", "مسلم 2996", "وہ اللہ کی نافرمانی", "نہیں کرتے (66:6)"),
                     ("جن", "آگ کے شعلے سے", "15:27؛ 55:15", "آدم سے پہلے پیدا کیے گئے", "ہم سے چھپے ہوئے (7:27)"),
                     ("آدم", "مٹی سے", "15:26؛ 55:14", "روح دی گئی (15:29)", "انسانوں کے باپ")],
               band=("عبادت کے لیے پیدا کیے گئے (51:56)؛ اطاعت یا نافرمانی کر سکتے ہیں؛", "ان کا حساب ہوگا (6:130)"),
               angels=("فرشتے", "وقت نہیں بتایا گیا"), jinn=("جن", "آدم سے پہلے (15:27)"),
               gap=("نامعلوم مدت", "قرآن میں سالوں کی", "کوئی تعداد نہیں"),
               events=("آدم کی تخلیق", "ابلیس کا انکار", "آدم کی اولاد")),
    "ar": dict(cols=[("الملائكة", "من نور", "مسلم 2996", "لا يعصون الله", "(66:6)"),
                     ("الجن", "من مارج من نار", "15:27؛ 55:15", "خُلقوا قبل آدم", "مستترون عنا (7:27)"),
                     ("آدم", "من طين", "15:26؛ 55:14", "نُفخت فيه الروح (15:29)", "أبو البشر")],
               band=("خُلقوا للعبادة (51:56)؛ يستطيعون الطاعة والمعصية؛", "وسيُحاسبون (6:130)"),
               angels=("الملائكة", "لم يُذكر الزمن"), jinn=("الجن", "قبل آدم (15:27)"),
               gap=("مدة مجهولة", "لا يذكر القرآن", "عددًا من السنين"),
               events=("خلق آدم", "امتناع إبليس", "ذرية آدم")),
}[LANG]

def text(x, y, t, size=20, weight="normal", fill=INK):
    extra = ""
    if any("\u0600" <= c <= "\u06ff" for c in t):
        extra = ' direction="rtl"' + (' word-spacing="4"' if LANG == "ur" else "")
        if LANG == "ur":
            y -= 4          # Nastaleeq hangs lower than the other faces
    elif LANG == "ur":
        extra = ' style="font-family:Times New Roman"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="middle"{extra}>{t}</text>'

def rect(x, y, w, h, fill):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#bbb" stroke-width="1.5"/>'

def origins():
    s = []
    for i, ((name, origin, ref, a, b), colour) in enumerate(zip(T["cols"], ("#fff8dc", "#fde3d3", "#e8dccb"))):
        x = 15 + (2 - i if RTL else i) * 328
        m = x + 157
        s += [rect(x, 10, 314, 330, colour), text(m, 50, name, 28, "bold")]
        if i == 0:      # a shining light
            s.append(f'<circle cx="{m}" cy="125" r="24" fill="#f2b705"/>')
            s += [f'<path d="M{m} 88 V72" stroke="#f2b705" stroke-width="6" stroke-linecap="round" transform="rotate({k * 45} {m} 125)"/>'
                  for k in range(8)]
        elif i == 1:    # a flame
            s += [f'<path d="M{m} 68 C{m + 14} 100 {m + 44} 112 {m + 36} 146 C{m + 30} 178 {m - 30} 178 {m - 36} 146 C{m - 42} 120 {m - 12} 108 {m} 68Z" fill="#f47230"/>',
                  f'<path d="M{m} 116 C{m + 8} 132 {m + 20} 138 {m + 15} 154 C{m + 10} 170 {m - 10} 170 {m - 15} 154 C{m - 18} 140 {m - 4} 134 {m} 116Z" fill="#ffd166"/>']
        else:           # a heap of clay
            s.append(f'<path d="M{m - 58} 168 Q{m - 48} 118 {m - 14} 122 Q{m + 6} 84 {m + 32} 122 Q{m + 58} 128 {m + 60} 168Z" fill="#8a5a33"/>')
        s += [text(m, 212, origin, 23, "bold"), text(m, 240, ref, 18, fill=GREY), text(m, 284, a, 19), text(m, 312, b, 19)]
    x = 15 if RTL else 343
    s += [rect(x, 356, 642, 62, "#e3e8ef"), text(x + 321, 382, T["band"][0], 19), text(x + 321, 406, T["band"][1], 19)]
    return "".join(s), "Figure_Three_Origins", 1000, 430

def order():
    X = (lambda x: 1000 - x) if RTL else (lambda x: x)
    box = X(330) if RTL else 40
    s = [f'<path d="M{X(40)} 150 H{X(955)}" stroke="{INK}" stroke-width="4" marker-end="url(#a)"/>',
         rect(box, 40, 290, 84, "#fff8dc"), text(X(185), 75, T["angels"][0], 24, "bold"), text(X(185), 104, T["angels"][1], 18, fill=GREY),
         rect(box, 176, 290, 84, "#fde3d3"), text(X(185), 211, T["jinn"][0], 24, "bold"), text(X(185), 240, T["jinn"][1], 18, fill=GREY),
         text(X(430), 128, T["gap"][0], 20, "bold"), text(X(430), 184, T["gap"][1], 18, fill=GREY), text(X(430), 206, T["gap"][2], 18, fill=GREY)]
    for x, t, ref, up in zip((610, 735, 865), T["events"], ("15:28–29", "18:50", "4:1"), (False, True, False)):
        s += [f'<circle cx="{X(x)}" cy="150" r="10" fill="#257de0" stroke="#fff" stroke-width="2"/>',
              text(X(x), 95 if up else 190, t, 19, "bold"), text(X(x), 119 if up else 214, ref, 18, fill=GREY)]
    return "".join(s), "Figure_Order_of_Creation", 1000, 290

def shoot(job):
    svg, name, W, H = job
    name += SUFFIX + ".png"
    html = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff}text{font-family:' + FONT + '}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="{INK}"/></marker></defs>{svg}</svg>')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d) / "figure.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={W},{H}", f"--screenshot={HERE / name}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
    return name

if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        for n in pool.map(shoot, [origins(), order()]):
            print("wrote", n)
