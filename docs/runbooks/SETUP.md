# SDLG Warranty Claim — Encrypted Application Database Backup Setup

Tujuan workflow `.github/workflows/sdlg-supabase-backup.yml`: membuat snapshot database aplikasi (`public` + `private` schemas) secara otomatis dan **terenkripsi wajib dengan AGE asymmetric encryption** sebelum diunggah sebagai GitHub Actions artifact.

## 1. Visibilitas Repository & Keamanan Artifact

- Sangat disarankan memindahkan repository ke **PRIVATE** sebelum mengaktifkan backup operasional rutin (jangan pernah menaruh dump database di commit Git).
- Workflow backup gagal tertutup (**fail-closed**) bila konfigurasi enkripsi tidak ada atau tidak valid — **tidak ada fallback plaintext**.
- Pembersihan direktori sementara di GitHub-hosted runner bersifat **best-effort cleanup** pada runner ephemeral (bukan jaminan *forensic secure erasure*).

## 2. Buat Pasangan Kunci AGE (Private Key Offline)

Jalankan sekali pada perangkat administrator yang aman (**jangan di GitHub Actions atau di dalam repository**):

```bash
age-keygen -o sdlg-backup-age.key
```

Output perintah akan menampilkan public recipient (`age1...`) dan menyimpan private key (`AGE-SECRET-KEY-...`) ke `sdlg-backup-age.key`.

- **Simpan private key (`AGE-SECRET-KEY-...`) secara offline** di password manager terenkripsi / brankas fisik terpisah.
- **Jangan pernah** commit private key ke Git, menaruhnya di GitHub Actions Secrets, atau mencetaknya di log.
- Hanya **public key** (`age1...`) yang dimasukkan ke GitHub Actions Secret.

## 3. Konfigurasi GitHub Actions Secrets

Di GitHub: **Settings → Secrets and variables → Actions → New repository secret**

Buat/verifikasi dua secret wajib berikut:

- `SUPABASE_DB_URL` = PostgreSQL connection URI Supabase (port `5432`, direct atau session pooler, wajib `sslmode=require`, `verify-ca`, atau `verify-full`, tanpa override query parameters).
- `BACKUP_AGE_PUBLIC_KEY` = public recipient AGE (`age1...`, tepat 62 karakter). Workflow akan langsung gagal sebelum `pg_dump` bila secret ini kosong, tidak valid, atau berisi `AGE-SECRET-KEY-...`.

Jangan menaruh database password, URI koneksi, atau private key langsung di file YAML atau repository.

## 4. Uji Manual Pertama Kali (Hanya Setelah Owner Siap)

Actions → **SDLG Application Database Backup** → **Run workflow**.

Verifikasi artifact yang dihasilkan hanya berisi tepat 3 file:
1. `sdlg-application-backup-<run_id>.tar.gz.age` (arsip terenkripsi AGE)
2. `manifest.txt` (metadata non-sensitif cakupan & pengecualian)
3. `SHA256SUMS.txt` (checksum SHA-256 untuk file terenkripsi dan manifest)

Pre-upload gate otomatis menolak `.sql`, `.dump`, arsip tidak terenkripsi, atau file tak terduga.

## 5. Jadwal & Retensi

- Jadwal otomatis: `17 1 * * *` UTC (sekitar **08:17 WIB** setiap hari).
- Retensi GitHub Actions artifact: **7 hari**.

## 6. Cakupan Backup & Pemisahan Tier Disaster Recovery

Workflow ini **bukan** full Supabase disaster recovery. Cakupan dipisahkan secara eksplisit:

### Tier 1 — Application Database Snapshot (TERCAKUP saat ini)
- PostgreSQL schemas **`public`** dan **`private`** saja (tabel, view, function, RPC, RLS policy, trigger, index, grant, dan data aplikasi).
- Disimpan dalam arsip terkompresi dan terenkripsi AGE (`application.dump`, `application_schema.sql`, `application_data.sql`, `archive-list.txt`, `SHA256SUMS.raw.txt` berada di dalam `.tar.gz.age`).

### Tier 2 — Full Application Disaster Recovery (TIDAK TERCAKUP oleh workflow ini)
Komponen berikut **secara eksplisit DIKECUALIKAN** dari backup ini dan tidak dapat dipulihkan hanya dari artifact workflow ini:
- **`auth` schema dan state autentikasi**: daftar user, hash password, `auth.identities`, sesi/MFA, JWT signing keys, dan konfigurasi Supabase Auth Dashboard.
- **`storage` schema metadata dan objek biner Storage**: definisi bucket, metadata objek, dan file biner aktual di Supabase Storage.
- **Kode sumber Edge Functions** (mis. `gemini-parse-claim`, `import-ax-warranty-wo`) beserta deployment state-nya.
- **Edge Function secrets dan konfigurasi proyek Supabase** (mis. `GEMINI_API_KEY`, server secrets, SMTP/Auth settings, leaked-password protection).
- **Schema managed dan konfigurasi cluster lain**: `realtime`, `extensions`, `supabase_migrations` (riwayat migrasi), `vault`, serta global PostgreSQL roles.

## 7. Recovery

Lihat prosedur dekripsi, verifikasi checksum, dan batas pemulihan lengkap di `docs/runbooks/RESTORE_CHECKLIST.md`. Jangan pernah menjalankan restore ke production aktif tanpa verifikasi penuh di project kosong/disposable terlebih dahulu.
