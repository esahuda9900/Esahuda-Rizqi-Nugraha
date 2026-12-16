#!/usr/bin/env python3
"""Fixes Excel (.xlsx/.xls/.csv) upload & parsing in app.html.

Root cause:
1. SheetJS (window.XLSX) is lazy-loaded via window.SDLG_LOAD_XLSX().
2. At boot time, `const sdlgXLSX = window.XLSX || new Proxy(...)` permanently bound
   sdlgXLSX to an error-throwing Proxy because window.XLSX was still undefined.
3. handleExcelFile() and handleLegacyDealerClaimImport() never awaited
   window.SDLG_LOAD_XLSX(), causing 100% of Excel uploads to fail immediately.

This patch:
- Adds jsDelivr fallback CDN + clean retry reset to window.SDLG_LOAD_XLSX().
- Makes sdlgXLSX a dynamic Proxy delegating to window.XLSX at call time.
- Awaits window.SDLG_LOAD_XLSX() in handleExcelFile() & handleLegacyDealerClaimImport().
- Uses dateNF: "dd-mmm-yyyy" so Excel dates never turn into raw serial numbers.
- Resets file input value after selection so re-uploading the same file works.
"""
from pathlib import Path
import sys

target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("_site/app.html")
if not target.exists():
    raise SystemExit(f"Target not found: {target}")

app = target.read_text(encoding="utf-8")
applied = 0

if "__SDLG_EXCEL_LAZY_FIX_V1__" in app:
    print(f"Excel upload fix already applied to {target}")
    raise SystemExit(0)

replacements = [
    # 1) Upgrade window.SDLG_LOAD_XLSX with automatic jsDelivr fallback + retry reset
    (
        "window.SDLG_LOAD_XLSX = function () {\n"
        "  if (window.XLSX) return Promise.resolve(window.XLSX);\n"
        "  if (window.__sdlgXlsxLoading) return window.__sdlgXlsxLoading;\n"
        "  window.__sdlgXlsxLoading = new Promise(function (resolve, reject) {\n"
        "    var s = document.createElement('script');\n"
        "    s.src = 'https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js';\n"
        "    s.async = true;\n"
        "    s.onload = function () { resolve(window.XLSX); };\n"
        "    s.onerror = function () { reject(new Error('Failed to load SheetJS')); };\n"
        "    document.head.appendChild(s);\n"
        "  });\n"
        "  return window.__sdlgXlsxLoading;\n"
        "};",
        "/* __SDLG_EXCEL_LAZY_FIX_V1__ */\n"
        "window.SDLG_LOAD_XLSX = function () {\n"
        "  if (window.XLSX) return Promise.resolve(window.XLSX);\n"
        "  if (window.__sdlgXlsxLoading) return window.__sdlgXlsxLoading;\n"
        "  var urls = [\n"
        "    'https://cdn.sheetjs.com/xlsx-0.20.3/package/dist/xlsx.full.min.js',\n"
        "    'https://cdn.jsdelivr.net/npm/xlsx@0.18.5/dist/xlsx.full.min.js'\n"
        "  ];\n"
        "  window.__sdlgXlsxLoading = new Promise(function (resolve, reject) {\n"
        "    var idx = 0;\n"
        "    function tryNext() {\n"
        "      if (window.XLSX) { resolve(window.XLSX); return; }\n"
        "      if (idx >= urls.length) {\n"
        "        window.__sdlgXlsxLoading = null;\n"
        "        reject(new Error('Gagal memuat library SheetJS dari CDN. Periksa koneksi internet lalu coba lagi.'));\n"
        "        return;\n"
        "      }\n"
        "      var s = document.createElement('script');\n"
        "      s.src = urls[idx++];\n"
        "      s.async = true;\n"
        "      s.onload = function () {\n"
        "        if (window.XLSX) resolve(window.XLSX);\n"
        "        else tryNext();\n"
        "      };\n"
        "      s.onerror = function () { tryNext(); };\n"
        "      document.head.appendChild(s);\n"
        "    }\n"
        "    tryNext();\n"
        "  });\n"
        "  return window.__sdlgXlsxLoading;\n"
        "};",
    ),
    # 2) Dynamic sdlgXLSX Proxy (reads window.XLSX dynamically after lazy-load completes)
    (
        'const sdlgXLSX = window.XLSX || new Proxy({}, { get(){ throw new Error("Fitur Excel belum tersedia: SheetJS gagal dimuat."); } });',
        'const sdlgXLSX = new Proxy({}, { get(_t, prop){ if (window.XLSX) return window.XLSX[prop]; throw new Error("Fitur Excel sedang dimuat atau SheetJS gagal dimuat."); } });',
    ),
    # 3) Await window.SDLG_LOAD_XLSX() in handleLegacyDealerClaimImport
    (
        '            const buf = await file.arrayBuffer();\n'
        '            const wb = sdlgXLSX.read(buf, { type: "array", cellDates: true });',
        '            const xlsxLib = window.XLSX || (typeof window.SDLG_LOAD_XLSX === "function" ? await window.SDLG_LOAD_XLSX() : null);\n'
        '            if (!xlsxLib) throw new Error("Library SheetJS gagal dimuat.");\n'
        '            const buf = await file.arrayBuffer();\n'
        '            const wb = xlsxLib.read(buf, { type: "array", cellDates: true });',
    ),
    # 4) Await window.SDLG_LOAD_XLSX() + clean date formatting in handleExcelFile
    (
        '        try {\n'
        '            const buf = await file.arrayBuffer();\n'
        '            const wb = sdlgXLSX.read(buf, { type: "array" });\n'
        '            const text = wb.SheetNames.map(name => {\n'
        '                const ws = wb.Sheets[name];\n'
        '                return "[SHEET: " + name + "]\\n" + sdlgXLSX.utils.sheet_to_csv(ws, { FS: "\\t" });\n'
        '            }).join("\\n\\n");',
        '        try {\n'
        '            const xlsxLib = window.XLSX || (typeof window.SDLG_LOAD_XLSX === "function" ? await window.SDLG_LOAD_XLSX() : null);\n'
        '            if (!xlsxLib) throw new Error("Library SheetJS gagal dimuat.");\n'
        '            const buf = await file.arrayBuffer();\n'
        '            const wb = xlsxLib.read(buf, { type: "array", cellDates: true });\n'
        '            const text = wb.SheetNames.map(name => {\n'
        '                const ws = wb.Sheets[name];\n'
        '                return "[SHEET: " + name + "]\\n" + xlsxLib.utils.sheet_to_csv(ws, { FS: "\\t", dateNF: "dd-mmm-yyyy" });\n'
        '            }).join("\\n\\n");',
    ),
    # 5) Clear file input value after selection so uploading the same file twice still triggers onChange
    (
        'React.createElement("input", { type: "file", accept: ".xlsx,.xls,.csv", disabled: parsing, onChange: (e) => handleExcelFile(e.target.files?.[0]) }),',
        'React.createElement("input", { type: "file", accept: ".xlsx,.xls,.csv", disabled: parsing, onChange: (e) => { const f = e.target.files?.[0]; e.target.value = ""; handleExcelFile(f); } }),',
    ),
]

for old, new in replacements:
    if old not in app:
        raise SystemExit(f"Expected anchor not found in {target}: {old[:90]!r}")
    app = app.replace(old, new, 1)
    applied += 1

target.write_text(app, encoding="utf-8")
print(f"Excel upload fix applied to {target}: {applied} update(s)")
