#!/usr/bin/env python3
"""Full-stack frontend hardening for _site/index.html and _site/app.html:
1. Align optimistic-lock conflict detection in all save handlers with PT409 / HTTP 409.
2. Safely strip CSS comments & redundant whitespace inside <style> blocks to slim HTML transfer.
3. Add 100% Free-Tier Leaked Password Protection via HaveIBeenPwned k-Anonymity Range API
   (client-side SHA-1 prefix-5 only; password never leaves browser; fail-open on timeout)
   and whitelist https://api.pwnedpasswords.com in connect-src CSP.
"""
from pathlib import Path
import re
import sys

CONFLICT_OLD = 'const msg = e?.code === "40001"'
CONFLICT_NEW = 'const msg = (e?.code === "40001" || e?.code === "PT409" || e?.status === 409)'

CONFLICT2_OLD = 'const conflict = e?.code === "40001" || e?.status === 409;'
CONFLICT2_NEW = 'const conflict = e?.code === "40001" || e?.code === "PT409" || e?.status === 409;'

HIBP_GUARD_SCRIPT = """<script id="sdlg-hibp-guard-v1">
(function(){
  if (window.SDLGPasswordGuard) return;
  var WARN_KEY = "sdlg:pwd-breach-warn:v1";
  async function sha1Hex(str){
    var buf = new TextEncoder().encode(String(str || ""));
    var digest = await crypto.subtle.digest("SHA-1", buf);
    return Array.from(new Uint8Array(digest)).map(function(b){ return b.toString(16).padStart(2, "0"); }).join("").toUpperCase();
  }
  async function checkLeakedPassword(password, timeoutMs){
    if (!password || !window.crypto || !crypto.subtle || typeof fetch !== "function") return { checked: false, leaked: false, count: 0 };
    var ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
    var t = setTimeout(function(){ if (ctrl) ctrl.abort(); }, timeoutMs || 2200);
    try {
      var hash = await sha1Hex(password);
      var prefix = hash.slice(0, 5);
      var suffix = hash.slice(5);
      var res = await fetch("https://api.pwnedpasswords.com/range/" + prefix, {
        method: "GET",
        headers: { "Add-Padding": "true" },
        signal: ctrl ? ctrl.signal : undefined
      });
      if (!res.ok) return { checked: false, leaked: false, count: 0 };
      var text = await res.text();
      var lines = text.split(/\\r?\\n/);
      for (var i = 0; i < lines.length; i++) {
        var parts = lines[i].split(":");
        if (parts[0] && parts[0].trim().toUpperCase() === suffix) {
          var cnt = parseInt(parts[1], 10) || 0;
          return { checked: true, leaked: cnt > 0, count: cnt };
        }
      }
      return { checked: true, leaked: false, count: 0 };
    } catch (_e) {
      return { checked: false, leaked: false, count: 0 };
    } finally {
      clearTimeout(t);
    }
  }
  async function checkAndFlag(password){
    try { sessionStorage.removeItem(WARN_KEY); } catch (_e) {}
    var r = await checkLeakedPassword(password, 2200);
    if (r && r.leaked) {
      try { sessionStorage.setItem(WARN_KEY, JSON.stringify({ count: r.count, at: Date.now() })); } catch (_e) {}
    }
    return r;
  }
  function mountBannerIfNeeded(){
    try {
      var raw = sessionStorage.getItem(WARN_KEY);
      if (!raw || document.getElementById("sdlg-pwd-breach-banner")) return;
      var info = JSON.parse(raw);
      if (!info || !info.count) return;
      var bar = document.createElement("div");
      bar.id = "sdlg-pwd-breach-banner";
      bar.setAttribute("role", "alert");
      bar.style.cssText = "position:fixed;bottom:16px;right:16px;z-index:99999;max-width:440px;background:#0f172a;color:#f8fafc;border:1px solid #f59e0b;border-left:4px solid #f59e0b;border-radius:10px;padding:12px 14px;box-shadow:0 10px 28px rgba(15,23,42,.28);font-family:Inter,system-ui,sans-serif;font-size:12.5px;line-height:1.45;display:flex;gap:10px;align-items:flex-start;";
      var msg = document.createElement("div");
      msg.innerHTML = "<strong style='color:#fbbf24;display:block;margin-bottom:2px;'>Peringatan Keamanan Password</strong>Password akun ini terdeteksi <strong>" + Number(info.count).toLocaleString("id-ID") + "x</strong> di database kebocoran publik (HaveIBeenPwned). Segera ganti password akun Anda.";
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "Tutup";
      btn.style.cssText = "background:#1e293b;color:#e2e8f0;border:1px solid #334155;border-radius:6px;padding:4px 9px;font-size:11.5px;font-weight:600;cursor:pointer;flex-shrink:0;";
      btn.onclick = function(){ try { sessionStorage.removeItem(WARN_KEY); } catch(_e){} bar.remove(); };
      bar.appendChild(msg);
      bar.appendChild(btn);
      (document.body || document.documentElement).appendChild(bar);
    } catch (_e) {}
  }
  window.SDLGPasswordGuard = {
    checkLeakedPassword: checkLeakedPassword,
    checkAndFlag: checkAndFlag,
    mountBannerIfNeeded: mountBannerIfNeeded
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountBannerIfNeeded);
  } else {
    mountBannerIfNeeded();
  }
})();
</script>"""

INDEX_LOGIN_OLD = """        show('Berhasil. Membuka aplikasi...', true);
        setAuthLoading(true, 'Berhasil. Membuka aplikasi...', true);
        setTimeout(goApp, 350);"""

INDEX_LOGIN_NEW = """        show('Berhasil. Membuka aplikasi...', true);
        setAuthLoading(true, 'Berhasil. Membuka aplikasi...', true);
        if (window.SDLGPasswordGuard && typeof window.SDLGPasswordGuard.checkAndFlag === 'function') {
          Promise.race([
            window.SDLGPasswordGuard.checkAndFlag(password),
            new Promise(function(r){ setTimeout(r, 750); })
          ]).finally(goApp);
        } else {
          setTimeout(goApp, 350);
        }"""

APP_LOGIN_OLD = """            const loggedUser = data?.user || null;
            setUser(loggedUser);
            await withTimeout(loadUserProfile(loggedUser), 10000, "Pemeriksaan akses terlalu lama. Coba lagi.");
            setLoginPassword("");"""

APP_LOGIN_NEW = """            const loggedUser = data?.user || null;
            if (window.SDLGPasswordGuard && typeof window.SDLGPasswordGuard.checkAndFlag === "function") {
                const pwdSnapshot = loginPassword;
                window.SDLGPasswordGuard.checkAndFlag(pwdSnapshot).then((r) => {
                    if (r && r.leaked && typeof window.SDLGPasswordGuard.mountBannerIfNeeded === "function") {
                        window.SDLGPasswordGuard.mountBannerIfNeeded();
                    }
                });
            }
            setUser(loggedUser);
            await withTimeout(loadUserProfile(loggedUser), 10000, "Pemeriksaan akses terlalu lama. Coba lagi.");
            setLoginPassword("");"""


def minify_style_block(match: re.Match) -> str:
    open_tag, css, close_tag = match.group(1), match.group(2), match.group(3)
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>+~])\s*", r"\1", css)
    css = css.replace(";}", "}")
    return f"{open_tag}{css.strip()}{close_tag}"


def whitelist_hibp_csp(html: str) -> tuple[str, int]:
    changed = 0
    def _add_hibp(m: re.Match) -> str:
        nonlocal changed
        val = m.group(0)
        if "https://api.pwnedpasswords.com" in val:
            return val
        changed += 1
        return val.replace("connect-src ", "connect-src https://api.pwnedpasswords.com ", 1)
    new_html = re.sub(r'connect-src [^;"]+', _add_hibp, html)
    return new_html, changed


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

    text, csp_hits = whitelist_hibp_csp(text)
    if csp_hits:
        updates += csp_hits

    if 'id="sdlg-hibp-guard-v1"' not in text and "</head>" in text:
        text = text.replace("</head>", HIBP_GUARD_SCRIPT + "\n</head>", 1)
        updates += 1

    if INDEX_LOGIN_OLD in text:
        text = text.replace(INDEX_LOGIN_OLD, INDEX_LOGIN_NEW, 1)
        updates += 1

    if APP_LOGIN_OLD in text:
        text = text.replace(APP_LOGIN_OLD, APP_LOGIN_NEW, 1)
        updates += 1

    if path.name == "app.html":
        new_text = re.sub(r"(<style\b[^>]*>)([\s\S]*?)(</style>)", minify_style_block, text)
        if new_text != text:
            text = new_text
            updates += 1

    after_bytes = len(text.encode("utf-8"))
    delta_kb = (before_bytes - after_bytes) / 1024
    path.write_text(text, encoding="utf-8")
    print(f"Full-stack perf & HIBP hardening applied to {path}: {updates} update(s), delta {delta_kb:+.1f} KB")


def main() -> None:
    for arg in sys.argv[1:]:
        p = Path(arg)
        if p.exists():
            apply_to_file(p)


if __name__ == "__main__":
    main()
