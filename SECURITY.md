# Security policy

## Scope

LinkCensus processes user-selected files locally. `audit` is the only feature that makes network requests, and it is opt-in. It does not use browser cookies, credentials, JavaScript execution, or page-body storage.

## Reporting

Please use GitHub's private vulnerability reporting for this repository. Do not include private URLs, bookmark exports, credentials, or personal data in a public issue.

## Design controls

- Input paths are explicit and source files are never modified.
- URL schemes are restricted to HTTP and HTTPS; URL userinfo is rejected.
- HTML output escapes user-derived text.
- HTTP redirects are capped at five and timeouts/workers are bounded.
- The default `inspect` path has no network dependency.
