import { NextRequest, NextResponse } from "next/server";
import { getScraperUrl, wakeScraper } from "@/lib/scraper";

// Beri waktu cukup untuk membangunkan backend Render yang sedang tidur.
export const maxDuration = 60;

export async function POST(req: NextRequest) {
  const body = await req.json();
  const { query, limit } = body as { query?: string; limit?: number };

  if (!query || !query.trim()) {
    return NextResponse.json({ error: "query tidak boleh kosong" }, { status: 400 });
  }

  const scraperUrl = getScraperUrl();
  if (!scraperUrl) {
    return NextResponse.json(
      { error: "SCRAPER_API_URL belum di-set di Environment Variables Vercel" },
      { status: 500 }
    );
  }

  const wake = await wakeScraper(scraperUrl);
  if (!wake.ok) {
    console.error(`[scrape] backend tidak merespons di ${scraperUrl}/health: ${wake.reason}`);
    return NextResponse.json(
      {
        error: `Scraper backend tidak merespons (${wake.reason}). Cek service di Render masih aktif dan SCRAPER_API_URL benar.`,
      },
      { status: 502 }
    );
  }

  try {
    const res = await fetch(`${scraperUrl}/scrape`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, limit: limit ?? 50 }),
      signal: AbortSignal.timeout(15000),
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      return NextResponse.json({ error: data.detail ?? `Scraper gagal (HTTP ${res.status})` }, { status: res.status });
    }

    return NextResponse.json(data);
  } catch (e) {
    console.error("[scrape] gagal memanggil /scrape:", e);
    return NextResponse.json(
      { error: "Tidak bisa menghubungi scraper backend. Pastikan servicenya jalan." },
      { status: 502 }
    );
  }
}
