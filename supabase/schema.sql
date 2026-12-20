-- Optional: durable send history shared across runs/machines.
-- Run in Supabase → SQL editor, then set SUPABASE_URL + SUPABASE_KEY secrets.
create table if not exists public.internship_scout_seen (
  job_key       text primary key,
  send_count    integer not null default 1,
  first_sent_at timestamptz,
  last_sent_at  timestamptz
);

alter table public.internship_scout_seen enable row level security;
-- If you use the anon key, allow it to read/write this one table:
create policy "scout read"   on public.internship_scout_seen for select using (true);
create policy "scout insert" on public.internship_scout_seen for insert with check (true);
create policy "scout update" on public.internship_scout_seen for update using (true);
