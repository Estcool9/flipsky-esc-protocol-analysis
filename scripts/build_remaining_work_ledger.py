"""Build a compact, hash-linked ledger from closed campaigns and a final snapshot.

Reads indexes and receipts only. Does not execute a target, invoke a provider,
alter exports, or repeat the independent pseudocode-file integrity audit.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from run_rea_final_code_retry_reviewed import classify_export_result


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def failure_category(failure):
    code = failure.get("code", "unknown")
    message = failure.get("message", "").lower()
    if code == "deadline":
        return "deadline"
    if "bad instruction count" in message:
        return "bad_instruction_count"
    if "input varnodes" in message:
        return "input_varnodes"
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--campaign", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Use a new ledger path")
    snapshot = read(args.snapshot)
    universe = read(args.universe)
    apps = {x["target_sha256"]: x for x in universe["images"]}
    wrappers = {x["distribution_sha256"] for x in universe["images"] if x["id"].startswith("windows-")}
    images = {x["target_sha256"]: x for x in snapshot["images"]}
    if len(apps) != 20 or len(wrappers) != 9 or len(images) != len(snapshot["images"]):
        raise SystemExit("Unexpected or duplicated cohort identity")
    if not set(apps).issubset(images) or set(images) != set(apps) | wrappers:
        raise SystemExit("Snapshot does not account for the exact application and wrapper cohorts")

    campaign_reports = []
    latest_attempt = {}
    previous_start = None
    for campaign in args.campaign:
        summary_path = campaign / "campaign-summary.json"
        summary = read(summary_path)
        if summary["state"] != "queue_accounted_for" or not summary.get("finished_at_utc"):
            raise SystemExit("Only closed campaigns can be recorded")
        started = datetime.fromisoformat(summary["started_at_utc"])
        if previous_start is not None and started < previous_start:
            raise SystemExit("Supply campaigns chronologically")
        previous_start = started
        states = Counter()
        rows = []
        for recorded in summary["results"]:
            rp = campaign / (recorded["id"] + ".receipt.json")
            r = read(rp)
            if r != recorded:
                raise SystemExit("Receipt and campaign summary disagree")
            target_sha = r["expected_sha256"]
            if "exit_code" not in r:
                state = r["state"]
                issues = []
            else:
                evidence = read(r["stdout_path"]) if r.get("stdout_path") and Path(r["stdout_path"]).stat().st_size else None
                measurement = read(r["measurement_path"]) if r.get("measurement_path") else None
                if r.get("measurement_path") and sha(r["measurement_path"]) != r["measurement_sha256"]:
                    raise SystemExit("Campaign measurement changed")
                state, issues = classify_export_result(r, evidence, measurement)
            accepted = state in ("completed", "completed_with_function_failures", "partial_export")
            if state != r["state"]:
                raise SystemExit("Recorded state does not match independent classification")
            states[state] += 1
            p = r.get("preservation", {})
            row = {"id": r["id"], "target_sha256": target_sha,
                   "receipt_path": str(rp), "receipt_sha256": sha(rp),
                   "state": state, "review_issues": issues, "valid_export_result": accepted,
                   "canonical_source_in_final_snapshot": accepted and
                       images[target_sha]["index_path"] == str(Path(r["output"]) / "decompile-index.json"),
                   "function_timeout_seconds": r.get("function_timeout_seconds"),
                   "wall_timeout_seconds": r.get("wall_timeout_seconds"),
                   "exit_code": r.get("exit_code"), "error_code": r.get("error_code"),
                   "reason": r.get("reason"), "run_counts": r.get("counts"),
                   "elapsed_seconds": r.get("elapsed_seconds"),
                   "previous_written_files": p.get("previous_written_files"),
                   "previous_written_files_preserved": p.get("previous_written_files_preserved"),
                   "source_export_unchanged": p.get("source_export_unchanged"),
                   "preservation_issues": p.get("issues")}
            rows.append(row)
            latest_attempt[target_sha] = row
        campaign_reports.append({"path": str(campaign), "summary_sha256": sha(summary_path),
                                 "started_at_utc": summary["started_at_utc"],
                                 "finished_at_utc": summary["finished_at_utc"],
                                 "elapsed_seconds": (datetime.fromisoformat(summary["finished_at_utc"]) - started).total_seconds(),
                                 "max_workers": summary["max_workers"],
                                 "wall_budget_seconds": summary.get("wall_budget_seconds"),
                                 "state_counts": dict(states),
                                 "new_bodies_in_valid_export_results": sum(r["run_counts"]["written"] for r in rows if r["valid_export_result"]),
                                 "receipts": rows})

    app_counts = Counter()
    wrapper_counts = Counter()
    wrapper_categories = Counter()
    remaining = []
    wrapper_rows = []
    for target_sha, image in sorted(images.items(), key=lambda pair: pair[1]["id"]):
        if sha(image["index_path"]) != image["index_sha256"]:
            raise SystemExit("Canonical index changed")
        index = read(image["index_path"])
        counts = dict(Counter(r["status"] for r in index["functions"]))
        if counts != image["status_counts"] or index["target_sha256"] != target_sha or index["analysis_profile_digest"] != image["analysis_profile_digest"]:
            raise SystemExit("Canonical index identity or counts disagree")
        failures = [r for r in index["functions"] if r["status"] == "failed"]
        if target_sha in apps:
            app_counts.update(counts)
            for f in failures:
                remaining.append({"image_id": apps[target_sha]["id"], "target_sha256": target_sha,
                                  "index_path": image["index_path"], "index_sha256": image["index_sha256"],
                                  "analysis_profile_digest": image["analysis_profile_digest"],
                                  "address": f["address"], "provider_name": f["name"],
                                  "failure_code": f["failure"]["code"], "failure_message": f["failure"]["message"],
                                  "latest_attempt": latest_attempt.get(target_sha),
                                  "semantic_coverage": "unknown"})
        else:
            wrapper_counts.update(counts)
            categories = Counter(failure_category(f["failure"]) for f in failures)
            wrapper_categories.update(categories)
            wrapper_rows.append({"id": image["id"], "target_sha256": target_sha,
                                 "index_path": image["index_path"], "index_sha256": image["index_sha256"],
                                 "status_counts": counts, "failure_code_counts": dict(Counter(f["failure"]["code"] for f in failures)),
                                 "failure_category_counts": dict(categories),
                                 "campaign_action": "none; historical export retained"})
    if len(remaining) != app_counts["failed"] or sum(wrapper_categories.values()) != wrapper_counts["failed"]:
        raise SystemExit("Failure ledger does not conserve its denominators")
    result = {"schema_version": 1, "observed_at_utc": datetime.now(timezone.utc).isoformat(),
              "script_sha256": sha(__file__), "snapshot_path": str(args.snapshot), "snapshot_sha256": sha(args.snapshot),
              "universe_path": str(args.universe), "universe_sha256": sha(args.universe),
              "cohorts": {"application_images": 20, "wrapper_images": 9,
                          "application_status_counts": dict(app_counts), "wrapper_status_counts": dict(wrapper_counts),
                          "application_body_export_fraction": {"numerator": app_counts["written"],
                              "denominator": app_counts["written"] + app_counts["failed"],
                              "unit": "provider rows requiring a pseudocode result; not semantic coverage"}},
              "remaining_application_failures": remaining, "wrapper_failure_category_counts": dict(wrapper_categories),
              "wrapper_images": wrapper_rows, "campaigns": campaign_reports,
              "next_work": [
                  "Review ELF function boundaries with symbol-supported address mapping, section flags, load permissions and incoming control flow; keep suspicious rows until independently resolved.",
                  "Reconstruct frameRealtime widget/state and signal-slot models from the verified native exports and resources, then compare versions and VESC behavior with explicit fixtures.",
                  "Study wrapper runtime/protector code separately from the twenty application images; no wrapper retry was performed in this pass."],
              "limitations": [
                  "Provider names are not necessarily original symbols; Windows GUI naming can be an evidence-backed attribution.",
                  "Cancelled and unstarted attempts never create successful rows in the canonical snapshot.",
                  "Index hashes are rechecked here; pseudocode-file hashes belong to the referenced measurements and the separate final cache audit.",
                  "No failed row is removed, no semantic completeness percentage is inferred, and no target or hardware action is executed.",
                  "This closes the current bounded timeout escalations; remaining failures stay visible."]}
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(args.output), "sha256": sha(args.output), "cohorts": result["cohorts"],
                      "remaining_application_failures": len(remaining), "wrapper_failure_category_counts": dict(wrapper_categories)}))


if __name__ == "__main__":
    main()
