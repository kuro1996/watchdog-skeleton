import { NextResponse } from "next/server";
import { loadBounties } from "@/lib/data";

// JSON API machine-readable (AgentReady): satu program berdasarkan id.
// Id yang tidak dikenal mengembalikan 404 yang jujur, bukan data kosong.
export async function GET(
  _request: Request,
  { params }: { params: Promise<{ id: string }> },
) {
  const { id } = await params;
  const dataset = await loadBounties();
  const item = dataset.items.find((i) => i.id === id);
  if (!item) {
    return NextResponse.json(
      { error: "not_found", id },
      { status: 404 },
    );
  }
  return NextResponse.json(item, {
    headers: { "Cache-Control": "public, max-age=60" },
  });
}
