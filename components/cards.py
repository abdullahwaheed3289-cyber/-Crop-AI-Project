"""Reusable presentation cards, banners, workflow and empty states."""

from __future__ import annotations

from html import escape
from typing import Iterable, Sequence

import streamlit as st

from components.icons import icon_svg, image_data_uri
from components.markup import html_block


def _safe(value: object) -> str:
    return escape(str(value))


def info_card(
    icon: str,
    title: str,
    description: str,
    value: str | None = None,
    accent: str = "emerald",
    footnote: str | None = None,
) -> None:
    """Render one polished information card."""

    value_html = f'<div class="info-card-value">{_safe(value)}</div>' if value else ""
    footnote_html = f'<div class="info-card-footnote">{_safe(footnote)}</div>' if footnote else ""
    html_block(
        f"""
        <div class="info-card info-card-{escape(accent)}">
          <div class="info-card-icon">{icon_svg(icon, 22)}</div>
          {value_html}
          <h3 class="info-card-title">{_safe(title)}</h3>
          <p class="info-card-description">{_safe(description)}</p>
          {footnote_html}
        </div>
        """
    )


def stat_card(
    icon: str,
    label: str,
    value: str,
    unit: str = "",
    description: str = "",
    accent: str = "emerald",
) -> None:
    unit_html = f'<span class="stat-unit">{_safe(unit)}</span>' if unit else ""
    description_html = (
        f'<p class="stat-description">{_safe(description)}</p>' if description else ""
    )
    html_block(
        f"""
        <div class="stat-card stat-{escape(accent)}">
          <div class="stat-top">
            <span class="stat-icon">{icon_svg(icon, 18)}</span>
            <span class="stat-label">{_safe(label)}</span>
          </div>
          <div class="stat-value">{_safe(value)}{unit_html}</div>
          {description_html}
        </div>
        """
    )


def callout(
    text: str,
    title: str | None = None,
    kind: str = "info",
    icon: str | None = None,
) -> None:
    """Standard amber/blue/green information panel."""

    icon_name = icon or {"demo": "warning", "info": "info", "success": "check"}.get(kind, "info")
    title_html = f"<strong>{_safe(title)}</strong>" if title else ""
    html_block(
        f"""
        <div class="callout callout-{escape(kind)}">
          <span class="callout-icon">{icon_svg(icon_name, 19)}</span>
          <div class="callout-copy">{title_html}<span>{_safe(text)}</span></div>
        </div>
        """
    )


def status_pill(text: str, kind: str = "info") -> str:
    """Return an inline status pill (for use inside generated HTML)."""

    return f'<span class="status-pill status-{escape(kind)}">{_safe(text)}</span>'


def workflow_steps(steps: Sequence[dict]) -> None:
    """Render the six-step workflow visualisation."""

    cards = []
    for index, step in enumerate(steps, start=1):
        icon = icon_svg(step.get("icon", "workflow"), 22)
        cards.append(
            f"""
            <div class="workflow-step">
              <div class="workflow-step-top">
                <span class="workflow-number">{index:02d}</span>
                <span class="workflow-icon">{icon}</span>
              </div>
              <h3>{_safe(step['title'])}</h3>
              <p>{_safe(step['description'])}</p>
            </div>
            """
        )
    html_block(f'<div class="workflow-grid">{"".join(cards)}</div>')


def team_card(member: dict) -> None:
    """Render one team-member card."""

    accent = member.get("accent", "emerald")
    highlight = member.get("highlight", False)
    highlight_class = " team-card-highlighted" if highlight else ""
    badge_text = member.get("badge") or ("Current role" if highlight else "")
    badge = f'<span class="team-current">{_safe(badge_text)}</span>' if badge_text else ""
    responsibilities = "".join(
        f"<li>{_safe(item)}</li>" for item in member.get("responsibilities", [])
    )
    name = str(member.get("name", ""))
    if name.lower().startswith("member "):
        initials = f"M{name.split()[-1]}" if name.split() else "M"
    else:
        initials = "".join(part[0] for part in name.split()[:2]).upper() or "M"
    html_block(
        f"""
        <div class="team-card team-{escape(accent)}{highlight_class}">
          <div class="team-top">
            <div class="team-avatar">{_safe(initials)}</div>
            <div class="team-identity">
              <div class="team-member-number">{_safe(member.get('member', ''))}</div>
              <h3>{_safe(member.get('name', ''))}</h3>
              <div class="team-role">{_safe(member.get('role', ''))}</div>
            </div>
            {badge}
          </div>
          <div class="team-module">{_safe(member.get('module', ''))}</div>
          <ul class="team-list">{responsibilities}</ul>
        </div>
        """
    )


def module_card(module: dict) -> None:
    html_block(
        f"""
        <div class="module-card">
          <div class="module-top">
            <span class="module-icon">{icon_svg(module.get('icon', 'workflow'), 22)}</span>
            <span class="module-code">{_safe(module.get('code', ''))}</span>
          </div>
          <h3>{_safe(module.get('name', ''))}</h3>
          <p>{_safe(module.get('description', ''))}</p>
          <span class="module-owner">Owned by {_safe(module.get('owner', ''))}</span>
        </div>
        """
    )


def empty_state(
    title: str,
    description: str,
    note: str | None = None,
    illustration: bool = False,
    icon: str = "empty",
) -> None:
    """Render a friendly empty state for missing results."""

    if illustration:
        visual = (
            f'<img class="empty-illustration" src="{image_data_uri("empty-state.svg")}" '
            'alt="Illustration of an agricultural analytics dashboard" />'
        )
    else:
        visual = f'<div class="empty-icon">{icon_svg(icon, 28)}</div>'
    note_html = f'<div class="empty-note">{_safe(note)}</div>' if note else ""
    html_block(
        f"""
        <div class="empty-state">
          {visual}
          <h3>{_safe(title)}</h3>
          <p>{_safe(description)}</p>
          {note_html}
        </div>
        """
    )


def feature_progress_rows(rows: Iterable[dict]) -> None:
    """Render soil nutrient progress rows used on the dashboard."""

    html_rows = []
    for row in rows:
        percent = max(2.0, min(100.0, float(row["percent"])))
        html_rows.append(
            f"""
            <div class="progress-row">
              <div class="progress-meta">
                <span>{_safe(row['label'])}</span>
                <strong>{_safe(row['value'])}</strong>
              </div>
              <div class="progress-track"><span style="width:{percent:.1f}%"></span></div>
            </div>
            """
        )
    html_block(f'<div class="progress-list">{"".join(html_rows)}</div>')
