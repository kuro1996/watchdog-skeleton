# Demo Video — Watchdog Skeleton

> Status: **VIDEO SELESAI DIREKAM 28 Nov 2026 ~16:13 WIB** (oleh koordinator,
> memakai pipeline Mint Watchdog yang diadaptasi).
> File: `demo-output/watchdog-skeleton-demo.mp4` — **112,92 detik,
> 1920x1080, h264 + aac, 40,5 MB** (ffprobe terverifikasi; frame awal/
> tengah/akhir dicek visual).
> **JANGAN upload ke YouTube tanpa persetujuan Bos.**
>
> Catatan perekaman (jujur): proxy egress sandbox memblokir tunnel
> CONNECT Chromium (`ERR_TUNNEL_CONNECTION_FAILED` — curl bisa, Chromium
> tidak, walau proxy + auth sudah dikonfigurasi), jadi URL live Vercel
> tidak bisa difilmkan langsung dari VM ini. Frame direkam dari build
> produksi lokal yang IDENTIK (commit + snapshot data yang sama dengan
> yang di-deploy Vercel); semua frame menampilkan "Data live", tanpa
> mock. Detail: `demo-output/shoot.py` + `demo-output/scenes.json`
> (kolom `footage`). Narasi: Google TTS Bahasa Indonesia (edge-tts
> gagal — wss diblokir proxy, pola yang sama seperti Mint Watchdog).
> Pipeline lengkap: `demo-output/` (`shoot.py`, `tts_edge.py`,
> `tts_google.py`, `compose.py`, `scenes.json`, `narration/`, `frames/`).
>
> Pola perekaman: sama seperti video Mint Watchdog (82 detik) —
> pipeline di `~/workspace/kiroween/mint-watchdog/demo-output/`
> (`shoot.py` + `scenes.json` + `compose.py` + TTS; output 1920x1080).

## Naskah (narasi Bahasa Indonesia, ringkas, tanpa jargon)

| # | Detik | Layar | Narasi |
|---|---|---|---|
| 1 | 0–10 | Beranda Faucet Watchdog (live) | "Satu rangka verifikasi, dua aplikasi. Ini Faucet Watchdog — faucet testnet gratis, dicek ke sumber resmi, lalu dinilai." |
| 2 | 10–25 | Scroll: diagram "Rangka template" (Terima → Periksa → Nilai → Laporkan) | "Rangkanya sama untuk semua: terima info, periksa, nilai dengan rubrik 0 sampai 100, lalu laporkan." |
| 3 | 25–45 | Detail satu faucet (mis. BNB Testnet Faucet): skor + breakdown rubrik + kotak bukti + `checked_at` | "Setiap faucet ada skornya, alasannya, dan buktinya — lengkap dengan kapan terakhir dicek." |
| 4 | 45–60 | Pindah ke Bounty Watchdog (beranda live) | "Aplikasi kedua dari rangka yang sama: Bounty Watchdog. Program bounty gratis — dicek fee kirimnya, syarat KYC-nya, dan tenggatnya." |
| 5 | 60–80 | Detail satu program (mis. Immunefi Lido): skor 92, fee 0, no-KYC | "Contoh: Lido di Immunefi. Fee kirim nol, tanpa KYC, hadiah sampai 2 juta dolar. Skor 92." |
| 6 | 80–95 | API JSON + `llms.txt` (sekilas) | "Semua data terbuka lewat API JSON dan llms.txt — bisa dibaca agen lain, tanpa login." |
| 7 | 95–110 | Kembali ke beranda faucet, footer "LAPORAN SAJA" | "Dan yang paling penting: ini laporan saja. Tidak ada mint, tidak ada klaim, tidak ada dompet. Watchdog Skeleton." |

## Checklist sebelum rekam

- [x] Kedua URL Vercel live dan menampilkan "Data live" (bukan DEMO).
- [x] `generated_at` dataset masih segar (refresh 15 menit jalan).
- [x] Screenshot HP 390px sudah diverifikasi terbaca
      (sudah: `demo-output/phone-*.png`, 28 Nov 2026).
- [x] Rekam 1920x1080, suara jelas, tanpa musik latar yang menutupi narasi.
- [x] File akhir: `demo-output/watchdog-skeleton-demo.mp4`
      (tidak dicommit — `.gitignore` mengecualikan `demo-output/`).
      112,92 detik, 1920x1080, 40,5 MB — selesai 28 Nov 2026 ~16:13 WIB.
- [ ] Upload ke YouTube HANYA setelah Bos menyetujui file + judul.
