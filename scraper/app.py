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
    jobs[query] = {"status": "running", "count": 0}
    try:
        data = await scrape_google_maps(query=query, limit=limit, headless=True)

        if data and supabase:
            rows = [{**d, "source": "google_maps"} for d in data]
            supabase.table("businesses").upsert(rows, on_conflict="name,address").execute()

        jobs[query] = {"status": "done", "count": len(data)}
    except Exception as e:
        jobs[query] = {"status": "error", "error": str(e)}


@app.post("/scrape")
async def scrape(req: ScrapeRequest, background_tasks: BackgroundTasks):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="query tidak boleh kosong")

    background_tasks.add_task(run_scrape_job, req.query, req.limit)
    return {"status": "started", "query": req.query}


@app.get("/scrape/status")
def scrape_status(query: str):
    return jobs.get(query, {"status": "unknown"})
