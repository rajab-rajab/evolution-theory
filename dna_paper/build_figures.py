"""Draws the four figures of the paper on DNA, RNA and proteins as PNG files with Microsoft Edge.

Usage: python dna_paper/build_figures.py [ur|ar]
Figure 4 needs code_test.json, which dna_tools.py writes. The words are in T.
In Urdu and Arabic the sequences still run from left to right, as they are always written.
"""
import json, math, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from dna_tools import CODE, START, gene

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BLUE, ORANGE, GREEN, INK, GREY = "#2f6fae", "#c8642b", "#4b7a3a", "#222", "#666"
BASE = {"A": "#2f6fae", "T": "#c8642b", "U": "#c8642b", "G": "#4b7a3a", "C": "#8a5a9e"}
NAME = dict(M="Met", V="Val", H="His", L="Leu", T="Thr", P="Pro", E="Glu", K="Lys", S="Ser")
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
FONT = {"en": '"Times New Roman",serif', "ur": '"Jameel Noori Nastaleeq","Urdu Typesetting",serif', "ar": '"Amiri","Times New Roman",serif'}[LANG]
SUFFIX = {"en": "", "ur": "_Urdu", "ar": "_Arabic"}[LANG]
RTL = LANG != "en"
T = {
    "en": dict(back="backbone of sugar and phosphate", two="A and T: 2 hydrogen bonds", three="G and C: 3 hydrogen bonds",
         turn="one turn, about 10 pairs", small="small bases: C, T", large="large bases: A, G",
         gene="Gene in the DNA: 1,608 bases", rna="Messenger RNA: 628 bases", exon="exon", intron="intron, cut out",
         step1="1. Transcription: copied into RNA, and the introns cut out", step2="2. Translation: read three letters at a time by the ribosome",
         start="The message, from its start signal", chain="The growing chain of amino acids",
         more="... 137 more", step3="3. The first Met is removed; the chain folds and joins others",
         prot="Haemoglobin: 2 alpha chains and 2 beta chains, each holding one haem with iron",
         usual="Usual gene", sickle="Sickle cell gene", dna="DNA", mrna="RNA", aa="Protein",
         w1="Glu: carries a charge, prefers water", s1="Val: no charge, avoids water",
         w2="Haemoglobin stays dissolved;", w3="the red cell is round and flexible", s2="Without oxygen, haemoglobin forms",
         s3="long fibres; the cell bends and stiffens",
         xaxis="Average damage done by a one-letter change (lower is better)", yaxis="Random codes, per thousand",
         real="The real code: 5.19", mean="average of the random codes: 9.41", did="{} of 1,000,000 did as well"),
    "ur": dict(back="شکر اور فاسفیٹ کی ریڑھ", two="A اور T: دو ہائیڈروجن بندھن", three="G اور C: تین ہائیڈروجن بندھن",
         turn="ایک بل، تقریباً 10 جوڑے", small="چھوٹے بیس: C، T", large="بڑے بیس: A، G",
         gene="ڈی این اے میں جین: 1,608 بیس", rna="پیغام رساں آر این اے: 628 بیس", exon="ایکسون", intron="انٹرون، کاٹ دیا جاتا ہے",
         step1="1۔ ٹرانسکرپشن: آر این اے میں نقل، اور انٹرون کی کٹائی", step2="2۔ ترجمہ: رائبوسوم تین تین حروف پڑھتا ہے",
         start="پیغام، آغاز کے اشارے سے", chain="بڑھتی ہوئی امینو ایسڈ کی زنجیر",
         more="مزید 137 ...", step3="3۔ پہلا Met ہٹتا ہے؛ زنجیر تہہ ہو کر دوسروں سے ملتی ہے",
         prot="ہیموگلوبن: 2 الفا اور 2 بیٹا زنجیریں، ہر ایک میں لوہے والا ایک ہیم",
         usual="معمول کا جین", sickle="سکل سیل کا جین", dna="ڈی این اے", mrna="آر این اے", aa="پروٹین",
         w1="Glu: چارج رکھتا ہے، پانی پسند کرتا ہے", s1="Val: بغیر چارج، پانی سے دور رہتا ہے",
         w2="ہیموگلوبن حل شدہ رہتا ہے؛", w3="سرخ خلیہ گول اور لچکدار ہے", s2="آکسیجن نہ ہو تو ہیموگلوبن لمبے",
         s3="ریشے بناتا ہے؛ خلیہ مڑ کر سخت ہو جاتا ہے",
         xaxis="ایک حرف کی تبدیلی کا اوسط نقصان (کم بہتر ہے)", yaxis="بے ترتیب کوڈ، فی ہزار",
         real="اصل کوڈ: 5.19", mean="بے ترتیب کوڈوں کا اوسط: 9.41", did="1,000,000 میں سے {} اتنے اچھے نکلے"),
    "ar": dict(back="هيكل من السكر والفوسفات", two="A وT: رابطتان هيدروجينيتان", three="G وC: ثلاث روابط هيدروجينية",
         turn="لفة واحدة، نحو 10 أزواج", small="قاعدتان صغيرتان: C وT", large="قاعدتان كبيرتان: A وG",
         gene="الجين في الحمض النووي: 1,608 قواعد", rna="RNA المرسال: 628 قاعدة", exon="إكسون", intron="إنترون يُقصّ",
         step1="1. النسخ: نسخة من RNA، وقصّ الإنترونات", step2="2. الترجمة: يقرأ الريبوسوم ثلاثة أحرف في كل مرة",
         start="الرسالة من إشارة البدء", chain="سلسلة الأحماض الأمينية النامية",
         more="137 أخرى ...", step3="3. يُزال Met الأول؛ وتنطوي السلسلة وتنضم إلى غيرها",
         prot="الهيموغلوبين: سلسلتا ألفا وسلسلتا بيتا، في كل منها هيم واحد فيه حديد",
         usual="الجين المعتاد", sickle="جين فقر الدم المنجلي", dna="DNA", mrna="RNA", aa="البروتين",
         w1="Glu: يحمل شحنة ويفضّل الماء", s1="Val: بلا شحنة ويتجنب الماء",
         w2="يبقى الهيموغلوبين ذائبًا؛", w3="والخلية الحمراء مستديرة مرنة", s2="بلا أكسجين يكوّن الهيموغلوبين",
         s3="أليافًا طويلة؛ فتنحني الخلية وتتصلب",
         xaxis="متوسط الضرر من تغيّر حرف واحد (الأقل أفضل)", yaxis="شفرات عشوائية، في الألف",
         real="الشفرة الحقيقية: 5.19", mean="متوسط الشفرات العشوائية: 9.41", did="{} من 1,000,000 بلغت مبلغها"),
}[LANG]
s = []


def text(x, y, t, size=20, weight="normal", fill=INK, anchor="middle", extra=""):
    if RTL and any("\u0600" <= c <= "\u06ff" for c in str(t)):
        extra += ' direction="rtl"' + (' word-spacing="5"' if LANG == "ur" else "")
        anchor = {"start": "end", "end": "start"}.get(anchor, anchor)
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{t}</text>')


def rect(x, y, w, h, fill, r=4, op=1, stroke="none"):
    s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="2.5"/>')


def line(x1, y1, x2, y2, c="#555", w=3, extra=""):
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>')


def letter(x, y, b, w=30):
    rect(x, y, w, 34, BASE[b], 5)
    text(x + w / 2, y + 25, b, 22, "bold", "#fff")


ARROW = 'marker-end="url(#a)"'


def ladder():
    pairs = "ATGCCAGT"
    for k, b in enumerate(pairs):
        y, c = 74 + k * 52, {"A": "T", "T": "A", "G": "C", "C": "G"}[b]
        big = b in "AG"
        w1, w2 = (120, 84) if big else (84, 120)
        rect(88, y, w1, 34, BASE[b], 5); rect(320 - w2, y, w2, 34, BASE[c], 5)
        text(88 + w1 / 2, y + 25, b, 22, "bold", "#fff"); text(320 - w2 / 2, y + 25, c, 22, "bold", "#fff")
        n = 2 if b in "AT" else 3
        for j in range(n):
            yy = y + 17 + (j - (n - 1) / 2) * 9
            line(88 + w1 + 2, yy, 320 - w2 - 2, yy, "#444", 2.5, 'stroke-dasharray="4 3"')
    rect(70, 58, 16, 432, "#777", 8); rect(322, 58, 16, 432, "#777", 8)
    for x, a, b in ((78, "5′", "3′"), (330, "3′", "5′")):
        text(x, 46, a, 22, "bold"); text(x, 518, b, 22, "bold")
    # the twisted form
    cx, amp, top, turn = 505, 62, 60, 214
    pts = lambda ph: [(cx + amp * math.sin(2 * math.pi * t / 100 * 2 + ph), top + turn * 2 * t / 100) for t in range(101)]
    p, q = pts(0), pts(2.5)
    for k in range(20):
        y = top + turn * (k + .5) / 10
        a = cx + amp * math.sin(2 * math.pi * (k + .5) / 10); b = cx + amp * math.sin(2 * math.pi * (k + .5) / 10 + 2.5)
        line(a, y, (a + b) / 2, y, [BLUE, GREEN, ORANGE][k % 3], 5); line((a + b) / 2, y, b, y, [ORANGE, "#8a5a9e", BLUE][k % 3], 5)
    for z, c in ((p, "#555"), (q, "#999")):
        s.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in z)}" fill="none" stroke="{c}" stroke-width="9" stroke-linecap="round"/>')
    line(590, top, 590, top + turn, "#555", 2); line(582, top, 598, top, "#555", 2); line(582, top + turn, 598, top + turn, "#555", 2)
    text(606, top + turn / 2 + 6, T["turn"], 20, anchor="start")
    for k, (t, c) in enumerate(((T["back"], "#777"), (T["two"], BLUE), (T["three"], GREEN))):
        rect(606, 332 + k * 40, 22, 22, c); text(638, 350 + k * 40, t, 20, anchor="start")
    text(606, 470, T["large"], 20, anchor="start"); text(606, 498, T["small"], 20, anchor="start")
    return "Figure_DNA_Structure.png", 920, 535


def flow():
    k, x0 = 900 / 1608, 50
    ex, ints = ((1, 142), (273, 495), (1346, 1608)), ((143, 272), (496, 1345))
    text(500, 34, T["gene"], 23, "bold", BLUE)
    for a, b in ints:
        rect(x0 + a * k, 62, (b - a) * k, 14, "#bbb", 0)
    for a, b in ex:
        rect(x0 + a * k, 50, (b - a + 1) * k, 38, BLUE)
        text(x0 + (a + b) / 2 * k, 76, T["exon"], 19, "bold", "#fff")
    text(x0 + 920 * k, 100, T["intron"], 19, fill=GREY)
    line(500, 112, 500, 146, extra=ARROW); text(520, 136, T["step1"], 20, anchor="start")
    text(500, 184, T["rna"], 23, "bold", ORANGE)
    x = 500 - 314 * k
    for n in (142, 223, 263):
        rect(x, 198, n * k - 1.5, 34, ORANGE); x += n * k
    line(500, 244, 500, 278, extra=ARROW); text(520, 268, T["step2"], 20, anchor="start")
    m = gene()[START:].replace("T", "U")
    text(500, 314, T["start"], 20, fill=GREY)
    for i in range(10):
        x = 62 + i * 80; c = m[3 * i:3 * i + 3]
        for j, b in enumerate(c):
            rect(x + j * 23, 328, 22, 32, BASE[b], 4); text(x + j * 23 + 11, 352, b, 20, "bold", "#fff")
        line(x + 34, 366, x + 34, 384, "#888", 2)
        if i:
            line(x - 46, 410, x + 34, 410, GREEN, 5)
    for i in range(10):
        x = 62 + i * 80 + 34
        s.append(f'<circle cx="{x}" cy="410" r="25" fill="{GREEN}"/>')
        text(x, 417, NAME[CODE[m[3 * i:3 * i + 3].replace("U", "T")]], 18, "bold", "#fff")
    text(858, 417, T["more"], 20, anchor="start")
    text(500, 462, T["chain"], 20, fill=GREY)
    line(500, 474, 500, 508, extra=ARROW); text(520, 498, T["step3"], 20, anchor="start")
    for x, y, c in ((462, 552, GREEN), (538, 552, "#9ab98d"), (462, 612, "#9ab98d"), (538, 612, GREEN)):
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="44" ry="35" fill="{c}" stroke="#fff" stroke-width="3"/><circle cx="{x}" cy="{y}" r="9" fill="#b22"/>')
    text(500, 678, T["prot"], 20)
    return "Figure_From_Gene_to_Protein.png", 1000, 700


def sickle():
    m = gene()[START:]
    for cx, head, col, mid, l1, l2, l3 in ((250, T["usual"], BLUE, "GAG", T["w1"], T["w2"], T["w3"]), (750, T["sickle"], ORANGE, "GTG", T["s1"], T["s2"], T["s3"])):
        rect(cx - 235, 12, 470, 470, col, 16, .07, col)
        text(cx, 48, head, 26, "bold", col)
        seq = m[15:18] + mid + m[21:24]
        for row, (lab, q) in enumerate(((T["dna"], seq), (T["mrna"], seq.replace("T", "U")))):
            y = 72 + row * 62
            text(cx - 222, y + 24, lab, 20, "bold", anchor="start")
            for i, b in enumerate(q):
                x = cx - 145 + i * 33 + (i // 3) * 18
                letter(x, y, b, 31)
                if i == 4:
                    s.append(f'<rect x="{x - 4}" y="{y - 4}" width="39" height="42" rx="7" fill="none" stroke="#b22" stroke-width="3.5"/>')
        text(cx - 222, 224, T["aa"], 20, "bold", anchor="start")
        line(cx - 97, 218, cx + 137, 218, GREEN, 5)
        for i in range(3):
            x = cx - 145 + i * 117 + 48; a = NAME[CODE[seq[3 * i:3 * i + 3]]]
            s.append(f'<circle cx="{x}" cy="218" r="28" fill="{"#b22" if i == 1 and mid == "GTG" else GREEN}"/>')
            text(x, 225, a, 20, "bold", "#fff")
        text(cx, 284, l1, 20)
        if mid == "GAG":
            s.append(f'<circle cx="{cx}" cy="356" r="46" fill="#c0392b"/><circle cx="{cx}" cy="356" r="21" fill="#a93226"/>')
        else:
            s.append(f'<path d="M{cx - 88} 392 Q{cx} 262 {cx + 88} 392 Q{cx} 334 {cx - 88} 392Z" fill="#c0392b"/>')
        text(cx, 436, l2, 20); text(cx, 463, l3, 20)
    return "Figure_Sickle_Cell_Change.png", 1000, 496


def codetest():
    d = json.loads((HERE / "code_test.json").read_text())
    x = lambda v: 90 + (v - 3) * 66
    y = lambda n: 440 - n / d["total"] * 1000 * 2.7
    for v in range(0, 121, 20):
        line(90, 440 - v * 2.7, 950, 440 - v * 2.7, "#ddd", 1.5); text(80, 446 - v * 2.7, v, 19, fill=GREY, anchor="end")
    for k, n in d["hist"]:
        if 3 <= k / 2 < 16:
            rect(x(k / 2) + 1, y(n), 31, 440 - y(n), "#9bb7d4", 0)
    line(90, 440, 950, 440, "#555", 2)
    for v in range(3, 17):
        text(x(v), 464, v, 19, fill=GREY)
    line(x(d["real"]), 440, x(d["real"]), 190, ORANGE, 4)
    text(x(d["real"]), 150, T["real"], 21, "bold", ORANGE)
    text(x(d["real"]), 176, T["did"].format(d["better"]), 20, fill=ORANGE)
    line(x(9.41), 440, x(9.41), 78, "#444", 2, 'stroke-dasharray="6 5"'); text(x(9.41), 66, T["mean"], 20)
    text(520, 498, T["xaxis"], 21)
    s.append(f'<text transform="translate(28 270) rotate(-90)" font-size="21" text-anchor="middle" fill="{INK}" direction="{"rtl" if RTL else "ltr"}" word-spacing="{5 if LANG == "ur" else 0}">{T["yaxis"]}</text>')
    return "Figure_Test_of_the_Genetic_Code.png", 1000, 515


def shoot(job):
    svg, name, W, H = job
    html = ('<!doctype html><meta charset="utf-8"><style>body{margin:0;background:#fff}text{font-family:' + FONT + '}</style>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><defs><marker id="a" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#555"/></marker></defs>{svg}</svg>')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d) / "figure.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile", "--hide-scrollbars",
                        "--force-device-scale-factor=2", f"--window-size={W},{H}", f"--screenshot={HERE / name}", page.as_uri()],
                       check=True, capture_output=True, timeout=240)
    return name


jobs = []
for f in (ladder, flow, sickle, codetest):
    s.clear()
    name, W, H = f()
    jobs.append(("".join(s), name.replace(".png", SUFFIX + ".png"), W, H))
with ThreadPoolExecutor(4) as pool:
    for n in pool.map(shoot, jobs):
        print("wrote", n)
