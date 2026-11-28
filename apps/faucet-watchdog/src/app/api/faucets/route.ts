import { NextResponse } from "next/server";
import { loadFaucets } from "@/lib/data";

// JSON API machine-readable (AgentReady): daftar faucet terverifikasi.
export async function GET() {
  const dataset = await loadFaucets();
  return NextResponse.json(dataset, {
    headers: { "Cache-Control": "public, max-age=60" },
  });
}
