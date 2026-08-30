"""Deterministic report renderers."""

from __future__ import annotations

import html
import json
from typing import Any


def render_json(report: dict[str, Any]) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def _markdown_text(value: str) -> str:
    return value.replace("`", "'" ).replace("\r", " ").replace("\n", " ")


def render_markdown(report: dict[str, Any]) -> str:
    summary = report["summary"]
    lines = [
        "# LinkCensus report",
        "",
        f"- Total entries: **{summary['total']}**",
        f"- Valid URLs: **{summary['valid']}**",
        f"- Invalid URLs: **{summary['invalid']}**",
        f"- Duplicate groups: **{summary['duplicate_groups']}**",
        f"- Entries with tracking parameters removed: **{summary['tracking_entries']}**",
        "",
        "## Duplicate groups",
        "",
    ]
    if not report["duplicate_groups"]:
        lines.append("No duplicate groups were found.")
    else:
        for group in report["duplicate_groups"]:
            lines.append(f"- `{_markdown_text(group['normalized_url'])}`: entries {', '.join(str(i + 1) for i in group['entry_indexes'])}")
    lines.extend(["", "## Entries", "", "| # | Status | Title | URL | Source |", "|---:|---|---|---|---|"])
    for index, entry in enumerate(report["entries"], start=1):
        title = _markdown_text(entry["title"] or "(untitled)")
        url = _markdown_text(entry["normalized_url"] or entry["original_url"])
        source = _markdown_text(f"{entry['source']}:{entry['line']}")
        lines.append(f"| {index} | {entry['status']} | {title} | `{url}` | `{source}` |")
    return "\n".join(lines) + "\n"


def render_html(report: dict[str, Any]) -> str:
    summary = report["summary"]
    rows = []
    for index, entry in enumerate(report["entries"], start=1):
        shown_url = entry["normalized_url"] or entry["original_url"]
        rows.append(
            "<tr>"
            f"<td>{index}</td><td>{html.escape(entry['status'])}</td>"
            f"<td>{html.escape(entry['title'] or '(untitled)')}</td>"
            f"<td><code>{html.escape(shown_url)}</code></td>"
            f"<td><code>{html.escape(entry['source'])}:{entry['line']}</code></td>"
            "</tr>"
        )
    duplicate_rows = "".join(
        f"<li><code>{html.escape(group['normalized_url'])}</code> — entries "
        f"{html.escape(', '.join(str(i + 1) for i in group['entry_indexes']))}</li>"
        for group in report["duplicate_groups"]
    ) or "<li>No duplicate groups were found.</li>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>LinkCensus report</title>
<style>body{{font:16px system-ui,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#17202a}}table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #ccd;padding:.55rem;text-align:left}}code{{overflow-wrap:anywhere}}.stats{{display:flex;gap:1rem;flex-wrap:wrap}}.stat{{background:#edf4f4;padding:.8rem 1rem;border-radius:.5rem}}</style>
</head><body><h1>LinkCensus report</h1>
<div class="stats"><div class="stat">Total: <b>{summary['total']}</b></div><div class="stat">Valid: <b>{summary['valid']}</b></div><div class="stat">Invalid: <b>{summary['invalid']}</b></div><div class="stat">Duplicate groups: <b>{summary['duplicate_groups']}</b></div></div>
<h2>Duplicate groups</h2><ul>{duplicate_rows}</ul>
<h2>Entries</h2><table><thead><tr><th>#</th><th>Status</th><th>Title</th><th>URL</th><th>Source</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</body></html>\n"""
