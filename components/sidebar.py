"""Branded sidebar navigation and programmatic page routing."""

from __future__ import annotations

import streamlit as st

from components.icons import cyber_logo_svg
from components.markup import html_block
from config import (
    APP_SHORT_NAME,
    COURSE,
    FOUNDER_CREDIT,
    NAV_PAGES,
    PAGE_KEYS,
    SEMESTER,
    UNIVERSITY,
    VERSION,
)


def navigate_to(page_key: str) -> None:
    """Request navigation to a page and rerun the application."""

    if page_key not in PAGE_KEYS:
        return
    st.session_state["_pending_page"] = page_key
    st.rerun()


def _resolve_active_page() -> str:
    pending = st.session_state.pop("_pending_page", None)
    if pending in PAGE_KEYS:
        st.session_state["active_page"] = pending

    active = st.session_state.get("active_page", "dashboard")
    if active not in PAGE_KEYS:
        active = "dashboard"
    st.session_state["active_page"] = active
    return active


def _brand_markup() -> str:
    return f"""
    <div class="sidebar-brand">
      <div class="sidebar-logo">{cyber_logo_svg(46)}</div>
      <div class="sidebar-brand-copy">
        <span class="sidebar-brand-name">{APP_SHORT_NAME}</span>
        <span class="sidebar-brand-subtitle">Crop recommendation with SHAP</span>
      </div>
    </div>
    <div class="sidebar-project">
      <span>CEN4003 · Complex Engineering Problem</span>
      <strong>Intelligent Crop Recommendation System</strong>
    </div>
    """


def _operator_markup() -> str:
    return f"""
    <div class="sidebar-operator">
      <div class="operator-avatar">AW</div>
      <div class="operator-copy">
        <strong>ABDULLAH WAHEED</strong>
        <span class="operator-role">Founder / Lead Developer</span>
        <span class="operator-school">NUTECH · CEN4003 · {SEMESTER}</span>
      </div>
    </div>
    """


def _integration_markup() -> str:
    return """
    <div class="sidebar-section-label">Integration status</div>
    <div class="sidebar-integration">
      <div class="integration-row">
        <span class="integration-dot dot-done"></span>
        <span>ABDULLAH WAHEED (Founder / UI)</span>
        <span class="integration-state state-done">Complete</span>
      </div>
      <div class="integration-row">
        <span class="integration-dot dot-done"></span>
        <span>Hassan Nisar · Data</span>
        <span class="integration-state state-done">Integrated</span>
      </div>
      <div class="integration-row">
        <span class="integration-dot dot-done"></span>
        <span>M. Saifullah · Model</span>
        <span class="integration-state state-done">Integrated</span>
      </div>
      <div class="integration-row">
        <span class="integration-dot dot-done"></span>
        <span>Sarjeel Ahmed · SHAP</span>
        <span class="integration-state state-done">Integrated</span>
      </div>
    </div>
    <div class="sidebar-demo-status">
      <span class="status-dot"></span>
      <div><strong>Model live</strong><span>Random Forest · SHAP</span></div>
    </div>
    """


def _sidebar_footer_markup() -> str:
    return f"""
    <div class="sidebar-footer">
      <div class="sidebar-footer-university">{UNIVERSITY}</div>
      <div>{COURSE}</div>
      <div class="sidebar-footer-version">Version {VERSION}</div>
      <div class="sidebar-footer-founder">{FOUNDER_CREDIT}</div>
    </div>
    """


def render_sidebar() -> str:
    """Render the sidebar and return the active page key."""

    active_page = _resolve_active_page()

    with st.sidebar:
        html_block(_brand_markup())
        html_block('<div class="sidebar-section-label nav-label">Workspace</div>')

        for page in NAV_PAGES:
            clicked = st.button(
                page["label"],
                key=f"nav_{page['key']}",
                icon=page["icon"],
                help=page["description"],
                type="primary" if page["key"] == active_page else "secondary",
                width="stretch",
            )
            if clicked:
                navigate_to(page["key"])

        html_block('<div class="sidebar-divider"></div>')
        html_block(_operator_markup())
        html_block(_integration_markup())
        html_block(_sidebar_footer_markup())

    return active_page
