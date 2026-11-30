"""Unit tests for core/document.py."""

import pytest
from pdfminer.pdfdocument import PDFPasswordIncorrect

from core.document import MAX_PDF_BYTES, extract_pdf, process_text


def _build_pdf_bytes(page_texts: list[str]) -> bytes:
    """Create a minimal valid multi-page PDF in memory for testing."""
    objects: list[bytes] = []

    # Object 1: Catalog, Object 2: Pages
    num_pages = len(page_texts)
    page_obj_ids = [3 + i * 2 for i in range(num_pages)]
    kids_str = " ".join(f"{pid} 0 R" for pid in page_obj_ids)

    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(
        f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {num_pages} >>\nendobj\n".encode(
            "ascii"
        )
    )

    font_obj_id = 3 + num_pages * 2

    for i, text in enumerate(page_texts):
        page_id = 3 + i * 2
        content_id = page_id + 1
        objects.append(
            (
                f"{page_id} 0 obj\n"
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 {font_obj_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>\nendobj\n"
            ).encode("ascii")
        )
        if text:
            escaped = (
                text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            )
            stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1")
        else:
            stream = b""
        objects.append(
            f"{content_id} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode(
                "ascii"
            )
            + stream
            + b"\nendstream\nendobj\n"
        )

    objects.append(
        f"{font_obj_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n".encode(
            "ascii"
        )
    )

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        (
            f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(pdf)


def test_extract_pdf_preserves_page_numbers_and_blank_pages():
    pdf_bytes = _build_pdf_bytes(
        ["Page one content.", "", "Page three content."]
    )
    pages = extract_pdf(pdf_bytes)

    assert len(pages) == 3
    assert [p["page"] for p in pages] == [1, 2, 3]
    assert "Page one content." in pages[0]["text"]
    assert pages[1]["text"] == ""
    assert "Page three content." in pages[2]["text"]


def test_extract_pdf_rejects_invalid_or_empty_bytes():
    with pytest.raises(ValueError, match="raw PDF bytes"):
        extract_pdf("not bytes")  # type: ignore[arg-type]

    with pytest.raises(ValueError, match="1 byte and 10 MB"):
        extract_pdf(b"")

    with pytest.raises(ValueError, match="1 byte and 10 MB"):
        extract_pdf(b"a" * (MAX_PDF_BYTES + 1))


def test_extract_pdf_rejects_over_50_pages():
    pdf_bytes = _build_pdf_bytes([f"Page {i}" for i in range(1, 52)])
    with pytest.raises(ValueError, match="50 pages"):
        extract_pdf(pdf_bytes)


def test_extract_pdf_rejects_scanned_or_blank_pdf():
    pdf_bytes = _build_pdf_bytes(["", "   "])
    with pytest.raises(ValueError, match="OCR"):
        extract_pdf(pdf_bytes)


def test_extract_pdf_rejects_corrupted_bytes():
    with pytest.raises(ValueError, match="Could not read PDF"):
        extract_pdf(b"%PDF-1.4 corrupted garbage bytes")


def test_extract_pdf_rejects_password_protected_pdf(monkeypatch):
    def fake_open(*args, **kwargs):
        raise PDFPasswordIncorrect("Password required")

    monkeypatch.setattr("core.document.pdfplumber.open", fake_open)
    with pytest.raises(ValueError, match="Password-protected"):
        extract_pdf(b"%PDF-1.4 dummy")


def test_process_text_preserves_exact_text():
    raw = "  Leading spaces\nSecond line with Unicode: αβγ  \n"
    pages = process_text(raw)
    assert pages == [{"page": 1, "text": raw}]


def test_process_text_rejects_empty_or_invalid_input():
    for bad in ["", "   \n\t  ", None, 123]:
        with pytest.raises(ValueError):
            process_text(bad)  # type: ignore[arg-type]
