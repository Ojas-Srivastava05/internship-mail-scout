# Internship Mail Scout — Agent Runbook

**Audience:** an AI coding agent (Claude Code, Codex, Cursor, etc.) setting this up end to end for a human, called **the user** below.
**Goal:** the user gets one email every morning listing new internships that match their resume, running for free on GitHub Actions.
**Source repo:** https://github.com/Ojas-Srivastava05/internship-mail-scout

Work through the phases in order. Each phase ends with a **check**. Do not move on until the check passes.

---

## Ground rules for the agent

1. **Never type, store, print or commit the user's Gmail App Password.** The user pastes it into GitHub secrets (or into `gh secret set`) themselves. You may create `.env` locally only if the user types the value into it.
2. **Never commit `.env`.** It is already in `.gitignore`; keep it there.
3. **Ask before anything outward-facing**: creating the GitHub repo, setting secrets, triggering a real (non-dry) run that sends email.
4. **Personalise from the user's resume, not from guesses.** If you cannot read the resume, ask the 6 questions in Phase 1.
5. Keep changes to `profile.json`, `data/my_companies.csv` and `data/excluded_companies.txt` unless the user asks for code changes.

---

## Phase 0 — Prerequisites

| Need | How to check | If missing |
|---|---|---|
| Python 3.10+ | `python3 --version` | Install from python.org / Homebrew |
| git | `git --version` | Install git |
| GitHub account | user confirms | user signs up at github.com |
| GitHub CLI (recommended) | `gh auth status` | `brew install gh` then the **user** runs `gh auth login` |
| A Gmail account with 2-Step Verification ON | user confirms | user enables it at myaccount.google.com → Security |

**Check:** all five are true.

---

## Phase 1 — Understand the user's profile

Read the user's resume (PDF/LaTeX/text) if available. Extract, or ask for:

1. **Graduation year** (e.g. 2028) → `grad_batch_year`
2. **Target locations** (default: all major Indian cities + "remote india") → `location_keywords`
3. **Roles of interest** beyond standard SWE / ML / data / quant (e.g. VLSI, product design, robotics) → `extra_role_keywords`
4. **Roles to avoid** (e.g. "phd", "sales", "mechanical") → `extra_exclude_keywords`
5. **Companies to add** that matter to them (dream companies, local startups) → `data/my_companies.csv`
6. **Abroad roles OK?** If yes → `foreign_location_keywords: []`

**Check:** you have written answers for all six.

---

## Phase 2 — Get the code into the user's GitHub

Preferred (with `gh`; ask the user first, it creates a repo under their account):

```bash
gh repo create internship-scout --private --clone \
  --template Ojas-Srivastava05/internship-mail-scout
cd internship-scout
```

If `--template` is refused (the repo might not be marked as a template), do this instead:

```bash
git clone https://github.com/Ojas-Srivastava05/internship-mail-scout internship-scout
cd internship-scout
rm -rf .git && git init -b main && git add -A && git commit -m "Initial import"
gh repo create internship-scout --private --source . --push
```

Private is recommended: the digest history and the user's company list stay private. GitHub Actions is free for private repos within the monthly minutes (a daily run uses roughly 25–35 min/day; if the user's free minutes run out, make the repo public — public repos get unlimited Actions minutes; no secrets are exposed either way).

**Check:** `gh repo view --web` opens the user's own repo, and `.github/workflows/internship-scout.yml` is in it.

---

## Phase 3 — Personalise

### 3a. `profile.json`

Edit only the values. Example for a 2027 grad interested in embedded systems, Bangalore/Pune only, no PhD roles:

```json
{
  "digest_title": "Asha's Internship Scout",
  "grad_batch_year": 2027,
  "location_keywords": ["bangalore", "bengaluru", "pune", "remote india", "india"],
  "extra_role_keywords": ["embedded", "firmware", "vlsi", "rtl"],
  "extra_exclude_keywords": ["phd", "mba"],
  "only_priority_companies": true,
  "include_hackathons": true
}
```

Key reference:

| Key | Meaning |
|---|---|
| `grad_batch_year` | Drops postings naming another batch ("Batch of 2026"). No batch mentioned → kept. |
| `location_keywords` | Posting must mention one, unless it comes from an India-only platform. |
| `foreign_location_keywords` | Posting naming one of these and none of the user's locations is dropped. `[]` to allow abroad. |
| `extra_role_keywords` / `extra_exclude_keywords` | Add to / subtract from the built-in tech-role rules (case-insensitive, whole words). |
| `only_priority_companies` | `true` (recommended) = only the ~960 watch-list companies + `my_companies.csv`. `false` = any company, more noise. |
| `linkedin_queries` | LinkedIn search strings; `{year}` → grad year. Tailor to the user's field. |
| `disabled_sources` | Any of: Greenhouse, Lever, Ashby, Workday, SmartRecruiters, Oracle CX, LinkedIn, Unstop, Adzuna, Internshala, Naukri, Indeed, Careers Web. |
| `max_sends_per_opening` | Same opening appears in at most N digests (default 2). |

### 3b. Companies

- Add to `data/my_companies.csv` as `Company,Career Portal,Sector`. A Greenhouse/Lever/Ashby URL in *Career Portal* is polled via the official API automatically.
- Remove unwanted ones by name in `data/excluded_companies.txt`.
- Rebuild: `python expand_companies.py` (prints the new total).

### 3c. Schedule (optional)

In `.github/workflows/internship-scout.yml`, the `cron` is UTC. `30 2 * * *` = 8:00 AM IST. Use crontab.guru to convert. Also update `send_hour_label` in `profile.json`.

**Check:**
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -t .      # must say OK
python -c "import json; json.load(open('profile.json')); print('profile OK')"
```

---

## Phase 4 — Local dry run (no email)

```bash
CAREERS_TIME_BUDGET_SEC=120 python scout.py --fast --dry-run
```

Takes ~5–10 minutes. Read the log:

- `Company list: N firms` — N should be ~960 + the user's additions.
- One `<Source>: K matches` line per source. Several sources returning 0 on a given day is normal; **all** returning 0 is not (check internet / filters).
- `Total unique matches after dedup: M` and a sample list of `• [NEW] [Source] Company — Title`.
- Ends with `Dry run — no email sent`.

Show the user the sample. If it is noisy, tighten `extra_exclude_keywords` / `location_keywords`; if it is empty, loosen them. Re-run.

**Check:** the user agrees the sample looks relevant.

---

## Phase 5 — Email credentials (the user does this part)

1. The **user** opens Google Account → Security → 2-Step Verification → **App passwords**, creates one named "Internship Scout", and copies the 16 characters.
2. Set repository secrets. Either the user does it in the web UI (repo → Settings → Secrets and variables → Actions → New repository secret), or the user runs these and pastes values when prompted (you run the command; the user types the value — `gh` reads it from the terminal, so it never appears in your context):

```bash
gh secret set RECIPIENT_EMAIL      # where the digest goes
gh secret set SMTP_EMAIL           # the Gmail that sends it
gh secret set SMTP_APP_PASSWORD    # the 16-char app password
# optional
gh secret set EXTRA_RECIPIENTS     # comma-separated
gh secret set ADZUNA_APP_ID
gh secret set ADZUNA_APP_KEY
```

**Check:** `gh secret list` shows at least `RECIPIENT_EMAIL`, `SMTP_EMAIL`, `SMTP_APP_PASSWORD`.

---

## Phase 6 — Push and test on GitHub Actions

```bash
git add -A && git commit -m "Personalise profile" && git push
gh workflow enable "Internship Scout Daily" 2>/dev/null || true
gh workflow run "Internship Scout Daily" -f dry_run=true
gh run watch                     # pick the run; ~10–30 min
```

Then, **with the user's OK**, a real run that sends mail:

```bash
gh workflow run "Internship Scout Daily"
gh run watch
```

Tell the user to check Inbox **and Spam**; if it is in Spam, mark it *Not spam* and add the sender to contacts.

**Check:** the user has the email. The `Tests` workflow is green.

---

## Phase 7 — Hand-over

Tell the user:

- It now runs daily at the cron time; they need do nothing.
- To change what they get: edit `profile.json` / `data/my_companies.csv` on github.com and commit — the next run uses it.
- To pause: Actions → Internship Scout Daily → ⋯ → Disable workflow.
- Scheduled workflows are auto-disabled by GitHub after 60 days with no repo activity; any commit (or re-enabling) restarts them.

---

## Troubleshooting

| Symptom | Cause → fix |
|---|---|
| `Verify SMTP credentials` fails: *Gmail rejected SMTP login* | Wrong/normal password, or 2-Step Verification off. Regenerate an App Password; reset `SMTP_APP_PASSWORD`. |
| `SMTP_EMAIL is not set` | Secret missing or misspelled. `gh secret list`. |
| No email but run is green | Check Spam. Check the run log for `Email sent:`. A dry run never sends. |
| "No new openings today" every day | Filters too tight, or everything is already at the send cap. Try a manual run with `full_scan=true`, loosen `profile.json`. |
| Same jobs every day | Send history not restored. Check the *Restore send history* step found a cache; for a permanent history add Supabase (`supabase/schema.sql`, then `SUPABASE_URL`, `SUPABASE_KEY` secrets). |
| A source always 0 / errors | That site changed its HTML/API. Disable it in `disabled_sources`, or fix the module in `fetchers/`. |
| Run hits the 50-minute timeout | Lower `CAREERS_TIME_BUDGET_SEC` in the workflow (e.g. 900). |
| Scheduled runs stopped | 60-day inactivity auto-disable → re-enable the workflow. |

## How it works (for code changes)

`scout.py` → `expand_companies.expand()` builds the watch list → each fetcher in `fetchers/` returns `Job`s built by `filters.make_job()` (which applies `is_relevant`: not excluded → batch OK → company on list → intern-ish → tech-ish → location) → `dedupe_jobs` → `storage.should_email` (send cap) → `emailer.send_digest` (one SMTP message to all recipients) → `storage.record_sends`. Tests live in `tests/`; run them after any change.
