# Data Live — Cara Kerja

> Prinsip: data yang tampil di dashboard **bukan fixture contoh**.
> Bila dataset kosong/belum ada, dashboard menampilkan contoh DEMO
> berlabel jelas — dan itu tidak pernah jadi tampilan utama.

## Rantai data (gratis, tanpa layanan berbayar)

```
Sumber resmi (halaman publik / JSON / API / RSS)
        ↓  skeleton/refresh.py  (fetch + verifikasi ulang)
data/faucets.json  +  data/bounties.json   (dataset terverifikasi)
        ↓  GitHub Actions cron 15 menit  (.github/workflows/refresh.yml)
        ↓  commit otomatis bila data berubah  →  push ke GitHub
        ↓  Vercel rebuild (proyek terhubung ke repo GitHub)
Dashboard Next.js (prebuild: scripts/sync-data.mjs menyalin
data/*.json → public/data/)  →  tampil "Data live" + generated_at
```

## Dataset awal (diverifikasi manual 28 Nov 2026)

| Dataset | Item | Status | `generated_at` | Bukti |
|---|---|---|---|---|
| `data/faucets.json` | 7 faucet | semua LIVE, verdict OK, skor 74–87 | 2026-11-28T22:33+07:00 | `docs/EVIDENCE-FAUCET.md` |
| `data/bounties.json` | 6 program | semua OPEN, verdict OK, skor 72–92 | 2026-11-28T22:39+07:00 | `docs/EVIDENCE-BOUNTY.md` |

0 (nol) entri FLOP di dataset mana pun — sengaja dihindari
(Bos belum menyetujui pemakaian data FLOP di proyek ini).

## Aturan kejujuran refresh (SPEC §6)

1. **Skor terverifikasi dipertahankan.** Engine refresh bersifat
   biner/kasar — penilaian ulang naif akan meratakan semua faucet
   terverifikasi ke 100/100. Refresh hanya memperbarui freshness,
   status, dan verdict; skor komponen terverifikasi dibawa apa adanya
   (`human_observed`). Pengecualian: bila fakta material berubah
   (grant, fee, KYC), skor engine yang berlaku.
2. **Sumber JS-gated tidak pernah dinyatakan DOWN.** HTTP 200 dengan
   konten tipis (halaman yang baru terisi lewat JavaScript) → status
   sebelumnya dipertahankan, bukan "DOWN". Contoh: Google Cloud Sepolia
   terverifikasi live lewat browser.
3. **Fetch gagal → STALE, bukan "habis"/"tutup".** Item menampilkan
   `checked_at` terakhir dan label STALE yang jelas.
4. **Data hilang → NEEDS HUMAN.** Tidak ada angka yang ditebak.

## Verifikasi sandbox (28 Nov 2026, oleh koordinator)

- `python3 -m skeleton.refresh` di sandbox: 12 dari 13 item identik
  dengan dataset terverifikasi (satu-satunya perubahan: skor Solana
  85→86 dari update freshness — sesuai desain); Google Cloud tetap
  LIVE; run kedua idempotent (tidak ada perubahan).
- Dashboard lokal: semua halaman 200, `demo: false` di kedua API,
  label "Data live" tampil, 0 kata "DEMO" di beranda.
- Screenshot HP 390px: kedua beranda terbaca rapi satu kolom
  (`demo-output/phone-faucet-home.png`,
  `demo-output/phone-bounty-home.png`).

## Yang masih harus dibuktikan setelah deploy

- [ ] Refresh Actions pertama jalan di repo GitHub (cron 15 menit).
- [ ] Vercel rebuild otomatis saat cron meng-commit data baru
      (butuh proyek Vercel terhubung ke repo — `vercel git connect`
      atau sambungkan di dashboard Vercel).
- [ ] Kedua URL live menampilkan "Data live" + `generated_at` terbaru.

## Instalasi workflow refresh (catatan 28 Nov 2026)

`.github/workflows/refresh.yml` **belum ada di GitHub** — push pertama
ditolak GitHub karena token `gh` yang tersedia adalah OAuth App tanpa
scope `workflow` (kesalahan yang sama pernah terjadi di Mint Watchdog,
commit 5846e64). File tersimpan di dua tempat:

1. Lokal (untracked): `.github/workflows/refresh.yml` di repo ini.
2. Salinan: `~/workspace/kiroween/watchdog-skeleton-refresh.yml`.

Dua cara memasangnya (pilih satu):

- **Via web UI GitHub** (pola Mint Watchdog — `data-refresh.yml` mereka
  masuk lewat cara ini): buka repo → Add file → Upload files →
  unggah `refresh.yml` ke `.github/workflows/`.
- **Via token berscope workflow:** `gh auth refresh -s workflow`
  (butuh persetujuan Bos di browser), lalu
  `git add .github/workflows/refresh.yml && git commit && git push`.

Sampai workflow terpasang, dataset live adalah snapshot 28 Nov 2026
yang ikut ter-commit di `data/*.json` + `apps/*/public/data/`; refresh
otomatis belum berjalan.
