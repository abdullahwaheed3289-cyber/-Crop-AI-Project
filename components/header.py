"""Reusable page headers and section headings."""

from __future__ import annotations

from html import escape

import streamlit as st

from components.icons import cyber_logo_svg, icon_svg
from components.markup import html_block


def render_page_header(
    title: str,
    subtitle: str,
    eyebrow: str | None = None,
    badge: str | None = None,
    badge_kind: str = "info",
) -> None:
    """Render the consistent page header used across the application."""

    eyebrow_html = f'<div class="page-eyebrow">{escape(eyebrow)}</div>' if eyebrow else ""
    badge_html = (
        f'<span class="status-pill status-{escape(badge_kind)}">{escape(badge)}</span>'
        if badge
        else ""
    )
    html_block(
        f"""
        <header class="page-header">
          <div class="page-header-brand">{cyber_logo_svg(52)}</div>
          <div class="page-header-copy">
            {eyebrow_html}
            <h1 class="page-title">{escape(title)}</h1>
            <p class="page-subtitle">{escape(subtitle)}</p>
          </div>
          {badge_html}
        </header>
        """
    )


def section_heading(title: str, subtitle: str | None = None, icon: str | None = None) -> None:
    """Render a compact section heading with an optional local icon."""

    icon_html = f'<span class="section-icon">{icon_svg(icon, 18)}</span>' if icon else ""
    subtitle_html = f'<p class="section-subtitle">{escape(subtitle)}</p>' if subtitle else ""
    html_block(
        f"""
        <div class="section-heading">
          <div class="section-title-row">
            {icon_html}
            <h2 class="section-title">{escape(title)}</h2>
          </div>
          {subtitle_html}
        </div>
        """
    )



