# Watchdog Skeleton — Kiroween 2026 (Skeleton Crew)

Satu template verifikasi generik yang ramping (ingest → verify → score →
dashboard), dibuktikan dengan **dua aplikasi berbeda dari fondasi yang
sama**: Faucet Watchdog (faucet testnet gratis) dan Bounty Watchdog
(program bug bounty gratis).

> **Report-only total.** Repo ini tidak pernah mint / claim / jual /
> sign / connect-wallet. Tidak ada kode wallet di mana pun.

## Prinsip keras

1. Report-only total.
2. Jangan pernah menebak — data hilang → `NEEDS HUMAN`; pembacaan gagal
   → `STALE`, bukan "habis"/"tutup".
3. Jujur di layar — label STALE/DEMO/NEEDS HUMAN jelas; `checked_at` di
   tiap item; tidak ada angka tanpa sumber.
4. Tanpa secret di repo.
5. Tes hijau sebelum klaim selesai — **114 tes unit, semua hijau**.

## Cara jalan

```bash
python3 run_tests.py                        # seluruh tes unit
python3 -m skeleton.api.server --port 8000  # API read-only
python3 -m skeleton.refresh                 # regenerasi data/*.json
```

Python 3.12, stdlib-first (urllib, http.server, sqlite3, unittest).
PyYAML opsional — bila tidak ada, parser subset stdlib
(`skeleton/score/yaml_lite.py`) yang dipakai.

## API (read-only)

| Endpoint | Isi |
|---|---|
| `GET /health` | status + `report_only: true` |
| `GET /faucets` | seluruh `data/faucets.json` |
| `GET /faucets/<id>` | satu faucet |
| `GET /bounties` | seluruh `data/bounties.json` |
| `GET /bounties/<id>` | satu program bounty |
| `GET /scores` | ringkasan skor + verdict keduanya |

`POST`/`PUT`/`DELETE`/`PATCH` → `405`. Tanpa auth, tanpa tulis.

## Rubrik (SPEC §4.3)

- **Faucet (100):** Grant 25, Access 20, Reliability 25, Transparency 15,
  Freshness 15.
- **Bounty (100):** Free-to-submit 30, No-KYC 20, Scope 20, Payout 15,
  Liveness 15.
- Verdict: ≥ 70 `OK`; 40–69 `CAUTION`; < 40 `AVOID`.
- Hard-fail: klaim "gratis" tapi ternyata berbayar, atau klaim grant tapi
  tidak memberi apa-apa → `AVOID` apa pun totalnya.
- Program bounty berbayar: verdict maksimal `CAUTION`.
- Data hilang → `NEEDS HUMAN`.

Bobot dan daftar sumber hidup di `domains/*.yaml` (config-driven).

## Struktur

```
skeleton/    ingest, verify, score, store, api, refresh.py
domains/     faucet.yaml, bounty.yaml
data/        faucets.json, bounties.json (output refresh.py)
apps/        faucet-watchdog, bounty-watchdog (dashboard Next.js)
tests/       unittest + fixtures lokal
.kiro/       specs, steering, hooks, agents, settings/mcp.json
```

## Data

- `data/faucets.json` — dataset terverifikasi (7 faucet, semua LIVE/OK,
  `generated_at` 2026-11-28T22:33+07:00).
- `data/bounties.json` — dataset terverifikasi (6 program, semua OPEN/OK,
  `generated_at` 2026-11-28T22:39+07:00).
- Bukti verifikasi per item: `docs/EVIDENCE-FAUCET.md`,
  `docs/EVIDENCE-BOUNTY.md`.
- Data diregenerasi tiap 15 menit oleh GitHub Actions
  (`.github/workflows/refresh.yml` → `skeleton/refresh.py`); fetch gagal
  → item `STALE` dengan `checked_at` terakhir.

## Kiro

Proses spec-driven + artefak `.kiro/` yang nyata. Pemakaian Kiro yang
jujur (termasuk yang TIDAK terjadi — Kiro IDE/CLI/Credits):
[`docs/KIRO-USAGE.md`](docs/KIRO-USAGE.md).

## Lisensi

MIT — lihat `LICENSE`.
