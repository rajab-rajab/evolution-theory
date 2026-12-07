// Build the journal submission .docx from paper/manuscript_DBA.md.
// Journal layout: double spacing, line numbers, page numbers, editable
// tables without shading, no manual page breaks.
//   node paper/build_docx.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, BorderStyle, AlignmentType, Footer, PageNumber, LevelFormat,
  LineNumberRestartFormat,
} = require("docx");

const SRC = path.join(__dirname, "manuscript_DBA.md");
const OUT = path.join(__dirname, "manuscript_DBA.docx");
const FONT = "Times New Roman";
const BODY = 24;            // 12 pt
const TABLE = 20;           // 10 pt
const PAGE_W = 11906, MARGIN = 1440, TEXT_W = PAGE_W - 2 * MARGIN;   // A4, 1-inch margins

// inline **bold** and `code`
function runs(text, size = BODY, bold = false) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, size, bold }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), font: FONT, size, bold: true }));
    else out.push(new TextRun({ text: t.slice(1, -1), font: "Courier New", size, bold }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, size, bold }));
  return out;
}

const DOUBLE = { line: 480, before: 0, after: 0 };
const para = (text, opts = {}) => new Paragraph({ children: runs(text), spacing: DOUBLE, ...opts });

function table(rows) {
  const cells = rows.map(r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim()));
  const header = cells[0], body = cells.slice(2);
  const n = header.length;
  // column widths in proportion to the longest text in each column (min 900 dxa)
  const len = header.map((_, i) => Math.max(...[header, ...body].map(r => (r[i] || "").length), 4));
  const total = len.reduce((a, b) => a + b, 0);
  let widths = len.map(l => Math.max(900, Math.round(TEXT_W * l / total)));
  const scale = TEXT_W / widths.reduce((a, b) => a + b, 0);
  widths = widths.map(w => Math.floor(w * scale));
  widths[n - 1] += TEXT_W - widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const row = (r, isHead) => new TableRow({
    tableHeader: isHead,
    children: r.map((c, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA }, borders,
      margins: { top: 40, bottom: 40, left: 80, right: 80 },
      children: [new Paragraph({ children: runs(c, TABLE, isHead), spacing: { line: 240 } })],
    })),
  });
  return new Table({
    width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: widths,
    rows: [row(header, true), ...body.map(r => row(r, false))],
  });
}

const lines = fs.readFileSync(SRC, "utf8").split(/\r?\n/);
const children = [];
let i = 0, numberedList = 0;
while (i < lines.length) {
  const line = lines[i];
  if (!line.trim()) { i++; continue; }
  if (line.startsWith("|")) {                         // pipe table
    const rows = [];
    while (i < lines.length && lines[i].startsWith("|")) rows.push(lines[i++]);
    children.push(table(rows));
    children.push(new Paragraph({ children: [], spacing: { line: 240 } }));
    continue;
  }
  if (line.startsWith("$$")) {                        // the one display formula
    children.push(new Paragraph({
      alignment: AlignmentType.CENTER, spacing: DOUBLE,
      children: [new TextRun({ text: "Δ = (x̄WE + x̄EW − x̄WW − x̄EE) / 2,   " +
        "SE(Δ) = ½ √(Σᵢ sᵢ² / nᵢ)", font: FONT, size: BODY, italics: true })],
    }));
    i++; continue;
  }
  let m;
  if ((m = line.match(/^# (.*)/))) {
    children.push(new Paragraph({ heading: HeadingLevel.TITLE, children: runs(m[1], 32, true), spacing: DOUBLE }));
  } else if ((m = line.match(/^## (.*)/))) {
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(m[1], 28, true), spacing: DOUBLE }));
  } else if ((m = line.match(/^### (.*)/))) {
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(m[1], BODY, true), spacing: DOUBLE }));
  } else if ((m = line.match(/^- (.*)/))) {
    children.push(new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: runs(m[1]), spacing: DOUBLE }));
  } else if ((m = line.match(/^(\d+)\. (.*)/))) {
    if (m[1] === "1") numberedList++;               // each list restarts at 1
    children.push(new Paragraph({
      numbering: { reference: "numbers", level: 0, instance: numberedList },
      children: runs(m[2]), spacing: DOUBLE,
    }));
  } else {
    children.push(para(line));
  }
  i++;
}

const doc = new Document({
  creator: "Rajab Ali Baig",
  title: "An individual-based evolution model for teaching",
  styles: {
    default: { document: { run: { font: FONT, size: BODY } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 32, bold: true },
        paragraph: { spacing: { before: 0, after: 240 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 240, after: 0 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: BODY, bold: true }, paragraph: { spacing: { before: 120, after: 0 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: {
      page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } },
      lineNumbers: { countBy: 1, restart: LineNumberRestartFormat.CONTINUOUS },
    },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 })] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(OUT, buf); console.log("wrote", OUT, buf.length, "bytes"); });
