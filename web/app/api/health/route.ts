import { NextResponse } from "next/server";
import { supabase } from "@/lib/supabase";
import { getScraperUrl, wakeScraper } from "@/lib/scraper";

export const maxDuration = 60;
export const dynamic = "force-dynamic";

// Cek cepat dari browser: buka /api/health untuk melihat koneksi ke Supabase dan scraper backend.
export async function GET() {
  const scraperUrl = getScraperUrl();
  const scraper = scraperUrl
    ? await wakeScraper(scraperUrl)
    : { ok: false as const, reason: "SCRAPER_API_URL belum di-set" };

  const { error } = await supabase.from("businesses").select("id", { head: true, count: "exact" });

  return NextResponse.json({
    supabase: error ? { ok: false, reason: error.message } : { ok: true },
    scraper: { ...scraper, url_set: Boolean(scraperUrl) },
  });
}
