// Scraper dijalankan di GitHub Actions (workflow .github/workflows/scrape.yml).
// Website memicunya lewat GitHub API, lalu memantau status di tabel Supabase `scrape_jobs`.

const WORKFLOW_FILE = "scrape.yml";

export type GithubConfig = { token: string; repo: string; ref: string };

export function getGithubConfig(): GithubConfig | null {
  const token = process.env.GITHUB_TOKEN?.trim();
  if (!token) return null;
  return {
    token,
    repo: process.env.GITHUB_REPO?.trim() || "OMGkron/screping",
    ref: process.env.GITHUB_REF?.trim() || "main",
  };
}

function headers(token: string) {
  return {
    Accept: "application/vnd.github+json",
    Authorization: `Bearer ${token}`,
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "business-data-scraper",
  };
}

export async function dispatchScrape(
  cfg: GithubConfig,
  query: string,
  limit: number
): Promise<{ ok: true } | { ok: false; status: number; message: string }> {
  const res = await fetch(
    `https://api.github.com/repos/${cfg.repo}/actions/workflows/${WORKFLOW_FILE}/dispatches`,
    {
      method: "POST",
      headers: { ...headers(cfg.token), "Content-Type": "application/json" },
      body: JSON.stringify({ ref: cfg.ref, inputs: { query, limit: String(limit) } }),
      signal: AbortSignal.timeout(15000),
    }
  );
  if (res.ok) return { ok: true };
  const body = await res.json().catch(() => ({}));
  return { ok: false, status: res.status, message: body.message ?? res.statusText };
}

export async function checkWorkflow(cfg: GithubConfig): Promise<{ ok: boolean; reason?: string }> {
  try {
    const res = await fetch(
      `https://api.github.com/repos/${cfg.repo}/actions/workflows/${WORKFLOW_FILE}`,
      { headers: headers(cfg.token), cache: "no-store", signal: AbortSignal.timeout(10000) }
    );
    if (res.ok) return { ok: true };
    const body = await res.json().catch(() => ({}));
    return { ok: false, reason: `HTTP ${res.status}: ${body.message ?? res.statusText}` };
  } catch (e) {
    return { ok: false, reason: e instanceof Error ? e.message : String(e) };
  }
}
