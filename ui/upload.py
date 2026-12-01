"""PDF and text source upload interface for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html

import streamlit as st

from ui.components import (
    MAX_UPLOAD_MB,
    ROYAL_BLUE,
    SUCCESS_GREEN,
    TEAL_ACCENT,
    navigate_to,
    process_pasted_source,
    process_pdf_source,
    render_active_source_banner,
    render_kpi_card,
    render_score_bar,
)


def render_upload() -> None:
    """Render the source document upload and pasted-text ingestion view."""
    st.header("Upload Educational Source")
    st.caption(
        "Supply a text-based PDF chapter (up to 10 MB) or paste study material directly. "
        "Only the active tab/mode is processed when you submit."
    )

    render_active_source_banner()

    left_col, right_col = st.columns([1.1, 1.0], gap="large")

    with left_col:
        with st.container(border=True):
            st.subheader("01 · Select Source Input")
            mode = st.radio(
                "Source type",
                options=["PDF Upload", "Pasted Text"],
                horizontal=True,
                key="upload_source_mode",
            )

            if mode == "PDF Upload":
                uploaded_file = st.file_uploader(
                    f"Choose a text-based PDF (max {MAX_UPLOAD_MB} MB)",
                    type=["pdf"],
                    key="pdf_file_uploader",
                )
                if uploaded_file is not None:
                    size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
                    render_score_bar(
                        f"File Size: {uploaded_file.name}",
                        min(size_mb, float(MAX_UPLOAD_MB)),
                        color=TEAL_ACCENT if size_mb <= MAX_UPLOAD_MB else "#F43F5E",
                        max_val=float(MAX_UPLOAD_MB),
                    )
                    st.caption(f"{size_mb:.2f} MB / {MAX_UPLOAD_MB}.00 MB limit")

                if st.button(
                    "Process Source",
                    type="primary",
                    use_container_width=True,
                    key="process_pdf_btn",
                ):
                    if uploaded_file is None:
                        st.error("Please select a PDF file before clicking Process Source.")
                    else:
                        try:
                            with st.spinner("Extracting PDF pages and building passage index..."):
                                new_index, summary = process_pdf_source(
                                    uploaded_file.name,
                                    uploaded_file.getvalue(),
                                )
                            st.session_state["document_index"] = new_index
                            st.session_state["source_name"] = summary["document_name"]
                            st.session_state["source_type"] = "pdf"
                            st.session_state["source_summary"] = summary
                            st.session_state["results"] = []
                            st.session_state["latest_result"] = None
                            st.session_state["batch_errors"] = []
                            st.success(
                                f"Processed **{summary['document_name']}**. "
                                "Prior verification results were cleared for this new source."
                            )
                        except (ValueError, RuntimeError) as exc:
                            st.error(f"PDF processing failed: {exc}")
                            if st.session_state.get("document_index") is not None:
                                st.info(
                                    f"Your previous active source (**{st.session_state.get('source_name')}**) "
                                    "remains intact."
                                )
            else:
                source_label = st.text_input(
                    "Source title (optional)",
                    value="Pasted Educational Notes",
                    max_chars=120,
                    key="pasted_source_label",
                )
                pasted_text = st.text_area(
                    "Paste educational text",
                    height=220,
                    placeholder="Paste textbook paragraphs, definitions, or lecture notes here...",
                    key="pasted_source_text",
                )
                word_count = len((pasted_text or "").split())
                st.caption(f"Current word count: **{word_count}** words")

                if st.button(
                    "Process Source",
                    type="primary",
                    use_container_width=True,
                    key="process_text_btn",
                ):
                    try:
                        with st.spinner("Chunking pasted text and building passage index..."):
                            label = source_label.strip() or "Pasted Educational Notes"
                            new_index, summary = process_pasted_source(pasted_text, label)
                        st.session_state["document_index"] = new_index
                        st.session_state["source_name"] = summary["document_name"]
                        st.session_state["source_type"] = "text"
                        st.session_state["source_summary"] = summary
                        st.session_state["results"] = []
                        st.session_state["latest_result"] = None
                        st.session_state["batch_errors"] = []
                        st.success(
                            f"Processed **{summary['document_name']}**. "
                            "Prior verification results were cleared for this new source."
                        )
                    except (ValueError, RuntimeError) as exc:
                        st.error(f"Text processing failed: {exc}")
                        if st.session_state.get("document_index") is not None:
                            st.info(
                                f"Your previous active source (**{st.session_state.get('source_name')}**) "
                                "remains intact."
                            )

    with right_col:
        summary = st.session_state.get("source_summary")
        if st.session_state.get("document_index") is None or not summary:
            st.markdown(
                """
                <div class="qg-card" style="text-align:center;padding:2.5rem 1.5rem;">
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;color:#22D3EE;font-weight:700;margin-bottom:0.45rem;">
                        AWAITING SOURCE PAYLOAD
                    </div>
                    <div style="font-size:1.12rem;font-weight:700;color:#F8FAFC;margin-bottom:0.45rem;">
                        No Source Indexed Yet
                    </div>
                    <p style="font-size:0.9rem;color:#94A3B8;margin:0;">
                        Upload a readable PDF or paste study notes on the left to inspect
                        extracted pages, character-offset passages, and proceed to MCQ verification.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.subheader("02 · Indexed Source Telemetry")
            if summary.get("is_mock"):
                st.warning(
                    "Preview Adapter Active: Member 2's embedding index (`core/retrieval.py`) "
                    "is pending, so passages are chunked locally without vector embeddings."
                )

            k1, k2 = st.columns(2)
            with k1:
                if summary["source_type"] == "pdf":
                    render_kpi_card(
                        "Readable / Total Pages",
                        f"{summary.get('readable_pages', 0)} / {summary.get('total_pages', 0)}",
                        "Physical PDF pages",
                        ROYAL_BLUE,
                    )
                else:
                    render_kpi_card(
                        "Text Sections",
                        str(summary.get("readable_pages", 0)),
                        "Synthetic section locators",
                        TEAL_ACCENT,
                    )
            with k2:
                render_kpi_card(
                    "Indexed Passages",
                    str(summary.get("chunk_count", 0)),
                    "Ready for evidence retrieval",
                    SUCCESS_GREEN,
                )

            st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

            if st.button(
                "Continue to MCQ Workspace →",
                type="primary",
                use_container_width=True,
                key="upload_next_btn",
            ):
                navigate_to("MCQ Workspace")

            with st.expander("Inspect Extracted Passages (First 5)", expanded=True):
                chunks = st.session_state["document_index"].get("chunks", [])
                if not chunks:
                    st.info("No passages available.")
                else:
                    for chunk in chunks[:5]:
                        locator = html.escape(str(chunk.get("page")))
                        prefix = "Page" if summary["source_type"] == "pdf" else "Locator"
                        chunk_id = html.escape(str(chunk.get("chunk_id")))
                        st.markdown(
                            f'<span class="qg-span-chip">{chunk_id}</span>'
                            f'<span class="qg-span-chip">{prefix} {locator}</span>'
                            f'<span class="qg-span-chip">Span {chunk.get("char_start")}:{chunk.get("char_end")}</span>',
                            unsafe_allow_html=True,
                        )
                        st.text(chunk.get("text", ""))
