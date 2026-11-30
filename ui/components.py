"""Reusable UI components, session lifecycle, and backend adapters for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html
import io
import re
from typing import Any

import streamlit as st

MAX_UPLOAD_MB = 10
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
MAX_BATCH_MCQS = 50

PAGES = [
    "Home",
    "Upload Source",
    "MCQ Workspace",
    "Verification Results",
    "Analytics",
    "About",
]

GROUNDING_LABELS: dict[str, tuple[str, str]] = {
    "supported": ("Supported", "#16A34A"),
    "contradicted": ("Contradicted", "#DC2626"),
    "insufficient_evidence": ("Insufficient Evidence", "#D97706"),
    "needs_review": ("Needs Human Review", "#D97706"),
    "strong evidence candidate": ("Strong Evidence Candidate", "#14B8A6"),
    "weak evidence candidate": ("Weak Evidence Candidate", "#D97706"),
}

DISTRACTOR_LABELS: dict[str, tuple[str, str]] = {
    "strong": ("Strong", "#16A34A"),
    "acceptable": ("Acceptable", "#14B8A6"),
    "weak": ("Weak", "#DC2626"),
    "duplicate": ("Duplicate", "#DC2626"),
    "potentially ambiguous": ("Potentially Ambiguous", "#D97706"),
}


def init_session_state() -> None:
    """Initialize required Streamlit session state keys only if missing."""
    defaults: dict[str, Any] = {
        "document_index": None,
        "source_name": None,
        "source_type": None,
        "source_summary": None,
        "results": [],
        "latest_result": None,
        "batch_errors": [],
        "current_page": "Home",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page_name: str) -> None:
    """Update the active navigation page and trigger a clean rerun."""
    if page_name in PAGES:
        st.session_state["current_page"] = page_name
        st.session_state["nav_radio"] = page_name
        st.rerun()


def render_status_badge(label: str, color: str, prefix: str = "") -> None:
    """Render an accessible text-and-color pill badge."""
    safe_text = html.escape(f"{prefix}{label}".strip())
    st.markdown(
        (
            f'<span style="display:inline-block;padding:0.2rem 0.65rem;'
            f"border-radius:999px;font-size:0.85rem;font-weight:600;"
            f"color:#FFFFFF;background-color:{color};\">"
            f"{safe_text}</span>"
        ),
        unsafe_allow_html=True,
    )


def format_grounding_status(status: str) -> tuple[str, str]:
    """Map raw grounding status strings to display label and theme color."""
    normalized = str(status or "needs_review").strip().lower()
    return GROUNDING_LABELS.get(
        normalized,
        (str(status or "Needs Human Review").replace("_", " ").title(), "#D97706"),
    )


def format_distractor_class(classification: str) -> tuple[str, str]:
    """Map raw distractor classification strings to display label and theme color."""
    normalized = str(classification or "weak").strip().lower()
    return DISTRACTOR_LABELS.get(
        normalized,
        (str(classification or "Unknown").replace("_", " ").title(), "#D97706"),
    )


def render_active_source_banner() -> None:
    """Display the currently indexed source or a warning if none is loaded."""
    summary = st.session_state.get("source_summary")
    if st.session_state.get("document_index") is None or not summary:
        st.warning(
            "No educational source is indexed yet. Go to **Upload Source** to "
            "process a text-based PDF or paste study material first."
        )
        return

    source_type_label = "PDF" if summary.get("source_type") == "pdf" else "Pasted Text"
    mode_tag = " | Preview Adapter" if summary.get("is_mock") else ""
    st.info(
        f"Active source: **{summary.get('document_name', 'Untitled')}** "
        f"({source_type_label} | {summary.get('readable_pages', 0)} readable "
        f"sections/pages | {summary.get('chunk_count', 0)} passages{mode_tag})"
    )


def sanitize_csv_cell(value: Any) -> Any:
    """Escape formula-like string prefixes to prevent spreadsheet injection."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{value}"
    return value


def _build_preview_chunks(pages: list[dict[str, Any]], size: int = 120, overlap: int = 30) -> list[dict[str, Any]]:
    """Create word-window chunks with exact character offsets for UI preview."""
    chunks: list[dict[str, Any]] = []
    step = max(1, size - overlap)
    for page in pages:
        text = page.get("text", "")
        words = list(re.finditer(r"\S+", text))
        if not words:
            continue
        for start in range(0, len(words), step):
            end = min(start + size, len(words))
            char_start = words[start].start()
            char_end = words[end - 1].end()
            chunks.append(
                {
                    "chunk_id": f"chunk_{len(chunks) + 1:03d}",
                    "page": page["page"],
                    "char_start": char_start,
                    "char_end": char_end,
                    "text": text[char_start:char_end],
                }
            )
            if end == len(words):
                break
    return chunks


def process_pdf_source(file_name: str, pdf_bytes: bytes) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate and process a PDF via Member 2's core modules with preview fallback.

    Returns:
        Tuple of (document_index, source_summary).
    """
    if not file_name.lower().endswith(".pdf"):
        raise ValueError("Only .pdf files are supported for PDF upload.")
    if not pdf_bytes:
        raise ValueError("The uploaded PDF file is empty.")
    if len(pdf_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(f"PDF exceeds the {MAX_UPLOAD_MB} MB upload limit.")
    if not pdf_bytes.lstrip().startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF document.")

    from core.document import extract_pdf
    from core.retrieval import build_document_index

    is_mock = False
    total_pages: int | None = None

    try:
        pages = extract_pdf(pdf_bytes)
        index = build_document_index(pages)
    except NotImplementedError:
        is_mock = True
        import pdfplumber

        pages = []
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                total_pages = len(pdf.pages)
                for idx, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""
                    if text.strip():
                        pages.append({"page": idx, "text": text})
        except Exception as exc:
            raise ValueError(f"Could not read PDF file: {exc}") from exc

        if not pages:
            raise ValueError(
                "No readable text was found in this PDF. Scanned/image-only "
                "PDFs are not supported in the MVP."
            )

        chunks = _build_preview_chunks(pages)
        index = {
            "document_name": file_name,
            "source_type": "pdf",
            "total_pages": total_pages or len(pages),
            "pages": pages,
            "chunks": chunks,
            "embeddings": None,
            "is_mock": True,
        }

    readable_pages = len(index.get("pages", []))
    chunk_count = len(index.get("chunks", []))
    resolved_total_pages = index.get("total_pages") or total_pages or readable_pages

    index.setdefault("document_name", file_name)
    index.setdefault("source_type", "pdf")
    index.setdefault("total_pages", resolved_total_pages)

    summary = {
        "document_name": file_name,
        "source_type": "pdf",
        "file_size_bytes": len(pdf_bytes),
        "total_pages": resolved_total_pages,
        "readable_pages": readable_pages,
        "chunk_count": chunk_count,
        "is_mock": is_mock or bool(index.get("is_mock", False)),
    }
    return index, summary


def process_pasted_source(raw_text: str, source_label: str = "Pasted Educational Text") -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate and process pasted text via Member 2's modules with preview fallback.

    Returns:
        Tuple of (document_index, source_summary).
    """
    cleaned = (raw_text or "").strip()
    if not cleaned:
        raise ValueError("Please paste non-empty educational text before processing.")

    from core.document import process_text
    from core.retrieval import build_document_index

    is_mock = False
    try:
        pages = process_text(raw_text)
        index = build_document_index(pages)
    except NotImplementedError:
        is_mock = True
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
        if not paragraphs:
            paragraphs = [cleaned]
        pages = [
            {"page": f"Pasted Text - Section {i}", "text": section}
            for i, section in enumerate(paragraphs, start=1)
        ]
        chunks = _build_preview_chunks(pages)
        index = {
            "document_name": source_label,
            "source_type": "text",
            "total_pages": len(pages),
            "pages": pages,
            "chunks": chunks,
            "embeddings": None,
            "is_mock": True,
        }

    readable_pages = len(index.get("pages", []))
    chunk_count = len(index.get("chunks", []))
    index.setdefault("document_name", source_label)
    index.setdefault("source_type", "text")
    index.setdefault("total_pages", readable_pages)

    summary = {
        "document_name": source_label,
        "source_type": "text",
        "file_size_bytes": len(raw_text.encode("utf-8")),
        "total_pages": None,
        "readable_pages": readable_pages,
        "chunk_count": chunk_count,
        "is_mock": is_mock or bool(index.get("is_mock", False)),
    }
    return index, summary


def validate_mcq_dict(mcq: dict[str, Any]) -> None:
    """Validate an MCQ dictionary against the Shared MCQ Data Contract."""
    if not isinstance(mcq, dict):
        raise ValueError("MCQ entry must be a JSON object.")

    question = str(mcq.get("question", "")).strip()
    if not question:
        raise ValueError("Question text cannot be empty.")

    options = mcq.get("options")
    if not isinstance(options, list) or len(options) != 4:
        raise ValueError("Exactly four answer options (A-D) are required.")
    if any(not str(opt).strip() for opt in options):
        raise ValueError("All four answer options must be non-empty.")

    correct_index = mcq.get("correct_index")
    if not isinstance(correct_index, int) or isinstance(correct_index, bool) or correct_index not in range(4):
        raise ValueError("correct_index must be a zero-based integer from 0 to 3.")

    if "option_claims" in mcq and mcq["option_claims"] is not None:
        claims = mcq["option_claims"]
        if not isinstance(claims, list) or len(claims) != 4:
            raise ValueError("option_claims must contain four aligned strings when provided.")


def run_mcq_verification(mcq: dict[str, Any], document_index: dict[str, Any]) -> dict[str, Any]:
    """Run Member 3's verify_mcq() with a clearly labelled preview fallback."""
    validate_mcq_dict(mcq)
    if document_index is None:
        raise ValueError("No active document index. Process a source first.")

    from core.verification import verify_mcq

    try:
        result = verify_mcq(mcq, document_index)
        result.setdefault("question_id", mcq.get("question_id", "unknown"))
        result.setdefault("is_mock", False)
        return result
    except NotImplementedError:
        pass

    # Preview fallback when Member 3's core.verification is still a stub.
    question = mcq["question"].strip()
    options = [str(opt).strip() for opt in mcq["options"]]
    correct_index = mcq["correct_index"]
    correct_answer = options[correct_index]

    chunks = document_index.get("chunks", [])
    query_tokens = set(re.findall(r"[a-z0-9]+", f"{question} {correct_answer}".lower()))
    ranked_chunks: list[tuple[int, dict[str, Any]]] = []
    for chunk in chunks:
        chunk_tokens = set(re.findall(r"[a-z0-9]+", chunk.get("text", "").lower()))
        overlap = len(query_tokens & chunk_tokens)
        ranked_chunks.append((overlap, chunk))
    ranked_chunks.sort(key=lambda pair: pair[0], reverse=True)

    evidence = [
        {
            "chunk_id": chunk.get("chunk_id", f"chunk_{idx + 1}"),
            "page": chunk.get("page", 1),
            "char_start": chunk.get("char_start", 0),
            "char_end": chunk.get("char_end", len(chunk.get("text", ""))),
            "text": chunk.get("text", ""),
            "similarity": None,
        }
        for idx, (_, chunk) in enumerate(ranked_chunks[:3])
    ]

    normalized_answer = " ".join(correct_answer.lower().split())
    distractors: list[dict[str, Any]] = []
    for idx, option in enumerate(options):
        if idx == correct_index:
            continue
        is_duplicate = " ".join(option.lower().split()) == normalized_answer
        flags = ["Duplicate correct answer"] if is_duplicate else ["Preview mode: AI scoring pending"]
        distractors.append(
            {
                "option_index": idx,
                "option": option,
                "quality_score": 0.0 if is_duplicate else None,
                "classification": "duplicate" if is_duplicate else "needs_review",
                "component_scores": {},
                "flags": flags,
                "recommendation": (
                    "Replace duplicate option with a distinct alternative."
                    if is_duplicate
                    else "Connect Member 3 AI verification engine for full distractor scoring."
                ),
            }
        )

    flags = [
        "Preview adapter active (core/verification.py not implemented yet); "
        "factual grounding and distractor scores are pending."
    ]
    if any(d["classification"] == "duplicate" for d in distractors):
        flags.append("Duplicate option detected")

    return {
        "question_id": mcq.get("question_id", "preview"),
        "question": question,
        "correct_answer": correct_answer,
        "grounding_status": "needs_review",
        "retrieval_score": None,
        "evidence": evidence,
        "distractors": distractors,
        "distractor_quality": None,
        "flags": flags,
        "recommendations": [
            "Complete Member 2 retrieval and Member 3 NLI/distractor modules to generate live AI scores."
        ],
        "needs_review": True,
        "is_mock": True,
    }
