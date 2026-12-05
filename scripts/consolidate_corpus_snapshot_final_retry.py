"""Create a dated corpus snapshot from a baseline and explicit measured campaigns.

Does not execute samples or run a native provider. Historical JSON remains
unchanged. Receipt counts describe a run; image counts describe the complete
index after resume, so skipped verified rows are not lost.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from run_rea_final_code_retry_reviewed import classify_export_result

def read(path):
    return json.loads(Path(path).read_bytes())

def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def from_measurement(receipt, path):
    m = read(path)
    c = m["integrity"]
    selection = m.get("latest_run", {}).get("selection", {})
    unfiltered = all(selection.get(k) is None for k in ("name", "namespace", "address_start", "address_end"))
    entries = Counter()
    for section in m.get("pe_sections") or []:
        if not section["executable_flag"]:
            entries.update(section["function_entry_status_counts"])
    return {
        "id": receipt["id"], "target_path": m["target_path"],
        "target_sha256": m["target_sha256_observed"], "target_bytes": m["target_bytes"],
        "container_links": [], "provider": c["provider"],
        "analysis_profile_digest": c["analysis_profile_digest"],
        "index_path": m["index_path"], "index_sha256": c["index_sha256"],
        "measurement_path": str(path), "measurement_sha256": sha(path),
        "observed_at_utc": m["observed_at_utc"], "index_rows": c["index_rows"],
        "selected_in_latest_run": c["selected_in_latest_run"],
        "status_counts": c["status_counts"],
        "verified_written_files": c["verified_written_files"],
        "all_unfiltered_provider_inventory_rows_accounted_for":
            unfiltered and c["index_rows"] == c["distinct_indexed_addresses"] == c["selected_in_latest_run"],
        "index_matches_measurement_now": True,
        "non_executable_PE_section_entry_status_counts": dict(entries),
        "written_files_with_text_markers": m["written_files_with_text_markers"],
        "issues": m.get("issues", []) + c.get("issues", []),
        "semantic_coverage": "unknown", "hardware_coverage": "not-measured"
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--campaign", type=Path, action="append", default=[])
    parser.add_argument("--native-inventory", type=Path)
    parser.add_argument("--derived-manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Use a new snapshot path; do not overwrite history")
    baseline = read(args.baseline)
    images = {x["target_sha256"]: x for x in baseline["images"]}
    if len(images) != len(baseline["images"]):
        raise SystemExit("Baseline duplicate target identity needs explicit review")
    reviewed = {x["id"]: x for x in baseline.get("reviewed_job_receipts", [])}
    pending = {x["id"]: x for x in baseline.get("pending_job_receipts", [])}
    skipped = []
    campaign_sources = []
    for campaign in args.campaign:
        campaign_sources.append(str(campaign))
        for path in sorted(campaign.glob("*.receipt.json")):
            r = read(path)
            identifier = r["id"]
            if "exit_code" not in r:
                if r["state"] == "started":
                    pending[identifier] = {"id": identifier, "state": r["state"], "receipt_path": str(path)}
                else:
                    skipped.append({"id": identifier, "state": r["state"], "reason": r.get("reason"),
                                    "receipt_path": str(path), "receipt_sha256": sha(path)})
                    pending.pop(identifier, None)
                continue
            evidence = read(r["stdout_path"]) if r.get("stdout_path") and Path(r["stdout_path"]).stat().st_size else None
            mp = Path(r["measurement_path"]) if r.get("measurement_path") else None
            measurement = read(mp) if mp and mp.exists() else None
            state, issues = classify_export_result(r, evidence, measurement)
            if mp and mp.exists() and sha(mp) != r.get("measurement_sha256"):
                state = "integrity_failed"
                issues.append("measurement-file-digest-changed")
            reviewed[identifier] = {"id": identifier, "receipt_path": str(path),
                                   "receipt_sha256": sha(path), "recorded_state": r["state"],
                                   "reviewed_state": state, "review_issues": issues,
                                   "evidence_id": r.get("evidence_id"), "run_counts": r.get("counts"),
                                   "exit_code": r.get("exit_code"), "elapsed_seconds": r.get("elapsed_seconds")}
            pending.pop(identifier, None)
            if state in ("completed", "completed_with_function_failures", "partial_export"):
                image = from_measurement(r, mp)
                if "--retry-failed" in r.get("command", []):
                    image["prior_export_preservation"] = r["preservation"]
                    if r.get("function_timeout_seconds", 0) > 60:
                        image["retry_eligibility_validation"] = r["eligibility_validation"]
                old = images.get(image["target_sha256"])
                if old and old["analysis_profile_digest"] != image["analysis_profile_digest"]:
                    raise SystemExit("Changed analysis profile requires explicit selection: " + identifier)
                images[image["target_sha256"]] = image
    native = read(args.native_inventory)["images"] if args.native_inventory else []
    derived = read(args.derived_manifest)["artifacts"] if args.derived_manifest else []
    for image in images.values():
        ip = Path(image["index_path"])
        if not ip.exists() or sha(ip) != image["index_sha256"]:
            raise SystemExit("Index changed after measurement: " + image["id"])
        idx = read(ip)
        actual = dict(Counter(x["status"] for x in idx["functions"]))
        if (actual != image["status_counts"] or
                len(idx["functions"]) != image["index_rows"] or
                idx["target_sha256"] != image["target_sha256"] or
                idx["analysis_profile_digest"] != image["analysis_profile_digest"] or
                image["verified_written_files"] != actual.get("written", 0)):
            raise SystemExit("Index or measurement identity/count mismatch: " + image["id"])
        if sha(image["target_path"]) != image["target_sha256"]:
            raise SystemExit("Target bytes changed: " + image["id"])
        image["index_matches_measurement_now"] = True
        links = image["container_links"]
        for n in native:
            if n["target_sha256"] == image["target_sha256"] and n["matches_archive_member"]:
                link = {"artifact_id": n["distribution_id"],
                        "sha256": n["distribution_sha256"],
                        "relationship": "reverified-archive-member-bytes",
                        "entry": n["archive_member"], "inventory_path": str(args.native_inventory),
                        "inventory_sha256": sha(args.native_inventory)}
                if link not in links:
                    links.append(link)
        for d in derived:
            if d["target"]["sha256"] == image["target_sha256"]:
                link = {"relationship": d["derivation"], "source_path": d["source"]["path"],
                        "source_sha256": d["source"]["sha256"], "manifest_path": d["manifest"],
                        "manifest_sha256": sha(d["manifest"])}
                if link not in links:
                    links.append(link)
    ordered = sorted(images.values(), key=lambda x: x["id"])
    total = Counter()
    for image in ordered:
        total.update(image["status_counts"])
    result = {
        "schema_version": 2, "consolidated_at_utc": datetime.now(timezone.utc).isoformat(),
        "script_sha256": sha(__file__), "baseline_path": str(args.baseline),
        "baseline_sha256": sha(args.baseline), "campaign_sources": campaign_sources,
        "images": ordered, "reviewed_job_receipts": sorted(reviewed.values(), key=lambda x: x["id"]),
        "pending_job_receipts": sorted(pending.values(), key=lambda x: x["id"]),
        "skipped_job_receipts": skipped,
        "totals_across_images": {"image_exports": len(ordered),
                                "distinct_target_sha256": len(images),
                                "status_counts": dict(total),
                                "verified_written_files": sum(x["verified_written_files"] for x in ordered),
                                "images_with_integrity_issues": sum(bool(x["issues"]) for x in ordered)},
        "limitations": [
            "Counts sum separately analyzed versions and ABIs; they are not unique application function counts.",
            "Provider inventory exhaustion does not establish discovery of every instruction or function.",
            "Pseudocode can include framework code, import thunks and faulty decompilation; behavior remains unvalidated.",
            "This snapshot rehashes target and index bytes; individual pseudocode hashes were verified at each referenced measurement time.",
            "No target execution, ESC transmission, hardware validation, or firmware flashing was performed."
        ]
    }
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"output": str(args.output), "totals": result["totals_across_images"],
                      "pending": result["pending_job_receipts"], "skipped": skipped}))

if __name__ == "__main__":
    main()
