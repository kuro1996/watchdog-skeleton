import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Bounty Watchdog — program bug bounty gratis, dicek dan dinilai",
  description:
    "Dashboard laporan saja: program bug bounty gratis yang sudah diverifikasi dari sumber resmi, dinilai dengan rubrik 0–100, dan dilaporkan apa adanya. Tidak pernah kirim laporan, tidak ada wallet, tidak ada sign.",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="id">
      <body>
        <header className="border-b border-blue-200 bg-blue-700 text-white">
          <div className="mx-auto max-w-2xl px-4 py-4">
            <p className="text-sm font-bold tracking-wide text-blue-100">
              WATCHDOG SKELETON
            </p>
            <Link href="/" className="text-xl font-bold tracking-tight">
              Bounty Watchdog
            </Link>
            <p className="mt-0.5 text-sm text-blue-100">
              Program bug bounty gratis — dicek dari sumber resmi, dinilai,
              lalu dilaporkan. Tidak ada yang bisa dikirim dari sini.
            </p>
            <nav className="mt-3 flex flex-wrap gap-2 text-sm font-semibold">
              <Link
                href="/"
                className="rounded-lg bg-white px-3 py-1.5 text-blue-700"
              >
                Daftar program
              </Link>
              <Link
                href="/api/bounties"
                className="rounded-lg bg-blue-600 px-3 py-1.5 text-white hover:bg-blue-500"
              >
                Data JSON
              </Link>
              <Link
                href="/feed.md"
                className="rounded-lg bg-blue-600 px-3 py-1.5 text-white hover:bg-blue-500"
              >
                Versi teks
              </Link>
              <Link
                href="/llms.txt"
                className="rounded-lg bg-blue-600 px-3 py-1.5 text-white hover:bg-blue-500"
              >
                llms.txt
              </Link>
              <a
                href="https://watchdog-skeleton-faucet.vercel.app"
                className="rounded-lg bg-blue-600 px-3 py-1.5 text-white hover:bg-blue-500"
              >
                Faucet Watchdog ↗
              </a>
            </nav>
          </div>
        </header>
        <main className="mx-auto max-w-2xl px-4 py-6">{children}</main>
        <footer className="mx-auto max-w-2xl px-4 pb-8 text-xs leading-relaxed text-slate-700">
          <p className="rounded-lg border border-blue-200 bg-blue-50 px-3 py-2 font-bold text-blue-900">
            LAPORAN SAJA · tidak kirim laporan · tidak ada wallet · tidak ada
            sign
          </p>
          <p className="mt-3">
            Bounty Watchdog · Watchdog Skeleton · Kiroween 2026 (Skeleton
            Crew) · Satu rangka template dengan Faucet Watchdog: terima →
            periksa → nilai → laporkan. Data hilang berarti NEEDS HUMAN,
            bukan tebakan. Program berbayar maksimal CAUTION — bukan target
            utama, tapi boleh tampil dengan label jujur bila terverifikasi.
          </p>
          <p className="mt-2">
            <span className="inline-block rounded-full border border-blue-300 bg-white px-2 py-0.5 font-bold text-blue-900">
              Template: Watchdog Skeleton
            </span>
          </p>
        </footer>
      </body>
    </html>
  );
}
