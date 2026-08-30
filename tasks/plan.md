# Implementation plan: LinkCensus v0.1.0

## Overview

Build a stdlib-only Python CLI that turns URL collections into deterministic, explainable health reports. The project is implemented in vertical slices and remains runnable after each slice.

## Architecture decisions

1. Keep one authoritative `Entry` model from parsing through reporting so source provenance cannot be lost.
2. Make canonicalization pure and conservative; every removed query parameter is recorded as a reason.
3. Keep HTTP access behind an injected opener and make it opt-in, bounded, and report-oriented.
4. Use `argparse`, `urllib`, `html.parser`, `json`, and `pathlib` only in v0.1.0.

## Ordered slices

### Slice 1 — model and normalization

- Define entry/result records and URL normalization.
- Test tracking removal, fragments, ports, malformed schemes, and deterministic keys.

### Slice 2 — portable input parsing

- Parse URL lines, Netscape HTML, and Chrome JSON recursively.
- Preserve source location and reject unsupported input clearly.

### Slice 3 — census and offline reports

- Group duplicates, count classifications, and render text/JSON/Markdown/HTML.
- Add overwrite protection and CLI error codes.

### Slice 4 — opt-in live audit

- Add bounded redirect/status audit through an injected opener.
- Cover success, redirect, timeout, HTTP error, and invalid URL outcomes with fake network responses.

### Slice 5 — release surface

- Add committed example data, docs, license, security policy, contribution guide, CI, deterministic zipapp, and release checks.

## Checkpoints

- After Slice 2: parser tests and example census pass.
- After Slice 4: full suite passes without network access.
- Before publication: clean install, package inspection, CLI smoke test, and GitHub Actions workflow are verified.

## Risks and mitigations

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Over-aggressive URL rewriting | Incorrect duplicate suggestions | Fixed conservative rules and explainable normalization reasons |
| Private/sensitive URLs in audit | Privacy or service impact | Audit is explicit, no credentials, bounded requests, documented warning |
| HTML report injection | Local report XSS | Escape all user-derived text and use no inline untrusted HTML |
| Release artifact drift | Users cannot reproduce reports | Deterministic zipapp and a clean-install check |

## Completion evidence

- Public repository: `https://github.com/KanadeK/linkcensus`
- Public release: `v0.1.0` with zipapp, wheel, and `SHA256SUMS`
- CI: run `33305409674` passed on Python 3.11 and 3.12
- Notification: Gmail sent after public release verification
