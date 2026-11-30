"""UI package for QuizGuard AI Streamlit pages and reusable components.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from ui.analytics import render_analytics
from ui.home import render_about, render_home
from ui.results import render_results
from ui.upload import render_upload
from ui.workspace import render_workspace

__all__ = [
    "render_home",
    "render_upload",
    "render_workspace",
    "render_results",
    "render_analytics",
    "render_about",
]
