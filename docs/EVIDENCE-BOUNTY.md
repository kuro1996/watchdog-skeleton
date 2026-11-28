# EVIDENCE — Bounty Watchdog (riset + verifikasi program bug bounty gratis)

**Tanggal cek:** 28 Nov 2026, 22:32–22:39 WIB
**Worker:** bounty (riset + data saja; tidak ada kode, deploy, login, atau kontak pihak mana pun)
**Kontrak:** SPEC §4.2/§4.3 — hanya program terverifikasi dari sumber resmi yang masuk dataset; skor selaras dengan mesin rubrik `skeleton/score/rubric.py` (dicek via `score_item`, semua 6 item cocok).
**Metode:** `browser.open` halaman program resmi + `curl` halaman resmi yang sama lalu grep payload RSC (metode playbook: `"isPayToSubmit"`, `"payToSubmitFeeUsdc"`, `"pausedAt"`, `"kyc"`, `"maxBounty"`). Kutipan di bawah verbatim dari sumber.

## 1. Ringkasan

- **Masuk dataset (`data/bounties.json`): 6 program — semuanya GRATIS submit (fee 0), semua verdict OK.**
  | Program | Platform | Fee | KYC | Max reward | Skor | Verdict |
  |---|---|---|---|---|---|---|
  | Lido | Immunefi | 0 USDC | tidak | $2.000.000 | 92 | OK |
  | Marinade | Immunefi | 0 USDC | tidak | $250.000 | 92 | OK |
  | ICHI | Immunefi | 0 USDC | tidak | $50.000 | 92 | OK |
  | Shopify | HackerOne | 0 USD | **ya** (Veriff, platform-wide) | $200.000 | 72 | OK |
  | GitLab | HackerOne | 0 USD | **ya** (Veriff, platform-wide) | $35.000 | 72 | OK |
  | OpenAI | Bugcrowd | 0 USD | **ya** (IDV sebelum submit) | $172.000* | 72 | OK |
- \* OpenAI: $172.000 = ceiling dengan bonus; base exceptional $100.000, Critical biasa $30.000.
- **Ditolak: 26 program + 5 platform/lane** — rincian di §3–§4. Alasan terbanyak: fee submit Immunefi ($25–$75), lalu PAUSED, 404, dan kontes tutup.
- **Liveness 7 di semua item** (bukan 15): implementasi rubrik memberi 7 bila `deadline` null dan status OPEN — semua program di dataset ongoing tanpa tenggat.

## 2. Program MASUK (terverifikasi, fee 0)

### 2.1 Immunefi — Lido — MASUK, OK (92)
- **URL:** https://immunefi.com/bug-bounty/lido/information/
- **Dicek:** 28 Nov 2026 22:33 WIB (browser.open + curl payload RSC).
- **Fee (kutipan payload):** `"isPayToSubmit":false,"payToSubmitFeeUsdc":null` → submit_fee 0 USDC.
- **KYC (kutipan halaman):** `"KYC not required"` / `"No KYC information is required for payout processing."` → `kyc_required: false`.
- **Status:** `"pausedAt":null` → OPEN. **Max:** `"maxBounty":2000000`.
- **Scope (kutipan):** "The bug bounty program covers its smart contracts and applications, focusing on preventing loss of user funds, some types of denial of service attacks, governance hijacks, data breaches, and data leaks."
- **Reward (kutipan):** "Lido provides rewards in **USDC/USDS/DAI/USDT** on **Ethereum**, denominated in USD." / "Critical **Max: $2,000,000** Min: $50,000".
- **Skor:** free 30 + no_kyc 20 + scope 20 + payout 15 + liveness 7 = 92 → OK.

### 2.2 Immunefi — Marinade — MASUK, OK (92)
- **URL:** https://immunefi.com/bug-bounty/marinade/information/
- **Dicek:** 28 Nov 2026 22:33 WIB.
- **Fee (kutipan payload):** `"isPayToSubmit":false,"payToSubmitFeeUsdc":null` → 0 USDC.
- **KYC (kutipan halaman):** `"KYC not required"` / `"No KYC information is required for payout processing."` → false.
- **Status:** `"pausedAt":null` → OPEN. **Max:** `"maxBounty":250000`.
- **Scope (kutipan):** "This bug bounty program is focused on their smart contracts and is focused on preventing: Loss of user funds staked (principal) by freezing or theft; Loss of governance funds; Theft of unclaimed yield…"
- **Reward (kutipan):** "Marinade provides rewards in **mSOL, MNDE** on **Solana**, denominated in USD." / "Critical, Up to: $250,000" / "minimum of **USD 50 000** for Critical bug reports." Catatan: payout dalam token proyek (mSOL/MNDE), Medium/Low tidak dibayar — dicatat di evidence JSON, skor payout tetap "clear" per mesin rubrik (max + currency ada).
- **Skor:** 30 + 20 + 20 + 15 + 7 = 92 → OK.

### 2.3 Immunefi — ICHI — MASUK, OK (92)
- **URL:** https://immunefi.com/bug-bounty/ichi/information/
- **Dicek:** 28 Nov 2026 22:33 WIB.
- **Fee (kutipan payload):** `"isPayToSubmit":false,"payToSubmitFeeUsdc":null` → 0 USDC.
- **KYC (kutipan halaman):** `"KYC not required"` / `"No KYC information is required for payout processing."` → false.
- **Status:** `"pausedAt":null` → OPEN. **Max:** `"maxBounty":50000`.
- **Scope (kutipan):** "This bug bounty program is focused around its smart contracts and is mostly concerned with the prevention of the loss of user funds." Scope: 4 kontrak bernama (OneTokenFactory, OneTokenV1, Basic Null Controller, Incremental Mint Master).
- **Reward (kutipan):** "Smart Contract, Critical, Flat: $50,000 … High, Flat: $20,000 … Medium, Flat: $5,000 … Low, Flat: $1,000" / "Payouts are handled by the **ICHI** team directly and are denominated in USD. However, payouts are done in **USDC** for rewards up to **USD 10 000**. For payouts greater, the reward is paid in **xICHI**. Critical payouts are done over a 6-month period distributed every month with the utilization of a Sablier contract."
- **Skor:** 30 + 20 + 20 + 15 + 7 = 92 → OK.

### 2.4 HackerOne — Shopify — MASUK, OK (72)
- **URL:** https://hackerone.com/shopify
- **Dicek:** 28 Nov 2026 22:34 WIB.
- **Fee:** 0 USD. HackerOne tidak memungut fee per laporan dari researcher (analisis 595 program publik: "No program here lists a fee or deposit per report."); tidak ada fee yang dinyatakan di halaman program.
- **KYC (kutipan docs resmi HackerOne, docs.hackerone.com — "ID Verification"):** "All hackers must complete identity verification before submitting to bug bounty programs (BBP). Vulnerability Disclosure Programs (VDPs) aren't affected." Verifikasi via Veriff, berlaku 12 bulan → `kyc_required: true` (platform-wide, berlaku untuk semua BBP HackerOne termasuk Shopify).
- **Status:** OPEN — halaman kebijakan aktif; statistik di shopify.com/bugbounty per 28 Nov 2026: "Total bounties paid $10,517,411", "1,904 Reports received in the last 90 days", "2,535 Total Reports Resolved To Date".
- **Scope (kutipan):** "The scope of the bug bounty program is limited to the assets listed on the scope page for this program." / "We reward security researchers for finding and reporting vulnerabilities… Our bug bounty program offers rewards up to $200,000 and bonuses for outstanding contributions." Kebijakan lengkap: bugbounty.shopify.com/policy.md. Syarat: hanya uji toko yang dibuat sendiri dengan email `@wearehackerone.com`.
- **Reward:** maks $200.000 (Critical); kalkulator bounty CVSS publik; Low < skor 3 → $500.
- **Skor:** 30 + 0 + 20 + 15 + 7 = 72 → OK.

### 2.5 HackerOne — GitLab — MASUK, OK (72)
- **URL:** https://hackerone.com/gitlab
- **Dicek:** 28 Nov 2026 22:34–22:35 WIB.
- **Fee:** 0 USD (HackerOne: tidak ada fee per laporan; lihat §2.4).
- **KYC:** `true` — aturan platform-wide HackerOne yang sama (§2.4): ID verification wajib sebelum submit ke BBP.
- **Status:** OPEN. **Caveat max reward (jujur):** fetch langsung halaman mengembalikan shell JS kosong sehingga tabel reward tidak ter-render di sesi ini; angka max $35.000 dikuatkan 3 sumber independen: (1) kalkulator CVSS resmi GitLab (https://gitlab-com.gitlab.io/gl-security/product-security/appsec/cvss-calculator/) mencantumkan $35.000 sebagai angka tertinggi ("Leaked admin access token on gitlab.com: $35,000"); (2) tracker program: "HackerOne lists this public program with rewards up to $35,000"; (3) payout nyata $35.000 untuk CVE-2023-7028 (account takeover, Des 2023). Teks kebijakan resmi HackerOne GitLab terkonfirmasi terindeks: "We have different rewards depending on the business impact of each asset… GitLab.com and all our products' source code is rewarded the highest". Program aktif: update kebijakan Jan 2026, laporan $16.000 dibayar Okt 2026.
- **Scope (kutipan):** GitLab.com + source code semua produk (bounty tertinggi), non-production dan situs statis lebih rendah; "For reports with critical or high severity we pay $1000 at the time the report is triaged, and for medium severity reports we pay $500."
- **Skor:** 30 + 0 + 20 + 15 + 7 = 72 → OK.

### 2.6 Bugcrowd — OpenAI — MASUK, OK (72)
- **URL:** https://bugcrowd.com/engagements/openai
- **Dicek:** 28 Nov 2026 22:35 WIB.
- **Fee:** 0 USD — tidak ada fee yang dinyatakan; Bugcrowd tidak memungut fee per laporan dari researcher.
- **KYC (kutipan):** `true`. Aturan Bugcrowd (docs.bugcrowd.com, "Verifying Your Identity"): "identity verification (IDV) is now mandatory for all researchers before submitting reports to Managed Bug Bounty (MBB) programs (public and private, excluding on-demand MBBs)." Bukti program OpenAI memberlakukan IDV sebelum submit: researcher yang mencoba melapor ke program OpenAI diminta "biometric data and an ID card before submitting" (Nov 2026, community.openai.com via Hacker News). Label "Managed" tidak ter-render di halaman, jadi status MBB disimpulkan dari perilaku teramati + aturan docs — dicatat sebagai caveat di evidence JSON.
- **Status:** OPEN — program aktif; pengumuman di halaman: "Exceptional findings can now earn up to **$172,000** with bonuses!" / "These changes are already LIVE on Bugcrowd, effective November 2, 2026!"
- **Reward (kutipan pengumuman resmi OpenAI, openai.com/index/rewarding-defenders-with-bigger-bug-bounties/):** "A critical vulnerability in a core product such as ChatGPT, Codex, or the API Platform will now earn up to $30,000. Exceptional critical findings on those targets remain eligible for up to $100,000, and now up to $172,000 with bonuses." → max_reward dicatat "172,000" (ceiling dengan bonus; base exceptional $100.000).
- **Scope (kutipan):** 13 aset in scope (chatgpt.com, api.openai.com, platform.openai.com, *.openai.com, ChatGPT Desktop, Codex CLI, Dots). "Model issues are strictly out of scope for the Security program and will not be rewarded."
- **Skor:** 30 + 0 + 20 + 15 + 7 = 72 → OK.

## 3. Program DITOLAK (tidak masuk dataset + alasan)

Semua dicek 28 Nov 2026 22:32–22:36 WIB dari halaman resmi (payload RSC Immunefi / halaman resmi platform). **Temuan headline: fee submit Immunefi menyebar luas sejak 23 Nov** — program yang terverifikasi GRATIS pada 23 Nov kini berbayar.

### 3.1 Immunefi — BERBAYAR (fee > 0) — ditolak
| Program | Fee | KYC | Bukti payload verbatim |
|---|---|---|---|
| PancakeSwap | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` — GRATIS 23 Nov, kini $25 |
| deBridge | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` — GRATIS 23 Nov, kini $25 |
| Synthetix | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` — GRATIS 23 Nov, kini $25 |
| Aster | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` — GRATIS 23 Nov, kini $25 |
| USDT0 | $25 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` |
| SushiSwap | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` |
| Aave | $25 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` |
| Immutable | $25 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` |
| Alchemix | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` |
| BENQI | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` (sama seperti 23 Nov) |
| SP1 | $25 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` (23 Nov: $25 — konsisten) |
| Variational | $25 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":25` (23 Nov: fee 100 credits di alur submit; kini payload $25 — tetap berbayar) |
| Extra Finance | $75 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":75` (23 Nov: $75 — konsisten) |
| Hydration | $75 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":75` (**naik dari $50 pada 23 Nov**) |
| Ethena | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| Sky | $50 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| Chainlink | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| Rocket Pool | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| Wormhole | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| LayerZero | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| Stargate | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| ENS | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| 1inch Aqua | $50 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` |
| GMX | $50 USDC | tidak | `"isPayToSubmit":true,"payToSubmitFeeUsdc":50` (**naik dari $25 pada 23 Nov**) |
| Arbitrum | $75 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":75` |
| Optimism | $75 USDC | ya | `"isPayToSubmit":true,"payToSubmitFeeUsdc":75` |

### 3.2 Immunefi — status/URL bermasalah — ditolak
- **Balancer — PAUSED (gratis tapi tutup).** Payload: `"isPayToSubmit":false,"payToSubmitFeeUsdc":null` tapi `"pausedAt":"2026-10-14T18:30:13.049Z"` → status PAUSED. Ditolak: program pause bukan target dataset.
- **Spark — 404.** Halaman `immunefi.com/bug-bounty/spark/information/` HTTP 404 pada 28 Nov 2026 (23 Nov: fee $50). Ditolak: program hilang.
- **Gnosis — 404.** Halaman `immunefi.com/bug-bounty/gnosis/information/` HTTP 404 pada 28 Nov 2026 (23 Nov: fee $25). Ditolak: program hilang.
- **Origin, Yearn, Ondo, Lombard, Uniswap, Compound, Curve, Safe, Euler, Morpho, Frax, zkSync, Threshold, Across — 404** pada slug yang dicoba 28 Nov 2026 (sebagian mungkin pindah slug/platform; tidak dikejar — yang 404 tidak masuk dataset).

### 3.3 HackerOne — Crypto.com — DITOLAK (max reward tidak terverifikasi)
- **URL:** https://hackerone.com/crypto — halaman program resmi termuat (kebijakan + scope 24 target), program aktif, submit gratis (HackerOne: tidak ada fee per laporan).
- **Alasan tolak:** angka max reward KONFLIK dan tidak terverifikasi dari sumber resmi di sesi ini — update resmi program di HackerOne (Des 2024) menulis "up to **USD $2 million**", sementara pembacaan halaman saat ini oleh tracker menyebut top reward $1.000.000. Tabel reward tidak ter-render di halaman yang di-fetch. Per aturan "jangan menebak": tidak masuk dataset.

## 4. Platform/lane DITOLAK di level platform (tidak ada program yang diverifikasi masuk)

- **Code4rena — 0 kontes aktif.** Tracker (dicek 28 Nov 2026 11:42 UTC): "No active audit contests listed for Code4rena." Homepage: "Code4rena is winding down" (sejak Mei 2026). Ditolak: tidak ada program yang bisa diverifikasi sebagai buka.
- **Sherlock — semua berbayar.** Deposit $250/laporan platform-wide (aturan dari referensi permanen + konfirmasi pasar Nov 2026: "Sherlock lists 39 programs. Every single one charges a fee, deposit, or credits per report. Zero free."). Ditolak tanpa cek per program (deposit = berbayar).
- **Cantina — 44/51 program berbayar + KYC payout platform-wide.** Analisis 51 program: "44 programs charge a fee, deposit or credits per report." ToS Cantina §3(i) mewajibkan KYC + sanctions screening + W-9/W-8 sebelum payout. Tidak ada program Cantina spesifik yang diverifikasi gratis hari ini → tidak ada yang masuk dataset.
- **HackenProof — praktis tertutup KYC.** Referensi permanen: 0 dari 190 program menyatakan bebas KYC (95 wajib KYC). Tidak dialokasikan cek hari ini; tidak ada program yang masuk dataset.
- **Hats Finance — tidak terverifikasi.** Klaim platform "no KYC, permissionless" (sumber sekunder) tapi: submit butuh transaksi on-chain (biaya gas sebagai spam filter) + tidak ada SATU vault spesifik yang diverifikasi live dengan max reward dari halaman resmi hari ini → tidak masuk dataset (unverified, bukan terbukti berbayar).

## 5. Temuan penting untuk koordinator (di luar dataset)

1. **Fee submit Immunefi menyebar dan NAIK.** 23 Nov 2026: PancakeSwap/deBridge/Synthetix/Aster GRATIS → 28 Nov: $25. Hydration $50→$75, GMX $25→$50. Fee kini $25–$75 di hampir semua program besar Immunefi. Hanya 3 program Immunefi yang ditemukan masih gratis: Lido, Marinade, ICHI. Dataset ini bisa basi cepat — refresh berkala WAJIB.
2. **`domains/bounty.yaml` (worker Core) berisi data SALAH — harus diperbaiki SEBELUM `refresh.py` dijalankan, kalau tidak dataset ini akan ditimpa angka salah:**
   - `immunefi-sp1` tertulis `submit_fee: 0` — **SALAH**, terverifikasi hari ini fee **$25 USDC** (`"isPayToSubmit":true,"payToSubmitFeeUsdc":25`).
   - `immunefi-variational` tertulis `submit_fee: 0` — **SALAH**, terverifikasi hari ini fee **$25 USDC** (23 Nov: fee 100 credits di alur submit).
   - `immunefi-marinade` tertulis `kyc_required: null`, `max_reward: null` — **SUDAH TERJAWAB hari ini:** kyc `false`, max `250000`.
   - `immunefi-immunefi` (program Immunefi sendiri) tertulis fee 0, kyc true, max 50000 — **BENAR** (terverifikasi hari ini: `"isPayToSubmit":false`, kyc true, max 50000). Program ini gratis + KYC, skor menurut mesin rubrik = 30+0+20+15+7 = 72 OK — kandidat penambah dataset bila koordinator mau (bukan saya yang menambahkannya; di luar 6 program tugas saya).
   - Keenam program dataset ini **belum ada sebagai `sources` di `bounty.yaml`** — `refresh.py` hanya membangun ulang dari yaml, jadi tanpa penambahan sources, refresh berikutnya tidak akan me-refresh keenam item ini (item lama dipertahankan apa adanya oleh refresh, tapi tidak diperbarui).
3. **KYC HackerOne berubah 2026:** ID verification (Veriff) kini wajib sebelum submit ke SEMUA Bug Bounty Program HackerOne (bukan hanya program tertentu) — per docs resmi HackerOne. Ini yang membuat Shopify/GitLab `kyc_required: true` meski halaman programnya sendiri tidak menyebut KYC. Aturan lama "HackerOne = no KYC" sudah tidak berlaku.
4. **KYC Bugcrowd:** IDV wajib hanya untuk Managed Bug Bounty; OpenAI berperilaku sebagai MBB (ID diminta sebelum submit, Nov 2026).

## 6. Metode & keterbatasan (jujur)

- Immunefi: angka fee/KYC/paused/max diambil dari payload RSC halaman resmi (metode playbook yang terbukti) + teks halaman via `browser.open` untuk Lido/Marinade/ICHI/PancakeSwap. Payload adalah data halaman resmi itu sendiri, bukan agregator.
- HackerOne: halaman program GitLab tidak ter-render penuh via `browser.open` (shell JS kosong, 2x percobaan) — max $35.000 didukung kalkulator CVSS resmi GitLab + tracker + payout nyata (lihat §2.5). Bila koordinator butuh bukti lebih kuat, verifikasi ulang via browser live.
- Crypto.com: ditolak karena konflik angka max (lihat §3.3) — bukan karena programnya tutup.
- Tidak ada login, tidak ada submit, tidak ada transaksi, tidak ada kontak ke pihak mana pun selama riset ini.
