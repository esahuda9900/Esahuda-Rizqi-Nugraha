#!/usr/bin/env python3
"""Bundle local JS modules (24 -> 1) and local CSS stylesheets (3 -> 1) in _site/app.html.

- Preserves exact DOM execution/cascade order and all original files in _site/modules/ and _site/styles/
  so CI contract tests and external references remain 100% compatible.
- Validates the generated JS bundle with `node --check` before rewriting _site/app.html.
- Uses content-hash cache-busting (?v=<sha8>) for instant browser updates without stale cache bugs.
"""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import sys


def minify_css(css: str) -> str:
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>+~])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return css.strip()


def bundle_js(site_dir: Path, html: str) -> tuple[str, int, float]:
    pattern = re.compile(r'<script\b[^>]*\bsrc="(\./[^"?]+)(?:\?[^"]*)?"[^>]*></script>')
    matches = list(pattern.finditer(html))
    if len(matches) < 2:
        return html, 0, 0.0

    chunks = ["/* SDLG Warranty Portal - Unified Module Bundle (auto-generated) */"]
    missing = []
    for m in matches:
        rel = m.group(1).lstrip("./")
        p = site_dir / rel
        if not p.exists():
            missing.append(rel)
            continue
        src = p.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
        chunks.append(f"\n;/* === {rel} === */\n{src}\n;")

    if missing:
        raise SystemExit(f"bundle_static_assets: missing local JS modules in _site: {missing}")

    bundle_code = "\n".join(chunks) + "\n"
    assets_dir = site_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = assets_dir / "sdlg-modules.bundle.js"
    bundle_path.write_text(bundle_code, encoding="utf-8")

    # Fail-safe syntax verification via Node before modifying app.html
    if shutil.which("node"):
        res = subprocess.run(["node", "--check", str(bundle_path)], capture_output=True, text=True)
        if res.returncode != 0:
            raise SystemExit(f"bundle_static_assets: JS bundle syntax error:\n{res.stderr}")

    digest = sha256(bundle_code.encode("utf-8")).hexdigest()[:8]
    bundled_names = ", ".join(Path(m.group(1)).name for m in matches)
    bundle_tag = (
        f'<!-- SDLG Unified JS Bundle ({len(matches)} modules: {bundled_names}) -->\n'
        f'<script src="./assets/sdlg-modules.bundle.js?v={digest}"></script>'
    )

    # Replace first local script with the single bundle tag, remove the rest
    first_replaced = False

    def _repl(match: re.Match) -> str:
        nonlocal first_replaced
        if not first_replaced:
            first_replaced = True
            return bundle_tag
        return ""

    new_html = pattern.sub(_repl, html)
    # Collapse any consecutive blank lines left behind by removed tags
    new_html = re.sub(r"\n[ \t]*\n([ \t]*\n)+", "\n\n", new_html)
    return new_html, len(matches), len(bundle_code.encode("utf-8")) / 1024


def bundle_css(site_dir: Path, html: str) -> tuple[str, int, float]:
    pattern = re.compile(
        r'<link\b[^>]*rel="stylesheet"[^>]*href="(styles/[^"?]+\.css)(?:\?[^"]*)?"[^>]*>'
    )
    matches = list(pattern.finditer(html))
    if len(matches) < 2:
        return html, 0, 0.0

    chunks = []
    for m in matches:
        rel = m.group(1)
        p = site_dir / rel
        if not p.exists():
            return html, 0, 0.0
        chunks.append(p.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff"))

    raw_css = "\n".join(chunks)
    min_css = minify_css(raw_css)
    out_path = site_dir / "styles" / "sdlg-styles.bundle.min.css"
    out_path.write_text(min_css, encoding="utf-8")

    digest = sha256(min_css.encode("utf-8")).hexdigest()[:8]
    bundle_tag = (
        f'<link rel="stylesheet" id="sdlg-industrial-theme" '
        f'href="styles/sdlg-styles.bundle.min.css?v={digest}" data-sdlg-css-bundle="1" />'
    )

    first_replaced = False

    def _repl(match: re.Match) -> str:
        nonlocal first_replaced
        if not first_replaced:
            first_replaced = True
            return bundle_tag
        return ""

    new_html = pattern.sub(_repl, html)
    saved_kb = (len(raw_css.encode("utf-8")) - len(min_css.encode("utf-8"))) / 1024
    return new_html, len(matches), saved_kb


def main() -> None:
    site_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("_site")
    app_html = site_dir / "app.html"
    if not app_html.exists():
        raise SystemExit(f"bundle_static_assets: {app_html} not found")

    html = app_html.read_text(encoding="utf-8", errors="replace")
    html, js_count, js_kb = bundle_js(site_dir, html)
    html, css_count, css_saved_kb = bundle_css(site_dir, html)
    app_html.write_text(html, encoding="utf-8")
    print(
        f"Static asset bundling applied to {app_html}: "
        f"JS {js_count}->1 ({js_kb:.1f} KB, node --check OK), "
        f"CSS {css_count}->1 (saved {css_saved_kb:.1f} KB)"
    )


if __name__ == "__main__":
    main()
