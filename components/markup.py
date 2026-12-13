"""Render trusted HTML blocks while preserving inline SVG.

Streamlit's ``st.html`` sanitizer removes inline ``<svg>`` elements in the
installed version, which made icon badges render as empty containers.
``st.markdown(..., unsafe_allow_html=True)`` keeps the same trusted markup,
including inline SVG, and preserves the existing CSS/currentColor styling.
"""

from __future__ import annotations

import streamlit as st


def _compact_markup(markup: str) -> str:
    """Remove blank lines that would end an HTML block in Markdown."""

    lines = [line.rstrip() for line in markup.strip().splitlines()]
    return "\n".join(line for line in lines if line.strip())


def html_block(markup: str) -> None:
    """Render a trusted HTML block (including inline SVG)."""

    st.markdown(_compact_markup(markup), unsafe_allow_html=True)
