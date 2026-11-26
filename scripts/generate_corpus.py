"""Génère les PDF fictifs du corpus à partir des sources Markdown de `corpus_src/`.

Syntaxe Markdown simplifiée prise en charge :
    # Titre           -> titre du document
    ## Section        -> intertitre
    - élément         -> liste à puces
    1. étape          -> liste numérotée
    | a | b | c |     -> ligne de tableau (la première ligne est l'en-tête)
    texte             -> paragraphe

Usage :
    python scripts/generate_corpus.py
"""

from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "corpus_src"
OUT_DIR = ROOT / "data" / "raw"

BLUE = colors.HexColor("#1F4E79")

styles = getSampleStyleSheet()
STYLE_TITLE = ParagraphStyle("T", parent=styles["Title"], fontSize=16, textColor=BLUE, alignment=TA_LEFT)
STYLE_SUB = ParagraphStyle("S", parent=styles["Normal"], fontSize=9, textColor=colors.grey, spaceAfter=12)
STYLE_H2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=12, textColor=BLUE, spaceBefore=10)
STYLE_BODY = ParagraphStyle("B", parent=styles["Normal"], fontSize=10, leading=14, spaceAfter=6)
STYLE_CELL = ParagraphStyle("C", parent=styles["Normal"], fontSize=8.5, leading=11)
STYLE_HEAD = ParagraphStyle("H", parent=STYLE_CELL, textColor=colors.white, fontName="Helvetica-Bold")


def _escape(text: str) -> str:
    """Échappe les caractères spéciaux du mini-langage XML de reportlab."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _table(rows: list[list[str]], width: float) -> Table:
    data = [[Paragraph(_escape(c), STYLE_HEAD if i == 0 else STYLE_CELL) for c in row] for i, row in enumerate(rows)]
    ncols = len(rows[0])
    table = Table(data, colWidths=[width / ncols] * ncols, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3F8")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return table


def markdown_to_flowables(md: str, width: float) -> tuple[str, list]:
    """Convertit le Markdown simplifié en éléments reportlab. Renvoie (titre, éléments)."""
    flow: list = []
    title = ""
    table_rows: list[list[str]] = []
    bullets: list[str] = []
    numbered: list[str] = []

    def flush() -> None:
        nonlocal table_rows, bullets, numbered
        if table_rows:
            flow.extend([_table(table_rows, width), Spacer(1, 8)])
            table_rows = []
        if bullets:
            items = [ListItem(Paragraph(_escape(b), STYLE_BODY), leftIndent=12) for b in bullets]
            flow.append(ListFlowable(items, bulletType="bullet", start="•", leftIndent=12))
            bullets = []
        if numbered:
            items = [ListItem(Paragraph(_escape(n), STYLE_BODY)) for n in numbered]
            flow.append(ListFlowable(items, bulletType="1", leftIndent=16))
            numbered = []

    lines = md.splitlines()
    for idx, raw in enumerate(lines):
        line = raw.strip()
        if line.startswith("|"):
            table_rows.append([c.strip() for c in line.strip("|").split("|")])
            continue
        if line.startswith("- "):
            bullets.append(line[2:])
            continue
        m = re.match(r"^\d+\.\s+(.*)", line)
        if m and not line.startswith("## "):
            numbered.append(m.group(1))
            continue
        flush()
        if not line:
            continue
        if line.startswith("# "):
            title = line[2:]
            flow.append(Paragraph(_escape(title), STYLE_TITLE))
            # La ligne suivant le titre est le cartouche (référence, version).
            if idx + 1 < len(lines) and lines[idx + 1].startswith("Référence"):
                continue
        elif line.startswith("## "):
            flow.append(Paragraph(_escape(line[3:]), STYLE_H2))
        elif line.startswith("Référence"):
            flow.append(Paragraph(_escape(line), STYLE_SUB))
        else:
            flow.append(Paragraph(_escape(line), STYLE_BODY))
    flush()
    return title, flow


def build_pdf(src: Path, out: Path) -> None:
    ref = src.stem.split("_")[0]

    def on_page(canvas, doc) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica-Oblique", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(2 * cm, A4[1] - 1.2 * cm, "Document fictif — usage pédagogique — Syndicat des Eaux du Val-Clair")
        canvas.drawString(2 * cm, 1.2 * cm, ref)
        canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(
        str(out), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm
    )
    title, flow = markdown_to_flowables(src.read_text(encoding="utf-8"), doc.width)
    doc.title = title
    doc.author = "Syndicat des Eaux du Val-Clair (fictif)"
    doc.build(flow, onFirstPage=on_page, onLaterPages=on_page)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sources = sorted(SRC_DIR.glob("*.md"))
    for src in sources:
        out = OUT_DIR / f"{src.stem}.pdf"
        build_pdf(src, out)
        print(f"✓ {out.relative_to(ROOT)}")
    print(f"{len(sources)} PDF générés dans {OUT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
