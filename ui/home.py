"""Landing and About page modules for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import (
    NAVY_DARK,
    ROYAL_BLUE,
    TEAL_ACCENT,
    navigate_to,
)


def render_home() -> None:
    """Render the QuizGuard AI high-fidelity landing page."""
    st.markdown(
        """
        <div class="qg-hero">
            <div class="qg-hero-eyebrow">NextGen Hack 2026 · Problem Statement 08 · AI for Education</div>
            <h1>QUIZGUARD AI</h1>
            <p class="qg-hero-subtitle">Source-Grounded MCQ &amp; Distractor Verifier</p>
            <p class="qg-hero-tagline">Every question backed by evidence. Every option built for learning.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.2, 1.2, 2.6])
    with cta1:
        if st.button(
            "Start Verification →",
            type="primary",
            use_container_width=True,
            key="home_start_btn",
        ):
            navigate_to("Upload Source")
    with cta2:
        if st.button(
            "Open MCQ Workspace",
            type="secondary",
            use_container_width=True,
            key="home_workspace_btn",
        ):
            navigate_to("MCQ Workspace")
    with cta3:
        if st.session_state.get("document_index") is not None:
            st.success(
                f"Source ready: **{st.session_state.get('source_name')}** — "
                "proceed to **MCQ Workspace**."
            )
        else:
            st.info("Step 1: Upload a textbook PDF (≤10 MB) or paste study notes.")

    st.markdown("### The Problem & Worked Example")
    st.caption("AI-generated quizzes look polished on the surface, but often fail educational quality checks.")

    prob_col, ex_col = st.columns([1.05, 1.15], gap="large")
    with prob_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <h4 style="margin-top:0;color:#0F172A;">Why Quizzes Need Auditing</h4>
                <ul style="color:#334155;line-height:1.75;padding-left:1.2rem;margin-bottom:0;">
                    <li><strong>Hallucinated facts</strong> not present in the original study material</li>
                    <li><strong>Marked correct answers</strong> that are wrong or unsupported</li>
                    <li><strong>Trivially weak distractors</strong> students eliminate without learning</li>
                    <li><strong>Ambiguous questions</strong> with more than one defensible answer</li>
                    <li><strong>Zero source traceability</strong> back to exact pages and passages</li>
                    <li><strong>Manual review bottlenecks</strong> across large question banks</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ex_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="font-weight:700;font-size:1.02rem;color:#0F172A;margin-bottom:0.8rem;">
                    Which Python data type is immutable?
                </div>
                <div class="qg-opt qg-opt-neutral">A. List</div>
                <div class="qg-opt qg-opt-correct">B. Tuple &nbsp;(marked correct)</div>
                <div class="qg-opt qg-opt-neutral">C. Dictionary</div>
                <div class="qg-opt qg-opt-weak">D. Elephant</div>
                <p style="font-size:0.84rem;color:#475569;margin:0.75rem 0 0 0;">
                    <strong>Elephant</strong> can be discarded with zero programming knowledge, so it tests nothing.
                    QuizGuard AI flags it as a weak distractor and recommends a same-category alternative.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### How QuizGuard AI Works")
    st.caption("An independent quality-assurance layer: it verifies quizzes, it does not generate them.")

    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:{TEAL_ACCENT};">
                <div style="font-size:0.76rem;text-transform:uppercase;opacity:0.9;font-weight:700;">1 · Inputs</div>
                <h4 style="margin:0.35rem 0;color:#FFFFFF;">Source + Existing MCQs</h4>
                <p style="font-size:0.88rem;margin:0;color:#F0FDFA;">
                    Text-based PDFs or pasted study material paired with MCQs from any AI generator or human author.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:{ROYAL_BLUE};">
                <div style="font-size:0.76rem;text-transform:uppercase;opacity:0.9;font-weight:700;">2 · Verification Engine</div>
                <h4 style="margin:0.35rem 0;color:#FFFFFF;">Evidence, NLI &amp; Scoring</h4>
                <p style="font-size:0.88rem;margin:0;color:#EFF6FF;">
                    Retrieves top-k source spans, evaluates factual support via NLI, scores 5 distractor metrics, and flags ambiguity.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:{NAVY_DARK};">
                <div style="font-size:0.76rem;text-transform:uppercase;color:{TEAL_ACCENT};font-weight:700;">3 · Explainable Output</div>
                <h4 style="margin:0.35rem 0;color:#FFFFFF;">Verdict + Fix Advice</h4>
                <p style="font-size:0.88rem;margin:0;color:#CBD5E1;">
                    Grounding status, exact page &amp; character offsets, 0–100 distractor scores, flags, and CSV/JSON exports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="qg-callout-banner">
            Runs fully on a laptop CPU · No paid AI APIs · No custom training · Transparent, explainable scores
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Who Benefits")
    b1, b2, b3, b4, b5 = st.columns(5, gap="small")
    audiences = [
        (b1, "Teachers & Professors", "Fast review with source traceability", ROYAL_BLUE),
        (b2, "Students", "Practice questions they can trust", TEAL_ACCENT),
        (b3, "Coaching Institutes", "Quality control before publishing", ROYAL_BLUE),
        (b4, "EdTech & Publishers", "Audit layer at scale", TEAL_ACCENT),
        (b5, "AI Quiz Generators", "Automatic output verification", ROYAL_BLUE),
    ]
    for col, title, desc, accent in audiences:
        with col:
            st.markdown(
                f"""
                <div class="qg-card" style="border-top:4px solid {accent};padding:0.85rem 0.9rem;text-align:center;height:100%;">
                    <div style="font-weight:700;font-size:0.88rem;color:#0F172A;margin-bottom:0.35rem;">{title}</div>
                    <div style="font-size:0.8rem;color:#475569;">{desc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_about() -> None:
    """Render the About page detailing architecture, tech stack, and commitments."""
    st.header("About QuizGuard AI")
    st.caption("NextGen Hack 2026 · Problem Statement 08 · AI for Education")

    st.markdown(
        """
        <div class="qg-card" style="border-left:6px solid #2563EB;">
            <strong>Core Principle:</strong> Similarity shows that a source <em>discusses</em> a topic,
            not that an answer is <em>true</em>. QuizGuard AI keeps retrieval relevance, NLI factual
            support, and heuristic distractor quality strictly separated.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Modular Three-Layer Architecture")
    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            """
            <div class="qg-card" style="border-top:4px solid #2563EB;">
                <h4 style="margin-top:0;">Member 1 · Presentation UI</h4>
                <p style="font-size:0.88rem;color:#475569;">
                    Streamlit multi-screen workspace, session lifecycle, evidence inspector,
                    analytics charts, and formula-safe CSV/JSON exports.
                </p>
                <code>feature/streamlit-ui</code>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with a2:
        st.markdown(
            """
            <div class="qg-card" style="border-top:4px solid #14B8A6;">
                <h4 style="margin-top:0;">Member 2 · Document Engine</h4>
                <p style="font-size:0.88rem;color:#475569;">
                    <code>pdfplumber</code> extraction, 120-word/30-overlap chunking with exact
                    character spans, <code>all-MiniLM-L6-v2</code> embeddings, and cosine retrieval.
                </p>
                <code>feature/document-engine</code>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with a3:
        st.markdown(
            """
            <div class="qg-card" style="border-top:4px solid #16A34A;">
                <h4 style="margin-top:0;">Member 3 · AI Verification</h4>
                <p style="font-size:0.88rem;color:#475569;">
                    MCQ validation, <code>nli-deberta-v3-small</code> grounding, 5-parameter
                    distractor scoring (30/30/15/15/10), ambiguity checks, and rule-based advice.
                </p>
                <code>feature/verification-engine</code>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Privacy & Performance Commitments")
    st.markdown(
        """
        - **100% Local CPU Inference:** No external paid AI APIs or cross-session data sharing.
        - **Single-Pass Indexing:** Document embeddings are built once per upload and preserved in `st.session_state`.
        - **Transparent Uncertainty:** Mock preview adapters, missing claims, and heuristic scores are always explicitly labelled.
        """
    )
