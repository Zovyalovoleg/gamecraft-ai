"""Спільний рендерер документів (DOCX та PDF) для звітів GameCraft AI."""
from __future__ import annotations

import os

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageTemplate,
                                PageBreak, Paragraph, Spacer, Table, TableStyle)

UNIVERSITY = "ПВНЗ «Європейський університет»"
DEPARTMENT = "Кафедра інформаційних технологій"
DISCIPLINE = ("Проєктування інформаційних систем "
              "та технологія штучного інтелекту")
STUDENT = "Зав’ялов Олег"
GROUP = "242/1"
TEACHER = "Микола Бойко"
CITY_YEAR = "Київ — 2026"
PROJECT = "GameCraft AI"

# ─────────────────────────── DOCX ───────────────────────────

def docx_document() -> Document:
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(14)
    st.paragraph_format.line_spacing = 1.5
    st.paragraph_format.space_after = Pt(0)
    st.paragraph_format.first_line_indent = Cm(1.25)
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    sec = doc.sections[0]
    sec.left_margin = Cm(3)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    return doc


def _docx_center(doc, text, size=14, bold=False, space_after=0, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return p


def docx_title_page(doc: Document, work_no: str, topic: str, kind: str = "Практична робота"):
    for _ in range(2):
        doc.add_paragraph()
    _docx_center(doc, "МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ", 13)
    _docx_center(doc, UNIVERSITY, 13, bold=True)
    _docx_center(doc, DEPARTMENT, 13)
    for _ in range(5):
        doc.add_paragraph()
    _docx_center(doc, f"{kind} № {work_no}", 14)
    _docx_center(doc, f"з дисципліни «{DISCIPLINE}»", 14)
    for _ in range(2):
        doc.add_paragraph()
    _docx_center(doc, f"Тема: {topic}", 14, bold=True)
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = p.add_run(f"Виконав: студент групи {GROUP}\n{STUDENT}\n\n"
                  f"Перевірив: {TEACHER}")
    r.font.size = Pt(13)
    for _ in range(5):
        doc.add_paragraph()
    _docx_center(doc, CITY_YEAR, 13)
    doc.add_page_break()


def docx_h(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT if level > 1 else WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(14 if level == 1 else 13)
    return p


def docx_p(doc: Document, text: str, bold: bool = False, italic: bool = False):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    return p


def docx_li(doc: Document, items: list[str]):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.left_indent = Cm(1.25)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(it)
        r.font.size = Pt(14)


def docx_caption(doc: Document, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    r.font.size = Pt(12)
    r.italic = True


def docx_image(doc: Document, path: str, width_cm: float = 15.5):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.add_run().add_picture(path, width=Cm(width_cm))


def docx_table(doc: Document, header: list[str], rows: list[list[str]],
               widths: list[float] | None = None, font_size: int = 10):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(font_size)
        r.font.name = "Times New Roman"
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            r.font.size = Pt(font_size)
            r.font.name = "Times New Roman"
    if widths:
        total = sum(widths)
        if total > 16.4:
            widths = [w * 16.4 / total for w in widths]
        t.autofit = False
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    return t


# ─────────────────────────── PDF ───────────────────────────

_FONTS = {
    "TNR": r"C:\Windows\Fonts\times.ttf",
    "TNR-Bold": r"C:\Windows\Fonts\timesbd.ttf",
    "TNR-Italic": r"C:\Windows\Fonts\timesi.ttf",
    "TNR-BoldItalic": r"C:\Windows\Fonts\timesbi.ttf",
}
_registered = False


def _register_fonts():
    global _registered
    if _registered:
        return
    for name, path in _FONTS.items():
        pdfmetrics.registerFont(TTFont(name, path))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-Bold",
                                  italic="TNR-Italic", boldItalic="TNR-BoldItalic")
    _registered = True


def _styles():
    _register_fonts()
    ss = getSampleStyleSheet()
    return {
        "body": ParagraphStyle("body", parent=ss["BodyText"], fontName="TNR",
                               fontSize=12, leading=17, alignment=TA_JUSTIFY,
                               firstLineIndent=1.0 * cm, spaceAfter=4),
        "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontName="TNR-Bold",
                             fontSize=14, leading=19, alignment=TA_LEFT,
                             spaceBefore=12, spaceAfter=7, textColor=colors.black),
        "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName="TNR-Bold",
                             fontSize=12.5, leading=17, alignment=TA_LEFT,
                             spaceBefore=9, spaceAfter=5, textColor=colors.black),
        "li": ParagraphStyle("li", parent=ss["BodyText"], fontName="TNR",
                             fontSize=12, leading=16, alignment=TA_JUSTIFY,
                             leftIndent=0.9 * cm, bulletIndent=0.3 * cm, spaceAfter=2),
        "cap": ParagraphStyle("cap", parent=ss["BodyText"], fontName="TNR-Italic",
                              fontSize=10.5, leading=14, alignment=TA_CENTER,
                              spaceBefore=2, spaceAfter=10),
        "center": ParagraphStyle("center", parent=ss["BodyText"], fontName="TNR",
                                 fontSize=12, leading=16, alignment=TA_CENTER),
        "tc": ParagraphStyle("tc", parent=ss["BodyText"], fontName="TNR",
                             fontSize=8.6, leading=11, alignment=TA_LEFT),
        "tcc": ParagraphStyle("tcc", parent=ss["BodyText"], fontName="TNR-Bold",
                              fontSize=8.6, leading=11, alignment=TA_CENTER),
        "title": ParagraphStyle("title", parent=ss["Title"], fontName="TNR-Bold",
                                fontSize=16, leading=22, alignment=TA_CENTER),
        "sub": ParagraphStyle("sub", parent=ss["BodyText"], fontName="TNR",
                              fontSize=13, leading=18, alignment=TA_CENTER),
    }


def pdf_build(path: str, blocks: list[tuple], header_text: str = ""):
    _register_fonts()
    st = _styles()

    def on_page(canv, doc_):
        canv.saveState()
        if doc_.page > 1:
            canv.setFont("TNR", 9)
            canv.setFillColor(colors.HexColor("#5b6b7b"))
            canv.drawString(3 * cm, A4[1] - 1.15 * cm, header_text or PROJECT)
            canv.drawRightString(A4[0] - 1.5 * cm, A4[1] - 1.15 * cm, "ПВНЗ «Європейський університет»")
            canv.setStrokeColor(colors.HexColor("#c9d3dd"))
            canv.setLineWidth(0.6)
            canv.line(3 * cm, A4[1] - 1.3 * cm, A4[0] - 1.5 * cm, A4[1] - 1.3 * cm)
        canv.setFont("TNR", 9)
        canv.drawCentredString(A4[0] / 2, 1.05 * cm, f"— {doc_.page} —")
        canv.restoreState()

    doc = BaseDocTemplate(path, pagesize=A4, leftMargin=3 * cm, rightMargin=1.5 * cm,
                          topMargin=2 * cm, bottomMargin=1.8 * cm,
                          title=header_text or PROJECT, author=STUDENT)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=on_page)])

    story = []
    for blk in blocks:
        kind = blk[0]
        if kind == "h1":
            story.append(Paragraph(blk[1], st["h1"]))
        elif kind == "h2":
            story.append(Paragraph(blk[1], st["h2"]))
        elif kind == "p":
            story.append(Paragraph(blk[1], st["body"]))
        elif kind == "pc":
            story.append(Paragraph(blk[1], st["center"]))
        elif kind == "li":
            for it in blk[1]:
                story.append(Paragraph(it, st["li"], bulletText="•"))
            story.append(Spacer(1, 4))
        elif kind == "img":
            img_path, width_cm = blk[1], (blk[2] if len(blk) > 2 else 15.5)
            from PIL import Image as PILImage
            with PILImage.open(img_path) as im:
                iw, ih = im.size
            w = width_cm * cm
            h = w * ih / iw
            max_h = 17 * cm
            if h > max_h:
                w = w * max_h / h
                h = max_h
            story.append(KeepTogether([Image(img_path, width=w, height=h)]))
        elif kind == "cap":
            story.append(Paragraph(blk[1], st["cap"]))
        elif kind == "table":
            spec = blk[1]
            header = spec["header"]
            rows = spec["rows"]
            widths = spec.get("widths")
            if widths is None:
                n = len(header)
                widths = [(doc.width / cm) / n] * n
            data = [[Paragraph(h, st["tcc"]) for h in header]]
            for r in rows:
                data.append([Paragraph(str(c), st["tc"]) for c in r])
            t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
            t.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8d9aa6")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe7f0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3.5),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f7fa")]),
            ]))
            story.append(Spacer(1, 4))
            story.append(t)
            story.append(Spacer(1, 8))
        elif kind == "pb":
            story.append(PageBreak())
        elif kind == "sp":
            story.append(Spacer(1, blk[1]))
    doc.build(story)


def pdf_title_page(work_no: str, topic: str, kind: str = "ПРАКТИЧНА РОБОТА") -> list[tuple]:
    return [
        ("sp", 40),
        ("pc", "МІНІСТЕРСТВО ОСВІТИ І НАУКИ УКРАЇНИ"),
        ("pc", f"<b>{UNIVERSITY}</b>"),
        ("pc", DEPARTMENT),
        ("sp", 55),
        ("pc", f"<b>{kind} № {work_no}</b>"),
        ("pc", f"з дисципліни «{DISCIPLINE}»"),
        ("sp", 26),
        ("pc", f"<b>Тема: {topic}</b>"),
        ("sp", 70),
        ("pc", f"Виконав: студент групи {GROUP}"),
        ("pc", STUDENT),
        ("sp", 14),
        ("pc", f"Перевірив: {TEACHER}"),
        ("sp", 70),
        ("pc", CITY_YEAR),
        ("pb",),
    ]


def render_both(blocks: list[tuple], docx_path: str, pdf_path: str,
                work_no: str, topic: str, header: str):
    """Рендерить однаковий вміст у DOCX та PDF."""
    # DOCX
    doc = docx_document()
    docx_title_page(doc, work_no, topic)
    for blk in blocks:
        kind = blk[0]
        if kind == "h1":
            docx_h(doc, blk[1], 1)
        elif kind == "h2":
            docx_h(doc, blk[1], 2)
        elif kind == "p":
            docx_p(doc, blk[1])
        elif kind == "li":
            docx_li(doc, blk[1])
        elif kind == "img":
            docx_image(doc, blk[1], blk[2] if len(blk) > 2 else 15.5)
        elif kind == "cap":
            docx_caption(doc, blk[1])
        elif kind == "table":
            spec = blk[1]
            docx_table(doc, spec["header"], spec["rows"], spec.get("widths"),
                       spec.get("font_size", 10))
            if spec.get("caption"):
                docx_caption(doc, spec["caption"])
            else:
                doc.add_paragraph()
        elif kind == "pb":
            doc.add_page_break()
    doc.save(docx_path)

    # PDF
    story = pdf_title_page(work_no, topic)
    for blk in blocks:
        if blk[0] == "table":
            spec = blk[1]
            if spec.get("caption"):
                story.append(("cap", spec["caption"]))
    # перебудова: вставляємо підписи таблиць перед таблицями
    story = pdf_title_page(work_no, topic)
    for blk in blocks:
        if blk[0] == "table" and blk[1].get("caption"):
            story.append(("cap", blk[1]["caption"]))
        story.append(blk)
    pdf_build(pdf_path, story, header)
    return docx_path, pdf_path


def render_pdf_only(blocks: list[tuple], pdf_path: str, work_no: str, topic: str, header: str):
    story = pdf_title_page(work_no, topic)
    for blk in blocks:
        if blk[0] == "table" and blk[1].get("caption"):
            story.append(("cap", blk[1]["caption"]))
        story.append(blk)
    pdf_build(pdf_path, story, header)
    return pdf_path


def render_docx_only(blocks: list[tuple], docx_path: str, work_no: str, topic: str):
    doc = docx_document()
    docx_title_page(doc, work_no, topic)
    for blk in blocks:
        kind = blk[0]
        if kind == "h1":
            docx_h(doc, blk[1], 1)
        elif kind == "h2":
            docx_h(doc, blk[1], 2)
        elif kind == "p":
            docx_p(doc, blk[1])
        elif kind == "li":
            docx_li(doc, blk[1])
        elif kind == "img":
            docx_image(doc, blk[1], blk[2] if len(blk) > 2 else 15.5)
        elif kind == "cap":
            docx_caption(doc, blk[1])
        elif kind == "table":
            spec = blk[1]
            if spec.get("caption"):
                docx_caption(doc, spec["caption"])
            docx_table(doc, spec["header"], spec["rows"], spec.get("widths"),
                       spec.get("font_size", 10))
            doc.add_paragraph()
        elif kind == "pb":
            doc.add_page_break()
    doc.save(docx_path)
    return docx_path
