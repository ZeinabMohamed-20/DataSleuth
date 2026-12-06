"""Reusable HTML building blocks for the Streamlit interface."""

from html import escape
from pathlib import Path
from urllib.parse import quote

import pandas as pd
import streamlit as st

_ICON_PATHS = {
    "logo": '<circle cx="11" cy="11" r="6"/><line x1="20" y1="20" x2="15.5" y2="15.5"/>'
            '<polyline points="8.5 11 10.5 13 13.5 9.5"/>',
    "home": '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/>',
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/>'
              '<line x1="12" y1="3" x2="12" y2="15"/>',
    "profile": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/>'
               '<line x1="6" y1="20" x2="6" y2="14"/>',
    "detect": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>',
    "knowledge": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
                 '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "inference": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/>'
                 '<line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/>'
                 '<line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/>'
                 '<line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/>'
                 '<line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/>',
    "decision": '<circle cx="12" cy="12" r="10"/>'
                '<polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "clean": '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/>',
    "report": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
              '<polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/>'
              '<line x1="16" y1="17" x2="8" y2="17"/>',
    "alert": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
             '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "error": '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/>'
             '<line x1="9" y1="9" x2="15" y2="15"/>',
    "arrow": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
}


def icon(name: str) -> str:
    """Return a Lucide-style line icon that inherits the surrounding text color."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_ICON_PATHS[name]}</svg>'
    )
    return f'<span class="ds-icon" style="--ds-icon: url(\'data:image/svg+xml,{quote(svg)}\')"></span>'


def load_css(path: Path) -> None:
    """Inject a stylesheet into the page."""
    st.html(f"<style>{path.read_text(encoding='utf-8')}</style>")


def sidebar(pages: list[tuple[object, str, str]], upcoming: list[tuple[str, str]], version: str) -> None:
    """Render the brand, page links and status card.

    pages: (st.Page, label, material icon name) for available pages.
    upcoming: (label, material icon name) for pages that are not built yet.
    """
    st.sidebar.html(
        f"""
        <div class="ds-brand"><div class="ds-logo">{icon("logo")}</div>
          <div class="ds-brand-text"><strong>DataSleuth</strong><span>Data Quality Expert</span></div></div>
        <div class="ds-nav-label">Workspace</div>
        """
    )
    for page, label, material_icon in pages:
        st.sidebar.page_link(page, label=label, icon=f":material/{material_icon}:")
    soon = "".join(
        f'<div class="ds-nav-item is-disabled"><span class="ds-msym">{material_icon}</span>'
        f"<span>{label}</span><em>Soon</em></div>"
        for label, material_icon in upcoming
    )
    st.sidebar.html(
        f"""
        <nav class="ds-nav">{soon}</nav>
        <div class="ds-status-card">
          <div class="ds-status-dot"></div>
          <div><strong>Profiling release</strong><span>v{version} &middot; quality detection next</span></div>
        </div>
        """
    )


def hero(example_rule: dict[str, str]) -> None:
    st.html(
        f"""
        <section class="ds-hero">
          <div class="ds-hero-copy">
            <span class="ds-eyebrow">Rule-based data quality expert system</span>
            <h1>Find, understand and fix <span>data quality issues</span> with confidence.</h1>
            <p>DataSleuth profiles your dataset, detects quality problems and explains every
               recommendation with transparent expert rules, so you know exactly why a fix is suggested.</p>
            <div class="ds-actions">
              <a class="ds-btn ds-btn-primary" href="upload" target="_self">{icon("upload")}Upload a dataset</a>
              <a class="ds-btn ds-btn-secondary" href="#ds-workflow">See how it works {icon("arrow")}</a>
            </div>
            <div class="ds-chips"><span>CSV</span><span>Excel (.xlsx, .xls)</span><span>Explainable rules</span></div>
          </div>
          <div class="ds-rule-card" aria-label="Example expert rule">
            <div class="ds-rule-head"><span class="ds-rule-dot"></span>Example expert rule</div>
            <div class="ds-rule-row"><b>IF</b><span>{example_rule["if"]}</span></div>
            <div class="ds-rule-row"><b>AND</b><span>{example_rule["and"]}</span></div>
            <div class="ds-rule-row ds-rule-then"><b>THEN</b><span>{example_rule["then"]}</span></div>
            <div class="ds-rule-foot">{icon("knowledge")}Every recommendation links back to its rule</div>
          </div>
        </section>
        """
    )


def section_header(eyebrow: str, title: str, subtitle: str, anchor: str = "") -> str:
    anchor_attr = f' id="{anchor}"' if anchor else ""
    return (
        f'<div class="ds-section-head"{anchor_attr}><span class="ds-eyebrow">{eyebrow}</span>'
        f"<h2>{title}</h2><p>{subtitle}</p></div>"
    )


def feature_grid(features: list[tuple[str, str, str]]) -> None:
    """features: (icon, title, description)."""
    cards = "".join(
        f'<article class="ds-card"><div class="ds-card-icon">{icon(name)}</div>'
        f"<h3>{title}</h3><p>{text}</p></article>"
        for name, title, text in features
    )
    st.html(
        section_header(
            "Capabilities",
            "Everything you need to trust your data",
            "A modular toolkit that combines data profiling with an explainable expert system.",
        )
        + f'<div class="ds-grid">{cards}</div>'
    )


def workflow(steps: list[tuple[str, str, str]]) -> None:
    """steps: (icon, title, description)."""
    items = "".join(
        f'<li class="ds-step"><div class="ds-step-num">{i}</div>'
        f'<div class="ds-step-icon">{icon(name)}</div><h4>{title}</h4><p>{text}</p></li>'
        for i, (name, title, text) in enumerate(steps, start=1)
    )
    st.html(
        section_header(
            "Workflow",
            "From raw file to clean, documented data",
            "Five guided steps take you from upload to an exportable quality report.",
            anchor="ds-workflow",
        )
        + f'<ol class="ds-steps">{items}</ol>'
    )


def upload_cta() -> None:
    st.html(
        f"""
        <section class="ds-upload">
          <div class="ds-upload-icon">{icon("upload")}</div>
          <h3>Ready to check your data?</h3>
          <p>Upload a CSV or Excel file to validate its structure and preview it.</p>
          <a class="ds-btn ds-btn-primary" href="upload" target="_self">{icon("upload")}Upload a dataset</a>
          <small>Supported formats: .csv, .xlsx, .xls</small>
        </section>
        """
    )


def page_header(eyebrow: str, title: str, subtitle: str) -> None:
    st.html(
        f'<div class="ds-page-head"><span class="ds-eyebrow">{eyebrow}</span>'
        f"<h1>{title}</h1><p>{subtitle}</p></div>"
    )


def stat_cards(items: list[tuple[str, str]]) -> None:
    """items: (label, value). Values are escaped because they can come from user files."""
    cards = "".join(
        f'<div class="ds-stat"><span>{escape(label)}</span><strong title="{escape(value)}">{escape(value)}</strong></div>'
        for label, value in items
    )
    st.html(f'<div class="ds-stats">{cards}</div>')


def notice(kind: str, title: str, messages: list[str] | None = None) -> None:
    """kind: 'success', 'warning' or 'error'."""
    icons = {"success": "clean", "warning": "alert", "error": "error"}
    items = "".join(f"<li>{escape(message)}</li>" for message in messages or [])
    st.html(
        f'<div class="ds-notice ds-notice-{kind}">{icon(icons[kind])}'
        f'<div><strong>{escape(title)}</strong>{f"<ul>{items}</ul>" if items else ""}</div></div>'
    )


def section_title(title: str, caption: str = "") -> None:
    st.html(f'<div class="ds-section-title"><h3>{escape(title)}</h3><p>{escape(caption)}</p></div>')


def footer(version: str) -> None:
    st.html(
        f'<footer class="ds-footer"><span>DataSleuth v{version}</span>'
        "<span>Built with Python, pandas and Streamlit</span></footer>"
    )


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def display_labels(columns: list[str]) -> list[str]:
    """Unique, readable column labels for display only (blank and duplicate headers break tables)."""
    labels, used = [], set()
    for position, name in enumerate(columns, start=1):
        base = str(name) if str(name).strip() else f"(no header, column {position})"
        label, copy = base, 1
        while label in used:
            copy += 1
            label = f"{base} ({copy})"
        used.add(label)
        labels.append(label)
    return labels


def type_label(series: pd.Series) -> str:
    if pd.api.types.is_bool_dtype(series):
        return "Boolean"
    if pd.api.types.is_integer_dtype(series):
        return "Integer"
    if pd.api.types.is_float_dtype(series):
        return "Decimal"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date/time"
    return "Text"
