import Link from "next/link";
import type { BountyItem } from "@/lib/types";
import { formatCheckedAt } from "@/lib/data";
import { DemoBadge, StatusBadge, VerdictBadge } from "./Badges";

export default function BountyCard({
  item,
  demo,
}: {
  item: BountyItem;
  demo: boolean;
}) {
  const feeText =
    item.submit_fee == null
      ? "tidak dinyatakan"
      : item.submit_fee === 0
        ? "Gratis"
        : `${item.submit_fee} ${item.fee_currency ?? ""}`.trim();
  const rewardText =
    item.max_reward && item.reward_currency
      ? `sampai ${item.max_reward} ${item.reward_currency}`
      : "hadiah maksimum tidak dinyatakan";
  return (
    <article className="rounded-xl border border-blue-200 bg-white p-4">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="text-base font-bold text-black">{item.name}</h2>
        {demo && <DemoBadge />}
      </div>
      <p className="mt-0.5 text-sm text-black">Platform: {item.platform}</p>
      <div className="mt-2 flex flex-wrap gap-2">
        <StatusBadge status={item.status} />
        <VerdictBadge verdict={item.verdict} />
      </div>
      <dl className="mt-3 space-y-1 text-sm text-black">
        <div className="flex justify-between gap-4">
          <dt className="font-semibold">Biaya kirim laporan</dt>
          <dd>{feeText}</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt className="font-semibold">Hadiah terbesar</dt>
          <dd>{rewardText}</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt className="font-semibold">Skor</dt>
          <dd className="font-bold">{item.score.total} / 100</dd>
        </div>
        <div className="flex justify-between gap-4">
          <dt className="font-semibold">Dicek terakhir</dt>
          <dd>{formatCheckedAt(item.evidence.checked_at)}</dd>
        </div>
      </dl>
      <div
        className="mt-2 h-2 overflow-hidden rounded-full bg-blue-100"
        role="img"
        aria-label={`Skor ${item.score.total} dari 100`}
      >
        <div
          className="h-full bg-blue-700"
          style={{ width: `${Math.max(0, Math.min(100, item.score.total))}%` }}
        />
      </div>
      <Link
        href={`/bounty/${item.id}`}
        className="mt-3 inline-block rounded-lg bg-blue-700 px-3 py-1.5 text-sm font-bold text-white hover:bg-blue-800"
      >
        Lihat detail →
      </Link>
    </article>
  );
}
