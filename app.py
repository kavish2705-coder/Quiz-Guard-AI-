"""Main entry point for the QuizGuard AI Streamlit application.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html

import streamlit as st

from ui import (
    render_about,
    render_analytics,
    render_home,
    render_results,
    render_upload,
    render_workspace,
)
from ui.components import (
    PAGES,
    init_session_state,
    inject_custom_css,
    render_workflow_stepper,
)

st.set_page_config(
    page_title="QuizGuard AI — MCQ & Distractor Verifier",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()
init_session_state()


def _on_nav_change() -> None:
    """Keep current_page synchronized with the sidebar radio selection."""
    st.session_state["current_page"] = st.session_state["nav_radio"]


with st.sidebar:
    st.markdown(
        """
        <div class="qg-sidebar-brand">
            <div>
                <div class="qg-sidebar-title">QuizGuard AI</div>
                <div class="qg-sidebar-sub">MCQ Quality Verifier</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pending_page = st.session_state.pop("pending_nav", None)
    if pending_page in PAGES:
        st.session_state["current_page"] = pending_page
        st.session_state["nav_radio"] = pending_page
    elif "nav_radio" not in st.session_state:
        st.session_state["nav_radio"] = st.session_state["current_page"]

    selected_page = st.radio(
        "Navigation",
        options=PAGES,
        key="nav_radio",
        on_change=_on_nav_change,
        label_visibility="collapsed",
    )

    st.markdown("<div style='height:0.55rem'></div>", unsafe_allow_html=True)

    summary = st.session_state.get("source_summary")
    source_name = st.session_state.get("source_name")
    results_count = len(st.session_state.get("results", []))

    if st.session_state.get("document_index") is not None and summary:
        passages = summary.get("chunk_count", 0)
        status_html = (
            f'<div style="color:#34D399;font-weight:600;font-size:0.78rem;margin-bottom:0.2rem;">'
            f'Source ready</div>'
            f'<div style="font-weight:600;color:#EDF2F7;">{html.escape(str(source_name or ""))}</div>'
            f'<div style="color:#718096;font-size:0.76rem;margin-top:0.15rem;">'
            f'{passages} indexed passages</div>'
        )
    else:
        status_html = (
            '<div style="color:#A0AEC0;font-weight:600;font-size:0.78rem;margin-bottom:0.18rem;">'
            'No source loaded</div>'
            '<div style="color:#718096;font-size:0.76rem;">'
            'Upload a PDF or paste text to begin</div>'
        )

    st.markdown(
        f"""
        <div class="qg-sidebar-stat">
            {status_html}
            <hr style="border-color:rgba(255,255,255,0.06);margin:0.65rem 0;"/>
            <div style="display:flex;justify-content:space-between;color:#A0AEC0;font-size:0.78rem;">
                <span>Verified MCQs</span>
                <strong style="color:#EDF2F7;">{results_count}</strong>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("How to use"):
        st.markdown(
            "1. **Upload Source:** PDF (up to 10 MB) or pasted text\n"
            "2. **MCQ Workspace:** Single question or JSON batch\n"
            "3. **Results:** Source quotes & distractor scores\n"
            "4. **Analytics:** Summary charts & CSV/JSON export"
        )

if selected_page not in ("Home", "About"):
    render_workflow_stepper(selected_page)

PAGE_RENDERERS = {
    "Home": render_home,
    "Upload Source": render_upload,
    "MCQ Workspace": render_workspace,
    "Verification Results": render_results,
    "Analytics": render_analytics,
    "About": render_about,
}

PAGE_RENDERERS[selected_page]()
