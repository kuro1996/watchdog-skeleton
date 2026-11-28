import { loadFaucets, formatCheckedAt } from "@/lib/data";

// Cermin Markdown (AgentReady): daftar yang sama dalam bentuk teks polos,
// untuk agen dan pembaca yang tidak memakai HTML/JSON.
export async function GET() {
  const dataset = await loadFaucets();
  const lines: string[] = [];
  lines.push("# Faucet Watchdog — daftar faucet");
  lines.push("");
  lines.push(
    dataset.demo
      ? "DATA DEMO — contoh saja, belum data live terverifikasi."
      : `Data dibuat: ${dataset.generated_at ?? "tidak tercatat"}.`,
  );
  lines.push("");
  for (const item of dataset.items) {
    lines.push(`## ${item.name}`);
    lines.push("");
    lines.push(`- Jaringan: ${item.chain}`);
    lines.push(`- Status: ${item.status}`);
    lines.push(`- Verdict: ${item.verdict}`);
    lines.push(`- Skor: ${item.score.total} / 100`);
    lines.push(
      `- Jumlah per klaim: ${item.grant && item.grant_unit ? `${item.grant} ${item.grant_unit}` : "tidak dipublikasikan"}`,
    );
    lines.push(`- Sumber: ${item.url}`);
    lines.push(
      `- Dicek terakhir: ${formatCheckedAt(item.evidence.checked_at)} — ${item.evidence.observed}`,
    );
    lines.push("");
  }
  lines.push("Laporan saja: tidak klaim, tidak ada wallet, tidak ada sign.");
  return new Response(lines.join("\n"), {
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      "Cache-Control": "public, max-age=60",
    },
  });
}
