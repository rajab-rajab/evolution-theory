"""Three simulated family trees, one for each son of Noah, up to an invented person born in 1973,
and an overview page that sets the three side by side.

    python build_noah_sons_trees.py [en ur ar] [--figure]

--figure makes only the versions for the paper (Figure_Noah_Tree_*.png): larger text, without title and notes.

Top of each tree: names from the Quran, hadith, Bible and tradition. Early names: Genesis 10-11
(checked against the World English Bible, Smith and Van Dyke in Arabic, and the Urdu Geo Version).
Then a gap of unknown length. The last five generations are INVENTED: the program draws names,
birth years and numbers of children by chance (fixed seed, so the result can be repeated).
Written as PDF with Microsoft Edge; the PNG is made from the PDF with pdftoppm.
"""
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
W, H = 1060, 1500
END = 1973

# One list for all three trees, so that a name says nothing about a people.
MEN = "Daniel Elias Yusuf Jonas Dawud Harun Imran Musa Sulayman Yahya Ayub Zakari Karim Amin Rayan Samir".split()
WOMEN = "Sara Maryam Hana Dina Layla Nora Salma Mina Amina Lina Nadia Zara Safiya Rahma Miriam Rana".split()


def simulate(seed):
    """Five generations from father to son; the last son is born in 1973."""
    rng = random.Random(seed)
    while True:
        men, women = rng.sample(MEN, len(MEN)), rng.sample(WOMEN, len(WOMEN))
        father, born = men.pop(), rng.randint(1868, 1878)
        gens = []
        for g in range(4):
            wife, wborn = women.pop(), born + rng.randint(0, 4)
            year, kids = born + rng.randint(21, 24), []
            for _ in range(rng.randint(3, 6) if g < 3 else rng.randint(2, 4)):
                if year - wborn > 42:
                    break
                boy = rng.random() < 0.51
                kids.append(((men if boy else women).pop() if (men if boy else women) else None, year, boy))
                year += rng.randint(2, 4)
            sons = [k for k in kids if k[2] and k[1] - born <= 32]
            if not sons or any(k[0] is None for k in kids) or kids[0][1] - wborn < 18:
                break
            heir = rng.choice(sons)
            gens.append(dict(name=father, born=born, wife=wife, wborn=wborn,
                             others=[k for k in kids if k is not heir and k[1] <= END]))
            father, born = heir[0], heir[1]
        else:
            if born == END:
                gens.append(dict(name=father, born=born))
                return gens


SONS = {
    "Sam": dict(colour="#1f6f5c", tint="#e6f3ef", seed=1, ref="10:22–23", first="10:22"),
    "Ham": dict(colour="#9a5a16", tint="#fbf0e2", seed=2, ref="10:6–18", first="10:6"),
    "Yafith": dict(colour="#4b4195", tint="#eeecf9", seed=3, ref="10:2–4", first="10:2"),
}
VERSE = "﴿وَجَعَلْنَا ذُرِّيَّتَهُ هُمُ الْبَاقِينَ﴾"

T = {
"en": dict(suffix="", font="'Times New Roman'", lh=1.25, ws="0", zoom=1.17, zoom_all=1.1, box=112, arrow=" → ", comma=", ",
 title="From Noah to 1973 through {n}", title_all="The Three Sons of Noah, to 1973",
 tag="Simulated example", sub="The top follows the Quran, hadith and Bible; the last five generations are invented",
 adam=("Adam and Eve", "The parents of all human beings"), seth=("Seth", "Bible and tradition"),
 idris=("Idris", "Named in the Quran; his place here is from tradition"), noah=("Noah", "Quran, hadith and Bible. His date is not known."),
 name={"Sam": "Sam", "Ham": "Ham", "Yafith": "Yafith"}, bible={"Sam": "Shem in the Bible", "Yafith": "Japheth in the Bible"}, same="The same name in the Bible",
 one="One of the three sons whose offspring remained (37:77; Tirmidhi 3230; Genesis 9:19)",
 kids={"Sam": [("Elam", ""), ("Asshur", ""), ("Arphaxad", "his line is below"), ("Lud", ""), ("Aram", "Uz, Hul, Gether, Mash")],
  "Ham": [("Cush", "Seba, Havilah, Sabtah, Raamah, Sabteca; Nimrod"), ("Mizraim", "Ludim, Anamim, Lehabim, Naphtuhim, Pathrusim, Casluhim, Caphtorim"), ("Put", "no children named"), ("Canaan", "Sidon, Heth and nine named peoples")],
  "Yafith": [("Gomer", "Ashkenaz, Riphath, Togarmah"), ("Magog", ""), ("Madai", ""), ("Javan", "Elishah, Tarshish, Kittim, Dodanim"), ("Tubal", ""), ("Meshech", ""), ("Tiras", "")]},
 chain=["Shelah", "Eber", "Peleg", "Reu", "Serug", "Nahor", "Terah", "<b>Abraham</b>", "Ishmael and Isaac"],
 chainref="From Arphaxad: Genesis 11:12–26; 16:15; 21:3. Abraham, Ishmael and Isaac are also named in the Quran (14:39).",
 gap="Generations unknown", gaptext="Neither their number nor their names are known, nor from which of these names a living family comes.",
 label=["Great-great-grandfather", "Great-grandfather", "Grandfather", "Father", "The person of 1973"],
 born="<b>{n}</b>, born {y}", others="Other children: ", none="none", stop="The tree stops here.", people_names=None,
 father={"Sam": "Father of the Arabs", "Ham": "Father of the Abyssinians", "Yafith": "Father of the Romans"}, t3231="Tirmidhi 3231", hissons="His sons", genesis="Genesis ",
 end=("1973: one human family", "The three lines are the lines of three brothers. The population of the world reached about 4 billion in 1974."),
 key=["revelation and tradition", "Genesis only", "invented by the program", "dotted line: generations not known"],
 notes=["<b>What is from the sources.</b> The Quran says that Noah's descendants were “those who remained” (37:77). A hadith names them as Ham, Sam and Yafith (Tirmidhi 3230, graded <i>hasan gharib</i> by al-Tirmidhi and weak by some later scholars). The Bible names the same three (Genesis 9:19). The names under {n} are from Genesis {ref}{g11}.",
  "<b>Peoples.</b> A second hadith calls {n} the father of the {people} (Tirmidhi 3231, graded <i>hasan</i> by al-Tirmidhi, weak by some later scholars). It names no other people for him.",
  "<b>What is invented.</b> The five generations from about 1873 to 1973 are a computer-made example, not real people. All three trees draw on one list of names, so a name points to no people or nation. The tree follows only the line from father to son; everyone has other lines through mothers."],
 g11=" and Genesis 11", people={"Sam": "Arabs", "Ham": "Abyssinians", "Yafith": "Romans"},
 notes_all=["<b>What is from the sources.</b> The Quran says that Noah's descendants were “those who remained” (37:77), and tells of another son who was drowned (11:42–43). A hadith names Ham, Sam and Yafith (Tirmidhi 3230, graded <i>hasan gharib</i> by al-Tirmidhi and weak by some later scholars). The Bible says of the three: “of them was the whole earth overspread” (Genesis 9:19). The peoples named are those of Tirmidhi 3231, graded <i>hasan</i> by al-Tirmidhi and weak by some later scholars; it names no others.",
  "<b>What is invented.</b> The people born from about 1873 to 1973 are a computer-made example, not real people, and their names point to no nation. The full families are on the three separate pages.",
  "<b>What the pages do not show.</b> They do not prove descent and give no date for Noah. Each follows only the line from father to son; everyone has other lines through mothers. The three sons are not three ranks of people: the noblest in the sight of Allah is the most righteous (49:13)."]),
"ur": dict(suffix="_Urdu", font="'Jameel Noori Nastaleeq'", lh=1.6, ws="0.14em", zoom=1.12, zoom_all=1.03, box=112, arrow=" ← ", comma="، ",
 title="نوح سے 1973 تک، {n} کے سلسلے سے", title_all="نوح کے تین بیٹے، 1973 تک",
 tag="فرضی مثال", sub="اوپر کا حصہ قرآن، حدیث اور بائبل کے مطابق ہے؛ آخری پانچ نسلیں فرضی ہیں",
 adam=("آدم و حوا", "تمام انسانوں کے ماں باپ"), seth=("شیث", "بائبل اور روایت"),
 idris=("ادریس", "قرآن میں نام مذکور؛ یہاں ان کا مقام روایت سے ہے"), noah=("نوح", "قرآن، حدیث اور بائبل۔ ان کا زمانہ معلوم نہیں۔"),
 name={"Sam": "سام", "Ham": "حام", "Yafith": "یافث"}, bible={"Sam": "اردو بائبل میں سِم", "Yafith": "اردو بائبل میں یافت"}, same="بائبل میں بھی یہی نام",
 one="ان تین بیٹوں میں سے ایک جن کی نسل باقی رہی (37:77؛ ترمذی 3230؛ پیدائش 9:19)",
 kids={"Sam": [("عیلام", ""), ("اسور", ""), ("ارفکسد", "ان کا سلسلہ نیچے ہے"), ("لُود", ""), ("ارام", "عُوض، حول، جتر، مس")],
  "Ham": [("کوش", "سِبا، حویلہ، سبتہ، رعمہ، سبتکہ؛ نمرود"), ("مصر", "لودی، عنامی، لِہابی، نفتوحی، فتروسی، کسلوحی، کفتوری"), ("فوط", "اولاد کا نام مذکور نہیں"), ("کنعان", "صیدا، حِتّی اور نو قومیں جن کے نام دیے گئے ہیں")],
  "Yafith": [("جُمر", "اشکناز، ریفت، تُجرمہ"), ("ماجوج", ""), ("مادی", ""), ("یاوان", "اِلیسہ، ترسیس، کِتّی، دودانی"), ("تُوبل", ""), ("مسک", ""), ("تیراس", "")]},
 chain=["سلح", "عِبر", "فلج", "رعو", "سروج", "نحور", "تارح", "<b>ابراہیم</b>", "اسماعیل اور اسحاق"],
 chainref="ارفکسد سے آگے: پیدائش 11:12–26؛ 16:15؛ 21:3۔ ابراہیم، اسماعیل اور اسحاق کے نام قرآن میں بھی ہیں (14:39)۔",
 gap="نسلیں نامعلوم", gaptext="نہ ان کی تعداد معلوم ہے نہ نام، اور نہ یہ کہ کوئی زندہ خاندان ان میں سے کس نام سے چلا۔",
 label=["سکڑ دادا", "پردادا", "دادا", "والد", "1973 کا فرد"],
 born="<b>{n}</b>، پیدائش {y}", others="دوسری اولاد: ", none="کوئی نہیں", stop="شجرہ یہاں ختم ہوتا ہے۔",
 people_names=dict(zip(MEN + WOMEN, "دانیال الیاس یوسف یونس داؤد ہارون عمران موسیٰ سلیمان یحییٰ ایوب زکریا کریم امین ریان سمیر سارہ مریم ہنا دینا لیلیٰ نورا سلمیٰ مینا امینہ لینا نادیہ زارا صفیہ رحمہ میریم رعنا".split())),
 father={"Sam": "عربوں کے باپ", "Ham": "حبشیوں کے باپ", "Yafith": "رومیوں کے باپ"}, t3231="ترمذی 3231", hissons="ان کے بیٹے", genesis="پیدائش ",
 end=("1973: ایک انسانی خاندان", "تینوں سلسلے تین بھائیوں کے سلسلے ہیں۔ دنیا کی آبادی 1974 میں تقریباً 4 ارب ہوئی۔"),
 key=["وحی اور روایت", "صرف پیدائش", "پروگرام کی بنائی ہوئی", "نقطہ دار لکیر: نسلیں معلوم نہیں"],
 notes=["<b>مآخذ سے کیا ہے۔</b> قرآن کہتا ہے: ”اور ہم نے اسی کی نسل کو باقی رہنے والا بنایا“ (37:77)۔ ایک حدیث ان کے نام حام، سام اور یافث بتاتی ہے (ترمذی 3230؛ امام ترمذی نے اسے حسن غریب کہا، بعد کے بعض علما نے ضعیف)۔ بائبل بھی انہی تین کے نام دیتی ہے (پیدائش 9:19)۔ {n} کے نیچے کے نام پیدائش {ref}{g11} سے ہیں۔",
  "<b>قومیں۔</b> دوسری حدیث {n} کو {people} کا باپ کہتی ہے (ترمذی 3231؛ امام ترمذی نے اسے حسن کہا، بعد کے بعض علما نے ضعیف)۔ وہ ان کے لیے کسی اور قوم کا نام نہیں لیتی۔",
  "<b>فرضی کیا ہے۔</b> تقریباً 1873 سے 1973 تک کی پانچ نسلیں کمپیوٹر کی بنائی ہوئی مثال ہیں، حقیقی لوگ نہیں۔ تینوں شجروں کے نام ایک ہی فہرست سے لیے گئے ہیں، اس لیے کوئی نام کسی قوم کی طرف اشارہ نہیں کرتا۔ شجرہ صرف باپ سے بیٹے کا سلسلہ دکھاتا ہے؛ ہر شخص کے ماؤں کی طرف سے اور سلسلے بھی ہوتے ہیں۔"],
 g11=" اور پیدائش 11", people={"Sam": "عربوں", "Ham": "حبشیوں", "Yafith": "رومیوں"},
 notes_all=["<b>مآخذ سے کیا ہے۔</b> قرآن کہتا ہے: ”اور ہم نے اسی کی نسل کو باقی رہنے والا بنایا“ (37:77)، اور ایک اور بیٹے کے ڈوب جانے کا ذکر کرتا ہے (11:42–43)۔ ایک حدیث حام، سام اور یافث کے نام بتاتی ہے (ترمذی 3230؛ امام ترمذی نے اسے حسن غریب کہا، بعد کے بعض علما نے ضعیف)۔ بائبل ان تینوں کے بارے میں کہتی ہے: ”انہی سے ساری زمین آباد ہوئی“ (پیدائش 9:19)۔ جن قوموں کے نام دیے گئے ہیں وہ ترمذی 3231 کی ہیں، جسے امام ترمذی نے حسن اور بعد کے بعض علما نے ضعیف کہا؛ وہ کسی اور قوم کا نام نہیں لیتی۔",
  "<b>فرضی کیا ہے۔</b> تقریباً 1873 سے 1973 تک پیدا ہونے والے یہ لوگ کمپیوٹر کی بنائی ہوئی مثال ہیں، حقیقی لوگ نہیں، اور ان کے نام کسی قوم کی طرف اشارہ نہیں کرتے۔ پورے خاندان تین الگ صفحات پر ہیں۔",
  "<b>یہ صفحات کیا نہیں دکھاتے۔</b> یہ نسب ثابت نہیں کرتے اور نوح کی کوئی تاریخ نہیں دیتے۔ ہر شجرہ صرف باپ سے بیٹے کا سلسلہ دکھاتا ہے؛ ہر شخص کے ماؤں کی طرف سے اور سلسلے بھی ہوتے ہیں۔ تین بیٹے انسانوں کے تین درجے نہیں: اللہ کے نزدیک سب سے عزت والا وہ ہے جو سب سے زیادہ متقی ہے (49:13)۔"]),
"ar": dict(suffix="_Arabic", font="'Amiri'", lh=1.4, ws="0", zoom=1.2, zoom_all=1.09, box=122, arrow=" ← ", comma="، ",
 title="من نوح إلى سنة 1973 عن طريق {n}", title_all="أبناء نوح الثلاثة إلى سنة 1973",
 tag="مثال افتراضي", sub="القسم الأعلى من القرآن والحديث والكتاب المقدس؛ والأجيال الخمسة الأخيرة مفترضة",
 adam=("آدم وحواء", "أبوا البشر جميعًا"), seth=("شيث", "الكتاب المقدس والروايات"),
 idris=("إدريس", "مذكور في القرآن؛ وموضعه هنا من الروايات"), noah=("نوح", "القرآن والحديث والكتاب المقدس. زمنه غير معروف."),
 name={"Sam": "سام", "Ham": "حام", "Yafith": "يافث"}, bible={}, same="وهو اسمه في الكتاب المقدس",
 one="أحد الأبناء الثلاثة الذين بقيت ذريتهم (37:77؛ الترمذي 3230؛ التكوين 9:19)",
 kids={"Sam": [("عيلام", ""), ("أشور", ""), ("أرفكشاد", "خطّه في الأسفل"), ("لود", ""), ("أرام", "عوص، حول، جاثر، ماش")],
  "Ham": [("كوش", "سبا، حويلة، سبتة، رعمة، سبتكا؛ نمرود"), ("مصرايم", "لوديم، عناميم، لهابيم، نفتوحيم، فتروسيم، كسلوحيم، كفتوريم"), ("فوط", "لم تُسمَّ له ذرية"), ("كنعان", "صيدون وحِثّ وتسع أمم مسمّاة")],
  "Yafith": [("جومر", "أشكناز، ريفاث، توجرمة"), ("ماجوج", ""), ("ماداي", ""), ("ياوان", "أليشة، ترشيش، كتّيم، دودانيم"), ("توبال", ""), ("ماشك", ""), ("تيراس", "")]},
 chain=["شالح", "عابر", "فالج", "رعو", "سروج", "ناحور", "تارح", "<b>إبراهيم</b>", "إسماعيل وإسحاق"],
 chainref="من أرفكشاد: التكوين 11:12–26؛ 16:15؛ 21:3. وإبراهيم وإسماعيل وإسحاق مذكورون في القرآن أيضًا (14:39).",
 gap="أجيال مجهولة", gaptext="لا يُعرف عددها ولا أسماؤها، ولا من أي هذه الأسماء جاءت عائلة من الأحياء.",
 label=["جد الجد", "والد الجد", "الجد", "الأب", "شخص سنة 1973"],
 born="<b>{n}</b>، مواليد {y}", others="أولاد آخرون: ", none="لا يوجد", stop="تنتهي الشجرة هنا.",
 people_names=dict(zip(MEN + WOMEN, "دانيال إلياس يوسف يونس داود هارون عمران موسى سليمان يحيى أيوب زكريا كريم أمين ريان سمير سارة مريم هناء دينا ليلى نورا سلمى مينا أمينة لينا نادية زارا صفية رحمة ميريام رنا".split())),
 father={"Sam": "أبو العرب", "Ham": "أبو الحبش", "Yafith": "أبو الروم"}, t3231="الترمذي 3231", hissons="أبناؤه", genesis="التكوين ",
 end=("سنة 1973: عائلة بشرية واحدة", "الخطوط الثلاثة خطوط ثلاثة إخوة. وبلغ سكان العالم نحو 4 مليارات سنة 1974."),
 key=["الوحي والروايات", "التكوين وحده", "من صنع البرنامج", "خط منقط: أجيال غير معروفة"],
 notes=["<b>ما هو من المصادر.</b> قال تعالى في نوح: " + VERSE + " (37:77). وسمّاهم حديثٌ حامًا وسامًا ويافث (الترمذي 3230؛ قال الترمذي: حسن غريب، وضعّفه بعض المتأخرين). ويسمّي الكتاب المقدس الثلاثة أنفسهم (التكوين 9:19). والأسماء التي تحت {n} من التكوين {ref}{g11}.",
  "<b>الأمم.</b> في حديث ثانٍ أن {people} (الترمذي 3231؛ حسّنه الترمذي وضعّفه بعض المتأخرين)، ولا يسمّي له أمة أخرى.",
  "<b>ما هو مفترض.</b> الأجيال الخمسة من نحو 1873 إلى 1973 مثال من صنع الحاسوب، وليست لأناس حقيقيين. وأسماء الأشجار الثلاث من قائمة واحدة، فلا يدل اسم على أمة أو شعب. ولا تتبع الشجرة إلا الخط من الأب إلى الابن؛ ولكل إنسان خطوط أخرى من جهة الأمهات."],
 g11=" والتكوين 11", people={"Sam": "سامًا أبو العرب", "Ham": "حامًا أبو الحبش", "Yafith": "يافث أبو الروم"},
 notes_all=["<b>ما هو من المصادر.</b> قال تعالى في نوح: " + VERSE + " (37:77)، ويذكر القرآن ابنًا آخر غرق (11:42–43). ويسمّي حديثٌ حامًا وسامًا ويافث (الترمذي 3230؛ قال الترمذي: حسن غريب، وضعّفه بعض المتأخرين). ويقول الكتاب المقدس عن الثلاثة: «ومن هؤلاء تشعبت كل الأرض» (التكوين 9:19). والأمم المذكورة هي التي في الترمذي 3231، وقد حسّنه الترمذي وضعّفه بعض المتأخرين، ولا يسمّي غيرها.",
  "<b>ما هو مفترض.</b> المولودون من نحو 1873 إلى 1973 مثال من صنع الحاسوب، وليسوا أناسًا حقيقيين، ولا تدل أسماؤهم على أمة. والعائلات كاملة في الصفحات الثلاث المستقلة.",
  "<b>ما لا تُظهره الصفحات.</b> هي لا تثبت نسبًا ولا تحدد تاريخًا لنوح. ولا تتبع كل شجرة إلا الخط من الأب إلى الابن؛ ولكل إنسان خطوط أخرى من جهة الأمهات. وليس الأبناء الثلاثة ثلاث مراتب للبشر: فأكرم الناس عند الله أتقاهم (49:13)."]),
}

CSS = """@page{size:1060px 1500px;margin:0}*{box-sizing:border-box}
body{margin:0;background:#fff;font-family:var(--f),'Times New Roman',serif;font-size:17px;line-height:var(--lh);word-spacing:var(--ws);color:#1d2733;-webkit-print-color-adjust:exact}
#p{zoom:var(--z);width:calc(1060px/var(--z));height:calc(1500px/var(--z));padding:22px 34px;display:flex;flex-direction:column;align-items:center;overflow:hidden}
h1{margin:0;font-size:33px;color:var(--c)}.sub{margin:3px 0 12px;font-size:17px}
.sub b{background:#fff3cd;border:1px solid #d9b64a;border-radius:4px;padding:1px 8px}
.b{border:1.6px solid #b08d3c;background:#fdf6e9;border-radius:8px;padding:6px 12px;text-align:center}
.b b,.b i.n{font-size:20px;font-style:normal;font-weight:bold}.b span{display:block}
.root{background:#1f4e79;border-color:#1f4e79;color:#fff}.son{background:var(--c);border-color:var(--c);color:#fff}
.g{border-color:var(--c);background:var(--t)}.inv{border:1.8px dashed #6b7785;background:#fff}
.last{border:2.6px dashed var(--c);background:var(--t)}
.v{width:0;height:16px;border-left:2.4px solid var(--c);flex:none}.dot{border-left:3px dotted #b08d3c}
.kids{display:flex;width:100%}.kids>div{flex:1 1 0;padding:16px 4px;position:relative;display:flex}
.kids .b{width:100%;padding:5px 4px;font-size:15.5px}.kids .b{display:flex;flex-direction:column;justify-content:center}.kids .b b{font-size:18px}
.kids>div::before,.kids.join>div::after{content:'';position:absolute;inset-inline:0;border-top:2.4px solid var(--c)}
.kids>div::before{top:0}.kids.join>div::after{bottom:0}
.kids>div:first-child::before,.kids.join>div:first-child::after{inset-inline-start:50%}.kids>div:last-child::before,.kids.join>div:last-child::after{inset-inline-end:50%}
.kids u,.kids.join s{position:absolute;left:calc(50% - 1.2px);height:16px;border-left:2.4px solid var(--c)}.kids u{top:0}.kids.join s{bottom:0}
.gap{border:2px dotted #b08d3c;border-radius:20px;background:#fffdf7;padding:7px 26px;text-align:center;color:#6d5413}
.gen{display:grid;grid-template-columns:1fr 400px 1fr;width:100%;align-items:center;column-gap:16px}
.gen .b{align-self:stretch;display:grid;place-content:center}.gen .l{text-align:end;color:#55606d;font-size:16px}.gen .o{font-size:16px;color:#55606d}
.gv{display:grid;grid-template-columns:1fr 400px 1fr;width:100%;column-gap:16px}.gv .v{grid-column:2;justify-self:center}
.notes{margin-top:auto;width:100%;border-top:1.5px solid #ccd3da;padding-top:8px;font-size:15.5px}.notes p{margin:0 0 5px}
.key{display:flex;gap:20px;white-space:nowrap;font-size:15px;justify-content:center;margin:0 0 7px}.key i{display:inline-block;width:30px;height:16px;border-radius:4px;vertical-align:-2px;margin-inline-end:7px;padding:0}
.cols{display:flex;width:100%;gap:16px}.col{flex:1 1 0;display:flex;flex-direction:column;align-items:center}.col .b{width:100%}
"""

# the figure for the paper: as tall as Figure 1, with the largest text that fits and longer lines to fill the page
FIG_H = 1469
FIG_CSS = CSS.replace("1500px", f"{FIG_H}px") + """h1,.notes p{display:none}.sub{margin:0 0 10px;white-space:nowrap;max-width:100%}.gap{text-wrap:balance}.notes{border:0;padding:12px 0 0}.b span{text-wrap:balance}
#p>.v{flex:1 0 16px;max-height:34px}#p>.gv{flex:1 0 16px;max-height:34px}.gv .v{height:100%}
"""
FIT = ("<script>(()=>{let p=document.getElementById('p'),z=1.6,bad=()=>p.scrollHeight>p.clientHeight||[...document.querySelectorAll('.b,.gap,.key,.sub')]"
       ".some(d=>d.scrollWidth>d.clientWidth+2||(d.matches('.b,.gap')&&d.scrollHeight>d.clientHeight+3));"
       "do{z-=.01;document.body.style.setProperty('--z',z)}while(z>1&&bad());document.body.dataset.z=z.toFixed(2)})()</script>")

V, DOT = "<div class='v'></div>", "<div class='v dot'></div>"
GV = f"<div class='gv'>{V}</div>"


def html(k, title, body, c, tint, zoom, fig=False):
    t = T[k]
    check = ("<script>(()=>{let p=document.getElementById('p'),o=[];if(p.scrollHeight>p.clientHeight)o.push('page '+p.scrollHeight+'>'+p.clientHeight);"
             "document.querySelectorAll('.b,.gap').forEach(d=>{if(d.scrollWidth>d.clientWidth+2||d.scrollHeight>d.clientHeight+3)o.push(d.innerText.slice(0,20))});"
             "let n=document.querySelector('.notes').getBoundingClientRect().top,q=document.querySelector('.notes').previousElementSibling.getBoundingClientRect().bottom;"
             "document.body.dataset.r=(o.join('; ')||'fits')+' | free space '+Math.round(n-q)+' px'})()</script>")
    if k != "en":       # number ranges such as 11:42–43 keep their order inside right-to-left text
        body = re.sub(r"\d[\d:]*–\d+", lambda m: f"<bdi dir='ltr'>{m.group(0)}</bdi>", body)
    sub = f"<b>{t['tag']}</b> &nbsp; {t['sub']}"
    return (f"<!DOCTYPE html><html lang='{k}' dir='{'ltr' if k == 'en' else 'rtl'}'><head><meta charset='utf-8'><title>{title}</title><style>{FIG_CSS if fig else CSS}</style></head>"
            f"<body style=\"--c:{c};--t:{tint};--z:{zoom};--f:{t['font']};--lh:{t['lh']};--ws:{t['ws']}\"><div id='p'><h1>{title}</h1><div class='sub'>{sub}</div>{body}</div>{FIT if fig else ''}{check}</body></html>")


def two(cls, pair):
    return f"<div class='{cls}'><b>{pair[0]}</b><span>{pair[1]}</span></div>"


def top(t):
    line = lambda pair: f"<div class='b'><b>{pair[0]}</b> &nbsp;{pair[1]}</div>"
    return two("b root", t["adam"]) + DOT + line(t["seth"]) + DOT + line(t["idris"]) + DOT + two("b", t["noah"])


def notes(t, texts, genesis_box):
    a, g, i, dotted = t["key"]
    return (f"<div class='notes'><div class='key'><span><i class='b'></i>{a}</span><span><i class='b{genesis_box}></i>{g}</span>"
            f"<span><i class='b inv'></i>{i}</span><span style='color:#8a6d1f'>{dotted}</span></div>" + "".join(f"<p>{x}</p>" for x in texts) + "</div>")


def born(t, name, year):
    return t["born"].format(n=(t["people_names"] or {}).get(name, name), y=year)


def tree(k, name, fig=False):
    t, s = T[k], SONS[name]
    n, fam = t["name"][name], simulate(s["seed"])
    kids = "".join(f"<div><u></u><div class='b g'><b>{a}</b>" + (f"<span>{x}</span>" if x else "") + "</div><s></s></div>" for a, x in t["kids"][name])
    body = top(t) + V + f"<div class='b son'><b>{n}</b>" + (f" ({t['bible'][name]})" if name in t["bible"] else "") + f"<span>{t['one']}</span></div>" + V
    if name == "Sam":
        body += (f"<div class='kids'>{kids.replace('<s></s>', '')}</div><div class='v' style='margin-top:-16px'></div>"
                 f"<div class='b g'><span style='font-size:18px'>{t['arrow'].join(t['chain'])}</span><span>{t['chainref']}</span></div>")
    else:
        body += f"<div class='kids join'>{kids}</div>"
    body += DOT + f"<div class='gap'><b>{t['gap']}</b><br>{t['gaptext']}</div>" + DOT
    for i, g in enumerate(fam):
        if "wife" in g:
            other = t["comma"].join(f"{(t['people_names'] or {}).get(c, c)} ({y})" for c, y, _ in g["others"]) or t["none"]
            cls, who, side = "inv", born(t, g["name"], g["born"]) + " &nbsp;+&nbsp; " + born(t, g["wife"], g["wborn"]), t["others"] + other
        else:
            cls, who, side = "last", born(t, g["name"], g["born"]), t["stop"]
        body += (GV if i else "") + f"<div class='gen'><div class='l'>{t['label'][i]}</div><div class='b {cls}'><div>{who}</div></div><div class='o'>{side}</div></div>"
    fill = dict(n=n, ref=s["ref"], g11=t["g11"] if name == "Sam" else "", people=t["people"][name])
    body += notes(t, [x.format(**fill) for x in t["notes"]], " g'")
    return html(k, t["title"].format(n=n), body, s["colour"], s["tint"], t["zoom"], fig)


def overview(k):
    t, cols = T[k], ""
    for name, s in SONS.items():
        people = V.join(f"<div class='b {'last' if g['born'] == END else 'inv'}'>{born(t, g['name'], g['born'])}</div>" for g in simulate(s["seed"]))
        cols += (f"<div class='col' style='--c:{s['colour']};--t:{s['tint']}'>{V}" + two("b son", (t["name"][name], t["bible"].get(name, t["same"]))) +
                 f"{V}<div class='b'>{t['father'][name]}<span>{t['t3231']}</span></div>{V}<div class='b g' style='height:{t['box']}px'><b>{t['hissons']}</b>"
                 f"<span>{t['comma'].join(a for a, _ in t['kids'][name])}</span><span>{t['genesis']}{s['first']}</span></div>"
                 f"{DOT}<div class='gap' style='width:100%'><b>{t['gap']}</b></div>{DOT}{people}{V}</div>")
    bar = "<div style='width:calc(66.67% + 13px);border-top:2.4px solid var(--c)'></div>"
    body = (top(t) + V + bar + f"<div class='cols'>{cols}</div>" + bar + V + two("b root' style='width:100%", t["end"]) +
            notes(t, t["notes_all"], "' style='background:#eef1f4;border-color:#7a8793'"))
    return html(k, t["title_all"], body, "#1f4e79", "#e6eef6", t["zoom_all"])


def make(job):
    name, text = job
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="noah_"))
    src = tmp / "page.html"
    src.write_text(text, encoding="utf-8")

    def edge(out, done, *a):
        """Run Edge until its output file is complete, then stop it: some versions do not close by themselves."""
        out.unlink(missing_ok=True)
        with open(out if a == ("--dump-dom",) else tmp / "log", "wb") as f:
            p = subprocess.Popen([EDGE, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={tmp / 'profile'}", *a, src.as_uri()],
                                 stdout=f, stderr=subprocess.DEVNULL)
            for _ in range(400):
                time.sleep(0.25)
                try:
                    if out.read_bytes().rstrip().endswith(done):
                        break
                except OSError:             # not there yet, or still locked by Edge
                    pass
            else:
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
                raise RuntimeError(f"Edge wrote no complete {out.name}")
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)      # only the Edge started here
            try:
                p.wait(10)
            except subprocess.TimeoutExpired:       # slow to close on a busy computer; the file is complete
                pass
        time.sleep(0.3)
    edge(tmp / "dom.txt", b"</html>", "--dump-dom")
    dom = (tmp / "dom.txt").read_text(encoding="utf-8", errors="replace")
    pdf = (tmp if name.startswith("Figure") else HERE) / (name + ".pdf")
    edge(pdf, b"%%EOF", f"--print-to-pdf={pdf}", "--no-pdf-header-footer")
    subprocess.run(["pdftoppm", "-r", "192", "-singlefile", "-png", str(pdf), str(HERE / name)], check=True)
    zoom = "zoom " + dom.split('data-z="')[1].split('"')[0] + " | " if 'data-z="' in dom else ""
    return name, zoom + dom.split('data-r="')[1].split('"')[0] if 'data-r="' in dom else "not checked"


if __name__ == "__main__":
    jobs, fig = [], "--figure" in sys.argv
    for k in [a for a in sys.argv[1:] if a != "--figure"] or list(T):
        if not fig:
            jobs += [("Noah_Three_Sons_Overview_to_1973" + T[k]["suffix"], overview(k))]
        jobs += [(("Figure_" if fig else "") + f"Noah_Tree_{n}_to_1973{T[k]['suffix']}", tree(k, n, fig)) for n in SONS]
    with ThreadPoolExecutor(3) as pool:
        for name, result in pool.map(make, jobs):
            print(name, "|", result, flush=True)
