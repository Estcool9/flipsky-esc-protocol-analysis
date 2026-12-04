"""Verify REA pseudocode export integrity without publishing proprietary bodies."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def verify(index: Path) -> dict:
    root = index.resolve().parent
    raw = index.read_bytes()
    report = json.loads(raw)
    functions = report["functions"]
    statuses = Counter()
    seen = set()
    good = 0
    issues = []
    for row in functions:
        address = row["address"]
        if address in seen:
            issues.append({"address": address, "issue": "duplicate-address"})
        seen.add(address)
        statuses[row["status"]] += 1
        if row["status"] != "written":
            continue
        rel = row.get("relative_path")
        expected = row.get("sha256")
        if not isinstance(rel, str) or not rel or not isinstance(expected, str):
            issues.append({"address": address, "issue": "missing-file-metadata"})
            continue
        path = (root / rel).resolve()
        if Path(rel).is_absolute() or not path.is_relative_to(root):
            issues.append({"address": address, "issue": "path-outside-export"})
            continue
        if not path.is_file():
            issues.append({"address": address, "issue": "missing-file"})
            continue
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            issues.append({"address": address, "issue": "hash-mismatch"})
            continue
        good += 1
    selected = report.get("latest_run", {}).get("selected")
    return {
        "target_sha256": report.get("target_sha256"),
        "analysis_profile_digest": report.get("analysis_profile_digest"),
        "index_sha256": hashlib.sha256(raw).hexdigest(),
        "provider": report.get("provider"),
        "selected_in_latest_run": selected,
        "distinct_indexed_addresses": len(seen),
        "status_counts": dict(sorted(statuses.items())),
        "verified_written_files": good,
        "issues": issues,
        "semantic_coverage": "unknown",
        "hardware_coverage": "not-measured",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    result = verify(parser.parse_args().index)
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["issues"] else 0)


if __name__ == "__main__":
    main()
