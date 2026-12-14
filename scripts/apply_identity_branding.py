#!/usr/bin/env python3
"""Apply unified SDLG Warranty Portal brand identity to _site/app.html at Pages build time."""
import sys
from pathlib import Path

target = Path(sys.argv[1] if len(sys.argv) > 1 else "_site/app.html")
if not target.exists():
    raise SystemExit(f"missing {target}")

app = target.read_text(encoding="utf-8", errors="replace")

replacements = [
    (
        '<title>SDLG Warranty Claim — PT. Indo Traktor Utama</title>\n'
        '  <meta name="description" content="Internal web application for monitoring and managing SDLG warranty claims." />\n'
        '  <meta property="og:title" content="SDLG Warranty Claim — PT. Indo Traktor Utama" />\n'
        '  <meta property="og:description" content="Internal web application for monitoring and managing SDLG warranty claims." />',
        '<meta name="theme-color" content="#0f172a" />\n'
        '  <link rel="apple-touch-icon" href="./styles/sdlg-brand-icon.svg" />\n'
        '  <link rel="manifest" href="./manifest.webmanifest" />\n'
        '  <title>SDLG Warranty Portal | PT Indo Traktor Utama</title>\n'
        '  <meta name="description" content="Portal internal operasional garansi SDLG PT Indo Traktor Utama." />\n'
        '  <meta property="og:title" content="SDLG Warranty Portal | PT Indo Traktor Utama" />\n'
        '  <meta property="og:description" content="Portal internal operasional garansi SDLG PT Indo Traktor Utama." />',
    ),
    (
        '<link rel="stylesheet" href="styles/sdlg-design-tokens.css" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-base.css" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-components.css" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-ops-clean-v1.css" data-sdlg-ops-clean="1" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-modern-refresh.css?v=20261112-ui-expert-v5" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-responsive.css" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-ux-polish-v3.css" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-claims-ui-fix.css?v=20261120-claim-card-v9" />\n'
        '  <link rel="stylesheet" href="styles/sdlg-overview-v1.css?v=20261030-action-today-v1" />',
        '<link rel="stylesheet" href="styles/core.css?v=20261214-facelift-v4" data-sdlg-css-bundle="3" />\n'
        '  <link rel="stylesheet" href="styles/components.css?v=20261214-facelift-v4" data-sdlg-css-bundle="3" />',
    ),
    (
        '<link rel="stylesheet" id="sdlg-shell-polish" href="styles/sdlg-dashboard-polish.css?v=20261113-ui-expert-v6">\n'
        '<link rel="stylesheet" id="sdlg-industrial-theme" href="styles/sdlg-industrial-theme.css?v=20261120-amber-navy-v1">',
        '<link rel="stylesheet" id="sdlg-industrial-theme" href="styles/theme.css?v=20261214-facelift-v4" data-sdlg-css-bundle="3" />',
    ),
    (
        "wb.creator = 'SDLG Warranty Operations Center'; wb.lastModifiedBy = 'SDLG Warranty App';",
        "wb.creator = 'SDLG Warranty Portal'; wb.lastModifiedBy = 'SDLG Warranty Portal';",
    ),
    (
        "wb.properties = { title:'SDLG Warranty Claim Backup & Database Export', subject:'Complete SDLG warranty claims database export', company:'PT. Indo Traktor Utama' };",
        "wb.properties = { title:'SDLG Warranty Portal Backup & Database Export', subject:'Complete SDLG warranty claims database export', company:'PT Indo Traktor Utama' };",
    ),
    (
        '["Sistem Sumber", "SDLG Warranty Operations Center (Database Backup)"]',
        '["Sistem Sumber", "SDLG Warranty Portal (Database Backup)"]',
    ),
    (
        'React.createElement("div", { className: "login-brand-company" }, "PT. Indo Traktor Utama"))),',
        'React.createElement("div", { className: "login-brand-company" }, "PT Indo Traktor Utama"))),',
    ),
    (
        'React.createElement("p", { id: "login-help", className: "login-help" }, "Akun dikelola oleh administrator PT. Indo Traktor Utama."),',
        'React.createElement("p", { id: "login-help", className: "login-help" }, "Akun dikelola oleh administrator PT Indo Traktor Utama."),',
    ),
    (
        'React.createElement("div", { className: "login-meta" }, "SDLG Warranty", React.createElement("span", null, "•"), "Secure workspace")))))) : (React.createElement(React.Fragment, null,',
        'React.createElement("div", { className: "login-meta" }, "SDLG Warranty Portal", React.createElement("span", null, "•"), "Esahuda Rizqi Nugraha")))))) : (React.createElement(React.Fragment, null,',
    ),
    (
        'React.createElement("div", { className: "brand-title" }, "SDLG Warranty"),\n'
        '                        React.createElement("div", {\n'
        '                            className: "brand-sub",\n'
        '                            title: `PT. Indo Traktor Utama \\u00B7 Policy: ${policyRuntimeStatus === "database" ? "DB Verified" : policyRuntimeStatus === "loading" ? "Loading" : "Degraded"}`\n'
        '                        },\n'
        '                            "PT. Indo Traktor Utama \\u00B7 Policy: ",',
        'React.createElement("div", { className: "brand-title" }, "SDLG Warranty Portal"),\n'
        '                        React.createElement("div", {\n'
        '                            className: "brand-sub",\n'
        '                            title: `PT Indo Traktor Utama \\u00B7 Policy: ${policyRuntimeStatus === "database" ? "DB Verified" : policyRuntimeStatus === "loading" ? "Loading" : "Degraded"}`\n'
        '                        },\n'
        '                            "PT Indo Traktor Utama \\u00B7 Policy: ",',
    ),
    (
        '<script src="https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js"',
        '<script src="https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js" integrity="sha384-DGyLxAyjq0f9SPpVevD6IgztCFlnMF6oW/XQGmfe+IsZ8TqEiDrcHkMLKI6fiB/Z" crossorigin="anonymous"',
    ),
    (
        '<script src="https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js"',
        '<script src="https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js" integrity="sha384-gTGxhz21lVGYNMcdJOyq01Edg0jhn/c22nsx0kyqP0TxaV5WVdsSH1fSDUf5YJj1" crossorigin="anonymous"',
    ),
    (
        '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.115.0/dist/umd/supabase.min.js"',
        '<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.115.0/dist/umd/supabase.min.js" integrity="sha384-EyR2P0dlmjnEGcm9xcjdAn0VedZpRHEwDLP9oSS6wYMvzHBHkUrvgonveazJ/sSx" crossorigin="anonymous"',
    ),
    (
        'LIMITS: Object.freeze({ PAGE_SIZE: 100, MAX_PAGES: 10000, MAX_RETRIES: 3, MAX_BACKOFF_MS: 4000, MAX_INPUT_TEXT: 20000 }),',
        'LIMITS: Object.freeze({ PAGE_SIZE: 1000, MAX_PAGES: 1000, MAX_RETRIES: 3, MAX_BACKOFF_MS: 4000, MAX_INPUT_TEXT: 20000 }),',
    ),
    (
        '            /* PERF: first page for fast interactive list; full hydrate in background */\n'
        '            const firstPage = typeof SDLG_REPOSITORY.listClaimsPage === "function"\n'
        '                ? await withTimeout(SDLG_REPOSITORY.listClaimsPage(0), 15000, "Daftar klaim terlalu lama dimuat. Coba lagi.")\n'
        '                : null;\n'
        '            if (!current()) return;\n'
        '            // Do not temporarily replace a complete claim collection with a\n'
        '            // first-page subset. This made counts flicker (98 -> 549), and\n'
        '            // can momentarily hide the active claim during refresh.\n'
        '            if (firstPage && firstPage.length && current()) {\n'
        '                const activeRoute = window.SDLGNavState?.routeFromHash?.();\n'
        '                const activeId = activeRoute?.tab === "list" ? activeRoute.detailId : null;\n'
        '                const foundInFirst = activeId ? firstPage.some(c => c.claim_id === activeId) : true;\n'
        '                if (!activeId || foundInFirst) {\n'
        '                    setLoading(false);\n'
        '                }\n'
        '            }',
        '            /* PERF v2: instant SWR cache hydrate (<30ms) + single-trip parallel fetch (PAGE_SIZE=1000) */\n'
        '            try {\n'
        '                const _swrRaw = sessionStorage.getItem("sdlg:claims-swr:v1");\n'
        '                if (_swrRaw && (!claimsRef.current || claimsRef.current.length === 0)) {\n'
        '                    const _swr = JSON.parse(_swrRaw);\n'
        '                    if (_swr && Array.isArray(_swr.claims) && _swr.claims.length && (Date.now() - (_swr.at || 0)) < 180000) {\n'
        '                        claimsRef.current = _swr.claims;\n'
        '                        window.__SDLG_ALL_CLAIMS__ = _swr.claims;\n'
        '                        setClaims(_swr.claims);\n'
        '                        if (Array.isArray(_swr.actionRows)) setActionCenterRows(_swr.actionRows);\n'
        '                        if (typeof setClaimsHydrated === "function") setClaimsHydrated(true);\n'
        '                        setLoading(false);\n'
        '                    }\n'
        '                }\n'
        '            } catch (_e) {}',
    ),
    (
        '            setActionCenterRows(actionRows?.data || []);\n'
        '            setActionCenterLoadError(null);',
        '            const _actData = actionRows?.data || [];\n'
        '            setActionCenterRows(_actData);\n'
        '            setActionCenterLoadError(null);\n'
        '            try { sessionStorage.setItem("sdlg:claims-swr:v1", JSON.stringify({ claims: all, actionRows: _actData, at: Date.now() })); } catch (_e) {}',
    ),
]

applied = 0
for old, new in replacements:
    if old in app:
        app = app.replace(old, new, 1)
        applied += 1

footer_marker = 'className: "sdlg-identity-footer"'
toast_anchor = '        toast && (() => {'
if footer_marker not in app and toast_anchor in app:
    footer_block = (
        '        React.createElement("footer", { className: "sdlg-identity-footer" },\n'
        '            React.createElement("div", null, React.createElement("strong", null, "SDLG Warranty Portal"), " \\u00B7 PT Indo Traktor Utama"),\n'
        '            React.createElement("div", null, "Sistem Internal Operasional Garansi \\u00B7 Dikembangkan oleh ", React.createElement("strong", null, "Esahuda Rizqi Nugraha"))),\n'
    )
    app = app.replace(toast_anchor, footer_block + toast_anchor, 1)
    applied += 1

target.write_text(app, encoding="utf-8")
print(f"Identity branding applied to {target}: {applied} update(s)")

styles_dir = target.parent / "styles"
bundler = Path(__file__).resolve().parent / "build-css-bundles.py"
if styles_dir.is_dir() and bundler.exists():
    import subprocess
    subprocess.run([sys.executable, str(bundler), str(styles_dir)], check=True)
