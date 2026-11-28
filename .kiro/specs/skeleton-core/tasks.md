# Tasks: skeleton-core

- [x] 1. `skeleton/ingest/` — fetch halaman publik (urllib, timeout 5s,
      retry 1x), JSON API, RSS/Atom. Tanpa login, tanpa session token.
- [x] 2. `skeleton/verify/` — liveness, klaim angka, sumber resmi;
      hasil PASS/FAIL/STALE + bukti.
- [x] 3. `skeleton/score/` — rubrik config-driven dari `domains/*.yaml`
      (faucet + bounty, SPEC §4.3); hard-fail; NEEDS HUMAN.
- [x] 4. `skeleton/store/` — SQLite: items, verifications, scores.
- [x] 5. `skeleton/api/` — read-only GET; POST/PUT/DELETE/PATCH → 405.
- [x] 6. `skeleton/refresh.py` — regenerasi `data/*.json`, tulis hanya
      bila berubah; fetch gagal → STALE.
- [x] 7. `domains/faucet.yaml` + `domains/bounty.yaml` — skema, bobot,
      daftar sumber awal terverifikasi.
- [x] 8. `tests/` — ≥ 50 tes unit, semua hijau (111 tes).
- [x] 9. `.kiro/` — specs, steering, hooks, agents, settings/mcp.json.
- [x] 10. `docs/KIRO-USAGE.md` — dokumentasi jujur pemakaian Kiro.
- [x] 11. `.github/workflows/refresh.yml` — cron 15 menit.
- [ ] 12. Integrasi (koordinator): repo GitHub, Vercel, verifikasi live,
      video demo, draf Devpost. — BUKAN tugas worker core.
