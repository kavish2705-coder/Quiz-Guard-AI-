"""Reusable UI components, neumorphic/claymorphic theme, session lifecycle, and adapters.

Owner: Member 1 (Streamlit Application Engineer)
Branch: feature/streamlit-ui
"""

from __future__ import annotations

import html
import io
import re
from typing import Any

import streamlit as st

MAX_UPLOAD_MB = 10
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024
MAX_BATCH_MCQS = 50

PAGES = [
    "Home",
    "Upload Source",
    "MCQ Workspace",
    "Verification Results",
    "Analytics",
    "About",
]

# Dark Neumorphic / Claymorphic Palette
BG_CANVAS = "#161922"
BG_SIDEBAR = "#13161E"
SURFACE_RAISED_TOP = "#1C202B"
SURFACE_RAISED_BOT = "#141720"
SURFACE_INSET = "#11141B"
SHADOW_DARK = "#0C0E13"
SHADOW_LIGHT = "#202533"
TEXT_PRIMARY = "#EDF2F7"
TEXT_SECONDARY = "#A0AEC0"
TEXT_MUTED = "#718096"

ACCENT_EMERALD = "#14B8A6"
ACCENT_BLUE = "#3B82F6"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"

# Backward-compatible color constants for page modules
NAVY_DARK = BG_CANVAS
NAVY_MID = SURFACE_RAISED_TOP
ROYAL_BLUE = ACCENT_BLUE
TEAL_ACCENT = ACCENT_EMERALD
TEAL_DEEP = ACCENT_EMERALD
VIOLET_ACCENT = "#718096"
BORDER_SUBTLE = "#262B38"
SUCCESS_GREEN = "#10B981"
WARNING_AMBER = ACCENT_AMBER
ERROR_RED = ACCENT_RED

GROUNDING_LABELS: dict[str, tuple[str, str, str]] = {
    "supported": ("Supported", "#34D399", "rgba(16, 185, 129, 0.14)"),
    "contradicted": ("Contradicted", "#F87171", "rgba(239, 68, 68, 0.14)"),
    "insufficient_evidence": ("Insufficient Evidence", "#FBBF24", "rgba(245, 158, 11, 0.14)"),
    "needs_review": ("Needs Review", "#FBBF24", "rgba(245, 158, 11, 0.14)"),
    "strong evidence candidate": ("Strong Evidence Candidate", "#2DD4BF", "rgba(20, 184, 166, 0.14)"),
    "weak evidence candidate": ("Weak Evidence Candidate", "#FBBF24", "rgba(245, 158, 11, 0.14)"),
}

DISTRACTOR_LABELS: dict[str, tuple[str, str, str]] = {
    "strong": ("Strong", "#34D399", "rgba(16, 185, 129, 0.14)"),
    "acceptable": ("Acceptable", "#60A5FA", "rgba(59, 130, 246, 0.14)"),
    "weak": ("Weak", "#F87171", "rgba(239, 68, 68, 0.14)"),
    "duplicate": ("Duplicate", "#F87171", "rgba(239, 68, 68, 0.14)"),
    "potentially ambiguous": ("Ambiguous", "#FBBF24", "rgba(245, 158, 11, 0.14)"),
}


def inject_custom_css() -> None:
    """Inject clean dark neumorphic & claymorphic styling without decorative clutter."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        /* Soft Slate Canvas */
        .stApp {{
            background-color: {BG_CANVAS};
            color: {TEXT_PRIMARY};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        .block-container {{
            padding-top: 4.75rem;
            padding-bottom: 3.25rem;
            max-width: 1160px;
        }}
        h1, h2, h3, h4 {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            letter-spacing: -0.02em;
            color: {TEXT_PRIMARY} !important;
            font-weight: 600;
        }}
        p, li, label, span {{
            color: #CBD5E0;
        }}
        code, .qg-mono {{
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        }}
        /* Clean Header */
        header[data-testid="stHeader"] {{
            background: rgba(22, 25, 34, 0.88);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(255, 255, 255, 0.04);
        }}
        /* Tactile Sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            box-shadow: inset -1px 0 0 rgba(255, 255, 255, 0.04);
        }}
        section[data-testid="stSidebar"] * {{
            color: #CBD5E0;
        }}
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.38rem;
        }}
        section[data-testid="stSidebar"] .stRadio label {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 12px;
            padding: 0.5rem 0.8rem;
            font-size: 0.88rem;
            font-weight: 500;
            color: {TEXT_SECONDARY};
            transition: all 0.16s ease;
        }}
        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(255, 255, 255, 0.03);
            color: {TEXT_PRIMARY};
        }}
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            color: {TEXT_PRIMARY} !important;
            font-weight: 600;
            box-shadow: 5px 5px 12px {SHADOW_DARK}, -3px -3px 8px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        .qg-sidebar-brand {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.35rem 0.25rem 0.9rem 0.25rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            margin-bottom: 0.9rem;
        }}
        .qg-sidebar-title {{
            font-size: 1.02rem;
            font-weight: 700;
            color: {TEXT_PRIMARY} !important;
            letter-spacing: -0.01em;
        }}
        .qg-sidebar-sub {{
            font-size: 0.75rem;
            color: {TEXT_MUTED} !important;
            margin-top: 0.12rem;
        }}
        .qg-sidebar-stat {{
            background: {SURFACE_INSET};
            border-radius: 14px;
            padding: 0.85rem 0.95rem;
            margin-top: 0.6rem;
            font-size: 0.82rem;
            box-shadow: inset 4px 4px 9px {SHADOW_DARK}, inset -3px -3px 7px #1B202C;
        }}
        /* Raised Clay/Neu Cards */
        .qg-card {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            border: 1px solid rgba(255, 255, 255, 0.045);
            border-radius: 18px;
            padding: 1.3rem 1.4rem;
            margin-bottom: 0.95rem;
            color: {TEXT_PRIMARY};
            box-shadow: 8px 8px 18px {SHADOW_DARK}, -5px -5px 14px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        .qg-card-eq {{
            min-height: 368px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .qg-card-hover {{
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }}
        .qg-card-hover:hover {{
            transform: translateY(-2px);
            box-shadow: 10px 10px 22px {SHADOW_DARK}, -6px -6px 16px #232938, inset 0 1px 0 rgba(255, 255, 255, 0.08);
        }}
        /* Inset Neumorphic Well */
        .qg-well {{
            background: {SURFACE_INSET};
            border-radius: 15px;
            padding: 1.05rem 1.15rem;
            box-shadow: inset 5px 5px 10px {SHADOW_DARK}, inset -4px -4px 8px #1B202B;
        }}
        .qg-well-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.52rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.045);
            font-size: 0.84rem;
            color: {TEXT_SECONDARY};
        }}
        .qg-well-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        /* Tactile KPI Cards — uniform height & shape */
        .qg-kpi {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            border: 1px solid rgba(255, 255, 255, 0.045);
            border-radius: 16px;
            padding: 1.05rem 1.15rem;
            min-height: 124px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 7px 7px 16px {SHADOW_DARK}, -5px -5px 12px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        .qg-kpi-label {{
            font-size: 0.75rem;
            font-weight: 600;
            color: {TEXT_MUTED};
            margin-bottom: 0.25rem;
        }}
        .qg-kpi-val {{
            font-size: 1.6rem;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            line-height: 1.18;
        }}
        .qg-kpi-sub {{
            font-size: 0.77rem;
            color: {TEXT_SECONDARY};
            margin-top: 0.35rem;
        }}
        /* Clean Tactile Stepper — uniform pills */
        .qg-stepper {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.8rem;
            margin-top: 0.35rem;
            margin-bottom: 1.5rem;
        }}
        .qg-step {{
            background: {SURFACE_INSET};
            border-radius: 14px;
            padding: 0.7rem 0.95rem;
            min-height: 50px;
            display: flex;
            align-items: center;
            gap: 0.62rem;
            font-size: 0.84rem;
            font-weight: 500;
            color: {TEXT_MUTED};
            box-shadow: inset 4px 4px 8px {SHADOW_DARK}, inset -3px -3px 6px #1B202C;
        }}
        .qg-step-active {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            color: {TEXT_PRIMARY};
            font-weight: 600;
            box-shadow: 6px 6px 14px {SHADOW_DARK}, -4px -4px 10px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        .qg-step-done {{
            background: linear-gradient(145deg, #162326, #121B1E);
            color: #5EEAD4;
            box-shadow: 5px 5px 12px {SHADOW_DARK}, -3px -3px 8px {SHADOW_LIGHT}, inset 0 1px 0 rgba(45, 212, 191, 0.14);
        }}
        .qg-step-num {{
            width: 22px;
            height: 22px;
            border-radius: 7px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            background: rgba(255, 255, 255, 0.05);
            color: {TEXT_SECONDARY};
            flex-shrink: 0;
        }}
        .qg-step-active .qg-step-num,
        .qg-step-done .qg-step-num {{
            background: {ACCENT_EMERALD};
            color: #05201D;
            font-weight: 700;
        }}
        /* Clean List Items & Option Rows */
        .qg-problem-item {{
            display: flex;
            align-items: center;
            gap: 0.75rem;
            padding: 0.62rem 0.82rem;
            border-radius: 12px;
            background: {SURFACE_INSET};
            margin-bottom: 0.5rem;
            font-size: 0.86rem;
            color: #CBD5E0;
            box-shadow: inset 3px 3px 7px {SHADOW_DARK}, inset -2px -2px 5px #1B202C;
        }}
        .qg-problem-item:last-child {{
            margin-bottom: 0;
        }}
        .qg-problem-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            color: {TEXT_SECONDARY};
            min-width: 1.3rem;
        }}
        .qg-opt {{
            border-radius: 12px;
            padding: 0.68rem 0.95rem;
            margin-bottom: 0.5rem;
            font-weight: 500;
            font-size: 0.89rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: inset 3px 3px 7px {SHADOW_DARK}, inset -2px -2px 5px #1B202C;
        }}
        .qg-opt-neutral {{
            background: {SURFACE_INSET};
            color: #E2E8F0;
        }}
        .qg-opt-correct {{
            background: rgba(16, 185, 129, 0.12);
            color: #A7F3D0;
            border: 1px solid rgba(16, 185, 129, 0.25);
            box-shadow: 4px 4px 10px {SHADOW_DARK}, inset 0 1px 0 rgba(52, 211, 153, 0.14);
        }}
        .qg-opt-weak {{
            background: rgba(239, 68, 68, 0.12);
            color: #FECACA;
            border: 1px solid rgba(239, 68, 68, 0.25);
            box-shadow: 4px 4px 10px {SHADOW_DARK}, inset 0 1px 0 rgba(248, 113, 113, 0.14);
        }}
        .qg-opt-meta {{
            font-size: 0.76rem;
            font-weight: 600;
            opacity: 0.92;
        }}
        /* Neumorphic Progress Bars */
        .qg-bar-wrap {{
            margin-bottom: 0.65rem;
        }}
        .qg-bar-head {{
            display: flex;
            justify-content: space-between;
            font-size: 0.81rem;
            font-weight: 500;
            color: #CBD5E0;
            margin-bottom: 0.28rem;
        }}
        .qg-bar-track {{
            width: 100%;
            height: 9px;
            background: {SURFACE_INSET};
            border-radius: 999px;
            overflow: hidden;
            box-shadow: inset 2px 2px 5px {SHADOW_DARK}, inset -2px -2px 4px #1B202C;
        }}
        .qg-bar-fill {{
            height: 100%;
            border-radius: 999px;
        }}
        /* Step Cards & Summary Footer */
        .qg-pipe-box {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            border: 1px solid rgba(255, 255, 255, 0.045);
            border-radius: 18px;
            padding: 1.3rem 1.35rem;
            min-height: 162px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            box-shadow: 7px 7px 16px {SHADOW_DARK}, -5px -5px 12px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        .qg-callout-banner {{
            background: {SURFACE_INSET};
            border-radius: 14px;
            padding: 0.85rem 1.15rem;
            color: {TEXT_SECONDARY};
            font-size: 0.85rem;
            font-weight: 500;
            text-align: center;
            margin-top: 0.85rem;
            margin-bottom: 0.85rem;
            box-shadow: inset 4px 4px 8px {SHADOW_DARK}, inset -3px -3px 7px #1B202C;
        }}
        .qg-span-chip {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 500;
            color: #CBD5E0;
            background: {SURFACE_INSET};
            border-radius: 8px;
            padding: 0.18rem 0.55rem;
            margin-right: 0.35rem;
            box-shadow: inset 2px 2px 5px {SHADOW_DARK}, inset -1px -1px 4px #1B202C;
        }}
        /* Native Streamlit Bordered Containers -> Clay/Neumorphic Surfaces */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT});
            border: 1px solid rgba(255, 255, 255, 0.045) !important;
            border-radius: 20px !important;
            box-shadow: 9px 9px 20px {SHADOW_DARK}, -6px -6px 16px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        /* Neumorphic Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.4rem;
            background: {SURFACE_INSET};
            padding: 0.32rem;
            border-radius: 14px;
            box-shadow: inset 4px 4px 8px {SHADOW_DARK}, inset -3px -3px 6px #1B202C;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 10px;
            padding: 0.45rem 1.05rem;
            font-size: 0.86rem;
            font-weight: 500;
            color: {TEXT_SECONDARY};
        }}
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(145deg, {SURFACE_RAISED_TOP}, {SURFACE_RAISED_BOT}) !important;
            color: {TEXT_PRIMARY} !important;
            box-shadow: 4px 4px 10px {SHADOW_DARK}, -2px -2px 6px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        /* Tactile Claymorphic Buttons */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background: linear-gradient(145deg, #1BC9B5, #109E8E);
            border: none;
            color: #05201D !important;
            border-radius: 12px;
            font-weight: 700;
            box-shadow: 5px 5px 12px {SHADOW_DARK}, -3px -3px 8px {SHADOW_LIGHT}, inset 0 2px 3px rgba(255, 255, 255, 0.28);
            transition: transform 0.15s ease, filter 0.15s ease;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            filter: brightness(1.06);
            transform: translateY(-1px);
        }}
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {{
            border-radius: 12px;
            font-weight: 600;
            border: 1px solid rgba(255, 255, 255, 0.05);
            background: linear-gradient(145deg, #1E2330, #161A23);
            color: {TEXT_PRIMARY} !important;
            box-shadow: 5px 5px 12px {SHADOW_DARK}, -3px -3px 8px {SHADOW_LIGHT}, inset 0 1px 0 rgba(255, 255, 255, 0.06);
            transition: transform 0.15s ease;
        }}
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button[kind="secondary"]:hover {{
            transform: translateY(-1px);
        }}
        @media (max-width: 900px) {{
            .qg-stepper {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state() -> None:
    """Initialize required Streamlit session state keys only if missing."""
    defaults: dict[str, Any] = {
        "document_index": None,
        "source_name": None,
        "source_type": None,
        "source_summary": None,
        "results": [],
        "latest_result": None,
        "batch_errors": [],
        "current_page": "Home",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def navigate_to(page_name: str) -> None:
    """Queue a page navigation target and trigger a clean rerun."""
    if page_name in PAGES:
        st.session_state["pending_nav"] = page_name
        st.rerun()


def render_workflow_stepper(current_page: str) -> None:
    """Render a 4-step workflow bar reflecting session progress."""
    has_source = st.session_state.get("document_index") is not None
    has_results = len(st.session_state.get("results", [])) > 0

    steps = [
        ("1", "Upload Source", has_source, current_page == "Upload Source"),
        ("2", "Verify MCQs", has_results, current_page == "MCQ Workspace"),
        ("3", "Inspect Report", has_results, current_page == "Verification Results"),
        ("4", "Analytics & Export", False, current_page == "Analytics"),
    ]

    html_parts = ['<div class="qg-stepper">']
    for num, label, is_done, is_active in steps:
        cls = "qg-step"
        marker = num
        if is_active:
            cls += " qg-step-active"
        elif is_done:
            cls += " qg-step-done"
            marker = "✓"
        html_parts.append(
            f'<div class="{cls}">'
            f'<span class="qg-step-num">{marker}</span>'
            f"<span>{html.escape(label)}</span>"
            f"</div>"
        )
    html_parts.append("</div>")
    st.markdown("".join(html_parts), unsafe_allow_html=True)


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str = "",
    accent: str = ACCENT_EMERALD,
) -> None:
    """Render a tactile neumorphic KPI metric card."""
    del accent  # Kept in signature for caller compatibility; clean uniform clay look.
    sub_html = f'<div class="qg-kpi-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="qg-kpi">
            <div>
                <div class="qg-kpi-label">{html.escape(label)}</div>
                <div class="qg-kpi-val">{html.escape(value)}</div>
            </div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_score_bar(
    label: str,
    score: float,
    color: str = ACCENT_EMERALD,
    max_val: float = 100.0,
) -> None:
    """Render an inset neumorphic progress bar normalized to max_val."""
    pct = max(0.0, min(100.0, (float(score) / max_val) * 100.0 if max_val else 0.0))
    display_val = f"{score:.1f}/{max_val:.0f}" if max_val == 100.0 else f"{score:.2f}"
    st.markdown(
        f"""
        <div class="qg-bar-wrap">
            <div class="qg-bar-head">
                <span>{html.escape(label)}</span>
                <span class="qg-mono" style="color:#EDF2F7;">{html.escape(display_val)}</span>
            </div>
            <div class="qg-bar-track">
                <div class="qg-bar-fill" style="width:{pct:.1f}%;background:{color};"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(
    label: str,
    color: str,
    bg_color: str | None = None,
    prefix: str = "",
) -> None:
    """Render a clean text-and-color status tag."""
    safe_text = html.escape(f"{prefix}{label}".strip())
    if bg_color:
        style = (
            f"display:inline-block;padding:0.24rem 0.72rem;border-radius:8px;"
            f"font-size:0.79rem;font-weight:600;color:{color};"
            f"background-color:{bg_color};border:1px solid {color}38;"
        )
    else:
        style = (
            f"display:inline-block;padding:0.24rem 0.72rem;border-radius:8px;"
            f"font-size:0.79rem;font-weight:600;color:#05201D;background-color:{color};"
        )
    st.markdown(f'<span style="{style}">{safe_text}</span>', unsafe_allow_html=True)


def format_grounding_status(status: str) -> tuple[str, str]:
    """Map raw grounding status strings to display label and theme color."""
    normalized = str(status or "needs_review").strip().lower()
    entry = GROUNDING_LABELS.get(normalized)
    if entry:
        return entry[0], entry[1]
    return str(status or "Needs Review").replace("_", " ").title(), WARNING_AMBER


def format_grounding_badge(status: str) -> tuple[str, str, str]:
    """Return (label, text_color, background_tint) for grounding status."""
    normalized = str(status or "needs_review").strip().lower()
    return GROUNDING_LABELS.get(
        normalized,
        (
            str(status or "Needs Review").replace("_", " ").title(),
            "#FBBF24",
            "rgba(245, 158, 11, 0.14)",
        ),
    )


def format_distractor_class(classification: str) -> tuple[str, str]:
    """Map raw distractor classification strings to display label and theme color."""
    normalized = str(classification or "weak").strip().lower()
    entry = DISTRACTOR_LABELS.get(normalized)
    if entry:
        return entry[0], entry[1]
    return str(classification or "Unknown").replace("_", " ").title(), WARNING_AMBER


def format_distractor_badge(classification: str) -> tuple[str, str, str]:
    """Return (label, text_color, background_tint) for distractor classification."""
    normalized = str(classification or "weak").strip().lower()
    return DISTRACTOR_LABELS.get(
        normalized,
        (
            str(classification or "Needs Review").replace("_", " ").title(),
            "#FBBF24",
            "rgba(245, 158, 11, 0.14)",
        ),
    )


def render_active_source_banner() -> None:
    """Display the currently indexed source or a prompt if none is loaded."""
    summary = st.session_state.get("source_summary")
    if st.session_state.get("document_index") is None or not summary:
        st.warning(
            "No source document is loaded yet. Go to **Upload Source** to process "
            "a text-based PDF or paste study notes first."
        )
        return

    source_type_label = "PDF" if summary.get("source_type") == "pdf" else "Pasted Text"
    mode_tag = "Preview Mode" if summary.get("is_mock") else "Vector Index"
    safe_name = html.escape(str(summary.get("document_name", "Untitled")))
    st.markdown(
        f"""
        <div class="qg-card" style="padding:0.85rem 1.15rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-size:0.74rem;font-weight:600;color:#34D399;">
                        Active Source · {html.escape(source_type_label)} · {html.escape(mode_tag)}
                    </div>
                    <div style="font-size:0.98rem;font-weight:600;color:#EDF2F7;margin-top:0.12rem;">{safe_name}</div>
                </div>
                <div class="qg-span-chip">
                    {summary.get('readable_pages', 0)} sections/pages · {summary.get('chunk_count', 0)} passages
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def sanitize_csv_cell(value: Any) -> Any:
    """Escape formula-like string prefixes to prevent spreadsheet injection."""
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return f"'{value}"
    return value


def _build_preview_chunks(
    pages: list[dict[str, Any]],
    size: int = 120,
    overlap: int = 30,
) -> list[dict[str, Any]]:
    """Create word-window chunks with exact character offsets for UI preview."""
    chunks: list[dict[str, Any]] = []
    step = max(1, size - overlap)
    for page in pages:
        text = page.get("text", "")
        words = list(re.finditer(r"\S+", text))
        if not words:
            continue
        for start in range(0, len(words), step):
            end = min(start + size, len(words))
            char_start = words[start].start()
            char_end = words[end - 1].end()
            chunks.append(
                {
                    "chunk_id": f"chunk_{len(chunks) + 1:03d}",
                    "page": page["page"],
                    "char_start": char_start,
                    "char_end": char_end,
                    "text": text[char_start:char_end],
                }
            )
            if end == len(words):
                break
    return chunks


def process_pdf_source(file_name: str, pdf_bytes: bytes) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate and process a PDF via Member 2's core modules with preview fallback."""
    if not file_name.lower().endswith(".pdf"):
        raise ValueError("Only .pdf files are supported for PDF upload.")
    if not pdf_bytes:
        raise ValueError("The uploaded PDF file is empty.")
    if len(pdf_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(f"PDF exceeds the {MAX_UPLOAD_MB} MB upload limit.")
    if not pdf_bytes.lstrip().startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF document.")

    is_mock = False
    total_pages: int | None = None

    try:
        from core.document import extract_pdf
        from core.retrieval import build_document_index

        pages = extract_pdf(pdf_bytes)
        index = build_document_index(pages)
    except (NotImplementedError, ModuleNotFoundError, ImportError):
        is_mock = True
        import pdfplumber

        pages = []
        try:
            with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
                total_pages = len(pdf.pages)
                for idx, page in enumerate(pdf.pages, start=1):
                    text = page.extract_text() or ""
                    if text.strip():
                        pages.append({"page": idx, "text": text})
        except Exception as exc:
            raise ValueError(f"Could not read PDF file: {exc}") from exc

        if not pages:
            raise ValueError(
                "No readable text was found in this PDF. Scanned/image-only "
                "PDFs are not supported in the MVP."
            )

        chunks = _build_preview_chunks(pages)
        index = {
            "document_name": file_name,
            "source_type": "pdf",
            "total_pages": total_pages or len(pages),
            "pages": pages,
            "chunks": chunks,
            "embeddings": None,
            "is_mock": True,
        }

    readable_pages = len(index.get("pages", []))
    chunk_count = len(index.get("chunks", []))
    resolved_total_pages = index.get("total_pages") or total_pages or readable_pages

    index.setdefault("document_name", file_name)
    index.setdefault("source_type", "pdf")
    index.setdefault("total_pages", resolved_total_pages)

    summary = {
        "document_name": file_name,
        "source_type": "pdf",
        "file_size_bytes": len(pdf_bytes),
        "total_pages": resolved_total_pages,
        "readable_pages": readable_pages,
        "chunk_count": chunk_count,
        "is_mock": is_mock or bool(index.get("is_mock", False)),
    }
    return index, summary


def process_pasted_source(
    raw_text: str,
    source_label: str = "Pasted Educational Text",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Validate and process pasted text via Member 2's modules with preview fallback."""
    cleaned = (raw_text or "").strip()
    if not cleaned:
        raise ValueError("Please paste non-empty educational text before processing.")

    is_mock = False
    try:
        from core.document import process_text
        from core.retrieval import build_document_index

        pages = process_text(raw_text)
        index = build_document_index(pages)
    except (NotImplementedError, ModuleNotFoundError, ImportError):
        is_mock = True
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", cleaned) if p.strip()]
        if not paragraphs:
            paragraphs = [cleaned]
        pages = [
            {"page": f"Pasted Text - Section {i}", "text": section}
            for i, section in enumerate(paragraphs, start=1)
        ]
        chunks = _build_preview_chunks(pages)
        index = {
            "document_name": source_label,
            "source_type": "text",
            "total_pages": len(pages),
            "pages": pages,
            "chunks": chunks,
            "embeddings": None,
            "is_mock": True,
        }

    readable_pages = len(index.get("pages", []))
    chunk_count = len(index.get("chunks", []))
    index.setdefault("document_name", source_label)
    index.setdefault("source_type", "text")
    index.setdefault("total_pages", readable_pages)

    summary = {
        "document_name": source_label,
        "source_type": "text",
        "file_size_bytes": len(raw_text.encode("utf-8")),
        "total_pages": None,
        "readable_pages": readable_pages,
        "chunk_count": chunk_count,
        "is_mock": is_mock or bool(index.get("is_mock", False)),
    }
    return index, summary


def validate_mcq_dict(mcq: dict[str, Any]) -> None:
    """Validate an MCQ dictionary against the Shared MCQ Data Contract."""
    if not isinstance(mcq, dict):
        raise ValueError("MCQ entry must be a JSON object.")

    question = str(mcq.get("question", "")).strip()
    if not question:
        raise ValueError("Question text cannot be empty.")

    options = mcq.get("options")
    if not isinstance(options, list) or len(options) != 4:
        raise ValueError("Exactly four answer options (A-D) are required.")
    if any(not str(opt).strip() for opt in options):
        raise ValueError("All four answer options must be non-empty.")

    correct_index = mcq.get("correct_index")
    if not isinstance(correct_index, int) or isinstance(correct_index, bool) or correct_index not in range(4):
        raise ValueError("correct_index must be a zero-based integer from 0 to 3.")

    if "option_claims" in mcq and mcq["option_claims"] is not None:
        claims = mcq["option_claims"]
        if not isinstance(claims, list) or len(claims) != 4:
            raise ValueError("option_claims must contain four aligned strings when provided.")


def run_mcq_verification(mcq: dict[str, Any], document_index: dict[str, Any]) -> dict[str, Any]:
    """Run Member 3's verify_mcq() with a clearly labelled preview fallback."""
    validate_mcq_dict(mcq)
    if document_index is None:
        raise ValueError("No active document index. Process a source first.")

    try:
        from core.verification import verify_mcq

        result = verify_mcq(mcq, document_index)
        result.setdefault("question_id", mcq.get("question_id", "unknown"))
        result.setdefault("is_mock", False)
        return result
    except (NotImplementedError, ModuleNotFoundError, ImportError):
        pass

    question = mcq["question"].strip()
    options = [str(opt).strip() for opt in mcq["options"]]
    correct_index = mcq["correct_index"]
    correct_answer = options[correct_index]

    chunks = document_index.get("chunks", [])
    query_tokens = set(re.findall(r"[a-z0-9]+", f"{question} {correct_answer}".lower()))
    ranked_chunks: list[tuple[int, dict[str, Any]]] = []
    for chunk in chunks:
        chunk_tokens = set(re.findall(r"[a-z0-9]+", chunk.get("text", "").lower()))
        overlap = len(query_tokens & chunk_tokens)
        ranked_chunks.append((overlap, chunk))
    ranked_chunks.sort(key=lambda pair: pair[0], reverse=True)

    evidence = [
        {
            "chunk_id": chunk.get("chunk_id", f"chunk_{idx + 1}"),
            "page": chunk.get("page", 1),
            "char_start": chunk.get("char_start", 0),
            "char_end": chunk.get("char_end", len(chunk.get("text", ""))),
            "text": chunk.get("text", ""),
            "similarity": None,
        }
        for idx, (_, chunk) in enumerate(ranked_chunks[:3])
    ]

    normalized_answer = " ".join(correct_answer.lower().split())
    distractors: list[dict[str, Any]] = []
    for idx, option in enumerate(options):
        if idx == correct_index:
            continue
        is_duplicate = " ".join(option.lower().split()) == normalized_answer
        flags = ["Duplicate correct answer"] if is_duplicate else ["Preview mode: AI scoring pending"]
        distractors.append(
            {
                "option_index": idx,
                "option": option,
                "quality_score": 0.0 if is_duplicate else None,
                "classification": "duplicate" if is_duplicate else "needs_review",
                "component_scores": {},
                "flags": flags,
                "recommendation": (
                    "Replace duplicate option with a distinct alternative."
                    if is_duplicate
                    else "Install requirements.txt for full embedding and NLI scoring."
                ),
            }
        )

    flags = [
        "Preview mode active (install sentence-transformers for full AI scoring)."
    ]
    if any(d["classification"] == "duplicate" for d in distractors):
        flags.append("Duplicate option detected")

    return {
        "question_id": mcq.get("question_id", "preview"),
        "question": question,
        "correct_answer": correct_answer,
        "grounding_status": "needs_review",
        "retrieval_score": None,
        "evidence": evidence,
        "distractors": distractors,
        "distractor_quality": None,
        "flags": flags,
        "recommendations": [
            "Install sentence-transformers from requirements.txt to enable live vector retrieval and NLI checks."
        ],
        "needs_review": True,
        "is_mock": True,
    }
