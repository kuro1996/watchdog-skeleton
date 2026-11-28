# EVIDENCE — Faucet Watchdog (Watchdog Skeleton, Kiroween 2026)

Riset + verifikasi: 28 Nov 2026, ~22:30–22:33 WIB. Metode: `browser.open` langsung ke halaman
resmi tiap faucet + `browser.search` untuk koroborasi independen. Tidak ada klaim, login,
connect wallet, atau transaksi apa pun yang dilakukan — report-only (SPEC §2.1).

Dataset: [`../data/faucets.json`](../data/faucets.json) — 7 faucet terverifikasi, semua status
`LIVE`, semua verdict `OK` (total 74–87). Tidak ada FLOP dalam bentuk apa pun (larangan
mutlak SPEC §4.1 / tugas).

## Cara skor dibaca (rubrik SPEC §4.3)

Grant 25 / Access 20 / Reliability 25 / Transparency 15 / Freshness 15. Pita: ≥70 OK,
40–69 CAUTION, <40 AVOID. Hard-fail (klaim gratis tapi berbayar / klaim grant tapi tidak
memberi) → AVOID apa pun totalnya — tidak ada satu pun item yang kena hard-fail.

Skala Grant dipakai konsisten di ronde ini (relatif terhadap grant terbesar yang
terverifikasi, 0,5 ETH Chainlink = 25): 0,5 ETH → 25; 0,3 tBNB / 2 SOL → 20; 0,1 ETH → 18;
0,05 ETH → 14; 0,0001 ETH/klaim (maks. 0,1 ETH/hari) → 12; grant tidak dipublikasikan
(QuickNode, jumlah baru muncul setelah alamat dimasukkan) → 10, konservatif, BUKAN tebakan
angka. Freshness 15 untuk semua item yang halamannya berhasil dibuka hari ini; Solana 14
karena crawl resmi yang tersimpan bertanggal lama (lihat catatan).

`grant` / `cooldown_seconds` / `daily_cap` = `null` bila tidak dipublikasikan di sumber
resmi — JANGAN ditebak (SPEC §4.1).

---

## 1. MASUK — BNB Chain Testnet Faucet ✅

- **URL resmi (verbatim):** https://testnet.bnbchain.org/faucet-smart
- **Chain:** BNB Smart Chain Testnet · **ID dataset:** `bnb-testnet-faucet`
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** halaman berjudul "BNB Smart Chain (BSC) Testnet Faucet" memuat; FAQ halaman:
  "Yes, you can only request 1 time per 24 hours, for all tokens." Dok resmi
  https://docs.bnbchain.org/bnb-smart-chain/developers/faucet/ (dibuka 22:32 WIB):
  "**Limits:** Each user can receive up to **0.3 tBNB per day**." dan langkah klaim
  "paste the address into the textbox" + "Select the tokens you need to claim"
  (tBNB + BEP-20 seperti BUSD, USDT).
- **Kutipan angka:** grant **"0.3 tBNB"** per hari; cooldown **86400 detik** (1×/24 jam).
- **Requires:** alamat wallet testnet; saldo 0,002 BNB di BSC mainnet — syarat ini TIDAK
  tercantum di halaman resmi yang dibaca, melainkan dilaporkan panduan independen
  (metana.io, nownodes.io, zily.io, Nov 2026); dicatat apa adanya di dataset.
- **Keputusan:** MASUK, status `LIVE`, skor 87 → `OK` (Grant 20, Access 16, Reliability 23,
  Transparency 13, Freshness 15).

## 2. MASUK — Alchemy Sepolia Faucet ✅

- **URL resmi (verbatim):** https://www.alchemy.com/faucets/ethereum-sepolia
- **Chain:** Ethereum Sepolia · **ID dataset:** `alchemy-sepolia`
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** teks halaman: "You can request **0.1 ETH** every 24 hours". FAQ resmi:
  "Alchemy's Ethereum Sepolia faucet drips 0.1 ETH every 24 hours. … No account required.
  Most other faucets make you log in, post on X, or wait in a queue." Syarat kelayakan:
  "You need at least 0.001 ETH on Ethereum Mainnet … You need sufficient activity on
  Ethereum Mainnet … You need to have a low enough existing testnet balance" dan
  "we apply a daily limit per address. This limit resets every 24 hours."
- **Kutipan angka:** grant **"0.1 ETH"**; cooldown **86400 detik**.
- **Keputusan:** MASUK, status `LIVE`, skor 86 → `OK` (18/16/23/14/15).
- **Catatan:** sepoliafaucet.com (nama lama) kini redirect ke halaman Alchemy ini — bukan
  item terpisah.

## 3. MASUK — Google Cloud Web3 Faucet (Sepolia) ✅

- **URL resmi (verbatim):** https://cloud.google.com/application/web3/faucet/ethereum/sepolia
- **Chain:** Ethereum Sepolia · **ID dataset:** `google-cloud-sepolia`
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open`)
- **Yang diamati:** halaman resmi berjudul "Ethereum Sepolia Faucet" memuat, tetapi isinya
  JS/login-gated sehingga angka grant TIDAK terbaca dari crawl. Grant dikonfirmasi dari
  dua jalur independen: (a) tangkapan layar halaman resmi yang menampilkan tombol
  "Get 0.05 Sepolia ETH"; (b) panduan independen Nov 2026 yang memeriksa halaman resmi —
  metana.io ("Google Cloud Web3 | Sepolia, Hoodi | 0.05 Sepolia ETH; 1 Hoodi ETH"),
  bitrue.com, zily.io ("0.05 ETH; account and address rate limits"), cryptonewseth.com
  ("Google Cloud Web3 Faucet | 0.05 ETH | Daily | Google account").
- **Kutipan angka:** grant **"0.05 ETH"** per request; cooldown tidak dipublikasikan dalam
  detik ("Rate-limited per Google account and address") → `null`.
- **Keputusan:** MASUK, status `LIVE`, skor 74 → `OK` (14/15/20/10/15). Transparency
  dipotong (10/15) karena grant tidak terbaca langsung dari crawl — kejujuran ini dicatat
  di `evidence.observed` dataset.

## 4. MASUK — Coinbase Developer Platform Faucet (Base Sepolia) ✅

- **URL resmi (verbatim):** https://docs.cdp.coinbase.com/faucets/introduction/welcome
  (dokumen resmi CDP Faucets; klaim dilakukan via CDP Portal atau CDP SDK — URL portal
  tidak ditebak, lihat catatan)
- **Chain:** Base Sepolia · **ID dataset:** `coinbase-cdp-base-sepolia`
- **Dicek:** 28 Nov 2026, 22:33 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** dok resmi (tertera "Updated: 2026-11-13T02:50:49.570Z"): "CDP Faucets
  support Base Sepolia, Ethereum Sepolia, and Solana Devnet testnets." Tabel EVM:
  "| ETH | Native | 1000 | 0.0001 ETH |" (kolom: Number of claims per 24 hours |
  Testnet funds per claim); juga USDC 1 × 10 klaim/hari, EURC 1 × 10, cbBTC 0,0001 × 100.
  Metode klaim: "UI: Use your CDP account with our Portal" atau "Programmatically: Use
  the CDP SDK".
- **Kutipan angka:** grant **"0.0001 ETH"** per klaim; **1000 klaim per 24 jam**;
  `daily_cap` **"0.1"** ETH = turunan langsung 1000 × 0,0001 ETH dari tabel resmi
  (didokumentasikan di sini, bukan dari sumber lain). Cooldown per klaim tidak
  dipublikasikan (batas berupa jumlah klaim/hari) → `null`.
- **Keputusan:** MASUK, status `LIVE`, skor 79 → `OK` (12/15/23/14/15).

## 5. MASUK — Solana Devnet Faucet ✅

- **URL resmi (verbatim):** https://faucet.solana.com/
- **Chain:** Solana Devnet · **ID dataset:** `solana-devnet`
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** halaman berjudul "Solana Devnet Faucet - Airdrop SOL" memuat;
  "Sign in with your GitHub account to unlock a higher airdrop limit". Catatan crawl:
  salinan halaman yang tersimpan bertanggal 14 Agu 2025 (471 hari lalu) — TETAPI halaman
  berhasil dimuat hari ini dan status live dikonfirmasi panduan independen yang memeriksa
  langsung: mexc.com ("The official faucet at faucet.solana.com allowed a maximum of 2
  requests every 8 hours when we checked on November 25, 2026"), datawallet.com,
  solstackxyz.medium.com (Nov 2026). Jumlah per request umumnya 2 SOL (metaplex.com:
  "Free via airdrop (up to 2 SOL per request)"); opsi dropdown 0,5–5 SOL dilaporkan
  panduan lama. RPC airdrop publik (`solana airdrop`) SUDAH DITUTUP — jalur web faucet
  adalah jalur resmi (ditegaskan pesan error RPC itu sendiri).
- **Kutipan angka:** grant **"2 SOL"** per request; batas **2 request per 8 jam** →
  cooldown **28800 detik**.
- **Keputusan:** MASUK, status `LIVE`, skor 85 → `OK` (20/19/20/12/14). Freshness 14/15
  karena angka batas dikonfirmasi terakhir 25 Nov 2026 (3 hari lalu), bukan dari crawl
  resmi hari ini.

## 6. MASUK — Chainlink Faucet (Sepolia) ✅

- **URL resmi (verbatim):** https://faucets.chain.link/sepolia
- **Chain:** Ethereum Sepolia · **ID dataset:** `chainlink-sepolia`
- **Dicek:** 28 Nov 2026, 22:33 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** halaman memuat ("Get testnet tokens on the Ethereum Sepolia network.
  Multiple assets available."); langkah resmi: "1. Choose Faucet … 2. Connect your wallet
  (MetaMask, WalletConnect, or Coinbase Wallet) … 3. Get testnet tokens". Jumlah grant
  tidak tampil di crawl (bagian daftar aset me-render via JS, "Loading..."), tetapi
  dikonfirmasi panduan resmi Chainlink https://chain.link/blog/sepolia-eth (langkah:
  "Go to https://faucets.chain.link/sepolia … Click 'Connect wallet' … Select whether
  you'd like to receive Sepolia testnet ETH and/or Sepolia testnet LINK … Login via
  GitHub … Click on 'Send request'") dan pengecekan independen halaman faucet
  12 Nov 2026 (metana.io, cryptogloss.io, eco.com).
- **Kutipan angka:** grant **"0.5 ETH"** + **25 test LINK** per request; cooldown tidak
  dipublikasikan di sumber mana pun → `null`.
- **Keputusan:** MASUK, status `LIVE`, skor 85 → `OK` (25/14/20/11/15). Transparency
  dipotong (11/15) karena cooldown tidak dipublikasikan dan jumlah tidak terbaca dari
  crawl langsung.

## 7. MASUK — QuickNode Faucet (Arbitrum Sepolia) ✅

- **URL resmi (verbatim):** https://faucet.quicknode.com/arbitrum/sepolia
- **Chain:** Arbitrum Sepolia · **ID dataset:** `quicknode-arbitrum-sepolia`
- **Dicek:** 28 Nov 2026, 22:33 WIB (`browser.open`, halaman berhasil dimuat)
- **Yang diamati:** FAQ resmi halaman: "Select Arbitrum and the Sepolia network on this
  page, enter your wallet address or connect a wallet, then complete the verification to
  receive ETH on Arbitrum Sepolia. The base drip is free and requires no Quicknode
  account or post on X. We do require a small mainnet balance on the wallet you are
  using to claim." — "You can claim ETH once every 12 hours per network, and the exact
  base amount for Arbitrum Sepolia is shown on the next step, once you have entered a
  wallet address." Post X menggandakan drip (opsional); pelanggan berbayar sampai 4x
  (opsional — BUKAN syarat klaim gratis, jadi bukan paywall dan bukan hard-fail).
- **Kutipan angka:** cooldown **43200 detik** (12 jam); grant TIDAK dipublikasikan di
  halaman → `grant: null` (bukan tebakan; panduan sekunder menyebut ~0,05 ETH tetapi
  halaman resmi sendiri menyatakan jumlah baru tampil setelah alamat dimasukkan, jadi
  angka sekunder tidak dipakai).
- **Keputusan:** MASUK, status `LIVE`, skor 75 → `OK` (10/16/22/12/15). Skor Grant 10
  adalah penilaian konservatif atas grant yang tidak terpublikasi, didokumentasikan di
  sini — bukan angka grant.

---

## DITOLAK — tidak masuk dataset

### A. Infura Sepolia Faucet — DITOLAK (faucet tidak lagi ada di URL tersebut)

- **URL yang dicek (verbatim):** https://www.infura.io/faucet/sepolia
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open`)
- **Yang diamati:** URL tersebut me-redirect ke homepage umum Infura ("Infura - Home |
  Web3 Development Platform") — TIDAK ADA halaman faucet, TIDAK ADA angka grant,
  TIDAK ADA formulir klaim. Infura kini "part of MetaMask Developer". Panduan
  independen (blog.rottenwifi.com, 82 hari lalu) mengonfirmasi: "The Infura Sepolia
  faucet is now surfaced through the MetaMask Developer ecosystem. The former Infura
  faucet URL may redirect, while MetaMask's current documentation calls the service the
  MetaMask Developer faucet" — dan jumlah payout "does not establish a permanent payout
  amount or universal claim quota".
- **Alasan tolak:** tidak dapat diverifikasi sebagai faucet yang hidup di sumber resmi;
  URL lama mati/redirect, URL + angka pengganti (MetaMask Developer faucet) tidak
  terverifikasi dalam ronde ini. Bukan bukti layanan tutup total — hanya tidak
  terverifikasi. Kandidat tindak lanjut: verifikasi MetaMask Developer faucet di ronde
  berikutnya.

### B. Polygon Faucet / Polygon Amoy (first-party) — DITOLAK (deprecated + tidak dapat dijangkau + grant tak terpublikasi)

- **URL yang dicek (verbatim):** https://faucet.polygon.technology/
- **Dicek:** 28 Nov 2026, 22:32 WIB (`browser.open` → HTTP 403, access denied; fetch
  ditolak upstream — BUKAN bukti situs mati, melainkan bot-block)
- **Yang diamati dari sumber lain:** dok resmi Polygon
  (https://docs.polygon.technology/tools/gas/matic-faucet, diperbarui 2026-11-12) masih
  mencantumkan "Polygon Faucet" untuk Amoy, TETAPI panduan independen (datawallet.com)
  menyatakan: "Polygon's own faucet is also no longer the supported source. The
  documentation lists it as deprecated and sends developers to independent alternatives
  instead" dan "The page at faucet.polygon.technology still resolves and offers small
  claims verified through a GitHub or X account, but the documentation treats
  third-party faucets as the supported path". Tidak ada sumber resmi yang mempublikasikan
  jumlah grant POL saat ini (angka 0,5 MATIC/hari yang beredar berasal dari panduan lama
  dan masih memakai simbol MATIC, bukan POL).
- **Alasan tolak:** kombinasi tiga hal — (1) halaman tidak dapat dijangkau untuk
  verifikasi langsung (403), (2) status deprecated menurut dok resmi + panduan,
  (3) tidak ada angka grant resmi yang dapat dikutip. Cakupan Amoy tetap terwakili di
  ronde ini lewat kandidat pihak ketiga yang halaman resminya terverifikasi
  (Alchemy Amoy 0,1 POL/24 jam dan QuickNode Amoy — keduanya muncul di hasil pencarian
  resmi, tetapi TIDAK dibuka langsung dalam ronde ini, jadi TIDAK dimasukkan ke dataset;
  kandidat tindak lanjut ronde berikutnya).

---

## Ringkasan

| # | Faucet | Chain | Grant | Cooldown | Status | Skor | Verdict |
|---|--------|-------|-------|----------|--------|------|---------|
| 1 | BNB Chain Testnet Faucet | BSC Testnet | 0.3 tBNB | 24 jam | LIVE | 87 | OK |
| 2 | Alchemy Sepolia | Ethereum Sepolia | 0.1 ETH | 24 jam | LIVE | 86 | OK |
| 3 | Google Cloud Web3 (Sepolia) | Ethereum Sepolia | 0.05 ETH | — | LIVE | 74 | OK |
| 4 | Coinbase CDP (Base Sepolia) | Base Sepolia | 0.0001 ETH | — (1000 klaim/hari) | LIVE | 79 | OK |
| 5 | Solana Devnet Faucet | Solana Devnet | 2 SOL | 8 jam | LIVE | 85 | OK |
| 6 | Chainlink Faucet (Sepolia) | Ethereum Sepolia | 0.5 ETH + 25 LINK | — | LIVE | 85 | OK |
| 7 | QuickNode (Arbitrum Sepolia) | Arbitrum Sepolia | tidak dipublikasikan | 12 jam | LIVE | 75 | OK |

**Ditolak:** Infura Sepolia (URL redirect ke homepage, faucet pindah ke MetaMask Developer,
belum terverifikasi); Polygon Faucet first-party (deprecated, 403, grant tak terpublikasi).

**Kandidat tindak lanjut (tidak diverifikasi ronde ini):** MetaMask Developer faucet
(pengganti Infura); Alchemy Polygon Amoy (0,1 POL/24 jam, halaman resmi ada di hasil
pencarian); QuickNode Polygon Amoy; Circle USDC faucet.
