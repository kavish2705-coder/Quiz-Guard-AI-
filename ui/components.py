"""Reusable UI components, design system, session lifecycle, and adapters.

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

# Design tokens aligned with QuizGuard AI PRD & Presentation Deck
NAVY_DARK = "#070D1B"
NAVY_MID = "#0F172A"
ROYAL_BLUE = "#2563EB"
ROYAL_BLUE_DARK = "#1D4ED8"
TEAL_ACCENT = "#14B8A6"
TEAL_DEEP = "#0D9488"
BG_SLATE = "#F4F7FB"
BORDER_SLATE = "#E2E8F0"
SUCCESS_GREEN = "#16A34A"
WARNING_AMBER = "#D97706"
ERROR_RED = "#DC2626"

GROUNDING_LABELS: dict[str, tuple[str, str, str]] = {
    "supported": ("Supported", SUCCESS_GREEN, "#DCFCE7"),
    "contradicted": ("Contradicted", ERROR_RED, "#FEE2E2"),
    "insufficient_evidence": ("Insufficient Evidence", WARNING_AMBER, "#FEF3C7"),
    "needs_review": ("Needs Human Review", WARNING_AMBER, "#FEF3C7"),
    "strong evidence candidate": ("Strong Evidence Candidate", TEAL_DEEP, "#CCFBF1"),
    "weak evidence candidate": ("Weak Evidence Candidate", WARNING_AMBER, "#FEF3C7"),
}

DISTRACTOR_LABELS: dict[str, tuple[str, str, str]] = {
    "strong": ("Strong", SUCCESS_GREEN, "#DCFCE7"),
    "acceptable": ("Acceptable", TEAL_DEEP, "#CCFBF1"),
    "weak": ("Weak", ERROR_RED, "#FEE2E2"),
    "duplicate": ("Duplicate", ERROR_RED, "#FEE2E2"),
    "potentially ambiguous": ("Potentially Ambiguous", WARNING_AMBER, "#FEF3C7"),
}


def inject_custom_css() -> None:
    """Inject refined color grading, typography, and elevated card styling."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

        /* Global canvas with subtle ambient gradient */
        .stApp {{
            background:
                radial-gradient(900px 380px at 82% -6%, rgba(20, 184, 166, 0.08), transparent 60%),
                radial-gradient(850px 360px at 18% -4%, rgba(37, 99, 235, 0.08), transparent 60%),
                {BG_SLATE};
            color: {NAVY_MID};
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        .block-container {{
            padding-top: 1.65rem;
            padding-bottom: 3.5rem;
            max-width: 1240px;
        }}
        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            letter-spacing: -0.02em;
            color: {NAVY_MID};
        }}
        code, .qg-mono {{
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        }}
        /* Translucent top bar */
        header[data-testid="stHeader"] {{
            background: rgba(244, 247, 251, 0.82);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(226, 232, 240, 0.85);
        }}
        /* Deep Obsidian-Navy Sidebar with subtle Teal glow */
        section[data-testid="stSidebar"] {{
            background:
                radial-gradient(320px 260px at 15% 5%, rgba(20, 184, 166, 0.14), transparent 70%),
                linear-gradient(180deg, {NAVY_DARK} 0%, #0D162B 60%, #101D38 100%);
            border-right: 3px solid {TEAL_ACCENT};
        }}
        section[data-testid="stSidebar"] * {{
            color: #E2E8F0;
        }}
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.4rem;
        }}
        section[data-testid="stSidebar"] .stRadio label {{
            background: rgba(255, 255, 255, 0.035);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 11px;
            padding: 0.52rem 0.82rem;
            font-weight: 600;
            transition: all 0.18s ease;
        }}
        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(20, 184, 166, 0.14);
            border-color: rgba(20, 184, 166, 0.48);
            transform: translateX(2px);
        }}
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: linear-gradient(90deg, rgba(37, 99, 235, 0.9) 0%, rgba(20, 184, 166, 0.82) 100%);
            border-color: rgba(94, 234, 212, 0.65);
            color: #FFFFFF !important;
            box-shadow: 0 6px 16px rgba(13, 148, 136, 0.25);
        }}
        /* Sidebar Brand & Telemetry Cards */
        .qg-sidebar-brand {{
            background: linear-gradient(135deg, rgba(255,255,255,0.07) 0%, rgba(20,184,166,0.08) 100%);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-left: 4px solid {TEAL_ACCENT};
            border-radius: 12px;
            padding: 0.95rem 1.05rem;
            margin-bottom: 0.85rem;
        }}
        .qg-sidebar-title {{
            font-size: 1.2rem;
            font-weight: 800;
            letter-spacing: 0.04em;
            color: #FFFFFF !important;
            margin: 0;
        }}
        .qg-sidebar-sub {{
            font-size: 0.78rem;
            color: #5EEAD4 !important;
            font-weight: 600;
            margin-top: 0.22rem;
        }}
        .qg-sidebar-stat {{
            background: rgba(7, 13, 27, 0.68);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 12px;
            padding: 0.85rem 0.95rem;
            margin-top: 0.45rem;
            font-size: 0.84rem;
        }}
        /* Hero Banner */
        .qg-hero {{
            background:
                radial-gradient(520px 280px at 88% 18%, rgba(20, 184, 166, 0.22), transparent 65%),
                radial-gradient(480px 260px at 35% 110%, rgba(37, 99, 235, 0.26), transparent 65%),
                linear-gradient(128deg, {NAVY_DARK} 0%, #0E1B36 56%, #0B253B 100%);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-left: 7px solid {TEAL_ACCENT};
            border-radius: 18px;
            padding: 2.1rem 2.3rem;
            color: #FFFFFF;
            box-shadow: 0 20px 44px -18px rgba(7, 13, 27, 0.55);
            margin-bottom: 1.25rem;
        }}
        .qg-hero-grid {{
            display: grid;
            grid-template-columns: 1.35fr 0.95fr;
            gap: 1.75rem;
            align-items: center;
        }}
        .qg-hero-eyebrow {{
            display: inline-block;
            background: rgba(20, 184, 166, 0.14);
            color: #5EEAD4;
            border: 1px solid rgba(94, 234, 212, 0.38);
            border-radius: 999px;
            padding: 0.24rem 0.85rem;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.85rem;
        }}
        .qg-hero h1 {{
            font-size: 2.65rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.08;
            margin: 0 0 0.4rem 0;
            color: #FFFFFF !important;
        }}
        .qg-hero-subtitle {{
            font-size: 1.22rem;
            font-weight: 700;
            background: linear-gradient(90deg, #5EEAD4 0%, #60A5FA 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0 0 0.6rem 0;
        }}
        .qg-hero-tagline {{
            font-size: 0.98rem;
            color: #CBD5E1;
            line-height: 1.55;
            margin: 0 0 1rem 0;
        }}
        .qg-hero-chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }}
        .qg-hero-chip {{
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 8px;
            padding: 0.28rem 0.65rem;
            font-size: 0.77rem;
            font-weight: 600;
            color: #E2E8F0;
        }}
        .qg-hero-preview {{
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.24);
            border-radius: 14px;
            padding: 1.05rem 1.15rem;
            backdrop-filter: blur(8px);
        }}
        .qg-hero-preview-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.45rem 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.14);
            font-size: 0.83rem;
            color: #CBD5E1;
        }}
        .qg-hero-preview-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        /* Workflow Stepper */
        .qg-stepper {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.65rem;
            margin-bottom: 1.3rem;
        }}
        .qg-step {{
            background: rgba(255, 255, 255, 0.9);
            border: 1px solid {BORDER_SLATE};
            border-radius: 13px;
            padding: 0.65rem 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.6rem;
            font-size: 0.84rem;
            font-weight: 600;
            color: #64748B;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.03);
        }}
        .qg-step-active {{
            border-color: #93C5FD;
            background: linear-gradient(135deg, #EFF6FF 0%, #F0FDFA 100%);
            color: #1E40AF;
            box-shadow: 0 6px 16px -6px rgba(37, 99, 235, 0.25);
        }}
        .qg-step-done {{
            border-color: #BBF7D0;
            background: #F0FDF4;
            color: #15803D;
        }}
        .qg-step-num {{
            width: 24px;
            height: 24px;
            border-radius: 999px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 0.76rem;
            font-weight: 800;
            background: #E2E8F0;
            color: #334155;
            flex-shrink: 0;
        }}
        .qg-step-active .qg-step-num {{
            background: linear-gradient(135deg, {ROYAL_BLUE} 0%, {TEAL_DEEP} 100%);
            color: #FFFFFF;
        }}
        .qg-step-done .qg-step-num {{
            background: {SUCCESS_GREEN};
            color: #FFFFFF;
        }}
        /* Elevated Surfaces & KPI Cards */
        .qg-card {{
            background: #FFFFFF;
            border: 1px solid {BORDER_SLATE};
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04), 0 10px 26px -14px rgba(15, 23, 42, 0.12);
            margin-bottom: 0.95rem;
        }}
        .qg-card-hover {{
            transition: transform 0.18s ease, box-shadow 0.18s ease;
        }}
        .qg-card-hover:hover {{
            transform: translateY(-2px);
            box-shadow: 0 14px 30px -14px rgba(37, 99, 235, 0.2);
        }}
        .qg-kpi {{
            background: linear-gradient(180deg, #FFFFFF 0%, #FAFBFD 100%);
            border: 1px solid {BORDER_SLATE};
            border-top: 4px solid {ROYAL_BLUE};
            border-radius: 14px;
            padding: 1rem 1.1rem;
            box-shadow: 0 2px 10px -4px rgba(15, 23, 42, 0.07);
            height: 100%;
        }}
        .qg-kpi-label {{
            font-size: 0.74rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.3rem;
        }}
        .qg-kpi-val {{
            font-size: 1.72rem;
            font-weight: 800;
            color: {NAVY_MID};
            line-height: 1.12;
        }}
        .qg-kpi-sub {{
            font-size: 0.78rem;
            color: #64748B;
            margin-top: 0.32rem;
        }}
        /* Numbered Problem Tiles */
        .qg-problem-item {{
            display: flex;
            align-items: flex-start;
            gap: 0.7rem;
            padding: 0.55rem 0.65rem;
            border-radius: 10px;
            background: #F8FAFC;
            border: 1px solid #EEF2F7;
            margin-bottom: 0.48rem;
            font-size: 0.88rem;
            color: #334155;
        }}
        .qg-problem-item:last-child {{
            margin-bottom: 0;
        }}
        .qg-problem-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 700;
            color: {ROYAL_BLUE};
            background: #DBEAFE;
            border-radius: 6px;
            padding: 0.14rem 0.42rem;
            flex-shrink: 0;
            margin-top: 0.08rem;
        }}
        /* Worked Example Option Pills */
        .qg-opt {{
            border-radius: 11px;
            padding: 0.68rem 0.95rem;
            margin-bottom: 0.5rem;
            font-weight: 600;
            font-size: 0.91rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .qg-opt-neutral {{
            background: #F1F5F9;
            color: #1E293B;
            border: 1px solid #E2E8F0;
        }}
        .qg-opt-correct {{
            background: linear-gradient(90deg, #DCFCE7 0%, #ECFDF5 100%);
            color: #166534;
            border: 1px solid #86EFAC;
        }}
        .qg-opt-weak {{
            background: linear-gradient(90deg, #FEE2E2 0%, #FEF2F2 100%);
            color: #991B1B;
            border: 1px solid #FCA5A5;
        }}
        .qg-opt-tag {{
            font-size: 0.74rem;
            font-weight: 700;
            padding: 0.14rem 0.5rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.75);
        }}
        /* Progress Bars */
        .qg-bar-wrap {{
            margin-bottom: 0.6rem;
        }}
        .qg-bar-head {{
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            font-weight: 600;
            color: #334155;
            margin-bottom: 0.24rem;
        }}
        .qg-bar-track {{
            width: 100%;
            height: 9px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
        }}
        .qg-bar-fill {{
            height: 100%;
            border-radius: 999px;
            transition: width 0.25s ease;
        }}
        /* Pipeline Step Cards */
        .qg-pipe-box {{
            border-radius: 16px;
            padding: 1.25rem 1.3rem;
            color: #FFFFFF;
            height: 100%;
            box-shadow: 0 12px 26px -14px rgba(15, 23, 42, 0.4);
        }}
        .qg-callout-banner {{
            background: linear-gradient(90deg, #EFF6FF 0%, #F0FDFA 100%);
            border: 1px solid #BFDBFE;
            border-left: 5px solid {ROYAL_BLUE};
            border-radius: 12px;
            padding: 0.9rem 1.15rem;
            color: #1E3A8A;
            font-weight: 600;
            font-size: 0.92rem;
            margin-top: 0.75rem;
            margin-bottom: 0.75rem;
        }}
        /* Monospace Span Chip */
        .qg-span-chip {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.76rem;
            font-weight: 600;
            color: #0F766E;
            background: #CCFBF1;
            border: 1px solid #99F6E4;
            border-radius: 7px;
            padding: 0.14rem 0.5rem;
            margin-right: 0.35rem;
        }}
        /* Styled Tabs & Primary Buttons */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.5rem;
            background: #E2E8F0;
            padding: 0.3rem;
            border-radius: 12px;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 9px;
            padding: 0.45rem 1rem;
            font-weight: 600;
        }}
        .stTabs [aria-selected="true"] {{
            background: #FFFFFF !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08);
        }}
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {ROYAL_BLUE} 0%, {ROYAL_BLUE_DARK} 100%);
            border: none;
            border-radius: 11px;
            font-weight: 700;
            box-shadow: 0 6px 16px -6px rgba(37, 99, 235, 0.5);
        }}
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {{
            border-radius: 11px;
            font-weight: 600;
            border: 1px solid #CBD5E1;
            background: #FFFFFF;
        }}
        @media (max-width: 900px) {{
            .qg-hero-grid {{
                grid-template-columns: 1fr;
            }}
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
    """Render a 4-stage live progress bar reflecting session completion."""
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
    accent: str = ROYAL_BLUE,
) -> None:
    """Render a crisp KPI metric card with escaped content."""
    sub_html = f'<div class="qg-kpi-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="qg-kpi" style="border-top-color:{accent};">
            <div class="qg-kpi-label">{html.escape(label)}</div>
            <div class="qg-kpi-val">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_score_bar(
    label: str,
    score: float,
    color: str = ROYAL_BLUE,
    max_val: float = 100.0,
) -> None:
    """Render a horizontal score bar normalized to max_val."""
    pct = max(0.0, min(100.0, (float(score) / max_val) * 100.0 if max_val else 0.0))
    display_val = f"{score:.1f}/{max_val:.0f}" if max_val == 100.0 else f"{score:.2f}"
    st.markdown(
        f"""
        <div class="qg-bar-wrap">
            <div class="qg-bar-head">
                <span>{html.escape(label)}</span>
                <span class="qg-mono">{html.escape(display_val)}</span>
            </div>
            <div class="qg-bar-track">
                <div class="qg-bar-fill" style="width:{pct:.1f}%;background:linear-gradient(90deg,{color} 0%,{color}CC 100%);"></div>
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
    """Render an accessible text-and-color pill badge."""
    safe_text = html.escape(f"{prefix}{label}".strip())
    if bg_color:
        style = (
            f"display:inline-block;padding:0.28rem 0.82rem;border-radius:999px;"
            f"font-size:0.82rem;font-weight:700;color:{color};"
            f"background-color:{bg_color};border:1px solid {color}45;"
        )
    else:
        style = (
            f"display:inline-block;padding:0.28rem 0.82rem;border-radius:999px;"
            f"font-size:0.82rem;font-weight:700;color:#FFFFFF;background-color:{color};"
        )
    st.markdown(f'<span style="{style}">{safe_text}</span>', unsafe_allow_html=True)


def format_grounding_status(status: str) -> tuple[str, str]:
    """Map raw grounding status strings to display label and theme color."""
    normalized = str(status or "needs_review").strip().lower()
    entry = GROUNDING_LABELS.get(normalized)
    if entry:
        return entry[0], entry[1]
    return str(status or "Needs Human Review").replace("_", " ").title(), WARNING_AMBER


def format_grounding_badge(status: str) -> tuple[str, str, str]:
    """Return (label, text_color, background_tint) for grounding status."""
    normalized = str(status or "needs_review").strip().lower()
    return GROUNDING_LABELS.get(
        normalized,
        (
            str(status or "Needs Human Review").replace("_", " ").title(),
            WARNING_AMBER,
            "#FEF3C7",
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
            WARNING_AMBER,
            "#FEF3C7",
        ),
    )


def render_active_source_banner() -> None:
    """Display the currently indexed source or a warning if none is loaded."""
    summary = st.session_state.get("source_summary")
    if st.session_state.get("document_index") is None or not summary:
        st.warning(
            "No educational source is indexed yet. Go to **Upload Source** to "
            "process a text-based PDF or paste study material first."
        )
        return

    source_type_label = "PDF" if summary.get("source_type") == "pdf" else "Pasted Text"
    mode_tag = "Preview Adapter" if summary.get("is_mock") else "Live Vector Engine"
    safe_name = html.escape(str(summary.get("document_name", "Untitled")))
    st.markdown(
        f"""
        <div class="qg-card" style="border-left:5px solid {TEAL_ACCENT};padding:0.85rem 1.1rem;background:linear-gradient(90deg,#FFFFFF 0%,#F0FDFA 100%);">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;color:{TEAL_DEEP};letter-spacing:0.05em;">
                        Active Source · {html.escape(source_type_label)} · {html.escape(mode_tag)}
                    </div>
                    <div style="font-size:1.05rem;font-weight:700;color:{NAVY_MID};margin-top:0.12rem;">{safe_name}</div>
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

    from core.document import extract_pdf
    from core.retrieval import build_document_index

    is_mock = False
    total_pages: int | None = None

    try:
        pages = extract_pdf(pdf_bytes)
        index = build_document_index(pages)
    except NotImplementedError:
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

    from core.document import process_text
    from core.retrieval import build_document_index

    is_mock = False
    try:
        pages = process_text(raw_text)
        index = build_document_index(pages)
    except NotImplementedError:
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

    from core.verification import verify_mcq

    try:
        result = verify_mcq(mcq, document_index)
        result.setdefault("question_id", mcq.get("question_id", "unknown"))
        result.setdefault("is_mock", False)
        return result
    except NotImplementedError:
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
                    else "Connect Member 3 AI verification engine for full distractor scoring."
                ),
            }
        )

    flags = [
        "Preview adapter active (core/verification.py not implemented yet); "
        "factual grounding and distractor scores are pending."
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
            "Complete Member 2 retrieval and Member 3 NLI/distractor modules to generate live AI scores."
        ],
        "needs_review": True,
        "is_mock": True,
    }
