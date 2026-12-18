# Scraper

Scraper Google Maps (Playwright) untuk Business Data Scraper.

## Cara jalan di production: GitHub Actions

Website (`web/app/api/scrape`) memicu workflow `.github/workflows/scrape.yml` lewat GitHub API.
Workflow menjalankan `run_job.py`, menyimpan hasil ke tabel `businesses`, dan menulis status ke
tabel `scrape_jobs` di Supabase (lihat `supabase_schema.sql`).

GitHub Secrets yang dibutuhkan (Settings → Secrets and variables → Actions):

- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY` (service_role key)

`app.py` + `Dockerfile` (FastAPI) masih bisa dipakai kalau suatu saat ingin pindah ke server sendiri.
