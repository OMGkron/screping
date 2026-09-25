import { NextRequest, NextResponse } from "next/server";

export async function POST(req: NextRequest) {
  const body = await req.json();
  const { query, limit } = body as { query?: string; limit?: number };

  if (!query || !query.trim()) {
    return NextResponse.json({ error: "query tidak boleh kosong" }, { status: 400 });
  }

  const scraperUrl = process.env.SCRAPER_API_URL;
  if (!scraperUrl) {
    return NextResponse.json({ error: "SCRAPER_API_URL belum di-set" }, { status: 500 });
  }

  try {
    const res = await fetch(`${scraperUrl}/scrape`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, limit: limit ?? 50 }),
      signal: AbortSignal.timeout(15000),
    });

    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json({ error: data.detail ?? "Scraper gagal" }, { status: res.status });
    }

    return NextResponse.json(data);
  } catch {
    return NextResponse.json(
      { error: "Tidak bisa menghubungi scraper backend. Pastikan servicenya jalan." },
      { status: 502 }
    );
  }
}
