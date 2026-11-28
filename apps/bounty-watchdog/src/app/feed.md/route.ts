import { loadBounties, formatCheckedAt } from "@/lib/data";

// Cermin Markdown (AgentReady): daftar yang sama dalam bentuk teks polos,
// untuk agen dan pembaca yang tidak memakai HTML/JSON.
export async function GET() {
  const dataset = await loadBounties();
  const lines: string[] = [];
  lines.push("# Bounty Watchdog — daftar program");
  lines.push("");
  lines.push(
    dataset.demo
      ? "DATA DEMO — contoh saja, belum data live terverifikasi."
      : `Data dibuat: ${dataset.generated_at ?? "tidak tercatat"}.`,
  );
  lines.push("");
  for (const item of dataset.items) {
    const feeText =
      item.submit_fee == null
        ? "tidak dinyatakan"
        : item.submit_fee === 0
          ? "Gratis"
          : `${item.submit_fee} ${item.fee_currency ?? ""}`.trim();
    lines.push(`## ${item.name}`);
    lines.push("");
    lines.push(`- Platform: ${item.platform}`);
    lines.push(`- Status: ${item.status}`);
    lines.push(`- Verdict: ${item.verdict}`);
    lines.push(`- Skor: ${item.score.total} / 100`);
    lines.push(`- Biaya kirim laporan: ${feeText}`);
    lines.push(
      `- KYC: ${item.kyc_required == null ? "tidak dinyatakan" : item.kyc_required ? "wajib" : "tidak wajib"}`,
    );
    lines.push(`- Scope: ${item.scope}`);
    lines.push(`- Sumber: ${item.url}`);
    lines.push(
      `- Dicek terakhir: ${formatCheckedAt(item.evidence.checked_at)} — ${item.evidence.observed}`,
    );
    lines.push("");
  }
  lines.push(
    "Laporan saja: tidak kirim laporan, tidak ada wallet, tidak ada sign.",
  );
  return new Response(lines.join("\n"), {
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      "Cache-Control": "public, max-age=60",
    },
  });
}
