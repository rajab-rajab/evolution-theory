"""Draws the two figures of the paper on mind and body with Microsoft Edge.

Usage: python mind_body_paper/build_figures.py [ur|ar]
The drawings are the same in every language; only the words are translated.
Figure 1: approximate rates from the abstract of Cohen, Tyrrell and Smith (1991).
"""
import pathlib, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
T = {
    "en": dict(infected="Became infected", cold="Developed a cold", least="Least stress", most="Most stress",
               mind=("MIND", "thoughts, feelings, choice"), body=("BODY", "brain, heart, skin, immunity"),
               up=("Stress: more colds, slower healing", "Shock: a sudden weakness of the heart", "Expectation: less pain", "Learning: a changed brain"),
               down=("Brain injury: a changed person", "Divided brain: divided knowledge", "Exercise: a better mood", "Sight of a hand: a felt movement")),
    "ur": dict(infected="وائرس نے جڑ پکڑی", cold="زکام ہوا", least="سب سے کم دباؤ", most="سب سے زیادہ دباؤ",
               mind=("ذہن", "خیالات، احساسات، انتخاب"), body=("جسم", "دماغ، دل، جلد، مدافعت"),
               up=("دباؤ: زیادہ زکام، زخم دیر سے بھرنا", "صدمہ: دل کی اچانک کمزوری", "توقع: کم درد", "سیکھنا: بدلا ہوا دماغ"),
               down=("دماغ کی چوٹ: بدلا ہوا انسان", "بٹا ہوا دماغ: بٹا ہوا علم", "ورزش: بہتر مزاج", "ہاتھ کا نظر آنا: حرکت کا احساس")),
    "ar": dict(infected="أصابتهم العدوى", cold="ظهر عليهم الزكام", least="أقل ضغط", most="أكثر ضغط",
               mind=("العقل", "الأفكار والمشاعر والاختيار"), body=("الجسد", "الدماغ والقلب والجلد والمناعة"),
               up=("الضغط: زكام أكثر والتئام أبطأ", "الصدمة: ضعف مفاجئ في القلب", "التوقع: ألم أقل", "التعلم: دماغ متغيّر"),
               down=("إصابة الدماغ: إنسان متغيّر", "دماغ مشطور: معرفة مشطورة", "الرياضة: مزاج أفضل", "رؤية يد: حركة محسوسة")),
}[LANG]
INK, GREY, BLUE, RED = "#191919", "#555555", "#2a6fb0", "#c2562d"

def text(x, y, t, size=20, weight="normal", fill=INK, anchor="middle"):
    if any("\u0600" <= c <= "\u06ff" for c in t):
        extra = ' direction="rtl"' + (' word-spacing="4"' if LANG == "ur" else "")
        size += 3 if LANG == "ur" else 2
    else:
        extra = ' style="font-family:Times New Roman"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{t}</text>'

def colds():
    s, Y = [], lambda v: 360 - v * 3.1
    for v in range(0, 101, 20):
        s += [f'<line x1="90" y1="{Y(v)}" x2="860" y2="{Y(v)}" stroke="{GREY if v == 0 else "#dddddd"}" stroke-width="1.5"/>', text(80, Y(v) + 6, f"{v}%", 17, fill=GREY, anchor="end")]
    for cx, name, lo, hi in ((290, T["infected"], 74, 90), (660, T["cold"], 27, 47)):
        for dx, v, c, l in ((-70, lo, BLUE, T["least"]), (70, hi, RED, T["most"])):
            s += [f'<rect x="{cx + dx - 48}" y="{Y(v)}" width="96" height="{v * 3.1}" fill="{c}"/>', f'<rect x="{cx + dx - 30}" y="{Y(v) - 28}" width="60" height="26" fill="#fff"/>', text(cx + dx, Y(v) - 9, f"{v}%", 21, "bold"), text(cx + dx, 384, l, 17, fill=GREY)]
        s.append(text(cx, 416, name, 21, "bold"))
    return f"Figure_Stress_and_Colds{SUFFIX}.png", 900, 435, "".join(s)

def two_way():
    s = ['<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>']
    for x, t, u, c in ((20, *T["mind"], BLUE), (690, *T["body"], RED)):
        s += [f'<rect x="{x}" y="60" width="240" height="330" rx="14" fill="{c}" fill-opacity=".09" stroke="{c}" stroke-width="2.5"/>', text(x + 120, 218, t, 30, "bold", c), text(x + 120, 250, u, 18, fill=GREY)]
    for y0, L, c, x1, x2 in ((62, T["up"], BLUE, 268, 682), (237, T["down"], RED, 682, 268)):
        for i, t in enumerate(L):
            y = y0 + i * 42
            s += [text(475, y - (5 if LANG == "ar" else 0), t, 18), f'<line x1="{x1}" y1="{y + 10}" x2="{x2}" y2="{y + 10}" stroke="{c}" stroke-width="2.5" marker-end="url(#a)"/>']
    return f"Figure_Two_Way_Influence{SUFFIX}.png", 950, 430, "".join(s)

def shot(fig):
    name, w, h, body = fig
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        p = pathlib.Path(d) / "f.html"
        p.write_text(f'''<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff"><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family='{FONT}'>{body}</svg>''', encoding="utf-8")
        out = pathlib.Path(d) / "f.png"
        edge = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2", f"--user-data-dir={d}/u",
                                 f"--window-size={w},{h}", f"--screenshot={out}", p.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:    # Edge may stay open after the picture is written, so wait for the whole file (IEND ends a PNG)
            for _ in range(120):
                if out.exists() and out.read_bytes()[-8:-4] == b"IEND":
                    break
                time.sleep(0.25)
            else:
                raise TimeoutError(name)
            (HERE / name).write_bytes(out.read_bytes())
        finally:    # close only the Edge started here
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(edge.pid)], capture_output=True)
    print("wrote", name)

with ThreadPoolExecutor(2) as pool:
    list(pool.map(shot, (colds(), two_way())))
