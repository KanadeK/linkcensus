import json
import tempfile
import unittest
from pathlib import Path

from linkcensus.parsers import InputError, parse_file


class ParserTests(unittest.TestCase):
    def test_plain_text_preserves_line_and_invalid_entry_for_later_review(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "urls.txt"
            path.write_text("https://example.com\nnot-a-url\n\n", encoding="utf-8")

            entries = parse_file(path)

        self.assertEqual([(entry.line, entry.original_url) for entry in entries], [(1, "https://example.com"), (2, "not-a-url")])
        self.assertEqual(entries[0].folder, "")

    def test_netscape_html_preserves_nested_folder(self) -> None:
        html = """<!DOCTYPE NETSCAPE-Bookmark-file-1>
<DL><p><DT><H3>Work</H3><DL><p>
<DT><A HREF="https://example.com/a?utm_source=x">Example</A>
</DL></DL>
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bookmarks.html"
            path.write_text(html, encoding="utf-8")

            entries = parse_file(path)

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].title, "Example")
        self.assertEqual(entries[0].folder, "Work")
        self.assertEqual(entries[0].line, 3)

    def test_chrome_json_walks_all_roots_and_folders(self) -> None:
        document = {
            "roots": {
                "bookmark_bar": {
                    "type": "folder",
                    "name": "Bookmarks bar",
                    "children": [
                        {"type": "url", "name": "One", "url": "https://one.example"},
                        {"type": "folder", "name": "Nested", "children": [
                            {"type": "url", "name": "Two", "url": "https://two.example"}
                        ]},
                    ],
                }
            }
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "Bookmarks.json"
            path.write_text(json.dumps(document), encoding="utf-8")

            entries = parse_file(path)

        self.assertEqual([(entry.title, entry.folder) for entry in entries], [("One", "Bookmarks bar"), ("Two", "Bookmarks bar / Nested")])

    def test_invalid_json_is_a_user_facing_input_error(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "Bookmarks.json"
            path.write_text("{", encoding="utf-8")

            with self.assertRaisesRegex(InputError, "Invalid JSON"):
                parse_file(path)
