"""Verification results dashboard module for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from ui.components import (
    ERROR_RED,
    ROYAL_BLUE,
    SUCCESS_GREEN,
    TEAL_ACCENT,
    WARNING_AMBER,
    format_distractor_badge,
    format_grounding_badge,
    navigate_to,
    render_active_source_banner,
    render_kpi_card,
    render_score_bar,
    render_status_badge,
)


def _score_color(score: float | None) -> str:
    """Map 0-100 distractor score to semantic color."""
    if score is None:
        return WARNING_AMBER
    if score >= 75:
        return SUCCESS_GREEN
    if score >= 50:
        return WARNING_AMBER
    return ERROR_RED


def render_single_result(result: dict[str, Any]) -> None:
    """Render a complete high-fidelity verification report for a single MCQ."""
    if result.get("is_mock"):
        st.warning(
            "Preview Mode: This report comes from the UI preview adapter while Member 2/3 "
            "backend engines are pending. No real NLI or embedding accuracy is claimed."
        )

    if result.get("needs_review"):
        st.warning(
            "Human Review Recommended: Inspect the supporting passage, factual status, "
            "and distractor flags before approving this question."
        )

    status_label, status_color, status_bg = format_grounding_badge(
        result.get("grounding_status", "")
    )

    with st.container(border=True):
        top_left, top_right = st.columns([3.2, 1.0])
        with top_left:
            st.caption(f"Question ID: `{result.get('question_id', 'N/A')}`")
            st.subheader(result.get("question", "Untitled Question"))
            st.markdown(f"**Marked Correct Answer:** `{result.get('correct_answer', 'N/A')}`")
        with top_right:
            st.markdown("**Factual Grounding**")
            render_status_badge(status_label, status_color, bg_color=status_bg)

    k1, k2, k3 = st.columns(3, gap="medium")
    retrieval_score = result.get("retrieval_score")
    distractor_quality = result.get("distractor_quality")

    with k1:
        render_kpi_card(
            "Retrieval Relevance",
            f"{retrieval_score:.2f}" if isinstance(retrieval_score, (int, float)) else "N/A",
            "Topic match only — not factual proof",
            TEAL_ACCENT,
        )
    with k2:
        render_kpi_card(
            "Distractor Quality",
            f"{distractor_quality:.1f} / 100" if isinstance(distractor_quality, (int, float)) else "N/A",
            "Weighted heuristic across wrong options",
            _score_color(distractor_quality if isinstance(distractor_quality, (int, float)) else None),
        )
    with k3:
        review_needed = bool(result.get("needs_review"))
        render_kpi_card(
            "Review Decision",
            "Review Required" if review_needed else "Cleared",
            "Uncertainty is always surfaced",
            WARNING_AMBER if review_needed else SUCCESS_GREEN,
        )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    ev_col, dist_col = st.columns([1.0, 1.15], gap="large")

    with ev_col:
        st.subheader("Retrieved Source Evidence")
        evidence = result.get("evidence") or []
        if not evidence:
            st.info("No source passages were returned for this question.")
        else:
            for idx, passage in enumerate(evidence, start=1):
                locator = passage.get("page", "Unknown")
                sim = passage.get("similarity")
                sim_text = f" · Relevance {sim:.2f}" if isinstance(sim, (int, float)) else ""
                header = f"Passage {idx} — Locator: {locator}{sim_text}"
                with st.expander(header, expanded=(idx == 1)):
                    st.caption(
                        f"Chunk: `{passage.get('chunk_id', 'N/A')}` | "
                        f"Character Span: `{passage.get('char_start', 0)}:{passage.get('char_end', 0)}`"
                    )
                    if isinstance(sim, (int, float)):
                        render_score_bar("Passage Relevance", sim, color=TEAL_ACCENT, max_val=1.0)
                    st.text(passage.get("text", ""))

    with dist_col:
        st.subheader("Distractor Plausibility Breakdown")
        distractors = result.get("distractors") or []
        if not distractors:
            st.info("No distractor scores available.")
        else:
            for item in distractors:
                class_label, class_color, class_bg = format_distractor_badge(
                    item.get("classification", "")
                )
                score = item.get("quality_score")
                with st.container(border=True):
                    head_l, head_r = st.columns([2.5, 1.0])
                    with head_l:
                        st.markdown(
                            f"**Option index `{item.get('option_index')}`:** "
                            f"{html.escape(str(item.get('option', '')))}"
                        )
                    with head_r:
                        render_status_badge(class_label, class_color, bg_color=class_bg)

                    if isinstance(score, (int, float)):
                        render_score_bar(
                            "Overall Distractor Score",
                            float(score),
                            color=_score_color(float(score)),
                            max_val=100.0,
                        )

                    comp = item.get("component_scores") or {}
                    if comp:
                        c_cols = st.columns(len(comp))
                        for c_col, (comp_name, comp_val) in zip(c_cols, comp.items()):
                            with c_col:
                                st.caption(comp_name.replace("_", " ").title())
                                st.markdown(f"**{comp_val}**")

                    item_flags = item.get("flags") or []
                    if item_flags:
                        st.caption("Flags: " + " · ".join(f"`{f}`" for f in item_flags))
                    if item.get("recommendation"):
                        st.info(item["recommendation"])

            table_rows = [
                {
                    "Index": d.get("option_index"),
                    "Distractor": d.get("option"),
                    "Score": f"{d['quality_score']:.1f}" if isinstance(d.get("quality_score"), (int, float)) else "N/A",
                    "Class": format_distractor_badge(d.get("classification", ""))[0],
                    "Flags": ", ".join(d.get("flags") or []) or "None",
                }
                for d in distractors
            ]
            with st.expander("Tabular Distractor Summary"):
                st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

    flags = result.get("flags") or []
    recommendations = result.get("recommendations") or []
    if flags or recommendations:
        st.divider()
        f_col, r_col = st.columns(2, gap="large")
        with f_col:
            st.subheader("Warning Flags")
            if flags:
                for flag in flags:
                    st.warning(flag)
            else:
                st.info("No warning flags raised.")
        with r_col:
            st.subheader("Improvement Recommendations")
            if recommendations:
                for rec in recommendations:
                    st.markdown(
                        f"""
                        <div class="qg-card" style="border-left:4px solid {ROYAL_BLUE};padding:0.75rem 0.95rem;">
                            {html.escape(str(rec))}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No recommendations generated.")


def render_results() -> None:
    """Render the verification results dashboard."""
    st.header("Verification Results Dashboard")
    st.caption("Inspect source traceability, factual grounding status, and distractor plausibility.")
    render_active_source_banner()

    results = st.session_state.get("results", [])
    if not results:
        st.markdown(
            """
            <div class="qg-card" style="text-align:center;padding:2.2rem 1.5rem;">
                <div style="font-size:1.1rem;font-weight:700;color:#0F172A;margin-bottom:0.4rem;">
                    No Verification Reports Yet
                </div>
                <p style="font-size:0.9rem;color:#64748B;margin:0;">
                    Submit an MCQ in <strong>MCQ Workspace</strong> to inspect its supporting passages
                    and distractor scores here.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Go to MCQ Workspace →", type="primary", key="results_empty_nav_btn"):
            navigate_to("MCQ Workspace")
        return

    options = list(range(len(results)))
    default_idx = len(results) - 1
    selected_idx = st.selectbox(
        "Select verified question to inspect",
        options=options,
        index=default_idx,
        format_func=lambda i: (
            f"#{i + 1} [{results[i].get('question_id', 'q')}] "
            f"{str(results[i].get('question', ''))[:75]}"
        ),
        key="results_selector",
    )

    render_single_result(results[selected_idx])
