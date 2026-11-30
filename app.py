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
    page_title="QuizGuard AI",
    page_icon="🛡️",
    layout="wide",
)

init_session_state()
inject_custom_css()


def _on_nav_change() -> None:
    """Keep current_page synchronized with the sidebar radio selection."""
    st.session_state["current_page"] = st.session_state["nav_radio"]


with st.sidebar:
    st.markdown(
        """
        <div class="qg-sidebar-brand">
            <div class="qg-sidebar-title">🛡️ QUIZGUARD AI</div>
            <div class="qg-sidebar-sub">Source-Grounded MCQ Verifier</div>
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
        "Workspace Navigation",
        options=PAGES,
        key="nav_radio",
        on_change=_on_nav_change,
    )

    st.divider()
    source_name = st.session_state.get("source_name")
    summary = st.session_state.get("source_summary") or {}
    results_count = len(st.session_state.get("results", []))

    if st.session_state.get("document_index") is not None and source_name:
        mode_text = "Preview Adapter" if summary.get("is_mock") else "Live Vector Engine"
        st.markdown(
            f"""
            <div class="qg-sidebar-stat">
                <div style="font-size:0.72rem;text-transform:uppercase;color:#14B8A6;font-weight:700;">
                    Active Session
                </div>
                <div style="font-weight:700;color:#FFFFFF;margin:0.2rem 0;">
                    {html.escape(str(source_name))}
                </div>
                <div style="font-size:0.8rem;color:#CBD5E1;">
                    {summary.get('chunk_count', 0)} passages · {results_count} verified MCQ(s)<br/>
                    Mode: {html.escape(mode_text)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="qg-sidebar-stat">
                <div style="font-size:0.72rem;text-transform:uppercase;color:#94A3B8;font-weight:700;">
                    Active Session
                </div>
                <div style="color:#CBD5E1;margin-top:0.2rem;">
                    No source indexed yet.<br/>
                    Verified MCQs: {results_count}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    with st.expander("Workflow Guide"):
        st.markdown(
            "1. Process a PDF or pasted text in **Upload Source**.\n"
            "2. Submit MCQs in **MCQ Workspace**.\n"
            "3. Inspect passages & scores in **Verification Results**.\n"
            "4. Export CSV/JSON reports in **Analytics**."
        )

if selected_page in {"Upload Source", "MCQ Workspace", "Verification Results", "Analytics"}:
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
