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
    ACCENT_EMERALD,
    ERROR_RED,
    SUCCESS_GREEN,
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
    """Render a clean, tactile verification report for a single MCQ."""
    if result.get("is_mock"):
        st.warning(
            "Preview mode: this report comes from the UI preview adapter while "
            "`sentence-transformers` is not installed. No NLI accuracy is claimed."
        )

    if result.get("needs_review"):
        st.warning(
            "Review recommended: inspect the supporting passage, factual status, "
            "and distractor flags before using this question."
        )

    status_label, status_color, status_bg = format_grounding_badge(
        result.get("grounding_status", "")
    )

    safe_qid = html.escape(str(result.get("question_id", "N/A")))
    safe_q = html.escape(str(result.get("question", "Untitled Question")))
    safe_ans = html.escape(str(result.get("correct_answer", "N/A")))

    st.markdown(
        f"""
        <div class="qg-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.75rem;">
                <div style="flex:1;min-width:260px;">
                    <span class="qg-span-chip">{safe_qid}</span>
                    <h3 style="margin:0.45rem 0 0.5rem 0;color:#EDF2F7;">{safe_q}</h3>
                    <div style="font-size:0.88rem;color:#A0AEC0;">
                        Marked answer:
                        <strong style="color:#EDF2F7;margin-left:0.25rem;">{safe_ans}</strong>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.72rem;font-weight:600;color:#718096;margin-bottom:0.3rem;">
                        Factual grounding
                    </div>
                    <span style="display:inline-block;padding:0.28rem 0.78rem;border-radius:8px;font-size:0.82rem;font-weight:600;color:{status_color};background:{status_bg};border:1px solid {status_color}38;">
                        {html.escape(status_label)}
                    </span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3 = st.columns(3, gap="medium")
    retrieval_score = result.get("retrieval_score")
    distractor_quality = result.get("distractor_quality")

    with k1:
        render_kpi_card(
            "Retrieval Relevance",
            f"{retrieval_score:.2f}" if isinstance(retrieval_score, (int, float)) else "N/A",
            "Topic match only — not factual proof",
        )
    with k2:
        render_kpi_card(
            "Distractor Quality",
            f"{distractor_quality:.1f} / 100" if isinstance(distractor_quality, (int, float)) else "N/A",
            "Weighted heuristic across wrong options",
        )
    with k3:
        review_needed = bool(result.get("needs_review"))
        render_kpi_card(
            "Review Status",
            "Review Required" if review_needed else "Cleared",
            "Uncertainty is always surfaced",
        )

    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)

    ev_col, dist_col = st.columns([1.0, 1.15], gap="large")

    with ev_col:
        st.subheader("Retrieved Source Evidence")
        evidence = result.get("evidence") or []
        if not evidence:
            st.markdown(
                """
                <div class="qg-card">
                    <div style="font-weight:600;color:#FBBF24;margin-bottom:0.25rem;">No matching passages found</div>
                    <div style="font-size:0.85rem;color:#A0AEC0;">
                        Check that the uploaded source covers this concept or confirm vector retrieval is active.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            for idx, passage in enumerate(evidence, start=1):
                locator = passage.get("page", "Unknown")
                sim = passage.get("similarity")
                sim_text = f" · Relevance {sim:.2f}" if isinstance(sim, (int, float)) else ""
                header = f"Passage {idx} — Locator: {locator}{sim_text}"
                with st.expander(header, expanded=(idx == 1)):
                    st.markdown(
                        f'<span class="qg-span-chip">{html.escape(str(passage.get("chunk_id", "N/A")))}</span>'
                        f'<span class="qg-span-chip">Span {passage.get("char_start", 0)}:{passage.get("char_end", 0)}</span>',
                        unsafe_allow_html=True,
                    )
                    if isinstance(sim, (int, float)):
                        render_score_bar("Passage relevance", sim, color=ACCENT_EMERALD, max_val=1.0)
                    st.text(passage.get("text", ""))

    with dist_col:
        st.subheader("Distractor Plausibility")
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
                    head_l, head_r = st.columns([2.4, 1.0])
                    with head_l:
                        st.markdown(
                            f"**Option `{item.get('option_index')}`:** "
                            f"{html.escape(str(item.get('option', '')))}"
                        )
                    with head_r:
                        render_status_badge(class_label, class_color, bg_color=class_bg)

                    if isinstance(score, (int, float)):
                        render_score_bar(
                            "Overall distractor score",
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
            with st.expander("Tabular distractor summary"):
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
                        <div class="qg-card" style="padding:0.8rem 1rem;color:#CBD5E0;">
                            {html.escape(str(rec))}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No recommendations generated.")


def render_results() -> None:
    """Render the verification results dashboard."""
    st.header("Verification Results")
    st.caption("Inspect source citations, factual grounding status, and distractor plausibility.")
    render_active_source_banner()

    results = st.session_state.get("results", [])
    if not results:
        st.markdown(
            """
            <div class="qg-card" style="text-align:center;padding:2.4rem 1.5rem;">
                <div style="font-size:1.05rem;font-weight:600;color:#EDF2F7;margin-bottom:0.4rem;">
                    No verification reports yet
                </div>
                <p style="font-size:0.87rem;color:#A0AEC0;margin:0;">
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
