import pytest

from backend.app.services.document_service import (
    DocumentProcessingError,
    extract_document_text,
)


def test_txt_and_csv_text_extraction():
    text, content_type = extract_document_text(
        "notes.txt", b"Preference: concise project updates"
    )
    assert text == "Preference: concise project updates"
    assert content_type == "text/plain"

    text, content_type = extract_document_text(
        "topics.csv", b"Customer,Topic\nMaya,Delivery timeline\n"
    )
    assert "Topic: Delivery timeline" in text
    assert content_type == "text/csv"


@pytest.mark.parametrize(
    ("filename", "payload", "message"),
    [
        ("bad.exe", b"data", "Only TXT, CSV, and PDF"),
        ("empty.txt", b"", "empty"),
        ("../safe.txt", b"Preference: sample", ""),
    ],
)
def test_document_extraction_validation(filename, payload, message):
    if filename == "../safe.txt":
        text, _ = extract_document_text(filename, payload)
        assert text == "Preference: sample"
        return
    with pytest.raises(DocumentProcessingError, match=message):
        extract_document_text(filename, payload)
