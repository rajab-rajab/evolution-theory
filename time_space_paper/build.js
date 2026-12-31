// Build the paper on time and space from Markdown into docx and txt.
//   node time_space_paper/build.js        English  (paper.md)
//   node time_space_paper/build.js ur     Urdu     (paper_ur.md)
//   node time_space_paper/build.js ar     Arabic   (paper_ar.md)
// Then make the PDF with LibreOffice:
//   "C:\Program Files\LibreOffice\program\soffice.exe" --headless --convert-to pdf <docx>
// Markdown handled: "# " title, "%% " centred subtitle lines, "## " and "### "
// headings, paragraphs, "- " bullets, "1. " numbered items, "> " quotations,
// "![caption](file.png)" figures (full text width, caption below),
// "|" tables, **bold**, *italic*, 10^-36 style powers and one-letter powers such as 2^k.
// Urdu and Arabic are right-to-left; Latin words inside them (names, species,
// references) are set as left-to-right runs in Times New Roman.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, AlignmentType, Footer, PageNumber, ShadingType, ImageRun,
} = require("docx");

const BASE = "Time_and_Space_Research_Paper";
const LANGS = {
  en: { src: "paper.md", name: BASE, rtl: false, font: "Times New Roman", body: 24, line: 288, numSep: ".", scale: 1 },
  ur: { src: "paper_ur.md", name: BASE + "_Urdu", rtl: true, font: "Jameel Noori Nastaleeq", body: 28, line: 400, numSep: "\u06D4", scale: 1.15 },
  ar: { src: "paper_ar.md", name: BASE + "_Arabic", rtl: true, font: "Amiri", body: 26, line: 336, numSep: "-", scale: 1.1 },
};
const L = LANGS[process.argv[2] || "en"];
if (!L) throw new Error("language must be en, ur or ar");
const SRC = path.join(__dirname, L.src);
const ROOT = __dirname;   // the outputs are written beside the source
const LATIN = "Times New Roman";
const BODY = L.body, TABLE = Math.round(19 * L.scale);
const PAGE_W = 11906, MARGIN = 1300, TEXT_W = PAGE_W - 2 * MARGIN;
const ARABIC_RE = /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/;

const lines = fs.readFileSync(SRC, "utf8").replace(/^\uFEFF/, "").replace(/\r/g, "").split("\n");

// ---- inline formatting -------------------------------------------------
// Split a piece of right-to-left text into Latin (LTR) and other (RTL) parts.
const AR_RUN = /[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿](?:[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿\s0-9:.!"'\-–]*[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿])?/g;
// In right-to-left text an en dash splits a number range, so "32:8–9" would show as "9–32:8".
// Wrap such ranges in a left-to-right isolate (LRI ... PDI) so they keep their order without affecting the text around them.
// A verse reference is wrapped together with its brackets, "(7:64)", so that LibreOffice cannot move the closing bracket to the next line.
// All-English references are left alone.
const ltrRanges = (t) => (L.rtl && (ARABIC_RE.test(t) || !/[A-Za-z]{3}/.test(t))
  ? t.replace(/\(\d+:\d[\d:.,–]*\)|\d[\d:.,]*–\d(?:[\d:.,]*\d)?/g, (m) => "\u2066" + m.replace(/–/g, "\u2060–\u2060") + "\u2069") : t);   // word joiners: no line break inside a range
function scriptParts(t) {
  // English paper: Arabic passages (Quran verses, hadith) are set right-to-left in Amiri.
  if (!L.rtl) {
    // Keep the reference after a verse, "(53:45–46)", in left-to-right order and in one piece.
    t = t.replace(/(﴾\s*)(\(\d+:\d[\d:.,–]*\))/g, (m, a, b) => a + "\u2066" + b.replace(/–/g, "\u2060–\u2060") + "\u2069");   // word joiners: no line break inside a range
    const out = []; let last = 0, m;
    AR_RUN.lastIndex = 0;
    while ((m = AR_RUN.exec(t))) {
      if (m.index > last) out.push({ t: t.slice(last, m.index), rtl: false });
      out.push({ t: m[0], rtl: true, font: "Amiri" });
      last = m.index + m[0].length;
    }
    if (last < t.length) out.push({ t: t.slice(last), rtl: false });
    return out;
  }
  const out = [];
  // Quranic text between ornate brackets, and Arabic hadith text between «», is set in a Naskh font (Amiri).
  if (/[﴾﴿«]/.test(t)) {
    for (const piece of t.split(/(﴿[^﴾]*﴾|«[^»]*»)/)) {
      if (!piece) continue;
      if (piece.startsWith("﴿") || piece.startsWith("«")) out.push({ t: piece, rtl: true, font: "Amiri" });
      else out.push(...scriptParts(piece));
    }
    return out;
  }
  // An all-English bracket, such as "(Crick, 1970)" or "(1000 Genomes Project Consortium, 2015)", and an
  // all-English table cell with ";" in it are kept in one piece, brackets included, written left to right.
  const LTR_PIECE = /(\((?:\d+ )?[A-Za-z\u00C0-\u024F][^()\u0600-\u06FF]*\)|^[A-Z]{3}, [^()\u0600-\u06FF]*;[^()\u0600-\u06FF]*$)/;
  if (LTR_PIECE.test(t)) {
    t.split(LTR_PIECE).forEach((q, i) => {
      if (q) out.push(...(i % 2 ? [{ t: "\u200F\u200E" + (q.length < 24 ? q.replace(/ /g, "\u00a0") : q) + "\u200E", rtl: false }] : scriptParts(q)));
    });
    return out;
  }
  // A Latin word before an opening bracket must not draw the bracket to its own side. (Not in the English
  // references, where the bracket holds only the year.)
  t = t.replace(/([A-Za-z0-9])( \((?!\d{4}\)\. [A-Z]))/g, "$1\u200F$2");
  const re = /[A-Za-z\u00C0-\u024F][A-Za-z\u00C0-\u024F0-9 .,;:'’&\/\-–]*[A-Za-z\u00C0-\u024F0-9.]|[A-Za-z]/g;
  let last = 0, m;
  while ((m = re.exec(t))) {
    if (m.index > last) out.push({ t: t.slice(last, m.index), rtl: true });
    out.push({ t: m[0], rtl: false });
    last = m.index + m[0].length;
  }
  if (last < t.length) out.push({ t: t.slice(last), rtl: true });
  return out;
}
// In Urdu, a list of references such as "7:57؛ 15:22" is hard to read: Nastaleeq draws the Arabic
// semicolon almost like a colon and its space is very narrow, so the references seem to run together.
// Set each separator between two numbers in Amiri, whose semicolon and space are clear.
function refSeps(p) {
  if (!p.rtl || p.font) return [p];
  return p.t.split(/(?<=\d\u2069?)(\u061b\s+)(?=\u2066?\d)/)
    .map((t, i) => (i % 2 ? { t, rtl: true, font: "Amiri" } : { t, rtl: true })).filter((q) => q.t);
}
// A formula inside right-to-left text, such as "3 ÷ N" or "(1 − p)^N", would show in reverse order.
// It is kept in one piece, written left to right, between isolates.
const TERM = "(?:\\d[\\d,.]*\\d|\\d|[A-Za-z](?![A-Za-z]))";
const MATH = `\\(?${TERM}(?: [=÷×−+±] \\(?${TERM}\\)?(?:\\^(?:-?\\d+|[A-Za-z](?![A-Za-z])))?)+`;
function runs(text, opt = {}) {
  const size = opt.size || BODY;
  const out = [];
  const re = new RegExp("(\\*\\*\\*[^*]+\\*\\*\\*|\\*\\*(?:[^*]|\\*[^*]+\\*)+\\*\\*|\\*[^*]+\\*"
    + (L.rtl ? "|" + MATH : "") + "|10\\^-?\\d+|\\^[a-zA-Z](?![a-zA-Z]))", "g");
  let last = 0, m;
  const push = (t, o = {}) => {
    for (const p of scriptParts(ltrRanges(t)).flatMap(refSeps)) {
      const f = p.font || (p.rtl ? L.font : LATIN);
      out.push(new TextRun({ text: p.t, font: { ascii: f, hAnsi: f, cs: f },
        size: p.rtl ? size : Math.round(size / L.scale), sizeComplexScript: L.rtl ? size : Math.round(size * 1.2),
        bold: o.bold || opt.bold, boldComplexScript: o.bold || opt.bold,
        italics: (o.italics !== undefined ? o.italics : opt.italics) && !p.rtl, superScript: o.sup, rightToLeft: p.rtl }));
    }
  };
  while ((m = re.exec(text))) {
    if (m.index > last) push(text.slice(last, m.index));
    // A bracket that closes after a formula but opened before it belongs to the text around it.
    if (L.rtl && / [=÷×−+±] /.test(m[0]) && m[0].endsWith(")") && !m[0].includes("(")) { m[0] = m[0].slice(0, -1); re.lastIndex--; }
    const t = m[0];
    if (t.startsWith("***")) push(t.slice(3, -3), { bold: true, italics: !opt.italics });
    else if (t.startsWith("**")) {
      // Bold text may hold *italic* parts, e.g. a species name inside a bold label.
      t.slice(2, -2).split(/(\*[^*]+\*)/).forEach((q) => q && (q.startsWith("*")
        ? push(q.slice(1, -1), { bold: true, italics: !opt.italics }) : push(q, { bold: true })));
    }
    else if (t.startsWith("*")) push(t.slice(1, -1), { italics: !opt.italics });
    else if (L.rtl && / [=÷×−+±] /.test(t)) {
      ("\u2066" + t.replace(/ /g, "\u00a0") + "\u2069").split(/(\^(?:-?\d+|[A-Za-z]))/).forEach((q) => q && out.push(new TextRun({
        text: q.replace("^", "").replace("-", "\u2212"), font: { ascii: LATIN, hAnsi: LATIN, cs: LATIN }, size: Math.round(size / L.scale),
        bold: opt.bold, superScript: q.startsWith("^") })));
    }
    else if (t.startsWith("^")) push(t.slice(1), { sup: true });
    else if (L.rtl) { push("⁦10"); push(t.slice(3).replace("-", "−") + "⁩", { sup: true }); }
    else { push("10"); push(t.slice(3).replace("-", "\u2212"), { sup: true }); }
    last = m.index + t.length;
  }
  if (last < text.length) push(text.slice(last));
  return out;
}
const plain = (t) => t.replace(/\*\*\*([^*]+)\*\*\*/g, "$1").replace(/\*\*((?:[^*]|\*[^*]+\*)+)\*\*/g, "$1").replace(/\*([^*]+)\*/g, "$1");

// ---- block parsing -----------------------------------------------------
const blocks = [];
for (let i = 0; i < lines.length; ) {
  const l = lines[i];
  if (!l.trim()) { i++; continue; }
  if (l.startsWith("# ")) { blocks.push({ k: "title", t: l.slice(2) }); i++; continue; }
  if (l.startsWith("%% ")) { blocks.push({ k: "sub", t: l.slice(3) }); i++; continue; }
  if (l.startsWith("### ")) { blocks.push({ k: "h3", t: l.slice(4) }); i++; continue; }
  if (l.startsWith("## ")) { blocks.push({ k: "h2", t: l.slice(3) }); i++; continue; }
  if (l.startsWith("|")) {
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) {
      const cells = lines[i].trim().slice(1, -1).split("|").map((c) => c.trim());
      if (!cells.every((c) => /^-+$/.test(c))) rows.push(cells);
      i++;
    }
    blocks.push({ k: "table", rows }); continue;
  }
  const fig = l.match(/^!\[(.*)\]\((.+)\)$/);
  if (fig) { blocks.push({ k: "fig", t: fig[1], file: fig[2] }); i++; continue; }
  if (l.startsWith("> ")) { blocks.push({ k: "quote", t: l.slice(2) }); i++; continue; }
  if (l.startsWith("- ")) { blocks.push({ k: "bullet", t: l.slice(2) }); i++; continue; }
  const num = l.match(/^(\d+)\. (.*)$/);
  if (num) { blocks.push({ k: "num", n: num[1], t: num[2] }); i++; continue; }
  let t = l; i++;
  while (i < lines.length && lines[i].trim() && !/^(#|%%|!\[|\||> |- |\d+\. )/.test(lines[i])) t += " " + lines[i++];
  blocks.push({ k: "p", t });
}

// ---- docx ----------------------------------------------------------------
const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };
// A paragraph is right-to-left if the language is and the text has Arabic letters
// (so an all-English reference stays left-to-right).
const isRtl = (t) => (L.rtl ? ARABIC_RE.test(t) : ARABIC_RE.test(t.trim().replace(/^«/, "").charAt(0)));
const just = (t) => (isRtl(t) || !L.rtl ? AlignmentType.JUSTIFIED : AlignmentType.LEFT);
const children = [];
for (const b of blocks) {
  const rtl = b.t !== undefined && isRtl(b.t);
  switch (b.k) {
    case "title":
      children.push(new Paragraph({ bidirectional: rtl, alignment: AlignmentType.CENTER, spacing: { before: 600, after: 240, line: L.line },
        children: runs(b.t, { size: Math.round(34 * L.scale), bold: true }) })); break;
    case "sub":
      children.push(new Paragraph({ bidirectional: rtl, alignment: AlignmentType.CENTER, spacing: { after: 200, line: L.line },
        children: runs(b.t, { size: BODY, italics: !L.rtl }) })); break;
    case "h2":
      children.push(new Paragraph({ bidirectional: rtl, heading: HeadingLevel.HEADING_1, spacing: { before: 360, after: 160 },
        keepNext: true, children: runs(b.t, { size: Math.round(28 * L.scale), bold: true }) })); break;
    case "h3":
      children.push(new Paragraph({ bidirectional: rtl, heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120 },
        keepNext: true, children: runs(b.t, { size: Math.round(25 * L.scale), bold: true }) })); break;
    case "p":
      children.push(new Paragraph({ keepNext: b.t.length < 250 && ((n) => n === "table" || (/:\**$/.test(b.t) && /^(bullet|num|quote)$/.test(n)))((blocks[blocks.indexOf(b) + 1] || {}).k),   // a short lead-in stays with its table or list
        bidirectional: rtl, alignment: just(b.t), spacing: { after: 140, line: L.line },
        children: runs(b.t) })); break;
    case "fig": {
      const data = fs.readFileSync(path.join(__dirname, b.file));
      const wpx = Math.floor(TEXT_W / 15);                       // text width in pixels (15 twips each)
      const hpx = Math.round((wpx * data.readUInt32BE(20)) / data.readUInt32BE(16));   // PNG height / width
      children.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 100 },
        children: [new ImageRun({ type: "png", data, transformation: { width: wpx, height: hpx },
          altText: { title: plain(b.t), description: plain(b.t), name: path.basename(b.file) } })] }));
      children.push(new Paragraph({ bidirectional: rtl, alignment: AlignmentType.CENTER, spacing: { after: 200, line: L.rtl ? 320 : 260 },
        children: runs(b.t, { size: Math.round(21 * L.scale) }) })); break;
    }
    case "quote":
      children.push(new Paragraph({ bidirectional: rtl, alignment: just(b.t), indent: { left: 720, right: 720 },
        spacing: { after: 140, line: L.line }, children: runs(b.t, { italics: !L.rtl }) })); break;
    case "bullet":
      children.push(new Paragraph({ bidirectional: rtl, alignment: just(b.t), indent: { start: 567, hanging: 283 },
        spacing: { after: 80, line: L.line },
        children: [new TextRun({ text: "\u2022\t", font: LATIN, size: BODY }), ...runs(b.t)],
        tabStops: [{ type: rtl ? "right" : "left", position: 567 }] })); break;
    case "num":
      children.push(new Paragraph({ bidirectional: rtl, alignment: just(b.t), indent: { start: 567, hanging: 425 },
        spacing: { after: 80, line: L.line },
        children: [...runs(b.n + (rtl ? L.numSep : ".")), new TextRun({ text: "\t", size: BODY }), ...runs(b.t)],
        tabStops: [{ type: rtl ? "right" : "left", position: 567 }] })); break;
    case "table": {
      const ncol = b.rows[0].length;
      const lens = Array(ncol).fill(0);
      for (const r of b.rows) r.forEach((c, j) => { lens[j] = Math.max(lens[j], Math.min(plain(c).length, 60)); });
      const tot = lens.reduce((a, x) => a + x, 0);
      const widths = lens.map((x) => Math.max(1150, Math.round((TEXT_W * x) / tot)));
      const scale = TEXT_W / widths.reduce((a, x) => a + x, 0);
      const w = widths.map((x) => Math.floor(x * scale));
      const tRtl = L.rtl && b.rows.some((r) => r.some((c) => ARABIC_RE.test(c)));
      const rows = tRtl ? b.rows.map((r) => [...r].reverse()) : b.rows;
      if (tRtl) w.reverse();
      children.push(new Table({
        width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w,
        rows: rows.map((r, ri) => new TableRow({ tableHeader: ri === 0, cantSplit: true,
          children: r.map((c, j) => new TableCell({ borders, width: { size: w[j], type: WidthType.DXA },
            margins: { top: 40, bottom: 40, left: 80, right: 80 },
            shading: ri === 0 ? { type: ShadingType.CLEAR, fill: "E3E8EF", color: "auto" } : undefined,
            children: [new Paragraph({ bidirectional: L.rtl || isRtl(c), alignment: L.rtl || isRtl(c) ? AlignmentType.START : undefined,
              spacing: { line: L.rtl ? 300 : 240 }, children: runs(c, { size: TABLE, bold: ri === 0 }) })] })) })),
      }));
      children.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
      break;
    }
  }
}

const doc = new Document({
  creator: "Rajab Baig",
  title: plain(blocks[0].t),
  styles: { default: { document: { run: { font: { ascii: L.font, hAnsi: L.font, cs: L.font }, size: BODY, sizeComplexScript: BODY } } } },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 },
      margin: { top: 1300, bottom: 1300, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: LATIN, size: 20 })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(path.join(ROOT, L.name + ".docx"), buf);
  console.log("wrote", L.name + ".docx");
});

// ---- txt -------------------------------------------------------------------
// English: the same 90-column layout as the other papers' .txt files.
// Urdu/Arabic: one line per paragraph (as in the other _Urdu.txt files), since
// a fixed column width does not suit right-to-left text in plain-text editors.
const W = 90, RULE = "=".repeat(W);
function wrap(text, indent = "", first = indent) {
  if (L.rtl) return [first.trim() ? first + text : text];
  const words = text.split(/\s+/); const out = []; let cur = first;
  for (const w of words) {
    if (cur.trim() && (cur + w).length > W) { out.push(cur.replace(/\s+$/, "")); cur = indent; }
    cur += w + " ";
  }
  if (cur.trim()) out.push(cur.replace(/\s+$/, ""));
  return out;
}
const center = (t) => (L.rtl ? t : " ".repeat(Math.max(0, Math.floor((W - t.length) / 2))) + t);
const txt = [];
for (let bi = 0; bi < blocks.length; bi++) {
  const b = blocks[bi], nxt = blocks[bi + 1];
  const t = plain(b.t || "").replace(/10\^(-?\d+)/g, "10^$1")
    .replace(new RegExp(L.rtl ? MATH : "$^", "g"), "\u2066$&\u2069");
  switch (b.k) {
    case "title": txt.push(RULE, "", center(t), ""); break;
    case "sub": wrap(t).forEach((x) => txt.push(center(x))); txt.push(""); break;
    case "h2": if (txt[txt.length - 1] !== RULE) txt.push("", RULE); else txt.push(""); txt.push(t, RULE, ""); break;
    case "h3": txt.push(t, "-".repeat(L.rtl ? 30 : t.length), ""); break;
    case "p": txt.push(...wrap(t), ""); break;
    case "fig": txt.push(...wrap("[" + t + " " + b.file + "]"), ""); break;
    case "quote": txt.push(...wrap(t, "      "), ""); break;
    case "bullet": txt.push(...wrap(t, "    ", "  - ")); break;
    case "num": txt.push(...wrap(t, "     ", ("  " + b.n + (L.rtl ? L.numSep : ".") + " ").padStart(5))); break;
    case "table":
      for (const r of b.rows) {
        const cells = r.map(plain);
        if (L.rtl) txt.push(cells.join("\t"));
        else txt.push(...wrap(cells.join("  |  "), "      ", "  * "));
      }
      txt.push(""); break;
  }
  if ((b.k === "bullet" || b.k === "num") && (!nxt || nxt.k !== b.k)) txt.push("");
  if (b.k === "sub" && nxt.k !== "sub") txt.push(RULE, "");
}
fs.writeFileSync(path.join(ROOT, L.name + ".txt"), (L.rtl ? "\uFEFF" : "") + txt.join("\r\n") + "\r\n", "utf8");
console.log("wrote", L.name + ".txt");
