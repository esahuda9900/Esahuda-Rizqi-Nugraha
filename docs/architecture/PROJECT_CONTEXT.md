# SDLG Warranty Claim Web App — Permanent Project Context

Last updated: 2026-10-13 (GitHub Pages is production. RLS helpers moved off the Data API.)

## Purpose
Internal web application for monitoring and managing SDLG warranty claims, replacing repetitive Excel/manual tracking while preserving the existing warranty business rules.

## Current production baseline

| Layer | Value |
|-------|-------|
| Production frontend host | GitHub Pages — https://esahuda9900.github.io/Esahuda-Rizqi-Nugraha/ |
| Git branch | main |
| Repository | esahuda9900/Esahuda-Rizqi-Nugraha |
| Supabase project | frqvelcreczmnofldrga (SDLG Warranty Claim, ap-southeast-2) |

## Technology
- Frontend: monolithic index.html + extracted modules/*.js
- Database / Auth / RPC: Supabase (Postgres 17, RLS, SECURITY DEFINER claim RPCs)
- Hosting: **GitHub Pages only**. Cloudflare Workers and Vercel are retired. `.github/workflows/deploy-cloudflare.yml` is archived and does not deploy.
- Source control: GitHub

## Core business workflow
Technical Support / Branch → Warranty → SDLG audit → Settlement / Payment → Finance billing → Final rebalancing.
The application must distinguish current action/status, workflow milestone/history, next action/follow-up, and eligibility decision versus operational claim status.

## Canonical warranty engine
The canonical warranty decision function is public.sdlg_warranty_resolve_claim(claim_id).
The frontend should prefer the canonical RPC and must not silently replace it with legacy warranty logic.

### Agreed warranty-routing model (2026-09-23)
The application must assess two separate warranty layers:
- SDLG Warranty — principal warranty eligibility based on B/L ceiling, policy duration, and HM.
- Marketing Warranty — company/internal coverage checked from Sales Date after SDLG OOW.
- Final Route — SDLG, Marketing, Review Required, or applicable non-warranty handling.

Agreed operational rule:
- B/L before 2026-01-01 is treated as Contract Customer.
- B/L on/after 2026-01-01 uses authoritative Contract Customer evidence.
- SDLG B/L maximum = applicable warranty duration + 6 months.
- SDLG effective calendar expiry uses the earlier applicable Sales Date warranty expiry and B/L ceiling.
- HM remains a separate 'whichever comes first' limit.
- SDLG OOW must not automatically mean no warranty; Marketing warranty must still be evaluated.
- Unresolved component policy category means REVIEW REQUIRED, even when part identity is known.

Full durable logic is documented in WARRANTY_LOGIC.md.

## Auto-enrichment / master-resolution target (2026-09-23)
After parsing, the application should automatically:
1. Resolve canonical machine.
2. Resolve exact AX WO when supplied.
3. Resolve operational customer from AX WO evidence (customer account / delivery name / custodian) into normalized customer master.
4. Resolve operational branch from AX WO evidence (location / primary resource / primary resource group).
5. Preserve source customer / source branch separately from normalized values.
6. Persist normalized FKs and provenance/confidence where appropriate.
7. Feed the enriched context into the canonical warranty engine.

AX WO is the operational source of truth for current warranty repair context. Do not invent machine/customer/branch relationships from weak matches.

For an illustrative E6210F enrichment example (syntheticized identifiers):
- source customer was `PT. EXAMPLE AUTO SERVICE`
- AX WO `WO-SYNTH-0041` showed account `SYNTH-4018`, delivery/custodian `EXAMPLE TRANS CV.`
- normalized customer master is `PT. EXAMPLE TRANS`
- AX location/resource evidence resolves branch to `BRANCH-SOUTH` (e.g., regional field resource group).

Do not automatically set machines.branch_id unless that field is explicitly defined as current/home machine branch; claim/WO branch is safer.

## Current important database objects
- public.claims — primary claim table
- public.claim_warranty_resolution_v — compatibility/read view for warranty resolution data
- public.sdlg_warranty_resolve_claim(claim_id) — canonical warranty resolver
- public.app_user_roles — application role mapping used by claims RLS policies
- public.free_tier_db_health — read-only size/volume monitor (authenticated only)
- private.private_has_active_app_role() and private.private_is_global_reader() — RLS helpers, not Data API endpoints
- private.is_admin() — used by app_user_roles policies, also not a Data API endpoint

## Security model
Claims access is authenticated and role/branch controlled through RLS policies. Admin/Warranty Admin can write; Viewer can read; Branch User is restricted by branch. Database authorization is the security boundary; UI visibility is not sufficient authorization.

Intentional public RPCs, each gated by private_is_warranty_claim_writer():
- create_sdlg_claim
- update_sdlg_claim
- resolve_sdlg_claim_context
- sdlg_resolve_or_create_branch

Do not revoke EXECUTE on those four. The app calls them. The linter warning is expected.

Do not drop unused indexes just because the performance linter lists them. The database is about 72 MB; those indexes are cheap and several match real lookup paths.

Leaked-password protection is a Supabase Auth dashboard setting (Authentication → Email → Password security). It cannot be migrated in SQL.

## Current build system warning
Production currently uses scripts/pages_prepare_index.py against the monolithic index.html at deploy time. This is legacy technical debt and a primary regression risk. New fixes must avoid broad/global source rewriting and should be isolated whenever possible.

Portal input has one writer: the React liveClaim fetch injected by pages_prepare. Do not load modules/sdlg-input-hydrate.js or modules/sdlg-inline-enforcer.js. Both write the same fields on a timer.

## Expert operating posture (updated 2026-10-13)
- Production host is GitHub Pages. Verify on https://esahuda9900.github.io/Esahuda-Rizqi-Nugraha/ — not on workers.dev.
- No new regex injectors for routine fixes.
- Domain logic stays in Supabase.
- Free-tier headroom is protected.
- Branch users are not invented here. Add a real person before testing the branch_user RLS path.

## Engineering rule
Never fix one visible error by changing unrelated behavior. Every change must identify root cause, apply the smallest safe fix, run regression checks, and verify production afterward on the GitHub Pages URL.

## Latest Production State — 2026-09-23
Illustrative reference claim (`SYNTH-CLM-0241`, redacted) resolves through the canonical warranty engine as **SDLG OUT_OF_WARRANTY → Marketing IN_WARRANTY → final route MARKETING**. Exact AX WO (`WO-SYNTH-0041`, redacted) enrichment remains active (machine/customer/branch links populated while source customer text is preserved). Exact part `SLG-4120016088001` is classified as Excavator / Other parts through a controlled `MANUAL_APPROVAL` mapping with HIGH confidence; this is an application routing classification, not an assertion that SDLG's policy explicitly names the part category.
