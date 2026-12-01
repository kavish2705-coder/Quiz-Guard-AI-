"""Analytics and report export module for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import streamlit as st

from ui.components import (
    ACCENT_BLUE,
    ACCENT_EMERALD,
    BORDER_SUBTLE,
    ERROR_RED,
    SUCCESS_GREEN,
    WARNING_AMBER,
    format_grounding_status,
    navigate_to,
    render_active_source_banner,
    render_kpi_card,
    sanitize_csv_cell,
)


def _to_json_safe(value: Any) -> Any:
    """Recursively convert NumPy/custom scalars into plain JSON-serializable primitives."""
    if isinstance(value, dict):
        return {str(k): _to_json_safe(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_to_json_safe(v) for v in value]
    if hasattr(value, "item"):
        return value.item()
    return value


def render_analytics() -> None:
    """Render quiz-level analytics metrics, charts, and CSV/JSON exports."""
    st.header("Quiz Analytics & Report Exports")
    st.caption(
        "Aggregate session verification results and export audit-ready JSON or CSV reports."
    )
    render_active_source_banner()

    results = st.session_state.get("results", [])
    if not results:
        st.markdown(
            """
            <div class="qg-card" style="text-align:center;padding:2.4rem 1.5rem;">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#6B7280;font-weight:600;margin-bottom:0.4rem;">
                    TELEMETRY IDLE
                </div>
                <div style="font-size:1.05rem;font-weight:600;color:#F3F4F6;margin-bottom:0.4rem;">
                    No Analytics Data Yet
                </div>
                <p style="font-size:0.86rem;color:#9CA3AF;margin:0;">
                    Verify one or more MCQs in <strong>MCQ Workspace</strong> to populate
                    quiz-wide metrics, distributions, and downloadable reports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Go to MCQ Workspace →", type="primary", key="analytics_empty_nav_btn"):
            navigate_to("MCQ Workspace")
        return

    total_mcqs = len(results)
    supported_count = sum(
        1 for r in results if str(r.get("grounding_status", "")).lower() == "supported"
    )
    contradicted_count = sum(
        1 for r in results if str(r.get("grounding_status", "")).lower() == "contradicted"
    )
    review_count = sum(1 for r in results if bool(r.get("needs_review")))

    weak_distractors = 0
    duplicate_options = 0
    quality_values: list[float] = []

    for r in results:
        dq = r.get("distractor_quality")
        if isinstance(dq, (int, float)):
            quality_values.append(float(dq))
        for d in r.get("distractors") or []:
            cls_name = str(d.get("classification", "")).lower()
            flags_lower = " ".join(str(f).lower() for f in (d.get("flags") or []))
            if cls_name == "weak":
                weak_distractors += 1
            if cls_name == "duplicate" or "duplicate" in flags_lower:
                duplicate_options += 1

    mean_quality = (
        f"{sum(quality_values) / len(quality_values):.1f}"
        if quality_values
        else "N/A"
    )

    k1, k2, k3 = st.columns(3, gap="medium")
    with k1:
        render_kpi_card("Total Verified MCQs", str(total_mcqs), "Current active source", BORDER_SUBTLE)
    with k2:
        render_kpi_card("Supported", str(supported_count), "Backed by retrieved passage", SUCCESS_GREEN)
    with k3:
        render_kpi_card("Contradicted", str(contradicted_count), "Conflicts with source", ERROR_RED)

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    k4, k5, k6 = st.columns(3, gap="medium")
    with k4:
        render_kpi_card(
            "Needs Review",
            str(review_count),
            "May overlap with supported MCQs",
            WARNING_AMBER,
        )
    with k5:
        render_kpi_card(
            "Weak / Duplicate Options",
            f"{weak_distractors} / {duplicate_options}",
            "Weak distractors / Duplicates",
            ERROR_RED,
        )
    with k6:
        render_kpi_card(
            "Mean Heuristic Quality",
            mean_quality,
            "0–100 heuristic (not accuracy)",
            ACCENT_EMERALD,
        )

    st.divider()

    chart_col1, chart_col2 = st.columns(2, gap="large")
    with chart_col1:
        with st.container(border=True):
            st.subheader("Factual Grounding Distribution")
            status_series = pd.Series(
                [format_grounding_status(r.get("grounding_status", ""))[0] for r in results]
            ).value_counts()
            st.bar_chart(status_series, color=ACCENT_BLUE)

    with chart_col2:
        with st.container(border=True):
            st.subheader("Distractor Classification Distribution")
            distractor_classes = [
                str(d.get("classification", "unknown")).replace("_", " ").title()
                for r in results
                for d in (r.get("distractors") or [])
            ]
            if distractor_classes:
                st.bar_chart(pd.Series(distractor_classes).value_counts(), color=ACCENT_EMERALD)
            else:
                st.info("No distractor classifications recorded yet.")

    st.subheader("Verification Audit Table")
    summary_rows = []
    for r in results:
        summary_rows.append(
            {
                "question_id": r.get("question_id", ""),
                "question": r.get("question", ""),
                "correct_answer": r.get("correct_answer", ""),
                "grounding_status": r.get("grounding_status", ""),
                "retrieval_score": r.get("retrieval_score"),
                "distractor_quality": r.get("distractor_quality"),
                "needs_review": bool(r.get("needs_review")),
                "flags": "; ".join(str(f) for f in (r.get("flags") or [])),
            }
        )
    summary_df = pd.DataFrame(summary_rows)
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    st.divider()
    with st.container(border=True):
        st.subheader("Export Verification Reports")
        st.caption(
            "JSON preserves nested evidence & distractor scores (without NumPy embeddings). "
            "CSV provides a spreadsheet-safe flat summary."
        )

        json_payload = json.dumps(
            {
                "source_name": st.session_state.get("source_name"),
                "source_type": st.session_state.get("source_type"),
                "results": _to_json_safe(results),
            },
            ensure_ascii=False,
            indent=2,
        )

        safe_csv_df = summary_df.copy()
        for col in safe_csv_df.columns:
            safe_csv_df[col] = safe_csv_df[col].map(sanitize_csv_cell)
        csv_payload = safe_csv_df.to_csv(index=False).encode("utf-8")

        exp_col1, exp_col2 = st.columns(2)
        with exp_col1:
            st.download_button(
                "Download Full JSON Report",
                data=json_payload,
                file_name="quizguard-report.json",
                mime="application/json",
                type="primary",
                use_container_width=True,
                key="download_json_btn",
            )
        with exp_col2:
            st.download_button(
                "Download Summary CSV Report",
                data=csv_payload,
                file_name="quizguard-summary.csv",
                mime="text/csv",
                use_container_width=True,
                key="download_csv_btn",
            )
