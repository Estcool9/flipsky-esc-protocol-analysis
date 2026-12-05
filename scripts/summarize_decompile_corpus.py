"""Summarize previously measured native exports without re-reading their bodies.

Input is a consolidation manifest with one image per target/provider/profile.
Rates concern that observed provider inventory, not every function in a binary
or every module/architecture in a distribution.  Source measurement timestamps
remain authoritative; this script does not freshly verify remote export files.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re


_SHA = re.compile(r"[0-9a-f]{64}\Z")


def _count(value):
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _rate(numerator, denominator, reasons):
    return {"numerator": numerator, "denominator": denominator,
            "percent": round(100 * numerator / denominator, 6)
            if denominator and not reasons else None,
            "unavailable_reasons": reasons or (["empty-denominator"] if not denominator else [])}


def summarize(manifest: dict) -> dict:
    result = {
        "schema_version": 1,
        "metric": "measured-export-files-over-listed-provider-native-inventories",
        "observation_consolidated_at_utc": manifest.get("consolidated_at_utc") if isinstance(manifest, dict) else None,
        "fresh_body_verification": False,
        "images": [],
        "totals": {},
        "issues": [],
        "whole_project_percent": None,
        "semantic_coverage": "unknown",
        "hardware_coverage": "not-measured",
        "limitations": [
            "Input measurement hashes and counts are checked for consistency, not independently re-observed from remote bytes.",
            "Denominators exclude declared external functions; thunks and every other provider-discovered native row remain included.",
            "Distinct versions, wrappers and extracted native images are counted separately; their functions may overlap.",
            "Inventory exhaustion does not establish complete code discovery, source reconstruction or semantic correctness.",
            "Warning-marker counts overlap and do not measure the fraction of correct or usable pseudocode.",
        ],
    }
    if not isinstance(manifest, dict) or manifest.get("schema_version") not in (1, 2) or not isinstance(manifest.get("images"), list):
        result["issues"].append("invalid-corpus-manifest")
        return result
    result["source_schema_version"] = manifest["schema_version"]
    seen = set()
    totals = Counter()
    for row_number, item in enumerate(manifest["images"]):
        if not isinstance(item, dict):
            result["issues"].append("invalid-image-row:" + str(row_number))
            continue
        issues = []
        provider = item.get("provider")
        identity = json.dumps([item.get("target_sha256"), provider, item.get("analysis_profile_digest")], sort_keys=True)
        if identity in seen:
            issues.append("duplicate-target-provider-profile")
        seen.add(identity)
        for field in ("target_sha256", "analysis_profile_digest", "index_sha256", "measurement_sha256"):
            value = item.get(field)
            if not isinstance(value, str) or not _SHA.fullmatch(value):
                issues.append("invalid-" + field)
        if (not isinstance(provider, dict) or not all(isinstance(provider.get(key), str) and provider[key].strip()
                                                     for key in ("id", "name", "version"))):
            issues.append("invalid-provider")
        if not isinstance(item.get("observed_at_utc"), str) or not item["observed_at_utc"]:
            issues.append("missing-observation-time")
        for field in ("all_unfiltered_provider_inventory_rows_accounted_for", "index_matches_measurement_now"):
            if item.get(field) is not True:
                issues.append(field + "-not-proven")
        if item.get("issues") != []:
            issues.append("source-measurement-issues")
        statuses = item.get("status_counts")
        if not isinstance(statuses, dict) or not all(isinstance(key, str) and _count(value) for key, value in statuses.items()):
            issues.append("invalid-status-counts")
            statuses = {}
        # A newly introduced provider status is not silently treated as success.
        if set(statuses) - {"written", "external", "failed", "unavailable"}:
            issues.append("unrecognized-status")
        rows = item.get("index_rows")
        verified = item.get("verified_written_files")
        if not _count(rows) or sum(statuses.values()) != rows:
            issues.append("index-status-count-mismatch")
        if not _count(verified) or verified != statuses.get("written", 0):
            issues.append("verified-written-count-mismatch")
        external = statuses.get("external", 0)
        native = rows - external if _count(rows) and rows >= external else 0
        count = verified if _count(verified) else 0
        result["images"].append({
            "id": item.get("id"),
            "target_sha256": item.get("target_sha256"),
            "provider": provider,
            "analysis_profile_digest": item.get("analysis_profile_digest"),
            "index_sha256": item.get("index_sha256"),
            "measurement_sha256": item.get("measurement_sha256"),
            "observed_at_utc": item.get("observed_at_utc"),
            "index_rows": rows,
            "status_counts": statuses,
            "export_inventory_fraction": _rate(count, native, issues),
            "written_files_with_text_markers": item.get("written_files_with_text_markers", {}),
            "semantic_coverage": "unknown",
            "issues": issues,
        })
        if issues:
            result["issues"].append("image-integrity-or-scope-error:" + str(item.get("id", row_number)))
        totals["verified_written_files"] += count
        totals["native_inventory_rows"] += native
        totals["external_inventory_rows"] += external
        totals["failed_rows"] += statuses.get("failed", 0)
        totals["unavailable_rows"] += statuses.get("unavailable", 0)
    result["totals"] = dict(totals)
    result["totals"].update(
        image_count=len(result["images"]),
        distinct_target_provider_profiles=len(seen),
        export_inventory_fraction=_rate(totals["verified_written_files"], totals["native_inventory_rows"],
                                        ["one-or-more-images-unverified"] if result["issues"] else []),
    )
    # Do not silently hide unknown/unmeasured jobs inside a global percentage.
    reviewed = manifest.get("reviewed_job_receipts", [])
    pending = manifest.get("pending_job_receipts", [])
    skipped = manifest.get("skipped_job_receipts", [])
    if not isinstance(reviewed, list) or not isinstance(pending, list) or not isinstance(skipped, list):
        result["issues"].append("invalid-job-receipts")
        reviewed, pending, skipped = [], [], []
    result["jobs_without_successful_export_observation"] = [
        {"id": row.get("id"), "state": row.get("reviewed_state"), "receipt_sha256": row.get("receipt_sha256")}
        for row in reviewed if isinstance(row, dict) and row.get("reviewed_state") in {"provider_error", "command_failed"}
    ]
    result["pending_job_receipts"] = [
        {"id": row.get("id"), "state": row.get("state")} for row in pending if isinstance(row, dict)
    ]
    result["skipped_job_receipts"] = [dict(row) for row in skipped if isinstance(row, dict)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        raw = args.manifest.read_bytes()
        result = summarize(json.loads(raw))
    except (OSError, ValueError, UnicodeError) as exc:
        parser.exit(2, "Cannot read corpus manifest: " + str(exc) + "\n")
    result["source_manifest_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(1 if result["issues"] else 0)


if __name__ == "__main__":
    main()
