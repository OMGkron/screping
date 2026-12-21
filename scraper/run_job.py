"""Jalankan satu job scraping (dipakai GitHub Actions) dan simpan hasil + status ke Supabase.

Input lewat env: SCRAPE_QUERY, SCRAPE_LIMIT, SUPABASE_URL, SUPABASE_SERVICE_KEY.
Status job ditulis ke tabel `scrape_jobs` supaya website bisa memantau progresnya.
"""

import asyncio
import os
import sys
from datetime import datetime, timezone

from supabase import create_client

from core import scrape_google_maps


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_client():
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_SERVICE_KEY")
    if not url or not key:
        sys.exit("SUPABASE_URL / SUPABASE_SERVICE_KEY belum di-set di GitHub Secrets")
    return create_client(url, key)


def set_status(client, query: str, status: str, count: int = 0, error: str | None = None):
    client.table("scrape_jobs").upsert(
        {"query": query, "status": status, "count": count, "error": error, "updated_at": now_iso()},
        on_conflict="query",
    ).execute()


def main():
    query = os.environ.get("SCRAPE_QUERY", "").strip()
    if not query:
        sys.exit("SCRAPE_QUERY kosong")

    client = get_client()

    if len(sys.argv) >= 3 and sys.argv[1] == "--mark-failed":
        set_status(client, query, "error", error=sys.argv[2])
        return

    try:
        limit = max(1, min(200, int(os.environ.get("SCRAPE_LIMIT") or 50)))
    except ValueError:
        limit = 50

    set_status(client, query, "running")

    # Kunci unik tabel businesses adalah (name, address): simpan tiap kombinasi sekali saja.
    seen: set[tuple[str, str]] = set()

    async def save_item(item: dict):
        if item["name"] == "tidak ada nama":
            return
        key = (item["name"], item["address"])
        if key in seen:
            return
        seen.add(key)

        row = {**item, "source": "google_maps"}

        def write():
            client.table("businesses").upsert(row, on_conflict="name,address").execute()
            # Update count juga memperbarui updated_at, tanda bahwa job ini masih hidup.
            set_status(client, query, "running", count=len(seen))

        # Client Supabase sinkron: jalankan di thread lain supaya browser tidak ikut tertahan.
        await asyncio.to_thread(write)

    try:
        asyncio.run(scrape_google_maps(query=query, limit=limit, headless=True, on_item=save_item))
        set_status(client, query, "done", count=len(seen))
        print(f"Selesai: {len(seen)} data untuk '{query}'")
    except Exception as e:
        # Data yang sudah tersimpan sebelum error tetap ada di tabel businesses.
        set_status(client, query, "error", count=len(seen), error=str(e)[:500])
        raise

if __name__ == "__main__":
    main()
