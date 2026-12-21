create extension if not exists pgcrypto;

create table if not exists businesses (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  rating numeric,
  address text,
  phone text,
  query text,
  source text default 'google_maps',
  created_at timestamptz not null default now(),
  unique (name, address)
);

create index if not exists businesses_query_idx on businesses (query);
create index if not exists businesses_created_at_idx on businesses (created_at desc);

-- Izinkan siapa saja baca data lewat anon key (dipakai frontend untuk nampilin hasil).
-- Insert/update/delete tetap hanya bisa lewat service_role key (backend Python),
-- karena service_role otomatis bypass RLS.
alter table businesses enable row level security;

drop policy if exists "Allow public read access" on businesses;
create policy "Allow public read access" on businesses
  for select
  using (true);

-- Status job scraping (ditulis GitHub Actions lewat service_role, dibaca website lewat anon key).
create table if not exists scrape_jobs (
  query text primary key,
  status text not null,
  count integer not null default 0,
  error text,
  updated_at timestamptz not null default now()
);

alter table scrape_jobs enable row level security;

drop policy if exists "Allow public read access" on scrape_jobs;
create policy "Allow public read access" on scrape_jobs
  for select
  using (true);
