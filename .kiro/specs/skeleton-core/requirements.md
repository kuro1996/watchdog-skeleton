# Spec: skeleton-core — Template Verifikasi Generik

Status: SPEC (ditulis 28 Nov 2026, koordinator). Sumber kebenaran: `SPEC.md` §1–§3.

## Ringkasan

Satu template verifikasi generik yang ramping (ingest → verify → score →
store → api → refresh), dipakai bersama oleh dua aplikasi berbeda
(Faucet Watchdog, Bounty Watchdog) tanpa menduplikasi logika inti.

## Requirements

### R1. Report-only total
- Repo TIDAK BOLEH berisi kode wallet, mint, claim, jual, sign, atau
  connect-wallet — di modul mana pun.
- API hanya GET; POST/PUT/DELETE/PATCH → 405.

### R2. Jangan pernah menebak
- Data hilang → verdict `NEEDS HUMAN`.
- Pembacaan gagal → status `STALE`, `checked_at` terakhir dipertahankan.

### R3. Jujur di layar
- Label DEMO/SAMPLE/STALE tampil jelas; `checked_at` tampil di tiap item.
- Tidak ada angka tanpa sumber.

### R4. Tanpa secret di repo
- Tidak ada token, kunci, password, seed. Hook pre-commit memindai secret.

### R5. Tes hijau sebelum klaim selesai
- Target ≥ 50 tes unit, semua hijau (`python3 run_tests.py`).

### R6. Stdlib-first
- Python 3.12, stdlib diutamakan (urllib, http.server, sqlite3, unittest).
- Satu-satunya dependensi opsional: PyYAML (dengan fallback parser subset
  stdlib di `skeleton/score/yaml_lite.py`).

## Acceptance
- `python3 run_tests.py` hijau (≥ 50 tes).
- `python3 -m skeleton.api.server` melayani GET /health, /faucets,
  /bounties, /scores; metode tulis → 405.
- `python3 -m skeleton.refresh` menulis `data/*.json` hanya bila berubah.
- `grep -riE "seed|private[_-]?key|mnemonic" skeleton/ domains/` kosong
  (kecuali kata "seed" dalam konteks non-kunci — harus nol).
