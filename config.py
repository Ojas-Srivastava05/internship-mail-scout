"""Configuration for the internship scout.

Secrets (email + app password) come from environment variables / .env.
Personal search preferences come from profile.json (see user_profile.py).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from user_profile import profile

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def _getenv(key: str, default: str = "") -> str:
    """Treat unset or blank env (e.g. an empty CI secret) as the default."""
    raw = os.getenv(key)
    if raw is None:
        return default
    raw = raw.strip()
    return raw if raw else default


# ─── Email (required) ────────────────────────────────────────────────────────
RECIPIENT_EMAIL = _getenv("RECIPIENT_EMAIL", "")
SMTP_EMAIL = _getenv("SMTP_EMAIL", RECIPIENT_EMAIL)
SMTP_APP_PASSWORD = _getenv("SMTP_APP_PASSWORD", "").replace(" ", "")
SMTP_HOST = _getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(_getenv("SMTP_PORT", "465"))
# Optional extra recipients (comma-separated), e.g. friends who want the same digest
EXTRA_RECIPIENTS = [
    addr.strip() for addr in _getenv("EXTRA_RECIPIENTS", "").split(",") if addr.strip()
]

# ─── Optional APIs ───────────────────────────────────────────────────────────
ADZUNA_APP_ID = _getenv("ADZUNA_APP_ID", "")
ADZUNA_APP_KEY = _getenv("ADZUNA_APP_KEY", "")
SUPABASE_URL = _getenv("SUPABASE_URL", "")
SUPABASE_KEY = _getenv("SUPABASE_KEY", "")

# ─── Profile-driven ──────────────────────────────────────────────────────────
TIMEZONE = profile()["timezone"]
TZ_LABEL = profile()["timezone_label"]
GRAD_BATCH_YEAR = str(profile()["grad_batch_year"])
MAX_EMAIL_SENDS = int(_getenv("MAX_EMAIL_SENDS", str(profile()["max_sends_per_opening"])))

# ─── State ───────────────────────────────────────────────────────────────────
SEEN_JOBS_PATH = ROOT / "seen_jobs.json"

# ─── Tuning ──────────────────────────────────────────────────────────────────
# Rotated sources (LinkedIn/Unstop/Naukri per-company) use COMPANY_BATCH_SIZE.
# Career portals: CAREERS_MAX_SCRAPES<=0 queues the full roster and stops on
# CAREERS_TIME_BUDGET_SEC (0 = no time limit — only sensible locally).
COMPANY_BATCH_SIZE = int(_getenv("COMPANY_BATCH_SIZE", "120"))
FETCH_WORKERS = int(_getenv("FETCH_WORKERS", "16"))
UNSTOP_MAX_COMPANIES = int(_getenv("UNSTOP_MAX_COMPANIES", "80"))
LINKEDIN_MAX_COMPANIES = int(_getenv("LINKEDIN_MAX_COMPANIES", "80"))
CAREERS_MAX_SCRAPES = int(_getenv("CAREERS_MAX_SCRAPES", "0"))
CAREERS_TIME_BUDGET_SEC = int(_getenv("CAREERS_TIME_BUDGET_SEC", "0"))
CAREERS_MAX_URLS_PER_COMPANY = int(_getenv("CAREERS_MAX_URLS_PER_COMPANY", "0"))
CAREERS_HTTP_TIMEOUT = int(_getenv("CAREERS_HTTP_TIMEOUT", "12"))
CAREERS_INFER_PLACEHOLDERS = _getenv("CAREERS_INFER_PLACEHOLDERS", "1").lower() in {"1", "true", "yes"}
ORACLE_PROBE_PER_RUN = int(_getenv("ORACLE_PROBE_PER_RUN", "40"))
ATS_PROBE_PER_RUN = int(_getenv("ATS_PROBE_PER_RUN", "20"))
FAST_MODE = _getenv("FAST_MODE", "").lower() in {"1", "true", "yes"}
