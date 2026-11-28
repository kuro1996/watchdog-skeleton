// Menyalin data/bounties.json dari akar repo ke public/data/ bila ada,
// supaya ikut terbawa saat build. Bila file belum ada (worker data belum
// mengisinya), biarkan apa adanya — aplikasi memakai contoh DEMO berlabel.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const appDir = join(dirname(fileURLToPath(import.meta.url)), "..");
const repoRoot = join(appDir, "..", "..");
const src = join(repoRoot, "data", "bounties.json");
const destDir = join(appDir, "public", "data");
const dest = join(destDir, "bounties.json");

if (existsSync(src)) {
  mkdirSync(destDir, { recursive: true });
  copyFileSync(src, dest);
  console.log(`[sync-data] copied ${src} -> ${dest}`);
} else {
  console.log("[sync-data] data/bounties.json belum ada — memakai contoh DEMO.");
}
