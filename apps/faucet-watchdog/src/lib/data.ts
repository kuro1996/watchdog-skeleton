import { promises as fs } from "node:fs";
import path from "node:path";
import type { FaucetDataset } from "./types";

// Contoh DEMO — BUKAN data live. Tampil hanya bila data/faucets.json
// belum diisi worker data. Setiap item demo diberi label DEMO di layar.
const DEMO: FaucetDataset = {
  generated_at: "2026-11-28T00:00:00+07:00",
  generator: "contoh DEMO (bukan refresh.py)",
  demo: true,
  items: [
    {
      id: "bnb-testnet-faucet",
      name: "BNB Chain Testnet Faucet",
      chain: "BNB Smart Chain Testnet",
      url: "https://testnet.bnbchain.org/faucet-smart",
      grant: "0.1",
      grant_unit: "tBNB",
      cooldown_seconds: 86400,
      daily_cap: null,
      claim_path: "masukkan alamat testnet → klaim",
      requires: ["alamat testnet"],
      status: "LIVE",
      evidence: {
        url: "https://testnet.bnbchain.org/faucet-smart",
        checked_at: "2026-11-28T00:00:00+07:00",
        observed:
          "CONTOH DEMO — angka ini contoh dari SPEC, belum diverifikasi ulang oleh worker data.",
      },
      score: { grant: 20, access: 18, reliability: 20, transparency: 12, freshness: 15, total: 85 },
      verdict: "OK",
    },
    {
      id: "sepolia-faucet-contoh",
      name: "Sepolia Testnet Faucet (contoh)",
      chain: "Ethereum Sepolia",
      url: "https://sepoliafaucet.com",
      grant: "0.5",
      grant_unit: "SepoliaETH",
      cooldown_seconds: null,
      daily_cap: null,
      claim_path: "masukkan alamat testnet → klaim",
      requires: ["alamat testnet"],
      status: "STALE",
      evidence: {
        url: "https://sepoliafaucet.com",
        checked_at: "2026-11-27T00:00:00+07:00",
        observed:
          "CONTOH DEMO — belum dicek ulang; status STALE karena pemeriksaan terakhir sudah lewat 24 jam.",
      },
      score: { grant: 18, access: 12, reliability: 10, transparency: 10, freshness: 0, total: 50 },
      verdict: "NEEDS HUMAN",
    },
  ],
};

export async function loadFaucets(): Promise<FaucetDataset> {
  const candidates = [
    path.join(process.cwd(), "public", "data", "faucets.json"),
    path.join(process.cwd(), "..", "..", "data", "faucets.json"),
  ];
  for (const candidate of candidates) {
    try {
      const raw = await fs.readFile(candidate, "utf-8");
      const parsed = JSON.parse(raw) as FaucetDataset;
      if (parsed && Array.isArray(parsed.items) && parsed.items.length > 0) {
        return {
          generated_at: parsed.generated_at ?? null,
          generator: parsed.generator ?? null,
          demo: false,
          items: parsed.items,
        };
      }
    } catch {
      // Coba kandidat berikutnya; bila semuanya gagal, pakai DEMO.
    }
  }
  return DEMO;
}

export function formatCheckedAt(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("id-ID", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Asia/Jakarta",
  });
}
