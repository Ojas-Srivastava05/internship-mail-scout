#!/usr/bin/env python3
"""Profile-driven filter behaviour (grad year, location, keywords)."""

import unittest

import filters
from user_profile import grad_year, keyword_regex, profile, source_enabled


class ProfileTests(unittest.TestCase):
    def test_profile_loads(self):
        self.assertIsInstance(grad_year(), int)
        self.assertTrue(profile()["location_keywords"])

    def test_own_batch_allowed(self):
        y = grad_year()
        self.assertTrue(filters.batch_year_ok(f"SDE Intern - Batch of {y}"))
        self.assertTrue(filters.batch_year_ok(f"Software Intern (Class of {y})"))

    def test_other_batch_rejected(self):
        y = grad_year()
        self.assertFalse(filters.batch_year_ok(f"SDE Intern - Batch of {y - 2}"))
        self.assertFalse(filters.batch_year_ok(f"SDE Intern - Batch of {y + 1}"))

    def test_no_batch_allowed(self):
        self.assertTrue(filters.batch_year_ok("Software Engineering Intern"))

    def test_keyword_regex_spaces_and_hyphens(self):
        rx = keyword_regex(["pan india"])
        self.assertTrue(rx.search("Pan-India"))
        self.assertTrue(rx.search("pan india"))
        self.assertIsNone(keyword_regex([]))

    def test_location_filter(self):
        self.assertTrue(
            filters.is_relevant("Software Engineering Intern", "Acme", "Bengaluru", require_priority=False)
        )

    def test_foreign_location_dropped(self):
        self.assertFalse(
            filters.is_relevant(
                "Software Engineering Intern - Aarhus, Denmark", "Acme", "", india_platform=True, require_priority=False
            )
        )
        self.assertTrue(
            filters.is_relevant(
                "Software Engineering Intern", "Acme", "London; Bengaluru", require_priority=False
            )
        )

    def test_sources_enabled_by_default(self):
        self.assertTrue(source_enabled("LinkedIn"))


if __name__ == "__main__":
    unittest.main()
