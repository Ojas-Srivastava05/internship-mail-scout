#!/usr/bin/env python3
"""Unit tests for Unstop stale-opportunity detection."""

import unittest
from datetime import datetime, timedelta, timezone

from fetchers.unstop_utils import is_expired, normalize_unstop_date, unstop_opportunity_is_stale


class UnstopStaleTests(unittest.TestCase):
    def test_normalize_offset(self):
        self.assertEqual(
            normalize_unstop_date("2023-06-30T00:00:00+05:30"),
            "2023-06-30T00:00:00+0530",
        )

    def test_expired_end_date(self):
        self.assertTrue(is_expired("2023-06-30T00:00:00+05:30"))
        self.assertTrue(is_expired("2025-09-30T10:35:00+05:30"))

    def test_future_end_date(self):
        future = (datetime.now(timezone.utc) + timedelta(days=30)).strftime("%Y-%m-%d")
        self.assertFalse(is_expired(future))

    def test_stale_when_registration_ended(self):
        item = {
            "title": "HackOn With Amazon 6.0",
            "end_date": "2026-07-31T23:59:00+05:30",
            "regnRequirements": {
                "end_regn_dt": "2026-05-28T23:59:35+05:30",
                "remainingDaysArray": {"text": "Ended"},
            },
        }
        self.assertTrue(unstop_opportunity_is_stale(item))

    def test_open_when_registration_active(self):
        now = datetime.now(timezone.utc)
        end = (now + timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%S+05:30")
        regn = (now + timedelta(days=20)).strftime("%Y-%m-%dT%H:%M:%S+05:30")
        item = {
            "title": "Adobe University Hackathon",
            "end_date": end,
            "regnRequirements": {
                "end_regn_dt": regn,
                "remainingDaysArray": {"text": " days left"},
            },
        }
        self.assertFalse(unstop_opportunity_is_stale(item))

    def test_stale_closed_internship(self):
        item = {
            "title": "Backend Internship",
            "end_date": "2023-06-30T00:00:00+05:30",
            "regnRequirements": {
                "end_regn_dt": "2023-06-30T00:00:00+05:30",
                "remainingDaysArray": {"text": "Ended"},
            },
        }
        self.assertTrue(unstop_opportunity_is_stale(item))

    def test_stale_myntra_rampup(self):
        item = {
            "title": "Myntra RampUp - SDE Internship",
            "end_date": "2025-09-30T10:35:00+05:30",
            "regnRequirements": {
                "end_regn_dt": "2025-09-17T23:59:00+05:30",
                "remainingDaysArray": {"text": "Ended"},
            },
        }
        self.assertTrue(unstop_opportunity_is_stale(item))


if __name__ == "__main__":
    raise SystemExit(unittest.main())
