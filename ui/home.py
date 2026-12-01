"""Landing and About page modules for QuizGuard AI.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import streamlit as st

from ui.components import navigate_to


def render_home() -> None:
    """Render the clean, neumorphic QuizGuard AI landing page."""
    with st.container(border=True):
        hero_left, hero_right = st.columns([1.22, 0.98], gap="large")

        with hero_left:
            st.markdown(
                """
                <h1 style="margin:0.1rem 0 0.35rem 0;font-size:2.15rem;font-weight:700;color:#EDF2F7;">
                    QuizGuard AI
                </h1>
                <div style="font-size:1.02rem;font-weight:500;color:#A0AEC0;margin-bottom:0.7rem;">
                    Source-Grounded MCQ &amp; Distractor Verifier
                </div>
                <p style="font-size:0.9rem;color:#CBD5E0;line-height:1.65;margin:0 0 1.05rem 0;">
                    Every question backed by evidence. Every option built for learning.
                    Verify existing multiple-choice questions against your original PDF or study notes
                    before sharing them with students.
                </p>
                """,
                unsafe_allow_html=True,
            )

        with hero_right:
            st.markdown(
                """
                <div class="qg-well">
                    <div style="font-size:0.75rem;font-weight:600;color:#718096;margin-bottom:0.5rem;">
                        Sample verification summary
                    </div>
                    <div class="qg-well-row">
                        <span>Factual grounding</span>
                        <span style="color:#34D399;font-weight:600;">Supported</span>
                    </div>
                    <div class="qg-well-row">
                        <span>Source citation</span>
                        <span class="qg-mono" style="color:#EDF2F7;">Page 12 · 240:280</span>
                    </div>
                    <div class="qg-well-row">
                        <span>Weak distractor</span>
                        <span style="color:#F87171;font-weight:600;">Option D · 29.5 / 100</span>
                    </div>
                    <div class="qg-well-row">
                        <span>Suggested fix</span>
                        <span style="color:#FBBF24;font-weight:500;">Replace unrelated option</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        b_col1, b_col2, b_col3 = st.columns([1.0, 1.05, 2.35], gap="small")
        with b_col1:
            if st.button(
                "Start verification",
                type="primary",
                use_container_width=True,
                key="home_start_btn",
            ):
                navigate_to("Upload Source")
        with b_col2:
            if st.button(
                "Open workspace",
                type="secondary",
                use_container_width=True,
                key="home_workspace_btn",
            ):
                navigate_to("MCQ Workspace")
        with b_col3:
            if st.session_state.get("document_index") is not None:
                st.markdown(
                    f"<div style='padding-top:0.5rem;font-size:0.83rem;color:#34D399;'>"
                    f"Source loaded: <strong>{st.session_state.get('source_name')}</strong></div>",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    "<div style='padding-top:0.5rem;font-size:0.83rem;color:#718096;'>"
                    "Runs locally on CPU · No external AI APIs required</div>",
                    unsafe_allow_html=True,
                )

    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)
    st.markdown("### Why verify quizzes")
    st.caption("Auto-generated questions often look right on the surface while hiding factual or distractor flaws.")

    prob_col, ex_col = st.columns([1.0, 1.0], gap="large")
    with prob_col:
        st.markdown(
            """
            <div class="qg-card qg-card-eq">
                <div>
                    <div style="font-size:0.85rem;font-weight:600;color:#A0AEC0;margin-bottom:0.8rem;">
                        Common issues caught
                    </div>
                    <div class="qg-problem-item">
                        <span class="qg-problem-num">1</span>
                        <span>Facts not present in the original study material</span>
                    </div>
                    <div class="qg-problem-item">
                        <span class="qg-problem-num">2</span>
                        <span>Marked correct answers that are wrong or unsupported</span>
                    </div>
                    <div class="qg-problem-item">
                        <span class="qg-problem-num">3</span>
                        <span>Trivially weak distractors students can guess around</span>
                    </div>
                    <div class="qg-problem-item">
                        <span class="qg-problem-num">4</span>
                        <span>Ambiguous questions with multiple defensible answers</span>
                    </div>
                    <div class="qg-problem-item">
                        <span class="qg-problem-num">5</span>
                        <span>Missing page and passage citations back to the source</span>
                    </div>
                </div>
                <div style="font-size:0.82rem;color:#718096;margin-top:0.85rem;">
                    Every item is checked independently against your uploaded material.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ex_col:
        st.markdown(
            """
            <div class="qg-card qg-card-eq">
                <div>
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;">
                        <span style="font-size:0.85rem;font-weight:600;color:#A0AEC0;">
                            Worked example
                        </span>
                        <span style="font-size:0.76rem;font-weight:600;color:#F87171;">
                            1 weak distractor flagged
                        </span>
                    </div>
                    <div style="font-weight:600;font-size:1rem;color:#EDF2F7;margin-bottom:0.85rem;">
                        Which Python data type is immutable?
                    </div>
                    <div class="qg-opt qg-opt-neutral">
                        <span>A. List</span>
                        <span class="qg-opt-meta" style="color:#A0AEC0;">Plausible</span>
                    </div>
                    <div class="qg-opt qg-opt-correct">
                        <span>B. Tuple</span>
                        <span class="qg-opt-meta" style="color:#34D399;">Marked correct</span>
                    </div>
                    <div class="qg-opt qg-opt-neutral">
                        <span>C. Dictionary</span>
                        <span class="qg-opt-meta" style="color:#A0AEC0;">Plausible</span>
                    </div>
                    <div class="qg-opt qg-opt-weak">
                        <span>D. Elephant</span>
                        <span class="qg-opt-meta" style="color:#F87171;">29.5 · Weak</span>
                    </div>
                </div>
                <p style="font-size:0.82rem;color:#A0AEC0;margin:0.85rem 0 0 0;line-height:1.5;">
                    <strong style="color:#EDF2F7;">Elephant</strong> can be eliminated without programming knowledge.
                    QuizGuard flags it as unrelated and suggests a same-category replacement such as <code>Set</code>.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.55rem'></div>", unsafe_allow_html=True)
    st.markdown("### How it works")
    st.caption("An independent audit layer: it verifies existing quizzes rather than generating new ones.")

    s1, s2, s3 = st.columns(3, gap="medium")
    with s1:
        st.markdown(
            """
            <div class="qg-pipe-box">
                <div style="font-size:0.75rem;color:#718096;font-weight:600;margin-bottom:0.3rem;">Step 1</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Add source &amp; MCQs</h4>
                <p style="font-size:0.85rem;margin:0;color:#A0AEC0;line-height:1.55;">
                    Upload a text-based PDF or paste study notes, then enter a question or upload a JSON batch.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            """
            <div class="qg-pipe-box">
                <div style="font-size:0.75rem;color:#718096;font-weight:600;margin-bottom:0.3rem;">Step 2</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Retrieve &amp; score</h4>
                <p style="font-size:0.85rem;margin:0;color:#A0AEC0;line-height:1.55;">
                    Finds matching passages, checks factual support with NLI, scores each distractor, and flags ambiguity.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            """
            <div class="qg-pipe-box">
                <div style="font-size:0.75rem;color:#718096;font-weight:600;margin-bottom:0.3rem;">Step 3</div>
                <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Review &amp; export</h4>
                <p style="font-size:0.85rem;margin:0;color:#A0AEC0;line-height:1.55;">
                    Inspect exact page and character citations, fix weak options, and download CSV or JSON reports.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_about() -> None:
    """Render the About page detailing architecture and principles."""
    st.header("About QuizGuard AI")
    st.caption("NextGen Hack 2026 · Problem Statement 08 · AI for Education")

    st.markdown(
        """
        <div class="qg-callout-banner" style="text-align:left;">
            <strong style="color:#EDF2F7;">Core principle:</strong> Semantic similarity shows that a source
            <em>discusses</em> a topic, not that an answer is <em>true</em>. Retrieval relevance,
            factual support, and distractor quality are always evaluated separately.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Modular Python architecture")
    a1, a2, a3 = st.columns(3, gap="medium")
    with a1:
        st.markdown(
            """
            <div class="qg-card qg-card-hover" style="min-height:190px;display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Presentation UI</h4>
                    <p style="font-size:0.85rem;color:#A0AEC0;line-height:1.55;">
                        Streamlit workspace, session state management, evidence viewer,
                        analytics charts, and CSV/JSON exports.
                    </p>
                </div>
                <div><code>app.py · ui/</code></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with a2:
        st.markdown(
            """
            <div class="qg-card qg-card-hover" style="min-height:190px;display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Document engine</h4>
                    <p style="font-size:0.85rem;color:#A0AEC0;line-height:1.55;">
                        <code>pdfplumber</code> extraction, overlapping chunking with character offsets,
                        <code>all-MiniLM-L6-v2</code> embeddings, and cosine retrieval.
                    </p>
                </div>
                <div><code>core/document · retrieval</code></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with a3:
        st.markdown(
            """
            <div class="qg-card qg-card-hover" style="min-height:190px;display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                    <h4 style="margin:0 0 0.45rem 0;font-size:1rem;">Verification engine</h4>
                    <p style="font-size:0.85rem;color:#A0AEC0;line-height:1.55;">
                        Input validation, <code>nli-deberta-v3-small</code> grounding, 5-parameter
                        distractor scoring, ambiguity detection, and recommendations.
                    </p>
                </div>
                <div><code>core/verification</code></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("Privacy & reliability")
    st.markdown(
        """
        - **Local CPU processing:** No external paid AI APIs or cross-session data sharing.
        - **Single-pass indexing:** Document embeddings are computed once per source upload.
        - **Honest uncertainty:** Missing evidence, preview mode, and heuristic scores are always clearly labelled.
        """
    )
