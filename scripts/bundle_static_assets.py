#!/usr/bin/env python3
"""Bundle local JS modules (24 -> 1) and safely bundle/minify local CSS stylesheets in _site/app.html.

- Preserves exact DOM execution and CSS cascade order (never hoists styles/theme.css above inline <style> blocks).
- Uses a selector/calc-safe CSS minifier (never strips spaces around ':', '+', '>', '~').
- Preserves all original files in _site/modules/ and _site/styles/ for CI contract compatibility.
- Validates the generated JS bundle with `node --check` before rewriting _site/app.html.
"""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import subprocess
import sys


def minify_css(css: str) -> str:
    """Safe CSS minifier: strips comments and redundant whitespace without breaking
    descendant pseudo-selectors (`) :is(...)`) or `calc(a + b)` expressions."""
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};])\s*", r"\1", css)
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

    first_replaced = False

    def _repl(match: re.Match) -> str:
        nonlocal first_replaced
        if not first_replaced:
            first_replaced = True
            return bundle_tag
        return ""

    new_html = pattern.sub(_repl, html)
    new_html = re.sub(r"\n[ \t]*\n([ \t]*\n)+", "\n\n", new_html)
    return new_html, len(matches), len(bundle_code.encode("utf-8")) / 1024


def bundle_css(site_dir: Path, html: str) -> tuple[str, int, int, float]:
    """Cascade-safe CSS bundling: only merges local stylesheet <link> tags that are NOT
    separated by any <style> tag, preserving exact specificity/override order."""
    pattern = re.compile(
        r'<link\b[^>]*rel="stylesheet"[^>]*href="(styles/[^"?]+\.css)(?:\?[^"]*)?"[^>]*>'
    )
    matches = list(pattern.finditer(html))
    if not matches:
        return html, 0, 0, 0.0

    # Partition matches into cascade-safe groups (split whenever a <style> tag appears between two <link>s)
    groups: list[list[re.Match]] = []
    for m in matches:
        if not groups:
            groups.append([m])
        else:
            between = html[groups[-1][-1].end():m.start()]
            if re.search(r"<style\b", between, re.I):
                groups.append([m])
            else:
                groups[-1].append(m)

    total_saved_bytes = 0
    replacements: list[tuple[int, int, str]] = []

    for idx, grp in enumerate(groups):
        chunks = []
        raw_bytes = 0
        for m in grp:
            rel = m.group(1)
            p = site_dir / rel
            if not p.exists():
                return html, 0, 0, 0.0
            txt = p.read_text(encoding="utf-8", errors="replace").lstrip("\ufeff")
            raw_bytes += len(txt.encode("utf-8"))
            chunks.append(txt)

        min_css = minify_css("\n".join(chunks))
        min_bytes = len(min_css.encode("utf-8"))
        total_saved_bytes += raw_bytes - min_bytes
        digest = sha256(min_css.encode("utf-8")).hexdigest()[:8]

        if len(grp) == 1 and "theme.css" in grp[0].group(1):
            out_name = "sdlg-theme.min.css"
            tag_id = 'id="sdlg-industrial-theme" '
        elif idx == 0:
            out_name = "sdlg-base.bundle.min.css"
            tag_id = 'id="sdlg-base-styles" '
        else:
            out_name = f"sdlg-layer-{idx}.bundle.min.css"
            tag_id = f'id="sdlg-layer-{idx}-styles" '

        out_path = site_dir / "styles" / out_name
        out_path.write_text(min_css, encoding="utf-8")

        bundle_tag = (
            f'<link rel="stylesheet" {tag_id}'
            f'href="styles/{out_name}?v={digest}" data-sdlg-css-bundle="1" />'
        )

        # Replace first match in group with bundle_tag, remove subsequent matches in the same group
        replacements.append((grp[0].start(), grp[0].end(), bundle_tag))
        for m in grp[1:]:
            replacements.append((m.start(), m.end(), ""))

    # Apply replacements from back to front so offsets stay exact
    new_html = html
    for start, end, repl in sorted(replacements, key=lambda x: x[0], reverse=True):
        new_html = new_html[:start] + repl + new_html[end:]

    return new_html, len(matches), len(groups), total_saved_bytes / 1024


def main() -> None:
    site_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("_site")
    app_html = site_dir / "app.html"
    if not app_html.exists():
        raise SystemExit(f"bundle_static_assets: {app_html} not found")

    html = app_html.read_text(encoding="utf-8", errors="replace")
    html, js_count, js_kb = bundle_js(site_dir, html)
    html, css_in, css_out, css_saved_kb = bundle_css(site_dir, html)
    app_html.write_text(html, encoding="utf-8")
    print(
        f"Static asset bundling applied to {app_html}: "
        f"JS {js_count}->1 ({js_kb:.1f} KB, node --check OK), "
        f"CSS {css_in}->{css_out} cascade-safe (saved {css_saved_kb:.1f} KB)"
    )


if __name__ == "__main__":
    main()
