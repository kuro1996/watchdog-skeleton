import { promises as fs } from "node:fs";
import path from "node:path";
import type { BountyDataset } from "./types";

// Contoh DEMO — BUKAN data live. Tampil hanya bila data/bounties.json
// belum diisi worker data. Setiap item demo diberi label DEMO di layar.
const DEMO: BountyDataset = {
  generated_at: "2026-11-28T00:00:00+07:00",
  generator: "contoh DEMO (bukan refresh.py)",
  demo: true,
  items: [
    {
      id: "immunefi-contoh",
      name: "Immunefi — Program Contoh (DEMO)",
      platform: "Immunefi",
      url: "https://immunefi.com/bug-bounty/",
      submit_fee: 0,
      fee_currency: "USDC",
      kyc_required: false,
      scope: "Contoh scope: smart contract yang terdaftar di halaman program resmi.",
      max_reward: "1,000,000",
      reward_currency: "USD",
      deadline: null,
      status: "OPEN",
      evidence: {
        url: "https://immunefi.com/bug-bounty/",
        checked_at: "2026-11-28T00:00:00+07:00",
        observed:
          "CONTOH DEMO — angka ini contoh dari SPEC, belum diverifikasi ulang oleh worker data.",
      },
      score: { free_to_submit: 30, no_kyc: 20, scope: 18, payout: 12, liveness: 15, total: 95 },
      verdict: "OK",
    },
    {
      id: "hackenproof-contoh",
      name: "HackenProof — Program Contoh (DEMO)",
      platform: "HackenProof",
      url: "https://hackenproof.com",
      submit_fee: 0,
      fee_currency: "USDC",
      kyc_required: null,
      scope: "Contoh scope: program yang terdaftar di halaman platform resmi.",
      max_reward: null,
      reward_currency: null,
      deadline: null,
      status: "OPEN",
      evidence: {
        url: "https://hackenproof.com",
        checked_at: "2026-11-27T00:00:00+07:00",
        observed:
          "CONTOH DEMO — syarat KYC dan hadiah maksimum belum dinyatakan di sumber yang dicek, jadi verdict NEEDS HUMAN.",
      },
      score: { free_to_submit: 30, no_kyc: 0, scope: 15, payout: 0, liveness: 15, total: 60 },
      verdict: "NEEDS HUMAN",
    },
  ],
};

export async function loadBounties(): Promise<BountyDataset> {
  const candidates = [
    path.join(process.cwd(), "public", "data", "bounties.json"),
    path.join(process.cwd(), "..", "..", "data", "bounties.json"),
  ];
  for (const candidate of candidates) {
    try {
      const raw = await fs.readFile(candidate, "utf-8");
      const parsed = JSON.parse(raw) as BountyDataset;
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
