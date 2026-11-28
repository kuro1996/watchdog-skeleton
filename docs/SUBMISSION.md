# Watchdog Skeleton — Draf Submission Devpost (Kiroween 2026)

> DRAF — **JANGAN submit sebelum Bos menyetujui.** Video demo sudah
> direkam (`demo-output/watchdog-skeleton-demo.mp4`, 112,92 detik,
> 1920x1080); link YouTube di bawah masih placeholder dan wajib diganti
> dengan link YouTube final (upload hanya setelah Bos menyetujui)
> sebelum submit.
>
> Kategori: **Skeleton Crew**. Deadline submit: **5 Des 2026 05:00 WIB**.
> Target siap: 3 Des 2026.

## Judul

**Watchdog Skeleton — One Verification Template, Two Live Watchdogs**

## Tagline

One lean verification skeleton, proven twice: free testnet faucets and
free bug-bounty programs — checked against official sources, scored,
reported. Never a mint, never a claim, never a wallet.

## Deskripsi (Devpost — bahasa Inggris)

### What it does

Watchdog Skeleton is a single generic verification template —
**ingest → verify → score → report** — proven with **two different
live applications built from the same foundation**:

1. **Faucet Watchdog** — verifies free public testnet faucets:
   grant size, cooldown, daily cap, claim path, live status.
   7 faucets verified 28 Nov 2026, all LIVE, verdict OK.
2. **Bounty Watchdog** — verifies free bug-bounty programs:
   submit fee, KYC requirement, scope, payout, deadline.
   6 programs verified 28 Nov 2026, all OPEN, verdict OK
   (Immunefi Lido $2M, Marinade $250K, ICHI $50K; HackerOne
   Shopify $200K, GitLab $35K; Bugcrowd OpenAI $172K).

Both dashboards are **report-only, forever**: no mint, no claim, no
sale, no sign, no wallet connection. Every item shows its evidence and
`checked_at`; anything unverifiable is labelled **NEEDS HUMAN** instead
of guessed, and a failed re-check is **STALE**, never silently called
dead. Data refreshes every 15 minutes via GitHub Actions
(`.github/workflows/refresh.yml` → `skeleton/refresh.py`).

### How we built it

Spec-driven, in the Kiro style: one `SPEC.md` as the single source of
truth, three specs in `.kiro/specs/` (skeleton-core, faucet-watchdog,
bounty-watchdog), steering rules, test-on-save hooks, and two reviewer
agents (verifier, rubric-reviewer). The core is Python 3.12,
stdlib-first (ingest / verify / score / store / API / refresh);
the dashboards are Next.js 15 + Tailwind 4, one column, blue-white,
black text, readable on a phone. 114 unit tests, all green.
Agent-ready by design: `llms.txt`, a Markdown mirror (`/feed.md`),
and a JSON API on every app. Honest status codes — unknown ids return
404. No secrets anywhere in the repo.

### Challenges we ran into

- **Verification is the product, not the UI.** A faucet that returns
  HTTP 200 but renders nothing (JS-gated) is not "down" — the refresh
  engine keeps the previous status instead of crying wolf.
- **Scores must survive refresh.** The engine is binary/coarse, so a
  naive re-score would flatten every verified faucet to 100/100.
  Refresh preserves verified component scores and only updates
  freshness, status, and verdict — unless a material fact (grant, fee,
  KYC) actually changed.
- **Fees are spreading.** While verifying bounty programs we found
  submit fees rising across Immunefi (PancakeSwap, deBridge,
  Synthetix, Aster now $25; Hydration $50→$75; GMX $25→$50) — the
  exact reason a "free?" check has to be re-run, not assumed.
- **FLOP was excluded on purpose.** The faucet dataset deliberately
  contains zero FLOP entries: the user has not approved using FLOP
  data in this project.

### Accomplishments that we're proud of

- One skeleton, two genuinely different live apps — the Skeleton
  Crew brief, literally.
- Every number on screen traces to an official source, with the
  evidence files in the repo (`docs/EVIDENCE-FAUCET.md`,
  `docs/EVIDENCE-BOUNTY.md`).
- 114/114 tests green; every page verified HTTP 200 locally;
  phone-width (390px) screenshots verified readable.

### What we learned

A verification tool earns trust by what it refuses to say: no
guessing, no fake "down", no invented numbers. The honest labels
(NEEDS HUMAN / STALE / DEMO) are the feature.

### What's next

- Third domain from the same skeleton (e.g. free testnet RPC
  endpoints or public grant rounds) — the template is domain-agnostic
  by design (`domains/*.yaml` is config, not code).
- Longer live history: uptime/liveness trend per item from the
  15-minute refresh log.

## Built With

Python 3.12 (stdlib), Next.js 15, React 19, Tailwind CSS 4,
GitHub Actions, Vercel, Kiro (spec-driven process — see
`docs/KIRO-USAGE.md` for the honest account of what Kiro was and
was not used for).

## Link

- Demo (Faucet Watchdog): https://watchdog-skeleton-faucet.vercel.app
- Demo (Bounty Watchdog): https://watchdog-skeleton-bounty.vercel.app
- Repo: https://github.com/kuro1996/watchdog-skeleton
- Video demo: **TODO — link YouTube (belum direkam, lihat `docs/DEMO.md`)**

## Perbedaan substansial dari Mint Watchdog (syarat aturan Kiroween)

Submission ini berbeda substansial dari Mint Watchdog (project
Devpost 1302245, submission pertama kami):

| | Mint Watchdog | Watchdog Skeleton |
|---|---|---|
| Domain | Mint NFT agen (BSC) | Faucet testnet + program bounty |
| Produk | Satu dashboard, satu domain | Satu template generik + DUA aplikasi |
| Data | Mint (supply, harga, kuota) | Grant/cooldown/cap; fee/KYC/scope |
| Framing | "Jangan kehabisan gas karena scam" | "Satu rangka, dua aplikasi" (Skeleton Crew) |
| Yang dipakai ulang | Hanya filosofi verifikasi (cek sumber resmi, skor rubrik, lapor saja) — bukan produk, bukan data, bukan kode dashboard | |

## Catatan jujur untuk juri (tidak disembunyikan)

- Status kredit Kiro 4.000 **tidak diketahui** (belum ada jawaban dari
  penyelenggara saat submission disiapkan) — tidak ada angka kredit
  yang diklaim di mana pun. Detail: `docs/KIRO-USAGE.md`.
- Kiro IDE/CLI tidak dipakai untuk membangun repo ini; yang dipakai
  adalah **proses spec-driven ala Kiro** (SPEC + `.kiro/` artefak).
  Detail: `docs/KIRO-USAGE.md`.
- Data faucet/bounty diverifikasi manual 28 Nov 2026 dan dijaga segar
  oleh refresh otomatis 15 menit; bila refresh gagal, item berlabel
  STALE dengan `checked_at` terakhir — bukan data palsu.
