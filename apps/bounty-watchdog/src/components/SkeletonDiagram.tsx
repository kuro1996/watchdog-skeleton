// Diagram rangka template — penanda visual bahwa aplikasi ini lahir dari
// satu fondasi yang sama dengan Faucet Watchdog: ingest → verify → score →
// dashboard. Tampil di kedua aplikasi dengan isi yang sama.
const STEPS = [
  {
    n: "1",
    title: "Terima",
    desc: "Kumpulkan info dari halaman publik, JSON API, dan RSS.",
  },
  {
    n: "2",
    title: "Periksa",
    desc: "Cek sumber resmi: hidup atau mati, klaim angka cocok atau tidak.",
  },
  {
    n: "3",
    title: "Nilai",
    desc: "Skor rubrik 0–100 dari aturan yang tertulis di config.",
  },
  {
    n: "4",
    title: "Laporkan",
    desc: "Tampilkan jujur di dashboard. Tanpa tombol aksi apa pun.",
  },
];

export default function SkeletonDiagram() {
  return (
    <section
      aria-label="Rangka template"
      className="rounded-xl border border-blue-200 bg-white p-4"
    >
      <h2 className="text-base font-bold text-black">
        Rangka template — satu fondasi, dua aplikasi
      </h2>
      <p className="mt-1 text-sm leading-relaxed text-black">
        Bounty Watchdog dan Faucet Watchdog dibangun dari rangka yang sama.
        Yang berbeda hanya datanya: program bounty di sini, faucet testnet di
        aplikasi satunya.
      </p>
      <ol className="mt-4 space-y-3">
        {STEPS.map((step, i) => (
          <li key={step.n} className="flex gap-3">
            <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-blue-700 text-sm font-bold text-white">
              {step.n}
            </span>
            <div className="min-w-0">
              <p className="font-bold text-black">
                {step.title}
                {i < STEPS.length - 1 && (
                  <span className="ml-2 font-normal text-blue-700">↓</span>
                )}
              </p>
              <p className="text-sm leading-relaxed text-black">{step.desc}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
