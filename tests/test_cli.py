import io
import tempfile
import unittest
from pathlib import Path

from linkcensus.cli import main


class CLITests(unittest.TestCase):
    def test_inspect_writes_json_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "urls.txt"
            output = root / "report.json"
            source.write_text("https://example.com\nhttps://example.com/?utm_source=x\n", encoding="utf-8")
            stdout = io.StringIO()
            stderr = io.StringIO()

            code = main(["inspect", str(source), "--format", "json", "--out", str(output)], stdout, stderr)

            self.assertEqual(code, 0)
            self.assertIn('"duplicate_groups": 1', output.read_text(encoding="utf-8"))
            self.assertIn("wrote", stdout.getvalue())
            self.assertEqual(stderr.getvalue(), "")

    def test_existing_output_requires_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "urls.txt"
            output = root / "report.md"
            source.write_text("https://example.com\n", encoding="utf-8")
            output.write_text("keep me", encoding="utf-8")
            stderr = io.StringIO()

            code = main(["inspect", str(source), "--out", str(output)], io.StringIO(), stderr)

            self.assertEqual(code, 2)
            self.assertIn("already exists", stderr.getvalue())
            self.assertEqual(output.read_text(encoding="utf-8"), "keep me")
