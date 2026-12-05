"""Adverse integration fixtures for retry accounting; no REA process is invoked."""

import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch


WORK_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = WORK_ROOT if (WORK_ROOT / "scripts/summarize_application_coverage.py").is_file() else WORK_ROOT.parent / "repo"
WORKER_ROOT = PROJECT_ROOT / "scripts" if (PROJECT_ROOT / "scripts/run_rea_corpus_retry_reviewed.py").is_file() else WORK_ROOT.parent / "agent_inventory"
sys.path.insert(0, str(WORKER_ROOT))
sys.path.insert(0, str(PROJECT_ROOT))
from run_rea_corpus_retry_reviewed import classify_export_result, verify_preservation
import consolidate_corpus_snapshot_with_retry as consolidate
from scripts.verify_decompile_index import verify
from scripts.summarize_application_coverage import build


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


class RetryAccountingReview(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=WORK_ROOT, prefix="retry-review-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = self.root / "old"
        self.old.mkdir()
        self.new = self.root / "new"
        self.archive = self.root / "archive"
        self.archive.mkdir()
        self.campaign = self.root / "campaign"
        self.campaign.mkdir()
        self.target = self.root / "synthetic-input.bin"
        self.target.write_bytes(b"Non-executable fixture bytes; never run.\n")
        self.target_sha = sha(self.target)
        old_body = self.old / "old.c"
        old_body.write_text("int synthetic_old(void) { return 1; }\n")
        self.index = {
            "target_sha256": self.target_sha,
            "analysis_profile_digest": "a" * 64,
            "provider": {"id": "ghidra", "name": "Ghidra", "version": "12.2"},
            "layout": "address-tree",
            "latest_run": {"selected": 4, "selection": {
                "name": None, "namespace": None, "address_start": None, "address_end": None}},
            "functions": [
                {"address": "0x1000", "name": "old", "status": "written",
                 "relative_path": "old.c", "sha256": sha(old_body)},
                {"address": "0x2000", "name": "retry_a", "status": "failed", "failure": {"code": "deadline"}},
                {"address": "0x3000", "name": "retry_b", "status": "failed", "failure": {"code": "deadline"}},
                {"address": "EXTERNAL:0x1", "name": "imported", "status": "external"},
            ],
        }
        write(self.old / "decompile-index.json", self.index)
        (self.old / "decompile-journal.jsonl").write_text('{"fixture":true}\n')
        self.old_measurement = self.root / "old.measurement.json"
        write(self.old_measurement, self.measure(self.old / "decompile-index.json"))
        self.baseline_image = consolidate.from_measurement({"id": "app"}, self.old_measurement)
        self.baseline = self.root / "baseline.json"
        write(self.baseline, {"schema_version": 2, "images": [self.baseline_image]})
        shutil.copytree(self.old, self.new)
        ref = {"source_export_path": str(self.old), "previous_written_files": 1,
               "previous_failed_files": 2, "analysis_profile_digest": "a" * 64}
        for kind, source in (("index", self.old / "decompile-index.json"),
                             ("journal", self.old / "decompile-journal.jsonl"),
                             ("measurement", self.old_measurement)):
            destination = self.archive / source.name
            shutil.copyfile(source, destination)
            ref.update({"source_" + kind + "_path": str(source),
                        "source_" + kind + "_sha256": sha(source),
                        "reference_" + kind + "_path": str(destination)})
        self.job = {"id": "app", "output": str(self.new), "target": str(self.target),
                    "sha256": self.target_sha, "seed_reference": ref}
        self.universe = {"schema_version": 1, "images": [
            {"id": "app", "target_sha256": self.target_sha, "distribution_id": "fixture-dist"}]}

    def measure(self, index_path):
        data = json.loads(index_path.read_text())
        checked = verify(index_path)
        return {"integrity": checked, "latest_run": data["latest_run"],
                "target_path": str(self.target), "target_sha256_observed": self.target_sha,
                "target_bytes": self.target.stat().st_size, "index_path": str(index_path),
                "observed_at_utc": "2026-12-05T00:00:00Z", "pe_sections": None,
                "written_files_with_text_markers": {}, "issues": checked["issues"]}

    def consolidate_case(self, mode):
        candidate = copy.deepcopy(self.index)
        body = self.new / "recovered.c"
        body.write_text("int synthetic_recovered(void) { return 2; }\n")
        candidate["functions"][1] = {"address": "0x2000", "name": "retry_a", "status": "written",
                                      "relative_path": "recovered.c", "sha256": sha(body)}
        if mode == "missing-body":
            body.unlink()
        elif mode == "dropped-failure":
            del candidate["functions"][2]
        elif mode == "new-profile":
            candidate["analysis_profile_digest"] = "b" * 64
        write(self.new / "decompile-index.json", candidate)
        measurement = self.measure(self.new / "decompile-index.json")
        mp = self.campaign / "app.measurement.json"
        write(mp, measurement)
        counts = {"selected": 4, "requested": 2, "written": 1, "failed": 1,
                  "external": 0, "skipped": 2, "remaining": 0}
        evidence = {"normalized_result": {"target_sha256": self.target_sha, "counts": counts}}
        ep = self.campaign / "app.rea.json"
        write(ep, evidence)
        receipt = {"id": "app", "expected_sha256": self.target_sha, "exit_code": 0,
                   "command": ["--resume", "--retry-failed", "independent_fresh"],
                   "preservation": verify_preservation(self.job), "counts": counts,
                   "stdout_path": str(ep), "measurement_path": str(mp), "measurement_sha256": sha(mp),
                   "measurement_exit_code": 1 if measurement["issues"] else 0}
        receipt["state"], receipt["result_validation_issues"] = classify_export_result(receipt, evidence, measurement)
        write(self.campaign / "app.receipt.json", receipt)
        output = self.root / "after.json"
        with patch.object(sys, "argv", ["consolidate", "--baseline", str(self.baseline),
                                        "--campaign", str(self.campaign), "--output", str(output)]):
            with contextlib.redirect_stdout(io.StringIO()):
                consolidate.main()
        snapshot = json.loads(output.read_text())
        return receipt, snapshot, build(self.universe, snapshot)

    def test_valid_retry_adds_only_new_hashed_body_and_keeps_denominator(self):
        receipt, snapshot, result = self.consolidate_case("valid")
        self.assertEqual(receipt["state"], "completed_with_function_failures")
        self.assertEqual(result["observed_application_inventory_body_fraction"]["denominator"], 3)
        self.assertEqual(result["observed_application_inventory_body_fraction"]["numerator"], 2)
        self.assertEqual(len(snapshot["images"]), 1)
        self.assertEqual(receipt["preservation"]["resolved_failure_addresses"], ["0x2000"])

    def test_missing_new_body_receives_no_credit_and_keeps_baseline(self):
        receipt, snapshot, result = self.consolidate_case("missing-body")
        self.assertEqual(receipt["state"], "integrity_failed")
        self.assertEqual(result["observed_application_inventory_body_fraction"]["denominator"], 3)
        self.assertEqual(result["observed_application_inventory_body_fraction"]["numerator"], 1)
        self.assertEqual(snapshot["images"][0]["index_sha256"], self.baseline_image["index_sha256"])

    def test_disappearing_failure_cannot_shrink_denominator(self):
        receipt, _, result = self.consolidate_case("dropped-failure")
        self.assertEqual(receipt["state"], "integrity_failed")
        self.assertIn("provider-inventory-changed-during-retry", receipt["preservation"]["issues"])
        self.assertEqual(result["observed_application_inventory_body_fraction"]["denominator"], 3)
        self.assertEqual(result["observed_application_inventory_body_fraction"]["numerator"], 1)

    def test_profile_change_cannot_replace_or_double_count_baseline(self):
        receipt, snapshot, result = self.consolidate_case("new-profile")
        self.assertEqual(receipt["state"], "integrity_failed")
        self.assertIn("index-identity-changed:analysis_profile_digest", receipt["preservation"]["issues"])
        self.assertEqual(len(snapshot["images"]), 1)
        self.assertEqual(result["observed_application_inventory_body_fraction"]["denominator"], 3)
        self.assertEqual(result["observed_application_inventory_body_fraction"]["numerator"], 1)


if __name__ == "__main__":
    unittest.main()
