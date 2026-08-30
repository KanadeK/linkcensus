from __future__ import annotations

import argparse
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"


def build(output: Path) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    files = sorted((ROOT / "linkcensus").rglob("*.py"))
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        main = "from linkcensus.cli import main\nraise SystemExit(main())\n"
        _write(archive, "__main__.py", main.encode("utf-8"))
        for path in files:
            _write(archive, path.relative_to(ROOT).as_posix(), path.read_bytes())
    return output


def _write(archive: zipfile.ZipFile, name: str, content: bytes) -> None:
    info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build a deterministic LinkCensus zipapp")
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / f"linkcensus-{VERSION}.pyz")
    args = parser.parse_args()
    print(build(args.out))
