#!/usr/bin/env python3
"""Full-stack frontend hardening for _site/app.html:
1. Align optimistic-lock conflict detection in all save handlers with PT409 / HTTP 409
   (matching the PostgREST non-retrying conflict migration).
2. Safely strip CSS comments & redundant whitespace inside <style> blocks to slim HTML transfer.
"""
from pathlib import Path
import re
import sys

CONFLICT_OLD = 'const msg = e?.code === "40001"'
CONFLICT_NEW = 'const msg = (e?.code === "40001" || e?.code === "PT409" || e?.status === 409)'

CONFLICT2_OLD = 'const conflict = e?.code === "40001" || e?.status === 409;'
CONFLICT2_NEW = 'const conflict = e?.code === "40001" || e?.code === "PT409" || e?.status === 409;'


def minify_style_block(match: re.Match) -> str:
    open_tag, css, close_tag = match.group(1), match.group(2), match.group(3)
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>+~])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return f"{open_tag}{css.strip()}{close_tag}"


def apply_to_file(path: Path) -> None:
    text = path.read_text(encoding="utf-8", errors="replace")
    before_bytes = len(text.encode("utf-8"))
    updates = 0

    if CONFLICT_OLD in text:
        text = text.replace(CONFLICT_OLD, CONFLICT_NEW)
        updates += 1
    if CONFLICT2_OLD in text:
        text = text.replace(CONFLICT2_OLD, CONFLICT2_NEW)
        updates += 1

    new_text = re.sub(r"(<style\b[^>]*>)([\s\S]*?)(</style>)", minify_style_block, text)
    if new_text != text:
        text = new_text
        updates += 1

    after_bytes = len(text.encode("utf-8"))
    saved_kb = (before_bytes - after_bytes) / 1024
    path.write_text(text, encoding="utf-8")
    print(f"Full-stack perf hardening applied to {path}: {updates} update(s), saved {saved_kb:.1f} KB CSS")


def main() -> None:
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            apply_to_file(p)


if __name__ == "__main__":
    main()
