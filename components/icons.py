"""Inline SVG helpers for locally generated, offline-friendly icons."""

from __future__ import annotations

from functools import lru_cache
from html import escape
from pathlib import Path

from config import ICONS_DIR, IMAGES_DIR


@lru_cache(maxsize=128)
def _read_svg(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


@lru_cache(maxsize=128)
def icon_svg(name: str, size: int = 20, class_name: str = "") -> str:
    """Return an inline SVG icon with the requested size and CSS class."""

    path = ICONS_DIR / f"{name}.svg"
    if not path.exists():
        return ""
    svg = _read_svg(str(path))
    classes = f'class="{escape(class_name)}"' if class_name else ""
    return svg.replace(
        "<svg ",
        f'<svg width="{size}" height="{size}" {classes} ',
        1,
    )


def brand_logo_svg(size: int = 44, class_name: str = "") -> str:
    """Return the inline CropSense AI brand mark.

    The mark combines a protective shield, a sprouting leaf and circuit/data
    nodes in the project palette. It is rendered inline (no external request)
    and uses solid fills so repeated instances cannot clash over gradient ids.
    """

    classes = f' class="{escape(class_name)}"' if class_name else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" \
viewBox="0 0 64 64" role="img" aria-label="CropSense AI logo"{classes}>
  <path d="M32 3.5 9 11.6v21.9c0 13.1 9.5 21.3 23 25.5 13.5-4.2 23-12.4 23-25.5V11.6L32 3.5Z" fill="#14532D"/>
  <path d="M32 8.2 13 15v18.1c0 10.9 7.9 17.9 19 21.3 11.1-3.4 19-10.4 19-21.3V15L32 8.2Z" fill="none" stroke="#4ADE80" stroke-opacity=".5" stroke-width="1.2"/>
  <path d="M20 23h6M44 23h-6M20 43h6M44 43h-6M20 23v4M44 23v4M20 43v-4M44 43v-4" fill="none" stroke="#86EFAC" stroke-opacity=".75" stroke-width="1.5" stroke-linecap="round"/>
  <circle cx="18.5" cy="23" r="2.4" fill="#EAB308"/>
  <circle cx="45.5" cy="23" r="2.4" fill="#EAB308"/>
  <circle cx="18.5" cy="43" r="2.2" fill="#DCFCE7"/>
  <circle cx="45.5" cy="43" r="2.2" fill="#DCFCE7"/>
  <path d="M32 49V28" fill="none" stroke="#F8FAF7" stroke-width="2.8" stroke-linecap="round"/>
  <path d="M32 36.5C32 28.5 25.6 22.5 16.5 22.5 16.5 30.5 22.9 36.5 32 36.5Z" fill="#DCFCE7"/>
  <path d="M32 41C32 34.6 37.2 30 44.5 30 44.5 36.4 39.3 41 32 41Z" fill="#F8FAF7"/>
  <circle cx="45.5" cy="30" r="1.7" fill="#14532D" fill-opacity=".5"/>
</svg>"""


def cyber_logo_svg(size: int = 44, class_name: str = "") -> str:
    """Return the dark cyber-agriculture CropSense AI mark.

    A neon circuit badge with a sprouting leaf, drawn with solid fills so the
    mark can be repeated without gradient-id collisions.
    """

    classes = f' class="{escape(class_name)}"' if class_name else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" \
viewBox="0 0 64 64" role="img" aria-label="CropSense AI cyber logo"{classes}>
  <rect x="4.5" y="4.5" width="55" height="55" rx="17" fill="#07130C" stroke="#22C55E" stroke-opacity=".55" stroke-width="1.5"/>
  <rect x="9" y="9" width="46" height="46" rx="13" fill="none" stroke="#4ADE80" stroke-opacity=".16" stroke-width="1"/>
  <path d="M16 20h9M39 20h9M16 44h9M39 44h9M20 16v7M44 16v7M20 41v7M44 41v7" fill="none" stroke="#22C55E" stroke-opacity=".62" stroke-width="1.5" stroke-linecap="round"/>
  <circle cx="16" cy="20" r="2.1" fill="#EAB308"/>
  <circle cx="48" cy="20" r="2.1" fill="#EAB308"/>
  <circle cx="16" cy="44" r="1.8" fill="#4ADE80"/>
  <circle cx="48" cy="44" r="1.8" fill="#4ADE80"/>
  <path d="M32 47V27" fill="none" stroke="#DCFCE7" stroke-width="2.4" stroke-linecap="round"/>
  <path d="M32 35.5C32 28.5 26.4 23.2 18.4 23.2c0 7 5.6 12.3 13.6 12.3Z" fill="#22C55E"/>
  <path d="M32 40C32 34.3 36.6 30.2 43 30.2c0 5.7-4.6 9.8-11 9.8Z" fill="#4ADE80"/>
  <path d="M32 35.5c0-6 4.6-10.4 11.2-10.4" fill="none" stroke="#86EFAC" stroke-opacity=".65" stroke-width="1.1"/>
  <circle cx="43" cy="30.2" r="1.5" fill="#07130C"/>
  <circle cx="32" cy="47" r="2" fill="#EAB308"/>
</svg>"""


@lru_cache(maxsize=8)
def image_data_uri(filename: str) -> str:
    """Return a data URI for an image under assets/images (useful inside HTML)."""

    import base64

    path = IMAGES_DIR / filename
    suffix = path.suffix.lower()
    mime = "image/svg+xml" if suffix == ".svg" else "image/png"
    payload = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{payload}"
