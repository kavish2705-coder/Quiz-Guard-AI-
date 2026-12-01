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
            <div class="qg-sidebar-title">🛡️ QUIZGUARD AI</div>
            <div class="qg-sidebar-sub"><span class="qg-pulse-dot"></span>NEURAL AUDIT CONSOLE</div>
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
        mode_txt = "Preview Adapter" if summary.get("is_mock") else "Live Vector Index"
        status_html = (
            f'<span style="color:#34D399;font-weight:700;font-family:JetBrains Mono,monospace;font-size:0.76rem;">'
            f'● SOURCE INDEXED</span><br/>'
            f'<span style="font-weight:700;color:#F8FAFC;">{html.escape(str(source_name or ""))}</span><br/>'
            f'<span style="color:#94A3B8;font-size:0.77rem;">'
            f'{passages} passages · {html.escape(mode_txt)}</span>'
        )
    else:
        status_html = (
            '<span style="color:#FBBF24;font-weight:700;font-family:JetBrains Mono,monospace;font-size:0.76rem;">'
            '○ STANDBY // NO SOURCE</span><br/>'
            '<span style="color:#94A3B8;font-size:0.77rem;">'
            'Upload PDF or paste text</span>'
        )

    st.markdown(
        f"""
        <div class="qg-sidebar-stat">
            {status_html}
            <hr style="border-color:rgba(56,189,248,0.18);margin:0.6rem 0;"/>
            <span style="color:#CBD5E1;">Verified MCQs: <strong style="color:#22D3EE;">{results_count}</strong></span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Mission Workflow"):
        st.markdown(
            "1. **Upload Source:** PDF (≤10 MB) or pasted text\n"
            "2. **Verify MCQs:** Single form or JSON batch\n"
            "3. **Results:** Exact quotes + distractor scores\n"
            "4. **Analytics:** Quality charts + CSV/JSON export"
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
