// Build the paper from creation_paper/paper.md into .docx and .txt.
//   node creation_paper/build.js
// Then make the PDF with LibreOffice:
//   "C:\Program Files\LibreOffice\program\soffice.exe" --headless --convert-to pdf <docx>
// Markdown handled: "# " title, "%% " centred subtitle lines, "## " and "### "
// headings, paragraphs, "- " bullets, "1. " numbered items, "> " quotations,
// "|" tables, **bold**, *italic*, and 10^-36 style powers.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, AlignmentType, Footer, PageNumber, ShadingType,
} = require("docx");

const NAME = "From_Creation_of_the_Universe_to_Adam_and_Eve_Research_Paper";
const SRC = path.join(__dirname, "paper.md");
const ROOT = path.join(__dirname, "..");
const FONT = "Times New Roman";
const BODY = 24, TABLE = 19;
const PAGE_W = 11906, MARGIN = 1300, TEXT_W = PAGE_W - 2 * MARGIN;

const lines = fs.readFileSync(SRC, "utf8").replace(/\r/g, "").split("\n");

// ---- inline formatting -------------------------------------------------
function runs(text, opt = {}) {
  const size = opt.size || BODY;
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|10\^-?\d+)/g;
  let last = 0, m;
  const push = (t, o = {}) => out.push(new TextRun({ text: t, font: FONT, size,
    bold: o.bold || opt.bold, italics: o.italics || opt.italics, superScript: o.sup }));
  while ((m = re.exec(text))) {
    if (m.index > last) push(text.slice(last, m.index));
    const t = m[0];
    if (t.startsWith("**")) push(t.slice(2, -2), { bold: true });
    else if (t.startsWith("*")) push(t.slice(1, -1), { italics: !opt.italics });
    else { push("10"); push(t.slice(3).replace("-", "\u2212"), { sup: true }); }
    last = m.index + t.length;
  }
  if (last < text.length) push(text.slice(last));
  return out;
}
const plain = (t) => t.replace(/\*\*([^*]+)\*\*/g, "$1").replace(/\*([^*]+)\*/g, "$1");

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
  if (l.startsWith("> ")) { blocks.push({ k: "quote", t: l.slice(2) }); i++; continue; }
  if (l.startsWith("- ")) { blocks.push({ k: "bullet", t: l.slice(2) }); i++; continue; }
  const num = l.match(/^(\d+)\. (.*)$/);
  if (num) { blocks.push({ k: "num", n: num[1], t: num[2] }); i++; continue; }
  let t = l; i++;
  while (i < lines.length && lines[i].trim() && !/^(#|%%|\||> |- |\d+\. )/.test(lines[i])) t += " " + lines[i++];
  blocks.push({ k: "p", t });
}

// ---- docx ----------------------------------------------------------------
const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };
const children = [];
for (const b of blocks) {
  switch (b.k) {
    case "title":
      children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 240 },
        children: runs(b.t, { size: 34, bold: true }) })); break;
    case "sub":
      children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
        children: runs(b.t, { size: 24, italics: true }) })); break;
    case "h2":
      children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 360, after: 160 },
        keepNext: true, children: runs(b.t, { size: 28, bold: true }) })); break;
    case "h3":
      children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120 },
        keepNext: true, children: runs(b.t, { size: 25, bold: true }) })); break;
    case "p":
      children.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 140, line: 288 },
        children: runs(b.t) })); break;
    case "quote":
      children.push(new Paragraph({ indent: { left: 720, right: 720 }, spacing: { after: 140, line: 276 },
        children: runs(b.t, { italics: true }) })); break;
    case "bullet":
      children.push(new Paragraph({ indent: { left: 567, hanging: 283 }, spacing: { after: 80, line: 276 },
        children: [new TextRun({ text: "\u2022\t", font: FONT, size: BODY }), ...runs(b.t)],
        tabStops: [{ type: "left", position: 567 }] })); break;
    case "num":
      children.push(new Paragraph({ indent: { left: 567, hanging: 425 }, spacing: { after: 80, line: 276 },
        children: [new TextRun({ text: b.n + ".\t", font: FONT, size: BODY }), ...runs(b.t)],
        tabStops: [{ type: "left", position: 567 }] })); break;
    case "table": {
      const ncol = b.rows[0].length;
      const lens = Array(ncol).fill(0);
      for (const r of b.rows) r.forEach((c, j) => { lens[j] = Math.max(lens[j], Math.min(plain(c).length, 60)); });
      const tot = lens.reduce((a, x) => a + x, 0);
      const widths = lens.map((x) => Math.max(900, Math.round((TEXT_W * x) / tot)));
      const scale = TEXT_W / widths.reduce((a, x) => a + x, 0);
      const w = widths.map((x) => Math.floor(x * scale));
      children.push(new Table({
        width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w,
        rows: b.rows.map((r, ri) => new TableRow({ tableHeader: ri === 0, cantSplit: true,
          children: r.map((c, j) => new TableCell({ borders, width: { size: w[j], type: WidthType.DXA },
            margins: { top: 40, bottom: 40, left: 80, right: 80 },
            shading: ri === 0 ? { type: ShadingType.CLEAR, fill: "E3E8EF", color: "auto" } : undefined,
            children: [new Paragraph({ children: runs(c, { size: TABLE, bold: ri === 0 }) })] })) })),
      }));
      children.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
      break;
    }
  }
}

const doc = new Document({
  creator: "Rajab Baig",
  title: plain(blocks[0].t),
  styles: { default: { document: { run: { font: FONT, size: BODY } } } },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 },
      margin: { top: 1300, bottom: 1300, left: MARGIN, right: MARGIN } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children,
  }],
});
Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(path.join(ROOT, NAME + ".docx"), buf);
  console.log("wrote", NAME + ".docx");
});

// ---- txt (same layout as the other papers' .txt files) -------------------
const W = 90, RULE = "=".repeat(W);
function wrap(text, indent = "", first = indent) {
  const words = text.split(/\s+/); const out = []; let cur = first;
  for (const w of words) {
    if (cur.trim() && (cur + w).length > W) { out.push(cur.replace(/\s+$/, "")); cur = indent; }
    cur += w + " ";
  }
  if (cur.trim()) out.push(cur.replace(/\s+$/, ""));
  return out;
}
const center = (t) => " ".repeat(Math.max(0, Math.floor((W - t.length) / 2))) + t;
const txt = [];
for (const b of blocks) {
  const t = plain(b.t || "");
  switch (b.k) {
    case "title": txt.push(RULE, "", center(t), ""); break;
    case "sub": wrap(t).forEach((x) => txt.push(center(x))); txt.push(""); break;
    case "h2": if (txt[txt.length - 1] !== RULE) txt.push("", RULE); else txt.push(""); txt.push(t, RULE, ""); break;
    case "h3": txt.push(t, "-".repeat(t.length), ""); break;
    case "p": txt.push(...wrap(t), ""); break;
    case "quote": txt.push(...wrap(t, "      "), ""); break;
    case "bullet": txt.push(...wrap(t, "    ", "  - ")); break;
    case "num": txt.push(...wrap(t, "     ", ("  " + b.n + ". ").padStart(5))); break;
    case "table": {
      for (const r of b.rows) {
        const cells = r.map(plain);
        txt.push(...wrap(cells.join("  |  "), "      ", "  * "));
      }
      txt.push(""); break;
    }
  }
  if ((b.k === "bullet" || b.k === "num")) {
    const nxt = blocks[blocks.indexOf(b) + 1];
    if (!nxt || (nxt.k !== b.k)) txt.push("");
  }
  if (b.k === "sub" && blocks[blocks.indexOf(b) + 1].k !== "sub") txt.push(RULE, "");
}
fs.writeFileSync(path.join(ROOT, NAME + ".txt"), txt.join("\r\n") + "\r\n", "utf8");
console.log("wrote", NAME + ".txt");
