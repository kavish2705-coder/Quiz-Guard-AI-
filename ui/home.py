"""Landing and About page modules for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import (
    ROYAL_BLUE,
    TEAL_ACCENT,
    VIOLET_ACCENT,
    navigate_to,
)


def render_home() -> None:
    """Render the QuizGuard AI futuristic landing command deck."""
    st.markdown(
        """
        <div class="qg-hero">
            <div class="qg-hero-grid">
                <div>
                    <div class="qg-hero-eyebrow">
                        <span class="qg-pulse-dot"></span>
                        SYSTEM ONLINE // NEXTGEN HACK 2026 · PS-08
                    </div>
                    <h1>QUIZGUARD AI</h1>
                    <p class="qg-hero-subtitle">Source-Grounded MCQ &amp; Distractor Verifier</p>
                    <p class="qg-hero-tagline">
                        Every question backed by evidence. Every option built for learning.<br/>
                        An independent neural QA layer that audits assessments against your source text.
                    </p>
                    <div class="qg-hero-chips">
                        <span class="qg-hero-chip">⚡ 100% Local CPU</span>
                        <span class="qg-hero-chip">📍 Page &amp; Span Offsets</span>
                        <span class="qg-hero-chip">🎯 5-Metric Distractor Engine</span>
                        <span class="qg-hero-chip">🔒 Zero Paid APIs</span>
                    </div>
                </div>
                <div class="qg-hero-preview">
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#22D3EE;margin-bottom:0.6rem;">
                        LIVE AUDIT TELEMETRY // CONTRACT PREVIEW
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Factual Grounding</span>
                        <span style="color:#34D399;font-weight:700;">● SUPPORTED</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Source Locator</span>
                        <span class="qg-mono" style="color:#67E8F9;">PAGE 12 · 240:280</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Distractor Anomaly</span>
                        <span style="color:#FB7185;font-weight:700;">OPT D · 29.5 / 100</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Actionable Fix</span>
                        <span style="color:#FBBF24;font-weight:600;">Replace unrelated option</span>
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
            st.info("Step 01: Upload a text-based PDF (≤10 MB) or paste study notes.")

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)
    st.markdown("### Diagnostic Problem & Worked Example")
    st.caption("AI-generated quizzes look polished on the surface, but often fail educational quality checks.")

    prob_col, ex_col = st.columns([1.08, 1.12], gap="large")
    with prob_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#60A5FA;margin-bottom:0.7rem;">
                    06 FAILURE MODES DETECTED
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">01</span>
                    <span><strong style="color:#F8FAFC;">Hallucinated facts</strong> not present in the original study material</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">02</span>
                    <span><strong style="color:#F8FAFC;">Marked correct answers</strong> that are wrong or unsupported</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">03</span>
                    <span><strong style="color:#F8FAFC;">Trivially weak distractors</strong> students eliminate without learning</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">04</span>
                    <span><strong style="color:#F8FAFC;">Ambiguous questions</strong> with more than one defensible answer</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">05</span>
                    <span><strong style="color:#F8FAFC;">Zero source traceability</strong> back to exact pages and passages</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">06</span>
                    <span><strong style="color:#F8FAFC;">Manual review bottlenecks</strong> across large question banks</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ex_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;">
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#22D3EE;">
                        WORKED DIAGNOSTIC
                    </span>
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;font-weight:700;color:#FB7185;background:rgba(244,63,94,0.16);border:1px solid rgba(251,113,133,0.4);padding:0.2rem 0.62rem;border-radius:999px;">
                        1 WEAK DISTRACTOR
                    </span>
                </div>
                <div style="font-weight:700;font-size:1.06rem;color:#F8FAFC;margin-bottom:0.85rem;">
                    Which Python data type is immutable?
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>A. List</span>
                    <span class="qg-opt-tag" style="color:#CBD5E1;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-correct">
                    <span>B. Tuple</span>
                    <span class="qg-opt-tag" style="color:#34D399;">Marked Correct</span>
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>C. Dictionary</span>
                    <span class="qg-opt-tag" style="color:#CBD5E1;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-weak">
                    <span>D. Elephant</span>
                    <span class="qg-opt-tag" style="color:#FB7185;">29.5 · Weak</span>
                </div>
                <p style="font-size:0.84rem;color:#94A3B8;margin:0.85rem 0 0 0;line-height:1.55;">
                    <strong style="color:#F8FAFC;">Elephant</strong> can be discarded with zero programming knowledge, so it tests nothing.
                    QuizGuard AI flags it as unrelated and recommends a same-category replacement such as <code>Set</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    st.markdown("### Neural Verification Architecture")
    st.caption("An independent quality-assurance layer: it verifies quizzes, it does not generate them.")

    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            """
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,rgba(6,182,212,0.22) 0%,rgba(13,21,40,0.9) 100%);border-color:rgba(34,211,238,0.4);">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.06em;color:#22D3EE;font-weight:700;">STAGE 01 // INGEST</div>
                <h4 style="margin:0.42rem 0;color:#F8FAFC;">Source + Existing MCQs</h4>
                <p style="font-size:0.87rem;margin:0;color:#CBD5E1;line-height:1.55;">
                    Upload text-based PDFs or paste study material alongside single or batch MCQs from any generator.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,rgba(59,130,246,0.24) 0%,rgba(13,21,40,0.9) 100%);border-color:rgba(96,165,250,0.42);">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.06em;color:#60A5FA;font-weight:700;">STAGE 02 // NEURAL AUDIT</div>
                <h4 style="margin:0.42rem 0;color:#F8FAFC;">Evidence, NLI &amp; Scoring</h4>
                <p style="font-size:0.87rem;margin:0;color:#CBD5E1;line-height:1.55;">
                    Retrieves top-k source spans, checks factual entailment via NLI, scores 5 distractor signals, and detects ambiguity.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class="qg-pipe-box" style="background:linear-gradient(145deg,rgba(139,92,246,0.22) 0%,rgba(13,21,40,0.9) 100%);border-color:rgba(167,139,250,0.42);">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.06em;color:#C4B5FD;font-weight:700;">STAGE 03 // VERDICT</div>
                <h4 style="margin:0.42rem 0;color:#F8FAFC;">Traceability + Fix Advice</h4>
                <p style="font-size:0.87rem;margin:0;color:#CBD5E1;line-height:1.55;">
                    Grounding status, exact page &amp; character spans, 0–100 distractor scores, flags, and CSV/JSON exports.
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
        (b3, "Coaching Institutes", "Quality control before publishing", VIOLET_ACCENT),
        (b4, "EdTech & Publishers", "Audit layer at scale", TEAL_ACCENT),
        (b5, "AI Quiz Generators", "Automatic output verification", ROYAL_BLUE),
    ]
    for col, title, desc, accent in audiences:
        with col:
            st.markdown(
                f"""
                <div class="qg-card qg-card-hover" style="border-top:3px solid {accent};padding:1rem 0.9rem;text-align:center;height:100%;">
                    <div style="font-weight:700;font-size:0.88rem;color:#F8FAFC;margin-bottom:0.35rem;">{title}</div>
                    <div style="font-size:0.8rem;color:#94A3B8;line-height:1.45;">{desc}</div>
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
            <div class="qg-card qg-card-hover" style="border-top:3px solid #3B82F6;height:100%;">
                <h4 style="margin-top:0;">Member 1 · Presentation UI</h4>
                <p style="font-size:0.88rem;color:#CBD5E1;line-height:1.55;">
                    Streamlit multi-screen HUD, session lifecycle, evidence inspector,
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
            <div class="qg-card qg-card-hover" style="border-top:3px solid #06B6D4;height:100%;">
                <h4 style="margin-top:0;">Member 2 · Document Engine</h4>
                <p style="font-size:0.88rem;color:#CBD5E1;line-height:1.55;">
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
            <div class="qg-card qg-card-hover" style="border-top:3px solid #10B981;height:100%;">
                <h4 style="margin-top:0;">Member 3 · AI Verification</h4>
                <p style="font-size:0.88rem;color:#CBD5E1;line-height:1.55;">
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
