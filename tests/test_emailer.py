#!/usr/bin/env python3
"""The digest renders without touching SMTP."""

import unittest

from emailer import build_digest_html, build_digest_text
from filters import Job, make_job


class EmailerRenderTests(unittest.TestCase):
    def setUp(self):
        self.jobs = [Job("Software Engineering Intern", "Acme", "Bengaluru", "https://example.com/1", "LinkedIn")]

    def test_html_lists_jobs(self):
        html = build_digest_html(self.jobs, new_only=True)
        self.assertIn("Acme", html)
        self.assertIn("https://example.com/1", html)

    def test_text_lists_jobs(self):
        self.assertIn("Acme", build_digest_text(self.jobs, new_only=True))

    def test_empty_digest(self):
        self.assertIn("No new openings", build_digest_html([], new_only=True, suppressed_count=3))

    def test_blog_post_titles_dropped(self):
        self.assertIsNone(
            make_job("From Intern to Staff Engineer: how Josh grew", "Acme", "India", "https://x", "Careers Web")
        )


if __name__ == "__main__":
    unittest.main()
