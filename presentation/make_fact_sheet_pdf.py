"""Turn presentation/FACT_SHEET.md into presentation/FACT_SHEET.pdf.

Run from the repo root:
    python presentation/make_fact_sheet_pdf.py

Handles the markdown used in FACT_SHEET.md: headings, bullets, numbered steps,
bold text, inline code, and pipe tables. Needs reportlab.
"""

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image, ListFlowable, ListItem, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "presentation" / "FACT_SHEET.md"
OUT = ROOT / "presentation" / "FACT_SHEET.pdf"

styles = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=18, spaceAfter=8)
H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("Body", parent=styles["BodyText"], fontSize=10, leading=14, spaceAfter=4)
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9, leading=11, spaceAfter=0)


def inline(text: str) -> str:
    """Convert inline markdown to reportlab mini-HTML."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"<font face='Courier'>\1</font>", text)
    return text


def build_story(md: str):
    story = []
    lines = md.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        image = re.match(r"^!\[.*?\]\((.+?)\)$", stripped)
        if image:
            path = SRC.parent / image.group(1)
            img_w, img_h = ImageReader(str(path)).getSize()
            width = 17 * cm
            story.append(Image(str(path), width=width, height=width * img_h / img_w))
            story.append(Spacer(1, 6))
        elif stripped.startswith("# "):
            story.append(Paragraph(inline(stripped[2:]), H1))
        elif stripped.startswith("## "):
            story.append(Paragraph(inline(stripped[3:]), H2))
        elif stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            story.append(build_table(table_lines))
            story.append(Spacer(1, 6))
            continue
        elif re.match(r"^\d+\.\s", stripped) or stripped.startswith("- "):
            ordered = bool(re.match(r"^\d+\.\s", stripped))
            items = []
            while i < len(lines):
                s = lines[i].strip()
                if ordered and re.match(r"^\d+\.\s", s):
                    body = re.sub(r"^\d+\.\s", "", s)
                elif not ordered and s.startswith("- "):
                    body = s[2:]
                else:
                    break
                items.append(ListItem(Paragraph(inline(body), BODY), leftIndent=12))
                i += 1
            story.append(ListFlowable(
                items, bulletType="1" if ordered else "bullet", leftIndent=14, bulletFontSize=9,
            ))
            continue
        else:
            story.append(Paragraph(inline(stripped), BODY))
        i += 1
    return story


def build_table(table_lines):
    rows = []
    for line in table_lines:
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.match(r"^:?-+:?$", c) for c in cells):
            continue  # separator row
        rows.append([Paragraph(inline(c), CELL) for c in cells])
    width = 17 * cm
    col = width / len(rows[0])
    table = Table(rows, colWidths=[col] * len(rows[0]), repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6F1FB")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B4B2A9")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return table


def main():
    md = SRC.read_text(encoding="utf-8")
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm, title="Fact sheet: To Be Stylish",
    )
    doc.build(build_story(md))
    print("saved", OUT)


if __name__ == "__main__":
    main()
