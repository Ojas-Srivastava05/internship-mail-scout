"""Load the user's search profile (profile.json) with safe defaults.

Everything that is specific to ONE person (graduation year, target locations,
extra keywords, which sources to run) lives in profile.json so nobody has to
edit Python to personalise the scout.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROFILE_PATH = ROOT / "profile.json"

DEFAULTS: dict = {
    "digest_title": "Internship Scout",
    "grad_batch_year": 2028,
    "timezone": "Asia/Kolkata",
    "timezone_label": "IST",
    "send_hour_label": "8 AM",
    "only_priority_companies": True,
    "include_hackathons": True,
    "max_sends_per_opening": 2,
    "location_keywords": [
        "india", "indian", "bangalore", "bengaluru", "hyderabad", "mumbai", "pune",
        "gurgaon", "gurugram", "noida", "chennai", "kolkata", "delhi", "ahmedabad",
        "surat", "remote india", "multiple locations", "pan india", "pan-india",
    ],
    # A listing whose title/location names one of these AND none of your
    # location_keywords is dropped. Set to [] if you also want abroad roles.
    "foreign_location_keywords": ["united states", "usa", "canada", "united kingdom", "england", "ireland", "germany", "netherlands", "denmark", "sweden", "norway", "finland", "france", "spain", "italy", "poland", "serbia", "switzerland", "austria", "israel", "australia", "japan", "china", "korea", "brazil", "mexico", "california", "washington", "new york", "texas", "seattle", "san francisco", "mountain view", "bellevue", "london", "berlin", "amsterdam", "dublin", "paris", "zurich", "toronto", "vancouver", "tokyo", "aarhus", "belgrade", "warsaw"],
    "extra_role_keywords": [],
    "extra_exclude_keywords": [],
    "linkedin_queries": [],  # empty → built-in defaults in fetchers/linkedin.py
    "disabled_sources": [],
}

# Names accepted in "disabled_sources" (case-insensitive)
ALL_SOURCES = [
    "Greenhouse", "Lever", "Ashby", "Workday", "SmartRecruiters", "Oracle CX",
    "LinkedIn", "Unstop", "Adzuna", "Internshala", "Naukri", "Indeed", "Careers Web",
]


@lru_cache(maxsize=1)
def profile() -> dict:
    data = dict(DEFAULTS)
    if PROFILE_PATH.exists():
        raw = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        for k, v in raw.items():
            if not k.startswith("_"):
                data[k] = v
    data["grad_batch_year"] = int(data["grad_batch_year"])
    return data


def grad_year() -> int:
    return profile()["grad_batch_year"]


def keyword_regex(words: list[str]) -> re.Pattern | None:
    """Compile a word-boundary regex from plain keywords (spaces match - or space)."""
    parts = []
    for w in words or []:
        w = (w or "").strip()
        if not w:
            continue
        esc = re.escape(w.lower()).replace(r"\ ", r"[\s-]+").replace(r"\-", r"[\s-]+")
        parts.append(esc)
    if not parts:
        return None
    return re.compile(r"\b(" + "|".join(parts) + r")\b", re.I)


def source_enabled(name: str) -> bool:
    disabled = {s.strip().lower() for s in profile().get("disabled_sources") or []}
    return name.strip().lower() not in disabled
