#!/usr/bin/env python3
"""SDLG pages_prepare — liveClaim is the only portal field writer.

Do not add modules/sdlg-input-hydrate.js or sdlg-inline-enforcer.js.
Both force DOM fields on a timer and fight the React liveClaim state.
"""
from pathlib import Path
import re
import shutil
import subprocess
import sys

INDEX = Path("_site/index.html")
if not INDEX.exists():
    raise SystemExit("missing _site/index.html")
data = INDEX.read_text(encoding="utf-8", errors="replace")

# 0) Fix broken reportComplaintRaw (real newline inside /[...]/)
GOOD = (
    "const reportComplaintRaw = String((_liveR && _liveR.fault_description) || "
    "selectedClaim.fault_description || \"\").trim()"
    ".replace(/[\\r\\n]+/g, \" \").replace(/\\s{2,}/g, \" \");"
)


def _fix_broken(s):
    pat = re.compile(
        r"const reportComplaintRaw = String\((?:.|\n)*?\)\.trim\(\)"
        r"\.replace\(/\[[\r\n \t]+\]\+/g,\s*\" \""
        r"(?:\.replace\(/\\s\{2,\}/g,\s*\" \")?;",
        re.MULTILINE,
    )
    s2, n = pat.subn(lambda m: GOOD, s, count=3)
    if n:
        print("broken complaint fixed:", n)
        return s2
    s2, n2 = re.subn(
        r"\.replace\(/\[[\r\n \t]+\]\+/g,\s*\" \"",
        lambda m: ".replace(/[\\r\\n]+/g, \" \"",
        s,
    )
    if n2:
        print("lone class fixes:", n2)
    return s2


data = _fix_broken(data)

# React owns portal fields. A second DOM writer is how the flicker started.
DEAD_HYDRATE = (
    "try { if (window.SDLGInputHydrate && window.SDLGInputHydrate.apply) "
    "window.SDLGInputHydrate.apply(row); } catch (_e) {}"
)
if DEAD_HYDRATE in data:
    data = data.replace(DEAD_HYDRATE, "")
    print("removed dead SDLGInputHydrate.apply")

# 1) liveClaim
OLD_SEL = (
    "function SDLGPortalInputPage({ claims, selectedClaimId, onSelectClaim, onBack }) {\n"
    "    const selectedClaim = (claims || []).find(c => String(c.claim_id) === String(selectedClaimId)) || null;"
)
NEW_SEL = (
    "function SDLGPortalInputPage({ claims, selectedClaimId, onSelectClaim, onBack }) {\n"
    "    const fromList = (claims || []).find(c => String(c.claim_id) === String(selectedClaimId)) || null;\n"
    "    const [liveClaim, setLiveClaim] = useState(null);\n"
    "    const [liveReady, setLiveReady] = useState(false);\n"
    "    useEffect(() => {\n"
    "        let alive = true;\n"
    "        setLiveReady(false);\n"
    "        setLiveClaim(null);\n"
    "        const id = String(selectedClaimId || '').trim();\n"
    "        if (!id) { setLiveReady(true); return undefined; }\n"
    "        const client = (typeof window !== 'undefined' && window.getSdlgSupabase && window.getSdlgSupabase()) || null;\n"
    "        if (!client) { setLiveClaim(fromList); setLiveReady(true); return undefined; }\n"
    "        (async () => {\n"
    "            try {\n"
    "                const { data: row, error } = await client.from('claims').select('*').eq('claim_id', id).maybeSingle();\n"
    "                if (!alive) return;\n"
    "                if (error) { console.warn('[SDLG portal] live fetch', error); setLiveClaim(fromList); }\n"
    "                else if (row) {\n"
    "                    setLiveClaim(row);\n"
    "                    try { window.__SDLG_LIVE_CLAIM__ = row; } catch (_e) {}\n"
    "                } else { setLiveClaim(fromList); }\n"
    "            } catch (e) { if (alive) { console.warn('[SDLG portal] live fetch', e); setLiveClaim(fromList); } }\n"
    "            finally { if (alive) setLiveReady(true); }\n"
    "        })();\n"
    "        return () => { alive = false; };\n"
    "    }, [selectedClaimId]);\n"
    "    const selectedClaim = liveClaim || (liveReady ? fromList : null);"
)
if OLD_SEL in data:
    data = data.replace(OLD_SEL, NEW_SEL, 1)
    print("liveClaim: injected")
elif "setLiveClaim" in data:
    print("liveClaim: already present")
else:
    print("liveClaim: WARN not found")

# 2) year-safe repairDate
OLD_RD = "repairDate: portalDate(selectedClaim.dealer_repair_date || selectedClaim.completion_date || selectedClaim.failure_date),"
NEW_RD = (
    "repairDate: (function(){"
    "var id=String(selectedClaim.claim_id||'');"
    "var ok=function(v){if(v==null||String(v).trim()==='')return null;"
    "var fmt=portalDate(v);if(!fmt)return null;"
    "if(/19[\\/\\-]0?7[\\/\\-]2024/.test(fmt)&&id!=='0429-2024-SDLG-PFR')return null;"
    "var cy=(id.match(/-(\\d{4})-SDLG-PFR/i)||[])[1];"
    "var dy=(fmt.match(/(\\d{4})$/)||[])[1];"
    "if(cy&&dy&&Math.abs(Number(cy)-Number(dy))>1)return null;"
    "return fmt;};"
    "return ok(selectedClaim.dealer_repair_date)||ok(selectedClaim.completion_date)||ok(selectedClaim.repair_date)||ok(selectedClaim.failure_date)||'';"
    "})(),"
)
if OLD_RD in data:
    data = data.replace(OLD_RD, NEW_RD, 1)
    print("year-safe: applied")
elif "ok=function" in data:
    print("year-safe: already present")
else:
    print("year-safe: WARN not found")

# 3) machineLocation
_old_loc = 'const machineLocation = [wo, branch, customer].map(v => String(v || "").trim()).filter(Boolean).join(" ");'
if _old_loc in data:
    data = data.replace(
        _old_loc,
        'const _liveForLoc = (typeof window !== "undefined" && window.__SDLG_LIVE_CLAIM__ && selectedClaim '
        '&& window.__SDLG_LIVE_CLAIM__.claim_id === selectedClaim.claim_id) ? window.__SDLG_LIVE_CLAIM__ : selectedClaim;\n'
        '    const _woL = String((_liveForLoc && (_liveForLoc.dealer_wo_so || _liveForLoc.wo_so)) || wo || "").trim();\n'
        '    const _brL = String((_liveForLoc && _liveForLoc.branch) || branch || "").trim();\n'
        '    const _cuL = String((_liveForLoc && _liveForLoc.customer) || customer || "").trim();\n'
        '    const machineLocation = [_woL, _brL, _cuL].filter(Boolean).join(" ");',
        1,
    )
    print("machineLocation: patched")

# 4) _liveR for report
if "const _liveR =" not in data:
    _anchor = 'const reportWo = String(selectedClaim.dealer_wo_so || selectedClaim.wo_so || "").trim();'
    if _anchor in data:
        data = data.replace(
            _anchor,
            'const _liveR = (typeof window !== "undefined" && window.__SDLG_LIVE_CLAIM__ && selectedClaim '
            '&& window.__SDLG_LIVE_CLAIM__.claim_id === selectedClaim.claim_id) ? window.__SDLG_LIVE_CLAIM__ : selectedClaim;\n'
            '    const reportWo = String((_liveR && (_liveR.dealer_wo_so || _liveR.wo_so)) || selectedClaim.dealer_wo_so || selectedClaim.wo_so || "").trim();',
            1,
        )
        print("_liveR: injected")
    if 'const reportModel = String(selectedClaim.model || "").trim();' in data:
        data = data.replace(
            'const reportModel = String(selectedClaim.model || "").trim();',
            'const reportModel = String((_liveR && _liveR.model) || selectedClaim.model || "").trim();',
            1,
        )
    if 'const reportHm = numberText(selectedClaim.hm_failure) || "";' in data:
        data = data.replace(
            'const reportHm = numberText(selectedClaim.hm_failure) || "";',
            'const reportHm = numberText((_liveR && _liveR.hm_failure) != null ? _liveR.hm_failure : selectedClaim.hm_failure) || "";',
            1,
        )

# Sanity
if re.search(r"replace\(/\[[\r\n]", data):
    raise SystemExit("FATAL: newline still inside regex character class")
if "sdlg-input-hydrate.js" in data or "sdlg-inline-enforcer.js" in data:
    raise SystemExit("FATAL: timer DOM writer must not be loaded")
print("sanity: OK")

INDEX.write_text(data, encoding="utf-8")
print("pages_prepare done", len(data))
print("setLiveClaim", "setLiveClaim" in data)
print("ok=function", "ok=function" in data)
print("_liveR", "const _liveR" in data)

# 5) Unified brand identity assets & app.html branding sync
manifest_src = Path("manifest.webmanifest")
if manifest_src.exists():
    shutil.copy2(manifest_src, Path("_site/manifest.webmanifest"))
    print("copied manifest.webmanifest to _site/")

branding_script = Path("scripts/apply_identity_branding.py")
site_app = Path("_site/app.html")
if branding_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(branding_script), str(site_app)], check=True)

part_price_script = Path("scripts/apply_part_price_editor.py")
if part_price_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(part_price_script), str(site_app)], check=True)

typography_script = Path("scripts/apply_typography_clarity.py")
if typography_script.exists():
    targets = [str(p) for p in [INDEX, site_app] if p.exists()]
    if targets:
        subprocess.run([sys.executable, str(typography_script), *targets], check=True)

excel_fix_script = Path("scripts/apply_excel_upload_fix.py")
if excel_fix_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(excel_fix_script), str(site_app)], check=True)

date_id_fix_script = Path("scripts/apply_date_parser_id_fix.py")
if date_id_fix_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(date_id_fix_script), str(site_app)], check=True)

master_redesign_script = Path("scripts/apply_master_data_redesign.py")
if master_redesign_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(master_redesign_script), str(site_app)], check=True)

perf_hardening_script = Path("scripts/apply_fullstack_perf_hardening.py")
if perf_hardening_script.exists():
    targets = [str(p) for p in [INDEX, site_app] if p.exists()]
    if targets:
        subprocess.run([sys.executable, str(perf_hardening_script), *targets], check=True)

bundle_assets_script = Path("scripts/bundle_static_assets.py")
if bundle_assets_script.exists() and site_app.exists():
    subprocess.run([sys.executable, str(bundle_assets_script), "_site"], check=True)
