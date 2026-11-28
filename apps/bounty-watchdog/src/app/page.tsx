import { loadBounties, formatCheckedAt } from "@/lib/data";
import BountyCard from "@/components/BountyCard";
import SkeletonDiagram from "@/components/SkeletonDiagram";
import AutoRefresh from "@/components/AutoRefresh";

export const revalidate = 60;

export default async function HomePage() {
  const dataset = await loadBounties();
  const open = dataset.items.filter((i) => i.status === "OPEN").length;
  const stale = dataset.items.filter((i) => i.status === "STALE").length;
  const ok = dataset.items.filter((i) => i.verdict === "OK").length;
  const free = dataset.items.filter((i) => i.submit_fee === 0).length;

  return (
    <div className="space-y-5">
      <AutoRefresh />
      <section aria-label="Ringkasan">
        <h1 className="text-xl font-bold text-black">
          Program bug bounty gratis yang sudah dicek
        </h1>
        <p className="mt-1 text-sm leading-relaxed text-black">
          Setiap program di bawah ini dicek ke sumber resminya dan dinilai
          dengan rubrik 0–100. Yang belum bisa dicek ditulis NEEDS HUMAN —
          bukan ditebak. Yang berbayar bukan target utama, tapi tetap tampil
          dengan label jujur bila datanya terverifikasi.
        </p>
        {dataset.demo ? (
          <p className="mt-3 rounded-lg border border-amber-400 bg-amber-50 px-3 py-2 text-sm font-bold text-amber-900">
            DATA DEMO — ini contoh saja, belum data live. Worker data sedang
            mengisi data/bounties.json; begitu ada, contoh ini diganti
            otomatis.
          </p>
        ) : (
          <p className="mt-3 rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 text-sm font-bold text-blue-900">
            Data live · dibuat{" "}
            {dataset.generated_at
              ? formatCheckedAt(dataset.generated_at)
              : "waktu tidak tercatat"}
          </p>
        )}
        <div className="mt-3 grid grid-cols-3 gap-2 text-center">
          <div className="rounded-xl border border-blue-200 bg-white p-3">
            <p className="text-2xl font-bold text-black">
              {dataset.items.length}
            </p>
            <p className="text-xs font-semibold text-black">Program dicek</p>
          </div>
          <div className="rounded-xl border border-blue-200 bg-white p-3">
            <p className="text-2xl font-bold text-black">{open}</p>
            <p className="text-xs font-semibold text-black">Buka (OPEN)</p>
          </div>
          <div className="rounded-xl border border-blue-200 bg-white p-3">
            <p className="text-2xl font-bold text-black">{free}</p>
            <p className="text-xs font-semibold text-black">Gratis kirim</p>
          </div>
        </div>
        <p className="mt-2 text-sm text-black">
          {ok} dari {dataset.items.length} program berverdict OK; {stale}{" "}
          program perlu dicek ulang (STALE).
        </p>
      </section>

      <SkeletonDiagram />

      <section aria-label="Daftar program" className="space-y-3">
        {dataset.items.map((item) => (
          <BountyCard key={item.id} item={item} demo={dataset.demo} />
        ))}
      </section>

      <p className="text-xs leading-relaxed text-slate-700">
        Cara membaca: status OPEN berarti program masih menerima laporan saat
        terakhir dicek; STALE berarti pemeriksaan terakhir sudah lama dan
        harus dicek ulang sebelum percaya. Skor dihitung dari gratis tidaknya
        pengiriman, syarat KYC, kejelasan scope, kejelasan hadiah, dan
        program masih buka atau tidak.
      </p>
    </div>
  );
}
