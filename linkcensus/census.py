"""Build the offline census while retaining every parsed entry."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from . import __version__
from .model import Entry, normalize_url


def build_report(entries: list[Entry], audit_results: dict[int, dict[str, Any]] | None = None) -> dict[str, Any]:
    report_entries: list[dict[str, Any]] = []
    groups: defaultdict[str, list[int]] = defaultdict(list)
    tracking_entries = 0

    for index, entry in enumerate(entries):
        normalized = normalize_url(entry.original_url)
        if normalized.removed_parameters:
            tracking_entries += 1
        item: dict[str, Any] = {
            "source": entry.source,
            "line": entry.line,
            "title": entry.title,
            "folder": entry.folder,
            "original_url": entry.original_url,
            "status": "valid" if normalized.value is not None else "invalid",
            "normalized_url": normalized.value,
            "removed_parameters": list(normalized.removed_parameters),
            "error": normalized.error,
        }
        if audit_results is not None and index in audit_results:
            item["audit"] = audit_results[index]
        report_entries.append(item)
        if normalized.value is not None:
            groups[normalized.value].append(index)

    duplicate_groups = [
        {"normalized_url": url, "entry_indexes": indexes}
        for url, indexes in sorted(groups.items())
        if len(indexes) > 1
    ]
    valid = sum(item["status"] == "valid" for item in report_entries)
    return {
        "version": __version__,
        "summary": {
            "total": len(report_entries),
            "valid": valid,
            "invalid": len(report_entries) - valid,
            "duplicate_groups": len(duplicate_groups),
            "duplicate_entries": sum(len(group["entry_indexes"]) for group in duplicate_groups),
            "tracking_entries": tracking_entries,
        },
        "entries": report_entries,
        "duplicate_groups": duplicate_groups,
    }
