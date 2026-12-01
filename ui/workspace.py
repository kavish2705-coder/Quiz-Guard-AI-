"""MCQ input and batch verification workspace module for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import streamlit as st

from ui.components import (
    MAX_BATCH_MCQS,
    format_grounding_badge,
    navigate_to,
    render_active_source_banner,
    render_status_badge,
    run_mcq_verification,
    validate_mcq_dict,
)

SAMPLE_MCQS_PATH = Path(__file__).resolve().parent.parent / "sample_data" / "sample_mcqs.json"


def _prefill_sample_mcq() -> None:
    """Populate session state widget keys with the worked example MCQ."""
    st.session_state["mcq_question_input"] = "Which Python data type is immutable?"
    st.session_state["mcq_opt_a"] = "List"
    st.session_state["mcq_opt_b"] = "Tuple"
    st.session_state["mcq_opt_c"] = "Dictionary"
    st.session_state["mcq_opt_d"] = "Elephant"
    st.session_state["mcq_correct_idx"] = 1
    st.session_state["mcq_claim_a"] = "List is an immutable Python data type."
    st.session_state["mcq_claim_b"] = "Tuple is an immutable Python data type."
    st.session_state["mcq_claim_c"] = "Dictionary is an immutable Python data type."
    st.session_state["mcq_claim_d"] = "Elephant is an immutable Python data type."


def _clear_mcq_form() -> None:
    """Reset MCQ form widget keys."""
    for key in (
        "mcq_question_input",
        "mcq_opt_a",
        "mcq_opt_b",
        "mcq_opt_c",
        "mcq_opt_d",
        "mcq_claim_a",
        "mcq_claim_b",
        "mcq_claim_c",
        "mcq_claim_d",
    ):
        st.session_state[key] = ""
    st.session_state["mcq_correct_idx"] = 0


def _render_single_mcq_tab(has_source: bool) -> None:
    """Render the single 4-option MCQ submission form and live preview."""
    form_col, preview_col = st.columns([1.25, 0.95], gap="large")

    with form_col:
        t1, t2 = st.columns(2)
        with t1:
            st.button(
                "Load Worked Example",
                on_click=_prefill_sample_mcq,
                key="prefill_example_btn",
                use_container_width=True,
            )
        with t2:
            st.button(
                "Clear Form",
                on_click=_clear_mcq_form,
                key="clear_mcq_btn",
                use_container_width=True,
            )

        with st.form("mcq_verification_form"):
            question = st.text_area(
                "Question Stem",
                height=95,
                placeholder="Enter the multiple-choice question...",
                key="mcq_question_input",
            )

            c1, c2 = st.columns(2)
            with c1:
                opt_a = st.text_input("Option A", key="mcq_opt_a")
                opt_c = st.text_input("Option C", key="mcq_opt_c")
            with c2:
                opt_b = st.text_input("Option B", key="mcq_opt_b")
                opt_d = st.text_input("Option D", key="mcq_opt_d")

            correct_index = st.radio(
                "Marked Correct Answer (zero-based index)",
                options=[0, 1, 2, 3],
                format_func=lambda i: f"Option {'ABCD'[i]}",
                horizontal=True,
                key="mcq_correct_idx",
            )

            with st.expander("Optional Declarative Claims (for NLI Grounding)"):
                st.caption(
                    "Provide four aligned declarative statements for Options A–D, "
                    "or leave all four blank to omit `option_claims`."
                )
                claim_a = st.text_input("Claim A", key="mcq_claim_a")
                claim_b = st.text_input("Claim B", key="mcq_claim_b")
                claim_c = st.text_input("Claim C", key="mcq_claim_c")
                claim_d = st.text_input("Claim D", key="mcq_claim_d")

            submitted = st.form_submit_button(
                "Verify Question →",
                type="primary",
                use_container_width=True,
                disabled=not has_source,
            )

        if submitted:
            options = [opt_a.strip(), opt_b.strip(), opt_c.strip(), opt_d.strip()]
            claims = [claim_a.strip(), claim_b.strip(), claim_c.strip(), claim_d.strip()]

            if not question.strip():
                st.error("Question stem cannot be empty or whitespace only.")
            elif any(not opt for opt in options):
                st.error("All four answer options (A, B, C, D) must be filled in.")
            elif any(claims) and not all(claims):
                st.error(
                    "Please provide all four declarative claims (A–D) or leave all four blank."
                )
            else:
                mcq: dict[str, Any] = {
                    "question_id": f"q_{uuid4().hex[:8]}",
                    "question": question.strip(),
                    "options": options,
                    "correct_index": correct_index,
                }
                if all(claims):
                    mcq["option_claims"] = claims

                try:
                    with st.spinner("Retrieving evidence and scoring distractors..."):
                        result = run_mcq_verification(mcq, st.session_state["document_index"])
                    st.session_state["latest_result"] = result
                    st.session_state["results"].append(result)
                    st.success("Verification complete! Inspect the summary card on the right.")
                except (ValueError, RuntimeError) as exc:
                    st.error(f"Verification failed: {exc}")

    with preview_col:
        st.subheader("Live Preview & Verdict")
        latest = st.session_state.get("latest_result")

        if latest is None:
            q_preview = (st.session_state.get("mcq_question_input") or "").strip()
            opts_preview = [
                (st.session_state.get(k) or "").strip()
                for k in ("mcq_opt_a", "mcq_opt_b", "mcq_opt_c", "mcq_opt_d")
            ]
            idx_preview = st.session_state.get("mcq_correct_idx", 0)

            if q_preview or any(opts_preview):
                pills = []
                for idx, letter in enumerate("ABCD"):
                    text_val = html.escape(opts_preview[idx] or f"Option {letter} (empty)")
                    cls = "qg-opt-correct" if idx == idx_preview else "qg-opt-neutral"
                    tag = '<span class="qg-opt-tag" style="color:#34D399;">Marked Correct</span>' if idx == idx_preview else ""
                    pills.append(f'<div class="qg-opt {cls}"><span>{letter}. {text_val}</span>{tag}</div>')
                st.markdown(
                    f"""
                    <div class="qg-card">
                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;font-weight:600;text-transform:uppercase;color:#6B7280;margin-bottom:0.4rem;">
                            DRAFT MCQ CONTRACT
                        </div>
                        <div style="font-weight:600;color:#F3F4F6;margin-bottom:0.75rem;">
                            {html.escape(q_preview or "Enter question stem...")}
                        </div>
                        {"".join(pills)}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div class="qg-card" style="text-align:center;padding:2.2rem 1.2rem;">
                        <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;color:#6B7280;font-weight:600;margin-bottom:0.4rem;">
                            VERIFICATION WORKSPACE READY
                        </div>
                        <div style="font-weight:600;color:#F3F4F6;margin-bottom:0.4rem;">Awaiting Question Input</div>
                        <p style="font-size:0.86rem;color:#9CA3AF;margin:0;">
                            Fill in a question on the left or click <strong>Load Worked Example</strong>
                            and submit to inspect factual grounding and distractor quality.
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            if latest.get("is_mock"):
                st.warning("Preview Adapter Active (pending full `sentence-transformers` environment).")

            label, color, bg = format_grounding_badge(latest.get("grounding_status", ""))
            with st.container(border=True):
                render_status_badge(label, color, bg_color=bg)
                st.markdown(f"**{latest.get('question')}**")
                st.caption(f"Marked Correct Answer: `{latest.get('correct_answer')}`")

                ret_score = latest.get("retrieval_score")
                dq_score = latest.get("distractor_quality")
                m1, m2 = st.columns(2)
                m1.metric(
                    "Retrieval Relevance",
                    f"{ret_score:.2f}" if isinstance(ret_score, (int, float)) else "N/A",
                )
                m2.metric(
                    "Distractor Quality",
                    f"{dq_score:.1f}/100" if isinstance(dq_score, (int, float)) else "N/A",
                )

                if st.button(
                    "Open Full Verification Report →",
                    type="primary",
                    use_container_width=True,
                    key="workspace_open_results",
                ):
                    navigate_to("Verification Results")


def _process_batch_records(records: Any) -> None:
    """Validate and verify a JSON array of MCQ dictionaries item by item."""
    if not isinstance(records, list) or not records:
        st.error("Batch JSON must be a non-empty array of MCQ objects.")
        return

    if len(records) > MAX_BATCH_MCQS:
        st.error(
            f"Batch size ({len(records)}) exceeds the limit of {MAX_BATCH_MCQS} MCQs per run."
        )
        return

    document_index = st.session_state["document_index"]
    progress = st.progress(0, text="Starting batch verification...")
    success_count = 0
    errors: list[dict[str, Any]] = []

    for idx, item in enumerate(records, start=1):
        qid = (
            item.get("question_id")
            if isinstance(item, dict) and item.get("question_id")
            else f"row_{idx}"
        )
        try:
            validate_mcq_dict(item)
            mcq = dict(item)
            mcq.setdefault("question_id", qid)
            result = run_mcq_verification(mcq, document_index)
            st.session_state["latest_result"] = result
            st.session_state["results"].append(result)
            success_count += 1
        except (ValueError, RuntimeError, TypeError) as exc:
            errors.append({"row": idx, "question_id": qid, "error": str(exc)})

        progress.progress(idx / len(records), text=f"Processed {idx} of {len(records)} MCQs")

    st.session_state["batch_errors"] = errors
    if success_count:
        st.success(f"Verified {success_count} of {len(records)} MCQs.")
    if errors:
        st.warning(f"{len(errors)} MCQ item(s) failed validation and were skipped.")


def _render_batch_mcq_tab(has_source: bool) -> None:
    """Render the JSON batch MCQ upload and verification panel."""
    with st.container(border=True):
        st.write(
            f"Upload a JSON array of MCQ objects (up to {MAX_BATCH_MCQS} items per batch). "
            "Invalid rows are captured below without halting valid items."
        )

        uploaded_json = st.file_uploader(
            "Upload MCQ batch (.json)",
            type=["json"],
            key="batch_mcq_uploader",
        )

        col1, col2 = st.columns(2)
        with col1:
            run_uploaded = st.button(
                "Verify Uploaded Batch",
                type="primary",
                disabled=not has_source or uploaded_json is None,
                key="run_uploaded_batch_btn",
                use_container_width=True,
            )
        with col2:
            run_sample = st.button(
                "Run sample_data/sample_mcqs.json",
                disabled=not has_source or not SAMPLE_MCQS_PATH.exists(),
                key="run_sample_batch_btn",
                use_container_width=True,
            )

        if run_uploaded and uploaded_json is not None:
            try:
                payload = json.loads(uploaded_json.getvalue().decode("utf-8"))
                _process_batch_records(payload)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                st.error(f"Invalid JSON file: {exc}")

        if run_sample:
            try:
                payload = json.loads(SAMPLE_MCQS_PATH.read_text(encoding="utf-8"))
                _process_batch_records(payload)
            except (OSError, json.JSONDecodeError) as exc:
                st.error(f"Could not load sample_mcqs.json: {exc}")

    batch_errors = st.session_state.get("batch_errors", [])
    if batch_errors:
        st.subheader("Batch Validation Errors")
        st.dataframe(batch_errors, use_container_width=True, hide_index=True)


def render_workspace() -> None:
    """Render the MCQ input and batch verification workspace."""
    st.header("MCQ Verification Workspace")
    st.caption("Submit single MCQs or JSON batches to audit against your active source.")
    render_active_source_banner()

    has_source = st.session_state.get("document_index") is not None
    tab_single, tab_batch = st.tabs(["Single MCQ Editor", "Batch JSON Import"])

    with tab_single:
        _render_single_mcq_tab(has_source)
    with tab_batch:
        _render_batch_mcq_tab(has_source)
