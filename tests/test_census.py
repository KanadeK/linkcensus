import json
import unittest

from linkcensus.census import build_report
from linkcensus.model import Entry
from linkcensus.reports import render_json, render_markdown


class CensusTests(unittest.TestCase):
    def test_groups_canonical_duplicates_and_keeps_invalid_entries(self) -> None:
        entries = [
            Entry("one.txt", 1, "First", "", "https://example.com/?utm_source=x&id=7"),
            Entry("two.txt", 4, "Second", "Saved", "https://EXAMPLE.com?id=7"),
            Entry("two.txt", 5, "Broken", "Saved", "file:///secret"),
        ]

        report = build_report(entries)

        self.assertEqual(report["summary"], {
            "total": 3,
            "valid": 2,
            "invalid": 1,
            "duplicate_groups": 1,
            "duplicate_entries": 2,
            "tracking_entries": 1,
        })
        self.assertEqual(report["duplicate_groups"][0]["entry_indexes"], [0, 1])
        self.assertEqual(report["entries"][2]["error"], "unsupported scheme")

    def test_json_is_stable_and_markdown_explains_review_actions(self) -> None:
        entries = [Entry("links.txt", 1, "Example", "", "https://example.com")]

        report = build_report(entries)
        encoded = render_json(report)
        decoded = json.loads(encoded)

        self.assertEqual(decoded, report)
        self.assertIn("No duplicate groups", render_markdown(report))
        self.assertIn("https://example.com/", render_markdown(report))
