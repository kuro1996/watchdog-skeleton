# Design: faucet-watchdog

## Fondasi bersama

Semua logika (ingest, verify, score, store, api, refresh) berasal dari
`skeleton-core`. Aplikasi ini hanya menambah:

- `domains/faucet.yaml` — bobot rubrik faucet + daftar sumber faucet.
- `data/faucets.json` — dataset hasil refresh.
- `apps/faucet-watchdog/` — dashboard Next.js (worker dashboard).

## Alur verifikasi faucet

```
sumber (domains/faucet.yaml)
  -> fetch halaman faucet (urllib, 5s, retry 1x)
  -> cek liveness (HTTP 200 + konten bermakna)
  -> cek klaim angka (grant di halaman == grant di sumber)
  -> cek sumber resmi (host cocok dengan official_domains)
  -> skor rubrik faucet (grant/access/reliability/transparency/freshness)
  -> data/faucets.json + SQLite
```

## Aturan khusus faucet

- Grant yang tidak dipublikasikan di halaman resmi → `grant: null` dan
  verdict `NEEDS HUMAN` (bukan angka dari panduan pihak ketiga).
- Faucet yang mensyaratkan saldo mainnet sebagai anti-bot tetap dinilai
  gratis (bukan paywall) selama tidak ada pembayaran untuk klaim itu
  sendiri; syaratnya dicantumkan jujur di `requires`.
- Cooldown hanya dinilai "jujur" bila angkanya muncul di halaman resmi
  saat refresh; bila tidak muncul, komponen reliability dipotong.
- Faucet yang halaman utamanya JS/login-gated dan tidak bisa dibaca dari
  crawl → STALE/NEEDS HUMAN, bukan ditebak dari panduan.

## Identitas visual

Chrome template sama dengan Bounty Watchdog (header "Watchdog Skeleton" +
nama aplikasi + lencana template), motif rangka (ingest → verify → score →
dashboard), biru-putih, teks hitam, satu kolom, terbaca di HP.
