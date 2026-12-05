"""Prepare immutable references and separate copies for application deadline retries.

Static file preparation only. Neither REA nor any target executable is invoked.
The source export, index, journal and measurement remain at their historical paths.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def write(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--universe", type=Path, required=True)
    parser.add_argument("--preparation", type=Path, required=True)
    parser.add_argument("--export-parent", type=Path, required=True)
    parser.add_argument("--suffix", default="code-deadline-retry-20261205")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--eligibility", type=Path, required=True)
    args = parser.parse_args()
    if not args.suffix or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789_-" for c in args.suffix):
        raise SystemExit("Unsafe output suffix")
    if args.preparation.exists():
        raise SystemExit("Use a new preparation directory")
    s = read(args.snapshot)
    u = read(args.universe)
    images = {x["target_sha256"]: x for x in s["images"]}
    if len(images) != len(s["images"]):
        raise SystemExit("Duplicate image identity")
    if len(u["images"]) != 20 or len({x["target_sha256"] for x in u["images"]}) != 20:
        raise SystemExit("Expected the explicit twenty-image application cohort")
    if not all(x["target_sha256"] in images for x in u["images"]):
        raise SystemExit("Complete the initial application exports before preparing retries")
    eligibility = read(args.eligibility)
    if eligibility.get("snapshot_sha256") != sha(args.snapshot):
        raise SystemExit("Eligibility evidence belongs to another snapshot")
    approved = eligibility.get("targets", [])
    chosen = {e["id"]: e for e in approved}
    if not (1 <= len(chosen) == len(approved) <= 6):
        raise SystemExit("The final wave requires one to six distinct eligible images")
    if any(e.get("eligible") is not True or not e.get("code_evidence") for e in approved):
        raise SystemExit("Every final target requires affirmative code evidence")
    checked = []
    receipts = {r["id"]: r for r in s.get("reviewed_job_receipts", [])}
    for application in u["images"]:
        if application["id"] not in chosen:
            continue
        approval = chosen[application["id"]]
        image = images[application["target_sha256"]]
        if not image["all_unfiltered_provider_inventory_rows_accounted_for"] or image["issues"]:
            raise SystemExit("Incomplete or invalid baseline inventory: " + image["id"])
        index = Path(image["index_path"])
        if sha(index) != image["index_sha256"]:
            raise SystemExit("Source index changed: " + image["id"])
        data = read(index)
        failures = [r for r in data["functions"] if r["status"] == "failed"]
        if not failures:
            raise SystemExit("Selected image has no remaining failure")
        if (approval.get("target_sha256") != image["target_sha256"] or
                approval.get("index_sha256") != image["index_sha256"] or
                approval.get("analysis_profile_digest") != image["analysis_profile_digest"] or
                set(approval.get("failed_addresses", [])) != {r["address"] for r in failures} or
                {r["address"] for r in approval["code_evidence"]} != {r["address"] for r in failures}):
            raise SystemExit("Eligibility identity or exact failed-address set differs")
        if any(r.get("failure", {}).get("code") != "deadline" for r in failures):
            raise SystemExit("Non-deadline failure requires separate review: " + image["id"])
        if sha(image["target_path"]) != image["target_sha256"]:
            raise SystemExit("Target changed: " + image["id"])
        export = index.parent
        for path in export.rglob("*"):
            if path.is_symlink():
                raise SystemExit("Symlink in export needs explicit review: " + str(path))
        written = [r for r in data["functions"] if r["status"] == "written"]
        for row in written:
            relative = Path(row["relative_path"])
            if relative.is_absolute() or ".." in relative.parts or sha(export / relative) != row["sha256"]:
                raise SystemExit("Unsafe or changed pseudocode file: " + str(relative))
        measurement = Path(image["measurement_path"])
        if sha(measurement) != image["measurement_sha256"]:
            raise SystemExit("Source measurement changed: " + image["id"])
        journal = export / "decompile-journal.jsonl"
        if not journal.is_file():
            raise SystemExit("Missing source journal: " + image["id"])
        new_export = args.export_parent / (application["id"] + "-" + args.suffix)
        if new_export.exists() or new_export == export:
            raise SystemExit("New retry output must not already exist")
        reference = {
            "source_export_path": str(export),
            "source_index_path": str(index), "source_index_sha256": sha(index),
            "source_journal_path": str(journal), "source_journal_sha256": sha(journal),
            "source_measurement_path": str(measurement), "source_measurement_sha256": sha(measurement),
            "analysis_profile_digest": data["analysis_profile_digest"],
            "previous_written_files": len(written),
            "previous_failed_files": len(failures),
            "failed_functions": [{"address": r["address"], "name": r["name"], "failure": r["failure"]} for r in failures],
        }
        old_receipt = receipts.get(image["id"])
        if old_receipt and old_receipt.get("receipt_path"):
            receipt = Path(old_receipt["receipt_path"])
            if sha(receipt) != old_receipt["receipt_sha256"]:
                raise SystemExit("Source receipt changed: " + image["id"])
            reference.update(source_receipt_path=str(receipt), source_receipt_sha256=sha(receipt))
        checked.append({"id": application["id"], "target": image["target_path"],
                        "sha256": image["target_sha256"], "output": str(new_export),
                        "startup_timeout_ms": 300000, "retry_failed": "independent_fresh",
                        "seed_reference": reference,
                        "eligibility_path": str(args.eligibility),
                        "eligibility_sha256": sha(args.eligibility),
                        "eligibility_snapshot_sha256": sha(args.snapshot)})
    if len(checked) != len(chosen):
        raise SystemExit("An approved image is absent from the application cohort")
    summary = {"eligibility_path": str(args.eligibility), "eligibility_sha256": sha(args.eligibility),
               "maximum_retry_images": 6, "schema_version": 1, "prepared_at_utc": datetime.now(timezone.utc).isoformat(),
               "script_sha256": sha(__file__), "snapshot_path": str(args.snapshot),
               "snapshot_sha256": sha(args.snapshot), "universe_path": str(args.universe),
               "universe_sha256": sha(args.universe), "application_images": 20,
               "retry_images": len(checked),
               "deadline_failures": sum(x["seed_reference"]["previous_failed_files"] for x in checked),
               "already_written_files_to_preserve": sum(x["seed_reference"]["previous_written_files"] for x in checked),
               "dry_run": args.dry_run, "target_execution": False,
               "limitations": ["Only recorded application deadline failures are queued.",
                               "The original exports and historical measurements are never modified.",
                               "Successful decompilation is not proof of semantic correctness."]}
    if args.dry_run:
        print(json.dumps(summary))
        return
    args.preparation.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(args.eligibility, args.preparation / "eligibility.json")
    shutil.copyfile(args.snapshot, args.preparation / "source-snapshot.json")
    shutil.copyfile(args.universe, args.preparation / "application-universe.json")
    for job in checked:
        ref = job["seed_reference"]
        archive = args.preparation / job["id"]
        archive.mkdir()
        for name in ("index", "journal", "measurement", "receipt"):
            key = "source_" + name + "_path"
            if key not in ref:
                continue
            copied = archive / (name + (".jsonl" if name == "journal" else ".json"))
            shutil.copyfile(ref[key], copied)
            if sha(copied) != ref["source_" + name + "_sha256"]:
                raise SystemExit("Reference copy checksum failure")
            ref["reference_" + name + "_path"] = str(copied)
        shutil.copytree(ref["source_export_path"], job["output"])
        seed = Path(job["output"])
        if sha(seed / "decompile-index.json") != ref["source_index_sha256"] or sha(seed / "decompile-journal.jsonl") != ref["source_journal_sha256"]:
            raise SystemExit("Seed metadata checksum failure")
        for row in read(ref["source_index_path"])["functions"]:
            if row["status"] == "written" and sha(seed / row["relative_path"]) != row["sha256"]:
                raise SystemExit("Seed pseudocode checksum failure")
        write(archive / "provenance.json", ref)
    queue = args.preparation / "retry-queue.json"
    write(queue, checked)
    summary.update(queue_path=str(queue), queue_sha256=sha(queue), jobs=checked)
    write(args.preparation / "preparation-manifest.json", summary)
    print(json.dumps({k: v for k, v in summary.items() if k != "jobs"}))


if __name__ == "__main__":
    main()
