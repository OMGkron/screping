import { NextRequest, NextResponse } from "next/server";
import { supabase } from "@/lib/supabase";

export const dynamic = "force-dynamic";

// Status dibaca dari tabel scrape_jobs yang ditulis workflow GitHub Actions.
// `since` = waktu job dipicu; status lama (dari pencarian sebelumnya) diabaikan.
export async function GET(req: NextRequest) {
  const query = req.nextUrl.searchParams.get("query");
  const since = req.nextUrl.searchParams.get("since");
  if (!query) return NextResponse.json({ status: "unknown" });

  const { data, error } = await supabase
    .from("scrape_jobs")
    .select("status, count, error, updated_at")
    .eq("query", query)
    .maybeSingle();

  if (error) return NextResponse.json({ status: "unknown", detail: error.message });
  if (!data) return NextResponse.json({ status: "queued" });
  if (since && new Date(data.updated_at).getTime() < new Date(since).getTime()) {
    return NextResponse.json({ status: "queued" });
  }
  return NextResponse.json(data);
}
