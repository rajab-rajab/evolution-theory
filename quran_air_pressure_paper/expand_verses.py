# Fill in Quran verses in a paper's Markdown source from the Tanzil Simple text, so that
# no verse is typed by hand. Placeholders, replaced in place:
#   {{Q 2:30}}            the whole verse                     -> ﴿...﴾ (2:30)
#   {{Q 15:28-29}}        consecutive verses, joined by ۝      -> ﴿... ۝ ...﴾ (15:28–29)
#   {{Q 11:61 هو..فيها}}   part of a verse, from the word whose letters are "هو"
#                         to the next word whose letters are "فيها" (no vowel marks)
# Add "noref" after the reference to leave out the "(2:30)".
#   python quran_air_pressure_paper/expand_verses.py quran_air_pressure_paper/paper.md ...
import os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
V = {}
for line in open(os.path.join(HERE, "..", "tools", "verse_check", "quran-simple.txt"), encoding="utf-8"):
    if line.startswith("#") or "|" not in line:
        continue
    s, a, t = line.rstrip("\n").split("|", 2)
    t = t.replace("\u06DE ", "").replace("\u06E9", "").strip()
    # Tanzil puts the basmala (its first four words) before verse 1 of every sura;
    # it is part of the verse only in sura 1, so take it off the others.
    if a == "1" and s != "1" and t.startswith("\u0628\u0650\u0633\u0652\u0645\u0650 "):
        t = t.split(" ", 4)[4]
    V[(int(s), int(a))] = t

def letters(t):
    t = unicodedata.normalize("NFC", t)
    t = "".join(c for c in t if not (0x064B <= ord(c) <= 0x065F or ord(c) in (0x0670, 0x0640) or 0x06D6 <= ord(c) <= 0x06ED))
    return re.sub("[أإآٱ]", "ا", t).replace("ى", "ي")

def part(text, a, b, ref):
    w = text.split(" ")
    L = [letters(x) for x in w]
    try:
        i = L.index(letters(a))
        j = L.index(letters(b), i)
    except ValueError:
        sys.exit(f"{ref}: cannot find {a}..{b} in: {text}")
    return " ".join(w[i:j + 1])

def expand(m):
    s, a1, a2, rng, flag = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4), m.group(5)
    a2 = int(a2) if a2 else a1
    ref = f"{s}:{a1}" + (f"–{a2}" if a2 != a1 else "")
    for a in range(a1, a2 + 1):
        if (s, a) not in V:
            sys.exit(f"no verse {s}:{a}")
    text = " ۝ ".join(V[(s, a)] for a in range(a1, a2 + 1))
    if rng:
        x, y = rng.split("..")
        text = part(text, x.strip(), y.strip(), ref)
    return f"﴿{text}﴾" + ("" if flag else f" ({ref})")

pat = re.compile(r"\{\{Q (\d+):(\d+)(?:-(\d+))?(?: ([^}|]*?\.\.[^}|]*?))?( noref)?\}\}")
for f in sys.argv[1:]:
    src = open(f, encoding="utf-8").read()
    out, n = pat.subn(expand, src)
    left = re.findall(r"\{\{Q[^}]*\}\}", out)
    if left:
        sys.exit(f"{f}: placeholders not understood: {left[:5]}")
    open(f, "w", encoding="utf-8", newline="\n").write(out)
    print(f"{f}: {n} verses filled in")
