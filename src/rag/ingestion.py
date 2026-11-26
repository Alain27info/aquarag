"""Étape 1 — Extraction et nettoyage du texte des documents PDF.

Le texte est extrait **page par page** : chaque page devient un enregistrement
qui conserve sa source (nom du fichier) et son numéro de page. Ces métadonnées
suivront le texte tout au long du pipeline et permettront à l'assistant de
citer ses sources (« d'après NT-PR-01, page 2 »).

Usage :
    python -m rag.ingestion            # extrait data/raw/*.pdf -> data/processed/pages.jsonl
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from pypdf import PdfReader

from rag.config import PROCESSED_DIR, RAW_DIR

PAGES_FILE = PROCESSED_DIR / "pages.jsonl"


@dataclass
class Page:
    """Une page de document, unité de base avant le découpage en segments."""

    doc_id: str   # identifiant du document (nom de fichier sans extension)
    source: str   # nom du fichier PDF
    title: str    # titre (métadonnées PDF, sinon doc_id)
    page: int     # numéro de page, à partir de 1
    text: str     # texte nettoyé


# --------------------------------------------------------------------------- #
# Nettoyage
# --------------------------------------------------------------------------- #
def normalize_text(text: str) -> str:
    """Nettoyage « caractère » : unicode, espaces, césures, lignes vides."""
    # NFC : forme canonique unique pour les caractères accentués (é = 1 caractère).
    text = unicodedata.normalize("NFC", text)
    # Espaces insécables et espaces fines -> espace normal.
    text = re.sub(r"[   ]", " ", text)
    # Césure en fin de ligne : « traite-\nment » -> « traitement ».
    text = re.sub(r"(\w)-\n(\w)", lambda m: m.group(1) + m.group(2) if m.group(2).islower() else m.group(0), text)
    # Espaces multiples et espaces en fin de ligne.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    # Au plus une ligne vide consécutive.
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _line_signature(line: str) -> str:
    """Signature d'une ligne où les nombres sont masqués (« Page 3 » == « Page 4 »)."""
    return re.sub(r"\d+", "#", line.strip())


def remove_repeated_lines(pages: list[str], min_ratio: float = 0.5) -> list[str]:
    """Supprime les en-têtes et pieds de page répétés sur la majorité des pages.

    Une ligne est considérée comme répétée si sa signature apparaît sur au moins
    `min_ratio` des pages d'un document. Sans effet sur un document d'une page.
    """
    if len(pages) < 2:
        return pages
    counts = Counter(sig for p in pages for sig in {_line_signature(l) for l in p.splitlines() if l.strip()})
    threshold = max(2, min_ratio * len(pages))
    repeated = {sig for sig, n in counts.items() if n >= threshold}
    return ["\n".join(l for l in p.splitlines() if _line_signature(l) not in repeated) for p in pages]


# --------------------------------------------------------------------------- #
# Extraction
# --------------------------------------------------------------------------- #
def extract_pdf(path: Path) -> list[Page]:
    """Extrait et nettoie le texte d'un PDF, page par page."""
    reader = PdfReader(path)
    meta_title = (reader.metadata.title if reader.metadata else None) or path.stem
    raw_pages = [page.extract_text() or "" for page in reader.pages]
    cleaned = remove_repeated_lines([normalize_text(t) for t in raw_pages])
    return [
        Page(doc_id=path.stem, source=path.name, title=str(meta_title), page=i, text=text.strip())
        for i, text in enumerate(cleaned, start=1)
        if text.strip()  # on ignore les pages vides (ex. : pages scannées sans OCR)
    ]


def load_corpus(raw_dir: Path = RAW_DIR) -> list[Page]:
    """Extrait tous les PDF d'un dossier."""
    pages: list[Page] = []
    for pdf in sorted(raw_dir.glob("*.pdf")):
        try:
            pages.extend(extract_pdf(pdf))
        except Exception as exc:  # un PDF corrompu ne doit pas bloquer tout le corpus
            print(f"⚠ échec de l'extraction de {pdf.name} : {exc}")
    return pages


def save_pages(pages: list[Page], path: Path = PAGES_FILE) -> None:
    """Sauvegarde au format JSONL (un objet JSON par ligne)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for p in pages:
            f.write(json.dumps(asdict(p), ensure_ascii=False) + "\n")


def read_pages(path: Path = PAGES_FILE) -> list[Page]:
    with path.open(encoding="utf-8") as f:
        return [Page(**json.loads(line)) for line in f]


def main() -> None:
    pages = load_corpus()
    save_pages(pages)
    docs = Counter(p.doc_id for p in pages)
    total_chars = sum(len(p.text) for p in pages)
    print(f"{len(docs)} documents, {len(pages)} pages, {total_chars:,} caractères".replace(",", " "))
    for doc_id, n in docs.items():
        chars = sum(len(p.text) for p in pages if p.doc_id == doc_id)
        print(f"  - {doc_id:<40} {n:>3} page(s) {chars:>8} caractères")
    print(f"→ {PAGES_FILE}")


if __name__ == "__main__":
    main()
