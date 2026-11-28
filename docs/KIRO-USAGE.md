# Cara Kiro dipakai di Watchdog Skeleton

> Dokumen ini ditulis JUJUR, sesuai SPEC §1: hanya yang benar-benar
> terjadi yang diklaim. Status kredit Kiro 4.000 **TIDAK DIKETAHUI**
> (Bos belum menjawab) — tidak ada angka kredit yang dikarang di sini.

## Yang benar-benar terjadi

Proyek ini dibangun dengan **proses spec-driven ala Kiro**:

1. **Satu SPEC sebagai sumber kebenaran.** Koordinator menulis
   `SPEC.md` (28 Nov 2026) yang mengikat semua worker: aturan Kiroween,
   prinsip keras (§2), arsitektur (§3), kontrak data (§4), pembagian kerja
   (§8). Semua implementasi di repo ini dilacak balik ke SPEC.
2. **Specs di `.kiro/specs/`.** Tiga spec — `skeleton-core`,
   `faucet-watchdog`, `bounty-watchdog` — masing-masing berisi
   `requirements.md`, `design.md`, dan `tasks.md` (dengan kotak centang
   status yang nyata, termasuk tugas yang masih terbuka untuk worker lain
   dan koordinator).
3. **Steering sebagai aturan keras.** `.kiro/steering/` (`product.md`,
   `tech.md`, `structure.md`) menulis ulang prinsip SPEC §2 sebagai
   aturan yang mengikat setiap perubahan: report-only, jangan menebak,
   jujur di layar, tanpa secret, tes hijau.
4. **Hooks sebagai pengaman otomatis.** `.kiro/hooks/` berisi
   `on-save-run-tests.json` (jalankan tes tiap simpan file Python) dan
   `before-commit-verify.json` (pindai secret + jalankan seluruh tes
   sebelum commit).
5. **Agents sebagai peran review.** `.kiro/agents/` berisi `verifier.md`
   (memeriksa klaim terhadap sumber resmi) dan `rubric-reviewer.md`
   (mengaudit konsistensi rubrik terhadap SPEC §4.3).
6. **MCP config kosong yang jujur.** `.kiro/settings/mcp.json` tidak
   mendeklarasikan server apa pun — proyek ini tidak memakai MCP server
   dan tidak menyimpan kredensial di mana pun.

## Yang TIDAK terjadi (dan tidak diklaim)

- **Kiro IDE tidak dipakai** untuk membangun repo ini (tidak ada sesi
  Kiro IDE yang tercatat untuk proyek ini).
- **Kiro CLI tidak dipakai** (tidak ada perintah Kiro CLI yang dijalankan).
- **Kiro Crew tidak dipakai** (membungkus refresh terjadwal sebagai Kiro
  Crew app adalah item STRETCH di SPEC §7.4 — belum dikerjakan).
- **Kredit Kiro tidak dipakai / tidak diketahui.** Status 4.000 kredit
  yang diminta: **TIDAK DIKETAHUI**. Tidak ada angka pemakaian kredit
  yang bisa dilaporkan.

## Artefak yang nyata

| Artefak | Lokasi | Status |
|---|---|---|
| Specs (3 × requirements/design/tasks) | `.kiro/specs/` | Selesai |
| Steering (product/tech/structure) | `.kiro/steering/` | Selesai |
| Hooks (on-save + before-commit) | `.kiro/hooks/` | Selesai |
| Agents (verifier + rubric-reviewer) | `.kiro/agents/` | Selesai |
| MCP config (kosong, tanpa kredensial) | `.kiro/settings/mcp.json` | Selesai |
| SPEC master | `SPEC.md` (repo root, disalin dari koordinator) | Selesai |

`.kiro/` TIDAK masuk `.gitignore` — seluruh folder ini ikut ter-commit
ke repo publik, sesuai aturan Kiroween.
