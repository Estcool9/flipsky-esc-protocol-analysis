"""Bounded application deadline retry queue with preserved historical exports.

Companion: run_rea_final_code_retry_reviewed.py in the same directory. It supplies the
hash-checked REA invocation, resume support, and independent file measurement.
A dependency requires a completed, measured provider export. Provider startup
failure prevents analogous dependent jobs from running blindly.
"""
from __future__ import annotations

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import time

def now():
    return datetime.now(timezone.utc).isoformat()

def atomic_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    temporary.replace(path)

def provider_started(receipt):
    return (
        receipt.get("state") in ("completed", "completed_with_function_failures", "partial_export")
        and isinstance(receipt.get("counts"), dict)
        and isinstance(receipt["counts"].get("selected"), int)
        and receipt.get("result_validation_issues") == []
    )

def load_worker():
    path = Path(__file__).with_name("run_rea_final_code_retry_reviewed.py")
    spec = importlib.util.spec_from_file_location("reviewed_rea_worker", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module, hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    parser.add_argument("--seconds-per-target", type=int, default=600)
    parser.add_argument("--function-seconds", type=int, default=180)
    parser.add_argument("--total-seconds", type=int, default=900)
    args = parser.parse_args()
    if os.getuid() == 0:
        raise SystemExit("Run under the unprivileged rea account")
    if not (1 <= args.seconds_per_target <= 600 and
            1 <= args.function_seconds <= 180 and
            211 <= args.total_seconds <= 900):
        raise SystemExit("Invalid bounded-resource setting")
    raw = args.queue.read_bytes()
    jobs = json.loads(raw)
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= 6:
        raise SystemExit("The final wave requires one to six prepared jobs")
    seen = set()
    for job in jobs:
        if (not re.fullmatch(r"[a-z0-9_-]+", job["id"]) or job["id"] in seen or
                not re.fullmatch(r"[0-9a-f]{64}", job["sha256"])):
            raise SystemExit("Invalid job identity")
        if not Path(job["target"]).is_absolute() or not Path(job["output"]).is_absolute():
            raise SystemExit("Use exact absolute paths")
        if job.get("retry_failed") != "independent_fresh" or not isinstance(job.get("seed_reference"), dict):
            raise SystemExit("Only prepared application failure retries are supported")
        if not job.get("eligibility_path") or not job.get("eligibility_sha256"):
            raise SystemExit("Missing final code eligibility evidence")
        dependency = job.get("requires_provider_start")
        if dependency is not None and dependency not in seen:
            raise SystemExit("Dependencies must name an earlier job")
        seen.add(job["id"])
    worker, worker_sha = load_worker()
    if worker.existing_rea_cli():
        raise SystemExit("Existing REA CLI worker detected; do not overlap runners")
    args.output.mkdir(parents=True, exist_ok=False)
    deadline = time.monotonic() + args.total_seconds
    summary = {
        "schema_version": 1, "started_at_utc": now(), "state": "running",
        "queue_sha256": hashlib.sha256(raw).hexdigest(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "reviewed_worker_sha256": worker_sha,
        "max_workers": args.workers, "wall_budget_seconds": args.total_seconds,
        "measurement_cleanup_reserve_seconds": 210,
        "target_execution": False, "jobs": jobs, "results": [],
        "limitations": [
            "The provider inventory is not proof of all application code.",
            "Written pseudocode is not original source or proof of behavior.",
            "The wall budget reserves 180 seconds for measurement and 30 seconds for timeout cleanup."
        ]
    }
    summary_path = args.output / "campaign-summary.json"
    atomic_json(summary_path, summary)
    pending = jobs.copy()
    completed = {}
    running = {}

    def record(receipt):
        completed[receipt["id"]] = receipt
        summary["results"].append(receipt)
        atomic_json(summary_path, summary)
        print(json.dumps({k: receipt.get(k) for k in
                          ("id", "state", "counts", "elapsed_seconds", "reason")}), flush=True)

    def skip(job, state, reason):
        receipt = {"id": job["id"], "target": job["target"],
                   "expected_sha256": job["sha256"], "output": job["output"],
                   "state": state, "reason": reason, "target_execution": False,
                   "finished_at_utc": now()}
        atomic_json(args.output / (job["id"] + ".receipt.json"), receipt)
        record(receipt)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        while pending or running:
            made_progress = True
            while pending and len(running) < args.workers and made_progress:
                made_progress = False
                for index, job in enumerate(pending):
                    dependency = job.get("requires_provider_start")
                    if dependency and dependency not in completed:
                        continue
                    pending.pop(index)
                    made_progress = True
                    if dependency and not provider_started(completed[dependency]):
                        skip(job, "blocked_by_provider_start",
                             "Dependency " + dependency + " did not establish a measured provider export")
                        break
                    available = int(deadline - time.monotonic()) - 210
                    if available < 1:
                        skip(job, "not_started_budget", "Global analysis budget exhausted")
                        break
                    effective = dict(job)
                    target_seconds = min(args.seconds_per_target, available)
                    effective["startup_timeout_ms"] = min(
                        job.get("startup_timeout_ms", 900000),
                        max(1000, (target_seconds - 10) * 1000))
                    future = pool.submit(worker.run_one, effective, args.output,
                                         target_seconds, args.function_seconds)
                    running[future] = job
                    break
            if running:
                finished, _ = wait(running, return_when=FIRST_COMPLETED)
                for future in finished:
                    job = running.pop(future)
                    try:
                        record(future.result())
                    except Exception as exc:
                        skip(job, "runner_exception", type(exc).__name__ + ": " + str(exc))
            elif pending:
                for job in pending:
                    skip(job, "dependency_unresolved", "No runnable dependency remains")
                pending.clear()
    summary["finished_at_utc"] = now()
    summary["state"] = "queue_accounted_for"
    atomic_json(summary_path, summary)

if __name__ == "__main__":
    main()
