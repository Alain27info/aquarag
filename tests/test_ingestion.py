from rag.config import RAW_DIR
from rag.ingestion import extract_pdf, normalize_text, remove_repeated_lines


def test_normalize_joins_hyphenated_words():
    assert normalize_text("le traite-\nment des eaux") == "le traitement des eaux"


def test_normalize_keeps_real_hyphens_before_uppercase():
    assert "PI-\nO" in normalize_text("PI-\nO")


def test_normalize_collapses_spaces_and_nbsp():
    assert normalize_text("45 m3/h   et  \n\n\n\n suite") == "45 m3/h et\n\nsuite"


def test_remove_repeated_lines_ignores_page_numbers():
    pages = ["En-tête\nContenu A\nPage 1", "En-tête\nContenu B\nPage 2", "En-tête\nContenu C\nPage 3"]
    assert remove_repeated_lines(pages) == ["Contenu A", "Contenu B", "Contenu C"]


def test_remove_repeated_lines_single_page_untouched():
    assert remove_repeated_lines(["En-tête\nContenu"]) == ["En-tête\nContenu"]


def test_extract_real_pdf_keeps_metadata_and_drops_footer():
    pages = extract_pdf(RAW_DIR / "NT-PR-01_notice_poste_relevage.pdf")
    assert [p.page for p in pages] == [1, 2]
    assert pages[0].title.startswith("Notice technique")
    assert "45 m3/h" in pages[0].text
    assert all("Document fictif" not in p.text for p in pages)
