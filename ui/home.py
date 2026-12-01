"""Landing and About page modules for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import navigate_to


def render_home() -> None:
    """Render the clean, production-grade QuizGuard AI landing view."""
    with st.container(border=True):
        hero_left, hero_right = st.columns([1.22, 0.98], gap="large")

        with hero_left:
            st.markdown(
                """
                <h1 style="margin:0.1rem 0 0.35rem 0;font-size:2.15rem;font-weight:700;color:#F9FAFB;">
                    QuizGuard AI
                </h1>
                <div style="font-size:1.02rem;font-weight:500;color:#D1D5DB;margin-bottom:0.75rem;">
                    Source-Grounded MCQ &amp; Distractor Verifier
                </div>
                <p style="font-size:0.88rem;color:#9CA3AF;line-height:1.6;margin:0;">
                    Every question backed by evidence. Every option built for learning.<br/>
                    An independent neural QA layer that audits assessments against your source text.
                </p>
                <div class="qg-chip-row">
                    <span class="qg-micro-chip">100% Local CPU</span>
                    <span class="qg-micro-chip">Page &amp; Span Offsets</span>
                    <span class="qg-micro-chip">5-Metric Distractor Engine</span>
                    <span class="qg-micro-chip">Zero Paid APIs</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with hero_right:
            st.markdown(
                """
                <div class="qg-hero-preview">
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.68rem;font-weight:600;text-transform:uppercase;letter-spacing:0.06em;color:#6B7280;margin-bottom:0.55rem;">
                        LIVE AUDIT TELEMETRY // CONTRACT PREVIEW
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Factual Grounding</span>
                        <span style="color:#34D399;font-weight:600;">● Supported</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Source Locator</span>
                        <span class="qg-mono" style="color:#D1D5DB;">PAGE 12 · 240:280</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Distractor Anomaly</span>
                        <span style="color:#F87171;font-weight:600;">OPT D · 29.5 / 100</span>
                    </div>
                    <div class="qg-hero-preview-row">
                        <span>Actionable Fix</span>
                        <span style="color:#FBBF24;font-weight:500;">Replace unrelated option</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        b_col1, b_col2, b_col3 = st.columns([1.0, 1.05, 2.35], gap="small")
        with b_col1:
            if st.button(
                "Start Verification →",
                type="primary",
                use_container_width=True,
                key="home_start_btn",
            ):
                navigate_to("Upload Source")
        with b_col2:
            if st.button(
                "Open MCQ Workspace",
                type="secondary",
                use_container_width=True,
                key="home_workspace_btn",
            ):
                navigate_to("MCQ Workspace")
        with b_col3:
            if st.session_state.get("document_index") is not None:
                st.markdown(
                    f"<div style='padding-top:0.45rem;font-size:0.82rem;color:#34D399;'>"
                    f"Active source ready: <strong>{st.session_state.get('source_name')}</strong></div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<div style='padding-top:0.45rem;font-size:0.82rem;color:#9CA3AF;'>"
                    "Step 01: Upload a text-based PDF (≤10 MB) or paste study notes.</div>",
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)
    st.markdown("### Diagnostic Problem & Worked Example")
    st.caption("AI-generated quizzes look polished on the surface, but often fail educational quality checks.")

    prob_col, ex_col = st.columns([1.08, 1.12], gap="large")
    with prob_col:
        st.markdown(
            """
            <div class="qg-card" style="height:100%;">
                <div style="font-size:0.82rem;font-weight:600;color:#9CA3AF;margin-bottom:0.75rem;">
                    06 Failure Modes Detected
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">01</span>
                    <span><strong style="color:#F3F4F6;">Hallucinated facts</strong> not present in the original study material</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">02</span>
                    <span><strong style="color:#F3F4F6;">Marked correct answers</strong> that are wrong or unsupported</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">03</span>
                    <span><strong style="color:#F3F4F6;">Trivially weak distractors</strong> students eliminate without learning</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">04</span>
                    <span><strong style="color:#F3F4F6;">Ambiguous questions</strong> with more than one defensible answer</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">05</span>
                    <span><strong style="color:#F3F4F6;">Zero source traceability</strong> back to exact pages and passages</span>
                </div>
                <div class="qg-problem-item">
                    <span class="qg-problem-num">06</span>
                    <span><strong style="color:#F3F4F6;">Manual review bottlenecks</strong> across large question banks</span>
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
                    <span style="font-size:0.82rem;font-weight:600;color:#9CA3AF;">
                        Worked Diagnostic
                    </span>
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.71rem;font-weight:600;color:#F87171;background:rgba(239,68,68,0.12);border:1px solid rgba(239,68,68,0.28);padding:0.16rem 0.56rem;border-radius:6px;">
                        1 Weak Distractor
                    </span>
                </div>
                <div style="font-weight:600;font-size:0.98rem;color:#F3F4F6;margin-bottom:0.85rem;">
                    Which Python data type is immutable?
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>A. List</span>
                    <span class="qg-opt-tag" style="color:#9CA3AF;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-correct">
                    <span>B. Tuple</span>
                    <span class="qg-opt-tag" style="color:#34D399;">Marked Correct</span>
                </div>
                <div class="qg-opt qg-opt-neutral">
                    <span>C. Dictionary</span>
                    <span class="qg-opt-tag" style="color:#9CA3AF;">Plausible</span>
                </div>
                <div class="qg-opt qg-opt-weak">
                    <span>D. Elephant</span>
                    <span class="qg-opt-tag" style="color:#F87171;">29.5 · Weak</span>
                </div>
                <p style="font-size:0.82rem;color:#9CA3AF;margin:0.8rem 0 0 0;line-height:1.55;">
                    <strong style="color:#D1D5DB;">Elephant</strong> can be discarded with zero programming knowledge, so it tests nothing.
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
            <div class="qg-pipe-box">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.69rem;text-transform:uppercase;letter-spacing:0.06em;color:#6B7280;font-weight:600;">STAGE 01 // INGEST</div>
                <h4 style="margin:0.35rem 0 0.45rem 0;font-size:1rem;color:#F3F4F6;">Source + Existing MCQs</h4>
                <p style="font-size:0.84rem;margin:0;color:#9CA3AF;line-height:1.55;">
                    Upload text-based PDFs or paste study material alongside single or batch MCQs from any generator.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class="qg-pipe-box">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.69rem;text-transform:uppercase;letter-spacing:0.06em;color:#6B7280;font-weight:600;">STAGE 02 // NEURAL AUDIT</div>
                <h4 style="margin:0.35rem 0 0.45rem 0;font-size:1rem;color:#F3F4F6;">Evidence, NLI &amp; Scoring</h4>
                <p style="font-size:0.84rem;margin:0;color:#9CA3AF;line-height:1.55;">
                    Retrieves top-k source spans, checks factual entailment via NLI, scores 5 distractor signals, and detects ambiguity.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class="qg-pipe-box">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.69rem;text-transform:uppercase;letter-spacing:0.06em;color:#6B7280;font-weight:600;">STAGE 03 // VERDICT</div>
                <h4 style="margin:0.35rem 0 0.45rem 0;font-size:1rem;color:#F3F4F6;">Traceability + Fix Advice</h4>
                <p style="font-size:0.84rem;margin:0;color:#9CA3AF;line-height:1.55;">
                    Grounding status, exact page &amp; character spans, 0–100 distractor scores, flags, and CSV/JSON exports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="qg-callout-banner">
            Runs fully on a laptop CPU &nbsp;·&nbsp; No paid AI APIs &nbsp;·&nbsp; No custom training &nbsp;·&nbsp; Transparent, explainable scores
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Who Benefits")
    b1, b2, b3, b4, b5 = st.columns(5, gap="small")
    audiences = [
        (b1, "Teachers & Professors", "Fast review with source traceability"),
        (b2, "Students", "Practice questions they can trust"),
        (b3, "Coaching Institutes", "Quality control before publishing"),
        (b4, "EdTech & Publishers", "Audit layer at scale"),
        (b5, "AI Quiz Generators", "Automatic output verification"),
    ]
    for col, title, desc in audiences:
        with col:
            st.markdown(
                f"""
                <div class="qg-card qg-card-hover" style="padding:0.9rem 0.85rem;height:100%;">
                    <div style="font-weight:600;font-size:0.85rem;color:#F3F4F6;margin-bottom:0.3rem;">{title}</div>
                    <div style="font-size:0.78rem;color:#9CA3AF;line-height:1.45;">{desc}</div>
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
        <div class="qg-callout-banner" style="margin-top:0;text-align:left;">
            <strong style="color:#F3F4F6;">Core Principle:</strong> Similarity shows that a source
            <em>discusses</em> a topic, not that an answer is <em>true</em>. Retrieval relevance,
            factual support, and distractor quality are always evaluated separately.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Modular Three-Layer Architecture")
    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            """
            <div class="qg-card qg-card-hover" style="height:100%;">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;color:#6B7280;margin-bottom:0.3rem;">LAYER 01 // UI</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Member 1 · Presentation UI</h4>
                <p style="font-size:0.85rem;color:#9CA3AF;line-height:1.55;">
                    Streamlit multi-screen console, session lifecycle, evidence inspector,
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
            <div class="qg-card qg-card-hover" style="height:100%;">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;color:#6B7280;margin-bottom:0.3rem;">LAYER 02 // RETRIEVAL</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Member 2 · Document Engine</h4>
                <p style="font-size:0.85rem;color:#9CA3AF;line-height:1.55;">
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
            <div class="qg-card qg-card-hover" style="height:100%;">
                <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;color:#6B7280;margin-bottom:0.3rem;">LAYER 03 // AUDIT</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Member 3 · AI Verification</h4>
                <p style="font-size:0.85rem;color:#9CA3AF;line-height:1.55;">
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
