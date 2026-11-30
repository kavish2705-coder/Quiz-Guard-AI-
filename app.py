"""Main entry point for the QuizGuard AI Streamlit application.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui import (
    render_about,
    render_analytics,
    render_home,
    render_results,
    render_upload,
    render_workspace,
)
from ui.components import PAGES, init_session_state

st.set_page_config(
    page_title="QuizGuard AI",
    page_icon="🛡️",
    layout="wide",
)

init_session_state()


def _on_nav_change() -> None:
    """Keep current_page synchronized with the sidebar radio selection."""
    st.session_state["current_page"] = st.session_state["nav_radio"]


with st.sidebar:
    st.title("🛡️ QuizGuard AI")
    st.caption("Source-Grounded MCQ & Distractor Verifier")
    st.divider()

    if "nav_radio" not in st.session_state:
        st.session_state["nav_radio"] = st.session_state["current_page"]

    selected_page = st.radio(
        "Navigation",
        options=PAGES,
        key="nav_radio",
        on_change=_on_nav_change,
    )

    st.divider()
    st.subheader("Session Status")
    source_name = st.session_state.get("source_name")
    if st.session_state.get("document_index") is not None and source_name:
        st.success(f"Source: {source_name}")
    else:
        st.info("No source indexed")
    st.caption(f"Verified MCQs in session: {len(st.session_state.get('results', []))}")

    with st.expander("Quick Help"):
        st.markdown(
            "1. Process a PDF or pasted text in **Upload Source**.\n"
            "2. Submit MCQs in **MCQ Workspace**.\n"
            "3. Inspect passages & scores in **Verification Results**.\n"
            "4. Export reports in **Analytics**."
        )

PAGE_RENDERERS = {
    "Home": render_home,
    "Upload Source": render_upload,
    "MCQ Workspace": render_workspace,
    "Verification Results": render_results,
    "Analytics": render_analytics,
    "About": render_about,
}

PAGE_RENDERERS[selected_page]()
