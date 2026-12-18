# Check Quran quotations ﴿...﴾ in Markdown papers against the Tanzil Quran text.
#
#   python tools/verse_check/check_verses.py creation_paper/paper_ar.md quran_earth_paper/*.md
#   python tools/verse_check/check_verses.py            (no files: checks every */paper*.md)
#
# References it understands, written right after the closing ﴾:
#   (21:30)  (79:30–33)  (21:30، 41:11)  (المؤمنون 23:12)
#   [البقرة: 30]  [السجدة: 7 إلى 9]  [الحجر: 26 تا 28]  [الحجر: 29؛ ص: 72]  [الروم: 20؛ وانظر الأنعام 6:2]
# A quotation may be part of a verse; "..." or "…" may join separate parts.
# Quotations with vowel marks must match Tanzil exactly (after Unicode NFC), against the
# Simple or the Uthmani text; quotations without vowel marks are compared by letters only.
# Each difference is reported as TEXT DIFFERS (letters differ: a real error to fix),
# VOWEL MARKS ONLY or PAUSE MARKS ONLY. Quotations with no reference are listed.
# The Uthmani text omits the small meem of iqlab and types the hamza of لِءَادَمَ differently
# from some printed mushafs: such VOWEL MARKS ONLY reports are not errors.
import glob, os, re, sys, unicodedata

NAMES = """الفاتحة البقرة آل_عمران النساء المائدة الأنعام الأعراف الأنفال التوبة يونس هود يوسف الرعد إبراهيم الحجر
النحل الإسراء الكهف مريم طه الأنبياء الحج المؤمنون النور الفرقان الشعراء النمل القصص العنكبوت الروم لقمان السجدة
الأحزاب سبأ فاطر يس الصافات ص الزمر غافر فصلت الشورى الزخرف الدخان الجاثية الأحقاف محمد الفتح الحجرات ق الذاريات
الطور النجم القمر الرحمن الواقعة الحديد المجادلة الحشر الممتحنة الصف الجمعة المنافقون التغابن الطلاق التحريم الملك
القلم الحاقة المعارج نوح الجن المزمل المدثر القيامة الإنسان المرسلات النبأ النازعات عبس التكوير الانفطار المطففين
الانشقاق البروج الطارق الأعلى الغاشية الفجر البلد الشمس الليل الضحى الشرح التين العلق القدر البينة الزلزلة العاديات
القارعة التكاثر العصر الهمزة الفيل قريش الماعون الكوثر الكافرون النصر المسد الإخلاص الفلق الناس""".split()
SURA = {n.replace("_", " "): i + 1 for i, n in enumerate(NAMES)}
assert len(SURA) == 114

def load(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or "|" not in line:
            continue
        s, a, t = line.rstrip("\n").split("|", 2)
        d[(int(s), int(a))] = t
    return d
HERE = os.path.dirname(os.path.abspath(__file__))
VS = load(os.path.join(HERE, "quran-simple.txt"))
VU = load(os.path.join(HERE, "quran-uthmani.txt"))
FILES = sys.argv[1:] or sorted(glob.glob("*/paper*.md"))

PAUSE = set(chr(c) for c in range(0x06D6, 0x06DD))
def nfc(t):
    t = unicodedata.normalize("NFC", t)
    t = t.replace("۞", "").replace("۩", "").replace("ـ", "").replace("۝", " ").replace("ۭ", "")
    return re.sub(r"\s+", " ", t).strip()
def nopause(t):
    return re.sub(r"\s+", " ", "".join(c for c in nfc(t) if c not in PAUSE)).strip()
def letters(t):
    t = "".join(c for c in nfc(t) if not (0x064B <= ord(c) <= 0x065F or ord(c) == 0x0670 or 0x06D6 <= ord(c) <= 0x06ED))
    t = re.sub("[أإآٱءؤئ]", "ا", t).replace("ى", "ي").replace("ة", "ه")
    t = t.replace("اا", "ا")
    return re.sub(r"\s+", " ", t).strip()
def voweled(t):
    return any(0x064B <= ord(c) <= 0x0652 for c in t)

DASH = r"\s*(?:–|-|إلى|تا)\s*"
def ranges(ref):
    """Return a list of (sura, first, last) from the text of a reference."""
    out = []
    ref = ref.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    for m in re.finditer(r"(\d+):(\d+)(?:" + DASH + r"(\d+))?", ref):
        out.append((int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))))
    names = sorted(SURA, key=len, reverse=True)
    namepat = "|".join(re.escape(n) for n in names)
    for m in re.finditer(r"(?<![\w])(" + namepat + r")\s*:?\s*(\d+)(?:" + DASH + r"(\d+))?(?!\s*:)", ref):
        out.append((SURA[m.group(1)], int(m.group(2)), int(m.group(3) or m.group(2))))
    # a bare number after "؛" or "وانظر:" inside a bracket refers to the same sura as the first name
    if ref.startswith("[") and out:
        s0 = out[0][0]
        for m in re.finditer(r"(?:؛|وانظر:)\s*(\d+)(?:" + DASH + r"(\d+))?(?=\s*[\]؛])", ref):
            out.append((s0, int(m.group(1)), int(m.group(2) or m.group(1))))
    return out

pat = re.compile(r"﴿([^﴾]*)﴾\s*(\[[^\]]*\]|\([^)]*\))?")
total = unref = bad = real = 0
for f in FILES:
    txt = open(f, encoding="utf-8").read()
    for m in pat.finditer(txt):
        q, ref = m.group(1), m.group(2) or ""
        rs = ranges(ref)
        line = txt.count("\n", 0, m.start()) + 1
        if not rs:
            unref += 1
            print(f"{f}:{line} NO REFERENCE  ﴿{q[:60]}﴾ {ref[:40]}")
            continue
        total += 1
        uth = "ٱ" in q
        texts = []
        for V in (VU, VS) if uth else (VS, VU):
            part = [" ".join(V.get((s, a), "") for a in range(a1, a2 + 1)) for s, a1, a2 in rs]
            texts += part + [" ".join(part)]
        segs = [x for x in re.split(r"۝|\.\.\.|…", q) if x.strip()]
        mode = "exact" if voweled(q) else "letters"
        norm = nfc if mode == "exact" else letters
        if any(all(norm(x) in norm(t) for x in segs) for t in texts):
            continue
        kind = "TEXT DIFFERS"
        if mode == "exact" and any(all(nopause(x) in nopause(t) for x in segs) for t in texts):
            kind = "PAUSE MARKS ONLY"
        elif mode == "exact" and any(all(letters(x) in letters(t) for x in segs) for t in texts):
            kind = "VOWEL MARKS ONLY"
        bad += 1
        real += kind == "TEXT DIFFERS"
        print(f"{f}:{line} {kind} {'(Uthmani) ' if uth else ''}{ref}")
        print("   paper :", nfc(q))
        for (s, a1, a2), t in zip(rs, texts[:len(rs)]):
            print(f"   tanzil {s}:{a1}{'-' + str(a2) if a2 != a1 else ''}:", nfc(t))
print(f"checked {total} quotations with references, {bad} differ; {unref} without a reference")
print(f"{real} with different letters (real errors)")
sys.exit(1 if real else 0)
