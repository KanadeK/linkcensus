# Contributing

## Development

Requires Python 3.11+ and Git. Runtime dependencies are intentionally empty.

```powershell
python -m unittest discover -s tests -v
python scripts/check.py
```

Behavior changes need a test first. Keep canonicalization rules conservative and document any new rule in `docs/SPEC.md`. Do not add browser automation, credentials, or automatic write-back without a design review.

## Pull requests

Describe the user-visible behavior, the failure path covered, and the exact verification commands. Keep commits focused and do not commit generated `dist/` artifacts unless a release task explicitly requires them.
