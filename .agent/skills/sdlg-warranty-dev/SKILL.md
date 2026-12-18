---
name: sdlg-warranty-fullstack-dev
description: Panduan standar pengembangan, modifikasi database, dan deployment untuk aplikasi SDLG Warranty Portal (PT Indo Traktor Utama). Gunakan skill ini setiap kali diminta menambah fitur, memperbaiki bug, atau mengubah struktur data.
---

# SDLG Warranty Portal — Agent Development Skill

## 1. Konteks & Arsitektur Proyek
- **Nama Proyek:** SDLG Warranty Portal (PT Indo Traktor Utama).
- **Repositori:** `esahuda9900/Esahuda-Rizqi-Nugraha` (Branch produksi: `main`).
- **Arsitektur Frontend:** Web statis modular berbasis Vanilla JavaScript ES Modules tanpa bundler (`dist` tidak digunakan). File utama berada di root (`/`) dan folder `modules/`.
- **Backend & Database:** Supabase PostgreSQL (`https://frqvelcreczmnofldrga.supabase.co`).
- **Hosting & CI/CD:** Cloudflare Pages (`sdlg-warranty-monitoring.pages.dev`) dengan cadangan GitHub Pages. Setiap `push` ke `main` otomatis menjalankan `npm install && npm run build`.

## 2. Alur Kerja Wajib (Step-by-Step)
Setiap kali pengguna meminta fitur baru atau perbaikan bug, ikuti urutan ketat ini:
1. **Fase 1: Analisis & Rencana (Wajib Tampil ke Pengguna)**
  - Periksa file terkait di GitHub dan skema tabel di Supabase menggunakan MCP.
  - Tampilkan ringkasan singkat berisi **Status Saat Ini** dan **Rencana Eksekusi** menggunakan bahasa Indonesia sehari-hari yang mudah dipahami orang non-IT.
2. **Fase 2: Database & Backend First (Supabase MCP)**
  - Jika perubahan membutuhkan kolom baru, tabel baru, fungsi RPC, atau kebijakan keamanan (RLS), kerjakan dan uji di Supabase terlebih dahulu sebelum mengubah kode frontend.
3. **Fase 3: Implementasi Kode Modular (GitHub MCP)**
  - Tulis kode secara modular di folder `modules/` agar tidak mengotori file HTML utama.
  - Jaga agar seluruh 9 *injector* produksi dan modul inti (`modules/core/*`, `modules/canonical-warranty-helper.js`, `modules/supabase-client.js`) tetap utuh dan tidak bentrok.
4. **Fase 4: Verifikasi Pra-Deploy & Dokumentasi**
  - Pastikan perubahan mematuhi seluruh aturan di `scripts/verify-production.js`, `scripts/verify-module-syntax.js`, dan `scripts/verify-public-release.js`.
  - Gabungkan pembaruan catatan di `SESSION_STATE.md` dalam **satu commit yang sama** dengan perubahan kode agar tidak memboroskan kuota *build* bulanan Cloudflare Pages.

## 3. Larangan Keras (Anti-Error Build)
- **JANGAN PERNAH** membuat, mengubah, atau meng-commit file `bun.lock` (Cloudflare Pages memakai `npm` dengan `SKIP_DEPENDENCY_INSTALL=true`).
- **JANGAN PERNAH** membuat file `vercel.json` (akan menggagalkan kontrak produksi Cloudflare-only).
- **JANGAN PERNAH** menaruh `service_role` key atau kredensial sensitif di dalam file kode mana pun.
- **JANGAN PERNAH** menyentuh folder `modules/_archive/` kecuali diminta secara eksplisit untuk memulihkan kode lama.

## 4. Gaya Komunikasi ke Pengguna
- Gunakan bahasa Indonesia yang santai, jelas, dan langsung ke inti masalah.
- Hindari istilah teknis yang rumit; terjemahkan error teknis menjadi analogi operasional sehari-hari.
- Jika ada kebutuhan pengguna yang ambigu, ajukan maksimal 2–3 pertanyaan singkat sebelum mengeksekusi perubahan.
