# Demo Video — Watchdog Skeleton

> Status: **naskah siap, video BELUM direkam.** Rekam dari UI live
> (URL Vercel setelah deploy), bukan dari server lokal.
> **JANGAN upload ke YouTube tanpa persetujuan Bos.**
>
> Pola perekaman: sama seperti video Mint Watchdog (82 detik) —
> pipeline di `~/workspace/kiroween/mint-watchdog/demo-output/`
> (`shoot.py` + `scenes.json` + `compose.py` + TTS; output 1920x1080).
> Adaptasi: ganti adegan ke dua aplikasi Skeleton, durasi target
> **90–120 detik** (sedikit lebih panjang karena dua aplikasi).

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

- [ ] Kedua URL Vercel live dan menampilkan "Data live" (bukan DEMO).
- [ ] `generated_at` dataset masih segar (refresh 15 menit jalan).
- [ ] Screenshot HP 390px sudah diverifikasi terbaca
      (sudah: `demo-output/phone-*.png`, 28 Nov 2026).
- [ ] Rekam 1920x1080, suara jelas, tanpa musik latar yang menutupi narasi.
- [ ] File akhir: `demo-output/watchdog-skeleton-demo.mp4`
      (tidak dicommit — `.gitignore` mengecualikan `demo-output/`).
- [ ] Upload ke YouTube HANYA setelah Bos menyetujui file + judul.
