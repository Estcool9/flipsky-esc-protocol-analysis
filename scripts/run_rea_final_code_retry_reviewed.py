"""Bounded static-only REA export queue, with two worker slots and durable receipts.

Run as the unprivileged rea account on the analysis host. Targets are never
executed. Input hashes must match the supplied queue. Each REA process has an
independent wall-clock deadline, plus a native per-function deadline.
"""
from __future__ import annotations

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)


def existing_rea_cli():
    result = []
    for path in Path("/proc").iterdir():
        if not path.name.isdigit():
            continue
        try:
            args = (path / "cmdline").read_bytes().split(b"\0")
        except (FileNotFoundError, PermissionError, ProcessLookupError):
            continue
        if len(args) >= 3 and args[1:3] == [b"/usr/local/bin/rea", b"decompile-all"]:
            result.append(int(path.name))
    return result


def classify_export_result(receipt, evidence, measurement):
    """Require both a typed export result and independently verified outputs."""
    issues = []
    if receipt.get("function_timeout_seconds", 0) > 60:
        eligibility = receipt.get("eligibility_validation")
        if (not isinstance(eligibility, dict) or eligibility.get("issues") != [] or
                not eligibility.get("eligible_failure_addresses")):
            return "integrity_failed", ["missing-or-failed-code-eligibility-validation"]
    if "--retry-failed" in receipt.get("command", []):
        preservation = receipt.get("preservation")
        if (not isinstance(preservation, dict) or preservation.get("issues") != [] or
                preservation.get("previous_written_files_preserved") != preservation.get("previous_written_files") or
                preservation.get("source_export_unchanged") is not True):
            return "integrity_failed", ["missing-or-failed-preservation-validation"]
    if isinstance(evidence, dict) and (evidence.get("error") or evidence.get("code")):
        return "provider_error", ["provider-returned-error-envelope"]
    if receipt.get("exit_code") != 0:
        return "command_failed", ["nonzero-command-exit"]
    if not isinstance(evidence, dict):
        return "invalid_result", ["missing-or-invalid-evidence-json"]
    normalized = evidence.get("normalized_result")
    counts = normalized.get("counts") if isinstance(normalized, dict) else None
    keys = ("selected", "requested", "written", "failed", "external", "skipped", "remaining")
    if (not isinstance(counts, dict) or
            any(isinstance(counts.get(k), bool) or not isinstance(counts.get(k), int)
                or counts[k] < 0 for k in keys)):
        return "invalid_result", ["missing-or-invalid-export-counts"]
    if (counts["written"] + counts["failed"] + counts["external"] != counts["requested"] or
            counts["requested"] + counts["skipped"] + counts["remaining"] != counts["selected"]):
        return "invalid_result", ["contradictory-export-counts"]
    if normalized.get("target_sha256") != receipt.get("expected_sha256"):
        issues.append("export-target-hash-mismatch")
    integrity = measurement.get("integrity") if isinstance(measurement, dict) else None
    if receipt.get("measurement_exit_code") != 0 or not isinstance(integrity, dict):
        issues.append("missing-or-failed-independent-measurement")
    else:
        if measurement.get("issues") != [] or integrity.get("issues") != []:
            issues.append("independent-measurement-reported-issues")
        expected = receipt.get("expected_sha256")
        if measurement.get("target_sha256_observed") != expected or integrity.get("target_sha256") != expected:
            issues.append("measurement-target-hash-mismatch")
        statuses = integrity.get("status_counts")
        written = statuses.get("written", 0) if isinstance(statuses, dict) else None
        if not isinstance(written, int) or integrity.get("verified_written_files") != written:
            issues.append("written-files-not-all-verified")
        if integrity.get("selected_in_latest_run") != counts["selected"]:
            issues.append("selection-count-mismatch")
    if issues:
        return "integrity_failed", issues
    if counts["remaining"]:
        return "partial_export", []
    if counts["failed"]:
        return "completed_with_function_failures", []
    return "completed", []


def verify_seed(job):
    """Require the prepared clone and immutable reference metadata before REA."""
    reference = job.get("seed_reference")
    if not isinstance(reference, dict):
        raise ValueError("An auditable seed reference is required for a retry")
    output = Path(job["output"])
    if output.resolve() == Path(reference["source_export_path"]).resolve():
        raise ValueError("A retry must use a separate output directory")
    for kind in ("index", "journal", "measurement", "receipt"):
        key = "source_" + kind + "_path"
        if key in reference:
            expected = reference["source_" + kind + "_sha256"]
            if (digest(Path(reference[key])) != expected or
                    digest(Path(reference["reference_" + kind + "_path"])) != expected):
                raise ValueError("Historical reference metadata changed: " + kind)
    if (digest(output / "decompile-index.json") != reference["source_index_sha256"] or
            digest(output / "decompile-journal.jsonl") != reference["source_journal_sha256"]):
        raise ValueError("Prepared clone metadata changed before retry")


def verify_preservation(job):
    """Rehash every previously successful body at both old and new paths."""
    reference = job["seed_reference"]
    issues = []
    source_unchanged = True
    for kind in ("index", "journal", "measurement", "receipt"):
        key = "source_" + kind + "_path"
        if key in reference:
            expected = reference["source_" + kind + "_sha256"]
            if (digest(Path(reference[key])) != expected or
                    digest(Path(reference["reference_" + kind + "_path"])) != expected):
                issues.append("historical-metadata-changed:" + kind)
                source_unchanged = False
    old = json.loads(Path(reference["reference_index_path"]).read_bytes())
    new = json.loads((Path(job["output"]) / "decompile-index.json").read_bytes())
    for key in ("target_sha256", "analysis_profile_digest", "provider", "layout"):
        if new.get(key) != old.get(key):
            issues.append("index-identity-changed:" + key)
    new_rows = {r["address"]: r for r in new["functions"]}
    if len(new_rows) != len(new["functions"]):
        issues.append("duplicate-address-in-new-index")
    if set(new_rows) != {r["address"] for r in old["functions"]}:
        issues.append("provider-inventory-changed-during-retry")
    preserved = 0
    resolved = []
    for row in old["functions"]:
        successor = new_rows.get(row["address"], {})
        if row["status"] == "external" and successor.get("status") != "external":
            issues.append("previous-external-status-changed:" + row["address"])
        if row["status"] == "failed":
            if successor.get("status") not in ("written", "failed"):
                issues.append("failed-row-disappeared-or-reclassified:" + row["address"])
            elif successor["status"] == "written":
                resolved.append(row["address"])
        if row["status"] != "written":
            continue
        relative = row["relative_path"]
        if digest(Path(reference["source_export_path"]) / relative) != row["sha256"]:
            source_unchanged = False
            issues.append("historical-body-changed:" + row["address"])
        if (successor.get("status") != "written" or successor.get("sha256") != row["sha256"] or
                successor.get("relative_path") != relative or
                digest(Path(job["output"]) / relative) != row["sha256"]):
            issues.append("previous-body-not-preserved:" + row["address"])
        else:
            preserved += 1
    return {"reference_index_path": reference["reference_index_path"],
            "source_index_path": reference["source_index_path"],
            "source_index_sha256": reference["source_index_sha256"],
            "previous_written_files": reference["previous_written_files"],
            "previous_written_files_preserved": preserved,
            "previous_failed_files": reference["previous_failed_files"],
            "resolved_failure_addresses": resolved,
            "source_export_unchanged": source_unchanged, "issues": issues}


def verify_final_code_eligibility(job):
    path = Path(job["eligibility_path"])
    if digest(path) != job["eligibility_sha256"]:
        raise ValueError("Code eligibility evidence changed")
    document = json.loads(path.read_bytes())
    if document.get("snapshot_sha256") != job["eligibility_snapshot_sha256"]:
        raise ValueError("Code eligibility snapshot changed")
    candidates = [r for r in document.get("targets", []) if r["id"] == job["id"]]
    if len(candidates) != 1:
        raise ValueError("Missing or duplicated eligibility target")
    proof = candidates[0]
    reference = job["seed_reference"]
    previous = json.loads(Path(reference["source_index_path"]).read_bytes())
    failures = [r for r in previous["functions"] if r["status"] == "failed"]
    addresses = {r["address"] for r in failures}
    if (proof.get("eligible") is not True or not proof.get("code_evidence") or
            proof.get("target_sha256") != job["sha256"] or
            proof.get("index_sha256") != reference["source_index_sha256"] or
            proof.get("analysis_profile_digest") != previous["analysis_profile_digest"] or
            set(proof.get("failed_addresses", [])) != addresses or
            {r["address"] for r in proof["code_evidence"]} != addresses or
            any(r.get("failure", {}).get("code") != "deadline" for r in failures)):
        raise ValueError("Exact remaining failures are not all corroborated code targets")
    return {"eligibility_path": str(path), "eligibility_sha256": job["eligibility_sha256"],
            "snapshot_sha256": document["snapshot_sha256"],
            "eligible_failure_addresses": sorted(addresses), "issues": []}


def run_one(job, directory, seconds, function_seconds):
    started = time.monotonic()
    startup_ms = job.get("startup_timeout_ms", 300000)
    if isinstance(startup_ms, bool) or not isinstance(startup_ms, int) or not 1000 <= startup_ms <= 1800000:
        raise ValueError("Invalid bounded startup timeout")
    receipt = {"id": job["id"], "started_at_utc": now(), "target": job["target"],
               "expected_sha256": job["sha256"], "output": job["output"],
               "target_execution": False, "function_timeout_seconds": function_seconds,
               "wall_timeout_seconds": seconds, "startup_timeout_ms": startup_ms, "state": "started"}
    receipt_path = directory / (job["id"] + ".receipt.json")
    atomic_json(receipt_path, receipt)
    try:
        target = Path(job["target"])
        receipt["observed_sha256"] = digest(target)
        if receipt["observed_sha256"] != job["sha256"]:
            raise ValueError("Source SHA-256 mismatch; analysis not started")
        if job.get("retry_failed") is not None:
            verify_seed(job)
        if function_seconds > 60:
            receipt["eligibility_validation"] = verify_final_code_eligibility(job)
        output = Path(job["output"])
        index = output / "decompile-index.json"
        command = ["timeout", "--signal=TERM", "--kill-after=30", str(seconds),
                   "/usr/local/bin/rea", "decompile-all", str(target),
                   "--output", str(output), "--provider", "ghidra", "--limit", "32768", "--json"]
        if index.exists() or (output / "decompile-journal.jsonl").exists():
            command.append("--resume")
        retry_failed = job.get("retry_failed")
        if retry_failed is not None:
            if retry_failed != "independent_fresh":
                raise ValueError("Unsupported typed-failure retry mode")
            command.extend(["--retry-failed", retry_failed])
        receipt["command"] = command
        stdout_path = directory / (job["id"] + ".rea.json")
        stderr_path = directory / (job["id"] + ".stderr.log")
        receipt["stdout_path"] = str(stdout_path)
        receipt["stderr_path"] = str(stderr_path)
        atomic_json(receipt_path, receipt)
        environment = os.environ.copy()
        environment.update(JAVA_HOME="/opt/jdk-25", GHIDRA_INSTALL_DIR="/opt/ghidra_12.2_PUBLIC",
                           REA_GHIDRA_CHECKPOINT_DIR="/data/checkpoints",
                           REA_GHIDRA_STARTUP_TIMEOUT_MS=str(startup_ms),
                           REA_GHIDRA_DECOMPILE_TIMEOUT_SECONDS=str(function_seconds))
        with stdout_path.open("wb") as out, stderr_path.open("wb") as err:
            result = subprocess.run(command, env=environment, stdout=out, stderr=err, check=False)
        receipt["exit_code"] = result.returncode
        evidence = None
        measurement_result = None
        if stdout_path.stat().st_size:
            try:
                evidence = json.loads(stdout_path.read_bytes())
                if not isinstance(evidence, dict):
                    raise ValueError("Evidence JSON is not an object")
                receipt["evidence_id"] = evidence.get("evidence_id")
                normalized = evidence.get("normalized_result")
                receipt["counts"] = normalized.get("counts") if isinstance(normalized, dict) else None
                receipt["error_code"] = evidence.get("code")
            except (ValueError, UnicodeError) as exc:
                receipt["stdout_json_error"] = str(exc)
        if index.exists():
            measurement = directory / (job["id"] + ".measurement.json")
            with measurement.open("wb") as out:
                result = subprocess.run(["python3", "/data/analysis/reports/measure_decompile_export.py",
                                         str(index), str(target)], stdout=out, stderr=subprocess.PIPE,
                                        timeout=180, check=False)
            receipt["measurement_path"] = str(measurement)
            receipt["measurement_exit_code"] = result.returncode
            receipt["measurement_sha256"] = digest(measurement)
            try:
                measurement_result = json.loads(measurement.read_bytes())
            except (ValueError, UnicodeError) as exc:
                receipt["measurement_json_error"] = str(exc)
            if result.returncode:
                receipt["measurement_stderr"] = result.stderr.decode(errors="replace")[-2000:]
        if job.get("retry_failed") is not None:
            receipt["preservation"] = verify_preservation(job)
        receipt["state"], receipt["result_validation_issues"] = classify_export_result(
            receipt, evidence, measurement_result)
    except Exception as exc:
        receipt["state"] = "exception"
        receipt["error"] = type(exc).__name__ + ": " + str(exc)
    receipt["finished_at_utc"] = now()
    receipt["elapsed_seconds"] = round(time.monotonic() - started, 3)
    atomic_json(receipt_path, receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--seconds-per-target", type=int, default=1200)
    parser.add_argument("--function-seconds", type=int, default=15)
    parser.add_argument("--total-seconds", type=int, default=10800)
    args = parser.parse_args()
    if os.getuid() == 0:
        raise SystemExit("Run this script under the unprivileged rea account")
    if not (1 <= args.seconds_per_target <= 1800 and 1 <= args.function_seconds <= 60
            and 60 <= args.total_seconds <= 14400):
        raise SystemExit("Invalid bounded-resource setting")
    raw = args.queue.read_bytes()
    jobs = json.loads(raw)
    if not isinstance(jobs, list):
        raise SystemExit("Queue must be a JSON list")
    seen = set()
    for job in jobs:
        if (not re.fullmatch(r"[a-z0-9_-]+", job["id"]) or job["id"] in seen or
                not re.fullmatch(r"[0-9a-f]{64}", job["sha256"])):
            raise SystemExit("Invalid or duplicated job identity")
        seen.add(job["id"])
        if not Path(job["target"]).is_absolute() or not Path(job["output"]).is_absolute():
            raise SystemExit("Use absolute target and output paths")
    args.output.mkdir(parents=True, exist_ok=True)
    summary = {"schema_version": 1, "started_at_utc": now(), "state": "waiting_for_prior_workers",
               "queue_sha256": hashlib.sha256(raw).hexdigest(), "jobs": jobs, "results": [],
               "max_workers": args.workers, "new_job_deadline_seconds": args.total_seconds,
               "concurrency_scope": "This runner only; prior REA CLI workers are observed, not locked. Do not start a second runner concurrently.",
               "static_only": True, "semantic_coverage": "unknown"}
    summary_path = args.output / "campaign-summary.json"
    atomic_json(summary_path, summary)
    deadline = time.monotonic() + args.total_seconds
    while existing_rea_cli():
        if time.monotonic() >= deadline:
            summary["state"] = "deadline_while_waiting"
            atomic_json(summary_path, summary)
            return
        time.sleep(2)
    summary["state"] = "running"
    atomic_json(summary_path, summary)
    pending = iter(jobs)
    running = {}
    exhausted = False
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        while running or not exhausted:
            while len(running) < args.workers and not exhausted:
                if time.monotonic() >= deadline:
                    exhausted = True
                    summary["state"] = "deadline_no_new_jobs"
                    break
                job = next(pending, None)
                if job is None:
                    exhausted = True
                    break
                running[pool.submit(run_one, job, args.output, args.seconds_per_target,
                                    args.function_seconds)] = job["id"]
            if not running:
                break
            completed, _ = wait(running, return_when=FIRST_COMPLETED)
            for future in completed:
                running.pop(future)
                receipt = future.result()
                summary["results"].append(receipt)
                print(json.dumps({k: receipt.get(k) for k in ("id", "state", "counts", "elapsed_seconds")}), flush=True)
                atomic_json(summary_path, summary)
    summary["finished_at_utc"] = now()
    if len(summary["results"]) == len(jobs):
        summary["state"] = "queue_exhausted"
    atomic_json(summary_path, summary)


if __name__ == "__main__":
    main()
