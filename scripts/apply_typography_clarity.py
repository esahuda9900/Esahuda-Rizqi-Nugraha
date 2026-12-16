#!/usr/bin/env python3
"""Global Crisp Typography & Windows ClearType Clarity Patch.

Fixes blurry, cramped, and faux-bold text across the entire SDLG Warranty Portal
(app.html and index.html):
1. Loads Inter (400..800) + JetBrains Mono (400..700) for razor-sharp UI & tabular numbers.
2. Resets inherited negative body letter-spacing (-0.011em) that crushed spaces on Windows.
3. Restores native subpixel ClearType rendering (text-rendering: auto, font-smoothing: auto)
   and disables faux-bold synthesis (font-synthesis-weight: none).
4. Raises tiny 10px-11px table/form/subtitle text to comfortable, high-contrast sizes.
"""
from pathlib import Path
import sys

OLD_FONT_LINK = (
    "https://fonts.googleapis.com/css2?"
    "family=Plus+Jakarta+Sans:wght@400;500;600;700;800&"
    "family=JetBrains+Mono:wght@500;600&display=swap"
)
NEW_FONT_LINK = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700;800&"
    "family=JetBrains+Mono:wght@400;500;600;700&display=swap"
)

CRISP_TYPOGRAPHY_CSS = """<style id="sdlg-crisp-typography-v1">
:root {
  --sdlg-font-sans: "Inter", "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Arial, sans-serif !important;
  --sdlg-font-mono: "JetBrains Mono", "Cascadia Mono", Consolas, ui-monospace, SFMono-Regular, Menlo, monospace !important;
}

html,
body {
  font-family: var(--sdlg-font-sans) !important;
  font-size: 14px !important;
  line-height: 1.55 !important;
  letter-spacing: 0 !important;
  word-spacing: normal !important;
  text-rendering: auto !important;
  -webkit-font-smoothing: auto !important;
  -moz-osx-font-smoothing: auto !important;
  font-optical-sizing: auto !important;
  font-synthesis-weight: none !important;
  color: #0f172a !important;
}

/* Remove cramped negative tracking on headings, cards, and metrics */
h1, .page-title {
  font-family: var(--sdlg-font-sans) !important;
  letter-spacing: -0.015em !important;
  font-weight: 700 !important;
  line-height: 1.25 !important;
}
h2, h3, .section-title, .card-title, .brand-title {
  font-family: var(--sdlg-font-sans) !important;
  letter-spacing: -0.005em !important;
  font-weight: 700 !important;
  line-height: 1.35 !important;
}
.metric-value, .claims-kpi-value, .master-kpi-val {
  letter-spacing: -0.01em !important;
  font-weight: 700 !important;
  font-variant-numeric: tabular-nums !important;
}
.eyebrow {
  font-size: 11px !important;
  font-weight: 700 !important;
  letter-spacing: 0.06em !important;
  line-height: 1.4 !important;
}
.page-sub, .page-subtitle, .section-sub, .card-subtitle {
  font-size: 13px !important;
  line-height: 1.55 !important;
  letter-spacing: 0 !important;
  color: #475569 !important;
}

/* Crisp controls, buttons, inputs, selects, textareas */
button,
input,
select,
textarea,
label {
  font-family: var(--sdlg-font-sans) !important;
  letter-spacing: 0 !important;
  word-spacing: normal !important;
}
input[type="text"],
input[type="email"],
input[type="password"],
input[type="number"],
input[type="date"],
input[type="search"],
select,
textarea {
  font-size: 13.5px !important;
  line-height: 1.45 !important;
  color: #0f172a !important;
}
label {
  color: #1e293b !important;
}
button {
  font-weight: 600 !important;
}

/* Crisp readable tables across all pages */
table {
  font-family: var(--sdlg-font-sans) !important;
  letter-spacing: 0 !important;
  word-spacing: normal !important;
}
thead th,
table th {
  font-size: 11.5px !important;
  font-weight: 700 !important;
  letter-spacing: 0.03em !important;
  line-height: 1.4 !important;
  color: #334155 !important;
}
tbody td,
tfoot td,
table td {
  font-size: 13px !important;
  line-height: 1.5 !important;
  letter-spacing: 0 !important;
  color: #0f172a !important;
}

/* Crisp monospace (no faux-bold smudging, clean tabular numbers) */
.mono,
code,
pre,
[style*="monospace"],
.sdlg-claim-id,
.sdlg-claim-wo,
.sdlg-part-price-input,
.sdlg-parts-currency-pill {
  font-family: var(--sdlg-font-mono) !important;
  letter-spacing: 0 !important;
  word-spacing: normal !important;
  font-variant-numeric: tabular-nums !important;
  font-synthesis-weight: none !important;
}
[style*="monospace"] {
  font-weight: 600 !important;
}

/* SDLG Input Helper & Replacement Record Details readability */
[data-sdlg-input-helper] {
  letter-spacing: 0 !important;
  word-spacing: normal !important;
}
[data-sdlg-input-helper] label {
  font-size: 11.5px !important;
  font-weight: 700 !important;
  letter-spacing: 0.03em !important;
}
.sdlg-part-price-input {
  width: 132px !important;
  font-size: 13px !important;
  font-weight: 600 !important;
  padding: 7px 10px !important;
}
.sdlg-part-price-ref-btn {
  font-size: 11px !important;
  padding: 3px 8px !important;
  color: #334155 !important;
}
.sdlg-parts-save-btn,
.sdlg-parts-reset-btn {
  font-size: 12.5px !important;
  font-weight: 700 !important;
}
.sdlg-parts-currency-pill,
.sdlg-parts-status-pill {
  font-size: 11px !important;
  font-weight: 700 !important;
}

/* Badges, pills, and navigation tabs */
.badge,
.status-badge,
.sdlg-claim-wo,
.sdlg-claim-branch {
  letter-spacing: 0 !important;
  font-size: 11.5px !important;
  font-weight: 600 !important;
}
.topbar,
.topbar button,
.topbar span {
  letter-spacing: 0 !important;
}
</style>
"""

for arg in sys.argv[1:]:
    target = Path(arg)
    if not target.exists():
        print(f"Skip missing target: {target}")
        continue
    html = target.read_text(encoding="utf-8")
    changes = 0
    if OLD_FONT_LINK in html:
        html = html.replace(OLD_FONT_LINK, NEW_FONT_LINK)
        changes += 1
    if 'id="sdlg-crisp-typography-v1"' not in html and "</head>" in html:
        html = html.replace("</head>", CRISP_TYPOGRAPHY_CSS + "</head>", 1)
        changes += 1
    target.write_text(html, encoding="utf-8")
    print(f"Crisp typography applied to {target}: {changes} update(s)")
