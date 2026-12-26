"""Draws the summary family tree (English, Urdu, Arabic) as PDF and PNG with Microsoft Edge.

Figure_*.png is the version set in the paper: larger text, and no title or notes,
because the paper gives them in its own caption and text.

Usage: python build_family_tree.py [en ur ar] [--figure]
"""
import os, pathlib, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1060, 1500
STRETCH, FIG_FONT, FIG_H = 1.2, 1.2, 1386
HE = "<i dir='ltr'>Homo erectus</i>"

T = {
"en": dict(name="Family_Tree_Adam_and_Eve_to_2026", font="'Times New Roman'", size=16, lh=1.25,
 title="From Adam and Eve to 2026: A Summary Family Tree",
 sub="Branches and approximate dates on the author's view. The names of almost all the people in between are unknown.",
 adam=("Adam and Eve", "Created in Paradise; came down to the earth about 2.1 to 2.3 million years ago (the author's working window, not a measured date)"),
 early=("Their early children", "They spread over the earth. Names and numbers unknown."),
 erectus=(HE, "Appeared about 2 million years ago; Africa, Georgia, China, Java. The later branches came from it. One group lived on in Java until about 108,000 to 117,000 years ago."),
 common=("Common ancestors of the later branches", "The lines of the Neanderthals and of modern human beings separated about 550,000 to 765,000 years ago (DNA), or about 1.38 million years ago (one study of skulls)."),
 rot=("Homo Rotto", "The author's own name for a group unnamed before. Known only from DNA; separated about 1.9 million years ago. Probably of Adam's family."),
 den=("Denisovans", "Asia; about 200,000 to 40,000 years ago"),
 nea=("Neanderthals", "Europe, West and Central Asia; about 400,000 to 40,000 years ago"),
 mod=("Modern human beings", "Oldest known remains: Morocco, about 300,000 years ago"),
 mix="Both had children with the ancestors of living people",
 reg="Modern human beings by region, with the oldest finds named in the paper",
 regions=[("Africa","about 300,000 years"),("Western Asia","177,000 to 194,000 years"),("Australia","50,000 to 65,000 years"),("Europe","about 54,000 years"),("North America","21,000 to 23,000 years")],
 now=("2026: one human family, about 8.3 billion people", "About 84,000 to 92,000 generations after Adam and Eve, at 25 years to a generation"),
 lane="Names from revelation and tradition",
 lanesub="Order only. No dates are known, and the gaps are unknown.",
 names=[("Cain and Abel","Quran: “the two sons of Adam”; the names are from the Bible and tradition"),("Seth","Bible and tradition"),("Idris","Named in the Quran; his place before Noah is from tradition"),("Noah","Quran, hadith and Bible"),("Abraham","Quran, hadith and Bible")],
 gap="generations unknown", lane_end="Where these people stand beside the dated branches is not known.",
 key=[("solid","descent, on the author's view"),("dash","children between branches"),("dot","order of names, without dates")],
 notes=["This tree shows the author's view, which rests on faith as well as on fossils. Most scientists hold that human beings developed gradually from earlier beings and did not begin with a single pair.",
  "<i>Australopithecus</i> and <i>Homo habilis</i> are not in the tree: the author counts them as creatures of the earth. The place of <i>Homo rudolfensis</i>, <i>Homo naledi</i>, <i>Homo floresiensis</i> and <i>Homo luzonensis</i> is left open.",
  "Not drawn to scale. The regions are not separate races: all living people are one species, and their lines have mixed. Sources: sections 6.1, 7.1, 11.2, 11.3, 15.5, 15.7 and 15.8 of the paper."]),
"ur": dict(name="Family_Tree_Adam_and_Eve_to_2026_Urdu", font="'Jameel Noori Nastaleeq'", size=17, lh=1.6, ws=0.14,
 title="آدم و حوا سے 2026 تک: خلاصہ شجرۂ نسب",
 sub="مصنف کی رائے کے مطابق شاخیں اور تقریبی تاریخیں۔ درمیان کے تقریباً تمام لوگوں کے نام نامعلوم ہیں۔",
 adam=("آدم و حوا", "جنت میں پیدا کیے گئے؛ تقریباً 21 لاکھ سے 23 لاکھ سال پہلے زمین پر اترے (مصنف کا عملی اندازہ، پیمائش سے معلوم تاریخ نہیں)"),
 early=("ان کی ابتدائی اولاد", "زمین پر پھیل گئی۔ نام اور تعداد نامعلوم۔"),
 erectus=(HE, "تقریباً 20 لاکھ سال پہلے ظاہر ہوا؛ افریقہ، جارجیا، چین، جاوا۔ بعد کی شاخیں اسی سے نکلیں۔ ایک گروہ جاوا میں تقریباً 1 لاکھ 8 ہزار سے 1 لاکھ 17 ہزار سال پہلے تک باقی رہا۔"),
 common=("بعد کی شاخوں کے مشترک آبا", "نینڈرتھال اور جدید انسانوں کے سلسلے تقریباً 5 لاکھ 50 ہزار سے 7 لاکھ 65 ہزار سال پہلے (ڈی این اے)، یا تقریباً 13 لاکھ 80 ہزار سال پہلے (کھوپڑیوں کی ایک تحقیق) الگ ہوئے۔"),
 rot=("ہومو روٹو", "پہلے بے نام گروہ؛ یہ نام مصنف کا اپنا ہے۔ صرف ڈی این اے سے معلوم؛ تقریباً 19 لاکھ سال پہلے الگ ہوا۔ غالباً آدم کے خاندان سے۔"),
 den=("ڈینیسووا", "ایشیا؛ تقریباً 2 لاکھ سے 40 ہزار سال پہلے تک"),
 nea=("نینڈرتھال", "یورپ، مغربی اور وسطی ایشیا؛ تقریباً 4 لاکھ سے 40 ہزار سال پہلے تک"),
 mod=("جدید انسان", "قدیم ترین معلوم باقیات: مراکش، تقریباً 3 لاکھ سال پہلے"),
 mix="دونوں کی زندہ انسانوں کے آبا کے ساتھ اولاد ہوئی",
 reg="جدید انسان خطوں کے لحاظ سے، مقالے میں مذکور قدیم ترین دریافتوں کے ساتھ",
 regions=[("افریقہ","تقریباً 3 لاکھ سال"),("مغربی ایشیا","1 لاکھ 77 ہزار سے 1 لاکھ 94 ہزار سال"),("آسٹریلیا","50 ہزار سے 65 ہزار سال"),("یورپ","تقریباً 54 ہزار سال"),("شمالی امریکہ","21 ہزار سے 23 ہزار سال")],
 now=("2026: ایک انسانی خاندان، تقریباً 8.3 ارب افراد", "آدم و حوا کے تقریباً 84,000 سے 92,000 نسلیں بعد، ایک نسل کو 25 سال شمار کرتے ہوئے"),
 lane="وحی اور روایت سے معلوم نام",
 lanesub="صرف ترتیب۔ تاریخیں معلوم نہیں، اور درمیانی فاصلے نامعلوم ہیں۔",
 names=[("قابیل اور ہابیل","قرآن: ”آدم کے دو بیٹے“؛ نام بائبل اور روایت سے ہیں"),("شیث","بائبل اور روایت"),("ادریس","قرآن میں نام مذکور؛ نوح سے پہلے ہونا روایت سے ہے"),("نوح","قرآن، حدیث اور بائبل"),("ابراہیم","قرآن، حدیث اور بائبل")],
 gap="نسلیں نامعلوم", lane_end="یہ معلوم نہیں کہ یہ شخصیات تاریخ والی شاخوں کے مقابل کہاں آتی ہیں۔",
 key=[("solid","نسب، مصنف کی رائے میں"),("dash","شاخوں کے درمیان اولاد"),("dot","ناموں کی ترتیب، بغیر تاریخ")],
 notes=["یہ شجرہ مصنف کی رائے دکھاتا ہے، جو فوسلز کے ساتھ ایمان پر بھی قائم ہے۔ اکثر سائنس دانوں کے نزدیک انسان پہلے کی مخلوقات سے بتدریج وجود میں آئے اور ان کی ابتدا ایک جوڑے سے نہیں ہوئی۔",
  "<i dir='ltr'>Australopithecus</i> اور <i dir='ltr'>Homo habilis</i> شجرے میں شامل نہیں: مصنف انہیں زمین کی مخلوقات شمار کرتے ہیں۔ <i dir='ltr'>Homo rudolfensis</i>، <i dir='ltr'>Homo naledi</i>، <i dir='ltr'>Homo floresiensis</i> اور <i dir='ltr'>Homo luzonensis</i> کا مقام کھلا چھوڑا گیا ہے۔",
  "پیمانے کے مطابق نہیں۔ خطے الگ الگ نسلیں نہیں: تمام زندہ انسان ایک نوع ہیں اور ان کے سلسلے آپس میں ملے ہوئے ہیں۔ مآخذ: مقالے کی فصل 6.1، 7.1، 11.2، 11.3، 15.5، 15.7 اور 15.8۔"]),
"ar": dict(name="Family_Tree_Adam_and_Eve_to_2026_Arabic", font="'Amiri'", size=16, lh=1.45,
 title="من آدم وحواء إلى سنة 2026: شجرة نسب موجزة",
 sub="الفروع والتواريخ التقريبية على رأي المؤلف. وأسماء جميع من بينهما تقريبًا مجهولة.",
 adam=("آدم وحواء", "خُلقا في الجنة، وهبطا إلى الأرض قبل نحو 2.1 إلى 2.3 مليون سنة (فترة تقديرية وضعها المؤلف، لا تاريخ مَقيس)"),
 early=("أولادهما الأوائل", "انتشروا في الأرض. أسماؤهم وأعدادهم مجهولة."),
 erectus=(HE, "ظهر قبل نحو مليوني سنة؛ إفريقيا وجورجيا والصين وجاوة. ومنه خرجت الفروع اللاحقة. وبقيت جماعة منه في جاوة إلى ما قبل نحو 108 آلاف إلى 117 ألف سنة."),
 common=("الأسلاف المشتركون للفروع اللاحقة", "انفصل خط النياندرتال عن خط البشر المحدثين قبل نحو 550 ألفًا إلى 765 ألف سنة (الحمض النووي)، أو قبل نحو 1.38 مليون سنة (دراسة واحدة للجماجم)."),
 rot=("هومو روتو", "مجموعة كانت بلا اسم؛ والاسم من وضع المؤلف. لا تُعرف إلا من الحمض النووي؛ انفصلت قبل نحو 1.9 مليون سنة. من عائلة آدم على الأرجح."),
 den=("الدينيسوفيون", "آسيا؛ من نحو 200 ألف إلى 40 ألف سنة مضت"),
 nea=("النياندرتال", "أوروبا وغرب آسيا ووسطها؛ من نحو 400 ألف إلى 40 ألف سنة مضت"),
 mod=("البشر المحدثون", "أقدم بقايا معروفة: المغرب، قبل نحو 300 ألف سنة"),
 mix="أنجب كلاهما مع أسلاف البشر الأحياء",
 reg="البشر المحدثون بحسب المناطق، مع أقدم المكتشفات المذكورة في البحث",
 regions=[("إفريقيا","نحو 300 ألف سنة"),("غرب آسيا","177 ألفًا إلى 194 ألف سنة"),("أستراليا","50 ألفًا إلى 65 ألف سنة"),("أوروبا","نحو 54 ألف سنة"),("أمريكا الشمالية","21 ألفًا إلى 23 ألف سنة")],
 now=("سنة 2026: عائلة بشرية واحدة، نحو 8.3 مليارات إنسان", "بعد آدم وحواء بنحو 84,000 إلى 92,000 جيل، بحساب الجيل 25 سنة"),
 lane="أسماء من الوحي والروايات",
 lanesub="الترتيب فقط. لا تُعرف لها تواريخ، والمدد بينها مجهولة.",
 names=[("قابيل وهابيل","القرآن: «ابني آدم»؛ والاسمان من الكتاب المقدس والروايات"),("شيث","الكتاب المقدس والروايات"),("إدريس","مذكور في القرآن؛ وكونه قبل نوح من الروايات"),("نوح","القرآن والحديث والكتاب المقدس"),("إبراهيم","القرآن والحديث والكتاب المقدس")],
 gap="أجيال مجهولة", lane_end="لا يُعرف موضع هؤلاء بإزاء الفروع المؤرَّخة.",
 key=[("solid","النسب، على رأي المؤلف"),("dash","إنجاب بين الفروع"),("dot","ترتيب الأسماء بلا تواريخ")],
 notes=["تعرض هذه الشجرة رأي المؤلف، وهو قائم على الإيمان كما هو قائم على الأحافير. ويرى أكثر العلماء أن البشر نشؤوا تدريجيًا من كائنات سابقة، ولم يبدؤوا بزوج واحد.",
  "لا تشمل الشجرة <i dir='ltr'>Australopithecus</i> ولا <i dir='ltr'>Homo habilis</i>، فالمؤلف يعدّهما من مخلوقات الأرض. وتُرك موضع <i dir='ltr'>Homo rudolfensis</i> و<i dir='ltr'>Homo naledi</i> و<i dir='ltr'>Homo floresiensis</i> و<i dir='ltr'>Homo luzonensis</i> مفتوحًا.",
  "ليست مرسومة بمقياس. وليست المناطق أعراقًا منفصلة: فالبشر الأحياء جميعًا نوع واحد، وقد اختلطت خطوطهم. المصادر: الفصول 6.1 و7.1 و11.2 و11.3 و15.5 و15.7 و15.8 من البحث."]),
}

CSS = """@page{size:%dpx %dpx;margin:0}*{box-sizing:border-box}html,body{margin:0;background:#fff;-webkit-print-color-adjust:exact}
#p{position:relative;width:%dpx;height:%dpx;overflow:hidden;color:#1f2933}
#p>div{position:absolute}svg{position:absolute;left:0;top:0}
.b{border:1.5px solid #7b8794;border-radius:8px;background:#f7f9fb;text-align:center;padding:5px 9px;display:flex;flex-direction:column;justify-content:center}
.b b,.t b{display:block;font-size:1.16em}.t{text-align:center}
.root{background:#1f4e79;color:#fff;border-color:#1f4e79}.now{background:#1f4e79;color:#fff;border-color:#1f4e79}
.mod{background:#dcebf7;border-color:#2e75b6}.n{background:#fbf6e9;border-color:#b08d3c}
.lane{background:#fffdf7;border:1.5px dotted #b08d3c;border-radius:10px}""" % (W, H, W, H)


def page(k, fig=False):
    t, rtl = T[k], k != "en"
    out, svg = [], []
    # the figure leaves out the title and notes and is stretched downwards to hold larger text
    top, sy = (115, STRETCH) if fig else (0, 1)
    height = FIG_H if fig else H
    X = lambda x, w=0: W - x - w if rtl else x              # mirror for right-to-left

    def box(x, y, w, h, text, cls="b", style=""):
        body = f"<b>{text[0]}</b><span>{text[1]}</span>" if isinstance(text, tuple) else f"<span>{text}</span>"
        out.append(f"<div class='{cls}' style='left:{X(x, w)}px;top:{(y - top) * sy:.1f}px;width:{w}px;height:{h * sy:.1f}px;{style}'>{body}</div>")

    def line(kind, *pts, arrow=False):
        d = " ".join(f"{X(x)},{(y - top) * sy:.1f}" for x, y in pts)
        c, extra = {"solid": ("#1f4e79", ""), "dash": ("#c05621", "stroke-dasharray='8 5'"),
                    "dot": ("#b08d3c", "stroke-dasharray='2 5' stroke-linecap='round'")}[kind]
        svg.append(f"<polyline points='{d}' fill='none' stroke='{c}' stroke-width='2.4' {extra}"
                   + (" marker-end='url(#a)'" if arrow else "") + "/>")

    if not fig: box(30, 18, 1000, 48, t["title"], "t", "font-size:1.75em;font-weight:bold;color:#1f4e79;line-height:1.4")
    if not fig: box(30, 72, 1000, 34, t["sub"], "t")
    # main tree
    line("solid", (400, 225), (400, 243)); line("solid", (400, 315), (400, 333))
    line("solid", (400, 433), (400, 451)); line("solid", (400, 547), (400, 570), (680, 570), (680, 640))
    line("solid", (400, 570), (400, 600)); line("solid", (315, 640), (315, 600), (485, 600), (485, 640))
    line("dash", (315, 790), (315, 822), (680, 822)); line("dash", (485, 790), (485, 822))
    line("solid", (680, 790), (680, 890)); line("solid", (102, 925), (102, 890), (698, 890), (698, 925))
    for x in (251, 400, 549): line("solid", (x, 890), (x, 925))
    for x in (102, 251, 400, 549, 698): line("solid", (x, 1037), (x, 1080), (400, 1080), (400, 1125))
    # Homo Rotto: a branch of Homo erectus on the author's view; broken border because its place is probable, not certain; it mixed with the ancestors of Neanderthals and Denisovans
    line("solid", (90, 383), (60, 383), (60, 620)); line("dash", (160, 620), (160, 585), (400, 585))
    box(30, 620, 192, 195, t["rot"], "b", "border-style:dashed;padding:4px 6px;font-size:.93em")
    box(155, 125, 490, 100, t["adam"], "b root"); box(220, 243, 360, 72, t["early"])
    box(90, 333, 620, 100, t["erectus"]); box(90, 451, 620, 96, t["common"])
    box(240, 640, 155, 150, t["den"]); box(405, 640, 165, 150, t["nea"]); box(590, 640, 180, 150, t["mod"], "b mod")
    box(150, 825, 505, 32, t["mix"], "t", "color:#a3460f")
    for i, r in enumerate(t["regions"]): box(33 + 149 * i, 925, 138, 112, r, "b mod", "padding:4px 5px")
    box(30, 856, 640, 32, t["reg"], "t")
    box(30, 1125, 740, 92, t["now"], "b now")
    # lane of names
    lane = f"<div class='lane' style='left:{X(795, 240)}px;top:{(125 - top) * sy:.1f}px;width:240px;height:{1092 * sy:.1f}px'></div>"
    line("dot", (645, 175), (782, 175), (782, 312), (815, 312))
    box(803, 132, 224, 118, (t["lane"], t["lanesub"]), "t")
    ys = [255, 430, 555, 735, 870]; hs = [125, 85, 130, 90, 90]
    for y, h, n in zip(ys, hs, t["names"]): box(815, y, 200, h, n, "b n")
    for i in range(4): line("dot", (915, ys[i] + hs[i]), (915, ys[i + 1]))
    line("dot", (915, 960), (915, 1035))
    box(817, 980, 196, 32, t["gap"], "t", "background:#fffdf7;color:#8a6d1f")
    box(803, 1040, 224, 120, t["lane_end"], "t")
    # key and notes
    for i, (kind, text) in enumerate(t["key"]):
        x = 40 + i * 330
        line(kind, (x, 1249), (x + 48, 1249))
        box(x + 56, 1232, 262, 34, text, "t", "text-align:start")
    y = 1280
    for n, h in zip([] if fig else t["notes"], (56, 56, 56)):
        box(40, y, 980, h, n, "t", "text-align:start;"); y += h + 8
    fs = f"font-family:{t['font']},'Times New Roman',serif;font-size:{t['size'] * (FIG_FONT if fig else 1)}px;line-height:{t['lh']};word-spacing:{t.get('ws', 0)}em"
    check = ("<script>document.fonts.ready.then(()=>{let o=[];document.querySelectorAll('#p>div').forEach(d=>{"
             "if(d.scrollHeight>d.clientHeight+2||d.scrollWidth>d.clientWidth+2)o.push(d.innerText.slice(0,25)+' '+d.scrollHeight+'>'+d.clientHeight)});"
             "document.body.dataset.over=o.join(' ; ')||'none'})</script>")
    return (f"<!DOCTYPE html><html lang='{k}' dir='{'rtl' if rtl else 'ltr'}'><head><meta charset='utf-8'><title>{t['title']}</title>"
            f"<style>{CSS.replace(f'{H}px', f'{height}px')}</style></head><body><div id='p' style=\"{fs}\">{lane}<svg width='{W}' height='{height}'>{''.join(svg)}</svg>{''.join(out)}</div>{check}</body></html>")


def make(job):
    k, fig = job
    t = T[k]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="tree_" + k))
    src = tmp / "tree.html"
    src.write_text(page(k, fig), encoding="utf-8")
    name = ("Figure_" if fig else "") + t["name"]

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
    kinds = [True] if "--figure" in args else [False, True]      # --figure: only the version for the paper
    langs = [a for a in args if a != "--figure"] or list(T)
    with ThreadPoolExecutor(3) as pool:
        for name, over in pool.map(make, [(k, f) for f in kinds for k in langs]):
            print(name, "| text that does not fit its box:", over)
