# Claim ↔ AX Work Order Reconciliation — 2026-09-22

## Evidence snapshot

Source: `public.claim_wo_reconciliation_summary_v` and `public.claim_wo_reconciliation_v`.

Active claims: **526**

- WO matched: 465
- WO not found in AX: 36
- AX WO canceled: 3
- AX WO non-warranty type: 14
- Claim WO missing: **1**
- Serial mismatch: **9**
- Serial match: 435
- Serial source missing: 0

This audit is read-only. **No claim, WO, warranty, or financial data was changed.**

## Manual reconciliation queue

### Serial mismatches (9)

> Note: Operational claim IDs, work order numbers, machine serial numbers, and customer names in this public repository snapshot have been masked/syntheticized. Exact discrepancy counts and reconciliation classifications are preserved; reconcile against live Supabase views (`public.claim_wo_reconciliation_v`).

| Claim ID (masked) | Claim WO (masked) | Claim serial (masked) | AX WO (masked) | AX serial (masked) | AX chassis (masked) | AX status/type | Reconciliation status |
|---|---|---|---|---|---|---|---|
| SYNTH-CLM-001 | WO-SYNTH-001 | VLGL956H[MASKED-01A] | WO-SYNTH-001 | VLGL956H[MASKED-01B] | VLGL956H[MASKED-01A] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-002 | WO-SYNTH-002 | VLGE655F[MASKED-02A] | WO-SYNTH-002 | [SHORT-02B] | VLGE655F[MASKED-02B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-003 | WO-SYNTH-003 | VLGE613F[MASKED-03A] | WO-SYNTH-003 | VLGE613F[MASKED-03B] | VLGE613F[MASKED-03B] | Created / MW | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-004 | WO-SYNTH-004 | VLGE621F[MASKED-04A] | WO-SYNTH-004 | VLGE606F[MASKED-04B] | VLGE606F[MASKED-04B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-005 | WO-SYNTH-005 | VLGE621F[MASKED-05A] | WO-SYNTH-005 | VLGE635H[MASKED-05B] | VLGE635H[MASKED-05B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-006 | WO-SYNTH-006 | VLGE608F[MASKED-06A] | WO-SYNTH-006 | [SHORT-06B] | VLGG922F[MASKED-06B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-007 | WO-SYNTH-007 | VLGE613F[MASKED-07A] | WO-SYNTH-007 | VLGE613F[MASKED-07B] | VLGE613F[MASKED-07B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |
| SYNTH-CLM-008 | WO-SYNTH-008 | VLGE608F[MASKED-08A] | WO-SYNTH-008 | VLGE608F[MASKED-08B] | VLGE608F[MASKED-08B] | Canceled / WAR | AX_WO_CANCELED + serial mismatch |
| SYNTH-CLM-009 | WO-SYNTH-009 | VLGE613F[MASKED-09A] | WO-SYNTH-009 | VLGE613F[MASKED-09B] | VLGE613F[MASKED-09B] | Closed / WAR | AX_WO_SERIAL_MISMATCH |

### Missing claim WO (1)

| Claim ID (masked) | Branch | Model | Claim serial (masked) | Customer (synthetic) | Claim WO | AX match |
|---|---|---|---|---|---|---|
| SYNTH-CLM-010 | BRANCH-EAST | L936H | VLGL936H[MASKED-10] | PT. EXAMPLE CUSTOMER A | **blank** | **WO not found in AX** |

## Manual reconciliation procedure

For each row, reconcile against the authoritative AX source/export and supporting service evidence. Record the confirmed serial/chassis, WO identity, reason for mismatch, evidence reference, reviewer, and reconciliation date.

Do **not** auto-fill `claims` or `ax_warranty_work_orders` from this report.

## Status

**MANUAL REVIEW REQUIRED**

This file records the observed discrepancy set only. It is not a data correction log.
