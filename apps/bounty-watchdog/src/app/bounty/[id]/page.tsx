import { notFound } from "next/navigation";
import Link from "next/link";
import { loadBounties, formatCheckedAt } from "@/lib/data";
import { DemoBadge, StatusBadge, VerdictBadge } from "@/components/Badges";

export const revalidate = 60;

export async function generateStaticParams() {
  const dataset = await loadBounties();
  return dataset.items.map((item) => ({ id: item.id }));
}

const RUBRIC: { key: "free_to_submit" | "no_kyc" | "scope" | "payout" | "liveness"; label: string; max: number }[] = [
  { key: "free_to_submit", label: "Gratis kirim laporan (berbayar = 0)", max: 30 },
  { key: "no_kyc", label: "Tanpa KYC", max: 20 },
  { key: "scope", label: "Kejelasan scope", max: 20 },
  { key: "payout", label: "Kejelasan hadiah (mata uang + maks + aturan)", max: 15 },
  { key: "liveness", label: "Program buka, tenggat masih berlaku", max: 15 },
];

export default async function BountyDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const dataset = await loadBounties();
  const item = dataset.items.find((i) => i.id === id);
  if (!item) notFound();

  const feeText =
    item.submit_fee == null
      ? "tidak dinyatakan"
      : item.submit_fee === 0
        ? "Gratis"
        : `${item.submit_fee} ${item.fee_currency ?? ""}`.trim();
  const rewardText =
    item.max_reward && item.reward_currency
      ? `sampai ${item.max_reward} ${item.reward_currency}`
      : "tidak dinyatakan";
  const kycText =
    item.kyc_required == null
      ? "tidak dinyatakan di sumber resmi"
      : item.kyc_required
        ? "Ya, wajib KYC"
        : "Tidak wajib KYC";

  return (
    <div className="space-y-5">
      <Link href="/" className="text-sm font-bold text-blue-700">
        ← Kembali ke daftar program
      </Link>
      <section className="rounded-xl border border-blue-200 bg-white p-4">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-xl font-bold text-black">{item.name}</h1>
          {dataset.demo && <DemoBadge />}
        </div>
        <p className="mt-0.5 text-sm text-black">Platform: {item.platform}</p>
        <div className="mt-2 flex flex-wrap gap-2">
          <StatusBadge status={item.status} />
          <VerdictBadge verdict={item.verdict} />
        </div>
        <dl className="mt-4 space-y-2 text-sm text-black">
          <div className="flex justify-between gap-4">
            <dt className="font-semibold">Biaya kirim laporan</dt>
            <dd>{feeText}</dd>
          </div>
          <div className="flex justify-between gap-4">
            <dt className="font-semibold">KYC</dt>
            <dd>{kycText}</dd>
          </div>
          <div className="flex justify-between gap-4">
            <dt className="font-semibold">Hadiah terbesar</dt>
            <dd>{rewardText}</dd>
          </div>
          <div className="flex justify-between gap-4">
            <dt className="font-semibold">Tenggat</dt>
            <dd>{item.deadline ?? "tidak ada tenggat"}</dd>
          </div>
          <div>
            <dt className="font-semibold">Scope resmi</dt>
            <dd className="mt-0.5">{item.scope}</dd>
          </div>
        </dl>
        <a
          href={item.url}
          target="_blank"
          rel="noreferrer"
          className="mt-4 inline-block rounded-lg bg-blue-700 px-3 py-1.5 text-sm font-bold text-white hover:bg-blue-800"
        >
          Buka sumber resmi ↗
        </a>
      </section>

      <section className="rounded-xl border border-blue-200 bg-white p-4">
        <h2 className="text-base font-bold text-black">
          Skor: {item.score.total} / 100
        </h2>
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
        <p className="mt-2 text-sm text-black">
          Verdict: <strong>{item.verdict}</strong> — OK bila skor ≥ 70,
          CAUTION bila 40–69, AVOID bila &lt; 40. Program berbayar maksimal
          CAUTION, apa pun skornya.
        </p>
        <table className="mt-3 w-full text-sm text-black">
          <thead>
            <tr className="border-b border-blue-200 text-left">
              <th className="py-1.5 pr-2">Bagian rubrik</th>
              <th className="py-1.5 text-right">Skor</th>
            </tr>
          </thead>
          <tbody>
            {RUBRIC.map((row) => (
              <tr key={row.key} className="border-b border-blue-100">
                <td className="py-1.5 pr-2">{row.label}</td>
                <td className="py-1.5 text-right font-bold">
                  {item.score[row.key]} / {row.max}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="rounded-xl border border-blue-200 bg-white p-4">
        <h2 className="text-base font-bold text-black">Bukti pemeriksaan</h2>
        <dl className="mt-2 space-y-2 text-sm text-black">
          <div>
            <dt className="font-semibold">Dicek terakhir</dt>
            <dd>{formatCheckedAt(item.evidence.checked_at)}</dd>
          </div>
          <div>
            <dt className="font-semibold">Yang terlihat saat dicek</dt>
            <dd>{item.evidence.observed}</dd>
          </div>
          <div>
            <dt className="font-semibold">Sumber bukti</dt>
            <dd>
              <a
                href={item.evidence.url}
                target="_blank"
                rel="noreferrer"
                className="break-all font-semibold text-blue-700 underline"
              >
                {item.evidence.url}
              </a>
            </dd>
          </div>
        </dl>
      </section>
    </div>
  );
}
