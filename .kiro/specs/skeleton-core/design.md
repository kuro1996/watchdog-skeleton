# Design: skeleton-core

## Arsitektur

```
skeleton/
├── ingest/    fetch.py (urllib, timeout 5s, retry 1x), json_api.py, rss.py
├── verify/    checks.py — liveness, klaim angka, sumber resmi
├── score/     rubric.py (config-driven) + config.py + yaml_lite.py
├── store/     db.py — SQLite: items, verifications, scores
├── api/       server.py — http.server read-only
└── refresh.py regenerasi data/*.json dari domains/*.yaml
```

## Keputusan desain

1. **Config-driven, bukan hardcode.** Bobot rubrik, pita verdict, dan daftar
   sumber hidup di `domains/*.yaml`. Menambah domain baru = tambah satu
   file YAML + satu set penilai komponen, tanpa mengubah API.
2. **YAML tanpa dependensi wajib.** `yaml_lite.py` mem-parse subset YAML
   yang dipakai file domain; PyYAML dipakai bila tersedia dan hasilnya
   dibandingkan di tes (parity test).
3. **Rubrik sebagai fungsi murni.** `score_item(domain, evidence, config)`
   tidak menyentuh jaringan/disk — mudah dites, termasuk hard-fail dan
   NEEDS HUMAN.
4. **Verify mengembalikan bukti, bukan boolean.** Tiap cek menghasilkan
   `CheckResult(name, outcome, evidence, checked_at)`; outcome hanya
   PASS/FAIL/STALE.
5. **Refresh idempotent.** Menulis file hanya bila isi berubah (bandingkan
   teks kanonis); fetch gagal → item STALE dengan `checked_at` lama.
6. **Store append-only untuk bukti.** `verifications` dan `scores` hanya
   ditambah; `items` di-upsert. Riwayat skor bisa diaudit.

## Alur data

```
domains/*.yaml ──> refresh.py ──fetch──> verify ──> score ──> data/*.json
                                                              └─> data/skeleton.db
data/*.json ──> api/server.py (GET saja) ──> dashboard / agen
```

## Yang sengaja TIDAK ada

- Tidak ada ORM, tidak ada framework web, tidak ada auth.
- Tidak ada kode wallet / signing / transaksi.
- Tidak ada fetch yang butuh login atau session token.
