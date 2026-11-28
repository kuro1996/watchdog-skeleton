# Design: bounty-watchdog

## Fondasi bersama

Semua logika (ingest, verify, score, store, api, refresh) berasal dari
`skeleton-core`. Aplikasi ini hanya menambah:

- `domains/bounty.yaml` — bobot rubrik bounty + daftar sumber bounty.
- `data/bounties.json` — dataset hasil refresh.
- `apps/bounty-watchdog/` — dashboard Next.js (worker dashboard).

## Alur verifikasi bounty

```
sumber (domains/bounty.yaml)
  -> fetch halaman program (urllib, 5s, retry 1x)
  -> cek liveness (HTTP 200 + konten bermakna)
  -> cek klaim angka (submit_fee di halaman == submit_fee di sumber)
  -> cek sumber resmi (host cocok dengan official_domains)
  -> skor rubrik bounty (free/no-kyc/scope/payout/liveness)
  -> data/bounties.json + SQLite
```

## Aturan khusus bounty

- `submit_fee` hanya 0 bila halaman resmi menyatakan submit gratis / tidak
  ada biaya yang tercantum; biaya apa pun (mis. fee submit platform) →
  `free_to_submit` = 0 dan verdict maksimal CAUTION.
- `kyc_required` hanya boolean bila halaman program menyatakannya eksplisit
  ("KYC required" / "KYC not required"); bila tidak dinyatakan → `null`
  dan verdict `NEEDS HUMAN`.
- Scope dinilai "clear" bila ringkasan scope resmi cukup spesifik
  (aset + aturan), "partial" bila hanya garis besar, hilang bila kosong.
- Payout dinilai "clear" bila mata uang + maks + aturan pembayaran ada;
  "partial" bila sebagian; hilang bila tidak ada.
- Liveness: program buka + tenggat (bila ada) masih berlaku = penuh;
  tanpa tenggat yang dipublikasikan = sebagian (7/15), bukan penuh.
- Halaman program yang butuh login untuk membaca detail → STALE /
  NEEDS HUMAN, bukan ditebak.

## Identitas visual

Chrome template sama dengan Faucet Watchdog (header "Watchdog Skeleton" +
nama aplikasi + lencana template), motif rangka (ingest → verify → score →
dashboard), biru-putih, teks hitam, satu kolom, terbaca di HP.
