#!/usr/bin/env node
'use strict';

/**
 * Synthetic negative and positive regression suite for scripts/scan-secrets.sh.
 *
 * Verifies:
 * 1. Privileged JWTs are detected (and never printed in raw form).
 * 2. Database credentials in URIs are detected (and never printed in raw form).
 * 3. Phone numbers in docs, SQL, and ZIP entries are detected (and never printed).
 * 4. Non-synthetic AX seed records are detected (and never printed).
 * 5. Unencrypted database backup artifact upload workflows are detected.
 * 6. Email leakage in workflow logs and literal personal emails are detected (and never printed).
 * 7. AGE private keys are detected (and never printed).
 * 8. Legitimate Supabase public anon JWTs and synthetic AX fixtures PASS cleanly.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync, execFileSync } = require('node:child_process');

const SCANNER = path.resolve(__dirname, 'scan-secrets.sh');

function makeJwt(payloadObj) {
  const header = Buffer.from(JSON.stringify({ alg: 'HS256', typ: 'JWT' })).toString('base64url');
  const payload = Buffer.from(JSON.stringify(payloadObj)).toString('base64url');
  const sig = 'syntheticSignaturePadding0123456789abcdef';
  return `${header}.${payload}.${sig}`;
}

function runScannerOnTempDir(setupFn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sdlg-scan-test-'));
  try {
    setupFn(dir);
    const res = spawnSync('bash', [SCANNER, dir], { encoding: 'utf8' });
    return {
      status: res.status,
      stdout: res.stdout || '',
      stderr: res.stderr || '',
      combined: `${res.stdout || ''}\n${res.stderr || ''}`,
    };
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function writeFile(root, rel, content) {
  const full = path.join(root, rel);
  fs.mkdirSync(path.dirname(full), { recursive: true });
  fs.writeFileSync(full, content, 'utf8');
}

function createZip(zipPath, entries) {
  const py = [
    'import json, sys, zipfile',
    'zip_path = sys.argv[1]',
    'entries = json.loads(sys.argv[2])',
    'with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:',
    '    for name, body in entries.items():',
    '        zf.writestr(name, body)',
  ].join('\n');
  execFileSync('python3', ['-c', py, zipPath, JSON.stringify(entries)]);
}

let passed = 0;
function test(name, fn) {
  fn();
  passed++;
  console.log(`PASS: ${name}`);
}

// 1. Privileged JWT (service_role)
test('detects privileged JWT and redacts raw token', () => {
  const planted = makeJwt({
    iss: 'supabase',
    ref: 'syntheticref00000000',
    role: 'service_role',
    iat: 1700000000,
    exp: 1999999999,
  });
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/note.md', `Token: ${planted}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for privileged JWT');
  assert.match(res.combined, /FAIL \[privileged_or_unknown_jwt\]/);
  assert.equal(res.combined.includes(planted), false, 'Raw JWT must never appear in scanner output');
});

// 2. Database credentials URI
test('detects database credentials URI and redacts raw password', () => {
  const secretPw = ['Synth', 'DbPass', '987654!'].join('');
  const planted = ['postgresql', '://postgres:', secretPw, '@db.example.supabase.co:5432/postgres'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/db.md', `Connection: ${planted}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for DB credential URI');
  assert.match(res.combined, /FAIL \[db_connection_string_credential\]/);
  assert.equal(res.combined.includes(secretPw), false, 'Raw DB password must never appear in output');
  assert.equal(res.combined.includes(planted), false, 'Raw DB URI must never appear in output');
});

// 3. Phone numbers across docs & SQL
test('detects phone numbers in docs and SQL and redacts raw values', () => {
  const phoneA = ['+62', '812', '-3456-', '7890'].join('');
  const phoneB = ['0813', '9876', '5432'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/contact.md', `Contact PIC: ${phoneA}\n`);
    writeFile(dir, 'supabase/migrations/20990101_test.sql', `-- phone ${phoneB}\nSELECT 1;\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for phone number exposure');
  assert.match(res.combined, /FAIL \[phone_number_exposure\] docs\/contact\.md:/);
  assert.match(res.combined, /FAIL \[phone_number_exposure\] supabase\/migrations\/20990101_test\.sql:/);
  assert.equal(res.combined.includes(phoneA), false, 'Raw doc phone must never appear in output');
  assert.equal(res.combined.includes(phoneB), false, 'Raw SQL phone must never appear in output');
});

// 4. Non-synthetic AX seed records
test('detects non-synthetic AX seed records and redacts customer fields', () => {
  const custName = ['PT. Planted ', 'Operational ', 'Mining'].join('');
  const phone = ['0811', '2233', '4455'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(
      dir,
      'supabase/seed/ax_warranty_work_orders.json',
      JSON.stringify({
        synthetic: false,
        records: [
          {
            wo_no: 'WO-PLANTED-01',
            delivery_name: custName,
            mobile_phone: phone,
          },
        ],
      })
    );
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for non-synthetic seed');
  assert.match(res.combined, /FAIL \[non_synthetic_seed_records\]/);
  assert.match(res.combined, /FAIL \[seed_phone_field_populated\]/);
  assert.match(res.combined, /FAIL \[seed_non_synthetic_identity\]/);
  assert.equal(res.combined.includes(custName), false, 'Raw customer name must never appear in output');
  assert.equal(res.combined.includes(phone), false, 'Raw seed phone must never appear in output');
});

// 5. Unencrypted backup upload configuration
test('detects unencrypted database backup artifact upload workflow', () => {
  const badWorkflow = [
    'name: Bad Backup',
    'on: workflow_dispatch',
    'jobs:',
    '  backup:',
    '    runs-on: ubuntu-24.04',
    '    steps:',
    '      - run: pg_dump --file=backup/application.dump',
    '      - uses: actions/upload-artifact@v4',
    '        with:',
    '          name: raw-backup',
    '          path: backup/',
  ].join('\n');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, '.github/workflows/bad-backup.yml', badWorkflow);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for unencrypted backup upload');
  assert.match(res.combined, /FAIL \[unencrypted_backup_artifact_upload\]/);
});

// 6. Email leakage in workflow logs and literal personal emails
test('detects workflow email log leakage and literal personal emails without printing raw address', () => {
  const plantedEmail = ['planted.ops.user', '@', 'gmail', '.com'].join('');
  const badWorkflow = [
    'name: Bad Auth E2E',
    'on: workflow_dispatch',
    'jobs:',
    '  e2e:',
    '    runs-on: ubuntu-latest',
    '    steps:',
    '      - run: |',
    `          echo "Using ${plantedEmail}"`,
    '          echo "Configured: ${E2E_TEST_EMAIL}"',
  ].join('\n');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, '.github/workflows/bad-e2e.yml', badWorkflow);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for workflow email leak');
  assert.match(res.combined, /FAIL \[personal_email_exposure\]/);
  assert.match(res.combined, /FAIL \[workflow_email_log_leak\]/);
  assert.equal(res.combined.includes(plantedEmail), false, 'Raw email must never appear in output');
});

// 7. Secrets inside ZIP archives & AGE private keys
test('scans text entries inside ZIP archives and detects AGE private keys without printing secrets', () => {
  const plantedAgeKey = ['AGE-SECRET-KEY-1', 'Q'.repeat(58)].join('');
  const plantedPhone = ['+62', '815', '1111', '2222'].join('');
  const res = runScannerOnTempDir((dir) => {
    createZip(path.join(dir, 'bundle.zip'), {
      'notes.txt': `key=${plantedAgeKey}\nphone=${plantedPhone}\n`,
    });
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for secrets inside ZIP');
  assert.match(res.combined, /FAIL \[age_private_key\] bundle\.zip::notes\.txt:/);
  assert.match(res.combined, /FAIL \[phone_number_exposure\] bundle\.zip::notes\.txt:/);
  assert.equal(res.combined.includes(plantedAgeKey), false, 'Raw AGE key must never appear in output');
  assert.equal(res.combined.includes(plantedPhone), false, 'Raw ZIP phone must never appear in output');
});

// 8. Positive baseline: Supabase anon JWT + synthetic AX seed + encrypted backup workflow PASS cleanly
test('allows legitimate Supabase anon JWT, synthetic AX seed, placeholder DB URI, and encrypted backup workflow', () => {
  const anonJwt = makeJwt({
    iss: 'supabase',
    ref: 'syntheticref00000000',
    role: 'anon',
    iat: 1700000000,
    exp: 1999999999,
  });
  const goodWorkflow = [
    'name: Encrypted Backup',
    'on: workflow_dispatch',
    'jobs:',
    '  backup:',
    '    runs-on: ubuntu-24.04',
    '    env:',
    '      BACKUP_AGE_PUBLIC_KEY: ${{ secrets.BACKUP_AGE_PUBLIC_KEY }}',
    '    steps:',
    '      - run: |',
    '          pg_dump --file="$RUNNER_TEMP/backup-raw/application.dump"',
    '          age -r "$BACKUP_AGE_PUBLIC_KEY" -o "$RUNNER_TEMP/backup-upload/archive.tar.gz.age" "$RUNNER_TEMP/bundle.tar.gz"',
    '      - uses: actions/upload-artifact@v4',
    '        with:',
    '          name: encrypted-backup',
    '          path: ${{ runner.temp }}/backup-upload/',
  ].join('\n');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'index.html', `<script>const ANON="${anonJwt}";</script>\n`);
    writeFile(dir, 'docs/setup.md', 'postgresql://postgres:[YOUR_PASSWORD]@db.example.supabase.co:5432/postgres\n');
    writeFile(
      dir,
      'supabase/seed/ax_warranty_work_orders.json',
      JSON.stringify({
        synthetic: true,
        records: [
          {
            wo_no: 'WO-SYNTH-001',
            delivery_name: 'PT. EXAMPLE SYNTHETIC CORP',
            mobile_phone: null,
            telephone: null,
          },
        ],
      })
    );
    writeFile(dir, '.github/workflows/good-backup.yml', goodWorkflow);
    createZip(path.join(dir, 'clean.zip'), {
      'README.txt': 'Synthetic clean archive without credentials or phone numbers.\n',
    });
  });
  assert.equal(res.status, 0, `Expected exit 0 for clean synthetic repo, got ${res.status}:\n${res.combined}`);
  assert.match(res.combined, /Findings detected: 0/);
  assert.match(res.combined, /Allowed Supabase public anon JWT occurrences: 1/);
});

// 9. Operational SDLG fleet serial/chassis pattern
test('detects unmasked SDLG fleet serial in docs and redacts raw serial', () => {
  const plantedSerial = ['VLG', 'E621', 'FCN', '0699901'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/business/sample.md', `Unit serial: ${plantedSerial}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for SDLG fleet serial');
  assert.match(res.combined, /FAIL \[sdlg_fleet_serial_exposure\] docs\/business\/sample\.md:/);
  assert.equal(res.combined.includes(plantedSerial), false, 'Raw fleet serial must never appear in output');
});

// 10. Operational AX work order ID
test('detects operational AX work order ID in sanitized docs/CSVs and redacts raw WO', () => {
  const plantedWo = ['WO', '2609', '9901'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/audits/sample-audit.md', `Matched WO: ${plantedWo}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for operational WO ID');
  assert.match(res.combined, /FAIL \[operational_work_order_exposure\] docs\/audits\/sample-audit\.md:/);
  assert.equal(res.combined.includes(plantedWo), false, 'Raw WO ID must never appear in output');
});

// 11. Operational warranty claim ID
test('detects operational warranty claim ID in audit docs and redacts raw claim ID', () => {
  const plantedClaim = ['0999', '-', '2026', '-SDLG-PFR'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(dir, 'docs/audits/sample-audit.md', `Claim: ${plantedClaim}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for operational claim ID');
  assert.match(res.combined, /FAIL \[operational_claim_id_exposure\] docs\/audits\/sample-audit\.md:/);
  assert.equal(res.combined.includes(plantedClaim), false, 'Raw claim ID must never appear in output');
});

// 12. AX customer account & customer name associated with structured operational equipment record
test('detects AX customer account and customer name in structured CSV/JSON equipment records without printing raw values', () => {
  const plantedAcct = ['ACC', '88412'].join('');
  const plantedCustomer = ['PT. Planted ', 'Heavy ', 'Quarry'].join('');
  const plantedSerial = ['VLG', 'L956', 'HCR', '0699902'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(
      dir,
      'exports/claims_export.csv',
      [
        'wo_no,serial_no,customer_account,delivery_name',
        `WO-SYNTH-99,${plantedSerial},${plantedAcct},${plantedCustomer}`,
      ].join('\n') + '\n'
    );
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for structured customer-equipment CSV');
  assert.match(res.combined, /FAIL \[sdlg_fleet_serial_exposure\] exports\/claims_export\.csv:2/);
  assert.match(res.combined, /FAIL \[ax_customer_account_exposure\] exports\/claims_export\.csv:2/);
  assert.match(res.combined, /FAIL \[customer_equipment_record_pii\] exports\/claims_export\.csv:2/);
  assert.equal(res.combined.includes(plantedAcct), false, 'Raw AX account must never appear in output');
  assert.equal(res.combined.includes(plantedCustomer), false, 'Raw customer name must never appear in output');
  assert.equal(res.combined.includes(plantedSerial), false, 'Raw serial must never appear in output');
});

// 13. Positive: masked/synthetic fleet serials, synthetic WOs/claims, and documented policy allowlists PASS cleanly
test('allows masked/synthetic equipment identifiers and documented policy/golden docs without false positives', () => {
  const res = runScannerOnTempDir((dir) => {
    writeFile(
      dir,
      'docs/business/WARRANTY_LOGIC.md',
      [
        'Serial = `VLGE621F[SYNTH0001]`; WO = `WO-SYNTH-0041`; Claim = `SYNTH-CLM-0241`.',
        'AX `customer_account` = `SYNTH-4018`; normalized master = `PT. EXAMPLE TRANS`.',
      ].join('\n') + '\n'
    );
    writeFile(
      dir,
      'docs/PRD.md',
      '1. **1 WO ≈ 1 active claim**, exception allowlist includes `WO26040309` only.\n'
    );
    writeFile(
      dir,
      'docs/runbooks/RUNBOOK.md',
      'Golden smoke claim ID: `0231-2026-SDLG-PFR`.\n'
    );
    writeFile(
      dir,
      'exports/synthetic_sample.csv',
      [
        'wo_no,serial_no,customer_account,delivery_name',
        'WO00000001,SYNTH956F00000001,SYNTH-0001,SYNTHETIC EXAMPLE CUSTOMER',
      ].join('\n') + '\n'
    );
  });
  assert.equal(res.status, 0, `Expected exit 0 for synthetic/allowlisted docs, got ${res.status}:\n${res.combined}`);
  assert.match(res.combined, /Findings detected: 0/);
});

// 14. Structured JSON equipment record & Markdown AX account key-value
test('detects customer-linked JSON equipment records and doc AX account assignments without printing raw values', () => {
  const plantedAcct = ['8841', '902'].join('');
  const plantedCust = ['CV. Planted ', 'Equipment ', 'Partner'].join('');
  const res = runScannerOnTempDir((dir) => {
    writeFile(
      dir,
      'exports/unit_snapshot.json',
      JSON.stringify({
        items: [
          {
            serial_no: 'SYNTH956F00000099',
            customer_account: plantedAcct,
            customer_name: plantedCust,
          },
        ],
      })
    );
    writeFile(dir, 'docs/business/note.md', `AX customer_account = ${plantedAcct}\n`);
  });
  assert.equal(res.status, 1, 'Expected non-zero exit code for JSON equipment PII and doc AX account');
  assert.match(res.combined, /FAIL \[ax_customer_account_exposure\] exports\/unit_snapshot\.json:/);
  assert.match(res.combined, /FAIL \[customer_equipment_record_pii\] exports\/unit_snapshot\.json:/);
  assert.match(res.combined, /FAIL \[ax_customer_account_exposure\] docs\/business\/note\.md:/);
  assert.equal(res.combined.includes(plantedAcct), false, 'Raw AX account must never appear in output');
  assert.equal(res.combined.includes(plantedCust), false, 'Raw customer name must never appear in output');
});

console.log(`All ${passed} scanner negative/positive tests PASSED.`);
