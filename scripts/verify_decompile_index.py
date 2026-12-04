"""Verify REA pseudocode export integrity without publishing proprietary bodies.

Counts describe this index and its distinct output files, not semantic coverage.
The selection of the latest run is not necessarily the complete target inventory.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


_SHA256 = re.compile(r"[0-9a-fA-F]{64}\Z")
_ADDRESS = re.compile(r"(?:(?P<space>[^:]+):)?0[xX](?P<value>[0-9a-fA-F]+)\Z")


def _address_key(address: str) -> str:
    """Normalize hex notation while retaining REA address-space qualifiers."""
    match = _ADDRESS.fullmatch(address)
    if match is None:
        return address
    prefix = (match["space"] + ":") if match["space"] else ""
    return prefix + hex(int(match["value"], 16))


def verify(index: Path) -> dict:
    result = {
        "target_sha256": None,
        "analysis_profile_digest": None,
        "index_sha256": None,
        "provider": None,
        "selected_in_latest_run": None,
        "index_rows": 0,
        "distinct_indexed_addresses": 0,
        "status_counts": {},
        "verified_written_files": 0,
        "verified_written_addresses": 0,
        "issues": [],
        "semantic_coverage": "unknown",
        "hardware_coverage": "not-measured",
    }
    issues = result["issues"]
    try:
        index = Path(index).resolve()
        raw = index.read_bytes()
    except (OSError, RuntimeError, ValueError):
        issues.append({"issue": "index-read-error"})
        return result
    root = index.parent
    result["index_sha256"] = hashlib.sha256(raw).hexdigest()
    try:
        report = json.loads(raw)
    except (ValueError, UnicodeError):
        issues.append({"issue": "invalid-json"})
        return result
    if not isinstance(report, dict):
        issues.append({"issue": "invalid-index-schema"})
        return result
    for key in ("target_sha256", "analysis_profile_digest", "provider"):
        result[key] = report.get(key)
    latest = report.get("latest_run", {})
    if not isinstance(latest, dict):
        issues.append({"issue": "invalid-latest-run"})
    else:
        selected = latest.get("selected")
        if selected is not None and (isinstance(selected, bool) or
                                     not isinstance(selected, int) or selected < 0):
            issues.append({"issue": "invalid-selected-count"})
        else:
            result["selected_in_latest_run"] = selected
    functions = report.get("functions")
    if not isinstance(functions, list):
        issues.append({"issue": "invalid-functions-list"})
        return result
    result["index_rows"] = len(functions)
    statuses = Counter()
    seen = set()
    good_addresses = set()
    good_files = set()
    file_addresses = {}
    for number, row in enumerate(functions):
        if not isinstance(row, dict):
            issues.append({"row": number, "issue": "invalid-function-row"})
            continue
        address, status = row.get("address"), row.get("status")
        if not isinstance(status, str) or not status:
            issues.append({"row": number, "issue": "invalid-status"})
            continue
        statuses[status] += 1
        if not isinstance(address, str) or not address:
            issues.append({"row": number, "issue": "invalid-address"})
            continue
        key = _address_key(address)
        if key in seen:
            issues.append({"address": address, "issue": "duplicate-address"})
        seen.add(key)
        if status != "written":
            continue
        rel, expected = row.get("relative_path"), row.get("sha256")
        if not isinstance(rel, str) or not rel or not isinstance(expected, str):
            issues.append({"address": address, "issue": "missing-file-metadata"})
            continue
        if _SHA256.fullmatch(expected) is None:
            issues.append({"address": address, "issue": "invalid-sha256"})
            continue
        try:
            path = (root / rel).resolve()
            if Path(rel).is_absolute() or not path.is_relative_to(root):
                issues.append({"address": address, "issue": "path-outside-export"})
                continue
            if not path.is_file():
                issues.append({"address": address, "issue": "missing-file"})
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
        except (OSError, RuntimeError, ValueError):
            issues.append({"address": address, "issue": "file-read-error"})
            continue
        previous = file_addresses.setdefault(path, key)
        if previous != key:
            issues.append({"address": address, "issue": "output-file-reused"})
        if actual != expected.lower():
            issues.append({"address": address, "issue": "hash-mismatch"})
            continue
        good_files.add(path)
        good_addresses.add(key)
    result.update(
        distinct_indexed_addresses=len(seen),
        status_counts=dict(sorted(statuses.items())),
        verified_written_files=len(good_files),
        verified_written_addresses=len(good_addresses),
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    result = verify(parser.parse_args().index)
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["issues"] else 0)


if __name__ == "__main__":
    main()
