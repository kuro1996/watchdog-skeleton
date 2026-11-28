import type { BountyStatus, Verdict } from "@/lib/types";

const STATUS_STYLE: Record<BountyStatus, string> = {
  OPEN: "bg-green-100 text-green-900 border-green-300",
  PAUSED: "bg-amber-100 text-amber-900 border-amber-300",
  CLOSED: "bg-red-100 text-red-900 border-red-300",
  STALE: "bg-slate-200 text-slate-800 border-slate-400",
};

const VERDICT_STYLE: Record<Verdict, string> = {
  OK: "bg-green-700 text-white border-green-700",
  CAUTION: "bg-amber-500 text-white border-amber-500",
  AVOID: "bg-red-700 text-white border-red-700",
  "NEEDS HUMAN": "bg-slate-700 text-white border-slate-700",
};

export function StatusBadge({ status }: { status: BountyStatus }) {
  return (
    <span
      className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-bold ${STATUS_STYLE[status]}`}
    >
      {status}
    </span>
  );
}

export function VerdictBadge({ verdict }: { verdict: Verdict }) {
  return (
    <span
      className={`inline-block rounded-full border px-2.5 py-0.5 text-xs font-bold ${VERDICT_STYLE[verdict]}`}
    >
      {verdict}
    </span>
  );
}

export function DemoBadge() {
  return (
    <span className="inline-block rounded-full border border-amber-400 bg-amber-100 px-2.5 py-0.5 text-xs font-bold text-amber-900">
      DEMO
    </span>
  );
}
