# Steering — Structure

```
watchdog-skeleton/
├── .kiro/
│   ├── specs/
│   │   ├── skeleton-core/      requirements.md, design.md, tasks.md
│   │   ├── faucet-watchdog/    requirements.md, design.md, tasks.md
│   │   └── bounty-watchdog/    requirements.md, design.md, tasks.md
│   ├── steering/               product.md, tech.md, structure.md
│   ├── hooks/                  on-save-run-tests.json,
│   │                           before-commit-verify.json
│   ├── agents/                 verifier.md, rubric-reviewer.md
│   └── settings/mcp.json
├── skeleton/                   Python, stdlib-first
│   ├── ingest/                 fetch halaman publik, JSON API, RSS
│   ├── verify/                 liveness, klaim angka, sumber resmi
│   ├── score/                  rubrik config-driven + YAML loader
│   ├── store/                  SQLite: items, verifications, scores
│   ├── api/                    read-only GET (metode tulis -> 405)
│   └── refresh.py              regenerasi data/*.json
├── domains/
│   ├── faucet.yaml             sumber, cek, bobot rubrik faucet
│   └── bounty.yaml             sumber, cek, bobot rubrik bounty
├── data/
│   ├── faucets.json            dataset terverifikasi + evidence
│   ├── bounties.json           dataset terverifikasi + evidence
│   └── skeleton.db             SQLite (dibuat refresh.py; bukan sumber data)
├── apps/
│   ├── faucet-watchdog/        dashboard Next.js (worker dashboard)
│   └── bounty-watchdog/        dashboard Next.js (worker dashboard)
├── tests/                      unittest + fixtures lokal
├── docs/                       SPEC.md, KIRO-USAGE.md, SUBMISSION.md,
│                               DEMO.md, LIVE-DATA.md, EVIDENCE.md
├── .github/workflows/refresh.yml
├── README.md, LICENSE (MIT), run_tests.py
└── demo-output/                video demo (koordinator)
```

## Konvensi

- Satu modul = satu tanggung jawab; fungsi rubrik/verify murni (tanpa
  I/O) supaya mudah dites.
- File baru ditulis segar; dilarang menyalin file dari repo lain
  (aturan "proyek baru" Kiroween, SPEC §1).
- `data/*.json` adalah OUTPUT `refresh.py` — jangan diedit manual.
- `.kiro/` TIDAK BOLEH masuk `.gitignore`.
- `__pycache__/`, `*.db`, `node_modules/` masuk `.gitignore`.
