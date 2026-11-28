"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";

// Muat ulang data halaman secara ringan tiap 2 menit, tanpa reload penuh.
export default function AutoRefresh() {
  const router = useRouter();
  useEffect(() => {
    const t = setInterval(() => router.refresh(), 120_000);
    return () => clearInterval(t);
  }, [router]);
  return null;
}
