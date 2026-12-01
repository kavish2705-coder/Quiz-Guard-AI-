"""Reusable UI components, futuristic design system, session lifecycle, and adapters.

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

# Futuristic Cyber-Academic Palette
NAVY_DARK = "#050914"
NAVY_MID = "#0D1528"
SURFACE_GLASS = "rgba(13, 21, 40, 0.78)"
ROYAL_BLUE = "#3B82F6"
ROYAL_BLUE_DARK = "#2563EB"
TEAL_ACCENT = "#06B6D4"
TEAL_DEEP = "#0891B2"
VIOLET_ACCENT = "#8B5CF6"
BG_SLATE = "#050914"
BORDER_SLATE = "rgba(56, 189, 248, 0.22)"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
SUCCESS_GREEN = "#10B981"
WARNING_AMBER = "#F59E0B"
ERROR_RED = "#F43F5E"

GROUNDING_LABELS: dict[str, tuple[str, str, str]] = {
    "supported": ("Supported", "#34D399", "rgba(16, 185, 129, 0.16)"),
    "contradicted": ("Contradicted", "#FB7185", "rgba(244, 63, 94, 0.16)"),
    "insufficient_evidence": ("Insufficient Evidence", "#FBBF24", "rgba(245, 158, 11, 0.16)"),
    "needs_review": ("Needs Human Review", "#FBBF24", "rgba(245, 158, 11, 0.16)"),
    "strong evidence candidate": ("Strong Evidence Candidate", "#22D3EE", "rgba(6, 182, 212, 0.16)"),
    "weak evidence candidate": ("Weak Evidence Candidate", "#FBBF24", "rgba(245, 158, 11, 0.16)"),
}

DISTRACTOR_LABELS: dict[str, tuple[str, str, str]] = {
    "strong": ("Strong", "#34D399", "rgba(16, 185, 129, 0.16)"),
    "acceptable": ("Acceptable", "#22D3EE", "rgba(6, 182, 212, 0.16)"),
    "weak": ("Weak", "#FB7185", "rgba(244, 63, 94, 0.16)"),
    "duplicate": ("Duplicate", "#FB7185", "rgba(244, 63, 94, 0.16)"),
    "potentially ambiguous": ("Potentially Ambiguous", "#FBBF24", "rgba(245, 158, 11, 0.16)"),
}


def inject_custom_css() -> None:
    """Inject futuristic dark glassmorphism, neon HUD, and cyber-grid styling."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap');

        @keyframes qgPulse {{
            0%, 100% {{ opacity: 1; box-shadow: 0 0 0 0 rgba(34, 211, 238, 0.7); }}
            50% {{ opacity: 0.65; box-shadow: 0 0 0 6px rgba(34, 211, 238, 0); }}
        }}

        /* Deep Space Canvas + Subtle Cyber Grid + Aurora Glow */
        .stApp {{
            background:
                radial-gradient(900px 420px at 85% -8%, rgba(6, 182, 212, 0.16), transparent 60%),
                radial-gradient(820px 380px at 15% -5%, rgba(59, 130, 246, 0.18), transparent 60%),
                radial-gradient(640px 320px at 50% 105%, rgba(139, 92, 246, 0.10), transparent 65%),
                linear-gradient(rgba(56, 189, 248, 0.035) 1px, transparent 1px),
                linear-gradient(90deg, rgba(56, 189, 248, 0.035) 1px, transparent 1px),
                {NAVY_DARK};
            background-size: auto, auto, auto, 38px 38px, 38px 38px, auto;
            color: {TEXT_PRIMARY};
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        .block-container {{
            padding-top: 1.65rem;
            padding-bottom: 3.5rem;
            max-width: 1260px;
        }}
        h1, h2, h3, h4 {{
            font-family: 'Space Grotesk', 'Plus Jakarta Sans', sans-serif;
            letter-spacing: -0.02em;
            color: {TEXT_PRIMARY} !important;
        }}
        p, li, label, span {{
            color: #CBD5E1;
        }}
        code, .qg-mono {{
            font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
        }}
        /* Translucent Glass Header */
        header[data-testid="stHeader"] {{
            background: rgba(5, 9, 20, 0.72);
            backdrop-filter: blur(12px);
            border-bottom: 1px solid rgba(56, 189, 248, 0.14);
        }}
        /* Futuristic Obsidian Sidebar */
        section[data-testid="stSidebar"] {{
            background:
                radial-gradient(320px 260px at 15% 4%, rgba(6, 182, 212, 0.18), transparent 70%),
                linear-gradient(180deg, #040711 0%, #091124 65%, #0D1630 100%);
            border-right: 1px solid rgba(34, 211, 238, 0.25);
        }}
        section[data-testid="stSidebar"] * {{
            color: #E2E8F0;
        }}
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.42rem;
        }}
        section[data-testid="stSidebar"] .stRadio label {{
            background: rgba(15, 23, 42, 0.55);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 12px;
            padding: 0.55rem 0.85rem;
            font-weight: 600;
            transition: all 0.2s ease;
        }}
        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(6, 182, 212, 0.14);
            border-color: rgba(34, 211, 238, 0.5);
            transform: translateX(3px);
        }}
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: linear-gradient(90deg, rgba(59, 130, 246, 0.35) 0%, rgba(6, 182, 212, 0.28) 100%);
            border: 1px solid rgba(34, 211, 238, 0.85);
            color: #FFFFFF !important;
            box-shadow: 0 0 20px rgba(6, 182, 212, 0.26), inset 3px 0 0 #22D3EE;
        }}
        .qg-pulse-dot {{
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 999px;
            background: #22D3EE;
            margin-right: 0.45rem;
            animation: qgPulse 2s infinite;
            vertical-align: middle;
        }}
        .qg-sidebar-brand {{
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.88) 0%, rgba(6, 182, 212, 0.12) 100%);
            border: 1px solid rgba(34, 211, 238, 0.32);
            border-radius: 14px;
            padding: 1rem 1.05rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 0 24px rgba(6, 182, 212, 0.12);
        }}
        .qg-sidebar-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.22rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #FFFFFF !important;
            margin: 0;
        }}
        .qg-sidebar-sub {{
            font-size: 0.76rem;
            color: #22D3EE !important;
            font-weight: 600;
            margin-top: 0.22rem;
            letter-spacing: 0.02em;
        }}
        .qg-sidebar-stat {{
            background: rgba(5, 9, 20, 0.72);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-radius: 12px;
            padding: 0.85rem 0.95rem;
            margin-top: 0.5rem;
            font-size: 0.84rem;
        }}
        /* Holographic Hero Command Deck */
        .qg-hero {{
            position: relative;
            background:
                radial-gradient(540px 280px at 88% 15%, rgba(34, 211, 238, 0.24), transparent 65%),
                radial-gradient(480px 260px at 18% 100%, rgba(59, 130, 246, 0.24), transparent 65%),
                linear-gradient(135deg, rgba(13, 21, 40, 0.92) 0%, rgba(15, 28, 56, 0.88) 60%, rgba(11, 37, 59, 0.88) 100%);
            border: 1px solid rgba(34, 211, 238, 0.32);
            border-radius: 20px;
            padding: 2.25rem 2.4rem;
            color: #FFFFFF;
            box-shadow: 0 24px 60px -20px rgba(6, 182, 212, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            backdrop-filter: blur(16px);
            margin-bottom: 1.3rem;
        }}
        .qg-hero-grid {{
            display: grid;
            grid-template-columns: 1.35fr 0.95fr;
            gap: 1.85rem;
            align-items: center;
        }}
        .qg-hero-eyebrow {{
            display: inline-flex;
            align-items: center;
            background: rgba(6, 182, 212, 0.12);
            color: #67E8F9;
            border: 1px solid rgba(34, 211, 238, 0.42);
            border-radius: 999px;
            padding: 0.28rem 0.9rem;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 600;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            margin-bottom: 0.9rem;
        }}
        .qg-hero h1 {{
            font-size: 2.85rem;
            font-weight: 700;
            letter-spacing: -0.03em;
            line-height: 1.05;
            margin: 0 0 0.45rem 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #E0F2FE 55%, #67E8F9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .qg-hero-subtitle {{
            font-size: 1.24rem;
            font-weight: 700;
            background: linear-gradient(90deg, #22D3EE 0%, #60A5FA 55%, #A78BFA 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0 0 0.65rem 0;
        }}
        .qg-hero-tagline {{
            font-size: 0.98rem;
            color: #CBD5E1;
            line-height: 1.6;
            margin: 0 0 1.1rem 0;
        }}
        .qg-hero-chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}
        .qg-hero-chip {{
            background: rgba(15, 23, 42, 0.68);
            border: 1px solid rgba(56, 189, 248, 0.26);
            border-radius: 9px;
            padding: 0.3rem 0.72rem;
            font-size: 0.76rem;
            font-weight: 600;
            color: #E0F2FE;
        }}
        .qg-hero-preview {{
            background: rgba(5, 9, 20, 0.76);
            border: 1px solid rgba(34, 211, 238, 0.28);
            border-radius: 16px;
            padding: 1.15rem 1.25rem;
            box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(12px);
        }}
        .qg-hero-preview-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.52rem 0;
            border-bottom: 1px solid rgba(148, 163, 184, 0.14);
            font-size: 0.83rem;
            color: #CBD5E1;
        }}
        .qg-hero-preview-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        /* HUD Workflow Stepper */
        .qg-stepper {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.7rem;
            margin-bottom: 1.35rem;
        }}
        .qg-step {{
            background: rgba(13, 21, 40, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 13px;
            padding: 0.68rem 0.95rem;
            display: flex;
            align-items: center;
            gap: 0.6rem;
            font-size: 0.83rem;
            font-weight: 600;
            color: #94A3B8;
            backdrop-filter: blur(10px);
        }}
        .qg-step-active {{
            border-color: rgba(34, 211, 238, 0.75);
            background: linear-gradient(135deg, rgba(59, 130, 246, 0.22) 0%, rgba(6, 182, 212, 0.18) 100%);
            color: #F8FAFC;
            box-shadow: 0 0 22px rgba(6, 182, 212, 0.22);
        }}
        .qg-step-done {{
            border-color: rgba(16, 185, 129, 0.48);
            background: rgba(16, 185, 129, 0.12);
            color: #6EE7B7;
        }}
        .qg-step-num {{
            width: 24px;
            height: 24px;
            border-radius: 999px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.75rem;
            font-weight: 700;
            background: rgba(148, 163, 184, 0.2);
            color: #CBD5E1;
            flex-shrink: 0;
        }}
        .qg-step-active .qg-step-num {{
            background: linear-gradient(135deg, {ROYAL_BLUE} 0%, {TEAL_ACCENT} 100%);
            color: #050914;
            font-weight: 800;
        }}
        .qg-step-done .qg-step-num {{
            background: {SUCCESS_GREEN};
            color: #050914;
            font-weight: 800;
        }}
        /* Dark Glass Cards & KPI Surfaces */
        .qg-card {{
            background: {SURFACE_GLASS};
            border: 1px solid {BORDER_SLATE};
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            box-shadow: 0 12px 32px -18px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.05);
            backdrop-filter: blur(12px);
            margin-bottom: 0.95rem;
            color: {TEXT_PRIMARY};
        }}
        .qg-card-hover {{
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
        }}
        .qg-card-hover:hover {{
            transform: translateY(-3px);
            border-color: rgba(34, 211, 238, 0.55);
            box-shadow: 0 14px 32px -14px rgba(6, 182, 212, 0.28);
        }}
        .qg-kpi {{
            background: linear-gradient(180deg, rgba(15, 24, 46, 0.92) 0%, rgba(9, 15, 31, 0.92) 100%);
            border: 1px solid rgba(56, 189, 248, 0.2);
            border-top: 3px solid {TEAL_ACCENT};
            border-radius: 15px;
            padding: 1.05rem 1.15rem;
            box-shadow: 0 10px 26px -14px rgba(0, 0, 0, 0.65);
            height: 100%;
        }}
        .qg-kpi-label {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #94A3B8;
            margin-bottom: 0.35rem;
        }}
        .qg-kpi-val {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.8rem;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.12;
        }}
        .qg-kpi-sub {{
            font-size: 0.78rem;
            color: #94A3B8;
            margin-top: 0.34rem;
        }}
        /* Numbered Diagnostic Tiles */
        .qg-problem-item {{
            display: flex;
            align-items: flex-start;
            gap: 0.72rem;
            padding: 0.58rem 0.7rem;
            border-radius: 11px;
            background: rgba(5, 9, 20, 0.55);
            border: 1px solid rgba(148, 163, 184, 0.14);
            margin-bottom: 0.48rem;
            font-size: 0.88rem;
            color: #CBD5E1;
        }}
        .qg-problem-item:last-child {{
            margin-bottom: 0;
        }}
        .qg-problem-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.73rem;
            font-weight: 700;
            color: #67E8F9;
            background: rgba(6, 182, 212, 0.16);
            border: 1px solid rgba(34, 211, 238, 0.3);
            border-radius: 6px;
            padding: 0.14rem 0.44rem;
            flex-shrink: 0;
            margin-top: 0.08rem;
        }}
        /* Option Diagnostic Rails */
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
            background: rgba(30, 41, 59, 0.62);
            color: #E2E8F0;
            border: 1px solid rgba(148, 163, 184, 0.22);
        }}
        .qg-opt-correct {{
            background: rgba(16, 185, 129, 0.16);
            color: #6EE7B7;
            border: 1px solid rgba(52, 211, 153, 0.45);
            box-shadow: 0 0 18px rgba(16, 185, 129, 0.12);
        }}
        .qg-opt-weak {{
            background: rgba(244, 63, 94, 0.16);
            color: #FDA4AF;
            border: 1px solid rgba(251, 113, 133, 0.45);
            box-shadow: 0 0 18px rgba(244, 63, 94, 0.12);
        }}
        .qg-opt-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            background: rgba(5, 9, 20, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.12);
        }}
        /* Neon Progress Bars */
        .qg-bar-wrap {{
            margin-bottom: 0.65rem;
        }}
        .qg-bar-head {{
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            font-weight: 600;
            color: #CBD5E1;
            margin-bottom: 0.26rem;
        }}
        .qg-bar-track {{
            width: 100%;
            height: 9px;
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 999px;
            overflow: hidden;
        }}
        .qg-bar-fill {{
            height: 100%;
            border-radius: 999px;
            box-shadow: 0 0 12px rgba(34, 211, 238, 0.4);
            transition: width 0.3s ease;
        }}
        /* Pipeline Step Modules */
        .qg-pipe-box {{
            border-radius: 16px;
            padding: 1.3rem 1.35rem;
            color: #FFFFFF;
            height: 100%;
            border: 1px solid rgba(255, 255, 255, 0.14);
            box-shadow: 0 16px 34px -18px rgba(0, 0, 0, 0.75);
        }}
        .qg-callout-banner {{
            background: linear-gradient(90deg, rgba(59, 130, 246, 0.16) 0%, rgba(6, 182, 212, 0.14) 100%);
            border: 1px solid rgba(56, 189, 248, 0.32);
            border-left: 5px solid {TEAL_ACCENT};
            border-radius: 12px;
            padding: 0.92rem 1.15rem;
            color: #E0F2FE;
            font-weight: 600;
            font-size: 0.92rem;
            margin-top: 0.8rem;
            margin-bottom: 0.8rem;
        }}
        /* Monospace HUD Chip */
        .qg-span-chip {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.74rem;
            font-weight: 600;
            color: #67E8F9;
            background: rgba(6, 182, 212, 0.14);
            border: 1px solid rgba(34, 211, 238, 0.32);
            border-radius: 7px;
            padding: 0.16rem 0.52rem;
            margin-right: 0.35rem;
        }}
        /* Native Streamlit Container, Tab & Button Overrides */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: rgba(13, 21, 40, 0.65);
            border-color: rgba(56, 189, 248, 0.2) !important;
            border-radius: 16px !important;
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.5rem;
            background: rgba(13, 21, 40, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.18);
            padding: 0.32rem;
            border-radius: 13px;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 9px;
            padding: 0.45rem 1.05rem;
            font-weight: 600;
            color: #94A3B8;
        }}
        .stTabs [aria-selected="true"] {{
            background: linear-gradient(90deg, rgba(59, 130, 246, 0.32) 0%, rgba(6, 182, 212, 0.28) 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(34, 211, 238, 0.5);
        }}
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {ROYAL_BLUE} 0%, {TEAL_ACCENT} 100%);
            border: none;
            color: #050914 !important;
            border-radius: 11px;
            font-weight: 800;
            box-shadow: 0 0 22px rgba(6, 182, 212, 0.32);
            transition: all 0.18s ease;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            box-shadow: 0 0 28px rgba(34, 211, 238, 0.52);
            transform: translateY(-1px);
        }}
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {{
            border-radius: 11px;
            font-weight: 600;
            border: 1px solid rgba(56, 189, 248, 0.3);
            background: rgba(13, 21, 40, 0.82);
            color: #E2E8F0 !important;
        }}
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button[kind="secondary"]:hover {{
            border-color: rgba(34, 211, 238, 0.7);
            background: rgba(15, 28, 56, 0.92);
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
        ("01", "Upload Source", has_source, current_page == "Upload Source"),
        ("02", "Verify MCQs", has_results, current_page == "MCQ Workspace"),
        ("03", "Inspect Report", has_results, current_page == "Verification Results"),
        ("04", "Analytics & Export", False, current_page == "Analytics"),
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
    accent: str = TEAL_ACCENT,
) -> None:
    """Render a crisp HUD KPI metric card with escaped content."""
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
    color: str = TEAL_ACCENT,
    max_val: float = 100.0,
) -> None:
    """Render a glowing horizontal score bar normalized to max_val."""
    pct = max(0.0, min(100.0, (float(score) / max_val) * 100.0 if max_val else 0.0))
    display_val = f"{score:.1f}/{max_val:.0f}" if max_val == 100.0 else f"{score:.2f}"
    st.markdown(
        f"""
        <div class="qg-bar-wrap">
            <div class="qg-bar-head">
                <span>{html.escape(label)}</span>
                <span class="qg-mono" style="color:#67E8F9;">{html.escape(display_val)}</span>
            </div>
            <div class="qg-bar-track">
                <div class="qg-bar-fill" style="width:{pct:.1f}%;background:linear-gradient(90deg,{color} 0%,#67E8F9 100%);"></div>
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
            f"font-size:0.8rem;font-weight:700;color:{color};"
            f"background-color:{bg_color};border:1px solid {color}55;"
        )
    else:
        style = (
            f"display:inline-block;padding:0.28rem 0.82rem;border-radius:999px;"
            f"font-size:0.8rem;font-weight:700;color:#050914;background-color:{color};"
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
            "#FBBF24",
            "rgba(245, 158, 11, 0.16)",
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
            "rgba(245, 158, 11, 0.16)",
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
        <div class="qg-card" style="border-left:5px solid {TEAL_ACCENT};padding:0.88rem 1.15rem;background:linear-gradient(90deg,rgba(13,21,40,0.9) 0%,rgba(6,182,212,0.12) 100%);">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.71rem;font-weight:700;text-transform:uppercase;color:#22D3EE;letter-spacing:0.06em;">
                        <span class="qg-pulse-dot"></span>Active Source · {html.escape(source_type_label)} · {html.escape(mode_tag)}
                    </div>
                    <div style="font-size:1.05rem;font-weight:700;color:#F8FAFC;margin-top:0.18rem;">{safe_name}</div>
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
