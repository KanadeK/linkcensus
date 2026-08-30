# ADR 0001: stdlib-only report-first distribution

Date: 2026-08-30  
Status: accepted

## Context

URL collections can contain private or sensitive data. The first release needs to be easy to inspect, reproducible in CI, and safe to run without sending data to a service. Browser extensions and archive servers solve broader problems but introduce permissions, storage, and operational cost outside the first user promise.

## Decision

Ship a Python 3.11+ CLI using the standard library only. Keep the input files authoritative, make `inspect` offline, and isolate the explicit network audit behind an injectable fetcher with bounded limits. Distribute source plus a deterministic zipapp in the GitHub Release.

## Consequences

Positive:

- No runtime dependency or account is required.
- Unit tests can cover all core logic without internet access.
- The report can be reviewed before any user decides what to change.

Negative:

- v0.1.0 does not read proprietary browser databases or render page content.
- Python is required unless a user uses a locally installed Python runtime with the zipapp.
