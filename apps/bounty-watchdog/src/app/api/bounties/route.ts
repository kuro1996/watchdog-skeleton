import { NextResponse } from "next/server";
import { loadBounties } from "@/lib/data";

// JSON API machine-readable (AgentReady): daftar program bounty terverifikasi.
export async function GET() {
  const dataset = await loadBounties();
  return NextResponse.json(dataset, {
    headers: { "Cache-Control": "public, max-age=60" },
  });
}
