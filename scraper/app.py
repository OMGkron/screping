import asyncio
import os

from dotenv import load_dotenv
from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client

from core import scrape_google_maps

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.environ.get("SUPABASE_SERVICE_KEY")

supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY) if SUPABASE_URL and SUPABASE_SERVICE_KEY else None

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Status job in-memory: cukup untuk single-instance backend (Render free tier: 1 instance).
jobs: dict[str, dict] = {}


class ScrapeRequest(BaseModel):
    query: str
    limit: int = 50


@app.get("/health")
def health():
    return {"status": "ok"}


async def run_scrape_job(query: str, limit: int):
    job = jobs[query]
    # Kunci unik di tabel adalah (name, address): simpan tiap kombinasi sekali saja,
    # supaya tempat yang muncul dua kali di Google Maps tidak bikin upsert gagal.
    seen: set[tuple[str, str]] = set()

    async def save_item(item: dict):
        if item["name"] == "tidak ada nama":
            return
        key = (item["name"], item["address"])
        if key in seen:
            return
        seen.add(key)

        if supabase:
            row = {**item, "source": "google_maps"}
            # Client Supabase bersifat sinkron: jalankan di thread lain agar tidak
            # menahan event loop (dan request /scrape/status tetap bisa dijawab).
            await asyncio.to_thread(
                lambda: supabase.table("businesses").upsert(row, on_conflict="name,address").execute()
            )
        job["count"] = len(seen)

    try:
        await scrape_google_maps(query=query, limit=limit, headless=True, on_item=save_item)
        job["status"] = "done"
    except Exception as e:
        # Data yang sudah tersimpan sebelum error tetap ada di Supabase.
        job["status"] = "error"
        job["error"] = str(e)


@app.post("/scrape")
async def scrape(req: ScrapeRequest, background_tasks: BackgroundTasks):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="query tidak boleh kosong")

    current = jobs.get(req.query)
    if current and current["status"] == "running":
        # Jangan jalankan dua browser untuk query yang sama: cukup pantau job yang sudah ada.
        return {"status": "already_running", "query": req.query}

    # Dicatat di sini (bukan di background task) supaya klik ganda yang cepat langsung tertolak.
    jobs[req.query] = {"status": "running", "count": 0, "target": req.limit}
    background_tasks.add_task(run_scrape_job, req.query, req.limit)
    return {"status": "started", "query": req.query}


@app.get("/scrape/status")
def scrape_status(query: str):
    return jobs.get(query, {"status": "unknown"})
