# Watchdog Skeleton — Master Spec (Kiroween 2026, Skeleton Crew)

**Status:** SPEC — ditulis koordinator 28 Nov 2026 ~22:45 WIB. Satu-satunya sumber kebenaran untuk tim build.
**Tenggat submit:** 5 Des 2026 05:00 WIB. **Target siap:** 3 Des 2026 (deploy live + terverifikasi + video demo direkam).
**Repo baru:** `kuro1996/watchdog-skeleton` (terverifikasi kosong di GitHub 28 Nov 2026 — 404 + search 0 hasil).
**Kerja di:** `~/workspace/kiroween/watchdog-skeleton/` — JANGAN /tmp.

## 0. Ringkasan satu kalimat

Satu template verifikasi generik yang ramping (ingest → verifikasi → skor rubrik → dashboard report-only), dibuktikan dengan DUA aplikasi berbeda dari fondasi yang sama: **Faucet Watchdog** (memverifikasi faucet testnet gratis) dan **Bounty Watchdog** (memverifikasi program bug bounty gratis).

## 1. Aturan Kiroween yang mengikat (terverifikasi dari https://kiroween.devpost.com/rules)

- Kategori Skeleton Crew: SATU template kode yang ramping tapi fleksibel + DUA aplikasi berbeda dari fondasi yang sama.
- Lebih dari satu submission DIIZINKAN, tapi tiap submission harus unik dan **berbeda substansial** dari submission lain peserta yang sama (penilaian sponsor + Devpost). Skeleton HARUS berbeda substansial dari Mint Watchdog: domain berbeda (faucet + bounty, bukan mint), data berbeda, framing template berbeda. Yang dipakai ulang hanya filosofi verifikasi — BUKAN produknya, BUKAN file kodenya.
- **Hanya proyek BARU (30 Okt – 4 Des 2026) yang memenuhi syarat.** Kode lama tidak boleh sekadar di-copy-paste. Pola dan pengetahuan boleh dipakai ulang; FILE LAMA TIDAK BOLEH DISALIN. Semua file di repo ini harus ditulis segar. (Membaca repo Mint Watchdog sebagai referensi pola BOLEH; menyalin file-nya TIDAK BOLEH.)
- Dibangun DENGAN Kiro (IDE, CLI, Web, dan/atau Kiro Crew); repo GitHub publik berisi SEMUA source + folder `.kiro/` (specs, hooks, steering, MCP config — jangan di-gitignore); video demo < 3 menit; tulisan penjelasan cara Kiro dipakai.
- Kriteria juri — 5 kriteria @ 20%: Potential Impact, Technological Implementation (termasuk seberapa menyeluruh Kiro dipakai), Design, Innovation and Idea, Presentation.
- Kredit Kiro 4.000: statusnya BELUM diketahui (Bos belum menjawab). Dokumentasikan pemakaian Kiro secara JUJUR di `docs/KIRO-USAGE.md`: proses spec-driven ala Kiro + artefak `.kiro/` yang nyata. JANGAN mengklaim pemakaian Kiro IDE/CLI/kredit yang tidak terjadi. JANGAN mengarang angka kredit. Ini item terbuka, bukan penghambat.
- Hadiah kategori Skeleton Crew $5.000; overall 1st $30.000 / 2nd $20.000 / 3rd $10.000; bonus Best Kiro Crew App $1.000 (50 besar + link repo Kiro Crew app), Best Demo $1.000.

## 2. Prinsip keras (warisan Mint Watchdog — TIDAK BOLEH dilanggar)

1. **Report-only total.** Tidak pernah mint/claim/jual/sign/connect-wallet. Tidak ada kode wallet di repo mana pun.
2. **Jangan pernah menebak.** Data hilang → `NEEDS HUMAN`. Pembacaan gagal → `STALE`, bukan "habis"/"tutup"/"tidak ada".
3. **Jujur di layar.** Label DEMO/SAMPLE/STALE tampil jelas. Stempel waktu `checked_at` tampil di tiap item. Tidak ada angka yang dibuat-buat.
4. **Tanpa secret di repo.** Tidak ada token, kunci, password, seed. Hook pre-commit memindai secret sebelum commit.
5. **Tes hijau sebelum klaim selesai.** Target ≥ 50 tes unit, semua hijau.

## 3. Arsitektur

```
watchdog-skeleton/
├── .kiro/
│   ├── specs/
│   │   ├── skeleton-core/      (requirements.md, design.md, tasks.md)
│   │   ├── faucet-watchdog/    (requirements.md, design.md, tasks.md)
│   │   └── bounty-watchdog/    (requirements.md, design.md, tasks.md)
│   ├── steering/               (product.md, tech.md, structure.md)
│   ├── hooks/                  (on-save-run-tests.json, before-commit-verify.json)
│   ├── agents/                 (verifier.md, rubric-reviewer.md)
│   └── settings/mcp.json       (config saja, tanpa kredensial)
├── skeleton/                   (Python, stdlib-first seperti Mint Watchdog)
│   ├── ingest/                 adapter: fetch halaman publik, JSON API, RSS
│   ├── verify/                 cek generik: hidup/mati, klaim angka, sumber resmi
│   ├── score/                  mesin rubrik config-driven (bobot per domain)
│   ├── store/                  SQLite: items, verifications, scores
│   ├── api/                    read-only GET saja (POST/PUT/DELETE/PATCH → 405)
│   └── refresh.py              regenerasi data/*.json dari sumber live
├── domains/
│   ├── faucet.yaml             sumber, cek, bobot rubrik, aturan verdict
│   └── bounty.yaml
├── data/
│   ├── faucets.json            dataset terverifikasi + evidence + checked_at
│   └── bounties.json
├── apps/
│   ├── faucet-watchdog/        Next.js dashboard (data faucet live)
│   └── bounty-watchdog/        Next.js dashboard (data bounty live)
├── .github/workflows/refresh.yml   cron 15 menit → refresh.py → commit bila berubah
├── tests/                      target ≥ 50 tes
├── docs/                       SPEC.md (file ini, disalin), KIRO-USAGE.md,
│                               SUBMISSION.md (draf), DEMO.md (naskah video),
│                               LIVE-DATA.md, EVIDENCE.md
├── README.md, LICENSE (MIT)
└── demo-output/                video demo (direkam belakangan, setelah live)
```

## 4. Kontrak data (WAJIB diikuti persis oleh semua worker)

### 4.1 `data/faucets.json`
```json
{
  "generated_at": "2026-11-29T00:00:00+07:00",
  "generator": "skeleton/refresh.py",
  "items": [
    {
      "id": "bnb-testnet-faucet",
      "name": "BNB Chain Testnet Faucet",
      "chain": "BNB Smart Chain Testnet",
      "url": "https://testnet.bnbchain.org/faucet-smart",
      "grant": "0.1",
      "grant_unit": "tBNB",
      "cooldown_seconds": 86400,
      "daily_cap": null,
      "claim_path": "masukkan alamat testnet → klaim",
      "requires": ["alamat testnet"],
      "status": "LIVE",
      "evidence": { "url": "https://testnet.bnbchain.org/faucet-smart", "checked_at": "2026-11-29T00:00:00+07:00", "observed": "halaman klaim memuat; grant 0.1 tBNB" },
      "score": { "grant": 20, "access": 18, "reliability": 20, "transparency": 12, "freshness": 15, "total": 85 },
      "verdict": "OK"
    }
  ]
}
```
- `status`: `LIVE` | `LIMITED` | `DOWN` | `STALE`.
- `verdict`: `OK` | `CAUTION` | `AVOID` | `NEEDS HUMAN`.
- `grant`/`daily_cap`: angka + satuan persis seperti di sumber resmi, atau `null` bila tidak dipublikasikan (jangan menebak).
- **LARANGAN: JANGAN pakai data/contoh FLOP dalam bentuk apa pun** (Bos belum menyetujui; lane FLOP di-stop 28 Nov 21:19). Faucet yang diverifikasi harus dari sumber publik lain.

### 4.2 `data/bounties.json`
```json
{
  "generated_at": "2026-11-29T00:00:00+07:00",
  "generator": "skeleton/refresh.py",
  "items": [
    {
      "id": "immunefi-example",
      "name": "Immunefi — <nama program>",
      "platform": "Immunefi",
      "url": "https://immunefi.com/bug-bounty/...",
      "submit_fee": 0,
      "fee_currency": "USDC",
      "kyc_required": false,
      "scope": "ringkasan scope resmi",
      "max_reward": "1,000,000",
      "reward_currency": "USD",
      "deadline": null,
      "status": "OPEN",
      "evidence": { "url": "...", "checked_at": "...", "observed": "..." },
      "score": { "free_to_submit": 30, "no_kyc": 20, "scope": 18, "payout": 12, "liveness": 15, "total": 95 },
      "verdict": "OK"
    }
  ]
}
```
- `status`: `OPEN` | `PAUSED` | `CLOSED` | `STALE`.
- `submit_fee`: angka + `fee_currency`; bila berbayar, skor `free_to_submit` = 0 dan verdict maksimal `CAUTION` (program berbayar BUKAN target, tapi boleh tampil dengan label jujur bila datanya terverifikasi — utamakan yang gratis).
- `kyc_required`: boolean persis dari sumber resmi, atau `null` bila tidak dinyatakan (→ `NEEDS HUMAN` bila memengaruhi verdict).
- Hanya program yang datanya terverifikasi dari sumber resmi. Yang tidak terverifikasi → TIDAK MASUK dataset (catat di `docs/EVIDENCE.md` sebagai "ditolak karena tak terverifikasi").

### 4.3 Rubrik (config-driven, di `domains/*.yaml`, diimplementasi `skeleton/score/`)

**Faucet (total 100):** Grant 25, Access 20 (tanpa paywall/KYC/wallet-connect = penuh), Reliability 25 (live, tanpa 429, cooldown jujur), Transparency 15 (aturan dipublikasikan), Freshness 15 (dicek < 24 jam = penuh, menurun setelahnya).
**Bounty (total 100):** Free-to-submit 30 (fee 0 = penuh; fee > 0 = 0), No-KYC 20, Scope clarity 20, Payout clarity 15 (mata uang + maks + aturan), Liveness 15 (program buka, tenggat masih berlaku).
**Pita verdict:** total ≥ 70 → `OK`; 40–69 → `CAUTION`; < 40 → `AVOID`.
**Hard-fail (menang atas total, seperti aturan drainable Mint Watchdog):** klaim "gratis" tapi ternyata berbayar, atau klaim grant tapi tidak memberi apa-apa → `AVOID` apa pun totalnya.
**Data hilang → `NEEDS HUMAN`, bukan tebakan.**

### 4.4 API read-only (`skeleton/api/`)
- `GET /health`, `GET /faucets`, `GET /faucets/<id>`, `GET /bounties`, `GET /bounties/<id>`, `GET /scores`.
- POST/PUT/DELETE/PATCH → 405. Tanpa auth, tanpa tulis.

## 5. Desain (selera Bos — sama seperti DesaAI)

Biru-putih, teks hitam supaya jelas dibaca, rapi satu kolom yang terbaca di HP, judul mencerminkan fungsi, tanpa jargon, satu font bagus di semua elemen. Kedua aplikasi memakai chrome template yang SAMA (header "Watchdog Skeleton" + nama aplikasi + lencana template), konten berbeda.
**Identitas visual:** motif "skeleton/rangka" — diagram rangka template (ingest → verify → score → dashboard) tampil di kedua aplikasi sebagai penanda bahwa keduanya lahir dari satu fondasi. Ini cerita Skeleton Crew secara visual.
**Kejujuran visual:** label STALE/DEMO/NEEDS HUMAN jelas; `checked_at` tampil; tidak ada angka tanpa sumber.

## 6. Data LIVE (bukan fixture contoh sebagai tampilan utama)

- Jalur utama: GitHub Actions cron 15 menit → `skeleton/refresh.py` (fetch sumber publik, verifikasi ulang, regenerasi `data/*.json`, commit bila berubah) → Vercel rebuild tiap push → dashboard membaca JSON segar.
- Dashboard membaca `data/*.json` dari hasil build (atau `raw.githubusercontent.com` bila lebih segar) dan menampilkan `generated_at` + `checked_at` per item.
- Bila sumber tidak bisa dijangkau saat refresh → item jadi `STALE` dengan `checked_at` terakhir, BUKAN angka basi yang disajikan sebagai baru.
- **Skor terverifikasi dipertahankan (keputusan koordinator 28 Nov 2026):** penilai mesin bersifat kasar/biner (grant berapa pun > 0 → 25 penuh; live → 25 penuh), sehingga skor faucet akan menjadi 100/100 yang tidak membedakan apa-apa. Refresh TIDAK menimpa skor komponen terverifikasi peneliti — hanya memperbarui freshness (baru dicek = 15), status, `checked_at`, bukti cek terbaru, dan verdict dari total yang dipertahankan. Bukti manual peneliti dibawa ke depan sebagai `human_observed`. Pengecualian: bila fakta material berubah di sumber (grant, fee, KYC), skor mesin yang berlaku supaya fee yang baru muncul tidak tersembunyi. Aturan ini diimplementasi di `skeleton/refresh.py` (`_preserve_verified_score`) dan diuji di `tests/test_refresh.py`.
- **Halaman JS-gated (HTTP 200 tapi konten terlalu tipis untuk crawl):** status terakhir yang terverifikasi dipertahankan dengan catatan jujur, BUKAN dinyatakan DOWN — contoh: Google Cloud Sepolia (terverifikasi live via browser). Tanpa item sebelumnya, status jatuh ke STALE/DOWN biasa.
- Fixture contoh BOLEH ada hanya sebagai data cadangan berlabel DEMO yang jelas terpisah — BUKAN tampilan utama.

## 7. Maksimalisasi (perintah Bos 22:29 — masukkan yang memungkinkan)

Dari riset ronde 1 + ronde 2, repo Mint Watchdog, pesaing, katalog skill, pola DesaAI:
1. **AgentReady (dari ide peringkat 2 ronde 1):** tiap dashboard patuh AgentReady v2.0 — `llms.txt`, mirror Markdown, JSON API machine-readable, status code jujur, jangan blokir agen. Ini penguat Innovation + Presentation.
2. **Pesaing yang harus dilampaui:** The Colony Mint Desk (4.076 mint, JSON machine-readable), MintHunter, Boltbook — pembeda kita: kedalaman verifikasi + kejujuran STALE/NEEDS HUMAN + cerita template (bukan sekadar daftar).
3. **Pola DesaAI:** label kejujuran (SAMPLE DATA / DEMO), cek otomatis banyak, bukti dari HP — terapkan label + jumlah cek di README.
4. **Kiro Crew bonus ($1.000):** bila sempat, bungkus operasi refresh terjadwal sebagai Kiro Crew app dan cantumkan link repo-nya — STRETCH, bukan inti. Jangan korbankan inti demi ini.
5. **Desain/animasi (dari ide peringkat 5 ronde 1):** identitas visual rangka + motion halus dipakai DI DALAM proyek ini (kriteria Design 20% + Presentation 20%), bukan sebagai submission sendiri.
6. Yang tidak feasible dicatat di `docs/EVIDENCE.md` atau laporan akhir dengan alasan — jangan diam-diam dibuang.

## 8. Pembagian kerja (koordinator yang mengatur)

- **Worker Faucet:** riset + verifikasi ≥ 6 faucet testnet publik dari sumber resmi → `data/faucets.json` + `docs/EVIDENCE.md` (faucet). TANPA FLOP.
- **Worker Bounty:** riset + verifikasi ≥ 6 program bounty gratis dari sumber resmi → `data/bounties.json` + `docs/EVIDENCE.md` (bounty).
- **Worker Core:** implementasi `skeleton/` + `domains/*.yaml` + `tests/` (≥ 50 tes, semua hijau) + `skeleton/refresh.py` + `.github/workflows/refresh.yml` + `.kiro/` (specs/steering/hooks/agents/settings).
- **Worker Dashboard:** dua aplikasi Next.js di `apps/` (chrome template sama, desain Bos, data live dari `data/*.json`, `llms.txt` + JSON API) + build lolos + semua halaman 200.
- **Integrasi + deploy + video:** koordinator (saya) setelah worker kembali — repo GitHub, Vercel, verifikasi live, rekam video demo, draf Devpost.

## 9. Yang TIDAK dilakukan di tahap ini

- JANGAN submit ke Devpost (draf saja, untuk persetujuan Bos).
- JANGAN upload video ke YouTube tanpa persetujuan.
- JANGAN pakai layanan berbayar / kartu / kunci Bos.
- JANGAN hubungi Bos, jangan minta login/OTP.
- Bila Vercel CLI butuh login yang tidak tersedia → pakai git push + verifikasi via curl, laporkan persis apa yang mentok.
