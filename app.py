"""Main entry point for the QuizGuard AI Streamlit application.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

import streamlit as st

# TODO: Implement sidebar navigation across ui modules (home, upload,
# workspace, results, analytics) and manage Streamlit session state.

st.set_page_config(
    page_title="QuizGuard AI",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ QuizGuard AI")

st.subheader(
    "Source-Grounded MCQ & Distractor Verifier"
)

st.caption(
    "Every question backed by evidence. "
    "Every option built for learning."
)

st.info(
    "QuizGuard AI is currently under development."
)

st.markdown("""
### NextGen Hack 2026

- Member 1: Streamlit Application
- Member 2: Document Intelligence
- Member 3: AI Verification
""")
