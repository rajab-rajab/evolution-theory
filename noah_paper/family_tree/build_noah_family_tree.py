"""Draws the family tree from Adam and Eve through Noah to Homo sapiens
(English, Urdu, Arabic) as PDF and PNG with Microsoft Edge.

Figure_*.png is the version set in the paper: larger text, and no title or notes,
because the paper gives them in its own caption and text.

Usage: python build_noah_family_tree.py [en ur ar] [--figure]
"""
import pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1060, 1650
TOP, STRETCH, FIG_FONT, FIG_H = 112, 1.13, 1.17, 1440   # figure version
NAME = "Family_Tree_Adam_to_Noah_to_Homo_sapiens"
I = lambda s: f"<i dir='ltr'>{s}</i>"
HE, HS = I("Homo erectus"), I("Homo sapiens")

T = {
"en": dict(name=NAME, font="'Times New Roman'", size=16, lh=1.25,
 title="From Adam and Eve through Noah to " + HS,
 sub="The order proposed by the author, with approximate dates. Time runs downwards; not drawn to scale.",
 adam=("Adam and Eve", "Came down to the earth about 2.1 to 2.3 million years ago (the author's working window, not a measured date)"),
 erectus=(HE, "From about 2 million years ago; Africa, Georgia, China, Java. On the author's view the later branches came from it. Some lived on in Java until about 108,000 to 117,000 years ago."),
 rot=("Homo Rotto", "The author's own name for a group known only from DNA. Separated about 1.9 million years ago."),
 common=("Common ancestors of the later branches", "The line of the Neanderthals and Denisovans separated from ours about 550,000 to 765,000 years ago (DNA)."),
 nea=("Neanderthals", "Europe, West and Central Asia; about 400,000 to 40,000 years ago"),
 den=("Denisovans", "Asia; about 200,000 to 40,000 years ago"),
 fore="Noah's forefathers: almost all names unknown",
 noah=("Noah", "About 300,000 to 400,000 years ago: the author's inference, with no direct evidence. Another son was drowned (11:42–43)."),
 sons=[("Sam","son of Noah"),("Ham","son of Noah"),("Yafith","son of Noah")],
 four=("Fourth ancestor", "A population known only from DNA; no name is known. It separated about 1.5 million years ago and joined our line again about 300,000 years ago. About 20 per cent of the ancestry of all living people."),
 mix="Both had children with the ancestors of living people",
 sap=(HS, "Oldest known remains: Morocco, about 300,000 years ago"),
 now=("Today: one human family", "Every human being is a child of Adam and Eve. No branch gives any people a higher or a lower rank."),
 key=[("solid","descent, on the author's view"),("dash","children between branches")],
 notes=["<b>The fourth ancestor</b> is a population, not a person (Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025). It is an inference from the DNA of living people. No fossil has been matched to it, and nothing connects it with Noah by name. That it came from "+HE+" is the author's view.",
  "<b>In the historical sources</b> no fourth line is established. The drowned son has no known descendants. “Yonton”, a fourth son in some Syriac Christian books, is a legend. Some commentators held that other believers on the Ark also left offspring (17:3; 11:48); most did not.",
  "<b>Left open:</b> whether all living people descend from Noah, and whether from him alone. See section 8 of the paper.",
  "The tree rests on faith as well as on fossils and DNA. Most scientists hold that human beings developed gradually and did not begin with a single pair."]),
"ur": dict(name=NAME+"_Urdu", font="'Jameel Noori Nastaleeq'", size=17, lh=1.6, ws=0.14,
 title="آدم و حوا سے نوح اور پھر " + HS + " تک",
 sub="مصنف کی مجوزہ ترتیب، تقریبی تاریخوں کے ساتھ۔ زمانہ اوپر سے نیچے چلتا ہے؛ پیمانے کے مطابق نہیں۔",
 adam=("آدم و حوا", "تقریباً 21 لاکھ سے 23 لاکھ سال پہلے زمین پر اترے (مصنف کا عملی اندازہ، پیمائش سے معلوم تاریخ نہیں)"),
 erectus=(HE, "تقریباً 20 لاکھ سال پہلے سے؛ افریقہ، جارجیا، چین، جاوا۔ مصنف کی رائے میں بعد کی شاخیں اسی سے نکلیں۔ کچھ لوگ جاوا میں تقریباً 1 لاکھ 8 ہزار سے 1 لاکھ 17 ہزار سال پہلے تک باقی رہے۔"),
 rot=("ہومو روٹو", "یہ نام مصنف کا اپنا ہے؛ گروہ صرف ڈی این اے سے معلوم ہے۔ تقریباً 19 لاکھ سال پہلے الگ ہوا۔"),
 common=("بعد کی شاخوں کے مشترک آبا", "نینڈرتھال اور ڈینیسووا کا سلسلہ ہمارے سلسلے سے تقریباً 5 لاکھ 50 ہزار سے 7 لاکھ 65 ہزار سال پہلے الگ ہوا (ڈی این اے)۔"),
 nea=("نینڈرتھال", "یورپ، مغربی اور وسطی ایشیا؛ تقریباً 4 لاکھ سے 40 ہزار سال پہلے تک"),
 den=("ڈینیسووا", "ایشیا؛ تقریباً 2 لاکھ سے 40 ہزار سال پہلے تک"),
 fore="نوح کے آبا و اجداد: تقریباً تمام نام نامعلوم",
 noah=("نوح", "تقریباً 3 لاکھ سے 4 لاکھ سال پہلے: مصنف کا استنباط، کوئی براہِ راست شہادت نہیں۔ ایک اور بیٹا ڈوب گیا (11:42 اور 43)۔"),
 sons=[("سام","نوح کے بیٹے"),("حام","نوح کے بیٹے"),("یافث","نوح کے بیٹے")],
 four=("چوتھا جد", "ایک آبادی جو صرف ڈی این اے سے معلوم ہے؛ اس کا کوئی نام معلوم نہیں۔ تقریباً 15 لاکھ سال پہلے الگ ہوئی اور تقریباً 3 لاکھ سال پہلے ہمارے سلسلے سے دوبارہ مل گئی۔ تمام زندہ انسانوں کے نسب کا تقریباً 20 فیصد۔"),
 mix="دونوں کی زندہ انسانوں کے آبا کے ساتھ اولاد ہوئی",
 sap=(HS, "قدیم ترین معلوم باقیات: مراکش، تقریباً 3 لاکھ سال پہلے"),
 now=("آج: ایک انسانی خاندان", "ہر انسان آدم و حوا کی اولاد ہے۔ کوئی شاخ کسی قوم کا درجہ نہ بڑھاتی ہے نہ گھٹاتی ہے۔"),
 key=[("solid","نسب، مصنف کی رائے میں"),("dash","شاخوں کے درمیان اولاد")],
 notes=["<b>چوتھا جد</b> ایک آبادی ہے، کوئی فرد نہیں ("+"<span dir='ltr'>Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025</span>"+")۔ یہ زندہ انسانوں کے ڈی این اے سے نکالا گیا نتیجہ ہے۔ کوئی فوسل اس سے منسوب نہیں ہوا، اور کوئی چیز اسے نام لے کر نوح سے نہیں جوڑتی۔ اس کا "+HE+" سے نکلنا مصنف کی رائے ہے۔",
  "<b>تاریخی مآخذ میں</b> کوئی چوتھا سلسلہ ثابت نہیں۔ ڈوبنے والے بیٹے کی کوئی اولاد معلوم نہیں۔ ”یونطون“، جسے بعض سریانی مسیحی کتابیں چوتھا بیٹا بتاتی ہیں، ایک افسانوی روایت ہے۔ بعض مفسرین کے نزدیک کشتی کے دوسرے ایمان والوں کی نسل بھی چلی (17:3 اور 11:48 کی بنا پر)؛ اکثر کے نزدیک نہیں۔",
  "<b>کھلا سوال:</b> کیا تمام زندہ انسان نوح کی نسل سے ہیں، اور کیا صرف انہی کی نسل سے؟ دیکھیے مقالے کی فصل 8۔",
  "یہ شجرہ فوسلز اور ڈی این اے کے ساتھ ایمان پر بھی قائم ہے۔ اکثر سائنس دانوں کے نزدیک انسان بتدریج وجود میں آئے اور ان کی ابتدا ایک جوڑے سے نہیں ہوئی۔"]),
"ar": dict(name=NAME+"_Arabic", font="'Amiri'", size=16, lh=1.4,
 title="من آدم وحواء إلى نوح ثم إلى " + HS,
 sub="الترتيب الذي يقترحه المؤلف، مع تواريخ تقريبية. يجري الزمن من أعلى إلى أسفل؛ وليست الشجرة مرسومة بمقياس.",
 adam=("آدم وحواء", "هبطا إلى الأرض قبل نحو 2.1 إلى 2.3 مليون سنة (فترة تقديرية وضعها المؤلف، لا تاريخ مَقيس)"),
 erectus=(HE, "منذ نحو مليوني سنة؛ إفريقيا وجورجيا والصين وجاوة. ومنه خرجت الفروع اللاحقة على رأي المؤلف. وبقي بعضه في جاوة إلى ما قبل نحو 108 آلاف إلى 117 ألف سنة."),
 rot=("هومو روتو", "اسم وضعه المؤلف لجماعة لا تُعرف إلا من الحمض النووي. انفصلت قبل نحو 1.9 مليون سنة."),
 common=("الأسلاف المشتركون للفروع اللاحقة", "انفصل خط النياندرتال والدينيسوفيين عن خطنا قبل نحو 550 ألفًا إلى 765 ألف سنة (الحمض النووي)."),
 nea=("النياندرتال", "أوروبا وغرب آسيا ووسطها؛ من نحو 400 ألف إلى 40 ألف سنة مضت"),
 den=("الدينيسوفيون", "آسيا؛ من نحو 200 ألف إلى 40 ألف سنة مضت"),
 fore="آباء نوح: أسماء جميعهم تقريبًا مجهولة",
 noah=("نوح", "قبل نحو 300 ألف إلى 400 ألف سنة: استنتاج المؤلف، بلا دليل مباشر. وغرق ابن آخر له (11:42 و43)."),
 sons=[("سام","ابن نوح"),("حام","ابن نوح"),("يافث","ابن نوح")],
 four=("السلف الرابع", "جماعة لا تُعرف إلا من الحمض النووي، ولا يُعرف لها اسم. انفصلت قبل نحو 1.5 مليون سنة ثم اجتمعت بخطنا قبل نحو 300 ألف سنة. ومنها نحو 20 في المائة من نسب جميع الأحياء."),
 mix="أنجب كلاهما مع أسلاف البشر الأحياء",
 sap=(HS, "أقدم بقايا معروفة: المغرب، قبل نحو 300 ألف سنة"),
 now=("اليوم: عائلة بشرية واحدة", "كل إنسان من أبناء آدم وحواء. وليس في أي فرع ما يرفع قومًا أو يضع آخرين."),
 key=[("solid","النسب، على رأي المؤلف"),("dash","إنجاب بين الفروع")],
 notes=["<b>السلف الرابع</b> جماعة لا شخص بعينه (<span dir='ltr'>Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025</span>). وهو استنتاج من الحمض النووي للأحياء. ولم تُنسب إليه أحفورة، ولا شيء يربطه بنوح باسمه. وخروجه من "+HE+" رأي المؤلف.",
  "<b>وفي المصادر التاريخية</b> لا يثبت خط رابع. فالابن الذي غرق لا تُعرف له ذرية. و«يونطون»، وهو ابن رابع في بعض الكتب المسيحية السريانية، رواية أسطورية. ورأى بعض المفسرين أن لغير أهل نوح من مؤمني الفلك نسلًا أيضًا (استدلالًا بالآيتين 17:3 و11:48)، وخالفهم الأكثر.",
  "<b>مسألة مفتوحة:</b> هل جميع الأحياء من ذرية نوح، وهل هم من ذريته وحده؟ انظر الفصل 8 من البحث.",
  "تقوم هذه الشجرة على الإيمان كما تقوم على الأحافير والحمض النووي. ويرى أكثر العلماء أن البشر نشؤوا تدريجيًا، ولم يبدؤوا بزوج واحد."]),
}

CSS = lambda H: f"""@page{{size:{W}px {H}px;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0;background:#fff;-webkit-print-color-adjust:exact}}
#p{{position:relative;width:{W}px;height:{H}px;overflow:hidden;color:#1f2933}}
#p>div{{position:absolute}}svg{{position:absolute;left:0;top:0}}
.b{{border:1.5px solid #7b8794;border-radius:8px;background:#f7f9fb;text-align:center;padding:4px 9px;display:flex;flex-direction:column;justify-content:center}}
.b>b,.t>b{{display:block;font-size:1.16em}}.t{{text-align:center}}.k{{text-align:start}}
.root{{background:#1f4e79;color:#fff;border-color:#1f4e79}}
.mod{{background:#dcebf7;border-color:#2e75b6}}.n{{background:#fbf6e9;border-color:#b08d3c}}
.four{{background:#fdf1ea;border:2px dashed #c05621}}"""


def page(k, fig=False):
    t, rtl = T[k], k != "en"
    top, sy, height = (TOP, STRETCH, FIG_H) if fig else (0, 1, H)
    Y = lambda y: round((y - top) * sy, 1)
    out, svg = [], []
    X = lambda x, w=0: W - x - w if rtl else x              # mirror for right-to-left

    def box(x, y, w, h, text, cls="b", style=""):
        body = f"<b>{text[0]}</b><span>{text[1]}</span>" if isinstance(text, tuple) else f"<span>{text}</span>"
        out.append(f"<div class='{cls}' style='left:{X(x, w)}px;top:{Y(y)}px;width:{w}px;height:{h * sy:.1f}px;{style}'>{body}</div>")

    def line(kind, *pts):
        d = " ".join(f"{X(x)},{Y(y)}" for x, y in pts)
        c, extra = {"solid": ("#1f4e79", ""), "dash": ("#c05621", "stroke-dasharray='8 5'")}[kind]
        svg.append(f"<polyline points='{d}' fill='none' stroke='{c}' stroke-width='2.4' {extra}/>")

    if not fig: box(30, 16, 1000, 52, t["title"], "t", "font-size:1.75em;font-weight:bold;color:#1f4e79;line-height:1.4")
    if not fig: box(30, 74, 1000, 34, t["sub"], "t")
    line("solid", (530, 205), (530, 235))
    line("solid", (215, 285), (155, 285), (155, 375))                     # Homo Rotto
    line("solid", (590, 335), (590, 375))
    line("solid", (845, 285), (922, 285), (922, 775))                     # fourth ancestor
    line("solid", (590, 480), (590, 510)); line("solid", (300, 510), (612, 510))
    line("solid", (300, 510), (300, 585)); line("solid", (122, 610), (122, 585), (317, 585), (317, 610))
    line("dash", (155, 525), (155, 555), (300, 555))                      # Homo Rotto mixed with their ancestors
    line("solid", (612, 510), (612, 775)); line("solid", (612, 895), (612, 935))
    line("solid", (484, 935), (484, 915), (740, 915), (740, 935))
    line("solid", (484, 1035), (484, 1070), (740, 1070), (740, 1035)); line("solid", (612, 1035), (612, 1110))
    line("dash", (922, 1035), (922, 1110))
    line("dash", (122, 740), (122, 1157), (425, 1157)); line("dash", (317, 740), (317, 765), (122, 765))
    line("solid", (727, 1205), (727, 1245))
    box(285, 114, 490, 91, t["adam"], "b root"); box(215, 235, 630, 100, t["erectus"])
    box(30, 375, 250, 150, t["rot"], "b", "border-style:dashed"); box(310, 375, 560, 105, t["common"])
    box(30, 610, 185, 130, t["nea"], "b", "padding:4px 5px"); box(225, 610, 185, 130, t["den"], "b", "padding:4px 5px")
    box(626, 610, 280, 60, t["fore"], "k")
    box(425, 775, 374, 120, t["noah"], "b n")
    for i, s in enumerate(t["sons"]): box(425 + 128 * i, 935, 118, 100, s, "b n")
    box(815, 775, 215, 260, t["four"], "b four", "padding:4px 7px")
    box(134, 1075, 280, 66, t["mix"], "t", "color:#a3460f")
    box(425, 1110, 605, 95, t["sap"], "b mod")
    box(30, 1245, 1000, 85, t["now"], "b root")
    for i, (kind, text) in enumerate(t["key"]):
        x = 150 + i * 420
        line(kind, (x, 1363), (x + 48, 1363)); box(x + 58, 1346, 320, 36, text, "k")
    y = 1392
    for n, h in zip([] if fig else t["notes"], (56, 56, 34, 50)):
        box(40, y, 980, h, n, "k"); y += h + 4
    fs = f"font-family:{t['font']},'Times New Roman',serif;font-size:{t['size'] * (FIG_FONT if fig else 1):.2f}px;line-height:{t['lh']};word-spacing:{t.get('ws', 0)}em"
    check = ("<script>document.fonts.ready.then(()=>{let o=[];document.querySelectorAll('#p>div').forEach(d=>{"
             "if(d.scrollHeight>d.clientHeight+2||d.scrollWidth>d.clientWidth+2)o.push(d.innerText.slice(0,25)+' '+d.scrollHeight+'>'+d.clientHeight)});"
             "document.body.dataset.over=o.join(' ; ')||'none'})</script>")
    title = t["title"].replace(HS, "Homo sapiens")
    return (f"<!DOCTYPE html><html lang='{k}' dir='{'rtl' if rtl else 'ltr'}'><head><meta charset='utf-8'><title>{title}</title>"
            f"<style>{CSS(height)}</style></head><body><div id='p' style=\"{fs}\"><svg width='{W}' height='{height}'>{''.join(svg)}</svg>{''.join(out)}</div>{check}</body></html>")


def make(job):
    k, fig = job
    name = ("Figure_" if fig else "") + T[k]["name"]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="noahtree_" + k))
    src = tmp / "tree.html"
    src.write_text(page(k, fig), encoding="utf-8")

    def edge(*a):
        return subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={tmp / 'profile'}",
                               "--virtual-time-budget=4000", *a, src.as_uri()], capture_output=True, timeout=90).stdout.decode("utf-8", "replace")
    dom = edge("--dump-dom")
    if not fig:
        edge(f"--print-to-pdf={HERE / (name + '.pdf')}", "--no-pdf-header-footer")
    edge(f"--screenshot={HERE / (name + '.png')}", f"--window-size={W},{FIG_H if fig else H}", "--force-device-scale-factor=2", "--hide-scrollbars")
    return name, dom.split('data-over="')[1].split('"')[0] if 'data-over="' in dom else "not checked"


if __name__ == "__main__":
    args = sys.argv[1:]
    kinds = [True] if "--figure" in args else [False, True]
    langs = [a for a in args if a != "--figure"] or list(T)
    with ThreadPoolExecutor(3) as pool:
        for name, over in pool.map(make, [(k, f) for f in kinds for k in langs]):
            print(name, "| text that does not fit its box:", over)
