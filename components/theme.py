"""Global theme injection and footer."""

from __future__ import annotations

from functools import lru_cache

import streamlit as st

from config import (
    APP_NAME,
    BUILD_STAGE,
    COURSE,
    FOUNDER_CREDIT,
    SEMESTER,
    STYLES_PATH,
    UNIVERSITY,
    VERSION,
)
from components.icons import brand_logo_svg
from components.markup import html_block


@lru_cache(maxsize=1)
def _stylesheet() -> str:
    return STYLES_PATH.read_text(encoding="utf-8")


def inject_css() -> None:
    """Inject the project stylesheet once per rerun."""

    st.markdown(f"<style>{_stylesheet()}</style>", unsafe_allow_html=True)


def render_footer() -> None:
    """Render the consistent project footer at the bottom of every page."""

    html_block(
        f"""
        <footer class="app-footer">
          <div class="app-footer-main">
            <span class="footer-logo">{brand_logo_svg(32)}</span>
            <div>
              <strong>{APP_NAME}</strong>
              <span>{UNIVERSITY} · {COURSE}</span>
            </div>
          </div>
          <div class="app-footer-meta">
            <span class="footer-chip">{BUILD_STAGE}</span>
            <span>Version {VERSION}</span>
            <span>{SEMESTER}</span>
          </div>
          <div class="footer-founder">{FOUNDER_CREDIT}</div>
        </footer>
        """
    )
