#!/usr/bin/env python3
"""Injects inline Sparepart Price & Currency Editor on SDLG Input (Replacement Record Details)
connected directly to Supabase via update_sdlg_claim with live recalculation,
CNY/USD/IDR currency switcher, historical DB reference price suggestions,
and instant React state sync.
"""
from pathlib import Path
import sys

target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("_site/app.html")
if not target.exists():
    raise SystemExit(f"Target not found: {target}")

app = target.read_text(encoding="utf-8")
applied = 0

if 'id="sdlg-part-price-editor-css"' in app and "handleSavePartPrices" in app:
    print(f"Part price editor already applied to {target}")
    raise SystemExit(0)

replacements = [
    # 0) Inject clean scoped CSS right before </head>
    (
        "</head>",
        '<style id="sdlg-part-price-editor-css">'
        ".sdlg-parts-edit-header{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:12px}"
        ".sdlg-parts-edit-actions{display:flex;align-items:center;gap:8px;flex-wrap:wrap}"
        ".sdlg-currency-switch{display:inline-flex;align-items:center;gap:2px;padding:2px;border-radius:8px;background:#f1f5f9;border:1px solid #cbd5e1}"
        ".sdlg-currency-opt{border:0;background:transparent;color:#475569;font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:10.5px;font-weight:800;padding:3px 8px;border-radius:6px;cursor:pointer;line-height:1.2;transition:background-color 120ms ease,color 120ms ease}"
        ".sdlg-currency-opt:hover:not(.is-active):not(:disabled){background:#e2e8f0;color:#0f172a}"
        ".sdlg-currency-opt.is-active{background:#0f172a;color:#fff;box-shadow:0 1px 2px rgba(15,23,42,0.18)}"
        ".sdlg-currency-opt:disabled{opacity:0.55;cursor:not-allowed}"
        ".sdlg-parts-status-pill{display:inline-flex;align-items:center;padding:3px 9px;border-radius:999px;font-size:10.5px;font-weight:700}"
        ".sdlg-parts-status-pill.is-dirty{background:#fffbeb;border:1px solid #fcd34d;color:#b45309}"
        ".sdlg-parts-status-pill.is-saved{background:#f0fdf4;border:1px solid #bbf7d0;color:#166534}"
        ".sdlg-part-price-input{width:118px;box-sizing:border-box;padding:6px 9px;border:1px solid #cbd5e1;border-radius:7px;background:#fff;color:#0f172a;font-family:ui-monospace,SFMono-Regular,Menlo,Monaco,Consolas,monospace;font-size:12px;font-weight:700;text-align:right;outline:none;transition:border-color 140ms ease,box-shadow 140ms ease,background-color 140ms ease}"
        ".sdlg-part-price-input:focus{border-color:#d97706;box-shadow:0 0 0 3px rgba(245,158,11,0.22)}"
        ".sdlg-part-price-input.is-zero{border-color:#fbbf24;background:#fffbeb}"
        ".sdlg-part-price-input.is-dirty{border-color:#d97706;background:#fefce8}"
        ".sdlg-part-price-ref-btn{display:inline-flex;align-items:center;gap:4px;margin-top:4px;padding:2px 6px;border:1px dashed #cbd5e1;border-radius:5px;background:#f8fafc;color:#475569;font-size:10px;font-weight:600;cursor:pointer;white-space:nowrap}"
        ".sdlg-part-price-ref-btn:hover{border-color:#d97706;background:#fffbeb;color:#92400e}"
        ".sdlg-parts-save-btn{padding:7px 14px;border-radius:8px;border:1px solid #0f172a;background:#0f172a;color:#fff;font-size:11.5px;font-weight:800;cursor:pointer;white-space:nowrap}"
        ".sdlg-parts-save-btn:hover:not(:disabled){background:#1e293b;border-color:#1e293b}"
        ".sdlg-parts-save-btn:disabled{opacity:0.48;cursor:not-allowed}"
        ".sdlg-parts-reset-btn{padding:7px 11px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;color:#334155;font-size:11.5px;font-weight:700;cursor:pointer}"
        ".sdlg-parts-reset-btn:hover:not(:disabled){background:#f8fafc;border-color:#94a3b8}"
        "</style>\n</head>",
    ),
    # 1) Pass onClaimUpdated from App() into SDLGPortalInputPage
    (
        '        tab === "sdlginput" && isAdmin && (React.createElement(SDLGPortalInputPage, { claims, selectedClaimId: sdlgInputClaimId, onSelectClaim: selectSdlgInputClaim, onBack: () => setTab("list"), onNotify: showToast, claimsLoading: loading })),',
        '        tab === "sdlginput" && isAdmin && (React.createElement(SDLGPortalInputPage, { claims, selectedClaimId: sdlgInputClaimId, onSelectClaim: selectSdlgInputClaim, onBack: () => setTab("list"), onNotify: showToast, claimsLoading: loading, onClaimUpdated: (updatedRow) => { if (!updatedRow || !updatedRow.claim_id) return; const norm = (typeof SDLG_DATA_MODEL !== "undefined" && typeof SDLG_DATA_MODEL.normalizeClaim === "function") ? (SDLG_DATA_MODEL.normalizeClaim(updatedRow) || updatedRow) : updatedRow; setClaims(prev => prev.map(c => String(c.claim_id) === String(norm.claim_id) ? norm : c)); } })),',
    ),
    # 2) Accept onClaimUpdated prop + add inline part price & currency state inside SDLGPortalInputPage
    (
        'function SDLGPortalInputPage({ claims, selectedClaimId, onSelectClaim, onBack, onNotify, claimsLoading }) {',
        'function SDLGPortalInputPage({ claims, selectedClaimId, onSelectClaim, onBack, onNotify, claimsLoading, onClaimUpdated }) {\n'
        '    const [partPriceDrafts, setPartPriceDrafts] = useState({});\n'
        '    const [currencyDraft, setCurrencyDraft] = useState("");\n'
        '    const [partPriceSaving, setPartPriceSaving] = useState(false);\n'
        '    const [partPriceError, setPartPriceError] = useState("");\n'
        '    const [partPriceSavedAt, setPartPriceSavedAt] = useState("");\n'
        '    const [copiedKey, setCopiedKey] = useState("");',
    ),
    # 3) Reset drafts when switching claims or after server update
    (
        '    const [claimSearch, setClaimSearch] = useState("");',
        '    const [claimSearch, setClaimSearch] = useState("");\n'
        '    useEffect(() => {\n'
        '        setPartPriceDrafts({});\n'
        '        setCurrencyDraft("");\n'
        '        setPartPriceError("");\n'
        '        setPartPriceSavedAt("");\n'
        '    }, [selectedClaim?.claim_id, selectedClaim?.last_updated]);',
    ),
    # 4) Move Replacement Record Details, Other Cost Details, and footer out of dangerouslySetInnerHTML
    (
        '      <div style="background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:16px;margin-bottom:14px"><div class="eyebrow">Dealer Portal</div><div style="font-size:16px;font-weight:800;color:#0f172a;margin-bottom:4px">Replacement Record Details</div><div style="font-size:11px;color:#64748b;margin-bottom:12px">${parts.length} part dari claim. Semua row source dipertahankan.</div>${parts.length ? `<div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:11px"><thead><tr>${["#","Failure Part","Replace Part","Description","Qty","Unit Price","Amount","Copy"].map(h => `<th style="text-align:left;padding:8px;border-bottom:1px solid #e2e8f0;color:#64748b;white-space:nowrap">${h}</th>`).join("")}</tr></thead><tbody>${partsRows}</tbody></table></div>` : `<div style="color:#94a3b8;font-size:12px">Belum ada part.</div>`}</div>\n'
        '      <div style="background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:16px;margin-bottom:14px"><div class="eyebrow">Dealer Portal</div><div style="font-size:16px;font-weight:800;color:#0f172a;margin-bottom:4px">Other Cost Details</div><div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px">${fieldHtml("labourAmount","Labour Amount",fmt2(portalFin.labourAmount),false,false)}${fieldHtml("mileageAmount","Mileage Amount",fmt2(portalFin.mileageAmount),false,false)}${fieldHtml("otherAmount","Other Amount",fmt2(portalFin.otherAmount),false,false)}${fieldHtml("totalAmount","Total Amount Claimed",fmt2(portalFin.totalAmount),false,false)}</div></div>\n'
        '      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap"><div style="font-size:11px;color:#64748b">Skema extended berlaku untuk unit dengan Bill of Lading Date tahun 2026 (pengiriman China → Indonesia). Arrival Date adalah tanggal tiba unit ke yard dealer ITR.</div><a href="https://crm.sdlg.com/main.aspx?appid=2097e5d7-73ca-4f97-aae3-94c5e34bea39&forceUCI=1&pagetype=entityrecord&etn=new_srv_workorder" target="_blank" rel="noreferrer" class="primary-btn" style="text-decoration:none">↗ Buka Dealer Portal</a></div>`;',
        '`;\n'
        '\n'
        '    const rawStoredCurrency = String(selectedClaim.currency || "").trim().toUpperCase();\n'
        '    const fallbackCurrency = (typeof effectiveClaimCurrency === "function" ? effectiveClaimCurrency(selectedClaim) : "CNY") || "CNY";\n'
        '    const storedClaimCurrency = ["USD", "CNY", "IDR"].includes(rawStoredCurrency)\n'
        '        ? rawStoredCurrency\n'
        '        : (["USD", "CNY", "IDR"].includes(fallbackCurrency) ? fallbackCurrency : "CNY");\n'
        '    const claimCurrency = currencyDraft || storedClaimCurrency;\n'
        '    const isCurrencyDirty = Boolean(currencyDraft && currencyDraft !== storedClaimCurrency);\n'
        '    const parsePriceValue = (raw) => {\n'
        '        const s = String(raw ?? "").trim();\n'
        '        if (!s) return 0;\n'
        '        let cleaned = s.replace(/[^0-9.,-]/g, "");\n'
        '        if (!cleaned) return null;\n'
        '        const hasDot = cleaned.includes(".");\n'
        '        const hasComma = cleaned.includes(",");\n'
        '        if (hasDot && hasComma) {\n'
        '            cleaned = cleaned.lastIndexOf(",") > cleaned.lastIndexOf(".")\n'
        '                ? cleaned.replace(/\\./g, "").replace(",", ".")\n'
        '                : cleaned.replace(/,/g, "");\n'
        '        } else if (hasComma) {\n'
        '            cleaned = cleaned.replace(",", ".");\n'
        '        }\n'
        '        const n = Number(cleaned);\n'
        '        return Number.isFinite(n) ? n : null;\n'
        '    };\n'
        '    const copyInlineText = async (key, text) => {\n'
        '        try { await navigator.clipboard.writeText(String(text ?? "")); }\n'
        '        catch {\n'
        '            const ta = document.createElement("textarea");\n'
        '            ta.value = String(text ?? "");\n'
        '            document.body.appendChild(ta); ta.select(); document.execCommand("copy"); document.body.removeChild(ta);\n'
        '        }\n'
        '        setCopiedKey(key);\n'
        '        setTimeout(() => { setCopiedKey(prev => prev === key ? "" : prev); }, 1200);\n'
        '    };\n'
        '    const findRefPartPrice = (partNo) => {\n'
        '        const target = String(partNo || "").trim().toUpperCase();\n'
        '        if (!target || !Array.isArray(claims)) return null;\n'
        '        let fallback = null;\n'
        '        for (let ci = 0; ci < claims.length; ci++) {\n'
        '            const c = claims[ci];\n'
        '            if (!c || c.archived_at || String(c.claim_id) === String(selectedClaim.claim_id)) continue;\n'
        '            const cParts = Array.isArray(c.parts) ? c.parts : [];\n'
        '            for (let pi = 0; pi < cParts.length; pi++) {\n'
        '                const cp = cParts[pi];\n'
        '                const p1 = String(cp?.failurePartNo || cp?.failure_part_no || "").trim().toUpperCase();\n'
        '                const p2 = String(cp?.replacementPartNo || cp?.replacement_part_no || "").trim().toUpperCase();\n'
        '                if (p1 !== target && p2 !== target) continue;\n'
        '                const up = numOrNull(cp?.unitPrice ?? cp?.unit_price);\n'
        '                if (up != null && up > 0) {\n'
        '                    const cur = (typeof effectiveClaimCurrency === "function" ? effectiveClaimCurrency(c) : (c.currency || "CNY")) || "CNY";\n'
        '                    const hit = { price: roundMoney(up), currency: cur, claimId: c.claim_id };\n'
        '                    if (cur === claimCurrency) return hit;\n'
        '                    if (!fallback) fallback = hit;\n'
        '                }\n'
        '            }\n'
        '        }\n'
        '        return fallback;\n'
        '    };\n'
        '    const editablePartRows = parts.map((p, i) => {\n'
        '        const failure = p.failure_part_no || p.failurePartNo || "";\n'
        '        const replace = p.replacement_part_no || p.replacementPartNo || "";\n'
        '        const desc = p.description || "";\n'
        '        const qtyVal = numOrNull(p.quantity ?? p.qty);\n'
        '        const qtyDisplay = p.quantity ?? p.qty ?? "";\n'
        '        const storedUnitPrice = numOrNull(p.unit_price ?? p.unitPrice) ?? 0;\n'
        '        const hasDraft = Object.prototype.hasOwnProperty.call(partPriceDrafts, i);\n'
        '        const inputValue = hasDraft ? partPriceDrafts[i] : String(storedUnitPrice);\n'
        '        const parsedPrice = parsePriceValue(inputValue);\n'
        '        const effectiveUnitPrice = parsedPrice != null && parsedPrice >= 0 ? roundMoney(parsedPrice) : storedUnitPrice;\n'
        '        const effectiveAmount = qtyVal != null ? roundMoney(qtyVal * effectiveUnitPrice) : roundMoney(numOrNull(p.amount) || 0);\n'
        '        const isDirty = hasDraft && (parsedPrice == null || Math.abs(effectiveUnitPrice - roundMoney(storedUnitPrice)) > 0.001);\n'
        '        const refHit = effectiveUnitPrice === 0 ? findRefPartPrice(replace || failure) : null;\n'
        '        const copyLine = `${i + 1}\\t${failure}\\t${replace}\\t${desc}\\t${qtyDisplay}\\t${fmt2(effectiveUnitPrice)}\\t${fmt2(effectiveAmount)}`;\n'
        '        return { idx: i, raw: p, failure, replace, desc, qtyVal, qtyDisplay, storedUnitPrice, inputValue, parsedPrice, effectiveUnitPrice, effectiveAmount, isDirty, refHit, copyLine };\n'
        '    });\n'
        '    const hasPartPriceChanges = isCurrencyDirty || editablePartRows.some(r => r.isDirty);\n'
        '    const livePartsTotal = parts.length ? roundMoney(editablePartRows.reduce((acc, r) => acc + r.effectiveAmount, 0)) : portalFin.partsTotal;\n'
        '    const liveTotalAmount = roundMoney(livePartsTotal + portalFin.labourAmount + portalFin.mileageAmount + portalFin.otherAmount);\n'
        '    const handleSavePartPrices = async () => {\n'
        '        if (partPriceSaving || (!parts.length && !isCurrencyDirty)) return;\n'
        '        const invalidRow = editablePartRows.find(r => r.parsedPrice == null || r.parsedPrice < 0);\n'
        '        if (invalidRow) {\n'
        '            const msg = `Harga sparepart baris #${invalidRow.idx + 1} tidak valid. Masukkan angka >= 0.`;\n'
        '            setPartPriceError(msg);\n'
        '            if (typeof onNotify === "function") onNotify(msg);\n'
        '            return;\n'
        '        }\n'
        '        setPartPriceSaving(true);\n'
        '        setPartPriceError("");\n'
        '        try {\n'
        '            const nextParts = editablePartRows.map(r => {\n'
        '                const clone = { ...r.raw, unitPrice: r.effectiveUnitPrice, amount: r.effectiveAmount };\n'
        '                if (Object.prototype.hasOwnProperty.call(clone, "unit_price")) clone.unit_price = r.effectiveUnitPrice;\n'
        '                return clone;\n'
        '            });\n'
        '            const nowIso = new Date().toISOString();\n'
        '            const payload = {\n'
        '                currency: claimCurrency,\n'
        '                parts: nextParts,\n'
        '                parts_total: livePartsTotal,\n'
        '                total_amount: liveTotalAmount,\n'
        '                last_updated: nowIso,\n'
        '                _expected_last_updated: selectedClaim.last_updated || null\n'
        '            };\n'
        '            if (typeof SDLG_USE_CASES !== "undefined" && SDLG_USE_CASES?.UpdateClaimRecord?.execute) {\n'
        '                await SDLG_USE_CASES.UpdateClaimRecord.execute({\n'
        '                    claimId: selectedClaim.claim_id,\n'
        '                    claim: payload,\n'
        '                    statusHistory: []\n'
        '                });\n'
        '            } else if (typeof sdlgSupabase !== "undefined" && sdlgSupabase?.rpc) {\n'
        '                const { error } = await sdlgSupabase.rpc("update_sdlg_claim", {\n'
        '                    p_claim_id: selectedClaim.claim_id,\n'
        '                    p_claim: payload,\n'
        '                    p_status_history: []\n'
        '                });\n'
        '                if (error) throw error;\n'
        '            } else {\n'
        '                throw new Error("Koneksi Supabase tidak tersedia.");\n'
        '            }\n'
        '            let savedRow = null;\n'
        '            if (typeof sdlgSupabase !== "undefined" && sdlgSupabase?.from) {\n'
        '                try {\n'
        '                    const { data } = await sdlgSupabase.from("claims").select("*").eq("claim_id", selectedClaim.claim_id).maybeSingle();\n'
        '                    if (data) savedRow = data;\n'
        '                } catch (_) {}\n'
        '            }\n'
        '            if (typeof onClaimUpdated === "function") {\n'
        '                onClaimUpdated(savedRow || { ...selectedClaim, currency: claimCurrency, parts: nextParts, parts_total: livePartsTotal, total_amount: liveTotalAmount, last_updated: nowIso });\n'
        '            }\n'
        '            setPartPriceDrafts({});\n'
        '            setCurrencyDraft("");\n'
        '            const t = new Date();\n'
        '            setPartPriceSavedAt(`${String(t.getHours()).padStart(2, "0")}:${String(t.getMinutes()).padStart(2, "0")}:${String(t.getSeconds()).padStart(2, "0")}`);\n'
        '            if (typeof onNotify === "function") onNotify(`Harga & mata uang tersimpan ke Supabase (Parts Total: ${claimCurrency} ${fmt2(livePartsTotal)} | Total Claim: ${claimCurrency} ${fmt2(liveTotalAmount)})`);\n'
        '        } catch (e) {\n'
        '            const msg = (e?.code === "40001" || e?.code === "PT409" || e?.status === 409)\n'
        '                ? "Klaim sudah berubah di tab/user lain. Muat ulang halaman sebelum menyimpan ulang."\n'
        '                : e?.code === "42501"\n'
        '                    ? "Akses ditolak: akun ini tidak memiliki izin edit klaim di database."\n'
        '                    : ("Gagal menyimpan harga sparepart ke Supabase: " + (e?.message || "Server error"));\n'
        '            setPartPriceError(msg);\n'
        '            if (typeof onNotify === "function") onNotify(msg);\n'
        '        } finally {\n'
        '            setPartPriceSaving(false);\n'
        '        }\n'
        '    };\n'
        '    const otherCostFields = [\n'
        '        { key: "labourAmount", label: "Labour Amount", value: fmt2(portalFin.labourAmount) },\n'
        '        { key: "mileageAmount", label: "Mileage Amount", value: fmt2(portalFin.mileageAmount) },\n'
        '        { key: "otherAmount", label: "Other Amount", value: fmt2(portalFin.otherAmount) },\n'
        '        { key: "totalAmount", label: "Total Amount Claimed", value: fmt2(liveTotalAmount) }\n'
        '    ];',
    ),
    # 5) Render interactive Replacement Record Details + Currency Switcher + Other Cost Details + footer
    (
        '        React.createElement("div", { dangerouslySetInnerHTML: { __html: html } }));',
        '        React.createElement("div", { dangerouslySetInnerHTML: { __html: html } }),\n'
        '        React.createElement("div", { style: { background: "#fff", border: "1px solid #e2e8f0", borderRadius: 14, padding: 16, marginBottom: 14 } },\n'
        '            React.createElement("div", { className: "sdlg-parts-edit-header" },\n'
        '                React.createElement("div", null,\n'
        '                    React.createElement("div", { className: "eyebrow" }, "Dealer Portal"),\n'
        '                    React.createElement("div", { style: { fontSize: 16, fontWeight: 800, color: "#0f172a", marginBottom: 4, display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" } },\n'
        '                        "Replacement Record Details",\n'
        '                        React.createElement("div", { className: "sdlg-currency-switch", role: "group", "aria-label": "Pilih Mata Uang Klaim" },\n'
        '                            ["CNY", "USD", "IDR"].map(cur =>\n'
        '                                React.createElement("button", {\n'
        '                                    key: cur,\n'
        '                                    type: "button",\n'
        '                                    disabled: partPriceSaving,\n'
        '                                    className: "sdlg-currency-opt" + (claimCurrency === cur ? " is-active" : ""),\n'
        '                                    title: `Ganti mata uang klaim ke ${cur}`,\n'
        '                                    onClick: () => { setPartPriceError(""); setCurrencyDraft(cur === storedClaimCurrency ? "" : cur); }\n'
        '                                }, cur))),\n'
        '                        hasPartPriceChanges\n'
        '                            ? React.createElement("span", { className: "sdlg-parts-status-pill is-dirty" }, "Belum disimpan")\n'
        '                            : (partPriceSavedAt ? React.createElement("span", { className: "sdlg-parts-status-pill is-saved" }, `Tersimpan ${partPriceSavedAt}`) : null)),\n'
        '                    React.createElement("div", { style: { fontSize: 12.5, color: "#475569" } }, `${parts.length} part dari claim. Pilih mata uang (CNY/USD/IDR) & edit Unit Price langsung di tabel lalu klik Simpan Harga ke DB (atau tekan Enter).`)),\n'
        '                (parts.length > 0 || isCurrencyDirty) && React.createElement("div", { className: "sdlg-parts-edit-actions" },\n'
        '                    hasPartPriceChanges && React.createElement("button", { type: "button", className: "sdlg-parts-reset-btn", disabled: partPriceSaving, onClick: () => { setPartPriceDrafts({}); setCurrencyDraft(""); setPartPriceError(""); } }, "Reset"),\n'
        '                    React.createElement("button", { type: "button", className: "sdlg-parts-save-btn", disabled: !hasPartPriceChanges || partPriceSaving, onClick: handleSavePartPrices }, partPriceSaving ? "Menyimpan..." : "Simpan Harga ke DB"))),\n'
        '            partPriceError && React.createElement("div", { role: "alert", style: { marginBottom: 10, padding: "9px 12px", borderRadius: 9, background: "#fef2f2", border: "1px solid #fecaca", color: "#991b1b", fontSize: 11.5, fontWeight: 700 } }, partPriceError),\n'
        '            parts.length ? React.createElement("div", { style: { overflowX: "auto" } },\n'
        '                React.createElement("table", { style: { width: "100%", borderCollapse: "collapse", fontSize: 13 } },\n'
        '                    React.createElement("thead", null,\n'
        '                        React.createElement("tr", null,\n'
        '                            ["#", "Failure Part", "Replace Part", "Description", "Qty", `Unit Price (${claimCurrency})`, "Amount", "Copy"].map((h, hi) =>\n'
        '                                React.createElement("th", { key: hi, style: { textAlign: hi === 5 || hi === 6 ? "right" : "left", padding: 8, borderBottom: "1px solid #e2e8f0", color: "#64748b", whiteSpace: "nowrap" } }, h)))),\n'
        '                    React.createElement("tbody", null,\n'
        '                        editablePartRows.map(r =>\n'
        '                            React.createElement("tr", { key: r.idx, "data-sdlg-part": r.copyLine },\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9" } }, r.idx + 1),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9", fontFamily: "var(--sdlg-font-mono)", fontWeight: 600 } }, r.failure || "-"),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9", fontFamily: "var(--sdlg-font-mono)", fontWeight: 600 } }, r.replace || "-"),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9" } }, r.desc || "-"),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9", fontWeight: 700 } }, r.qtyDisplay === "" ? "-" : r.qtyDisplay),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9", textAlign: "right" } },\n'
        '                                    React.createElement("div", { style: { display: "inline-flex", flexDirection: "column", alignItems: "flex-end" } },\n'
        '                                        React.createElement("input", {\n'
        '                                            type: "text",\n'
        '                                            inputMode: "decimal",\n'
        '                                            "aria-label": `Unit Price ${r.replace || r.failure || ("Part " + (r.idx + 1))}`,\n'
        '                                            className: "sdlg-part-price-input" + (r.isDirty ? " is-dirty" : (r.effectiveUnitPrice === 0 ? " is-zero" : "")),\n'
        '                                            value: r.inputValue,\n'
        '                                            disabled: partPriceSaving,\n'
        '                                            onFocus: e => { if (String(e.target.value).trim() === "0") e.target.select(); },\n'
        '                                            onChange: e => { const v = e.target.value; setPartPriceError(""); setPartPriceDrafts(prev => ({ ...prev, [r.idx]: v })); },\n'
        '                                            onKeyDown: e => { if (e.key === "Enter" && hasPartPriceChanges && !partPriceSaving) { e.preventDefault(); handleSavePartPrices(); } }\n'
        '                                        }),\n'
        '                                        r.refHit && React.createElement("button", {\n'
        '                                            type: "button",\n'
        '                                            className: "sdlg-part-price-ref-btn",\n'
        '                                            title: `Klik untuk isi harga referensi dari ${r.refHit.claimId}`,\n'
        '                                            onClick: () => { setPartPriceError(""); setPartPriceDrafts(prev => ({ ...prev, [r.idx]: String(r.refHit.price) })); }\n'
        '                                        }, `Ref DB: ${r.refHit.currency} ${fmt2(r.refHit.price)}`))),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9", textAlign: "right", fontFamily: "var(--sdlg-font-mono)", fontWeight: 600, color: "#0f172a" } }, fmt2(r.effectiveAmount)),\n'
        '                                React.createElement("td", { style: { padding: "8px", borderBottom: "1px solid #f1f5f9" } },\n'
        '                                    React.createElement("button", {\n'
        '                                        type: "button",\n'
        '                                        className: "sdlg-btn-copy" + (copiedKey === ("part-" + r.idx) ? " is-copied" : ""),\n'
        '                                        style: { border: "1px solid #cbd5e1", background: "#fff", borderRadius: 7, padding: "5px 9px", fontSize: 10.5, fontWeight: 800, cursor: "pointer" },\n'
        '                                        onClick: () => copyInlineText("part-" + r.idx, r.copyLine)\n'
        '                                    }, copiedKey === ("part-" + r.idx) ? "Copied" : "Copy"))))),\n'
        '                    React.createElement("tfoot", null,\n'
        '                        React.createElement("tr", { style: { background: "#f8fafc" } },\n'
        '                            React.createElement("td", { colSpan: 6, style: { padding: "9px 8px", textAlign: "right", fontWeight: 700, color: "#334155", borderTop: "1px solid #e2e8f0" } }, `PARTS TOTAL (${claimCurrency})`),\n'
        '                            React.createElement("td", { style: { padding: "9px 8px", textAlign: "right", fontFamily: "var(--sdlg-font-mono)", fontWeight: 700, color: "#0f172a", borderTop: "1px solid #e2e8f0" } }, fmt2(livePartsTotal)),\n'
        '                            React.createElement("td", { style: { padding: "9px 8px", borderTop: "1px solid #e2e8f0" } })))))\n'
        '                : React.createElement("div", { style: { color: "#94a3b8", fontSize: 12 } }, "Belum ada part.")),\n'
        '        React.createElement("div", { style: { background: "#fff", border: "1px solid #e2e8f0", borderRadius: 14, padding: 16, marginBottom: 14 } },\n'
        '            React.createElement("div", { className: "eyebrow" }, "Dealer Portal"),\n'
        '            React.createElement("div", { style: { fontSize: 16, fontWeight: 800, color: "#0f172a", marginBottom: 10 } }, "Other Cost Details"),\n'
        '            React.createElement("div", { style: { display: "grid", gridTemplateColumns: "repeat(4,minmax(0,1fr))", gap: 10 } },\n'
        '                otherCostFields.map(f =>\n'
        '                    React.createElement("div", { key: f.key, className: "sdlg-field-card", style: { border: "1px solid #e2e8f0", borderRadius: 12, padding: "14px 16px", background: "#ffffff", boxShadow: "0 1px 3px rgba(15,23,42,0.04)" } },\n'
        '                        React.createElement("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12, marginBottom: 8 } },\n'
        '                            React.createElement("label", { htmlFor: "sdlg_" + f.key, style: { fontSize: 11, fontWeight: 800, color: "#0f172a", letterSpacing: "0.04em", textTransform: "uppercase" } }, f.label),\n'
        '                            React.createElement("button", {\n'
        '                                type: "button",\n'
        '                                className: "sdlg-btn-copy" + (copiedKey === ("cost-" + f.key) ? " is-copied" : ""),\n'
        '                                style: { border: "1px solid #bfdbfe", background: "#eff6ff", color: "#2563eb", borderRadius: 8, padding: "6px 14px", fontSize: 12, fontWeight: 700, cursor: "pointer" },\n'
        '                                onClick: () => copyInlineText("cost-" + f.key, f.value)\n'
        '                            }, copiedKey === ("cost-" + f.key) ? "Copied" : "Copy")),\n'
        '                        React.createElement("input", {\n'
        '                            id: "sdlg_" + f.key,\n'
        '                            "data-sdlg-field": "",\n'
        '                            "data-label": f.label,\n'
        '                            type: "text",\n'
        '                            readOnly: true,\n'
        '                            value: f.value,\n'
        '                            style: { width: "100%", boxSizing: "border-box", border: "1px solid #cbd5e1", borderRadius: 10, padding: "10px 14px", fontSize: 13, fontWeight: 700, background: "#f8fafc", color: "#0f172a" }\n'
        '                        }))))),\n'
        '        React.createElement("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap" } },\n'
        '            React.createElement("div", { style: { fontSize: 12.5, color: "#475569" } }, "Skema extended berlaku untuk unit dengan Bill of Lading Date tahun 2026 (pengiriman China -> Indonesia). Arrival Date adalah tanggal tiba unit ke yard dealer ITR."),\n'
        '            React.createElement("a", { href: "https://crm.sdlg.com/main.aspx?appid=2097e5d7-73ca-4f97-aae3-94c5e34bea39&forceUCI=1&pagetype=entityrecord&etn=new_srv_workorder", target: "_blank", rel: "noreferrer", className: "primary-btn", style: { textDecoration: "none" } }, "Buka Dealer Portal")));',
    ),
]

for old, new in replacements:
    if old not in app:
        raise SystemExit(f"Expected anchor not found in {target}: {old[:90]!r}")
    app = app.replace(old, new, 1)
    applied += 1

target.write_text(app, encoding="utf-8")
print(f"Part price editor applied to {target}: {applied} update(s)")
