# Spec: faucet-watchdog — Aplikasi 1 dari Template

Status: SPEC (28 Nov 2026). Fondasi: `skeleton-core`. Sumber kebenaran:
`SPEC.md` §4.1 dan §4.3 (rubrik faucet).

## Ringkasan

Dashboard report-only yang memverifikasi faucet testnet gratis dari sumber
resmi: apakah halaman hidup, apakah angka grant yang diklaim cocok dengan
halaman, apakah URL berasal dari domain resmi.

## Requirements

### F1. Kontrak data — `data/faucets.json` (SPEC §4.1)
- Tiap item: `id, name, chain, url, grant, grant_unit, cooldown_seconds,
  daily_cap, claim_path, requires, status, evidence, score, verdict`.
- `status`: `LIVE | LIMITED | DOWN | STALE`.
- `verdict`: `OK | CAUTION | AVOID | NEEDS HUMAN`.
- `grant`/`daily_cap`: angka + satuan persis seperti di sumber resmi, atau
  `null` bila tidak dipublikasikan (jangan menebak).
- **LARANGAN: JANGAN pakai data/contoh FLOP dalam bentuk apa pun.**

### F2. Rubrik faucet (SPEC §4.3, total 100)
- Grant 25, Access 20, Reliability 25, Transparency 15, Freshness 15.
- Pita verdict: ≥ 70 OK; 40–69 CAUTION; < 40 AVOID.
- Hard-fail: klaim "gratis" tapi ternyata berbayar, atau klaim grant tapi
  tidak memberi apa-apa → AVOID apa pun totalnya.
- Data hilang → NEEDS HUMAN.

### F3. Sumber
- ≥ 6 faucet testnet publik dari sumber resmi (worker data; daftar awal di
  `domains/faucet.yaml`).
- Verifikasi ulang tiap 15 menit via GitHub Actions → `refresh.py`.

### F4. Kejujuran tampilan
- Label STALE/NEEDS HUMAN jelas; `checked_at` tampil per item.
- Bila sumber tak terjangkau saat refresh → STALE, bukan angka basi
  yang disajikan sebagai baru.

## Acceptance
- `data/faucets.json` berisi ≥ 6 item terverifikasi dari sumber resmi.
- Semua item lolos rubrik faucet (skor + verdict terisi).
- Dashboard menampilkan `generated_at` + `checked_at` per item.
