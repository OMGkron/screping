import { NextRequest, NextResponse } from "next/server";
import { dispatchScrape, getGithubConfig } from "@/lib/scraper";
import { supabase } from "@/lib/supabase";

// Job yang statusnya "running" tapi tidak diperbarui selama ini dianggap mati
// (misalnya workflow dibatalkan), jadi boleh dijalankan ulang.
const STALE_RUNNING_MS = 10 * 60 * 1000;

export async function POST(req: NextRequest) {
  const body = await req.json();
  const { query, limit } = body as { query?: string; limit?: number };

  if (!query || !query.trim()) {
    return NextResponse.json({ error: "query tidak boleh kosong" }, { status: 400 });
  }

  const cfg = getGithubConfig();
  if (!cfg) {
    return NextResponse.json(
      { error: "GITHUB_TOKEN belum di-set di Environment Variables Vercel" },
      { status: 500 }
    );
  }

  // Kalau query yang sama masih berjalan, jangan picu workflow kedua: cukup pantau yang ada.
  const { data: existing } = await supabase
    .from("scrape_jobs")
    .select("status, updated_at")
    .eq("query", query.trim())
    .maybeSingle();
  if (
    existing?.status === "running" &&
    Date.now() - new Date(existing.updated_at).getTime() < STALE_RUNNING_MS
  ) {
    return NextResponse.json({
      status: "already_running",
      query: query.trim(),
      started_at: existing.updated_at,
    });
  }

  const startedAt = new Date().toISOString();
  const safeLimit = Math.max(1, Math.min(200, Number(limit) || 50));

  try {
    const result = await dispatchScrape(cfg, query.trim(), safeLimit);
    if (!result.ok) {
      console.error(`[scrape] dispatch gagal: HTTP ${result.status} ${result.message}`);
      return NextResponse.json(
        { error: `Gagal memulai scraping di GitHub Actions (HTTP ${result.status}: ${result.message})` },
        { status: 502 }
      );
    }
    return NextResponse.json({ status: "started", query: query.trim(), started_at: startedAt });
  } catch (e) {
    console.error("[scrape] gagal menghubungi GitHub API:", e);
    return NextResponse.json({ error: "Tidak bisa menghubungi GitHub API." }, { status: 502 });
  }
}
