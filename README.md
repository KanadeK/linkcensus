# LinkCensus

[![CI](https://github.com/KanadeK/linkcensus/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/linkcensus/actions/workflows/ci.yml)

**A local-first census for URL collections: duplicates, tracking noise, malformed entries, and optional live HTTP health — with every suggestion explainable.**

LinkCensus is a small, report-first CLI for people whose browser bookmarks and URL exports have outgrown manual cleanup. It reads portable files, preserves the original URL and source location, and produces JSON, Markdown, HTML, or terminal output.

It is deliberately not a bookmark manager, web archive, malware scanner, or browser automation tool. `inspect` is offline. `audit` is an explicit opt-in network operation.

## Quick start

Requires Python 3.11 or newer. There are no runtime dependencies.

```powershell
git clone https://github.com/KanadeK/linkcensus.git
cd linkcensus
python -m linkcensus inspect examples/demo.txt
python -m linkcensus inspect examples/demo.txt --format html --out report.html
python -m linkcensus audit examples/demo.txt --format json --out audit.json
```

The live audit is bounded to five redirects, a 60-second maximum timeout setting, and 16 workers. It does not send cookies or credentials and reads at most one response byte.

## Supported inputs

- Plain text: one URL per non-empty line.
- Netscape HTML bookmark exports from common browsers.
- Chrome/Chromium `Bookmarks` JSON exports.

Malformed entries remain in the report as `invalid`; they are never silently dropped. Canonicalization is conservative: hostname case, default ports, fragments, empty paths, query ordering, and a fixed list of tracking parameters are handled. Page content is never used to infer equivalence.

## Output

Every report includes the original value, normalized value, source path and line, folder/title where available, status, normalization reasons, and duplicate groups. Existing output files are protected unless `--force` is explicitly supplied.

Exit codes:

- `0`: report generated.
- `2`: invalid input, invalid options, or output failure.

## Privacy and safety

All parsing and offline reporting happens on your machine. `inspect` performs no network request. `audit` contacts the normalized URLs you explicitly provide; review collections before enabling it, especially if they contain private hostnames or sensitive paths. LinkCensus never writes back to browser files.

See [SECURITY.md](SECURITY.md) for the threat boundary and reporting route.

## Development and verification

```powershell
python -m unittest discover -s tests -v
python scripts/check.py
python scripts/build_zipapp.py
python dist/linkcensus-0.1.0.pyz inspect examples/demo.txt --format json
```

`scripts/check.py` runs the full suite, builds a deterministic zipapp in a temporary directory, verifies `--version`, and executes the committed demo from the zipapp. CI repeats the same check on Python 3.11 and 3.12 and builds a wheel.

## Failure repair

1. For `Invalid JSON`, export the browser file again and run `inspect` on the smallest copy; do not hand-edit a live profile.
2. For `Output already exists`, review the path and use a new path or `--force`.
3. For `network_error` or `http_error`, rerun `inspect` to separate URL parsing from network state, then retry `audit` with a bounded `--timeout`.
4. For a failing test or zipapp check, preserve the first traceback, run the narrowest failing test, and do not weaken an assertion; see [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## License

MIT. See [LICENSE](LICENSE).
