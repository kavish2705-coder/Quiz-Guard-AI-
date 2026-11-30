"""MCQ input and batch verification workspace module for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from uuid import uuid4

import streamlit as st

from ui.components import (
    MAX_BATCH_MCQS,
    navigate_to,
    render_active_source_banner,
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
    """Render the single 4-option MCQ submission form."""
    btn_col1, btn_col2, _ = st.columns([1, 1, 2])
    with btn_col1:
        st.button(
            "Load Example Question",
            on_click=_prefill_sample_mcq,
            key="prefill_example_btn",
            use_container_width=True,
        )
    with btn_col2:
        st.button(
            "Clear Form",
            on_click=_clear_mcq_form,
            key="clear_mcq_btn",
            use_container_width=True,
        )

    with st.form("mcq_verification_form"):
        question = st.text_area(
            "Question Stem",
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
            "Marked Correct Answer",
            options=[0, 1, 2, 3],
            format_func=lambda i: f"Option {'ABCD'[i]}",
            horizontal=True,
            key="mcq_correct_idx",
        )

        with st.expander("Optional Declarative Claims (Recommended for NLI Grounding)"):
            st.caption(
                "Provide four aligned declarative statements corresponding to Options A–D, "
                "or leave all four blank to omit `option_claims`."
            )
            claim_a = st.text_input("Claim for Option A", key="mcq_claim_a")
            claim_b = st.text_input("Claim for Option B", key="mcq_claim_b")
            claim_c = st.text_input("Claim for Option C", key="mcq_claim_c")
            claim_d = st.text_input("Claim for Option D", key="mcq_claim_d")

        submitted = st.form_submit_button(
            "Verify Question",
            type="primary",
            disabled=not has_source,
        )

    if submitted:
        options = [opt_a.strip(), opt_b.strip(), opt_c.strip(), opt_d.strip()]
        claims = [claim_a.strip(), claim_b.strip(), claim_c.strip(), claim_d.strip()]

        if not question.strip():
            st.error("Question stem cannot be empty or whitespace only.")
            return
        if any(not opt for opt in options):
            st.error("All four answer options (A, B, C, D) must be filled in.")
            return

        mcq: dict[str, Any] = {
            "question_id": f"q_{uuid4().hex[:8]}",
            "question": question.strip(),
            "options": options,
            "correct_index": correct_index,
        }
        if any(claims):
            if not all(claims):
                st.error(
                    "Please provide all four declarative claims (A–D) or leave all four blank."
                )
                return
            mcq["option_claims"] = claims

        try:
            with st.spinner("Checking evidence and distractor quality..."):
                result = run_mcq_verification(mcq, st.session_state["document_index"])
            st.session_state["latest_result"] = result
            st.session_state["results"].append(result)
            st.success("Verification complete! Inspect the report below or in Verification Results.")
        except (ValueError, RuntimeError) as exc:
            st.error(f"Verification failed: {exc}")

    latest = st.session_state.get("latest_result")
    if latest is not None:
        st.divider()
        st.subheader("Latest Verification Preview")
        if latest.get("is_mock"):
            st.warning(
                "Preview Mode: Results below were generated by the UI preview adapter "
                "pending Member 3's AI verification engine."
            )
        st.markdown(f"**Question:** {latest.get('question')}")
        st.markdown(
            f"**Marked Answer:** `{latest.get('correct_answer')}` | "
            f"**Status:** `{latest.get('grounding_status')}`"
        )
        if st.button("Open Full Verification Results", key="workspace_open_results"):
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
    st.write(
        f"Upload a JSON array of MCQ objects (up to {MAX_BATCH_MCQS} items per batch). "
        "Invalid items are reported individually without stopping valid items."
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
        st.dataframe(batch_errors, use_container_width=True)


def render_workspace() -> None:
    """Render the MCQ input and batch verification workspace."""
    st.header("MCQ Verification Workspace")
    render_active_source_banner()

    has_source = st.session_state.get("document_index") is not None
    tab_single, tab_batch = st.tabs(["Single MCQ", "Batch JSON Upload"])

    with tab_single:
        _render_single_mcq_tab(has_source)
    with tab_batch:
        _render_batch_mcq_tab(has_source)
