"""Verification results dashboard module for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from ui.components import (
    format_distractor_class,
    format_grounding_status,
    navigate_to,
    render_active_source_banner,
    render_status_badge,
)


def render_single_result(result: dict[str, Any]) -> None:
    """Render a complete verification report for a single MCQ result."""
    if result.get("is_mock"):
        st.warning(
            "Preview Mode: This report comes from the UI preview adapter while Member 2/3 "
            "backend engines are pending. No real NLI or embedding accuracy is claimed."
        )

    if result.get("needs_review"):
        st.warning(
            "Human Review Recommended: Check the supporting passage, factual status, "
            "and distractor flags before using this question."
        )

    st.subheader(result.get("question", "Untitled Question"))
    st.markdown(f"**Marked Correct Answer:** `{result.get('correct_answer', 'N/A')}`")

    status_label, status_color = format_grounding_status(result.get("grounding_status", ""))
    st.markdown("**Factual Grounding Status:**")
    render_status_badge(status_label, status_color)

    m1, m2, m3 = st.columns(3)
    retrieval_score = result.get("retrieval_score")
    m1.metric(
        "Retrieval Relevance (not factual truth)",
        f"{retrieval_score:.2f}" if isinstance(retrieval_score, (int, float)) else "N/A",
    )

    distractor_quality = result.get("distractor_quality")
    m2.metric(
        "Overall Distractor Quality",
        f"{distractor_quality:.1f} / 100" if isinstance(distractor_quality, (int, float)) else "N/A",
    )
    m3.metric("Review Required", "Yes" if result.get("needs_review") else "No")

    st.divider()
    st.subheader("Retrieved Source Evidence")
    evidence = result.get("evidence") or []
    if not evidence:
        st.info("No source passages were returned for this question.")
    else:
        for idx, passage in enumerate(evidence, start=1):
            locator = passage.get("page", "Unknown")
            sim = passage.get("similarity")
            sim_text = f" | Relevance: {sim:.2f}" if isinstance(sim, (int, float)) else ""
            header = f"Passage {idx} — Locator: {locator}{sim_text}"
            with st.expander(header, expanded=(idx == 1)):
                st.caption(
                    f"Chunk ID: `{passage.get('chunk_id', 'N/A')}` | "
                    f"Character Span: `{passage.get('char_start', 0)}:{passage.get('char_end', 0)}`"
                )
                st.text(passage.get("text", ""))

    st.divider()
    st.subheader("Distractor Plausibility Analysis")
    distractors = result.get("distractors") or []
    if not distractors:
        st.info("No distractor scores available.")
    else:
        table_rows = []
        for item in distractors:
            class_label, _ = format_distractor_class(item.get("classification", ""))
            score = item.get("quality_score")
            table_rows.append(
                {
                    "Option Index": item.get("option_index"),
                    "Distractor": item.get("option"),
                    "Quality Score": f"{score:.1f}" if isinstance(score, (int, float)) else "N/A",
                    "Classification": class_label,
                    "Flags": ", ".join(item.get("flags") or []) or "None",
                }
            )
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

        for item in distractors:
            class_label, class_color = format_distractor_class(item.get("classification", ""))
            with st.container(border=True):
                c_left, c_right = st.columns([3, 1])
                with c_left:
                    st.markdown(
                        f"**Option index `{item.get('option_index')}`:** {item.get('option', '')}"
                    )
                with c_right:
                    render_status_badge(class_label, class_color)

                comp = item.get("component_scores") or {}
                if comp:
                    st.caption(
                        " | ".join(
                            f"{k.replace('_', ' ').title()}: {v}"
                            for k, v in comp.items()
                        )
                    )
                if item.get("recommendation"):
                    st.write(f"Recommendation: {item['recommendation']}")

    flags = result.get("flags") or []
    recommendations = result.get("recommendations") or []
    if flags or recommendations:
        st.divider()
        f_col, r_col = st.columns(2)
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
                    st.write(f"- {rec}")
            else:
                st.info("No recommendations generated.")


def render_results() -> None:
    """Render the verification results dashboard."""
    st.header("Verification Results Dashboard")
    render_active_source_banner()

    results = st.session_state.get("results", [])
    if not results:
        st.info(
            "No MCQs have been verified in this session yet. "
            "Submit a question in **MCQ Workspace** to see its evidence and distractor report."
        )
        if st.button("Go to MCQ Workspace", key="results_empty_nav_btn"):
            navigate_to("MCQ Workspace")
        return

    options = list(range(len(results)))
    default_idx = len(results) - 1
    selected_idx = st.selectbox(
        "Select verified question",
        options=options,
        index=default_idx,
        format_func=lambda i: (
            f"#{i + 1} [{results[i].get('question_id', 'q')}] "
            f"{str(results[i].get('question', ''))[:70]}"
        ),
        key="results_selector",
    )

    render_single_result(results[selected_idx])
