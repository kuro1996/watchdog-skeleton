# Steering — Product

## Apa itu Watchdog Skeleton

Satu template verifikasi generik yang ramping (ingest → verify → score →
dashboard), dibuktikan dengan dua aplikasi berbeda dari fondasi yang sama:
Faucet Watchdog (faucet testnet gratis) dan Bounty Watchdog (program bug
bounty gratis). Kategori Kiroween: Skeleton Crew.

## Prinsip produk (SPEC §2 — TIDAK BOLEH dilanggar)

1. **Report-only total.** Tidak pernah mint/claim/jual/sign/connect-wallet.
2. **Jangan pernah menebak.** Data hilang → `NEEDS HUMAN`. Pembacaan
   gagal → `STALE`, bukan "habis"/"tutup"/"tidak ada".
3. **Jujur di layar.** Label DEMO/SAMPLE/STALE jelas. `checked_at` di tiap
   item. Tidak ada angka tanpa sumber.
4. **Tanpa secret di repo.** Tidak ada token, kunci, password, seed.
5. **Tes hijau sebelum klaim selesai.** ≥ 50 tes unit, semua hijau.

## Pengguna

Developer dan researcher yang butuh jawaban cepat dan jujur: "faucet /
program ini masih hidup dan gratis, atau tidak?" — lengkap dengan bukti
dan stempel waktu, tanpa janji yang tidak bisa dibuktikan.

## Yang BUKAN produk ini

- Bukan dompet, bukan alat klaim, bukan marketplace.
- Bukan daftar "terbaik" berdasarkan opini — semua skor berasal dari
  rubrik config-driven atas bukti yang bisa dicek ulang.
- Bukan data FLOP dalam bentuk apa pun (dilarang SPEC §4.1).
