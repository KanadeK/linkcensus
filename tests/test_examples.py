import tempfile
import unittest
from pathlib import Path

from linkcensus.cli import main


ROOT = Path(__file__).parents[1]


class ExampleTests(unittest.TestCase):
    def test_committed_demo_runs_in_all_offline_report_formats(self) -> None:
        source = ROOT / "examples" / "demo.txt"
        with tempfile.TemporaryDirectory() as directory:
            for format_name in ("json", "markdown", "html"):
                output = Path(directory) / f"report.{format_name}"
                self.assertEqual(main(["inspect", str(source), "--format", format_name, "--out", str(output)]), 0)
                self.assertGreater(len(output.read_text(encoding="utf-8")), 100)

    def test_committed_browser_formats_are_readable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            self.assertEqual(main(["inspect", str(ROOT / "examples" / "bookmarks.html"), str(ROOT / "examples" / "Bookmarks.json"), "--format", "json", "--out", str(output)]), 0)
            report = output.read_text(encoding="utf-8")
        self.assertIn('"total": 4', report)
