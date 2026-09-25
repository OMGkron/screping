import { NextRequest, NextResponse } from "next/server";

export async function GET(req: NextRequest) {
  const query = req.nextUrl.searchParams.get("query");
  const scraperUrl = process.env.SCRAPER_API_URL;

  if (!query || !scraperUrl) {
    return NextResponse.json({ status: "unknown" });
  }

  try {
    const res = await fetch(`${scraperUrl}/scrape/status?query=${encodeURIComponent(query)}`, {
      signal: AbortSignal.timeout(10000),
    });
    const data = await res.json();
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ status: "unknown" });
  }
}
