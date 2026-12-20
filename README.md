# Internship Mail Scout

A daily bot that scans **~960 company career portals and 13 job sources** for internships that fit *your* profile, and emails you **one clean digest every morning**. Runs free on GitHub Actions — no server, no laptop left on.

```
 13 sources ──► relevance filter ──► dedup + send cap ──► Gmail digest ──► your inbox
 (ATS APIs,      (intern + tech role    (each opening        (HTML + text,
  job boards,     + your grad batch      emailed at most      grouped by
  career pages)   + your locations)      N times)             source)
```

> **Using an AI agent (Claude Code, Codex, Cursor…) to set this up?**
> Point it at [`SETUP_FOR_AGENTS.md`](SETUP_FOR_AGENTS.md) (PDF: [`docs/Internship_Mail_Scout_Agent_Runbook.pdf`](docs/Internship_Mail_Scout_Agent_Runbook.pdf)) — a complete, step-by-step runbook written for agents.

---

## What it scans

| Source | How | Coverage |
|---|---|---|
| Greenhouse, Lever, Ashby | Official public JSON APIs | Every known board, every run |
| Workday, SmartRecruiters, Oracle CX | Public career-site APIs | Every known portal, every run |
| LinkedIn | Guest job search (no login) | Broad queries + rotating company batch |
| Unstop, Internshala, Naukri, Indeed | Public listings | Broad queries (+ rotation) |
| Adzuna | Official API (optional free key) | India intern search |
| Company career pages | HTML / JSON-LD / embedded ATS | Whole list, until a time budget |
| Hackathons | Unstop, Devfolio, MNC pages | High-value events (optional) |

A listing is emailed only if it is **(1)** an internship / trainee / new-grad role, **(2)** a tech or tech-adjacent role, **(3)** in one of your locations, **(4)** not for a different graduation batch, and **(5)** at a company on your watch list (configurable).

## Quick start (10 minutes)

1. **Use this template / fork** this repo into your own GitHub account (keep it private if you like — Actions are free either way within limits).
2. **Make a Gmail App Password** — Google Account → Security → turn on 2-Step Verification → *App passwords* → create one → copy the 16 characters.
3. **Add repository secrets** — your repo → Settings → Secrets and variables → Actions → *New repository secret*:

   | Secret | Value |
   |---|---|
   | `RECIPIENT_EMAIL` | Where the digest goes |
   | `SMTP_EMAIL` | The Gmail address that sends it |
   | `SMTP_APP_PASSWORD` | The 16-character App Password |
   | `EXTRA_RECIPIENTS` *(optional)* | More addresses, comma-separated |
   | `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` *(optional)* | Free key from developer.adzuna.com |

4. **Personalise** [`profile.json`](profile.json) — at minimum `grad_batch_year`. Optionally add companies to [`data/my_companies.csv`](data/my_companies.csv).
5. **Test it** — Actions tab → *Internship Scout Daily* → *Run workflow* → tick **Dry run** → check the log. Then run once without dry run and check your inbox (and Spam — mark it *Not spam*).

After that it runs by itself every day at 8:00 AM IST (edit the `cron` line in `.github/workflows/internship-scout.yml` to change it).

## Personalising — `profile.json`

| Key | What it does |
|---|---|
| `grad_batch_year` | Rejects postings that name a *different* batch ("Batch of 2026"). Postings with no batch pass. |
| `location_keywords` | A posting must mention one of these (or come from an India-only platform). |
| `foreign_location_keywords` | A listing naming one of these (and none of your locations) is dropped. Set `[]` to allow abroad roles. |
| `extra_role_keywords` | Extra title words that count as "your field" (e.g. `"product design"`, `"vlsi"`). |
| `extra_exclude_keywords` | Title words that always get a listing dropped (e.g. `"phd"`, `"sales"`). |
| `only_priority_companies` | `true` = only companies on the watch list; `false` = any company that passes the filters (noisier). |
| `linkedin_queries` | LinkedIn searches; `{year}` is replaced by your grad year. |
| `disabled_sources` | e.g. `["Naukri", "Indeed"]` to switch sources off. |
| `include_hackathons` | Include the hackathon section in the digest. |
| `max_sends_per_opening` | How many times the same opening may appear in your digest (default 2). |
| `timezone`, `timezone_label`, `send_hour_label`, `digest_title` | Cosmetic / scheduling labels. |

**Companies:** the shipped list is `data/priority_companies.json` (~960 firms: big tech, quant, fintech, product startups, banks, semis). Add yours in `data/my_companies.csv`, remove ones you don't want in `data/excluded_companies.txt`, then run `python expand_companies.py` (the daily run also does this automatically).

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill in your email + app password
python scout.py --dry-run       # fetch and log matches, send nothing
python scout.py --fast          # real run: sends the digest
python -m unittest discover -s tests -t .
```

Flags: `--dry-run` (no email), `--full` (ignore the send cap), `--no-hackathons`, `--no-email`.

## How "already emailed" is remembered

`seen_jobs.json` counts how many times each opening was emailed. On GitHub Actions it is carried between runs with the Actions cache. For a history that never expires, create the table in [`supabase/schema.sql`](supabase/schema.sql) on a free Supabase project and set `SUPABASE_URL` / `SUPABASE_KEY` secrets.

## Project layout

```
scout.py               entry point — collect → filter → dedup → email
user_profile.py        loads profile.json
config.py              env vars / secrets + tuning knobs
filters.py             relevance rules (intern? tech? batch? location? company?)
companies.py           watch-list loading + fuzzy company matching
expand_companies.py    builds the watch list (base + my_companies.csv + curated)
fetchers/              one module per source
emailer.py             HTML + text digest over SMTP
storage.py             send-count history (local JSON + optional Supabase)
.github/workflows/     daily cron + tests
```

## Notes & etiquette

- Scrapers use public, unauthenticated pages and APIs at a polite rate. Sites change; if a source starts returning 0 for days, check its fetcher.
- Don't run it more than a couple of times a day. One daily digest is the point.
- Never commit `.env` or put your App Password in code — use secrets.

MIT licensed.
