"""PDF and text source upload interface for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import (
    MAX_UPLOAD_MB,
    navigate_to,
    process_pasted_source,
    process_pdf_source,
    render_active_source_banner,
)


def render_upload() -> None:
    """Render the source document upload and pasted-text ingestion view."""
    st.header("Upload Educational Source")
    st.write(
        "Provide a text-based PDF chapter or paste study notes directly. "
        "Only the active mode below is processed when you click **Process Source**."
    )

    render_active_source_banner()

    mode = st.radio(
        "Choose source input method",
        options=["PDF Upload", "Pasted Text"],
        horizontal=True,
        key="upload_source_mode",
    )

    if mode == "PDF Upload":
        uploaded_file = st.file_uploader(
            f"Upload a text-based educational PDF (max {MAX_UPLOAD_MB} MB)",
            type=["pdf"],
            key="pdf_file_uploader",
        )
        if uploaded_file is not None:
            size_kb = len(uploaded_file.getvalue()) / 1024
            st.caption(f"Selected file: `{uploaded_file.name}` ({size_kb:.1f} KB)")

        if st.button("Process Source", type="primary", key="process_pdf_btn"):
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
                        f"Processed **{summary['document_name']}** successfully. "
                        "Prior verification results were cleared for the new source."
                    )
                except (ValueError, RuntimeError) as exc:
                    st.error(f"PDF processing failed: {exc}")
                    if st.session_state.get("document_index") is not None:
                        st.info(
                            f"Your previous active source (**{st.session_state.get('source_name')}**) "
                            "was preserved."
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
            placeholder="Paste textbook paragraphs, lecture notes, or reference content here...",
            key="pasted_source_text",
        )

        if st.button("Process Source", type="primary", key="process_text_btn"):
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
                    f"Processed **{summary['document_name']}** successfully. "
                    "Prior verification results were cleared for the new source."
                )
            except (ValueError, RuntimeError) as exc:
                st.error(f"Text processing failed: {exc}")
                if st.session_state.get("document_index") is not None:
                    st.info(
                        f"Your previous active source (**{st.session_state.get('source_name')}**) "
                        "was preserved."
                    )

    summary = st.session_state.get("source_summary")
    if st.session_state.get("document_index") is not None and summary:
        st.divider()
        st.subheader("Active Source Summary")
        if summary.get("is_mock"):
            st.warning(
                "Preview Adapter Active: Member 2's core embedding index (`core/retrieval.py`) "
                "is not implemented yet, so passages are indexed locally without vector embeddings."
            )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Source Type", "PDF" if summary["source_type"] == "pdf" else "Pasted Text")
        if summary["source_type"] == "pdf":
            m2.metric("Total PDF Pages", summary.get("total_pages") or 0)
            m3.metric("Readable Pages", summary.get("readable_pages") or 0)
        else:
            m2.metric("Source Sections", summary.get("readable_pages") or 0)
            m3.metric("Input Size", f"{summary.get('file_size_bytes', 0) / 1024:.1f} KB")
        m4.metric("Extracted Passages", summary.get("chunk_count") or 0)

        with st.expander("Preview Extracted Passages (First 5)"):
            chunks = st.session_state["document_index"].get("chunks", [])
            if not chunks:
                st.info("No passages available.")
            else:
                for chunk in chunks[:5]:
                    locator = chunk.get("page")
                    prefix = "Page" if summary["source_type"] == "pdf" else "Locator"
                    st.markdown(
                        f"**{chunk.get('chunk_id')}** ({prefix} `{locator}`, "
                        f"span `{chunk.get('char_start')}:{chunk.get('char_end')}`)"
                    )
                    st.text(chunk.get("text", ""))

        if st.button("Proceed to MCQ Workspace", key="upload_next_btn"):
            navigate_to("MCQ Workspace")
