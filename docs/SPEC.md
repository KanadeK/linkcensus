# LinkCensus v0.1.0 specification

## Objective

LinkCensus reads URL collections and produces a deterministic, reviewable census. It helps a privacy-conscious user understand duplicate links, tracking noise, malformed entries, and optional live link health without modifying source files.

## User-visible commands

```text
python -m linkcensus inspect INPUT... [--format text|json|markdown|html] [--out PATH]
python -m linkcensus audit INPUT... [--format text|json|markdown|html] [--out PATH]
python -m linkcensus --version
```

Inputs may be plain text, Netscape HTML bookmarks, or Chrome bookmark JSON. `inspect` is offline. `audit` performs network requests only when explicitly selected and returns a non-zero status when input/output errors occur; a URL finding is represented in the report rather than hidden in a traceback.

## Functional contract

- Parse one or more files and keep source file, line, title, folder, and original URL.
- Normalize URLs conservatively: lowercase hostname, remove default ports, remove fragments, normalize an empty path to `/`, and remove a documented list of tracking parameters.
- Group exact normalized URLs and report all source locations in each group.
- Classify entries as `valid`, `invalid`, or `unsupported` without dropping malformed lines silently.
- In `audit`, follow at most five redirects, use a bounded timeout, cap response reads, and record status, final URL, redirect count, and error class.
- Emit stable JSON plus human-readable Markdown or standalone escaped HTML. Output ordering is deterministic.
- Never overwrite an existing output file unless `--force` is supplied.

## Architecture

```text
input files -> parsers -> URL model -> canonicalization -> duplicate groups
                                      \-> optional HTTP audit -> report renderers
```

The implementation uses Python 3.11+ standard library only. Network access is isolated behind a small opener interface so the core remains deterministic and tests can use a fake opener.

## Testing strategy

- Unit tests for URL normalization, parsers, duplicate grouping, and audit result classification.
- Integration tests for CLI output, failure paths, deterministic reports, and overwrite protection.
- One end-to-end example run using committed demo data and all four report formats.
- No external network is used by the test suite.

## Boundaries

- Always: preserve originals, validate input paths, escape report output, keep network opt-in, run tests before commits.
- Ask first: adding a runtime dependency, changing the URL canonicalization policy, or adding automatic write-back to browser data.
- Never: store credentials, send URL collections anywhere by default, silently discard malformed entries, or mutate source bookmark files.

## Success criteria

1. A fresh Python 3.11+ environment can run the CLI without installing runtime dependencies.
2. The committed example produces stable JSON, Markdown, HTML, and a duplicate summary.
3. Unit and integration tests cover happy paths and malformed/timeout/redirect failures.
4. `python scripts/check.py` passes locally and in GitHub Actions.
5. A release archive contains source, examples, and a reproducible verification script.

## Open questions resolved for v0.1.0

- Network checking is opt-in, because URL collections may contain private or sensitive links.
- No generic tracking-parameter removal is attempted; only a fixed documented set is removed.
- Canonicalization does not infer URL equivalence from page content.
