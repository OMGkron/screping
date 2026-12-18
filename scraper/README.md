---
title: Scraper API
emoji: 🗺️
colorFrom: blue
colorTo: green
sdk: docker
app_port: 8000
pinned: false
---

# Scraper API

Backend FastAPI + Playwright untuk Business Data Scraper.

Bisa di-deploy ke Render (lihat `render.yaml` di root repo) atau ke Hugging Face Spaces
(upload isi folder ini ke Space bertipe Docker; frontmatter di atas dibaca oleh Spaces).

Environment variables / secrets yang dibutuhkan:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY` (service_role key)

Endpoint: `GET /health`, `POST /scrape`, `GET /scrape/status?query=...`
