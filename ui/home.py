"""Landing and About page modules for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import navigate_to


def render_home() -> None:
    """Render the QuizGuard AI landing page."""
    st.header("Source-Grounded MCQ & Distractor Verifier")
    st.caption(
        "Every question backed by evidence. Every option built for learning."
    )

    st.markdown(
        """
**QuizGuard AI** is an independent quality-assurance layer for multiple-choice
questions (MCQs). Instead of generating another quiz blindly, it checks existing
questions against your original study material so educators and learners can
spot hallucinated answers, weak distractors, and ambiguous options.
"""
    )

    col_action, col_info = st.columns([1, 2])
    with col_action:
        if st.button(
            "Start Verification",
            type="primary",
            use_container_width=True,
            key="home_start_btn",
        ):
            navigate_to("Upload Source")
    with col_info:
        if st.session_state.get("document_index") is not None:
            st.success(
                f"Source ready: **{st.session_state.get('source_name')}**. "
                "Head to **MCQ Workspace** to verify questions."
            )
        else:
            st.info("Step 1: Upload a textbook PDF or paste educational text.")

    st.divider()

    st.subheader("Core Capabilities")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("#### 1. Source Traceability")
        st.write(
            "Extracts text-based PDFs page by page or pasted passages, preserving "
            "page/section locators and exact character spans."
        )
    with c2:
        st.markdown("#### 2. Factual Grounding")
        st.write(
            "Retrieves top supporting passages and separates semantic relevance "
            "from factual verification using Natural Language Inference (NLI)."
        )
    with c3:
        st.markdown("#### 3. Distractor Quality")
        st.write(
            "Scores wrong options on relevance, similarity to the answer, length "
            "parity, structural consistency, and duplicate detection."
        )

    st.divider()

    st.subheader("Worked Example")
    with st.container(border=True):
        st.markdown("**Question:** Which of the following Python data types is immutable?")
        st.markdown(
            "- A. List\n"
            "- B. Tuple *(Marked Correct)*\n"
            "- C. Dictionary\n"
            "- D. **Elephant** *(Weak distractor — unrelated to Python data types)*"
        )
        st.caption(
            "QuizGuard AI flags Option D as unrelated and recommends replacing it "
            "with a same-category alternative such as `Set` (subject to teacher review)."
        )

    st.subheader("How to Use")
    st.markdown(
        """
1. **Upload Source:** Upload a text-based PDF (up to 10 MB) or paste study material.
2. **Verify MCQs:** Enter a 4-option MCQ (with optional factual claims) or upload a JSON batch.
3. **Inspect Results:** Review grounding status, exact source quotes, and distractor scores.
4. **Analyze & Export:** View quiz-wide quality metrics and download CSV or JSON reports.
"""
    )


def render_about() -> None:
    """Render the About page detailing team roles, stack, and principles."""
    st.header("About QuizGuard AI")
    st.markdown(
        """
**Event:** NextGen Hack 2026 — Problem Statement 08 (AI for Education)  
**Tagline:** *Every question backed by evidence. Every option built for learning.*
"""
    )

    st.subheader("Team Architecture & Ownership")
    st.markdown(
        """
- **Member 1 — Streamlit Application Engineer (`feature/streamlit-ui`):** Presentation layer, session lifecycle, results dashboard, analytics, and report exports.
- **Member 2 — Document Intelligence Engineer (`feature/document-engine`):** PDF extraction (`pdfplumber`), page-aware chunking with offsets, `all-MiniLM-L6-v2` embeddings, and semantic retrieval.
- **Member 3 — AI Verification Engineer (`feature/verification-engine`):** MCQ validation, NLI factual grounding (`nli-deberta-v3-small`), distractor plausibility scoring, ambiguity detection, and recommendations.
"""
    )

    st.subheader("Reliability & Explainability Commitments")
    st.markdown(
        """
- **Local-First Processing:** Runs locally on CPU with no external paid AI APIs.
- **Similarity Is Not Truth:** Retrieval relevance scores are always displayed separately from factual support status.
- **No Silent Data Loss:** Session state isolates uploaded sources per session and clears stale results when the source changes.
"""
    )
