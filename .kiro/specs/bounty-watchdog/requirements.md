# Spec: bounty-watchdog — Aplikasi 2 dari Template

Status: SPEC (28 Nov 2026). Fondasi: `skeleton-core`. Sumber kebenaran:
`SPEC.md` §4.2 dan §4.3 (rubrik bounty).

## Ringkasan

Dashboard report-only yang memverifikasi program bug bounty gratis dari
sumber resmi: apakah submit benar-benar gratis, apakah KYC diwajibkan,
apakah scope dan payout jelas, apakah program masih buka.

## Requirements

### B1. Kontrak data — `data/bounties.json` (SPEC §4.2)
- Tiap item: `id, name, platform, url, submit_fee, fee_currency,
  kyc_required, scope, max_reward, reward_currency, deadline, status,
  evidence, score, verdict`.
- `status`: `OPEN | PAUSED | CLOSED | STALE`.
- `submit_fee`: angka + `fee_currency`; bila berbayar, skor
  `free_to_submit` = 0 dan verdict maksimal `CAUTION`.
- `kyc_required`: boolean persis dari sumber resmi, atau `null` bila tidak
  dinyatakan (→ `NEEDS HUMAN` bila memengaruhi verdict).
- Hanya program yang datanya terverifikasi dari sumber resmi. Yang tidak
  terverifikasi → TIDAK MASUK dataset (catat di `docs/EVIDENCE.md`
  sebagai "ditolak karena tak terverifikasi").

### B2. Rubrik bounty (SPEC §4.3, total 100)
- Free-to-submit 30 (fee 0 = penuh; fee > 0 = 0), No-KYC 20,
  Scope clarity 20, Payout clarity 15, Liveness 15.
- Pita verdict: ≥ 70 OK; 40–69 CAUTION; < 40 AVOID.
- Hard-fail: klaim "gratis" tapi ternyata berbayar → AVOID apa pun totalnya.
- Data hilang → NEEDS HUMAN.

### B3. Sumber
- ≥ 6 program bounty gratis dari sumber resmi (worker data; daftar awal di
  `domains/bounty.yaml` — 4 program Immunefi terverifikasi, tambah ≥ 2).

### B4. Kejujuran tampilan
- Label STALE/NEEDS HUMAN jelas; `checked_at` tampil per item.
- Program berbayar BOLEH tampil dengan label jujur bila datanya
  terverifikasi — tapi utamakan yang gratis.

## Acceptance
- `data/bounties.json` berisi ≥ 6 item terverifikasi dari sumber resmi.
- Semua item lolos rubrik bounty (skor + verdict terisi).
- Dashboard menampilkan `generated_at` + `checked_at` per item.
