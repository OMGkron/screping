import { NextResponse } from "next/server";
import { supabase } from "@/lib/supabase";
import { checkWorkflow, getGithubConfig } from "@/lib/scraper";

export const dynamic = "force-dynamic";

// Buka /api/health untuk melihat koneksi ke Supabase dan ke GitHub Actions.
export async function GET() {
  const cfg = getGithubConfig();
  const github = cfg ? await checkWorkflow(cfg) : { ok: false, reason: "GITHUB_TOKEN belum di-set" };

  const [biz, jobs] = await Promise.all([
    supabase.from("businesses").select("id", { head: true, count: "exact" }),
    supabase.from("scrape_jobs").select("query", { head: true, count: "exact" }),
  ]);

  return NextResponse.json({
    supabase: biz.error ? { ok: false, reason: biz.error.message } : { ok: true },
    scrape_jobs_table: jobs.error
      ? { ok: false, reason: `${jobs.error.message} (jalankan supabase_schema.sql)` }
      : { ok: true },
    github_actions: { ...github, repo: cfg?.repo, ref: cfg?.ref },
  });
}
