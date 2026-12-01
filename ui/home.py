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
    TEAL_DEEP,
    navigate_to,
)


def render_home() -> None:
    """Render the QuizGuard AI high-fidelity landing page."""
    st.markdown(
        """
        <div class="qg-hero">
            <div class="qg-hero-grid">
                <div>
                    <div class="qg-hero-eyebrow">NextGen Hack 2026 · Problem Statement 08 · AI for Education</div>
                    <h1>QUIZGUARD AI</h1>
                    <p class="qg-hero-subtitle">Source-Grounded MCQ &amp; Distractor Verifier</p>
                    <p class="qg-hero-tagline">
                        Every question backed by evidence. Every option built for learning.<br/>
                        An independent quality-assurance layer that audits MCQs against your study material.
                    </p>
                    <div class="qg-hero-chips">
                        <span class="qg-hero-chip">100% Local CPU</span>
                        <span class="qg-hero-chip">Page &amp; Span Citations</span>
                        <span class="qg-hero-chip">5-Metric Distractor Scoring</span>
                        <span class="qg-hero-chip">Zero Paid APIs</span>
                    </div>
                </div>
                <div class="qg-hero-preview">
                    <div style="font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#5EEAD4;margin-bottom:0.55rem;">
                        Sample Audit Snapshot (Contract Preview)
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Factual Grounding</span>
                        <span style="color:#4ADE80;font-weight:700;">● Supported</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Source Locator</span>
                        <span class="qg-mono" style="color:#93C5FD;">Page 12 · 240:280</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Weak Distractor Flag</span>
                        <span style="color:#FCA5A5;font-weight:700;">Option D · 29.5 / 100</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Actionable Advice</span>
                        <span style="color:#FDE68A;font-weight:600;">Replace unrelated option</span>
                    </div>
                </div>
            </div>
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
                "head to **MCQ Workspace**."
            )
        else:
            st.info("Step 1: Upload a text-based PDF (≤10 MB) or paste study notes.")

    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
    st.markdown("### The Problem & Worked Example")
    st.caption("AI-generated quizzes look polished on the surface, but often fail educational quality checks.")

    prob_col, ex_col = st.columns([1.08, 1.12], gap="large")
    with prob_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#2563EB;margin-bottom:0.65rem;">
                    Six Common Quiz Failures
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">01</span>
                    <span><strong>Hallucinated facts</strong> not present in the original study material</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">02</span>
                    <span><strong>Marked correct answers</strong> that are wrong or unsupported</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">03</span>
                    <span><strong>Trivially weak distractors</strong> students eliminate without learning</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">04</span>
                    <span><strong>Ambiguous questions</strong> with more than one defensible answer</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">05</span>
                    <span><strong>Zero source traceability</strong> back to exact pages and passages</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">06</span>
                    <span><strong>Manual review bottlenecks</strong> across large question banks</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ex_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.75rem;">
                    <span style="font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#0D9488;">
                        Worked Example
                    </span>
                    <span style="font-size:0.76rem;font-weight:700;color:#991B1B;background:#FEE2E2;padding:0.18rem 0.6rem;border-radius:999px;">
                        1 Weak Distractor Flagged
                    </span>
                </div>
                <div style="font-weight:700;font-size:1.05rem;color:#0F172A;margin-bottom:0.85rem;">
                    Which Python data type is immutable?
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>A. List</span>
                    <span class="qg-opt-tag" style="color:#475569;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-correct">
                    <span>B. Tuple</span>
                    <span class="qg-opt-tag" style="color:#166534;">Marked Correct</span>
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>C. Dictionary</span>
                    <span class="qg-opt-tag" style="color:#475569;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-weak">
                    <span>D. Elephant</span>
                    <span class="qg-opt-tag" style="color:#991B1B;">29.5 · Weak</span>
                </div>
                <p style="font-size:0.84rem;color:#475569;margin:0.8rem 0 0 0;line-height:1.5;">
                    <strong>Elephant</strong> can be discarded with zero programming knowledge, so it tests nothing.
                    QuizGuard AI flags it as unrelated and recommends a same-category replacement such as <code>Set</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    st.markdown("### How QuizGuard AI Works")
    st.caption("An independent quality-assurance layer: it verifies quizzes, it does not generate them.")

    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,{TEAL_DEEP} 0%,{TEAL_ACCENT} 100%);">
                <div style="font-size:0.74rem;text-transform:uppercase;letter-spacing:0.06em;opacity:0.92;font-weight:700;">Stage 01 · Inputs</div>
                <h4 style="margin:0.4rem 0;color:#FFFFFF;">Source + Existing MCQs</h4>
                <p style="font-size:0.88rem;margin:0;color:#F0FDFA;line-height:1.55;">
                    Upload text-based PDFs or paste study material alongside single or batch MCQs from any generator.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,#1D4ED8 0%,{ROYAL_BLUE} 100%);">
                <div style="font-size:0.74rem;text-transform:uppercase;letter-spacing:0.06em;opacity:0.92;font-weight:700;">Stage 02 · QuizGuard Engine</div>
                <h4 style="margin:0.4rem 0;color:#FFFFFF;">Evidence, NLI &amp; Scoring</h4>
                <p style="font-size:0.88rem;margin:0;color:#EFF6FF;line-height:1.55;">
                    Retrieves top-k source spans, checks factual entailment via NLI, scores 5 distractor signals, and detects ambiguity.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,{NAVY_DARK} 0%,#162442 100%);border:1px solid rgba(148,163,184,0.2);">
                <div style="font-size:0.74rem;text-transform:uppercase;letter-spacing:0.06em;color:#5EEAD4;font-weight:700;">Stage 03 · Outputs</div>
                <h4 style="margin:0.4rem 0;color:#FFFFFF;">Verdict + Fix Advice</h4>
                <p style="font-size:0.88rem;margin:0;color:#CBD5E1;line-height:1.55;">
                    Grounding status, exact page &amp; character spans, 0–100 distractor scores, flags, and CSV/JSON exports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="qg-callout-banner">
            Runs fully on a laptop CPU · No paid APIs · No custom training · Transparent, explainable scores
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
                <div class="qg-card qg-card-hover" style="border-top:4px solid {accent};padding:0.95rem 0.9rem;text-align:center;height:100%;">
                    <div style="font-weight:700;font-size:0.88rem;color:#0F172A;margin-bottom:0.35rem;">{title}</div>
                    <div style="font-size:0.8rem;color:#475569;line-height:1.45;">{desc}</div>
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
        <div class="qg-callout-banner" style="margin-top:0;">
            Core Principle: Similarity shows that a source <em>discusses</em> a topic,
            not that an answer is <em>true</em>. Retrieval relevance, factual support, and
            distractor quality are always evaluated separately.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Modular Three-Layer Architecture")
    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            """
            <div class="qg-card qg-card-hover" style="border-top:4px solid #2563EB;height:100%;">
                <h4 style="margin-top:0;">Member 1 · Presentation UI</h4>
                <p style="font-size:0.88rem;color:#475569;line-height:1.55;">
                    Streamlit multi-screen studio, session lifecycle, evidence inspector,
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
            <div class="qg-card qg-card-hover" style="border-top:4px solid #14B8A6;height:100%;">
                <h4 style="margin-top:0;">Member 2 · Document Engine</h4>
                <p style="font-size:0.88rem;color:#475569;line-height:1.55;">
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
            <div class="qg-card qg-card-hover" style="border-top:4px solid #16A34A;height:100%;">
                <h4 style="margin-top:0;">Member 3 · AI Verification</h4>
                <p style="font-size:0.88rem;color:#475569;line-height:1.55;">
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
