#!/usr/bin/env bash
set -euo pipefail

ROOT="${1:-.}"

echo "=== Full-Repository Secrets & Operational Data Scan (Redacted) ==="

node - "$ROOT" <<'NODE'
'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const rootDir = path.resolve(process.argv[2] || '.');

const SKIP_DIRS = new Set(['.git', 'node_modules', 'dist', 'build']);
const BINARY_EXTS = new Set([
  '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.svg',
  '.woff', '.woff2', '.ttf', '.eot', '.otf',
  '.gz', '.tar', '.pdf', '.xlsx', '.xls', '.bin', '.age'
]);

const SELF_RELATIVE = 'scripts/scan-secrets.sh';

function collectFiles() {
  // Prefer Git tracked files when inside a Git repository.
  try {
    execFileSync('git', ['-C', rootDir, 'rev-parse', '--is-inside-work-tree'], {
      stdio: 'ignore',
    });
    const out = execFileSync('git', ['-C', rootDir, 'ls-files', '-z'], {
      maxBuffer: 64 * 1024 * 1024,
    });
    return {
      mode: 'git-tracked',
      files: out
        .toString('utf8')
        .split('\0')
        .filter(Boolean)
        .filter((rel) => fs.existsSync(path.join(rootDir, rel))),
    };
  } catch {
    // Fallback when .git metadata is absent in the workspace container.
    const files = [];
    const walk = (dir) => {
      for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        if (SKIP_DIRS.has(entry.name)) continue;
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) {
          walk(full);
        } else if (entry.isFile()) {
          files.push(path.relative(rootDir, full).split(path.sep).join('/'));
        }
      }
    };
    walk(rootDir);
    files.sort();
    return { mode: 'filesystem-walk', files };
  }
}

function isBrowserDelivered(rel) {
  return (
    rel === 'index.html' ||
    rel === 'app.html' ||
    rel === 'canonical-warranty-helper.js' ||
    rel.startsWith('modules/') ||
    rel.startsWith('styles/') ||
    rel.startsWith('chunks/')
  );
}

function isPlaceholderPassword(pw) {
  const s = String(pw || '').trim();
  if (!s) return true;
  return (
    /^\[.*\]$/.test(s) ||
    /^<.*>$/.test(s) ||
    /^\$\{?[\w.-]+\}?$/.test(s) ||
    /^(?:YOUR_?PASSWORD|YOUR_?ENCODED_?PASSWORD|PASSWORD|PASS|SECRET|CHANGEME|EXAMPLE|REDACTED|PLACEHOLDER|XXX+|DUMMY|TEST)$/i.test(s)
  );
}

function decodeJwtPayload(token) {
  try {
    const seg = token.split('.')[1];
    if (!seg) return null;
    const b64 = seg.replace(/-/g, '+').replace(/_/g, '/');
    const json = Buffer.from(b64, 'base64').toString('utf8');
    return JSON.parse(json);
  } catch {
    return null;
  }
}

function lineNumberAt(text, index) {
  let line = 1;
  for (let i = 0; i < index; i++) {
    if (text.charCodeAt(i) === 10) line++;
  }
  return line;
}

const findings = [];
function report(rule, rel, line, summary) {
  findings.push({ rule, file: rel, line, summary });
}

const SECRET_RULES = [
  {
    id: 'supabase_secret_key',
    re: /\b(?:sb_secret_[A-Za-z0-9_-]{8,}|sbp_[A-Za-z0-9]{20,})\b/g,
    summary: '[REDACTED_SUPABASE_SECRET_KEY]',
  },
  {
    id: 'google_api_key',
    re: /\bAIza[0-9A-Za-z_-]{30,}\b/g,
    summary: '[REDACTED_GOOGLE_API_KEY]',
  },
  {
    id: 'sk_api_key',
    re: /\bsk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\b/g,
    summary: '[REDACTED_API_KEY]',
  },
  {
    id: 'github_token',
    re: /\b(?:ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|ghu_[A-Za-z0-9]{20,}|ghs_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b/g,
    summary: '[REDACTED_GITHUB_TOKEN]',
  },
  {
    id: 'aws_access_key',
    re: /\bAKIA[0-9A-Z]{16}\b/g,
    summary: '[REDACTED_AWS_ACCESS_KEY]',
  },
  {
    id: 'slack_token',
    re: /\bxox[baprs]-[0-9A-Za-z-]{10,}\b/g,
    summary: '[REDACTED_SLACK_TOKEN]',
  },
  {
    id: 'private_key_pem',
    re: /-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----/g,
    summary: '[REDACTED_PRIVATE_KEY_BLOCK]',
  },
  {
    id: 'age_private_key',
    re: /\bAGE-SECRET-KEY-1[A-Z0-9]{50,}\b/g,
    summary: '[REDACTED_AGE_PRIVATE_KEY]',
  },
];

const JWT_RE = /\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\b/g;
const DB_URI_RE = /\b(?:postgres|postgresql|mysql|mongodb(?:\+srv)?|redis):\/\/([^:\s"'`]+):([^@\s"'`]+)@[^\s"'`]+/gi;
const BROWSER_PRIV_RE = /\b(?:service_role|SUPABASE_SERVICE_ROLE(?:_KEY)?|sb_secret_)\b/g;

// Phone number patterns bounded to avoid hex/base64/minified-code false positives.
const PHONE_DATA_RE = /(?<![A-Za-z0-9_/-])(?:(?:\+62|62|0)8\d{1,3}[-.\s]?\d{3,4}[-.\s]?\d{3,5}|\(0\d{2,3}\)\s*\d{5,8}|0(?:21|22|24|31|61|711|721|725|411|541|542)[-\s]\d{6,8})(?![A-Za-z0-9_])/g;
const SQL_OP_INSERT_RE = /\bINSERT\s+INTO\s+(?:public\.)?(?:ax_warranty_work_orders|ax_warranty_work_order_import_issues)\b/gi;

// Personal email exposure in docs or active workflows.
const PERSONAL_EMAIL_RE = /\b[A-Za-z0-9._%+-]+@(?:gmail|yahoo|hotmail|outlook|live|icloud)\.[A-Za-z]{2,}\b/gi;

// Workflow secret email logging (e.g., echo "... ${E2E_TEST_EMAIL}" or secrets.E2E_TEST_EMAIL).
const WORKFLOW_EMAIL_LOG_RE = /\b(?:echo|printf|console\.log|print)\b[^\n]*(?:\$\{?\w*EMAIL\w*\}?|secrets\.\w*EMAIL\w*)/gi;

// Operational identifier patterns (strictly scoped to avoid false positives on legacy runtime/migrations/fixtures).
const SDLG_FLEET_SERIAL_RE = /\bVLG[A-Z][0-9]{3}[A-Z0-9]{3}[0-9]{6,7}\b/g;
const AX_WORK_ORDER_RE = /\bWO2[0-9]{7}\b/g;
const WARRANTY_CLAIM_ID_RE = /\b[0-9]{4}-202[0-9]-SDLG-PFR\b/g;
const AX_ACCOUNT_KV_RE = /(?:["']?(?:customer_account|ax_account|customer_code)["']?\s*[:=]\s*["']?)([A-Z0-9][A-Z0-9_-]{2,19})(?:["']?)/gi;

const SYNTHETIC_MARKER_RE = /(?:synthetic|synth|example|dummy|placeholder|redacted|masked|test)/i;
const ACCOUNT_NON_VALUE_WORDS = new Set([
  'null', 'none', 'string', 'text', 'varchar', 'uuid', 'number', 'integer',
  'when', 'from', 'with', 'into', 'values', 'value', 'column', 'field',
  'customers', 'customer', 'code', 'account', 'not', 'required', 'optional',
]);

// File categories scanned broadly for operational phone numbers.
function shouldScanPhones(rel, ext) {
  if (
    rel.startsWith('supabase/seed/') ||
    rel.startsWith('supabase/migrations/') ||
    rel.startsWith('docs/') ||
    rel.startsWith('.github/workflows/') ||
    rel === 'DECISIONS.md' ||
    rel === 'README.md' ||
    rel === 'AGENTS.md'
  ) {
    return true;
  }
  return ext === '.csv' || ext === '.sql' || ext === '.md' || ext === '.txt' || ext === '.json' || ext === '.yml' || ext === '.yaml';
}

function shouldScanPersonalEmails(rel) {
  return (
    rel === 'DECISIONS.md' ||
    rel.startsWith('docs/') ||
    rel.startsWith('.github/workflows/')
  );
}

function shouldScanFleetSerials(rel, ext, inZip) {
  if (inZip) return true;
  return (
    rel.startsWith('docs/') ||
    rel.startsWith('supabase/seed/') ||
    rel.startsWith('.github/workflows/') ||
    rel === 'DECISIONS.md' ||
    rel === 'README.md' ||
    rel === 'AGENTS.md' ||
    ext === '.csv'
  );
}

function shouldScanOperationalWo(rel, ext, inZip) {
  if (inZip) return true;
  return (
    rel.startsWith('supabase/seed/') ||
    rel.startsWith('.github/workflows/') ||
    rel.startsWith('docs/audits/') ||
    rel.startsWith('docs/business/') ||
    rel.startsWith('docs/architecture/') ||
    rel === 'docs/SERIAL_CORRECTION_MEMORY.md' ||
    rel === 'docs/TAXONOMY_COMPONENT_POLICY.md' ||
    rel === 'DECISIONS.md' ||
    ext === '.csv'
  );
}

function shouldScanOperationalClaimId(rel, ext, inZip) {
  if (inZip) return true;
  return (
    rel.startsWith('supabase/seed/') ||
    rel.startsWith('.github/workflows/') ||
    rel.startsWith('docs/audits/') ||
    rel.startsWith('docs/architecture/') ||
    rel === 'docs/business/DATA_QUALITY.md' ||
    rel === 'docs/business/CUSTOMER_MASTER.md' ||
    rel === 'docs/business/WARRANTY_LOGIC.md' ||
    rel === 'docs/TAXONOMY_COMPONENT_POLICY.md' ||
    rel === 'DECISIONS.md' ||
    ext === '.csv'
  );
}

function shouldScanStructuredDataRecords(rel, ext, inZip) {
  const base = path.basename(rel);
  if (
    base === 'package.json' ||
    base === 'package-lock.json' ||
    base === 'metadata.json' ||
    rel === '.bolt/mcp.json' ||
    rel === 'production-verify/report.json'
  ) {
    return false;
  }
  return inZip || rel.startsWith('supabase/seed/') || ext === '.csv' || ext === '.json';
}

function isSyntheticValue(val) {
  return SYNTHETIC_MARKER_RE.test(String(val || ''));
}

function inspectStructuredRecords(rel, ext, text) {
  if (ext === '.json') {
    let parsed;
    try {
      parsed = JSON.parse(text);
    } catch {
      return;
    }
    const queue = [parsed];
    let objIdx = 0;
    while (queue.length > 0) {
      const cur = queue.shift();
      if (!cur || typeof cur !== 'object') continue;
      if (Array.isArray(cur)) {
        for (const item of cur) queue.push(item);
        continue;
      }
      const keys = Object.keys(cur);
      const hasEquipKey = keys.some((k) =>
        /^(?:serial_no|chassis_no|wo_no|dealer_wo_so|machine_id|claim_id|device_number)$/i.test(k)
      );
      if (hasEquipKey) {
        if (cur.customer_account && !isSyntheticValue(cur.customer_account)) {
          report('ax_customer_account_exposure', rel, 1, `[REDACTED_AX_CUSTOMER_ACCOUNT record_index=${objIdx}]`);
        }
        const custFields = ['delivery_name', 'custodian', 'person_in_charge', 'customer_name', 'source_customer'];
        for (const field of custFields) {
          if (cur[field] && typeof cur[field] === 'string' && !isSyntheticValue(cur[field])) {
            report('customer_equipment_record_pii', rel, 1, `[REDACTED_CUSTOMER_EQUIPMENT_RECORD field=${field} record_index=${objIdx}]`);
          }
        }
      }
      objIdx++;
      for (const v of Object.values(cur)) {
        if (v && typeof v === 'object') queue.push(v);
      }
    }
    return;
  }

  if (ext === '.csv') {
    const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
    if (lines.length < 2) return;
    const headers = lines[0].split(',').map((h) => h.trim().replace(/^"|"$/g, '').toLowerCase());
    const hasEquipCol = headers.some((h) =>
      /^(?:serial_no|chassis_no|wo_no|dealer_wo_so|machine_id|claim_id|device_number)$/.test(h)
    );
    if (!hasEquipCol) return;
    const acctCols = headers
      .map((h, i) => (/^(?:customer_account|ax_account|customer_code)$/.test(h) ? i : -1))
      .filter((i) => i >= 0);
    const custCols = headers
      .map((h, i) => (/^(?:delivery_name|custodian|person_in_charge|customer_name|source_customer)$/.test(h) ? i : -1))
      .filter((i) => i >= 0);

    for (let rowIdx = 1; rowIdx < lines.length; rowIdx++) {
      const cells = lines[rowIdx].split(',').map((c) => c.trim().replace(/^"|"$/g, ''));
      for (const col of acctCols) {
        const val = cells[col];
        if (val && !isSyntheticValue(val)) {
          report('ax_customer_account_exposure', rel, rowIdx + 1, '[REDACTED_AX_CUSTOMER_ACCOUNT]');
        }
      }
      for (const col of custCols) {
        const val = cells[col];
        if (val && !isSyntheticValue(val)) {
          report('customer_equipment_record_pii', rel, rowIdx + 1, `[REDACTED_CUSTOMER_EQUIPMENT_RECORD col=${headers[col]}]`);
        }
      }
    }
  }
}

let allowedAnonJwtCount = 0;

function scanTextContent(rel, text, opts = {}) {
  const ext = path.extname(rel).toLowerCase();
  const inZip = Boolean(opts.inZip);

  // 1. Standard privileged secret patterns
  for (const rule of SECRET_RULES) {
    rule.re.lastIndex = 0;
    let match;
    while ((match = rule.re.exec(text)) !== null) {
      report(rule.id, rel, lineNumberAt(text, match.index), rule.summary);
    }
  }

  // 2. JWT inspection: allow Supabase public anon key, block service_role & unknown JWTs
  JWT_RE.lastIndex = 0;
  let jwtMatch;
  while ((jwtMatch = JWT_RE.exec(text)) !== null) {
    const payload = decodeJwtPayload(jwtMatch[0]);
    if (payload && payload.iss === 'supabase' && payload.role === 'anon') {
      allowedAnonJwtCount++;
      continue;
    }
    const roleLabel = payload && payload.role ? String(payload.role) : 'unknown';
    report('privileged_or_unknown_jwt', rel, lineNumberAt(text, jwtMatch.index), `[REDACTED_JWT role=${roleLabel}]`);
  }

  // 3. Database connection strings with non-placeholder credentials
  DB_URI_RE.lastIndex = 0;
  let dbMatch;
  while ((dbMatch = DB_URI_RE.exec(text)) !== null) {
    const password = dbMatch[2];
    if (!isPlaceholderPassword(password)) {
      report('db_connection_string_credential', rel, lineNumberAt(text, dbMatch.index), '[REDACTED_DB_CONNECTION_URI]');
    }
  }

  // 4. Browser-delivered privileged credential references
  if (!inZip && isBrowserDelivered(rel)) {
    BROWSER_PRIV_RE.lastIndex = 0;
    let privMatch;
    while ((privMatch = BROWSER_PRIV_RE.exec(text)) !== null) {
      report('browser_privileged_marker', rel, lineNumberAt(text, privMatch.index), '[REDACTED_PRIVILEGED_MARKER_IN_CLIENT_BUNDLE]');
    }
  }

  // 5. Broad operational phone-number scanning across text/doc/data/workflow files and ZIP text entries
  if (inZip || shouldScanPhones(rel, ext)) {
    // Skip package-lock / lockfiles which contain integrity/version metadata, not operational PII
    const base = path.basename(rel);
    if (base !== 'package-lock.json' && base !== 'bun.lock' && base !== 'bun.lockb') {
      PHONE_DATA_RE.lastIndex = 0;
      let phoneMatch;
      while ((phoneMatch = PHONE_DATA_RE.exec(text)) !== null) {
        const idx = phoneMatch.index;
        const lineStart = text.lastIndexOf('\n', idx) + 1;
        const lineEndRaw = text.indexOf('\n', idx);
        const lineText = text.slice(lineStart, lineEndRaw === -1 ? text.length : lineEndRaw);
        // Ignore commit hashes, URLs with numeric IDs, or ISO timestamps
        if (/https?:\/\/[^\s]*\d{10,}/.test(lineText)) continue;
        report('phone_number_exposure', rel, lineNumberAt(text, idx), '[REDACTED_PHONE_PATTERN]');
      }
    }
  }

  // 6. Personal email exposure in docs and active workflows
  if (!inZip && shouldScanPersonalEmails(rel)) {
    PERSONAL_EMAIL_RE.lastIndex = 0;
    let emailMatch;
    while ((emailMatch = PERSONAL_EMAIL_RE.exec(text)) !== null) {
      report('personal_email_exposure', rel, lineNumberAt(text, emailMatch.index), '[REDACTED_EMAIL_ADDRESS]');
    }
  }

  // 7. Active GitHub Actions workflow security checks
  if (!inZip && rel.startsWith('.github/workflows/') && (ext === '.yml' || ext === '.yaml')) {
    // 7a. Secret email logging
    WORKFLOW_EMAIL_LOG_RE.lastIndex = 0;
    let logMatch;
    while ((logMatch = WORKFLOW_EMAIL_LOG_RE.exec(text)) !== null) {
      report('workflow_email_log_leak', rel, lineNumberAt(text, logMatch.index), '[REDACTED_WORKFLOW_EMAIL_LOG]');
    }

    // 7b. Unencrypted database backup artifact uploads
    const performsDbDump = /\b(?:pg_dump|supabase\s+db\s+dump)\b/.test(text);
    const uploadsArtifact = /actions\/upload-artifact@/i.test(text);
    if (performsDbDump && uploadsArtifact) {
      const hasEncryptionStep = /\bage\s+-[^\n]*r\b/.test(text) || /\bgpg\b[^\n]*--encrypt\b/.test(text);
      const hasEncryptionKey = /\bBACKUP_(?:AGE|GPG)_PUBLIC_KEY\b/.test(text);
      const uploadsRawPath = /^\s*path:\s*(?:backup\/?|\S+\.(?:sql|dump|tar\.gz|tgz))\s*$/m.test(text);
      if (!hasEncryptionStep || !hasEncryptionKey || uploadsRawPath) {
        report(
          'unencrypted_backup_artifact_upload',
          rel,
          1,
          '[REDACTED_UNENCRYPTED_BACKUP_WORKFLOW]'
        );
      }
    }
  }

  // 8. Operational AX SQL inserts in migrations
  if (!inZip && rel.startsWith('supabase/migrations/') && ext === '.sql') {
    SQL_OP_INSERT_RE.lastIndex = 0;
    let insMatch;
    while ((insMatch = SQL_OP_INSERT_RE.exec(text)) !== null) {
      report('operational_ax_sql_insert', rel, lineNumberAt(text, insMatch.index), '[REDACTED_OPERATIONAL_SQL_INSERT]');
    }
  }

  // 9. Non-synthetic AX seed JSON validation
  if (!inZip && rel.startsWith('supabase/seed/') && ext === '.json') {
    try {
      const parsed = JSON.parse(text);
      const recs = Array.isArray(parsed.records) ? parsed.records : [];
      if (recs.length > 0 && parsed.synthetic !== true) {
        report('non_synthetic_seed_records', rel, 1, `[REDACTED_SEED_FILE records=${recs.length} synthetic!=true]`);
      }
      for (const [idx, row] of recs.entries()) {
        if (!row || typeof row !== 'object') continue;
        if (row.mobile_phone || row.telephone) {
          report('seed_phone_field_populated', rel, 1, `[REDACTED_SEED_PHONE record_index=${idx}]`);
        }
        if (row.customer_account && !isSyntheticValue(row.customer_account)) {
          report('ax_customer_account_exposure', rel, 1, `[REDACTED_SEED_ACCOUNT record_index=${idx}]`);
        }
        const custFields = [row.delivery_name, row.custodian, row.person_in_charge].filter(Boolean);
        if (custFields.length > 0 && custFields.some((val) => !isSyntheticValue(val))) {
          report('seed_non_synthetic_identity', rel, 1, `[REDACTED_SEED_IDENTITY record_index=${idx}]`);
        }
      }
    } catch {
      report('invalid_seed_json', rel, 1, '[INVALID_JSON_IN_SUPABASE_SEED]');
    }
  }

  // 10. Operational equipment / WO / claim / AX account identifier checks (scoped to docs, seeds, CSVs, workflows, ZIPs)
  if (shouldScanFleetSerials(rel, ext, inZip)) {
    SDLG_FLEET_SERIAL_RE.lastIndex = 0;
    let snMatch;
    while ((snMatch = SDLG_FLEET_SERIAL_RE.exec(text)) !== null) {
      if (!isSyntheticValue(snMatch[0]) && !/000000$/.test(snMatch[0])) {
        report('sdlg_fleet_serial_exposure', rel, lineNumberAt(text, snMatch.index), '[REDACTED_SDLG_FLEET_SERIAL]');
      }
    }
  }

  if (shouldScanOperationalWo(rel, ext, inZip)) {
    AX_WORK_ORDER_RE.lastIndex = 0;
    let woMatch;
    while ((woMatch = AX_WORK_ORDER_RE.exec(text)) !== null) {
      report('operational_work_order_exposure', rel, lineNumberAt(text, woMatch.index), '[REDACTED_AX_WORK_ORDER_ID]');
    }
  }

  if (shouldScanOperationalClaimId(rel, ext, inZip)) {
    WARRANTY_CLAIM_ID_RE.lastIndex = 0;
    let clmMatch;
    while ((clmMatch = WARRANTY_CLAIM_ID_RE.exec(text)) !== null) {
      report('operational_claim_id_exposure', rel, lineNumberAt(text, clmMatch.index), '[REDACTED_WARRANTY_CLAIM_ID]');
    }
  }

  if (inZip || rel.startsWith('docs/') || rel === 'DECISIONS.md' || rel.startsWith('.github/workflows/')) {
    AX_ACCOUNT_KV_RE.lastIndex = 0;
    let acctMatch;
    while ((acctMatch = AX_ACCOUNT_KV_RE.exec(text)) !== null) {
      const val = acctMatch[1];
      if (!val || isSyntheticValue(val) || ACCOUNT_NON_VALUE_WORDS.has(val.toLowerCase())) continue;
      if (/\d/.test(val)) {
        report('ax_customer_account_exposure', rel, lineNumberAt(text, acctMatch.index), '[REDACTED_AX_CUSTOMER_ACCOUNT]');
      }
    }
  }

  if (shouldScanStructuredDataRecords(rel, ext, inZip) && !rel.startsWith('supabase/seed/')) {
    inspectStructuredRecords(rel, ext, text);
  }
}

function scanZipArchive(rel, fullPath) {
  const py = [
    'import json, sys, zipfile',
    'MAX_ENTRIES = 200',
    'MAX_ENTRY_BYTES = 5 * 1024 * 1024',
    'MAX_TOTAL_BYTES = 25 * 1024 * 1024',
    'path = sys.argv[1]',
    'out = {"entries": [], "error": None}',
    'try:',
    '    with zipfile.ZipFile(path, "r") as zf:',
    '        infos = zf.infolist()',
    '        if len(infos) > MAX_ENTRIES:',
    '            out["error"] = "zip_entry_limit_exceeded"',
    '        else:',
    '            total = 0',
    '            for info in infos:',
    '                if info.is_dir():',
    '                    continue',
    '                if ".." in info.filename.split("/") or info.filename.startswith("/"):',
    '                    out["error"] = "zip_unsafe_path"',
    '                    break',
    '                if info.file_size > MAX_ENTRY_BYTES or (total + info.file_size) > MAX_TOTAL_BYTES:',
    '                    out["error"] = "zip_size_limit_exceeded"',
    '                    break',
    '                data = zf.read(info.filename)',
    '                total += len(data)',
    '                if b"\\x00" in data:',
    '                    continue',
    '                out["entries"].append({"name": info.filename, "text": data.decode("utf-8", errors="replace")})',
    'except Exception:',
    '    out["error"] = "zip_read_failed"',
    'sys.stdout.write(json.dumps(out))',
  ].join('\n');

  let parsed;
  try {
    const stdout = execFileSync('python3', ['-c', py, fullPath], {
      maxBuffer: 32 * 1024 * 1024,
      encoding: 'utf8',
    });
    parsed = JSON.parse(stdout);
  } catch {
    report('zip_scan_error', rel, 1, '[REDACTED_ZIP_SCAN_ERROR]');
    return 0;
  }

  if (parsed.error) {
    report(parsed.error, rel, 1, '[REDACTED_ZIP_VALIDATION_FAILURE]');
    return 0;
  }

  let count = 0;
  for (const entry of parsed.entries || []) {
    scanTextContent(`${rel}::${entry.name}`, entry.text, { inZip: true });
    count++;
  }
  return count;
}

const { mode, files } = collectFiles();
let scannedCount = 0;
let zipArchivesScanned = 0;
let zipEntriesScanned = 0;

for (const rel of files) {
  if (rel === SELF_RELATIVE) continue;
  const ext = path.extname(rel).toLowerCase();
  const full = path.join(rootDir, rel);

  if (ext === '.zip') {
    zipArchivesScanned++;
    zipEntriesScanned += scanZipArchive(rel, full);
    continue;
  }

  if (BINARY_EXTS.has(ext)) continue;

  let buf;
  try {
    buf = fs.readFileSync(full);
  } catch {
    continue;
  }
  if (buf.includes(0)) continue;

  const text = buf.toString('utf8');
  scannedCount++;
  scanTextContent(rel, text, { inZip: false });
}

console.log(`Scan mode: ${mode}`);
console.log(`Files scanned: ${scannedCount} (excluding binary assets and scanner script)`);
console.log(`ZIP archives scanned: ${zipArchivesScanned} (${zipEntriesScanned} text entries)`);
console.log(`Allowed Supabase public anon JWT occurrences: ${allowedAnonJwtCount}`);

if (findings.length > 0) {
  console.error(`Findings detected: ${findings.length}`);
  for (const f of findings) {
    console.error(`FAIL [${f.rule}] ${f.file}:${f.line} ${f.summary}`);
  }
  console.error('=== FAILED ===');
  process.exit(1);
}

console.log('Findings detected: 0');
console.log('=== PASSED ===');
NODE
