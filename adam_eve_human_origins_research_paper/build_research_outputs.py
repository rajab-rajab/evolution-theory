from pathlib import Path
import html
import re
import unicodedata

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)
from reportlab.pdfbase.pdfmetrics import stringWidth
import arabic_reshaper


ROOT = Path(__file__).resolve().parent
DOCX_DIR = ROOT / "output" / "docx"
PDF_DIR = ROOT / "output" / "pdf"
DOCX_DIR.mkdir(parents=True, exist_ok=True)
PDF_DIR.mkdir(parents=True, exist_ok=True)

FILES = [
    ("en", ROOT / "adam-eve-human-origins-research-paper.md", False),
    ("ur", ROOT / "adam-eve-human-origins-research-paper-ur.md", True),
    ("ar", ROOT / "adam-eve-human-origins-research-paper-ar.md", True),
]

RTL_FONT = r"C:\Windows\Fonts\NotoNaskhArabic-Regular.ttf"
RTL_BOLD_FONT = r"C:\Windows\Fonts\NotoNaskhArabic-Bold.ttf"
LATIN_FONT = r"C:\Windows\Fonts\times.ttf"
LATIN_BOLD_FONT = r"C:\Windows\Fonts\timesbd.ttf"


def clean_inline(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = text.replace("`", "")
    return text.strip()


def parse_markdown(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("|") and re.search(r"\|\s*:?-+", lines[i + 1]):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                parts = [clean_inline(x.strip()) for x in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", x.replace(" ", "")) for x in parts):
                    rows.append(parts)
                i += 1
            blocks.append(("table", rows))
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            blocks.append(("h" + str(len(heading.group(1))), clean_inline(heading.group(2))))
            i += 1
            continue
        if line.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].startswith(">"):
                quote.append(re.sub(r"^>\s?", "", lines[i]))
                i += 1
            blocks.append(("quote", clean_inline(" ".join(quote))))
            continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i]):
                items.append(clean_inline(re.sub(r"^[-*]\s+", "", lines[i])))
                i += 1
            blocks.append(("bullets", items))
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                m = re.match(r"^(\d+)\.\s+(.*)$", lines[i])
                items.append((m.group(1), clean_inline(m.group(2))))
                i += 1
            blocks.append(("numbers", items))
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,3})\s+|^>|^[-*]\s+|^\d+\.\s+|^\|", lines[i]):
            para.append(lines[i].strip())
            i += 1
        blocks.append(("p", clean_inline(" ".join(para))))
    return blocks


def set_cell_shading(cell, fill="EDEDED"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_rtl(paragraph, rtl=True):
    p = paragraph._p
    p_pr = p.get_or_add_pPr()
    bidi = p_pr.find(qn("w:bidi"))
    if rtl and bidi is None:
        bidi = OxmlElement("w:bidi")
        p_pr.append(bidi)
    elif not rtl and bidi is not None:
        p_pr.remove(bidi)


def set_run_font(run, font_name, bold=False, size=12):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size)
    run.bold = bold


def add_docx(path: Path, blocks, rtl: bool):
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    body_font = "Noto Naskh Arabic" if rtl else "Times New Roman"
    for style_name in ["Normal", "Body Text"]:
        style = doc.styles[style_name]
        style.font.name = body_font
        style._element.rPr.rFonts.set(qn("w:eastAsia"), body_font)
        style.font.size = Pt(12 if rtl else 11)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.12

    for style_name, size in [("Title", 19), ("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 12)]:
        style = doc.styles[style_name]
        style.font.name = body_font
        style._element.rPr.rFonts.set(qn("w:eastAsia"), body_font)
        style.font.size = Pt(size if not rtl else size + 1)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)

    for kind, value in blocks:
        if kind == "h1":
            p = doc.add_paragraph(style="Title")
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.CENTER
            p.add_run(value)
            set_rtl(p, rtl)
        elif kind in {"h2", "h3"}:
            p = doc.add_paragraph(style="Heading 1" if kind == "h2" else "Heading 2")
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.keep_with_next = True
            p.add_run(value)
            set_rtl(p, rtl)
        elif kind == "p":
            p = doc.add_paragraph(style="Normal")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if not rtl else WD_ALIGN_PARAGRAPH.RIGHT
            p.add_run(value)
            set_rtl(p, rtl)
        elif kind == "quote":
            p = doc.add_paragraph(style="Normal")
            p.paragraph_format.left_indent = Inches(0.35)
            p.paragraph_format.right_indent = Inches(0.35)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(value)
            run.italic = True
            set_run_font(run, body_font, size=11)
            set_rtl(p, rtl)
        elif kind == "bullets":
            for item in value:
                p = doc.add_paragraph(style="List Bullet")
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.LEFT
                p.add_run(item)
                set_rtl(p, rtl)
        elif kind == "numbers":
            for number, item in value:
                p = doc.add_paragraph(style="List Number")
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.LEFT
                p.add_run(item)
                set_rtl(p, rtl)
        elif kind == "table":
            rows = value
            table = doc.add_table(rows=len(rows), cols=len(rows[0]))
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            table.style = "Table Grid"
            for r_idx, row in enumerate(rows):
                for c_idx, cell_value in enumerate(row):
                    cell_obj = table.cell(r_idx, c_idx)
                    cell_obj.text = ""
                    cell_obj.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                    p = cell_obj.paragraphs[0]
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if rtl else WD_ALIGN_PARAGRAPH.LEFT
                    p.add_run(cell_value)
                    set_rtl(p, rtl)
                    if r_idx == 0:
                        set_cell_shading(cell_obj)
                        for run in p.runs:
                            run.bold = True
                            set_run_font(run, body_font, bold=True, size=10)
            doc.add_paragraph()

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run("Research paper")
    set_rtl(footer, rtl)
    doc.save(path)


def rtl_visual(text: str) -> str:
    # ReportLab does not perform the Arabic bidi pass. Reorder directional
    # tokens while preserving Latin words, acronyms, and number sequences.
    token_re = re.compile(r"[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]+|[A-Za-z0-9]+(?:[.,%:/–—+\-][A-Za-z0-9]+)*|[^\u0600-\u06ff\u0750-\u077f\u08a0-\u08ffA-Za-z0-9]+")
    tokens = token_re.findall(text)
    groups = []
    ltr_group = []
    for token in tokens:
        if re.search(r"[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]", token):
            if ltr_group:
                groups.append((False, "".join(ltr_group)))
                ltr_group = []
            groups.append((True, token))
        else:
            ltr_group.append(token)
    if ltr_group:
        groups.append((False, "".join(ltr_group)))
    visual = []
    for is_rtl, token in reversed(groups):
        if is_rtl:
            visual.append(arabic_reshaper.reshape(token)[::-1])
        else:
            visual.append(token)
    return "".join(visual)


def register_pdf_fonts():
    pdfmetrics.registerFont(TTFont("TimesCustom", LATIN_FONT))
    pdfmetrics.registerFont(TTFont("TimesCustom-Bold", LATIN_BOLD_FONT))
    pdfmetrics.registerFont(TTFont("NaskhCustom", RTL_FONT))
    pdfmetrics.registerFont(TTFont("NaskhCustom-Bold", RTL_BOLD_FONT))


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("TimesCustom", 9)
    canvas.setFillColor(colors.grey)
    canvas.drawCentredString(LETTER[0] / 2, 0.38 * inch, str(doc.page))
    canvas.restoreState()


def pdf_text(text: str, rtl: bool) -> str:
    return html.escape(rtl_visual(text) if rtl else text)


def add_pdf(path: Path, blocks, rtl: bool):
    register_pdf_fonts()
    font = "NaskhCustom" if rtl else "TimesCustom"
    bold_font = "NaskhCustom-Bold" if rtl else "TimesCustom-Bold"
    styles = getSampleStyleSheet()
    title = ParagraphStyle("DocTitle", parent=styles["Title"], fontName=bold_font, fontSize=18 if rtl else 17, leading=24, alignment=TA_RIGHT if rtl else TA_CENTER, spaceAfter=18)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName=bold_font, fontSize=14 if rtl else 13, leading=19, alignment=TA_RIGHT if rtl else TA_LEFT, spaceBefore=10, spaceAfter=6, keepWithNext=True)
    h3 = ParagraphStyle("H3", parent=styles["Heading3"], fontName=bold_font, fontSize=12 if rtl else 11.5, leading=17, alignment=TA_RIGHT if rtl else TA_LEFT, spaceBefore=8, spaceAfter=4, keepWithNext=True)
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName=font, fontSize=10.4 if rtl else 10.2, leading=15 if rtl else 13.2, alignment=TA_RIGHT if rtl else TA_JUSTIFY, spaceAfter=7)
    quote = ParagraphStyle("Quote", parent=body, fontName=font, fontSize=10, leading=14, leftIndent=22, rightIndent=22, textColor=colors.HexColor("#333333"), spaceAfter=8)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=16, firstLineIndent=-9, alignment=TA_RIGHT if rtl else TA_LEFT, spaceAfter=3)
    story = []
    for kind, value in blocks:
        if kind == "h1":
            story.append(Paragraph(pdf_text(value, rtl), title))
        elif kind == "h2":
            story.append(Paragraph(pdf_text(value, rtl), h2))
        elif kind == "h3":
            story.append(Paragraph(pdf_text(value, rtl), h3))
        elif kind == "p":
            story.append(Paragraph(pdf_text(value, rtl), body))
        elif kind == "quote":
            story.append(Paragraph(pdf_text(value, rtl), quote))
        elif kind == "bullets":
            for item in value:
                marker = "• " if not rtl else "• "
                story.append(Paragraph(pdf_text(marker + item, rtl), bullet))
        elif kind == "numbers":
            for number, item in value:
                story.append(Paragraph(pdf_text(f"{number}. {item}", rtl), bullet))
        elif kind == "table":
            data = [[Paragraph(pdf_text(cell, rtl), body) for cell in row] for row in value]
            table = Table(data, repeatRows=1, hAlign="RIGHT" if rtl else "LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDEDED")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8B8B8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([Spacer(1, 4), table, Spacer(1, 8)])
    doc = SimpleDocTemplate(str(path), pagesize=LETTER, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.65 * inch, bottomMargin=0.6 * inch, title="Research paper")
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


def main():
    for code, source, rtl in FILES:
        blocks = parse_markdown(source)
        docx_path = DOCX_DIR / f"adam-eve-human-origins-research-paper-{code}.docx"
        pdf_path = PDF_DIR / f"adam-eve-human-origins-research-paper-{code}.pdf"
        add_docx(docx_path, blocks, rtl)
        add_pdf(pdf_path, blocks, rtl)
        print(docx_path)
        print(pdf_path)


if __name__ == "__main__":
    main()
