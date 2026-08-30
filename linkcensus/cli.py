"""Command-line entry point for LinkCensus."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import TextIO

from .census import build_report
from .parsers import InputError, parse_file
from .reports import render_html, render_json, render_markdown


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="linkcensus", description="Create an explainable URL collection census.")
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command, help_text in (("inspect", "inspect URLs without network access"), ("audit", "inspect and optionally check live HTTP status")):
        subparser = subparsers.add_parser(command, help=help_text)
        subparser.add_argument("inputs", nargs="+", type=Path, metavar="INPUT")
        subparser.add_argument("--format", choices=("text", "json", "markdown", "html"), default="text")
        subparser.add_argument("--out", type=Path, metavar="PATH")
        subparser.add_argument("--force", action="store_true", help="allow replacing the exact output path")
        if command == "audit":
            subparser.add_argument("--timeout", type=float, default=8.0, metavar="SECONDS")
            subparser.add_argument("--workers", type=int, default=4, metavar="N")
    return parser


def _render_text(report: dict) -> str:
    summary = report["summary"]
    lines = [
        f"LinkCensus {report['version']}",
        f"entries={summary['total']} valid={summary['valid']} invalid={summary['invalid']}",
        f"duplicate_groups={summary['duplicate_groups']} tracking_entries={summary['tracking_entries']}",
    ]
    for group in report["duplicate_groups"]:
        lines.append(f"duplicate: {group['normalized_url']} (entries {', '.join(str(i + 1) for i in group['entry_indexes'])})")
    for index, entry in enumerate(report["entries"], start=1):
        if entry["status"] == "invalid":
            lines.append(f"invalid: entry {index} {entry['error']} ({entry['source']}:{entry['line']})")
    return "\n".join(lines) + "\n"


def _render(report: dict, format_name: str) -> str:
    if format_name == "json":
        return render_json(report)
    if format_name == "markdown":
        return render_markdown(report)
    if format_name == "html":
        return render_html(report)
    return _render_text(report)


def _write_output(output: Path, content: str, force: bool) -> None:
    if output.exists() and not force:
        raise InputError(f"Output already exists: {output}; use --force after reviewing the target")
    try:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8", newline="\n")
    except OSError as error:
        raise InputError(f"Cannot write {output}: {error}") from error


def main(argv: list[str] | None = None, stdout: TextIO | None = None, stderr: TextIO | None = None) -> int:
    output_stream = stdout or sys.stdout
    error_stream = stderr or sys.stderr
    try:
        arguments = _parser().parse_args(argv)
        entries = [entry for path in arguments.inputs for entry in parse_file(path)]
        audit_results = None
        if arguments.command == "audit":
            from .audit import audit_entries

            audit_results = audit_entries(entries, timeout=arguments.timeout, workers=arguments.workers)
        report = build_report(entries, audit_results)
        content = _render(report, arguments.format)
        if arguments.out is None:
            output_stream.write(content)
        else:
            _write_output(arguments.out, content, arguments.force)
            output_stream.write(f"wrote {arguments.out}\n")
        return 0
    except (InputError, ValueError) as error:
        error_stream.write(f"error: {error}\n")
        return 2
