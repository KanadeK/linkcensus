# LinkCensus v0.1.0

LinkCensus is a local-first URL collection census. It reads plain-text URL lists, Netscape HTML bookmarks, and Chrome JSON bookmarks, then reports conservative URL normalization, duplicate groups, malformed entries, and optional bounded HTTP health checks.

## Included

- `linkcensus-0.1.0.pyz`: deterministic source zipapp.
- `linkcensus-0.1.0-py3-none-any.whl`: installable wheel.
- `SHA256SUMS`: release asset checksums.

## Verification

```powershell
python scripts/check.py
python linkcensus-0.1.0.pyz inspect examples/demo.txt --format json
```

`inspect` is offline. `audit` is an explicit network operation and never writes back to source bookmark files.
