# Architecture

LinkCensus has one data path:

```text
files -> parsers -> Entry -> normalize_url -> census -> report renderer
                                      \-> optional audit -> report renderer
```

`Entry` is the provenance boundary. Every parser emits the same model, so later stages can report where a URL came from. `normalize_url` is pure and never fetches a page. `audit_entries` receives an injectable fetcher for deterministic tests and uses the standard library opener in production.

The project intentionally has no database, browser extension, web service, or runtime dependency. A report is a derived artifact; the input files remain the authority.
