# Emergency Restore Checklist

## Scope & Readiness Classification

- **Tier 1 (Covered by `sdlg-supabase-backup.yml`)**: Application database snapshot restoration for PostgreSQL schemas **`public`** and **`private`** only.
- **Tier 2 (NOT covered by `sdlg-supabase-backup.yml`)**: Full Supabase application disaster recovery. The encrypted backup artifact explicitly **excludes**:
  - `auth` schema and authentication state (users, password hashes, identities, MFA/sessions, JWT signing keys, Auth dashboard settings).
  - `storage` schema metadata and Storage binary object files.
  - Edge Functions source code (`gemini-parse-claim`, `import-ax-warranty-wo`, etc.).
  - Edge Function secrets (`GEMINI_API_KEY`, server secrets) and Supabase project configuration.
  - Managed schemas (`realtime`, `extensions`, `supabase_migrations`) and global PostgreSQL roles.

Do **not** treat a Tier 1 database snapshot restore as complete Tier 2 disaster recovery until Auth, Storage, Edge Functions, secrets, and project configuration are independently restored and verified.

## Phase A — Verify & Decrypt Backup Artifact (Offline Workstation)

1. Confirm target project is **empty / disposable** (never restore directly over active production).
2. Download the GitHub Actions artifact `sdlg-application-backup-<run_id>` into a restricted directory (`chmod 700`).
3. Verify the artifact contains only the encrypted archive (`.tar.gz.age`), `manifest.txt`, and `SHA256SUMS.txt`.
4. Verify encrypted artifact integrity before decryption:
   ```bash
   sha256sum --check SHA256SUMS.txt
   ```
5. Retrieve the offline AGE private key (`AGE-SECRET-KEY-...`) from secure offline custody (never upload it to GitHub or store it in the repository) and decrypt:
   ```bash
   umask 077
   age -d -i /secure/offline/sdlg-backup-age.key \
     -o backup-bundle.tar.gz \
     sdlg-application-backup-<run_id>.tar.gz.age
   mkdir -m 700 extracted
   tar -C extracted -xzf backup-bundle.tar.gz
   (cd extracted && sha256sum --check SHA256SUMS.raw.txt)
   ```

## Phase B — Tier 1 Application Database Restore (`public` + `private`)

6. Enable required PostgreSQL extensions on the disposable target project.
7. Restore `public` and `private` schemas and data from `extracted/application.dump` (or `application_schema.sql` then `application_data.sql`) using PostgreSQL 17 `pg_restore` / `psql` with `--no-owner` while preserving grants and RLS policies.
8. **Foreign-key note (`auth.users`)**: Tables referencing `auth.users(id)` (including `public.wo_followups`) require corresponding user UUIDs to exist in `auth.users` before or during data restoration. Creating placeholder Auth users with matching UUIDs satisfies FK constraints for database testing **only** — it does **not** restore real user passwords, `auth.identities`, active sessions, or complete Auth state.
9. Remove decrypted local working files (`backup-bundle.tar.gz`, `extracted/`) after verification.

## Phase C — Tier 2 Platform & Application Rebuilding (Separate Scope)

10. Re-provision Supabase Auth users, password reset/onboarding flows, Auth dashboard settings (including leaked-password protection), and verify `public.app_user_roles` mappings.
11. Recreate any required Storage buckets, policies, and restore Storage binary objects from separate object storage backups (if used).
12. Re-set Edge Function secrets (such as `GEMINI_API_KEY` and server secrets) and redeploy Edge Functions (`gemini-parse-claim`, `import-ax-warranty-wo`) from their authoritative source.
13. Verify application login against the restored environment.
14. Run smoke checks: list claims, parse, duplicate detection, Source Lock, and controlled save to a disposable test claim.
15. Compare row counts, latest claim ID, parts totals, history rows, and audit rows against expected operational baselines.
