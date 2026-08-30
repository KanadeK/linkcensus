# Troubleshooting

## `Output already exists`

LinkCensus protects existing reports. Choose a new output path or confirm the exact target and add `--force`.

## `Invalid JSON`

The input is not a valid Chrome bookmark export. Re-export it, test the smallest copy with `inspect`, and keep the original unchanged.

## Network errors

Run the same inputs with `inspect` first. If the offline report is valid, retry `audit` with a smaller collection and a bounded timeout. A timeout, DNS failure, refusal, and HTTP status are different report findings; none should be “fixed” by deleting the URL automatically.

## Verification failures

Run the narrowest command first:

```powershell
python -m unittest tests.test_audit -v
python scripts/check.py
```

Preserve the first traceback and repair the implementation or fixture. Never remove a failing test or lower a boundary merely to make the release check green.
