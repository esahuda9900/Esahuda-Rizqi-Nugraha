#!/usr/bin/env python3
"""Apply unified SDLG Warranty Portal brand identity, security headers, CSS bundling, and DB speedups to _site/app.html."""
import subprocess
import sys
from pathlib import Path

target = Path(sys.argv[1] if len(sys.argv) > 1 else "_site/app.html")
if not target.exists():
    raise SystemExit(f"missing {target}")

app = target.read_text(encoding="utf-8", errors="replace")

CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdn.sheetjs.com https://unpkg.com; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com data:; "
    "img-src 'self' data: blob: https://frqvelcreczmnofldrga.supabase.co; "
    "connect-src 'self' https://frqvelcreczmnofldrga.supabase.co wss://frqvelcreczmnofldrga.supabase.co "
    "https://cdn.jsdelivr.net https://cdn.sheetjs.com https://unpkg.com; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "form-action 'self';"
)

replacements = [
    (
        '<title>SDLG Warranty Claim — PT. Indo Traktor Utama</title>\n'
        '  <meta name="description" content="Internal web application for monitoring and managing SDLG warranty claims." />\n'
        '  <meta property="og:title" content="SDLG Warranty Claim — PT. Indo Traktor Utama" />\n'
        '  <meta property="og:description" content="Internal web application for monitoring and managing SDLG warranty claims." />',
        '<meta name="theme-color" content="#0f172a" />\n'
        '  <meta name="referrer" content="strict-origin-when-cross-origin" />\n'
        f'  <meta http-equiv="Content-Security-Policy" content="{CSP}" />\n'
        '  <link rel="preconnect" href="https://frqvelcreczmnofldrga.supabase.co" crossorigin />\n'
        '  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin />\n'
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
        '<link rel="stylesheet" href="styles/core.css?v=20261216-facelift-v10" data-sdlg-css-bundle="3" />\n'
        '  <link rel="stylesheet" href="styles/components.css?v=20261216-facelift-v10" data-sdlg-css-bundle="3" />',
    ),
    (
        '<link rel="stylesheet" id="sdlg-shell-polish" href="styles/sdlg-dashboard-polish.css?v=20261113-ui-expert-v6">\n'
        '<link rel="stylesheet" id="sdlg-industrial-theme" href="styles/sdlg-industrial-theme.css?v=20261120-amber-navy-v1">',
        '<link rel="stylesheet" id="sdlg-industrial-theme" href="styles/theme.css?v=20261216-facelift-v10" data-sdlg-css-bundle="3" />',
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
        'React.createElement("div", { className: "app-shell", style: { minHeight: "100vh", background: "#f8fafc" } }, authLoading ?',
        'React.createElement("div", { className: "app-shell", style: { minHeight: "100vh", background: "transparent" } }, authLoading ?',
    ),
    (
        'React.createElement("div", { className: "login-loading-copy" }, "Menghubungkan ke SDLG Warranty"),',
        'React.createElement("div", { className: "login-loading-copy" }, "Menghubungkan ke SDLG Warranty Portal"),',
    ),
    (
        'React.createElement("div", { style: { fontSize: "12px", color: "#64748b", marginTop: "4px" } }, "Menyiapkan workspace dan hak akses..."),',
        'React.createElement("div", { style: { fontSize: "12px", color: "#64748b", marginTop: "4px" } }, "PT Indo Traktor Utama \u00B7 Menyiapkan workspace dan hak akses..."),',
    ),
    (
        'React.createElement("div", { className: "login-brand-name" }, "SDLG Warranty"),',
        'React.createElement("div", { className: "login-brand-name" }, "SDLG Warranty Portal"),',
    ),
    (
        'aria-label="Memuat portal SDLG Warranty"',
        'aria-label="Memuat SDLG Warranty Portal"',
    ),
    (
        '<div class="sdlg-preboot-mark">S</div>\n          <span>SDLG Warranty</span>',
        '<div class="sdlg-preboot-mark">S</div>\n          <span>SDLG Warranty Portal</span>',
    ),
    (
        'SDLG Warranty gagal memulai aplikasi.',
        'SDLG Warranty Portal gagal memulai aplikasi.',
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
    (
        '    const fetchAllRows = useCallback(async (table, select = "*", orderCol = "id") => {\n'
        '        const PAGE_SIZE = 1000;\n'
        '        const all = [];\n'
        '        for (let from = 0;; from += PAGE_SIZE) {\n'
        '            const result = await runSupabaseRead(() => {\n'
        '                let q = sdlgSupabase.from(table).select(select).range(from, from + PAGE_SIZE - 1);\n'
        '                if (orderCol)\n'
        '                    q = q.order(orderCol, { ascending: true });\n'
        '                return q;\n'
        '            });\n'
        '            if (result?.error)\n'
        '                throw result.error;\n'
        '            const rows = result?.data || [];\n'
        '            all.push(...rows);\n'
        '            if (rows.length < PAGE_SIZE)\n'
        '                break;\n'
        '        }\n'
        '        return all;\n'
        '    }, []);',
        '    const fetchAllRows = useCallback(async (table, select = "*", orderCol = "id") => {\n'
        '        const PAGE_SIZE = 1000;\n'
        '        const cacheable = ["branches", "customers", "customer_aliases", "dealers", "models", "parts_master", "machines"].includes(table);\n'
        '        const cacheKey = `${table}|${select}|${orderCol || ""}`;\n'
        '        const cache = (window.__SDLG_TABLE_CACHE__ = window.__SDLG_TABLE_CACHE__ || new Map());\n'
        '        if (cacheable && cache.has(cacheKey)) {\n'
        '            const hit = cache.get(cacheKey);\n'
        '            if (hit && (Date.now() - hit.at) < 180000) return hit.rows;\n'
        '        }\n'
        '        const fetchPage = async (from, withCount) => {\n'
        '            const result = await runSupabaseRead(() => {\n'
        '                let q = sdlgSupabase.from(table).select(select, withCount ? { count: "exact" } : undefined).range(from, from + PAGE_SIZE - 1);\n'
        '                if (orderCol) q = q.order(orderCol, { ascending: true });\n'
        '                return q;\n'
        '            });\n'
        '            if (result?.error) throw result.error;\n'
        '            return result;\n'
        '        };\n'
        '        const first = await fetchPage(0, true);\n'
        '        const all = [...(first?.data || [])];\n'
        '        const total = typeof first?.count === "number" ? first.count : null;\n'
        '        if (total !== null && total > PAGE_SIZE) {\n'
        '            const offsets = [];\n'
        '            for (let from = PAGE_SIZE; from < total; from += PAGE_SIZE) offsets.push(from);\n'
        '            const pages = await Promise.all(offsets.map((o) => fetchPage(o, false)));\n'
        '            for (const p of pages) all.push(...(p?.data || []));\n'
        '        } else if (all.length === PAGE_SIZE) {\n'
        '            for (let from = PAGE_SIZE;; from += PAGE_SIZE) {\n'
        '                const next = await fetchPage(from, false);\n'
        '                const rows = next?.data || [];\n'
        '                all.push(...rows);\n'
        '                if (rows.length < PAGE_SIZE) break;\n'
        '            }\n'
        '        }\n'
        '        if (cacheable) cache.set(cacheKey, { rows: all, at: Date.now() });\n'
        '        return all;\n'
        '    }, []);',
    ),
    (
        'const prepareParserInput = (rawText) => {\n'
        '    let s = String(rawText ?? "").replace(/^\\uFEFF/, "").replace(/\\u0000/g, "").replace(/\\r\\n?/g, "\\n").replace(/\\u00a0/g, " ");',
        'const prepareParserInput = (rawText) => {\n'
        '    let s = String(rawText ?? "").replace(/^\\uFEFF/, "").replace(/\\u0000/g, "").replace(/\\r\\n?/g, "\\n").replace(/\\u00a0/g, " ");\n'
        '    /* Collapse Excel quoted multiline TSV cells (e.g. "Handling Result\\n(Repair Method)") */\n'
        '    if (s.includes("\\"") && s.includes("\\t")) {\n'
        '        let out = "", inQ = false;\n'
        '        for (let i = 0; i < s.length; i++) {\n'
        '            const ch = s[i], prev = i > 0 ? s[i - 1] : "\\n", next = s[i + 1] || "";\n'
        '            if (!inQ && ch === "\\"" && (prev === "\\n" || prev === "\\t")) { inQ = true; continue; }\n'
        '            if (inQ && ch === "\\"") {\n'
        '                if (next === "\\"") { out += "\\""; i++; continue; }\n'
        '                if (next === "\\t" || next === "\\n" || next === "") { inQ = false; continue; }\n'
        '            }\n'
        '            out += (inQ && ch === "\\n") ? " " : ch;\n'
        '        }\n'
        '        if (!inQ) s = out;\n'
        '    }',
    ),
    (
        '        "dealer repair date", "dealer claim date", "fault description", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "comment", "causing part number (description)",',
        '        "dealer repair date", "dealer claim date", "fault description", "description of malfunction", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "analyze reason/ (cause of failure)", "analyze reason", "comment",\n'
        '        "causing part number (description)", "causing part number & description", "disabled parts code", "replaceable parts code", "change parts record",',
    ),
    (
        '        "dealer repair date", "dealer claim date", "fault description", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "comment", "causing part number (description)",',
        '        "dealer repair date", "dealer claim date", "fault description", "description of malfunction", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "analyze reason/ (cause of failure)", "analyze reason", "comment",\n'
        '        "causing part number (description)", "causing part number & description", "disabled parts code", "replaceable parts code", "change parts record",',
    ),
    (
        '            const matched = wanted.find(w => n === w || n.startsWith(w + " "));',
        '            const matched = wanted.find(w => n === w) || wanted.find(w => n.startsWith(w + " "));',
    ),
    (
        '                if (isStop(x)) { hitStop = true; break; }',
        '                if (isStop(x) || /^(?:signature|date)\\s*:/i.test(x)) { hitStop = true; break; }',
    ),
    (
        '        "dealer repair date", "dealer claim date", "fault description", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "comment", "causing part number (description)",',
        '        "dealer repair date", "dealer claim date", "fault description", "description of malfunction", "cause analyze",\n'
        '        "cause analyze (cause of failure)", "analyze reason/ (cause of failure)", "analyze reason", "comment",\n'
        '        "causing part number (description)", "causing part number & description", "disabled parts code", "replaceable parts code", "change parts record",',
    ),
    (
        '                for (const w of wanted) {\n'
        '                    if (n.startsWith(w + " ") && n !== w) {\n'
        '                        const suffix = stripSourceLabelPrefix(c, w);\n'
        '                        if (suffix && !isHelper(suffix))\n'
        '                            out.push(suffix);\n'
        '                    }\n'
        '                }\n'
        '                for (let cj = ci + 1; cj < cells.length; cj++) {\n'
        '                    const v = cleanSourceCell(cells[cj]);\n'
        '                    if (!v)\n'
        '                        continue;\n'
        '                    if (isStop(v))\n'
        '                        break;\n'
        '                    if (isHelper(v))\n'
        '                        continue;\n'
        '                    out.push(v);\n'
        '                }\n'
        '                let stop = false;',
        '                if (!wanted.some(w => n === w)) {\n'
        '                    for (const w of wanted) {\n'
        '                        if (n.startsWith(w + " ") && n !== w) {\n'
        '                            const suffix = stripSourceLabelPrefix(c, w);\n'
        '                            if (suffix && !isHelper(suffix))\n'
        '                                out.push(suffix);\n'
        '                        }\n'
        '                    }\n'
        '                }\n'
        '                let stop = false;\n'
        '                for (let cj = ci + 1; cj < cells.length; cj++) {\n'
        '                    const v = cleanSourceCell(cells[cj]);\n'
        '                    if (!v)\n'
        '                        continue;\n'
        '                    if (isStop(v)) {\n'
        '                        stop = true;\n'
        '                        break;\n'
        '                    }\n'
        '                    if (isHelper(v))\n'
        '                        continue;\n'
        '                    out.push(v);\n'
        '                }',
    ),
    (
        '                        if (wanted.some(w => n.startsWith(w + " ") && n !== w)) {\n'
        '                            for (const w of wanted) {\n'
        '                                if (n.startsWith(w + " ") && n !== w) {\n'
        '                                    const suffix = cleanSourceCell(c).slice(c.toLowerCase().indexOf(w) + w.length).replace(/^\\s*[:=\\-]\\s*/, "");\n'
        '                                    if (suffix && !isHelper(suffix))\n'
        '                                        out.push(suffix);\n'
        '                                }\n'
        '                            }\n'
        '                        }\n'
        '                        for (let cj = ci + 1; cj < cells.length; cj++) {\n'
        '                            const v = cleanSourceCell(cells[cj]);\n'
        '                            if (!v)\n'
        '                                continue;\n'
        '                            if (isStop(v))\n'
        '                                break;\n'
        '                            if (isHelper(v))\n'
        '                                continue;\n'
        '                            out.push(v);\n'
        '                        }\n'
        '                        let stop = false;',
        '                        if (!wanted.some(w => n === w) && wanted.some(w => n.startsWith(w + " ") && n !== w)) {\n'
        '                            for (const w of wanted) {\n'
        '                                if (n.startsWith(w + " ") && n !== w) {\n'
        '                                    const suffix = cleanSourceCell(c).slice(c.toLowerCase().indexOf(w) + w.length).replace(/^\\s*[:=\\-]\\s*/, "");\n'
        '                                    if (suffix && !isHelper(suffix))\n'
        '                                        out.push(suffix);\n'
        '                                }\n'
        '                            }\n'
        '                        }\n'
        '                        let stop = false;\n'
        '                        for (let cj = ci + 1; cj < cells.length; cj++) {\n'
        '                            const v = cleanSourceCell(cells[cj]);\n'
        '                            if (!v)\n'
        '                                continue;\n'
        '                            if (isStop(v)) {\n'
        '                                stop = true;\n'
        '                                break;\n'
        '                            }\n'
        '                            if (isHelper(v))\n'
        '                                continue;\n'
        '                            out.push(v);\n'
        '                        }',
    ),
    (
        '                for (let r = li + 1; r < lines.length; r++) {',
        '                for (let r = li + 1; !stop && r < lines.length; r++) {',
    ),
    (
        '                        for (let r = li + 1; r < lines.length; r++) {',
        '                        for (let r = li + 1; !stop && r < lines.length; r++) {',
    ),
    (
        '    const hi = lines.findIndex(x => /Failure Parts Number/i.test(x) && /Replacement Parts Number/i.test(x));',
        '    const hi = lines.findIndex(x => (/Failure\\s+Parts\\s+Number/i.test(x) && /Replacement\\s+Parts\\s+Number/i.test(x)) || (/Disabled\\s+Parts\\s+Code/i.test(x) && /Replaceable\\s+Parts\\s+Code/i.test(x)));',
    ),
    (
        '    dealerClaimNo:["Dealer Claim No"], faultDescription:["Fault Description"],',
        '    dealerClaimNo:["Dealer Claim No"], faultDescription:["Fault Description","Description of Malfunction"],',
    ),
    (
        '    causingPart:["Causing Part Number (Description)","Causing Part Number"],',
        '    causingPart:["Causing Part Number (Description)","Causing Part Number & Description","Causing Part Number"],',
    ),
    (
        '        if (cells.some(x => /^Attach relevent photos|^Attach relevant photos/i.test(x))) { active = true; continue; }',
        '        if (cells.some(x => /^Attach\\s+(?:below\\s+(?:the\\s+)?)?rele?v[ae]nt\\s+photos/i.test(x))) { active = true; continue; }',
    ),
    (
        '        if (cells.some(x => /^Customer Approval$/i.test(x) || /^\\(Site Service Supervisor\\)$/i.test(x))) seen = true;',
        '        if (cells.some(x => /^Customer Approval\\b/i.test(x) || /Site Service Supervisor/i.test(x))) seen = true;',
    ),
    (
        '        dealerClaimNo: ["Dealer Claim No"], faultDescription: ["Fault Description"],',
        '        dealerClaimNo: ["Dealer Claim No"], faultDescription: ["Fault Description", "Description of Malfunction"],',
    ),
    (
        '    const commentSource = sourceMultilineBlock(rawText, ["Comment"], [\n'
        '        "Causing Part Number (Description)", "Causing Part Number", "Handling Result",',
        '    const commentSource = sourceMultilineBlock(rawText, ["Comment"], [\n'
        '        "Causing Part Number (Description)", "Causing Part Number & Description", "Causing Part Number", "Handling Result",',
    ),
    (
        '    const cause = block(["Cause Analyze", "Cause Analyze (Cause of Failure)"], ["Comment", "Causing Part Number", "Handling Result"]);',
        '    const cause = block(["Cause Analyze", "Cause Analyze (Cause of Failure)", "Analyze Reason/ (Cause of Failure)", "Analyze Reason"], ["Comment", "Causing Part Number", "Causing Part Number & Description", "Handling Result"]);',
    ),
    (
        '    const cp = sourceScalarValue(rawText, ["Causing Part Number (Description)", "Causing Part Number"]);',
        '    const cp = sourceScalarValue(rawText, ["Causing Part Number (Description)", "Causing Part Number & Description", "Causing Part Number"]);',
    ),
    (
        '    const hasPartsTable = /Failure\\s+Parts\\s+Number/i.test(input) && /Replacement\\s+Parts\\s+Number/i.test(input);',
        '    const hasPartsTable = (/Failure\\s+Parts\\s+Number/i.test(input) && /Replacement\\s+Parts\\s+Number/i.test(input)) || (/Disabled\\s+Parts\\s+Code/i.test(input) && /Replaceable\\s+Parts\\s+Code/i.test(input));',
    ),
    (
        '        const sourceHasPartsTable = /Failure\\s+Parts\\s+Number/i.test(rawText || "") && /Replacement\\s+Parts\\s+Number/i.test(rawText || "");',
        '        const sourceHasPartsTable = (/Failure\\s+Parts\\s+Number/i.test(rawText || "") && /Replacement\\s+Parts\\s+Number/i.test(rawText || "")) || (/Disabled\\s+Parts\\s+Code/i.test(rawText || "") && /Replaceable\\s+Parts\\s+Code/i.test(rawText || ""));',
    ),
    (
        '            const causeSource = extractLabeledBlock(["Cause Analyze", "Cause Analyze (Cause of Failure)"], ["Comment", "Causing Part Number", "Handling Result"]);',
        '            const causeSource = extractLabeledBlock(["Cause Analyze", "Cause Analyze (Cause of Failure)", "Analyze Reason/ (Cause of Failure)", "Analyze Reason"], ["Comment", "Causing Part Number", "Causing Part Number & Description", "Handling Result"]);',
    ),
    (
        '            const commentFinal = sourceMultilineBlock(parserInput, ["Comment"], [\n'
        '                "Causing Part Number (Description)", "Causing Part Number", "Handling Result",',
        '            const commentFinal = sourceMultilineBlock(parserInput, ["Comment"], [\n'
        '                "Causing Part Number (Description)", "Causing Part Number & Description", "Causing Part Number", "Handling Result",',
    ),
]

applied = 0
# ============================================================
# Dual-WO System: WO Real (dealer_wo_so) + Auto-Generated WO Dummy (WOD{YY}{NNNN})
# Keeps Supabase dealer_wo_so 100% pure for AX reconciliation while unblocking
# SDLG Dealer Portal uploads when branch hasn't issued a Real WO yet.
# ============================================================
replacements.extend([
    # 1) Global Dual-WO helpers right before SDLGPortalInputPage
    (
        '    const reportPfrMatch = String(selectedClaim.claim_id || "").match(/^(\\d+)-\\d{4}-SDLG-PFR$/i);',
        '    const sdlgGenerateDummyWo = (c) => {\n'
        '        if (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") {\n'
        '            return window.SDLGInputClaimLock.generateDummyWo(c);\n'
        '        }\n'
        '        const cid = String(c?.claim_id || c?.claimId || c?.distributor_no || c?.distributorNo || "").trim();\n'
        '        const mId = cid.match(/^(\\d{1,5})\\s*-\\s*(\\d{4})\\b/);\n'
        '        if (mId) return ("WOD" + mId[2].slice(-2) + String(mId[1]).padStart(4, "0")).toUpperCase();\n'
        '        const dRef = String(c?.failure_date || c?.failureDate || c?.dealer_repair_date || c?.dealerRepairDate || "").trim();\n'
        '        const mY = dRef.match(/\\b(20\\d{2})\\b/);\n'
        '        const yy = mY ? mY[1].slice(-2) : String(new Date().getFullYear()).slice(-2);\n'
        '        const seed = [cid, c?.serial_no || c?.serialNo || "", dRef, c?.causing_part_no || c?.causingPartNo || "", c?.customer || ""].join("|").toUpperCase();\n'
        '        let h = 2166136261;\n'
        '        for (let i = 0; i < seed.length; i++) { h ^= seed.charCodeAt(i); h = Math.imul(h, 16777619); }\n'
        '        return ("WOD" + yy + String((Math.abs(h >>> 0) % 9000) + 1000)).toUpperCase();\n'
        '    };\n'
        '    const sdlgResolveWo = (c) => {\n'
        '        if (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.resolveEffectiveWo === "function") {\n'
        '            return window.SDLGInputClaimLock.resolveEffectiveWo(c);\n'
        '        }\n'
        '        const realWo = String(c?.dealer_wo_so || c?.dealerWoSo || c?.wo_so || c?.wo_no || "").trim().toUpperCase();\n'
        '        const dummyWo = sdlgGenerateDummyWo(c);\n'
        '        return { wo: realWo || dummyWo, realWo, dummyWo, isDummy: !realWo && Boolean(dummyWo) };\n'
        '    };\n'
        '    const woInfo = sdlgResolveWo(selectedClaim);\n'
        '    const reportPfrMatch = String(selectedClaim.claim_id || "").match(/^(\\d+)-\\d{4}-SDLG-PFR$/i);',
    ),
    # 2) SDLG Input: reportWo uses Real WO or Auto WO Dummy
    (
        '    const reportWo = String(selectedClaim.dealer_wo_so || selectedClaim.wo_so || "").trim();',
        '    const reportWo = woInfo.wo || String(selectedClaim.dealer_wo_so || selectedClaim.wo_so || "").trim();',
    ),
    # 3) SDLG Input: portalValues includes workOrderNo (Real or Auto Dummy)
    (
        '    const portalValues = {\n        serviceType: "Repair",',
        '    const portalValues = {\n        workOrderNo: woInfo.wo || "",\n        serviceType: "Repair",',
    ),
    # 4) SDLG Input: Claim Header Card shows both WO Real & WO Dummy (Auto) + Amber notice if using Dummy WO
    (
        '      <div class="card card-pad" style="margin-bottom:14px"><div style="display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:10px"><div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">CLAIM</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px;font-weight:800">${esc(selectedClaim.claim_id)}</div></div><div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">MODEL</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px">${esc(selectedClaim.model || "—")}</div></div><div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">CUSTOMER</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px">${esc(selectedClaim.customer || "—")}</div></div></div></div>',
        '      <div class="card card-pad" style="margin-bottom:14px">'
        '<div style="display:grid;grid-template-columns:1.3fr 1fr 1.2fr;gap:10px;margin-bottom:10px">'
        '<div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">CLAIM</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px;font-weight:800">${esc(selectedClaim.claim_id)}</div></div>'
        '<div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">MODEL</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px">${esc(selectedClaim.model || "—")}</div></div>'
        '<div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">CUSTOMER</div><div style="padding:9px 10px;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;font-size:12px">${esc(selectedClaim.customer || "—")}</div></div>'
        '</div>'
        '<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;padding-top:10px;border-top:1px solid #e2e8f0">'
        '<div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">WO REAL (CABANG / AX)</div>'
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;background:${woInfo.realWo ? "#f0fdf4" : "#fffbeb"};border:1px solid ${woInfo.realWo ? "#bbf7d0" : "#fde68a"};border-radius:8px;font-size:12px;font-weight:800;font-family:monospace;color:${woInfo.realWo ? "#166534" : "#b45309"}">'
        '<span>${esc(woInfo.realWo || "Belum diinfo cabang")}</span>'
        '${woInfo.realWo ? `<button type="button" data-sdlg-copy data-value="${esc(woInfo.realWo)}" style="border:1px solid #bbf7d0;background:#fff;color:#166534;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:700;cursor:pointer;font-family:sans-serif">Copy</button>` : `<span style="font-size:10px;font-weight:700;font-family:sans-serif;padding:2px 7px;border-radius:999px;background:#fef3c7;color:#92400e">Pending Cabang</span>`}'
        '</div></div>'
        '<div><div style="font-size:10px;font-weight:800;color:#64748b;margin-bottom:4px">WO DUMMY (AUTO-GENERATED)</div>'
        '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 10px;background:${woInfo.isDummy ? "#fffbeb" : "#f8fafc"};border:1px solid ${woInfo.isDummy ? "#fcd34d" : "#e2e8f0"};border-radius:8px;font-size:12px;font-weight:800;font-family:monospace;color:${woInfo.isDummy ? "#b45309" : "#334155"}">'
        '<span>${esc(woInfo.dummyWo)} <span style="font-size:10px;font-weight:700;font-family:sans-serif;color:${woInfo.isDummy ? "#b45309" : "#64748b"}">(${woInfo.isDummy ? "Dipakai Upload" : "Standby"})</span></span>'
        '<button type="button" data-sdlg-copy data-value="${esc(woInfo.dummyWo)}" style="border:1px solid #cbd5e1;background:#fff;color:#0f172a;border-radius:6px;padding:3px 9px;font-size:11px;font-weight:700;cursor:pointer;font-family:sans-serif">Copy</button>'
        '</div></div>'
        '</div>'
        '${woInfo.isDummy ? `<div style="margin-top:10px;padding:9px 12px;border-radius:9px;background:#fffbeb;border:1px solid #fcd34d;font-size:11.5px;color:#92400e;line-height:1.5"><b>Mode WO Dummy Aktif:</b> WO Real belum tersedia dari cabang. <b>Nama Report</b>, <b>Work Order No.</b>, dan <b>Machine Location</b> otomatis memakai <b>${esc(woInfo.dummyWo)}</b> agar klaim bisa langsung diupload ke SDLG Portal. Nanti tinggal isi <b>WO/SO (Real)</b> saat cabang kirim.</div>` : ""}'
        '</div>',
    ),
    # 5) SDLG Input: Add Work Order No. copyable field in Home grid
    (
        '        ${fieldHtml("serviceType","Service Type",portalValues.serviceType,true,false)}',
        '        ${fieldHtml("workOrderNo", woInfo.isDummy ? "Work Order No. (WO Dummy - Auto)" : "Work Order No. (WO Real)", portalValues.workOrderNo, true, false)}\n'
        '        ${fieldHtml("serviceType","Service Type",portalValues.serviceType,true,false)}',
    ),
    # 6) Search corpus: index auto-generated WO Dummy so searching WOD26xxxx finds the claim
    (
        '            // 5. Work Order (WO / SO)\n'
        '            const wo = String(c.dealer_wo_so || c.wo_so || "").trim();\n'
        '            if (wo) {\n'
        '                tokens.push(wo);\n'
        '                const woClean = wo.replace(/[^a-zA-Z0-9]/g, "");\n'
        '                tokens.push(woClean);\n'
        '                const woDigits = wo.replace(/[^0-9]/g, "");\n'
        '                if (woDigits) tokens.push(woDigits);\n'
        '            }',
        '            // 5. Work Order (WO / SO Real + Auto WO Dummy)\n'
        '            const wo = String(c.dealer_wo_so || c.wo_so || "").trim();\n'
        '            if (wo) {\n'
        '                tokens.push(wo);\n'
        '                const woClean = wo.replace(/[^a-zA-Z0-9]/g, "");\n'
        '                tokens.push(woClean);\n'
        '                const woDigits = wo.replace(/[^0-9]/g, "");\n'
        '                if (woDigits) tokens.push(woDigits);\n'
        '            }\n'
        '            const dummyWoToken = (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(c) : "";\n'
        '            if (dummyWoToken) {\n'
        '                tokens.push(dummyWoToken, "wo dummy", wo ? "wo real" : "belum ada wo");\n'
        '            }',
    ),
    # 7) Claims List card header: show WO Real or WO Dummy pill
    (
        '                            c.branch && React.createElement("span", { className: "sdlg-claim-branch" }, c.branch),',
        '                            c.branch && React.createElement("span", { className: "sdlg-claim-branch" }, c.branch),\n'
        '                            (() => {\n'
        '                                const realWo = String(c.dealer_wo_so || c.wo_so || "").trim();\n'
        '                                const dummyWo = (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(c) : "";\n'
        '                                if (realWo) return React.createElement("span", { className: "sdlg-claim-wo is-real", title: "WO Real dari Cabang / AX" }, "WO: " + realWo);\n'
        '                                if (dummyWo) return React.createElement("span", { className: "sdlg-claim-wo is-dummy", title: "WO Real belum diinfo cabang. Sistem menyediakan WO Dummy otomatis untuk upload SDLG Portal." }, "WO Dummy: " + dummyWo);\n'
        '                                return null;\n'
        '                            })(),',
    ),
    # 8) Claim Detail View: label WO/SO (Real) + add read-only WO Dummy (Auto) row right below
    (
        '                        { key: "dealer_wo_so", label: "WO/SO", mono: true },',
        '                        { key: "dealer_wo_so", label: "WO/SO (Real)", mono: true },\n'
        '                        { key: "__wo_dummy_auto", label: "WO Dummy (Auto)", mono: true, readOnly: true, displayValue: (() => { const d = (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(detail) : ""; return d || "—"; })(), suffix: String(detail.dealer_wo_so || detail.wo_so || "").trim() ? " · Standby (WO Real terisi)" : " · Aktif untuk Upload" },',
    ),
    (
        '                            canEdit: isAdmin,',
        '                            canEdit: isAdmin && !meta.readOnly,',
    ),
    # 9) Claim Edit Form: clarify label WO/SO (Real)
    (
        '                                        ["dealer_wo_so", "WO/SO", "text", { mono: true }],',
        '                                        ["dealer_wo_so", "WO/SO (Real)", "text", { mono: true }],',
    ),
    # 10) New Claim (Paste & Parse) preview: show Auto WO Dummy badge + row when WO Real is empty
    (
        '                    React.createElement("span", { style: { fontSize: 12, color: parsed.dealerWoSo ? "#166534" : "#a16207", padding: "5px 9px", border: "1px solid #e2e8f0", borderRadius: 8, background: "#fff" } }, parsed.dealerWoSo ? "WO: " + parsed.dealerWoSo : "WO belum tersedia"),',
        '                    React.createElement("span", { style: { fontSize: 12, color: parsed.dealerWoSo ? "#166534" : "#b45309", padding: "5px 9px", border: parsed.dealerWoSo ? "1px solid #bbf7d0" : "1px solid #fcd34d", borderRadius: 8, background: parsed.dealerWoSo ? "#f0fdf4" : "#fffbeb", fontWeight: 700 } }, parsed.dealerWoSo ? "WO Real: " + parsed.dealerWoSo : ("WO Real kosong · Auto Dummy: " + ((typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(parsed) : "WOD-AUTO"))),',
    ),
    (
        '                    React.createElement(Row, { label: "Dealer WO/SO", value: parsed.dealerWoSo, mono: true }),',
        '                    React.createElement(Row, { label: "Dealer WO/SO (Real)", value: parsed.dealerWoSo, mono: true }),\n'
        '                    React.createElement(Row, { label: "WO Dummy (Auto)", value: (typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(parsed) : "", suffix: parsed.dealerWoSo ? " · Standby (WO Real terisi)" : " · Otomatis dipakai saat upload jika WO Real kosong", mono: true }),',
    ),
    # 11) Excel Export: add WO Dummy (Auto) & WO Status right after Dealer WO/SO
    (
        '            "Claim ID", "Claim Status", "Repair Status", "Dealer WO/SO", "Model",',
        '            "Claim ID", "Claim Status", "Repair Status", "Dealer WO/SO", "WO Dummy (Auto)", "WO Status", "Model",',
    ),
    (
        '                cleanText(c.dealer_wo_so || c.wo_so),\n                cleanText(c.model),',
        '                cleanText(c.dealer_wo_so || c.wo_so),\n'
        '                cleanText((typeof window !== "undefined" && window.SDLGInputClaimLock && typeof window.SDLGInputClaimLock.generateDummyWo === "function") ? window.SDLGInputClaimLock.generateDummyWo(c) : ""),\n'
        '                cleanText(c.dealer_wo_so || c.wo_so) ? "Real" : "Dummy",\n'
        '                cleanText(c.model),',
    ),
])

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
    subprocess.run([sys.executable, str(bundler), str(styles_dir)], check=True)

index_target = target.parent / "index.html"
if index_target.exists():
    idx_html = index_target.read_text(encoding="utf-8", errors="replace")
    idx_applied = 0
    if "Content-Security-Policy" not in idx_html:
        old_m = '<meta http-equiv="X-Content-Type-Options" content="nosniff" />'
        if old_m in idx_html:
            idx_html = idx_html.replace(
                old_m,
                old_m + f'\n  <meta http-equiv="Content-Security-Policy" content="{CSP}" />',
                1,
            )
            idx_applied += 1
    if 'frqvelcreczmnofldrga.supabase.co" crossorigin' not in idx_html:
        old_p = '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        if old_p in idx_html:
            idx_html = idx_html.replace(
                old_p,
                old_p
                + '\n  <link rel="preconnect" href="https://frqvelcreczmnofldrga.supabase.co" crossorigin>'
                + '\n  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>'
                + '\n  <link rel="prefetch" href="./app.html" />',
                1,
            )
            idx_applied += 1
    if "background-size: 32px 32px;" in idx_html:
        idx_html = idx_html.replace("background-size: 32px 32px;", "background-size: 24px 24px;", 1)
        idx_applied += 1
    if idx_applied:
        index_target.write_text(idx_html, encoding="utf-8")
        print(f"Security, preconnect & 24px grid applied to {index_target}: {idx_applied} update(s)")
