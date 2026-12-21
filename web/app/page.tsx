"use client";

import { useEffect, useState } from "react";
import { supabase, type Business } from "@/lib/supabase";

const LAST_QUERY_KEY = "scraper_last_query";

export default function Home() {
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(50);
  const [loading, setLoading] = useState(false);
  const [progress, setProgress] = useState<string | null>(null);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [results, setResults] = useState<Business[]>([]);
  const [activeQuery, setActiveQuery] = useState<string | null>(null);
  const [viewingSaved, setViewingSaved] = useState(false);

  // Muat ulang hasil pencarian terakhir kalau halaman di-refresh, supaya data yang
  // sudah selesai di-scrape tidak "hilang" hanya karena state browser reset.
  useEffect(() => {
    const last = localStorage.getItem(LAST_QUERY_KEY);
    if (last) {
      setQuery(last);
      fetchResults(last);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function fetchResults(q: string) {
    const { data: rows } = await supabase
      .from("businesses")
      .select("*")
      .eq("query", q)
      .order("created_at", { ascending: false });
    setResults(rows ?? []);
    setActiveQuery(q);
  }

  async function pollStatus(q: string, l: number, since: string) {
    // Nunggu sampai ~2x estimasi waktu (minimal 10 menit), baru berhenti mantau di browser.
    // Proses di backend TIDAK ikut berhenti walau browser sudah nyerah nunggu.
    const maxAttempts = Math.max(120, Math.ceil((estimateTotalSeconds(l) * 2) / 5));
    let lastCount = 0;

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      await new Promise((r) => setTimeout(r, 5000));
      setElapsedSeconds((attempt + 1) * 5);

      const res = await fetch(
        `/api/scrape/status?query=${encodeURIComponent(q)}&since=${encodeURIComponent(since)}`
      );
      const status = await res.json();
      const count: number = status.count ?? 0;

      // Backend menyimpan data satu per satu: tampilkan yang sudah masuk tanpa menunggu selesai.
      if (count > lastCount) {
        lastCount = count;
        await fetchResults(q);
      }

      if (status.status === "done") {
        setProgress(null);
        await fetchResults(q);
        localStorage.setItem(LAST_QUERY_KEY, q);
        if (count === 0) {
          setError(
            `Scraping selesai tapi tidak ada data yang didapat untuk "${q}". Coba kata kunci lain atau ulangi beberapa saat lagi.`
          );
        } else {
          setSuccess(`Berhasil! ${count} data tersimpan untuk "${q}".`);
        }
        return;
      }
      if (status.status === "error") {
        setProgress(null);
        await fetchResults(q);
        setError(
          `Scraping gagal: ${status.error ?? "unknown error"}` +
            (count > 0 ? ` (${count} data sempat tersimpan dan ditampilkan di bawah.)` : "")
        );
        return;
      }
      // "queued" = workflow GitHub Actions belum mulai; "unknown" = gagal membaca status
      // sesaat dari Supabase. Keduanya cukup ditunggu di percobaan berikutnya.
      const detik = (attempt + 1) * 5;
      setProgress(
        status.status === "running"
          ? `Masih scraping, mohon tunggu... ${count}/${l} data tersimpan (sudah ${detik} detik)`
          : `Menyiapkan mesin scraper di GitHub Actions... (sudah ${detik} detik)`
      );
    }

    // Browser berhenti mantau, tapi proses di server kemungkinan masih jalan.
    setProgress(null);
    await fetchResults(q);
    localStorage.setItem(LAST_QUERY_KEY, q);
    setSuccess(
      `Scraping masih berjalan di server. Data yang sudah masuk ditampilkan di bawah; klik "Lihat Data Tersimpan" beberapa menit lagi untuk melihat sisanya.`
    );
  }

  // Estimasi kasar total waktu (detik) berdasarkan limit, cuma untuk menggerakkan progress bar.
  function estimateTotalSeconds(l: number) {
    return 120 + l * 6;
  }

  async function handleScrape(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);
    setElapsedSeconds(0);
    setProgress("Memulai scraping...");

    // Tampilkan dulu data lama (kalau ada) untuk query ini sambil scraping baru berjalan.
    await fetchResults(query);

    try {
      const res = await fetch("/api/scrape", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, limit }),
      });
      const data = await res.json();

      if (!res.ok) {
        setError(data.error ?? "Terjadi kesalahan");
        setProgress(null);
        return;
      }

      await pollStatus(data.query ?? query, limit, data.started_at ?? new Date().toISOString());
    } catch {
      setError("Gagal menghubungi server.");
      setProgress(null);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-zinc-50 px-6 py-16 dark:bg-black">
      <main className="mx-auto max-w-4xl">
        <h1 className="text-2xl font-semibold text-black dark:text-zinc-50">
          Business Data Scraper
        </h1>
        <p className="mt-1 text-sm text-zinc-600 dark:text-zinc-400">
          Cari data bisnis dari Google Maps dan simpan ke database.
        </p>

        <form onSubmit={handleScrape} className="mt-8 flex flex-col gap-3 sm:flex-row">
          <input
            type="text"
            required
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder='misal: "cafe di semarang"'
            className="flex-1 rounded-md border border-zinc-300 px-4 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-50"
          />
          <input
            type="number"
            min={1}
            max={200}
            value={limit}
            onChange={(e) => setLimit(Number(e.target.value))}
            className="w-full rounded-md border border-zinc-300 px-4 py-2 text-sm sm:w-24 dark:border-zinc-700 dark:bg-zinc-900 dark:text-zinc-50"
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-md bg-black px-5 py-2 text-sm font-medium text-white disabled:opacity-50 dark:bg-white dark:text-black"
          >
            {loading ? "Mencari..." : "Cari Baru"}
          </button>
          <button
            type="button"
            disabled={!query.trim() || viewingSaved}
            onClick={async () => {
              setViewingSaved(true);
              setError(null);
              setSuccess(null);
              const q = query;
              const { data: rows, error: err } = await supabase
                .from("businesses")
                .select("*")
                .eq("query", q)
                .order("created_at", { ascending: false });

              if (err) {
                setError(`Gagal memuat data: ${err.message}`);
              } else if (!rows || rows.length === 0) {
                setResults([]);
                setActiveQuery(null);
                setError(`Belum ada data tersimpan untuk "${q}".`);
              } else {
                setResults(rows);
                setActiveQuery(q);
                setSuccess(`Dimuat ${rows.length} data tersimpan untuk "${q}".`);
              }
              setViewingSaved(false);
            }}
            className="rounded-md border border-zinc-300 px-5 py-2 text-sm font-medium text-black disabled:opacity-50 dark:border-zinc-700 dark:text-zinc-50"
          >
            {viewingSaved ? "Memuat..." : "Lihat Data Tersimpan"}
          </button>
        </form>

        {error && (
          <p className="mt-4 text-sm text-red-600 dark:text-red-400">{error}</p>
        )}

        {progress && (
          <div className="mt-4">
            <div className="progress-track h-2 w-full rounded-full">
              <div
                className="progress-fill h-full rounded-full"
                style={{
                  width: `${Math.min(95, (elapsedSeconds / estimateTotalSeconds(limit)) * 100)}%`,
                }}
              >
                <div className="progress-shimmer" />
              </div>
            </div>
            <p className="mt-2 text-sm text-zinc-500">{progress}</p>
          </div>
        )}

        {success && (
          <p className="mt-4 rounded-md bg-green-50 px-4 py-2 text-sm text-green-700 dark:bg-green-950 dark:text-green-400">
            ✅ {success}
          </p>
        )}

        {results.length > 0 && activeQuery && (
          <div className="mt-8">
            <div className="mb-3 flex items-center justify-between">
              <p className="text-sm text-zinc-600 dark:text-zinc-400">
                {results.length} hasil tersimpan untuk &ldquo;{activeQuery}&rdquo;
              </p>
              <a
                href={`/api/export?query=${encodeURIComponent(activeQuery)}`}
                className="rounded-md border border-zinc-300 px-4 py-1.5 text-sm font-medium text-black dark:border-zinc-700 dark:text-zinc-50"
              >
                Export ke Excel
              </a>
            </div>

            <div className="overflow-x-auto rounded-md border border-zinc-200 dark:border-zinc-800">
              <table className="w-full text-left text-sm">
                <thead className="bg-zinc-100 dark:bg-zinc-900">
                  <tr>
                    <th className="px-4 py-2">Nama</th>
                    <th className="px-4 py-2">Rating</th>
                    <th className="px-4 py-2">Alamat</th>
                    <th className="px-4 py-2">Telepon</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((row) => (
                    <tr key={row.id} className="border-t border-zinc-200 dark:border-zinc-800">
                      <td className="px-4 py-2">{row.name}</td>
                      <td className="px-4 py-2">{row.rating ?? "-"}</td>
                      <td className="px-4 py-2">{row.address ?? "-"}</td>
                      <td className="px-4 py-2">{row.phone ?? "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
