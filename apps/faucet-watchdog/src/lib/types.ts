// Kontrak data faucet — mengikuti SPEC §4.1 persis.
export type FaucetStatus = "LIVE" | "LIMITED" | "DOWN" | "STALE";
export type Verdict = "OK" | "CAUTION" | "AVOID" | "NEEDS HUMAN";

export interface FaucetScore {
  grant: number;
  access: number;
  reliability: number;
  transparency: number;
  freshness: number;
  total: number;
}

export interface FaucetItem {
  id: string;
  name: string;
  chain: string;
  url: string;
  grant: string | null;
  grant_unit: string | null;
  cooldown_seconds: number | null;
  daily_cap: string | null;
  claim_path: string;
  requires: string[];
  status: FaucetStatus;
  evidence: { url: string; checked_at: string; observed: string };
  score: FaucetScore;
  verdict: Verdict;
}

export interface FaucetDataset {
  generated_at: string | null;
  generator: string | null;
  /** true bila yang ditampilkan hanya contoh DEMO, bukan data live terverifikasi. */
  demo: boolean;
  items: FaucetItem[];
}
