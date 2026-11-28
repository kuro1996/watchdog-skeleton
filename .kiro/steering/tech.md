# Steering — Tech

## Stack

- Python 3.12, **stdlib-first**: urllib, http.server, sqlite3, unittest.
- Satu-satunya dependensi opsional: PyYAML — dengan fallback parser subset
  stdlib (`skeleton/score/yaml_lite.py`) sehingga repo tetap jalan tanpa
  instalasi apa pun.
- Dashboard: Next.js (worker dashboard; di luar `skeleton/`).

## Aturan teknis

1. **Tidak ada kode wallet.** Tidak ada import/dependensi signing, tidak
   ada private key, seed, atau mnemonic di repo — dalam bentuk apa pun.
2. **Read-only.** API hanya GET. Tidak ada endpoint tulis, tidak ada auth
   yang perlu disimpan.
3. **Fetch publik saja.** Timeout 5 detik, retry 1x. Tanpa login, tanpa
   session token, tanpa cookie. User-Agent mengidentifikasi diri sebagai
   `WatchdogSkeleton/1.0 (report-only)`.
4. **Config-driven.** Bobot rubrik, pita verdict, dan daftar sumber hidup
   di `domains/*.yaml`. Jangan hardcode bobot di `skeleton/score/`.
5. **Tes dulu.** Setiap perubahan perilaku disertai tes di `tests/`
   (fixture lokal di `tests/fixtures/`, bukan fetch live).
6. **Jangan menebak data.** Field yang tidak terverifikasi = `null` dan
   verdict `NEEDS HUMAN`.
7. **Tulis file hanya bila berubah.** `refresh.py` membandingkan isi
   kanonis sebelum menulis `data/*.json`.
8. **Bahasa kode dan komentar: Bahasa Indonesia** untuk docstring dan
   pesan yang dibaca manusia (mengikuti gaya repo ini).

## Perintah

```bash
python3 run_tests.py            # seluruh tes unit (target >= 50, semua hijau)
python3 -m skeleton.api.server --port 8000   # API read-only
python3 -m skeleton.refresh     # regenerasi data/*.json dari sumber live
```
