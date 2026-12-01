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

# Matte Carbon-Zinc Palette with Subtle Micro-Morphism
BG_CANVAS = "#0B0D10"
BG_SIDEBAR = "#090B0E"
SURFACE_RAISED_TOP = "#161920"
SURFACE_RAISED_BOT = "#12151B"
SURFACE_INSET = "#0E1117"
BORDER_HAIRLINE = "#232730"
BORDER_INSET = "#1E222B"
TEXT_PRIMARY = "#F3F4F6"
TEXT_SECONDARY = "#9CA3AF"
TEXT_MUTED = "#6B7280"

ACCENT_EMERALD = "#10B981"
ACCENT_BLUE = "#3B82F6"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"

# Backward-compatible color constants for page modules
NAVY_DARK = BG_CANVAS
NAVY_MID = SURFACE_RAISED_TOP
ROYAL_BLUE = ACCENT_BLUE
TEAL_ACCENT = ACCENT_EMERALD
TEAL_DEEP = ACCENT_EMERALD
VIOLET_ACCENT = "#6B7280"
BORDER_SUBTLE = "#2B303B"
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
    """Inject clean matte carbon-zinc styling with subtle surface morphism."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        /* Clean Matte Canvas */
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
            color: #D1D5DB;
        }}
        code, .qg-mono {{
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        }}
        /* Translucent Header */
        header[data-testid="stHeader"] {{
            background: rgba(11, 13, 16, 0.88);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid {BORDER_HAIRLINE};
        }}
        /* Left Sidebar Rail */
        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            border-right: 1px solid {BORDER_HAIRLINE};
        }}
        section[data-testid="stSidebar"] * {{
            color: #D1D5DB;
        }}
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.25rem;
        }}
        section[data-testid="stSidebar"] .stRadio label {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 9px;
            padding: 0.45rem 0.75rem;
            font-size: 0.88rem;
            font-weight: 500;
            color: {TEXT_SECONDARY};
            transition: all 0.15s ease;
        }}
        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(255, 255, 255, 0.03);
            color: {TEXT_PRIMARY};
        }}
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: linear-gradient(180deg, #1B1F28 0%, #151820 100%);
            border: 1px solid #2A303C;
            color: {TEXT_PRIMARY} !important;
            font-weight: 600;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        }}
        .qg-sidebar-brand {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.35rem 0.25rem 0.85rem 0.25rem;
            border-bottom: 1px solid {BORDER_HAIRLINE};
            margin-bottom: 0.85rem;
        }}
        .qg-sidebar-title {{
            font-size: 1rem;
            font-weight: 700;
            color: {TEXT_PRIMARY} !important;
            letter-spacing: -0.01em;
        }}
        .qg-sidebar-sub {{
            font-size: 0.74rem;
            color: {TEXT_MUTED} !important;
            margin-top: 0.12rem;
        }}
        .qg-sidebar-stat {{
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            border-radius: 11px;
            padding: 0.8rem 0.9rem;
            margin-top: 0.55rem;
            font-size: 0.81rem;
            box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.32);
        }}
        /* Raised Cards — Subtle Micro-Morphism */
        .qg-card {{
            background: linear-gradient(180deg, {SURFACE_RAISED_TOP} 0%, {SURFACE_RAISED_BOT} 100%);
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 14px;
            padding: 1.3rem 1.4rem;
            margin-bottom: 0.95rem;
            color: {TEXT_PRIMARY};
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.045);
        }}
        .qg-card-eq {{
            min-height: 368px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}
        .qg-card-hover {{
            transition: transform 0.16s ease, border-color 0.16s ease, box-shadow 0.16s ease;
        }}
        .qg-card-hover:hover {{
            transform: translateY(-1px);
            border-color: #323846;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.36), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        }}
        /* Inset Well */
        .qg-well {{
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            border-radius: 12px;
            padding: 1rem 1.15rem;
            box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.35);
        }}
        .qg-well-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.5rem 0;
            border-bottom: 1px solid #1B1F28;
            font-size: 0.83rem;
            color: {TEXT_SECONDARY};
        }}
        .qg-well-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        /* Uniform KPI Cards */
        .qg-kpi {{
            background: linear-gradient(180deg, {SURFACE_RAISED_TOP} 0%, {SURFACE_RAISED_BOT} 100%);
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 14px;
            padding: 1.05rem 1.15rem;
            min-height: 124px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.26), inset 0 1px 0 rgba(255, 255, 255, 0.045);
        }}
        .qg-kpi-label {{
            font-size: 0.74rem;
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
        /* Uniform Workflow Stepper */
        .qg-stepper {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.75rem;
            margin-top: 0.35rem;
            margin-bottom: 1.45rem;
        }}
        .qg-step {{
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            border-radius: 11px;
            padding: 0.65rem 0.9rem;
            min-height: 50px;
            display: flex;
            align-items: center;
            gap: 0.6rem;
            font-size: 0.83rem;
            font-weight: 500;
            color: {TEXT_MUTED};
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
        }}
        .qg-step-active {{
            background: linear-gradient(180deg, #1B1F29 0%, #151821 100%);
            border-color: #2E3442;
            color: {TEXT_PRIMARY};
            font-weight: 600;
            box-shadow: 0 3px 10px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        }}
        .qg-step-done {{
            background: rgba(16, 185, 129, 0.08);
            border-color: rgba(16, 185, 129, 0.26);
            color: #34D399;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2), inset 0 1px 0 rgba(52, 211, 153, 0.08);
        }}
        .qg-step-num {{
            width: 22px;
            height: 22px;
            border-radius: 6px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            background: #1B1F28;
            color: {TEXT_SECONDARY};
            flex-shrink: 0;
        }}
        .qg-step-active .qg-step-num,
        .qg-step-done .qg-step-num {{
            background: {ACCENT_EMERALD};
            color: #052017;
            font-weight: 700;
        }}
        /* Clean List Items & Option Rows */
        .qg-problem-item {{
            display: flex;
            align-items: center;
            gap: 0.72rem;
            padding: 0.58rem 0.78rem;
            border-radius: 10px;
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            margin-bottom: 0.48rem;
            font-size: 0.85rem;
            color: #D1D5DB;
            box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.28);
        }}
        .qg-problem-item:last-child {{
            margin-bottom: 0;
        }}
        .qg-problem-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            font-weight: 600;
            color: {TEXT_SECONDARY};
            min-width: 1.25rem;
        }}
        .qg-opt {{
            border-radius: 10px;
            padding: 0.64rem 0.9rem;
            margin-bottom: 0.48rem;
            font-weight: 500;
            font-size: 0.88rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .qg-opt-neutral {{
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            color: #E5E7EB;
            box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.28);
        }}
        .qg-opt-correct {{
            background: rgba(16, 185, 129, 0.10);
            color: #D1FAE5;
            border: 1px solid rgba(16, 185, 129, 0.28);
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18), inset 0 1px 0 rgba(52, 211, 153, 0.08);
        }}
        .qg-opt-weak {{
            background: rgba(239, 68, 68, 0.10);
            color: #FEE2E2;
            border: 1px solid rgba(239, 68, 68, 0.28);
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18), inset 0 1px 0 rgba(248, 113, 113, 0.08);
        }}
        .qg-opt-meta {{
            font-size: 0.76rem;
            font-weight: 600;
            opacity: 0.92;
        }}
        /* Subtle Inset Progress Bars */
        .qg-bar-wrap {{
            margin-bottom: 0.62rem;
        }}
        .qg-bar-head {{
            display: flex;
            justify-content: space-between;
            font-size: 0.81rem;
            font-weight: 500;
            color: #D1D5DB;
            margin-bottom: 0.26rem;
        }}
        .qg-bar-track {{
            width: 100%;
            height: 8px;
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            border-radius: 999px;
            overflow: hidden;
            box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.35);
        }}
        .qg-bar-fill {{
            height: 100%;
            border-radius: 999px;
        }}
        /* Step Cards & Summary Footer */
        .qg-pipe-box {{
            background: linear-gradient(180deg, {SURFACE_RAISED_TOP} 0%, {SURFACE_RAISED_BOT} 100%);
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 14px;
            padding: 1.25rem 1.35rem;
            min-height: 162px;
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.26), inset 0 1px 0 rgba(255, 255, 255, 0.045);
        }}
        .qg-callout-banner {{
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            border-radius: 11px;
            padding: 0.82rem 1.15rem;
            color: {TEXT_SECONDARY};
            font-size: 0.84rem;
            font-weight: 500;
            text-align: center;
            margin-top: 0.8rem;
            margin-bottom: 0.8rem;
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
        }}
        .qg-span-chip {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.73rem;
            font-weight: 500;
            color: #D1D5DB;
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 7px;
            padding: 0.16rem 0.5rem;
            margin-right: 0.35rem;
        }}
        /* Native Streamlit Bordered Containers -> Subtle Micro-Morph Surfaces */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: linear-gradient(180deg, {SURFACE_RAISED_TOP} 0%, {SURFACE_RAISED_BOT} 100%);
            border: 1px solid {BORDER_HAIRLINE} !important;
            border-radius: 14px !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.045);
        }}
        /* Clean Tabs */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.35rem;
            background: {SURFACE_INSET};
            border: 1px solid {BORDER_INSET};
            padding: 0.28rem;
            border-radius: 11px;
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            padding: 0.42rem 1rem;
            font-size: 0.86rem;
            font-weight: 500;
            color: {TEXT_SECONDARY};
        }}
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(180deg, #1C202A 0%, #151921 100%) !important;
            color: {TEXT_PRIMARY} !important;
            border: 1px solid #2A303C;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        }}
        /* Restrained Micro-Bevel Buttons */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background: linear-gradient(180deg, #12C48B 0%, #0EA472 100%);
            border: 1px solid rgba(52, 211, 153, 0.25);
            color: #052017 !important;
            border-radius: 9px;
            font-weight: 600;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.18);
            transition: filter 0.15s ease, transform 0.15s ease;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            filter: brightness(1.06);
            transform: translateY(-1px);
        }}
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {{
            border-radius: 9px;
            font-weight: 500;
            border: 1px solid #282D38;
            background: linear-gradient(180deg, #1B1F28 0%, #151820 100%);
            color: {TEXT_PRIMARY} !important;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.04);
            transition: border-color 0.15s ease, transform 0.15s ease;
        }}
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button[kind="secondary"]:hover {{
            border-color: #373E4D;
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
