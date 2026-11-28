# Bounty Watchdog

Dashboard laporan saja untuk program bug bounty gratis yang sudah
diverifikasi dari sumber resmi. Bagian dari Watchdog Skeleton (Kiroween
2026, Skeleton Crew) — satu rangka template dengan Faucet Watchdog.

## Jalankan

```bash
npm install
npm run build
npm start
```

`npm run build` menyalin `data/bounties.json` dari akar repo ke
`public/data/` bila file itu ada; bila belum ada, aplikasi menampilkan
contoh DEMO berlabel jelas sampai worker data mengisinya.

## Halaman & API

- `/` — daftar program + ringkasan + diagram rangka template
- `/bounty/[id]` — detail satu program (skor per bagian rubrik + bukti)
- `/api/bounties` dan `/api/bounties/[id]` — JSON machine-readable
- `/feed.md` — cermin Markdown
- `/llms.txt` — ringkasan untuk agen

## Aturan

Laporan saja: tanpa kirim laporan, tanpa wallet, tanpa sign. Data yang
belum terverifikasi tampil NEEDS HUMAN; pemeriksaan gagal tampil STALE.
Program berbayar maksimal CAUTION.
