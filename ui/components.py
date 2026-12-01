"""Reusable UI components, production design system, session lifecycle, and adapters.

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

# Production Matte Carbon & Zinc Palette
BG_CANVAS = "#0B0D10"
BG_SIDEBAR = "#090B0E"
SURFACE_CARD = "#13161C"
SURFACE_ELEVATED = "#181C24"
BORDER_HAIRLINE = "#232730"
BORDER_SUBTLE = "#2B303B"
TEXT_PRIMARY = "#F3F4F6"
TEXT_SECONDARY = "#9CA3AF"
TEXT_MUTED = "#6B7280"

# Restrained Semantic Accents (used sparingly)
ACCENT_EMERALD = "#10B981"
ACCENT_EMERALD_SOFT = "rgba(16, 185, 129, 0.10)"
ACCENT_BLUE = "#3B82F6"
ACCENT_TEAL = "#14B8A6"
ACCENT_AMBER = "#F59E0B"
ACCENT_RED = "#EF4444"

# Backward-compatible aliases imported by page modules
NAVY_DARK = BG_CANVAS
NAVY_MID = SURFACE_CARD
ROYAL_BLUE = ACCENT_BLUE
TEAL_ACCENT = ACCENT_EMERALD
TEAL_DEEP = ACCENT_EMERALD
VIOLET_ACCENT = "#6B7280"
SUCCESS_GREEN = ACCENT_EMERALD
WARNING_AMBER = ACCENT_AMBER
ERROR_RED = ACCENT_RED

GROUNDING_LABELS: dict[str, tuple[str, str, str]] = {
    "supported": ("Supported", "#34D399", "rgba(16, 185, 129, 0.12)"),
    "contradicted": ("Contradicted", "#F87171", "rgba(239, 68, 68, 0.12)"),
    "insufficient_evidence": ("Insufficient Evidence", "#FBBF24", "rgba(245, 158, 11, 0.12)"),
    "needs_review": ("Needs Human Review", "#FBBF24", "rgba(245, 158, 11, 0.12)"),
    "strong evidence candidate": ("Strong Evidence Candidate", "#34D399", "rgba(16, 185, 129, 0.12)"),
    "weak evidence candidate": ("Weak Evidence Candidate", "#FBBF24", "rgba(245, 158, 11, 0.12)"),
}

DISTRACTOR_LABELS: dict[str, tuple[str, str, str]] = {
    "strong": ("Strong", "#34D399", "rgba(16, 185, 129, 0.12)"),
    "acceptable": ("Acceptable", "#60A5FA", "rgba(59, 130, 246, 0.12)"),
    "weak": ("Weak", "#F87171", "rgba(239, 68, 68, 0.12)"),
    "duplicate": ("Duplicate", "#F87171", "rgba(239, 68, 68, 0.12)"),
    "potentially ambiguous": ("Potentially Ambiguous", "#FBBF24", "rgba(245, 158, 11, 0.12)"),
}


def inject_custom_css() -> None:
    """Inject restrained, production-grade matte dark CSS."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        /* Clean Matte Canvas (no grids, no neon glows) */
        .stApp {{
            background-color: {BG_CANVAS};
            color: {TEXT_PRIMARY};
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1180px;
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
        /* Subtle Top Bar */
        header[data-testid="stHeader"] {{
            background: rgba(11, 13, 16, 0.88);
            backdrop-filter: blur(8px);
            border-bottom: 1px solid {BORDER_HAIRLINE};
        }}
        /* Clean Left Sidebar Rail */
        section[data-testid="stSidebar"] {{
            background-color: {BG_SIDEBAR};
            border-right: 1px solid {BORDER_HAIRLINE};
        }}
        section[data-testid="stSidebar"] * {{
            color: #D1D5DB;
        }}
        section[data-testid="stSidebar"] .stRadio > div {{
            gap: 0.2rem;
        }}
        section[data-testid="stSidebar"] .stRadio label {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            padding: 0.44rem 0.72rem;
            font-size: 0.88rem;
            font-weight: 500;
            color: #9CA3AF;
            transition: background-color 0.14s ease, color 0.14s ease;
        }}
        section[data-testid="stSidebar"] .stRadio label:hover {{
            background: rgba(255, 255, 255, 0.04);
            color: #F3F4F6;
        }}
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {{
            background: #181C24;
            border-color: #2A303C;
            color: #F9FAFB !important;
            font-weight: 600;
        }}
        /* Sidebar Brand & Status Panel */
        .qg-sidebar-brand {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.35rem 0.25rem 0.85rem 0.25rem;
            border-bottom: 1px solid {BORDER_HAIRLINE};
            margin-bottom: 0.85rem;
        }}
        .qg-sidebar-title {{
            font-size: 0.98rem;
            font-weight: 700;
            color: #F9FAFB !important;
            letter-spacing: -0.01em;
        }}
        .qg-sidebar-sub {{
            font-size: 0.74rem;
            color: #6B7280 !important;
            margin-top: 0.1rem;
        }}
        .qg-version-pill {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.68rem;
            font-weight: 600;
            color: #9CA3AF !important;
            background: #161A22;
            border: 1px solid #262B36;
            border-radius: 6px;
            padding: 0.12rem 0.42rem;
        }}
        .qg-sidebar-stat {{
            background: #11141A;
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 10px;
            padding: 0.78rem 0.88rem;
            margin-top: 0.5rem;
            font-size: 0.8rem;
        }}
        /* Hero Telemetry Inset Box */
        .qg-hero-preview {{
            background: #0E1116;
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 11px;
            padding: 1rem 1.15rem;
        }}
        .qg-hero-preview-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.48rem 0;
            border-bottom: 1px solid #1C2029;
            font-size: 0.82rem;
            color: #9CA3AF;
        }}
        .qg-hero-preview-row:last-child {{
            border-bottom: none;
            padding-bottom: 0;
        }}
        .qg-chip-row {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.85rem;
            margin-bottom: 1.05rem;
        }}
        .qg-micro-chip {{
            background: #181C24;
            border: 1px solid #282D38;
            border-radius: 7px;
            padding: 0.24rem 0.62rem;
            font-size: 0.75rem;
            font-weight: 500;
            color: #D1D5DB;
        }}
        /* Clean Horizontal Workflow Stepper */
        .qg-stepper {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.55rem;
            margin-bottom: 1.25rem;
        }}
        .qg-step {{
            background: {SURFACE_CARD};
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 10px;
            padding: 0.58rem 0.85rem;
            display: flex;
            align-items: center;
            gap: 0.55rem;
            font-size: 0.82rem;
            font-weight: 500;
            color: #6B7280;
        }}
        .qg-step-active {{
            border-color: #363D4B;
            background: #181C24;
            color: #F3F4F6;
            font-weight: 600;
        }}
        .qg-step-done {{
            border-color: rgba(16, 185, 129, 0.28);
            background: rgba(16, 185, 129, 0.08);
            color: #34D399;
        }}
        .qg-step-num {{
            width: 21px;
            height: 21px;
            border-radius: 6px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 600;
            background: #1F242E;
            color: #9CA3AF;
            flex-shrink: 0;
        }}
        .qg-step-active .qg-step-num {{
            background: {ACCENT_EMERALD};
            color: #06281E;
            font-weight: 700;
        }}
        .qg-step-done .qg-step-num {{
            background: {ACCENT_EMERALD};
            color: #06281E;
            font-weight: 700;
        }}
        /* Matte Cards & KPI Surfaces */
        .qg-card {{
            background: {SURFACE_CARD};
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 12px;
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.85rem;
            color: {TEXT_PRIMARY};
        }}
        .qg-card-hover {{
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }}
        .qg-card-hover:hover {{
            border-color: #343B48;
            background: #161A22;
        }}
        .qg-kpi {{
            background: {SURFACE_CARD};
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 12px;
            padding: 0.95rem 1.05rem;
            height: 100%;
        }}
        .qg-kpi-label {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #6B7280;
            margin-bottom: 0.28rem;
        }}
        .qg-kpi-val {{
            font-size: 1.6rem;
            font-weight: 700;
            color: #F9FAFB;
            line-height: 1.15;
        }}
        .qg-kpi-sub {{
            font-size: 0.77rem;
            color: #9CA3AF;
            margin-top: 0.28rem;
        }}
        /* Numbered Failure Rows */
        .qg-problem-item {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            padding: 0.56rem 0.72rem;
            border-radius: 8px;
            background: #171B22;
            border: 1px solid #222630;
            margin-bottom: 0.44rem;
            font-size: 0.85rem;
            color: #D1D5DB;
        }}
        .qg-problem-item:last-child {{
            margin-bottom: 0;
        }}
        .qg-problem-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            font-weight: 600;
            color: #9CA3AF;
            background: #20252F;
            border: 1px solid #2D3340;
            border-radius: 5px;
            padding: 0.1rem 0.38rem;
            flex-shrink: 0;
        }}
        /* Option Rows (Worked Diagnostic & Live Preview) */
        .qg-opt {{
            border-radius: 8px;
            padding: 0.6rem 0.85rem;
            margin-bottom: 0.45rem;
            font-weight: 500;
            font-size: 0.88rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .qg-opt-neutral {{
            background: #171B22;
            color: #E5E7EB;
            border: 1px solid #242934;
        }}
        .qg-opt-correct {{
            background: rgba(16, 185, 129, 0.10);
            color: #D1FAE5;
            border: 1px solid rgba(16, 185, 129, 0.32);
        }}
        .qg-opt-weak {{
            background: rgba(239, 68, 68, 0.10);
            color: #FEE2E2;
            border: 1px solid rgba(239, 68, 68, 0.32);
        }}
        .qg-opt-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            font-weight: 600;
            padding: 0.14rem 0.5rem;
            border-radius: 6px;
            background: rgba(11, 13, 16, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }}
        /* Minimal Progress Bars */
        .qg-bar-wrap {{
            margin-bottom: 0.6rem;
        }}
        .qg-bar-head {{
            display: flex;
            justify-content: space-between;
            font-size: 0.8rem;
            font-weight: 500;
            color: #D1D5DB;
            margin-bottom: 0.24rem;
        }}
        .qg-bar-track {{
            width: 100%;
            height: 7px;
            background: #1F242E;
            border-radius: 999px;
            overflow: hidden;
        }}
        .qg-bar-fill {{
            height: 100%;
            border-radius: 999px;
        }}
        /* Architecture Cards & Footer Spec Strip */
        .qg-pipe-box {{
            background: {SURFACE_CARD};
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 12px;
            padding: 1.15rem 1.2rem;
            height: 100%;
        }}
        .qg-callout-banner {{
            background: #11141A;
            border: 1px solid {BORDER_HAIRLINE};
            border-radius: 10px;
            padding: 0.78rem 1.1rem;
            color: #9CA3AF;
            font-size: 0.84rem;
            font-weight: 500;
            text-align: center;
            margin-top: 0.75rem;
            margin-bottom: 0.75rem;
        }}
        .qg-span-chip {{
            display: inline-block;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 500;
            color: #D1D5DB;
            background: #1A1E27;
            border: 1px solid #2B303C;
            border-radius: 6px;
            padding: 0.14rem 0.48rem;
            margin-right: 0.35rem;
        }}
        /* Native Streamlit Bordered Containers, Tabs & Buttons */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: {SURFACE_CARD};
            border-color: {BORDER_HAIRLINE} !important;
            border-radius: 12px !important;
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.35rem;
            background: #11141A;
            border: 1px solid {BORDER_HAIRLINE};
            padding: 0.26rem;
            border-radius: 10px;
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 7px;
            padding: 0.4rem 0.95rem;
            font-size: 0.86rem;
            font-weight: 500;
            color: #9CA3AF;
        }}
        .stTabs [aria-selected="true"] {{
            background: #1E232D !important;
            color: #F9FAFB !important;
            border: 1px solid #2D3340;
        }}
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background-color: {ACCENT_EMERALD};
            border: 1px solid {ACCENT_EMERALD};
            color: #052017 !important;
            border-radius: 8px;
            font-weight: 600;
            transition: filter 0.15s ease;
        }}
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            filter: brightness(1.08);
        }}
        .stButton > button[kind="secondary"],
        .stDownloadButton > button[kind="secondary"] {{
            border-radius: 8px;
            font-weight: 500;
            border: 1px solid #2B303B;
            background: #181C24;
            color: #E5E7EB !important;
        }}
        .stButton > button[kind="secondary"]:hover,
        .stDownloadButton > button[kind="secondary"]:hover {{
            border-color: #3E4554;
            background: #1F242E;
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
    accent: str = BORDER_SUBTLE,
) -> None:
    """Render a crisp matte KPI metric card with escaped content."""
    sub_html = f'<div class="qg-kpi-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="qg-kpi" style="border-top:2px solid {accent};">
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
    color: str = ACCENT_EMERALD,
    max_val: float = 100.0,
) -> None:
    """Render a clean horizontal score bar normalized to max_val."""
    pct = max(0.0, min(100.0, (float(score) / max_val) * 100.0 if max_val else 0.0))
    display_val = f"{score:.1f}/{max_val:.0f}" if max_val == 100.0 else f"{score:.2f}"
    st.markdown(
        f"""
        <div class="qg-bar-wrap">
            <div class="qg-bar-head">
                <span>{html.escape(label)}</span>
                <span class="qg-mono" style="color:#E5E7EB;">{html.escape(display_val)}</span>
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
    """Render an accessible text-and-color pill badge."""
    safe_text = html.escape(f"{prefix}{label}".strip())
    if bg_color:
        style = (
            f"display:inline-block;padding:0.22rem 0.68rem;border-radius:6px;"
            f"font-size:0.78rem;font-weight:600;color:{color};"
            f"background-color:{bg_color};border:1px solid {color}40;"
        )
    else:
        style = (
            f"display:inline-block;padding:0.22rem 0.68rem;border-radius:6px;"
            f"font-size:0.78rem;font-weight:600;color:#052017;background-color:{color};"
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
            "rgba(245, 158, 11, 0.12)",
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
            "rgba(245, 158, 11, 0.12)",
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
        <div class="qg-card" style="border-left:3px solid {ACCENT_EMERALD};padding:0.8rem 1.05rem;">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
                <div>
                    <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;font-weight:600;text-transform:uppercase;color:#34D399;letter-spacing:0.05em;">
                        ● Active Source · {html.escape(source_type_label)} · {html.escape(mode_tag)}
                    </div>
                    <div style="font-size:0.98rem;font-weight:600;color:#F3F4F6;margin-top:0.15rem;">{safe_name}</div>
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
