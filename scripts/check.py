from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from build_zipapp import build


ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], *, cwd: Path = ROOT) -> str:
    completed = subprocess.run(command, cwd=cwd, check=True, text=True, capture_output=True)
    return completed.stdout


def main() -> int:
    print("LINKCENSUS_CHECK=START")
    test_output = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
    print(test_output, end="")
    with tempfile.TemporaryDirectory(prefix="linkcensus-check-") as directory:
        work = Path(directory)
        artifact = build(work / "linkcensus-0.1.0.pyz")
        version = run([sys.executable, str(artifact), "--version"]).strip()
        if version != "linkcensus 0.1.0":
            raise RuntimeError(f"unexpected zipapp version: {version}")
        report_path = work / "demo.json"
        run([
            sys.executable,
            str(artifact),
            "inspect",
            str(ROOT / "examples" / "demo.txt"),
            "--format",
            "json",
            "--out",
            str(report_path),
        ])
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if report["summary"] != {
            "total": 5,
            "valid": 4,
            "invalid": 1,
            "duplicate_groups": 1,
            "duplicate_entries": 2,
            "tracking_entries": 1,
        }:
            raise RuntimeError(f"unexpected demo summary: {report['summary']}")
    print("LINKCENSUS_CHECK=PASS")
    return 0


raise SystemExit(main())
