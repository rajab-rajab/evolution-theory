"""Draws the two figures of the paper on time and space with Microsoft Edge.

Usage: python time_space_paper/build_figures.py [ur|ar]
The scales run from left to right in every language; only the words are translated.
The values are calculated here from the standard formulas; the satellite values are also printed.
"""
import math, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
T = {
    "en": dict(speed="Speed of the clock, as part of the speed of light", passed="Seconds that pass for us", unit=" s",
               bars=(("Speed", "clock runs slow"), ("Height", "clock runs fast"), ("Together", "clock runs fast")),
               scale="Millionths of a second a day, compared with a clock on the ground"),
    "ur": dict(speed="گھڑی کی رفتار، روشنی کی رفتار کے حصے کے طور پر", passed="ہمارے ہاں گزرنے والے سیکنڈ", unit="",
               bars=(("رفتار", "گھڑی سست"), ("بلندی", "گھڑی تیز"), ("دونوں ملا کر", "گھڑی تیز")),
               scale="زمین پر رکھی گھڑی کے مقابلے میں، روزانہ سیکنڈ کے ملینویں حصے"),
    "ar": dict(speed="سرعة الساعة، نسبةً إلى سرعة الضوء", passed="الثواني التي تمر عندنا", unit="",
               bars=(("السرعة", "الساعة تبطئ"), ("الارتفاع", "الساعة تسرع"), ("المحصلة", "الساعة تسرع")),
               scale="أجزاء من مليون من الثانية في اليوم، بالمقارنة بساعة على الأرض"),
}[LANG]
INK, GREY, BLUE, RED = "#191919", "#555555", "#2a6fb0", "#c2562d"
C = 299792458.0                 # speed of light, m/s
GM = 3.986004418e14             # Earth, m^3/s^2
R_GPS = 2.6562e7                # radius of a GPS orbit, m
W0 = 6.96929e-10                # potential on the geoid (with the Earth's rotation) / c^2
DAY = 86400e6                   # microseconds in a day

def gamma(v):
    return 1 / math.sqrt(1 - v * v)

def text(x, y, t, size=20, weight="normal", fill=INK, anchor="middle", extra=""):
    if any("\u0600" <= c <= "\u06ff" for c in str(t)):
        extra += ' direction="rtl"' + (' word-spacing="4"' if LANG == "ur" else "")
        anchor = {"start": "end", "end": "start"}.get(anchor, anchor)    # x stays the same side of the words
        size += 3 if LANG == "ur" else 2
    else:
        extra += ' style="font-family:Times New Roman"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{extra}>{t}</text>'

def line(x1, y1, x2, y2, stroke="#dddddd", w=1.5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{w}"/>'

def moving():
    X = lambda v: 100 + 850 * v
    Y = lambda g: 430 - 48 * g
    s = []
    for g in range(0, 9):
        s += [line(100, Y(g), 950, Y(g)), text(86, Y(g) + 6, g, 18, fill=GREY, anchor="end")]
    for p in range(0, 101, 10):
        s.append(text(X(p / 100), 458, f"{p}%", 18, fill=GREY))
    s.append(line(100, Y(0), 950, Y(0), INK, 2))
    pts = " ".join(f"{X(v):.1f},{Y(gamma(v)):.1f}" for v in [k / 1000 for k in range(0, 992)] if gamma(v) <= 8)
    s.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="4"/>')
    for v, dx, dy in ((0.5, 0, -16), (0.9, -14, -8), (0.99, -14, 6)):
        s += [f'<circle cx="{X(v):.1f}" cy="{Y(gamma(v)):.1f}" r="7" fill="{RED}"/>',
              text(X(v) + dx, Y(gamma(v)) + dy, f"{v:.0%}: {gamma(v):.2f}{T["unit"]}", 19, "bold", anchor="middle" if dx == 0 else "end")]
    s += [text(525, 492, T["speed"], 20),
          text(30, 238, T["passed"], 20, extra=' transform="rotate(-90 30 238)"')]
    return "".join(s), "Figure_Moving_Clock", 1000, 505

def satellite():
    speed = -GM / R_GPS / 2 / C**2 * DAY
    height = (W0 - GM / R_GPS / C**2) * DAY
    net = speed + height
    print(f"satellite clock, microseconds a day: speed {speed:.1f}, height {height:.1f}, together {net:.1f}")
    X = lambda u: 400 + 10.5 * u
    s = []
    for u in range(-10, 51, 10):
        s += [line(X(u), 20, X(u), 262), text(X(u), 290, f"{u:+d}".replace("-", "\u2212") if u else "0", 18, fill=GREY)]
    for i, (name, note, u, col) in enumerate((T["bars"][0] + (speed, RED), T["bars"][1] + (height, BLUE),
                                              T["bars"][2] + (net, "#4b4b4b"))):
        y = 34 + i * 76
        x0, x1 = sorted((X(0), X(u)))
        s += [text(20, y + 24, name, 22, "bold", anchor="start"), text(20, y + 48, note, 18, fill=GREY, anchor="start"),
              f'<rect x="{x0:.1f}" y="{y}" width="{x1 - x0:.1f}" height="54" fill="{col}"/>',
              text(x1 + 10, y + 35, f"{u:+.1f}".replace("-", "\u2212"), 22, "bold", anchor="start")]
    s += [line(X(0), 20, X(0), 262, INK, 2), text(610, 322, T["scale"], 20)]
    return "".join(s), "Figure_Satellite_Clock", 1000, 338

def draw(fig):
    body, name, w, h = fig
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d, "f.html")
        page.write_text(f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;background:#fff}}svg{{display:block;font-family:{FONT}}}</style>'
                        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>', encoding="utf-8")
        out = HERE / f"{name}{SUFFIX}.png"
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/p", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={w},{h}", f"--screenshot={out}", page.as_uri()],
                       check=True, capture_output=True, timeout=90)
        print("wrote", out.name)

with ThreadPoolExecutor() as pool:
    list(pool.map(draw, [moving(), satellite()]))
