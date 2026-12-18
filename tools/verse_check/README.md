# Quran verse checker

`check_verses.py` checks every Quranic quotation written between ﴿ and ﴾ in the papers'
Markdown sources against the Quran text of the [Tanzil Project](https://tanzil.net).
Run it from the repository root before committing a paper:

```
python tools/verse_check/check_verses.py                         # every */paper*.md
python tools/verse_check/check_verses.py quran_earth_paper/*.md  # chosen files
```

It exits with status 1 when any quotation has different letters from the verse its
reference names.

## Writing quotations so they can be checked

Put the reference right after the closing ﴾. These forms are understood:

- `(21:30)`, `(79:30–33)`, `(21:30، 41:11)`, `(المؤمنون 23:12)`
- `[البقرة: 30]`, `[السجدة: 7 إلى 9]`, `[الحجر: 26 تا 28]`, `[الحجر: 29؛ ص: 72]`

A quotation may be part of a verse; `...` or `…` may join parts that are apart in the verse.
A quotation with no reference is listed, not checked.

## Reading the report

- **TEXT DIFFERS**: the letters differ from Tanzil. This is a real error: fix the quotation
  or its reference.
- **VOWEL MARKS ONLY** or **PAUSE MARKS ONLY**: the words are right but a mark differs.
  Quotations typed with vowel marks are compared with both Tanzil texts, Simple and Uthmani.
  Tanzil's Uthmani text leaves out the small meem written over a tanween read as "m" (iqlab)
  and types the hamza of لِءَادَمَ differently from some printed mushafs, so reports of
  those two kinds are not errors.

## The Tanzil texts

`quran-simple.txt` (Tanzil Simple, with pause marks) and `quran-uthmani.txt` (Tanzil Uthmani)
were downloaded from tanzil.net on 18 December 2026. They are used under Tanzil's terms,
which are in the header of each file: they are verbatim copies and must not be changed.
`.gitattributes` stops Git from changing their line endings. Check tanzil.net/updates for
newer versions.
