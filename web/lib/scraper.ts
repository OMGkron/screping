// Backend scraper jalan di Render free tier. Service free di Render "tidur" setelah
// ~15 menit tanpa request, dan butuh 30-60+ detik untuk bangun lagi (image Playwright
// cukup besar). Helper ini membangunkan backend dulu lewat /health sebelum request asli.

export function getScraperUrl(): string | null {
  const url = process.env.SCRAPER_API_URL?.trim();
  if (!url) return null;
  return url.replace(/\/+$/, "");
}

export type WakeResult =
  | { ok: true; waitedMs: number }
  | { ok: false; reason: string };

export async function wakeScraper(baseUrl: string, budgetMs = 50000): Promise<WakeResult> {
  const start = Date.now();
  let lastError = "tidak ada respons";

  while (Date.now() - start < budgetMs) {
    const remaining = budgetMs - (Date.now() - start);
    try {
      const res = await fetch(`${baseUrl}/health`, {
        cache: "no-store",
        signal: AbortSignal.timeout(Math.min(20000, remaining)),
      });
      if (res.ok) return { ok: true, waitedMs: Date.now() - start };
      lastError = `HTTP ${res.status}`;
      // 404 artinya URL salah / service tidak ada, tidak perlu ditunggu.
      if (res.status === 404) break;
    } catch (e) {
      lastError = e instanceof Error ? `${e.name}: ${e.message}` : String(e);
    }
    await new Promise((r) => setTimeout(r, 3000));
  }

  return { ok: false, reason: lastError };
}
