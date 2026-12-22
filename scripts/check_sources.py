"""Non-destructive source intake check. Does not certify data quality."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from retailiq.source_contract import SOURCE_FILES


def inspect_sources(directory: Path) -> dict:
    files = []
    for filename, expected in SOURCE_FILES.items():
        path = directory / filename
        result = {"file": filename}
        try:
            with path.open(encoding="utf-8-sig", newline="") as stream:
                headers = next(csv.reader(stream), [])
            missing = sorted(set(expected) - set(headers))
            duplicate_headers = sorted({h for h in headers if headers.count(h) > 1})
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            result.update(status="invalid_header" if missing or duplicate_headers else "ok",
                          missing_columns=missing, duplicate_headers=duplicate_headers,
                          bytes=path.stat().st_size, sha256=digest.hexdigest())
        except FileNotFoundError:
            result["status"] = "missing"
        except (OSError, UnicodeError, csv.Error) as error:
            result.update(status="unreadable", error=str(error))
        files.append(result)
    return {"source_dir": str(directory), "ready": all(f["status"] == "ok" for f in files), "files": files}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = inspect_sources(args.raw_dir)
    report = json.dumps(result, indent=2)
    print(report)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report + "\n", encoding="utf-8")
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
