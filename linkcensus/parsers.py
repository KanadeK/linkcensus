"""Portable, read-only URL collection parsers."""

from __future__ import annotations

import json
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from .model import Entry


class InputError(ValueError):
    """An input file cannot be interpreted as the selected portable format."""


def parse_file(path: Path) -> list[Entry]:
    """Parse one file based on its extension, preserving source provenance."""

    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise InputError(f"Cannot read {path}: {error}") from error
    except UnicodeDecodeError as error:
        raise InputError(f"Input is not UTF-8: {path}") from error

    suffix = path.suffix.lower()
    if suffix in {".html", ".htm"}:
        return _parse_netscape(path, text)
    if suffix == ".json":
        try:
            document = json.loads(text)
        except json.JSONDecodeError as error:
            raise InputError(f"Invalid JSON in {path}: {error.msg}") from error
        return _parse_chrome(path, document)
    return _parse_plain(path, text)


def _parse_plain(path: Path, text: str) -> list[Entry]:
    return [
        Entry(str(path), line_number, "", "", line.strip())
        for line_number, line in enumerate(text.splitlines(), start=1)
        if line.strip()
    ]


class _NetscapeParser(HTMLParser):
    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.entries: list[Entry] = []
        self.folders: list[str] = []
        self.dl_depth = 0
        self.pending_folder: list[str] | None = None
        self.pending_link: tuple[str, int] | None = None
        self.text_buffer: list[str] = []
        self.in_heading = False
        self.in_link = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered = tag.lower()
        if lowered == "dl":
            self.dl_depth += 1
        elif lowered == "h3":
            self.in_heading = True
            self.text_buffer = []
        elif lowered == "a":
            attributes = dict(attrs)
            href = attributes.get("href")
            if href is not None:
                self.in_link = True
                self.text_buffer = []
                self.pending_link = (href, self.getpos()[0])

    def handle_endtag(self, tag: str) -> None:
        lowered = tag.lower()
        if lowered == "h3" and self.in_heading:
            self.folders.append("".join(self.text_buffer).strip())
            self.in_heading = False
        elif lowered == "a" and self.in_link and self.pending_link is not None:
            url, line = self.pending_link
            self.entries.append(
                Entry(self.source, line, "".join(self.text_buffer).strip(), " / ".join(self.folders), url)
            )
            self.in_link = False
            self.pending_link = None
        elif lowered == "dl":
            if self.dl_depth >= 2 and self.folders:
                self.folders.pop()
            self.dl_depth = max(0, self.dl_depth - 1)

    def handle_data(self, data: str) -> None:
        if self.in_heading or self.in_link:
            self.text_buffer.append(data)


def _parse_netscape(path: Path, text: str) -> list[Entry]:
    parser = _NetscapeParser(str(path))
    parser.feed(text)
    parser.close()
    return parser.entries


def _parse_chrome(path: Path, document: Any) -> list[Entry]:
    if not isinstance(document, dict) or not isinstance(document.get("roots"), dict):
        raise InputError(f"Chrome JSON in {path} has no roots object")

    entries: list[Entry] = []

    def walk(node: Any, folders: tuple[str, ...]) -> None:
        if not isinstance(node, dict):
            raise InputError(f"Chrome JSON in {path} contains a non-object bookmark node")
        node_type = node.get("type")
        name = node.get("name", "")
        if not isinstance(name, str):
            raise InputError(f"Chrome JSON in {path} contains a non-string bookmark name")
        if node_type == "folder":
            children = node.get("children", [])
            if not isinstance(children, list):
                raise InputError(f"Chrome JSON in {path} has non-list folder children")
            next_folders = folders + ((name,) if name else ())
            for child in children:
                walk(child, next_folders)
        elif node_type == "url":
            url = node.get("url")
            if not isinstance(url, str):
                raise InputError(f"Chrome JSON in {path} contains a URL node without a string url")
            entries.append(Entry(str(path), 1, name, " / ".join(folders), url))
        else:
            raise InputError(f"Chrome JSON in {path} contains unsupported node type: {node_type!r}")

    for root in document["roots"].values():
        walk(root, ())
    return entries
