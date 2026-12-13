"""Generate the project's local SVG icon and illustration assets plus the favicon.

Run from the project root:  python scripts/generate_assets.py
The output files are committed with the project; this script exists so the visual
assets can be edited consistently later.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICON_DIR = ROOT / "assets" / "icons"
IMAGE_DIR = ROOT / "assets" / "images"

ICONS = {
    "dashboard": (
        '<rect x="3" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1.5"/>'
    ),
    "crop": (
        '<path d="M12 21v-9"/>'
        '<path d="M12 14C12 9.5 8.5 6.5 4 6.5c0 4.5 3.5 7.5 8 7.5Z"/>'
        '<path d="M12 17c0-4 3.5-7 8-7 0 4-3.5 7-8 7Z"/>'
        '<path d="M5 21h14"/>'
    ),
    "shap": (
        '<circle cx="5" cy="6" r="2"/>'
        '<circle cx="5" cy="18" r="2"/>'
        '<circle cx="12" cy="12" r="2"/>'
        '<circle cx="19" cy="6" r="2"/>'
        '<circle cx="19" cy="18" r="2"/>'
        '<path d="M7 6h3.2M13.8 11l3.4-4M13.8 13l3.4 4M7 18h3.2"/>'
    ),
    "insights": (
        '<path d="M4 20h16"/>'
        '<rect x="6" y="13" width="3" height="4" rx=".6"/>'
        '<rect x="11" y="9" width="3" height="8" rx=".6"/>'
        '<rect x="16" y="5" width="3" height="12" rx=".6"/>'
    ),
    "performance": (
        '<path d="M4 18a8 8 0 1 1 16 0"/>'
        '<path d="M12 18l4.2-5.2"/>'
        '<circle cx="12" cy="18" r="1.4"/>'
        '<path d="M6.2 13.2l1 .6M17.8 13.2l-1 .6M12 8v1.2"/>'
    ),
    "about": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M12 11v6"/>'
        '<circle cx="12" cy="7.5" r=".9" fill="currentColor" stroke="none"/>'
    ),
    "guide": (
        '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H11v16H6.5A2.5 2.5 0 0 0 4 21.5v-16Z"/>'
        '<path d="M20 5.5A2.5 2.5 0 0 0 17.5 3H13v16h4.5a2.5 2.5 0 0 1 2.5 2.5v-16Z"/>'
    ),
    "leaf": (
        '<path d="M20 4C12 4 5 8 5 15c0 2.8 2.2 5 5 5 7 0 10-8 10-16Z"/>'
        '<path d="M4 21c2.5-5 6-8.5 11-11"/>'
    ),
    "nitrogen": (
        '<path d="M12 3l7 4v10l-7 4-7-4V7l7-4Z"/>'
        '<path d="M9 16V8l6 8V8"/>'
    ),
    "phosphorus": (
        '<path d="M12 3l7 4v10l-7 4-7-4V7l7-4Z"/>'
        '<path d="M9.5 16V8h2.7a2.5 2.5 0 0 1 0 5H9.5"/>'
    ),
    "potassium": (
        '<path d="M12 3l7 4v10l-7 4-7-4V7l7-4Z"/>'
        '<path d="M10 8v8M15.5 8l-5 4 5 4"/>'
    ),
    "soil": (
        '<path d="M3 17c3-2 5-2 8 0s5 2 10 0"/>'
        '<path d="M3 21c3-2 5-2 8 0s5 2 10 0"/>'
        '<path d="M12 13V7"/>'
        '<path d="M12 9C12 5.5 9.5 3 6 3c0 3.5 2.5 6 6 6Z"/>'
        '<path d="M12 11c0-3 2-5 5-5 0 3-2 5-5 5Z"/>'
    ),
    "temperature": (
        '<path d="M10 14.5V5a2 2 0 1 1 4 0v9.5a4 4 0 1 1-4 0Z"/>'
        '<path d="M12 17V9"/>'
        '<path d="M17 7h2M17 10h1.5"/>'
    ),
    "humidity": (
        '<path d="M12 3s6 6.2 6 11a6 6 0 0 1-12 0c0-4.8 6-11 6-11Z"/>'
        '<path d="M9 14a3 3 0 0 0 3 3"/>'
    ),
    "rainfall": (
        '<path d="M6 15.5a4.5 4.5 0 0 1 .4-9 6 6 0 0 1 11.4 1.5A3.5 3.5 0 0 1 17.5 15H6Z"/>'
        '<path d="M8 18l-1 2M12 18l-1 2M16 18l-1 2"/>'
    ),
    "ph": (
        '<path d="M8 3h8M10 3v6l-4.5 8a2.5 2.5 0 0 0 2.2 4h8.6a2.5 2.5 0 0 0 2.2-4L14 9V3"/>'
        '<path d="M8.5 15h7M11 8h2M10.5 11h3"/>'
    ),
    "wheat": (
        '<path d="M12 21V8"/>'
        '<path d="M12 12c-3 0-5-2-5-5 3 0 5 2 5 5Z"/>'
        '<path d="M12 12c3 0 5-2 5-5-3 0-5 2-5 5Z"/>'
        '<path d="M12 17c-3 0-5-2-5-5 3 0 5 2 5 5Z"/>'
        '<path d="M12 17c3 0 5-2 5-5-3 0-5 2-5 5Z"/>'
        '<path d="M12 8c-2.5 0-4-1.5-4-4 2.5 0 4 1.5 4 4Z"/>'
        '<path d="M12 8c2.5 0 4-1.5 4-4-2.5 0-4 1.5-4 4Z"/>'
    ),
    "pulses": (
        '<ellipse cx="8" cy="10" rx="4" ry="5.5" transform="rotate(-30 8 10)"/>'
        '<ellipse cx="15" cy="9" rx="3.5" ry="5" transform="rotate(25 15 9)"/>'
        '<ellipse cx="12" cy="17" rx="3" ry="3.8" transform="rotate(-15 12 17)"/>'
    ),
    "fruits": (
        '<path d="M12 8c-4-3-8 0-8 5 0 5 3.5 8 6 8 1 0 1.5-.5 2-.5s1 .5 2 .5c2.5 0 6-3 6-8 0-5-4-8-8-5Z"/>'
        '<path d="M12 8c0-3 1.5-5 4-6"/>'
        '<path d="M14 5c2 0 3.5-1 4-3-2 0-3.5 1-4 3Z"/>'
    ),
    "plantation": (
        '<path d="M12 21v-9M12 21c-2 0-3.5-1-4-3M12 21c2 0 3.5-1 4-3"/>'
        '<path d="M12 12C8 12 5 9 5 5c4 0 7 3 7 7Z"/>'
        '<path d="M12 12c4 0 7-3 7-7-4 0-7 3-7 7Z"/>'
        '<path d="M12 9c0-3-1.5-5-4-6 0 3 1.5 5 4 6Z"/>'
        '<path d="M12 9c0-3 1.5-5 4-6 0 3-1.5 5-4 6Z"/>'
    ),
    "cashcrop": (
        '<circle cx="12" cy="7" r="3"/>'
        '<circle cx="8" cy="11" r="3"/>'
        '<circle cx="16" cy="11" r="3"/>'
        '<circle cx="12" cy="14" r="3"/>'
        '<path d="M12 17v4M9 19h6"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="7" ry="3"/>'
        '<path d="M5 5v7c0 1.7 3.1 3 7 3s7-1.3 7-3V5"/>'
        '<path d="M5 12v7c0 1.7 3.1 3 7 3s7-1.3 7-3v-7"/>'
    ),
    "brain": (
        '<path d="M9.5 4A3.5 3.5 0 0 0 6 7.5 3.5 3.5 0 0 0 4.5 14 4 4 0 0 0 9 19.5V21"/>'
        '<path d="M14.5 4A3.5 3.5 0 0 1 18 7.5 3.5 3.5 0 0 1 19.5 14 4 4 0 0 1 15 19.5V21"/>'
        '<path d="M9 8.5c1 .2 1.8.8 2.2 1.8M15 8.5c-1 .2-1.8.8-2.2 1.8M9 14c1-.2 1.8-.8 2.2-1.8M15 14c-1-.2-1.8-.8-2.2-1.8M12 4v16"/>'
    ),
    "target": (
        '<circle cx="12" cy="12" r="8"/>'
        '<circle cx="12" cy="12" r="4"/>'
        '<circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>'
    ),
    "layout": (
        '<rect x="3" y="4" width="18" height="16" rx="2"/>'
        '<path d="M3 9h18M8 9v11"/>'
    ),
    "check": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M8 12.5l2.5 2.5L16 9.5"/>'
    ),
    "warning": (
        '<path d="M12 3l9 16H3L12 3Z"/>'
        '<path d="M12 9v4"/>'
        '<circle cx="12" cy="16.2" r=".9" fill="currentColor" stroke="none"/>'
    ),
    "info": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M12 11v6"/>'
        '<circle cx="12" cy="7.5" r=".9" fill="currentColor" stroke="none"/>'
    ),
    "download": (
        '<path d="M12 3v12"/>'
        '<path d="M7.5 10.5L12 15l4.5-4.5"/>'
        '<path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>'
    ),
    "reset": (
        '<path d="M4 12a8 8 0 1 0 2.4-5.7"/>'
        '<path d="M4 4v5h5"/>'
    ),
    "users": (
        '<circle cx="9" cy="8" r="3"/>'
        '<path d="M3 20a6 6 0 0 1 12 0"/>'
        '<path d="M16 5.5a3 3 0 0 1 0 5.8M17 14a5 5 0 0 1 4 4.8"/>'
    ),
    "chart": (
        '<path d="M4 19V5M4 19h16"/>'
        '<path d="M7 15l3.5-4 3 2.5L20 7"/>'
        '<path d="M17 7h3v3"/>'
    ),
    "github": (
        '<path d="M9 19c-4 1.5-4-2.5-6-3M15 21v-3.5c0-1 .1-1.5-.5-2 2.8-.3 5.5-1.4 5.5-6a4.7 4.7 0 0 0-1.3-3.2 4.3 4.3 0 0 0-.1-3.2s-1-.3-3.4 1.3a11.7 11.7 0 0 0-6.2 0C6.6 2.8 5.6 3.1 5.6 3.1a4.3 4.3 0 0 0-.1 3.2A4.7 4.7 0 0 0 4.2 9.5c0 4.6 2.7 5.7 5.5 6-.5.5-.5 1-.5 2V21"/>'
    ),
    "shield": (
        '<path d="M12 3l8 3v6c0 5-3.4 7.7-8 9-4.6-1.3-8-4-8-9V6l8-3Z"/>'
        '<path d="M8.5 12l2.5 2.5 4.5-4.5"/>'
    ),
    "workflow": (
        '<rect x="3" y="3" width="6" height="6" rx="1.2"/>'
        '<rect x="15" y="15" width="6" height="6" rx="1.2"/>'
        '<rect x="15" y="3" width="6" height="6" rx="1.2"/>'
        '<path d="M9 6h6M18 9v6M9 6c4 0 6 2 6 6"/>'
    ),
    "arrow_right": ('<path d="M4 12h15"/><path d="M14 6l6 6-6 6"/>'),
    "search": (
        '<circle cx="10.5" cy="10.5" r="6.5"/>'
        '<path d="M15.5 15.5L21 21"/>'
    ),
    "calendar": (
        '<rect x="3" y="5" width="18" height="16" rx="2"/>'
        '<path d="M3 10h18M8 3v4M16 3v4"/>'
    ),
    "cpu": (
        '<rect x="6" y="6" width="12" height="12" rx="2"/>'
        '<rect x="9" y="9" width="6" height="6" rx="1"/>'
        '<path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>'
    ),
    "flask": (
        '<path d="M9 3h6M10 3v5l-5 9a2.5 2.5 0 0 0 2.2 4h9.6a2.5 2.5 0 0 0 2.2-4l-5-9V3"/>'
        '<path d="M7.5 15h9"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M3 12h18M12 3c3 3.5 3 14 0 18M12 3c-3 3.5-3 14 0 18"/>'
    ),
    "empty": (
        '<rect x="3" y="5" width="18" height="14" rx="3"/>'
        '<path d="M7 15l3-3 2.5 2 4.5-5"/>'
        '<circle cx="16.5" cy="8" r="1" fill="currentColor" stroke="none"/>'
    ),
}

ICON_TEMPLATE = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true">{body}</svg>'
)


def generate_icons() -> None:
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    for name, body in ICONS.items():
        (ICON_DIR / f"{name}.svg").write_text(
            ICON_TEMPLATE.format(body=body), encoding="utf-8"
        )


HERO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 540" role="img" aria-label="Illustration of a connected smart farm with soil and weather analytics">
  <defs>
    <linearGradient id="sky" x1="40" y1="20" x2="720" y2="520" gradientUnits="userSpaceOnUse">
      <stop stop-color="#ECFDF5"/>
      <stop offset=".55" stop-color="#DCFCE7"/>
      <stop offset="1" stop-color="#F8FAF7"/>
    </linearGradient>
    <linearGradient id="hillFar" x1="100" y1="300" x2="600" y2="480" gradientUnits="userSpaceOnUse">
      <stop stop-color="#86EFAC"/>
      <stop offset="1" stop-color="#4ADE80"/>
    </linearGradient>
    <linearGradient id="hillNear" x1="200" y1="340" x2="680" y2="530" gradientUnits="userSpaceOnUse">
      <stop stop-color="#22C55E"/>
      <stop offset="1" stop-color="#15803D"/>
    </linearGradient>
    <linearGradient id="soil" x1="300" y1="400" x2="420" y2="530" gradientUnits="userSpaceOnUse">
      <stop stop-color="#A16207"/>
      <stop offset="1" stop-color="#713F12"/>
    </linearGradient>
    <filter id="shadow" x="-20%" y="-20%" width="140%" height="160%">
      <feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#14532D" flood-opacity=".13"/>
    </filter>
    <filter id="softShadow" x="-20%" y="-20%" width="140%" height="160%">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#14532D" flood-opacity=".1"/>
    </filter>
  </defs>

  <rect x="10" y="10" width="740" height="520" rx="34" fill="url(#sky)"/>
  <circle cx="610" cy="112" r="57" fill="#FDE68A" opacity=".75"/>
  <circle cx="610" cy="112" r="38" fill="#EAB308" opacity=".55"/>
  <path d="M0 350C110 286 180 286 280 336C374 384 430 332 526 304C628 274 698 298 760 338V540H0V350Z" fill="url(#hillFar)" opacity=".9"/>
  <path d="M0 405C112 350 206 368 300 416C402 468 486 410 586 388C664 370 720 384 760 406V540H0V405Z" fill="url(#hillNear)"/>

  <g opacity=".33" stroke="#14532D" stroke-width="2" stroke-linecap="round">
    <path d="M92 438c60-22 114-20 170 4s118 24 184 0"/>
    <path d="M130 470c58-20 108-18 158 4s108 22 168 0"/>
    <path d="M188 502c48-16 90-14 132 4s86 18 136 0"/>
  </g>

  <g transform="translate(504 395)">
    <ellipse cx="58" cy="104" rx="80" ry="15" fill="#14532D" opacity=".15"/>
    <rect x="38" y="52" width="40" height="52" rx="7" fill="#14532D"/>
    <rect x="46" y="60" width="24" height="13" rx="3" fill="#DCFCE7" opacity=".85"/>
    <circle cx="58" cy="82" r="5" fill="#EAB308"/>
    <path d="M58 52V25" stroke="#14532D" stroke-width="4" stroke-linecap="round"/>
    <path d="M58 32c-10-2-16-10-16-20 10 0 16 8 16 20Z" fill="#16A34A"/>
    <path d="M58 32c10-2 16-10 16-20-10 0-16 8-16 20Z" fill="#22C55E"/>
    <path d="M78 66h22M78 75h14" stroke="#14532D" stroke-width="2.5" stroke-linecap="round" opacity=".55"/>
  </g>

  <g filter="url(#shadow)">
    <rect x="52" y="94" width="326" height="120" rx="20" fill="#FFFFFF"/>
    <rect x="72" y="115" width="42" height="42" rx="13" fill="#DCFCE7"/>
    <path d="M93 147V128M93 134c-7 0-11-4-11-10 7 0 11 4 11 10ZM93 137c6 0 10-4 10-9-6 0-10 4-10 9Z" fill="#16A34A"/>
    <text x="128" y="132" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12" font-weight="700" fill="#16A34A" letter-spacing="1.4">SMART FARMING</text>
    <text x="128" y="157" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="19" font-weight="700" fill="#14532D">Soil + climate, connected</text>
    <text x="128" y="179" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="12.5" fill="#64748B">Seven inputs become one explainable decision.</text>
    <rect x="72" y="188" width="92" height="6" rx="3" fill="#E5E7EB"/>
    <rect x="72" y="188" width="68" height="6" rx="3" fill="#16A34A"/>
  </g>

  <g filter="url(#softShadow)">
    <rect x="406" y="156" width="250" height="150" rx="20" fill="#FFFFFF"/>
    <text x="430" y="184" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11.5" font-weight="700" fill="#64748B" letter-spacing="1.2">SOIL NUTRIENTS</text>
    <circle cx="440" cy="212" r="15" fill="#FEF3C7"/>
    <path d="M440 222V209M440 214c-5 0-8-3-8-7 5 0 8 3 8 7Z" stroke="#CA8A04" stroke-width="1.8" fill="none" stroke-linecap="round"/>
    <rect x="466" y="204" width="156" height="7" rx="3.5" fill="#F1F5F9"/>
    <rect x="466" y="204" width="116" height="7" rx="3.5" fill="#EAB308"/>
    <text x="430" y="244" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="11" fill="#64748B">Nitrogen · Phosphorus · Potassium</text>
    <rect x="430" y="262" width="196" height="22" rx="11" fill="#F0FDF4"/>
    <circle cx="442" cy="273" r="4" fill="#16A34A"/>
    <text x="452" y="277" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10.5" font-weight="600" fill="#166534">Ready for your field conditions</text>
  </g>

  <g filter="url(#softShadow)">
    <rect x="478" y="326" width="174" height="92" rx="18" fill="#14532D"/>
    <text x="498" y="352" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10.5" font-weight="700" fill="#BBF7D0" letter-spacing="1.1">EXPLAINABLE AI</text>
    <text x="498" y="375" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700" fill="#FFFFFF">Every reason visible</text>
    <g stroke-linecap="round">
      <path d="M500 399h98" stroke="#166534" stroke-width="6"/>
      <path d="M500 399h68" stroke="#EAB308" stroke-width="6"/>
      <path d="M500 399h29" stroke="#22C55E" stroke-width="6"/>
    </g>
  </g>

  <g filter="url(#softShadow)" transform="translate(352 58)">
    <rect width="76" height="36" rx="18" fill="#FFFFFF"/>
    <circle cx="18" cy="18" r="6" fill="#DCFCE7"/>
    <path d="M18 21v-6M18 17c-2.5 0-4-1.5-4-4 2.5 0 4 1.5 4 4Z" fill="#16A34A"/>
    <text x="31" y="22" font-family="Inter,Segoe UI,Arial,sans-serif" font-size="10" font-weight="700" fill="#14532D">SHAP</text>
  </g>

  <g opacity=".7">
    <circle cx="80" cy="300" r="5" fill="#EAB308"/>
    <circle cx="112" cy="334" r="3.5" fill="#16A34A"/>
    <path d="M60 282l-8-8M70 272l-4-11M120 322l8-6" stroke="#16A34A" stroke-width="2" stroke-linecap="round"/>
  </g>
</svg>
"""

EMPTY_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 320" role="img" aria-label="Empty state illustration for crop recommendation results">
  <defs>
    <linearGradient id="emptyBg" x1="40" y1="20" x2="520" y2="300" gradientUnits="userSpaceOnUse">
      <stop stop-color="#F0FDF4"/>
      <stop offset="1" stop-color="#F8FAF7"/>
    </linearGradient>
    <filter id="emptyShadow" x="-20%" y="-20%" width="140%" height="160%">
      <feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#14532D" flood-opacity=".1"/>
    </filter>
  </defs>
  <rect x="10" y="10" width="540" height="300" rx="28" fill="url(#emptyBg)"/>
  <path d="M80 236c56-34 100-34 148-2s92 30 148 0 88-30 140-4" stroke="#BBF7D0" stroke-width="3" fill="none" stroke-linecap="round"/>
  <path d="M126 247c48-28 86-26 126 0s78 24 124 0 58-22 92-6" stroke="#86EFAC" stroke-width="2" fill="none" stroke-linecap="round" opacity=".7"/>
  <g filter="url(#emptyShadow)">
    <rect x="154" y="74" width="252" height="152" rx="20" fill="#FFFFFF"/>
    <rect x="178" y="98" width="76" height="8" rx="4" fill="#DCFCE7"/>
    <rect x="178" y="116" width="128" height="6" rx="3" fill="#F1F5F9"/>
    <rect x="178" y="146" width="52" height="44" rx="8" fill="#F0FDF4"/>
    <path d="M190 180l10-12 8 7 10-14" stroke="#16A34A" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="242" y="146" width="52" height="44" rx="8" fill="#FEF3C7"/>
    <rect x="254" y="176" width="6" height="8" rx="1.5" fill="#CA8A04"/>
    <rect x="264" y="168" width="6" height="16" rx="1.5" fill="#CA8A04"/>
    <rect x="274" y="160" width="6" height="24" rx="1.5" fill="#CA8A04"/>
    <rect x="306" y="146" width="76" height="44" rx="8" fill="#ECFDF5"/>
    <circle cx="326" cy="164" r="6" fill="#16A34A"/>
    <path d="M340 160h24M340 170h18M340 180h20" stroke="#86EFAC" stroke-width="3" stroke-linecap="round"/>
  </g>
  <g filter="url(#emptyShadow)" transform="translate(360 190)">
    <circle cx="42" cy="42" r="40" fill="#14532D"/>
    <circle cx="42" cy="42" r="30" fill="none" stroke="#BBF7D0" stroke-width="2" opacity=".55"/>
    <path d="M42 50V34M42 40c-7 0-11-4-11-10 7 0 11 4 11 10Z" fill="#86EFAC"/>
    <circle cx="42" cy="24" r="3" fill="#EAB308"/>
  </g>
  <path d="M112 86l7 14 14 4-12 8 2 15-11-11-14 6 4-15-10-10 15-1 5-10Z" fill="#EAB308" opacity=".35"/>
  <circle cx="446" cy="92" r="7" fill="#86EFAC" opacity=".8"/>
  <circle cx="478" cy="122" r="4" fill="#EAB308" opacity=".7"/>
  <circle cx="96" cy="170" r="4" fill="#16A34A" opacity=".45"/>
</svg>
"""


def generate_images() -> None:
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    (IMAGE_DIR / "hero-agriculture.svg").write_text(HERO_SVG, encoding="utf-8")
    (IMAGE_DIR / "empty-state.svg").write_text(EMPTY_SVG, encoding="utf-8")


def generate_favicon() -> None:
    """Render a small PNG favicon so the browser tab needs no emoji."""

    from PIL import Image, ImageDraw

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle(
        (2, 2, 61, 61), radius=16, fill="#14532D", outline="#22C55E", width=2
    )
    draw.line((32, 48, 32, 24), fill="#DCFCE7", width=3)
    draw.ellipse((14, 25, 32, 38), fill="#22C55E")
    draw.ellipse((32, 29, 48, 41), fill="#4ADE80")
    draw.ellipse((42, 14, 50, 22), fill="#EAB308")
    image.save(IMAGE_DIR / "favicon.png")


if __name__ == "__main__":
    generate_icons()
    generate_images()
    generate_favicon()
    print(f"Generated {len(ICONS)} icons, 2 illustrations and 1 favicon.")
