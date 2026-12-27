"""Draws the family tree from Adam and Eve through Noah to Homo sapiens
(English, Urdu, Arabic) as PDF and PNG with Microsoft Edge.

Figure_*.png is the version set in the paper: larger text, and no title or notes,
because the paper gives them in its own caption and text.

Usage: python build_noah_family_tree.py [en ur ar] [--figure | --poster]
"""
import pathlib, subprocess, sys, tempfile, time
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
 erectus=(HE, "The first are known from about 2 million years ago (South Africa). On the author's view they were early children of Adam."),
 rot=("Homo Rotto", "The author's own name for a group known only from DNA. Separated about 1.9 million years ago."),
 common=("Common ancestors", "The line of the Neanderthals and Denisovans separated from ours about 550,000 to 765,000 years ago (DNA)."),
 nea=("Neanderthals", "Europe, West and Central Asia; about 400,000 to 40,000 years ago"),
 den=("Denisovans", "Asia; about 200,000 to 40,000 years ago"),
 fore="Noah's forefathers: almost all names unknown",
 noah=("Noah", "About 1.9 to 2 million years ago: the author's inference, with no direct evidence. Another son was drowned (11:42–43)."),
 later=("Later "+HE, "Georgia, China, Java; in Java until about 108,000 to 117,000 years ago"),
 opn="On the author's view all the later branches, and all living people, descend from Noah alone.",
 sons=[("Sam","son of Noah"),("Ham","son of Noah"),("Yafith","son of Noah")],
 four=("Fourth ancestor", "A population known only from DNA; no name is known. It separated about 1.5 million years ago and joined our line again about 300,000 years ago. About 20 per cent of the ancestry of all living people."),
 mix="Both had children with the ancestors of living people",
 sap=(HS, "Oldest known remains: Morocco, about 300,000 years ago"),
 now=("Today: one human family", "Every human being is a child of Adam and Eve. No branch gives any people a higher or a lower rank."),
 key=[("solid","descent, on the proposed order"),("dash","children between branches")],
 notes=["<b>The fourth ancestor</b> is a population, not a person (Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025). It is an inference from the DNA of living people. No fossil has been matched to it, and nothing connects it with Noah by name. It separated long after the proposed date of Noah, so it is drawn as a later branch and not beside the three sons.",
  "<b>In the historical sources</b> no fourth line is established. The drowned son has no known descendants. “Yonton”, a fourth son in some Syriac Christian books, is a legend. Some commentators held that other believers on the Ark also left offspring (17:3; 11:48); most did not.",
  "<b>The author's view:</b> all living people descend from Noah alone (37:77). DNA neither proves nor clearly excludes this. For other views see section 8 of the paper.",
  "The tree rests on faith as well as on fossils and DNA. Most scientists hold that human beings developed gradually and did not begin with a single pair."]),
"ur": dict(name=NAME+"_Urdu", font="'Jameel Noori Nastaleeq'", size=17, lh=1.6, ws=0.14,
 title="آدم و حوا سے نوح اور پھر " + HS + " تک",
 sub="مصنف کی مجوزہ ترتیب، تقریبی تاریخوں کے ساتھ۔ زمانہ اوپر سے نیچے چلتا ہے؛ پیمانے کے مطابق نہیں۔",
 adam=("آدم و حوا", "تقریباً 21 لاکھ سے 23 لاکھ سال پہلے زمین پر اترے (مصنف کا عملی اندازہ، پیمائش سے معلوم تاریخ نہیں)"),
 erectus=(HE, "پہلے افراد تقریباً 20 لاکھ سال پہلے سے معلوم ہیں (جنوبی افریقہ)۔ مصنف کی رائے میں آدم کی ابتدائی اولاد۔"),
 rot=("ہومو روٹو", "یہ نام مصنف کا اپنا ہے؛ گروہ صرف ڈی این اے سے معلوم ہے۔ تقریباً 19 لاکھ سال پہلے الگ ہوا۔"),
 common=("مشترک آبا", "نینڈرتھال اور ڈینیسووا کا سلسلہ ہم سے تقریباً 5 لاکھ 50 ہزار سے 7 لاکھ 65 ہزار سال پہلے الگ ہوا (ڈی این اے)۔"),
 nea=("نینڈرتھال", "یورپ، مغربی اور وسطی ایشیا؛ تقریباً 4 لاکھ سے 40 ہزار سال پہلے تک"),
 den=("ڈینیسووا", "ایشیا؛ تقریباً 2 لاکھ سے 40 ہزار سال پہلے تک"),
 fore="نوح کے آبا و اجداد: تقریباً تمام نام نامعلوم",
 noah=("نوح", "تقریباً 19 لاکھ سے 20 لاکھ سال پہلے: مصنف کا استنباط، کوئی براہِ راست شہادت نہیں۔ ایک اور بیٹا ڈوب گیا (11:42 اور 43)۔"),
 later=("بعد کے "+HE, "جارجیا، چین، جاوا؛ جاوا میں تقریباً 1 لاکھ 8 ہزار سے 1 لاکھ 17 ہزار سال پہلے تک"),
 opn="مصنف کی رائے میں بعد کی تمام شاخیں اور تمام زندہ انسان صرف نوح کی نسل سے ہیں۔",
 sons=[("سام","نوح کے بیٹے"),("حام","نوح کے بیٹے"),("یافث","نوح کے بیٹے")],
 four=("چوتھا جد", "ایک آبادی جو صرف ڈی این اے سے معلوم ہے؛ اس کا کوئی نام معلوم نہیں۔ تقریباً 15 لاکھ سال پہلے الگ ہوئی اور تقریباً 3 لاکھ سال پہلے ہمارے سلسلے سے دوبارہ مل گئی۔ تمام زندہ انسانوں کے نسب کا تقریباً 20 فیصد۔"),
 mix="دونوں کی زندہ انسانوں کے آبا کے ساتھ اولاد ہوئی",
 sap=(HS, "قدیم ترین معلوم باقیات: مراکش، تقریباً 3 لاکھ سال پہلے"),
 now=("آج: ایک انسانی خاندان", "ہر انسان آدم و حوا کی اولاد ہے۔ کوئی شاخ کسی قوم کا درجہ نہ بڑھاتی ہے نہ گھٹاتی ہے۔"),
 key=[("solid","نسب، مجوزہ ترتیب پر"),("dash","شاخوں کے درمیان اولاد")],
 notes=["<b>چوتھا جد</b> ایک آبادی ہے، کوئی فرد نہیں ("+"<span dir='ltr'>Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025</span>"+")۔ یہ زندہ انسانوں کے ڈی این اے سے نکالا گیا نتیجہ ہے۔ کوئی فوسل اس سے منسوب نہیں ہوا، اور کوئی چیز اسے نام لے کر نوح سے نہیں جوڑتی۔ وہ نوح کے مجوزہ زمانے کے بہت بعد الگ ہوئی، اس لیے اسے تین بیٹوں کے ساتھ نہیں بلکہ بعد کی شاخ دکھایا گیا ہے۔",
  "<b>تاریخی مآخذ میں</b> کوئی چوتھا سلسلہ ثابت نہیں۔ ڈوبنے والے بیٹے کی کوئی اولاد معلوم نہیں۔ ”یونطون“، جسے بعض سریانی مسیحی کتابیں چوتھا بیٹا بتاتی ہیں، ایک افسانوی روایت ہے۔ بعض مفسرین کے نزدیک کشتی کے دوسرے ایمان والوں کی نسل بھی چلی (17:3 اور 11:48 کی بنا پر)؛ اکثر کے نزدیک نہیں۔",
  "<b>مصنف کی رائے:</b> تمام زندہ انسان صرف نوح کی نسل سے ہیں (37:77)۔ ڈی این اے نہ اسے ثابت کرتا ہے نہ صاف طور پر خارج۔ دوسری آرا مقالے کی فصل 8 میں ہیں۔",
  "یہ شجرہ فوسلز اور ڈی این اے کے ساتھ ایمان پر بھی قائم ہے۔ اکثر سائنس دانوں کے نزدیک انسان بتدریج وجود میں آئے اور ان کی ابتدا ایک جوڑے سے نہیں ہوئی۔"]),
"ar": dict(name=NAME+"_Arabic", font="'Amiri'", size=16, lh=1.4,
 title="من آدم وحواء إلى نوح ثم إلى " + HS,
 sub="الترتيب الذي يقترحه المؤلف، مع تواريخ تقريبية. يجري الزمن من أعلى إلى أسفل؛ وليست الشجرة مرسومة بمقياس.",
 adam=("آدم وحواء", "هبطا إلى الأرض قبل نحو 2.1 إلى 2.3 مليون سنة (فترة تقديرية وضعها المؤلف، لا تاريخ مَقيس)"),
 erectus=(HE, "أوائلهم معروفون من نحو مليوني سنة مضت (جنوب إفريقيا). وهم في رأي المؤلف من أوائل أبناء آدم."),
 rot=("هومو روتو", "اسم وضعه المؤلف لجماعة لا تُعرف إلا من الحمض النووي. انفصلت قبل نحو 1.9 مليون سنة."),
 common=("الأسلاف المشتركون", "انفصل خط النياندرتال والدينيسوفيين عن خطنا قبل نحو 550 ألفًا إلى 765 ألف سنة (الحمض النووي)."),
 nea=("النياندرتال", "أوروبا وغرب آسيا ووسطها؛ من نحو 400 ألف إلى 40 ألف سنة مضت"),
 den=("الدينيسوفيون", "آسيا؛ من نحو 200 ألف إلى 40 ألف سنة مضت"),
 fore="آباء نوح: أسماء جميعهم تقريبًا مجهولة",
 noah=("نوح", "قبل نحو 1.9 إلى مليوني سنة: استنتاج المؤلف، بلا دليل مباشر. وغرق ابن آخر له (11:42 و43)."),
 later=("المتأخرون من "+HE, "جورجيا والصين وجاوة؛ وفي جاوة إلى ما قبل نحو 108 آلاف إلى 117 ألف سنة"),
 opn="في رأي المؤلف الفروع اللاحقة كلها، وجميع الأحياء، من ذرية نوح وحده.",
 sons=[("سام","ابن نوح"),("حام","ابن نوح"),("يافث","ابن نوح")],
 four=("السلف الرابع", "جماعة لا تُعرف إلا من الحمض النووي، ولا يُعرف لها اسم. انفصلت قبل نحو 1.5 مليون سنة ثم اجتمعت بخطنا قبل نحو 300 ألف سنة. ومنها نحو 20 في المائة من نسب جميع الأحياء."),
 mix="أنجب كلاهما مع أسلاف البشر الأحياء",
 sap=(HS, "أقدم بقايا معروفة: المغرب، قبل نحو 300 ألف سنة"),
 now=("اليوم: عائلة بشرية واحدة", "كل إنسان من أبناء آدم وحواء. وليس في أي فرع ما يرفع قومًا أو يضع آخرين."),
 key=[("solid","النسب، على الترتيب المقترح"),("dash","إنجاب بين الفروع")],
 notes=["<b>السلف الرابع</b> جماعة لا شخص بعينه (<span dir='ltr'>Cousins, Scally and Durbin, <i>Nature Genetics</i>, 2025</span>). وهو استنتاج من الحمض النووي للأحياء. ولم تُنسب إليه أحفورة، ولا شيء يربطه بنوح باسمه. وقد انفصل بعد الزمن المقترح لنوح بكثير، فرُسم فرعًا لاحقًا لا إلى جانب الأبناء الثلاثة.",
  "<b>وفي المصادر التاريخية</b> لا يثبت خط رابع. فالابن الذي غرق لا تُعرف له ذرية. و«يونطون»، وهو ابن رابع في بعض الكتب المسيحية السريانية، رواية أسطورية. ورأى بعض المفسرين أن لغير أهل نوح من مؤمني الفلك نسلًا أيضًا (استدلالًا بالآيتين 17:3 و11:48)، وخالفهم الأكثر.",
  "<b>رأي المؤلف:</b> جميع الأحياء من ذرية نوح وحده (37:77). ولا يثبت الحمض النووي ذلك ولا ينفيه نفيًا واضحًا. وللآراء الأخرى انظر الفصل 8 من البحث.",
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
    line("solid", (530, 205), (530, 235)); line("solid", (530, 320), (530, 385))
    line("solid", (530, 495), (530, 520)); line("solid", (402, 540), (402, 520), (658, 520), (658, 540)); line("solid", (530, 520), (530, 540))
    line("solid", (402, 615), (402, 635), (658, 635), (658, 615)); line("solid", (530, 615), (530, 665))
    line("solid", (137, 690), (137, 665), (922, 665), (922, 690))         # the four later branches
    line("solid", (365, 665), (365, 690)); line("solid", (640, 665), (640, 690))
    line("solid", (560, 810), (560, 865), (412, 865), (412, 905))         # line of the Neanderthals and Denisovans
    line("solid", (312, 930), (312, 905), (512, 905), (512, 930))
    line("dash", (365, 840), (365, 885), (412, 885))                      # Homo Rotto mixed with their ancestors
    line("solid", (727, 810), (727, 1130)); line("dash", (922, 940), (922, 1130))
    line("dash", (312, 1060), (312, 1172), (425, 1172)); line("dash", (512, 1060), (512, 1085), (312, 1085))
    line("solid", (727, 1215), (727, 1245))
    box(285, 114, 490, 91, t["adam"], "b root"); box(245, 235, 570, 85, t["erectus"])
    box(546, 334, 400, 38, t["fore"], "k")
    box(323, 385, 414, 110, t["noah"], "b n"); box(752, 385, 283, 130, t["opn"], "k")
    for i, s in enumerate(t["sons"]): box(343 + 128 * i, 540, 118, 75, s, "b n")
    box(30, 690, 215, 150, t["later"], "b", "padding:4px 6px"); box(260, 690, 210, 150, t["rot"], "b", "border-style:dashed;padding:4px 6px")
    box(485, 690, 315, 120, t["common"], "b", "padding:4px 6px")
    box(815, 690, 215, 250, t["four"], "b four", "padding:4px 7px")
    box(220, 930, 185, 130, t["nea"], "b", "padding:4px 5px"); box(420, 930, 185, 130, t["den"], "b", "padding:4px 5px")
    box(30, 1085, 268, 80, t["mix"], "t", "color:#a3460f")
    box(425, 1130, 605, 85, t["sap"], "b mod")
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

    def edge(flag, out, *more):
        """Runs Edge until its output is complete, then stops it: Edge often stays open afterwards."""
        out.unlink(missing_ok=True)
        dump = flag == "--dump-dom"
        with open(out if dump else tmp / "log.txt", "wb") as f:
            p = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--disable-extensions", "--disable-sync",
                                  "--no-proxy-server", "--disable-background-networking", "--disable-component-update",   # much quicker start
                                  f"--user-data-dir={tmp / ('profile' + out.suffix)}", "--virtual-time-budget=4000",
                                  flag if dump else f"{flag}={out}", *more, src.as_uri()], stdout=f, stderr=subprocess.DEVNULL)
            end, last = {".html": b"</html>", ".pdf": b"%%EOF", ".png": b"IEND\xaeB`\x82"}[out.suffix], time.time() + 60

            def done():
                try:
                    return out.exists() and out.read_bytes().rstrip().endswith(end)
                except PermissionError:          # Edge is still writing it
                    return False
            while time.time() < last and not done():
                time.sleep(0.2)
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
            p.wait()
        if not done():
            raise RuntimeError(f"Edge did not finish {out.name}")

    dump = tmp / "dom.html"
    edge("--dump-dom", dump)
    dom = dump.read_text(encoding="utf-8", errors="replace")
    if not fig:
        edge("--print-to-pdf", HERE / (name + ".pdf"), "--no-pdf-header-footer")
    edge("--screenshot", HERE / (name + ".png"), f"--window-size={W},{FIG_H if fig else H}", "--force-device-scale-factor=2", "--hide-scrollbars")
    return name, dom.split('data-over="')[1].split('"')[0] if 'data-over="' in dom else "not checked"


if __name__ == "__main__":
    args = sys.argv[1:]
    kinds = [True] if "--figure" in args else [False] if "--poster" in args else [False, True]
    langs = [a for a in args if a not in ("--figure", "--poster")] or list(T)
    with ThreadPoolExecutor(2) as pool:
        for name, over in pool.map(make, [(k, f) for f in kinds for k in langs]):
            print(name, "| text that does not fit its box:", over)
