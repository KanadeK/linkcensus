# LinkCensus project selection

Snapshot: 2026-08-30.

## Problem

URL collections accumulate tracking variants, redirects, dead links, and duplicate titles. Existing products tend to be one of three things: a full bookmark manager, a web archive, or a network crawler. LinkCensus is deliberately a report-first utility: it preserves the source collection, makes normalization explainable, and only performs network checks when explicitly requested.

## Similarity screen

| Project | Adjacent capability | LinkCensus boundary |
| --- | --- | --- |
| [Karakeep](https://github.com/karakeep-app/karakeep) | Self-hosted bookmark-everything app with search, archives, tags, and clients | No server, account, browser extension, content archive, or database service |
| [ArchiveBox](https://github.com/ArchiveBox/ArchiveBox) | Saves pages and media for long-term web archiving | Does not download or archive page contents |
| [lychee](https://github.com/lycheeverse/lychee) | Fast link checker for files and websites | Adds bookmark-aware parsing, tracking-parameter explanations, duplicate clusters, and a review report |
| [BrowserBookmarkChecker](https://github.com/VoxHash/BrowserBookmarkChecker) | GUI/CLI bookmark merging and fuzzy title matching | Read-only health census with optional network audit; no GUI or fuzzy merge |
| [ot](https://github.com/oxfern/ot) | Reads OneTab's private Chrome storage | Uses portable exports and documented formats; no browser profile or extension storage access |

The project is intentionally not a replacement for those tools. Its smallest complete promise is: “show me which URLs in this collection are duplicates, suspiciously parameterized, redirecting, or unreachable, with enough evidence to review every suggested action.”

## Demand signal

GitHub's 2026 developer-tool coverage highlights low-friction, reproducible, local tooling as a durable adoption pattern. The adjacent bookmark tools above demonstrate that browser data portability and tab/bookmark accumulation are recurring user problems, while their different boundaries leave room for a small report-first CLI.

## Explicit non-goals

- No automatic deletion or in-place bookmark rewriting.
- No page-body scraping, archive storage, malware verdicts, or credentials.
- No browser automation or private profile database parsing in v0.1.0.
- No promise of semantic duplicate detection beyond canonical URL identity.
