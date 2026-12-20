#!/usr/bin/env python3
"""Build data/priority_companies.json — the list of companies the scout watches.

Sources, merged in order (duplicates skipped by fuzzy name match):
  1. data/priority_companies.json   (the shipped ~960-company base list)
  2. data/my_companies.csv          (YOUR additions — Company,Career Portal,Sector)
  3. data/curated_*.py              (built-in curated expansion)

Companies listed in data/excluded_companies.txt (one per line) are removed.
Run directly after editing my_companies.csv:  python expand_companies.py
"""

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from data.curated_bulk import CURATED_BULK
from data.curated_similar import CURATED_ADDITIONS

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "data" / "priority_companies.json"
CSV_PATH = ROOT / "data" / "all_companies.csv"
MY_CSV = ROOT / "data" / "my_companies.csv"
EXCLUDE_TXT = ROOT / "data" / "excluded_companies.txt"

GH_RE = re.compile(r"greenhouse\.io/([^/?\s]+)", re.I)
LEVER_RE = re.compile(r"jobs\.lever\.co/([^/?\s]+)", re.I)
ASHBY_RE = re.compile(r"ashbyhq\.com/([^/?\s]+)", re.I)


def _slug(rx: re.Pattern, portal: str) -> str | None:
    m = rx.search(portal or "")
    return m.group(1) if m else None


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def _fuzzy_exists(name: str, keys: set[str]) -> bool:
    n = _norm(name)
    if n in keys:
        return True
    for k in keys:
        if n == k:
            return True
        if (n.startswith(k) or k.startswith(n)) and abs(len(n) - len(k)) <= 8:
            return True
    return False


def expand() -> dict:
    existing: list[dict] = []
    if JSON_PATH.exists():
        existing = json.loads(JSON_PATH.read_text()).get("companies", [])

    keys = {_norm(c["name"]) for c in existing}
    added = 0
    merged = []
    for c in existing:
        row = dict(c)
        row.setdefault("source", "base_list")
        merged.append(row)

    # YOUR additions first, so your portal URL / sector wins over curated ones
    mine: list[tuple[str, str, str]] = []
    if MY_CSV.exists():
        with MY_CSV.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                name = (row.get("Company") or "").strip()
                if name and not name.startswith("#"):
                    mine.append((name, (row.get("Sector") or "").strip(), (row.get("Career Portal") or "").strip()))
    for name, sector, portal in mine:
        n = _norm(name)
        for row in merged:
            if _norm(row["name"]) == n:
                if portal:
                    row["portal"] = portal
                if sector:
                    row["sector"] = sector
                row["source"] = "my_companies"
                break
        else:
            merged.append({
                "name": name, "portal": portal, "sector": sector,
                "gh_slug": _slug(GH_RE, portal), "lever_slug": _slug(LEVER_RE, portal),
                "ashby_slug": _slug(ASHBY_RE, portal), "source": "my_companies",
                "added_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            })
            keys.add(n)
            added += 1

    all_curated = list(CURATED_ADDITIONS) + list(CURATED_BULK)
    for name, sector, portal in all_curated:
        if _fuzzy_exists(name, keys):
            continue
        entry = {
            "name": name,
            "portal": portal,
            "sector": sector,
            "gh_slug": None,
            "lever_slug": None,
            "ashby_slug": None,
            "source": "curated_expansion",
            "added_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }
        merged.append(entry)
        keys.add(_norm(name))
        added += 1

    excluded: set[str] = set()
    if EXCLUDE_TXT.exists():
        for line in EXCLUDE_TXT.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                excluded.add(_norm(line))
    if excluded:
        merged = [c for c in merged if _norm(c["name"]) not in excluded]

    merged.sort(key=lambda c: c["name"].lower())
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(merged),
        "original_count": len(existing),
        "curated_added": added,
        "companies": merged,
    }

    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps(payload, indent=2))

    with CSV_PATH.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "Company",
                "Career Portal",
                "Sector",
                "Source",
                "GH Slug",
                "Lever Slug",
                "Ashby Slug",
                "Added At",
            ],
        )
        writer.writeheader()
        for c in merged:
            writer.writerow(
                {
                    "Company": c["name"],
                    "Career Portal": c.get("portal", ""),
                    "Sector": c.get("sector", ""),
                    "Source": c.get("source", "base_list"),
                    "GH Slug": c.get("gh_slug") or "",
                    "Lever Slug": c.get("lever_slug") or "",
                    "Ashby Slug": c.get("ashby_slug") or "",
                    "Added At": c.get("added_at", ""),
                }
            )

    print(f"Total companies: {len(merged)} ({added} curated additions appended)")
    print(f"JSON → {JSON_PATH}")
    print(f"CSV  → {CSV_PATH}")
    return payload


if __name__ == "__main__":
    expand()
