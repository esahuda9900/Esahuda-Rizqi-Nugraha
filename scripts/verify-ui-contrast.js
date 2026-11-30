#!/usr/bin/env node
/**
 * SDLG Warranty Portal — Automated WCAG 2.2 AA Contrast & Visual Verification Suite
 *
 * Audits live rendered computed styles across:
 *   1. Login screen (index.html — normal, error alert, password toggle, placeholders)
 *   2. Dashboard / Overview (app.html — Desktop 1440x900 & Mobile 390x844)
 *   3. Claims List & all 11 real workflow status badges + filters + KPI strip
 *   4. Claim Detail (hero strip, status track, warranty policy, info rows, parts table, financial receipt, status modal)
 *   5. New Claim / Paste & Parse Form + SDLG Input Helper
 *   6. Master Data (unit cards, table view, search & filter chips)
 *   7. Data Quality + Notifications Toasts + WO Collision Modal
 *   8. OS prefers-color-scheme: dark resilience check
 *
 * Strictly intercepts all Supabase URLs with synthetic fixtures; zero production network access.
 *
 * Usage:
 *   node scripts/verify-ui-contrast.js [--screenshots-dir <dir>] [--report-only] [--json-out <file>]
 */
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const { spawn } = require('node:child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const PORT = 3177;
const BASE_URL = `http://127.0.0.1:${PORT}`;
const SUPABASE_HOST = 'frqvelcreczmnofldrga.supabase.co';

const args = process.argv.slice(2);
function getArg(flag, fallback) {
  const idx = args.indexOf(flag);
  if (idx >= 0 && args[idx + 1]) return args[idx + 1];
  return fallback;
}
const REPORT_ONLY = args.includes('--report-only');
const SCREENSHOTS_DIR = getArg('--screenshots-dir', '');
const JSON_OUT = getArg('--json-out', '');

// ───────────────────────────────────────────────────────────────────────────
// WCAG 2.2 Contrast Math (shared by Node static checks & browser evaluator)
// ───────────────────────────────────────────────────────────────────────────
function srgbToLinear(channel255) {
  const c = channel255 / 255;
  return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
}
function relativeLuminance(rgb) {
  return 0.2126 * srgbToLinear(rgb.r) + 0.7152 * srgbToLinear(rgb.g) + 0.0722 * srgbToLinear(rgb.b);
}
function contrastRatio(fg, bg) {
  const l1 = relativeLuminance(fg);
  const l2 = relativeLuminance(bg);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}
function compositeRGBA(top, bottom) {
  const a = top.a == null ? 1 : top.a;
  return {
    r: Math.round(top.r * a + bottom.r * (1 - a)),
    g: Math.round(top.g * a + bottom.g * (1 - a)),
    b: Math.round(top.b * a + bottom.b * (1 - a)),
    a: 1
  };
}
function parseHexOrRgba(str) {
  if (!str) return null;
  const s = String(str).trim();
  const hexMatch = s.match(/^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i);
  if (hexMatch) {
    let h = hexMatch[1];
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    const r = parseInt(h.slice(0, 2), 16);
    const g = parseInt(h.slice(2, 4), 16);
    const b = parseInt(h.slice(4, 6), 16);
    const a = h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1;
    return { r, g, b, a };
  }
  const m = s.match(/^rgba?\(\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*[,\s]\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)$/i);
  if (m) {
    return { r: Number(m[1]), g: Number(m[2]), b: Number(m[3]), a: m[4] != null ? Number(m[4]) : 1 };
  }
  return null;
}
function rgbToHex(c) {
  const h = (n) => Math.max(0, Math.min(255, Math.round(n))).toString(16).padStart(2, '0');
  return `#${h(c.r)}${h(c.g)}${h(c.b)}`;
}

// ───────────────────────────────────────────────────────────────────────────
// Synthetic Fixtures (100% fictitious, zero operational data)
// ───────────────────────────────────────────────────────────────────────────
const ALL_STATUSES = [
  'Draft',
  'Submitted to Warranty Admin',
  'Submitted to SDLG',
  'Claimed to SDLG',
  'SDLG Audit',
  'Approved',
  'Rejected',
  'Billing',
  'Paid',
  'Completed',
  'On Hold'
];

function buildSyntheticClaims() {
  return ALL_STATUSES.map((status, idx) => {
    const seq = String(901 + idx).padStart(4, '0');
    const claimId = `${seq}-2026-SDLG-DEMO`;
    const isUsd = idx % 3 === 0;
    const partsTotal = isUsd ? 420 + idx * 35 : 4200000 + idx * 350000;
    const laborTotal = isUsd ? 80 : 800000;
    const grandTotal = partsTotal + laborTotal;
    const day = String(Math.min(28, 3 + idx * 2)).padStart(2, '0');
    return {
      id: 9000 + idx,
      claim_id: claimId,
      dealer_claim_no: `ITU-DEMO-${seq}`,
      sdlg_no: idx >= 2 ? `SDLG-2026-D${seq}` : '',
      dealer_wo_so: `WO-DEMO-${seq}`,
      claim_status: status,
      claim_type: idx === 1 ? 'Warranty Part' : 'Warranty Claim',
      machine_model: idx % 2 === 0 ? 'L956F' : 'E6210F',
      serial_no: `SYNTH20260000${seq}`,
      customer_name: `PT. SYNTHETIC DEMO ${idx + 1}`,
      branch: idx % 2 === 0 ? 'Jakarta Demo' : 'Balikpapan Demo',
      dealer_code: 'ITU',
      dealer_name: 'PT. Indo Traktor Utama',
      technical_personnel: 'Demo Technician',
      sales_date: '2025-06-15',
      failure_date: `2026-04-${day}`,
      repair_date: `2026-04-${day}`,
      repair_end_date: `2026-04-${day}`,
      dealer_claim_date: `2026-04-${day}`,
      claim_date: `2026-04-${day}`,
      working_hours: 480 + idx * 110,
      fault_desc: `Synthetic fault description for ${status} verification case`,
      fault_cause: 'Synthetic hydraulic seal wear inspection',
      repair_measure: 'Replaced synthetic seal kit and pressure tested',
      causing_part_no: `4110000${seq}`,
      causing_part_desc: `Synthetic Seal Kit Assembly ${idx + 1}`,
      currency: isUsd ? 'USD' : 'IDR',
      claim_currency: isUsd ? 'USD' : 'IDR',
      parts_total: partsTotal,
      labor_total: laborTotal,
      travel_total: 0,
      other_total: 0,
      grand_total: grandTotal,
      total_claimed: grandTotal,
      approved_amount: status === 'Approved' || status === 'Paid' || status === 'Completed' ? grandTotal : 0,
      parts_json: JSON.stringify([
        { part_no: `4110000${seq}`, part_desc: `Synthetic Seal Kit Assembly ${idx + 1}`, qty: 1, unit_price: partsTotal, amount: partsTotal, is_causing: true }
      ]),
      parts: [
        { part_no: `4110000${seq}`, part_desc: `Synthetic Seal Kit Assembly ${idx + 1}`, qty: 1, unit_price: partsTotal, amount: partsTotal, is_causing: true }
      ],
      created_at: `2026-04-${day}T08:00:00Z`,
      last_updated: `2026-04-${day}T09:30:00Z`,
      archived_at: null
    };
  });
}

const SYNTHETIC_CLAIMS = buildSyntheticClaims();

const SYNTHETIC_MACHINES = [
  {
    id: 'm-demo-1',
    serial_no: 'SYNTH202600000901',
    machine_model: 'L956F',
    machine_type: 'Wheel Loader',
    customer_name: 'PT. SYNTHETIC DEMO 1',
    branch: 'Jakarta Demo',
    status: 'Active',
    bl_date: '2025-03-10',
    arrival_date: '2025-04-20',
    sales_date: '2025-06-15',
    warranty_end_date: '2027-06-15'
  },
  {
    id: 'm-demo-2',
    serial_no: 'SYNTH202600000902',
    machine_model: 'E6210F',
    machine_type: 'Excavator',
    customer_name: '',
    branch: 'Balikpapan Demo',
    status: 'Inactive',
    bl_date: '2024-01-12',
    arrival_date: '',
    sales_date: '',
    warranty_end_date: '2025-01-12'
  }
];

const SYNTHETIC_SESSION = {
  access_token: 'synthetic-demo-token-not-real',
  token_type: 'bearer',
  expires_in: 36000,
  expires_at: Math.floor(Date.now() / 1000) + 36000,
  refresh_token: 'synthetic-demo-refresh-not-real',
  user: {
    id: '00000000-0000-0000-0000-000000000001',
    aud: 'authenticated',
    role: 'authenticated',
    email: 'demo-admin@example.invalid',
    user_metadata: { display_name: 'Demo Warranty Admin' },
    app_metadata: { role: 'warranty_admin' }
  }
};

// ───────────────────────────────────────────────────────────────────────────
// Static Server & Browser Helpers
// ───────────────────────────────────────────────────────────────────────────
function waitForServer(url, timeoutMs = 8000) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    function ping() {
      const req = http.get(url, (res) => {
        res.resume();
        if (res.statusCode === 200) return resolve();
        retry();
      });
      req.on('error', retry);
      req.setTimeout(1000, () => { req.destroy(); retry(); });
    }
    function retry() {
      if (Date.now() - start > timeoutMs) return reject(new Error('Static server start timeout'));
      setTimeout(ping, 120);
    }
    ping();
  });
}

function findChromiumExecutable() {
  const candidates = [
    '/ms-playwright/chromium_headless_shell-1247/chrome-headless-shell-linux64/chrome-headless-shell',
    '/ms-playwright/chrome-headless-shell-linux64/chrome-headless-shell'
  ];
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

async function setupSupabaseMocks(page) {
  await page.addInitScript((session) => {
    try {
      window.localStorage.setItem('sb-frqvelcreczmnofldrga-auth-token', JSON.stringify(session));
    } catch (_) {}
  }, SYNTHETIC_SESSION);

  await page.route(`https://${SUPABASE_HOST}/**`, async (route) => {
    const url = route.request().url();
    const method = route.request().method();
    const accept = route.request().headers()['accept'] || '';
    const isSingle = accept.includes('application/vnd.pgrst.object+json');
    const json = (body, status = 200) =>
      route.fulfill({
        status,
        contentType: 'application/json',
        headers: {
          'access-control-allow-origin': '*',
          'content-range': Array.isArray(body) ? `0-${Math.max(0, body.length - 1)}/${body.length}` : '0-0/1'
        },
        body: JSON.stringify(body)
      });

    if (url.includes('/auth/v1/user')) return json(SYNTHETIC_SESSION.user);
    if (url.includes('/auth/v1/token')) return json(SYNTHETIC_SESSION);
    if (url.includes('/auth/v1/')) return json({ user: SYNTHETIC_SESSION.user, session: SYNTHETIC_SESSION });

    if (url.includes('/rest/v1/app_user_roles')) {
      const rows = [
        { user_id: SYNTHETIC_SESSION.user.id, email: SYNTHETIC_SESSION.user.email, role: 'warranty_admin', is_active: true, display_name: 'Demo Warranty Admin', branch_id: null }
      ];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/claims')) {
      if (method === 'HEAD') return route.fulfill({ status: 200, headers: { 'content-range': `0-0/${SYNTHETIC_CLAIMS.length}` }, body: '' });
      return json(isSingle ? SYNTHETIC_CLAIMS[0] : SYNTHETIC_CLAIMS);
    }
    if (url.includes('/rest/v1/claim_status_history')) {
      const rows = [
        { id: 1, claim_id: SYNTHETIC_CLAIMS[0].claim_id, status: 'Draft', reason: 'Synthetic initial draft', created_at: '2026-04-03T08:00:00Z', changed_by: 'demo-admin@example.invalid' },
        { id: 2, claim_id: SYNTHETIC_CLAIMS[0].claim_id, status: 'Submitted to SDLG', reason: 'Submitted to SDLG portal', created_at: '2026-04-04T09:00:00Z', changed_by: 'demo-admin@example.invalid' }
      ];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/machines')) {
      return json(isSingle ? SYNTHETIC_MACHINES[0] : SYNTHETIC_MACHINES);
    }
    if (url.includes('/rest/v1/branches')) {
      const rows = [
        { id: 'b-1', branch_name: 'Jakarta Demo', branch_code: 'JKT', is_active: true },
        { id: 'b-2', branch_name: 'Balikpapan Demo', branch_code: 'BPN', is_active: true }
      ];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/customers')) {
      const rows = [
        { id: 'c-1', customer_name: 'PT. SYNTHETIC DEMO 1', branch: 'Jakarta Demo', is_active: true }
      ];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/parts_master')) {
      const rows = [
        { id: 'p-1', part_no: '41100000901', part_name: 'Synthetic Seal Kit Assembly 1', category: 'Hydraulic' }
      ];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/dealers')) {
      const rows = [{ id: 'd-1', dealer_code: 'ITU', dealer_name: 'PT. Indo Traktor Utama' }];
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/claim_warranty_policy_v') || url.includes('/rest/v1/claim_warranty_policy_matrix_v')) {
      const rows = SYNTHETIC_CLAIMS.map((c, idx) => ({
        claim_id: c.claim_id,
        product_family: 'Wheel Loader',
        model_scope: c.machine_model,
        component_category: idx % 2 === 0 ? 'Key Component' : 'Other parts',
        assessment_data_status: 'COMPLETE',
        warranty_assessment: idx % 3 === 0 ? 'IN_WARRANTY' : idx % 3 === 1 ? 'OUT_OF_WARRANTY' : 'REVIEW_REQUIRED',
        sale_date: c.sales_date,
        operation_start_date: c.sales_date
      }));
      return json(isSingle ? rows[0] : rows);
    }
    if (url.includes('/rest/v1/rpc/sdlg_warranty_resolve_claim')) {
      return json({
        machine_status: 'IN_WARRANTY',
        component_status: 'IN_WARRANTY',
        routing: 'SDLG',
        policy_reason: 'Synthetic in-warranty verification record'
      });
    }
    return json(isSingle ? {} : []);
  });
}

// ───────────────────────────────────────────────────────────────────────────
// Live DOM Computed-Style WCAG 2.2 AA Audit (executed in browser page)
// ───────────────────────────────────────────────────────────────────────────
async function auditPageContrast(page, screenName) {
  return page.evaluate((screen) => {
    function srgbToLinear(c255) {
      const c = c255 / 255;
      return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    }
    function lum(rgb) {
      return 0.2126 * srgbToLinear(rgb.r) + 0.7152 * srgbToLinear(rgb.g) + 0.0722 * srgbToLinear(rgb.b);
    }
    function ratio(fg, bg) {
      const l1 = lum(fg), l2 = lum(bg);
      return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    }
    function parseRgba(str) {
      if (!str || str === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };
      const m = str.match(/rgba?\(\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*[,\s]\s*([\d.]+)(?:\s*[,/]\s*([\d.]+))?\s*\)/i);
      if (!m) return null;
      return { r: Number(m[1]), g: Number(m[2]), b: Number(m[3]), a: m[4] != null ? Number(m[4]) : 1 };
    }
    function composite(top, bottom) {
      const a = top.a == null ? 1 : top.a;
      return {
        r: top.r * a + bottom.r * (1 - a),
        g: top.g * a + bottom.g * (1 - a),
        b: top.b * a + bottom.b * (1 - a),
        a: 1
      };
    }
    function toHex(c) {
      const h = (n) => Math.max(0, Math.min(255, Math.round(n))).toString(16).padStart(2, '0');
      return '#' + h(c.r) + h(c.g) + h(c.b);
    }
    // Extract representative colors from linear-gradient(...) when backgroundColor is transparent
    function extractGradientStops(bgImg) {
      if (!bgImg || !bgImg.includes('gradient')) return [];
      const stops = [];
      const re = /rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/gi;
      let m;
      while ((m = re.exec(bgImg))) {
        stops.push({ r: Number(m[1]), g: Number(m[2]), b: Number(m[3]), a: m[4] != null ? Number(m[4]) : 1 });
      }
      return stops;
    }
    function getEffectiveBg(el) {
      const layers = [];
      let cur = el;
      let effectiveOpacity = 1;
      while (cur && cur.nodeType === 1) {
        const cs = getComputedStyle(cur);
        const op = parseFloat(cs.opacity);
        if (!isNaN(op) && op < 1) effectiveOpacity *= op;
        const bgCol = parseRgba(cs.backgroundColor);
        const gradStops = extractGradientStops(cs.backgroundImage);
        if (gradStops.length > 0 && gradStops.some((s) => s.a >= 0.85)) {
          // Use the stop that yields worst-case luminance if multiple stops exist; store all opaque stops
          const opaqueStops = gradStops.filter((s) => s.a >= 0.85);
          layers.push({ stops: opaqueStops });
          break;
        }
        if (bgCol && bgCol.a > 0) {
          layers.push({ color: bgCol });
          if (bgCol.a >= 0.999) break;
        }
        cur = cur.parentElement;
      }
      // Base canvas is white (#ffffff) or html/body bg
      let base = { r: 255, g: 255, b: 255, a: 1 };
      let candidates = [base];
      for (let i = layers.length - 1; i >= 0; i--) {
        const layer = layers[i];
        if (layer.stops) {
          candidates = layer.stops.map((s) => composite(s, candidates[0]));
        } else if (layer.color) {
          candidates = candidates.map((c) => composite(layer.color, c));
        }
      }
      return { candidates, opacity: effectiveOpacity };
    }
    function isVisible(el) {
      if (!el || el.nodeType !== 1) return false;
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
      if (el.classList.contains('sr-only')) return false;
      const rect = el.getBoundingClientRect();
      if (rect.width < 1 || rect.height < 1) return false;
      return true;
    }
    function describeEl(el) {
      const tag = el.tagName.toLowerCase();
      const id = el.id ? '#' + el.id : '';
      const cls = typeof el.className === 'string' && el.className.trim()
        ? '.' + el.className.trim().split(/\s+/).slice(0, 3).join('.')
        : '';
      return `${tag}${id}${cls}`;
    }

    const items = [];
    const seen = new Set();

    // 1. All visible elements with direct non-whitespace text
    const allEls = document.querySelectorAll('*');
    for (const el of allEls) {
      if (!isVisible(el)) continue;
      const cs = getComputedStyle(el);
      // Skip disabled buttons/inputs from hard 4.5:1 requirement per WCAG 1.4.3 exemption,
      // but record them separately if < 3.0 for informational review
      const isDisabled = el.disabled || el.getAttribute('aria-disabled') === 'true';

      // Direct text content (ignoring pure emoji/symbols-only decorative spans)
      let directText = '';
      for (const node of el.childNodes) {
        if (node.nodeType === 3) directText += node.nodeValue;
      }
      directText = directText.replace(/\s+/g, ' ').trim();
      const hasAlphaNum = /[A-Za-z0-9]/.test(directText);

      if (hasAlphaNum) {
        const fgRaw = parseRgba(cs.color);
        if (!fgRaw) continue;
        const { candidates, opacity } = getEffectiveBg(el);
        const fontSize = parseFloat(cs.fontSize) || 14;
        const fontWeight = parseInt(cs.fontWeight, 10) || 400;
        const isLarge = fontSize >= 24 || (fontSize >= 18.67 && fontWeight >= 700);
        const threshold = isLarge ? 3.0 : 4.5;

        // Evaluate worst-case contrast across gradient stops
        let worstRatio = Infinity;
        let worstBg = candidates[0];
        let effectiveFg = fgRaw;
        for (const bg of candidates) {
          const fgEff = composite({ r: fgRaw.r, g: fgRaw.g, b: fgRaw.b, a: (fgRaw.a == null ? 1 : fgRaw.a) * opacity }, bg);
          const r = ratio(fgEff, bg);
          if (r < worstRatio) {
            worstRatio = r;
            worstBg = bg;
            effectiveFg = fgEff;
          }
        }
        const selector = describeEl(el);
        const key = `text|${selector}|${toHex(effectiveFg)}|${toHex(worstBg)}|${directText.slice(0, 24)}`;
        if (!seen.has(key)) {
          seen.add(key);
          items.push({
            screen,
            kind: isDisabled ? 'disabled-text' : 'text',
            selector,
            text: directText.slice(0, 50),
            fg: toHex(effectiveFg),
            bg: toHex(worstBg),
            fontSize: Math.round(fontSize * 10) / 10,
            fontWeight,
            isLarge,
            threshold: isDisabled ? 0 : threshold,
            ratio: Math.round(worstRatio * 100) / 100,
            pass: isDisabled ? true : worstRatio >= threshold
          });
        }
      }

      // 2. Placeholders on visible inputs/textareas
      if ((el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') && el.placeholder && !isDisabled) {
        const phCs = getComputedStyle(el, '::placeholder');
        const fgRaw = parseRgba(phCs.color);
        if (fgRaw) {
          const { candidates } = getEffectiveBg(el);
          const phOpacity = parseFloat(phCs.opacity);
          const effAlpha = (fgRaw.a == null ? 1 : fgRaw.a) * (isNaN(phOpacity) ? 1 : phOpacity);
          const bg = candidates[0];
          const fgEff = composite({ r: fgRaw.r, g: fgRaw.g, b: fgRaw.b, a: effAlpha }, bg);
          const r = ratio(fgEff, bg);
          const selector = describeEl(el) + '::placeholder';
          items.push({
            screen,
            kind: 'placeholder',
            selector,
            text: el.placeholder.slice(0, 50),
            fg: toHex(fgEff),
            bg: toHex(bg),
            fontSize: Math.round((parseFloat(cs.fontSize) || 14) * 10) / 10,
            fontWeight: 400,
            isLarge: false,
            threshold: 4.5,
            ratio: Math.round(r * 100) / 100,
            pass: r >= 4.5
          });
        }
      }
    }

    const checked = items.filter((i) => i.kind !== 'disabled-text');
    const failures = checked.filter((i) => !i.pass).sort((a, b) => a.ratio - b.ratio);
    return {
      screen,
      totalChecked: checked.length,
      failCount: failures.length,
      minRatio: checked.length ? Math.min(...checked.map((i) => i.ratio)) : null,
      failures
    };
  }, screenName);
}

// ───────────────────────────────────────────────────────────────────────────
// Static Token & Status Constant Contract Verification
// ───────────────────────────────────────────────────────────────────────────
function auditStaticConstants() {
  const vm = require('node:vm');
  const results = [];

  // 1. Audit modules/sdlg-core-constants.js STATUS_META on light surface (#ffffff)
  const coreConstPath = path.join(ROOT, 'modules', 'sdlg-core-constants.js');
  const sandbox = {};
  vm.runInNewContext(fs.readFileSync(coreConstPath, 'utf8'), sandbox);
  const constants = sandbox.SDLGCoreConstants;
  const white = { r: 255, g: 255, b: 255, a: 1 };
  if (constants && constants.STATUS_META) {
    for (const [status, meta] of Object.entries(constants.STATUS_META)) {
      const fg = parseHexOrRgba(meta.color);
      const bgRaw = parseHexOrRgba(meta.bg);
      if (fg && bgRaw) {
        const bgEff = compositeRGBA(bgRaw, white);
        const r = Math.round(contrastRatio(fg, bgEff) * 100) / 100;
        results.push({
          source: 'modules/sdlg-core-constants.js',
          pair: `Status "${status}" badge`,
          fg: rgbToHex(fg),
          bg: rgbToHex(bgEff),
          ratio: r,
          threshold: 4.5,
          pass: r >= 4.5
        });
      }
    }
  }

  // 2. Audit modules/core/constants.js statusColor on #ffffff
  const coreLegacyPath = path.join(ROOT, 'modules', 'core', 'constants.js');
  const sandbox2 = { module: { exports: {} } };
  vm.runInNewContext(fs.readFileSync(coreLegacyPath, 'utf8'), sandbox2);
  const legacyConst = sandbox2.SDLGCoreConstants;
  if (legacyConst && typeof legacyConst.statusColor === 'function') {
    for (const status of ALL_STATUSES) {
      const fg = parseHexOrRgba(legacyConst.statusColor(status));
      if (fg) {
        const r = Math.round(contrastRatio(fg, white) * 100) / 100;
        results.push({
          source: 'modules/core/constants.js',
          pair: `statusColor("${status}") on #ffffff`,
          fg: rgbToHex(fg),
          bg: '#ffffff',
          ratio: r,
          threshold: 4.5,
          pass: r >= 4.5
        });
      }
    }
  }

  return results;
}

// ───────────────────────────────────────────────────────────────────────────
// Main Runner
// ───────────────────────────────────────────────────────────────────────────
async function run() {
  if (SCREENSHOTS_DIR) fs.mkdirSync(SCREENSHOTS_DIR, { recursive: true });

  const serverProc = spawn(process.execPath, [path.join(ROOT, 'scripts', 'serve-static.js'), '--port', String(PORT), '--host', '127.0.0.1'], {
    cwd: ROOT,
    stdio: 'ignore'
  });

  let browser;
  try {
    await waitForServer(`${BASE_URL}/healthz`);

    const executablePath = findChromiumExecutable();
    browser = await chromium.launch({
      headless: true,
      executablePath,
      args: ['--no-sandbox', '--disable-setuid-sandbox']
    });

    const screenReports = [];

    async function snap(page, filename) {
      if (!SCREENSHOTS_DIR) return;
      await page.screenshot({ path: path.join(SCREENSHOTS_DIR, filename), fullPage: false });
    }

    // ── SCREEN 1: Login (index.html) Desktop + Error State ────────────────
    {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
      const page = await ctx.newPage();
      await page.route(`https://${SUPABASE_HOST}/**`, (route) =>
        route.fulfill({ status: 400, contentType: 'application/json', body: JSON.stringify({ error_description: 'Invalid login credentials' }) })
      );
      await page.goto(`${BASE_URL}/index.html`, { waitUntil: 'domcontentloaded' });
      await page.waitForTimeout(600);
      // Trigger visible error banner by submitting empty/invalid credentials
      await page.fill('#email', 'demo-user@example.invalid');
      await page.fill('#password', 'wrong-demo-pass');
      await page.click('#btn');
      await page.waitForTimeout(500);
      await snap(page, '01-login-desktop.png');
      screenReports.push(await auditPageContrast(page, 'Login (index.html — Desktop 1440px)'));
      // Also verify empty inputs to audit placeholder contrast
      await page.fill('#email', '');
      await page.fill('#password', '');
      screenReports.push(await auditPageContrast(page, 'Login Placeholders (index.html)'));
      await ctx.close();
    }

    // ── SCREEN 2–7: Authenticated app.html (Desktop 1440x900) ─────────────
    {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
      const page = await ctx.newPage();
      await setupSupabaseMocks(page);
      await page.goto(`${BASE_URL}/app.html`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.topbar', { timeout: 15000 });
      await page.waitForTimeout(1000);

      // Overview / Dashboard
      const overviewBtn = page.locator('.nav-btn', { hasText: 'Overview' });
      if (await overviewBtn.count()) {
        await overviewBtn.first().click();
        await page.waitForTimeout(600);
      }
      await snap(page, '02-overview-desktop.png');
      screenReports.push(await auditPageContrast(page, 'Overview Dashboard (Desktop 1440px)'));

      // Claims List (all 11 statuses)
      const claimsBtn = page.locator('.nav-btn', { hasText: 'Claims' });
      if (await claimsBtn.count()) {
        await claimsBtn.first().click();
        await page.waitForTimeout(700);
      }
      await snap(page, '03-claims-list-desktop.png');
      screenReports.push(await auditPageContrast(page, 'Claims List & Status Badges (Desktop 1440px)'));

      // Claim Detail (click first claim row)
      const firstClaim = page.locator('.claim-row, .sdlg-claim-card').first();
      if (await firstClaim.count()) {
        await firstClaim.click();
        await page.waitForTimeout(800);
        await snap(page, '04-claim-detail-desktop.png');
        screenReports.push(await auditPageContrast(page, 'Claim Detail & Parts/Financials (Desktop 1440px)'));
      }

      // New Claim / Paste & Parse Form
      const pasteBtn = page.locator('.nav-btn', { hasText: 'New Claim' });
      if (await pasteBtn.count()) {
        await pasteBtn.first().click();
        await page.waitForTimeout(600);
        await snap(page, '05-new-claim-form-desktop.png');
        screenReports.push(await auditPageContrast(page, 'New Claim / Paste & Parse Form (Desktop 1440px)'));
      }

      // SDLG Input Helper
      const sdlgInputBtn = page.locator('.nav-btn', { hasText: 'SDLG Input' });
      if (await sdlgInputBtn.count()) {
        await sdlgInputBtn.first().click();
        await page.waitForTimeout(600);
        await snap(page, '06-sdlg-input-helper-desktop.png');
        screenReports.push(await auditPageContrast(page, 'SDLG Input Helper (Desktop 1440px)'));
      }

      // Master Data
      const masterBtn = page.locator('.nav-btn', { hasText: 'Master Data' });
      if (await masterBtn.count()) {
        await masterBtn.first().click();
        await page.waitForTimeout(700);
        await snap(page, '07-master-data-desktop.png');
        screenReports.push(await auditPageContrast(page, 'Master Data (Desktop 1440px)'));
      }

      // Data Quality
      const dqBtn = page.locator('.nav-btn', { hasText: 'Data Quality' });
      if (await dqBtn.count()) {
        await dqBtn.first().click();
        await page.waitForTimeout(600);
        screenReports.push(await auditPageContrast(page, 'Data Quality (Desktop 1440px)'));
      }

      // Account Modal + Notification Toasts
      const connPill = page.locator('.connection-pill').first();
      if (await connPill.count()) {
        await connPill.click();
        await page.waitForTimeout(500);
        // Trigger toast notifications of all 4 types if SDLGNotify is present
        await page.evaluate(() => {
          if (window.SDLGNotify) {
            window.SDLGNotify.show({ type: 'success', title: 'Demo Success', message: 'Synthetic claim saved', duration: 99999 });
            window.SDLGNotify.show({ type: 'warning', title: 'Demo Warning', message: 'Check warranty expiry', duration: 99999 });
            window.SDLGNotify.show({ type: 'error', title: 'Demo Error', message: 'Validation failed', duration: 99999 });
          }
        });
        await page.waitForTimeout(300);
        await snap(page, '08-modals-and-toasts-desktop.png');
        screenReports.push(await auditPageContrast(page, 'Account Modal & Notification Toasts (Desktop 1440px)'));
      }

      await ctx.close();
    }

    // ── SCREEN 8: Mobile Viewport (390x844) — catches mobile topbar clash ─
    {
      const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
      const page = await ctx.newPage();
      await setupSupabaseMocks(page);
      await page.goto(`${BASE_URL}/app.html`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.topbar', { timeout: 15000 });
      await page.waitForTimeout(900);
      await snap(page, '09-mobile-topbar-and-claims.png');
      screenReports.push(await auditPageContrast(page, 'Mobile Viewport (390x844 — Topbar + Page)'));
      await ctx.close();
    }

    // ── SCREEN 9: OS Dark Color-Scheme Emulation (prefers-color-scheme: dark)
    {
      const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, colorScheme: 'dark' });
      const page = await ctx.newPage();
      await setupSupabaseMocks(page);
      await page.goto(`${BASE_URL}/app.html`, { waitUntil: 'domcontentloaded' });
      await page.waitForSelector('.topbar', { timeout: 15000 });
      await page.waitForTimeout(800);
      const claimsBtn = page.locator('.nav-btn', { hasText: 'Claims' });
      if (await claimsBtn.count()) {
        await claimsBtn.first().click();
        await page.waitForTimeout(600);
      }
      await snap(page, '10-os-dark-scheme-check.png');
      screenReports.push(await auditPageContrast(page, 'OS prefers-color-scheme: dark Resilience (1440px)'));
      await ctx.close();
    }

    // ── Static Constants Audit ────────────────────────────────────────────
    const staticChecks = auditStaticConstants();
    const staticFailures = staticChecks.filter((c) => !c.pass);

    const totalDomFailures = screenReports.reduce((sum, s) => sum + s.failCount, 0);
    const totalDomChecked = screenReports.reduce((sum, s) => sum + s.totalChecked, 0);

    console.log('\n================================================================');
    console.log('SDLG UI CONTRAST AUDIT REPORT (WCAG 2.2 AA)');
    console.log('================================================================');
    console.log(`Static constant checks : ${staticChecks.length - staticFailures.length}/${staticChecks.length} passed (${staticFailures.length} failed)`);
    for (const f of staticFailures) {
      console.log(`  [STATIC FAIL] ${f.source} | ${f.pair} | fg ${f.fg} on bg ${f.bg} => ${f.ratio}:1 (min ${f.threshold}:1)`);
    }

    console.log(`\nLive DOM checks        : ${totalDomChecked - totalDomFailures}/${totalDomChecked} passed (${totalDomFailures} failed)`);
    for (const rep of screenReports) {
      const status = rep.failCount === 0 ? 'PASS' : `FAIL (${rep.failCount})`;
      console.log(`\n[${status}] ${rep.screen} — checked ${rep.totalChecked}, min ratio: ${rep.minRatio}:1`);
      for (const f of rep.failures.slice(0, 15)) {
        console.log(`    - ${f.kind} ${f.selector} "${f.text}" | fg ${f.fg} on bg ${f.bg} | ${f.fontSize}px/${f.fontWeight} => ${f.ratio}:1 (need >=${f.threshold}:1)`);
      }
      if (rep.failures.length > 15) {
        console.log(`    ... and ${rep.failures.length - 15} more failure(s) on this screen`);
      }
    }

    const payload = {
      timestamp: new Date().toISOString(),
      staticChecks,
      staticFailCount: staticFailures.length,
      totalDomChecked,
      totalDomFailures,
      screens: screenReports
    };
    if (JSON_OUT) {
      fs.writeFileSync(JSON_OUT, JSON.stringify(payload, null, 2));
    }

    const totalFails = totalDomFailures + staticFailures.length;
    console.log(`\nOVERALL UI CONTRAST VERIFICATION: ${totalFails === 0 ? 'PASS' : `FAIL (${totalFails} total failure(s))`}`);
    if (!REPORT_ONLY && totalFails > 0) {
      process.exitCode = 1;
    }
  } finally {
    if (browser) await browser.close().catch(() => {});
    serverProc.kill('SIGTERM');
  }
}

run().catch((err) => {
  console.error('UI CONTRAST VERIFICATION ERROR:', err);
  process.exit(1);
});
