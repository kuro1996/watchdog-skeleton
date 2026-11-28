// Kontrak data bounty — mengikuti SPEC §4.2 persis.
export type BountyStatus = "OPEN" | "PAUSED" | "CLOSED" | "STALE";
export type Verdict = "OK" | "CAUTION" | "AVOID" | "NEEDS HUMAN";

export interface BountyScore {
  free_to_submit: number;
  no_kyc: number;
  scope: number;
  payout: number;
  liveness: number;
  total: number;
}

export interface BountyItem {
  id: string;
  name: string;
  platform: string;
  url: string;
  submit_fee: number | null;
  fee_currency: string | null;
  kyc_required: boolean | null;
  scope: string;
  max_reward: string | null;
  reward_currency: string | null;
  deadline: string | null;
  status: BountyStatus;
  evidence: { url: string; checked_at: string; observed: string };
  score: BountyScore;
  verdict: Verdict;
}

export interface BountyDataset {
  generated_at: string | null;
  generator: string | null;
  /** true bila yang ditampilkan hanya contoh DEMO, bukan data live terverifikasi. */
  demo: boolean;
  items: BountyItem[];
}
