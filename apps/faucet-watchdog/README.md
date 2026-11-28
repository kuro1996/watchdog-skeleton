# Faucet Watchdog

Dashboard laporan saja untuk faucet testnet gratis yang sudah diverifikasi
dari sumber resmi. Bagian dari Watchdog Skeleton (Kiroween 2026, Skeleton
Crew) — satu rangka template dengan Bounty Watchdog.

## Jalankan

```bash
npm install
npm run build
npm start
```

`npm run build` menyalin `data/faucets.json` dari akar repo ke
`public/data/` bila file itu ada; bila belum ada, aplikasi menampilkan
contoh DEMO berlabel jelas sampai worker data mengisinya.

## Halaman & API

- `/` — daftar faucet + ringkasan + diagram rangka template
- `/faucet/[id]` — detail satu faucet (skor per bagian rubrik + bukti)
- `/api/faucets` dan `/api/faucets/[id]` — JSON machine-readable
- `/feed.md` — cermin Markdown
- `/llms.txt` — ringkasan untuk agen

## Aturan

Laporan saja: tanpa klaim, tanpa wallet, tanpa sign. Data yang belum
terverifikasi tampil NEEDS HUMAN; pemeriksaan gagal tampil STALE.
