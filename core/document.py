"""Document ingestion and text extraction for QuizGuard AI (Member 2)."""

from io import BytesIO
import pdfplumber
from pdfminer.pdfdocument import PDFPasswordIncorrect

MAX_PDF_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_PDF_PAGES = 50


def extract_pdf(pdf_bytes: bytes) -> list[dict]:
    """Extract text page-by-page from raw PDF bytes.

    Preserves 1-based physical page numbers, blank page records, and exact
    extracted text (without stripping or normalizing). Enforces size (1 byte to
    10 MB) and page count (max 50 pages) limits, and rejects scanned/empty,
    corrupted, or password-protected PDFs with understandable ValueErrors.
    """
    if not isinstance(pdf_bytes, (bytes, bytearray)):
        raise ValueError("Invalid PDF input: expected raw PDF bytes.")

    if len(pdf_bytes) == 0 or len(pdf_bytes) > MAX_PDF_BYTES:
        raise ValueError("PDF size must be between 1 byte and 10 MB.")

    try:
        with pdfplumber.open(BytesIO(bytes(pdf_bytes))) as pdf:
            if len(pdf.pages) == 0:
                raise ValueError("PDF contains no pages.")
            if len(pdf.pages) > MAX_PDF_PAGES:
                raise ValueError(
                    f"PDF exceeds maximum limit of {MAX_PDF_PAGES} pages "
                    f"(found {len(pdf.pages)})."
                )

            pages: list[dict] = []
            for page_num, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                pages.append({"page": page_num, "text": text})
    except ValueError:
        raise
    except PDFPasswordIncorrect as exc:
        raise ValueError(
            "Password-protected PDFs are not supported. Please upload an unlocked PDF."
        ) from exc
    except Exception as exc:
        raise ValueError(f"Could not read PDF file: {exc}") from exc

    if not any(p["text"].strip() for p in pages):
        raise ValueError(
            "No readable text found in PDF; scanned PDFs (OCR) are not supported."
        )

    return pages


def process_text(text: str) -> list[dict]:
    """Convert pasted educational text into the page-based structure.

    Preserves the exact input string without modifying whitespace or newlines.
    Caller/UI attaches document_name, source_type='text', and total_pages=1,
    displaying 'Pasted Text - Section 1' instead of a physical PDF page.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please provide non-empty readable source text.")

    return [{"page": 1, "text": text}]
