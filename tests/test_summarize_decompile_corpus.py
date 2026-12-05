import copy
import unittest

from scripts.summarize_decompile_corpus import summarize


class CorpusSummaryTests(unittest.TestCase):
    def setUp(self):
        self.image = {
            "id": "synthetic-one", "target_sha256": "a" * 64,
            "provider": {"id": "ghidra", "name": "Ghidra", "version": "12.2"},
            "analysis_profile_digest": "b" * 64,
            "index_sha256": "c" * 64, "measurement_sha256": "d" * 64,
            "observed_at_utc": "2026-12-04T17:00:00Z",
            "all_unfiltered_provider_inventory_rows_accounted_for": True,
            "index_matches_measurement_now": True, "issues": [],
            "index_rows": 12, "status_counts": {"written": 8, "failed": 2, "external": 2},
            "verified_written_files": 8, "selected_in_latest_run": 1,
        }

    def manifest(self, images=None):
        return {"schema_version": 1, "consolidated_at_utc": "2026-12-04T18:00:00Z",
                "images": [self.image] if images is None else images,
                "reviewed_job_receipts": [], "pending_job_receipts": []}

    def test_fraction_excludes_external_but_not_failed_rows(self):
        got = summarize(self.manifest())
        self.assertEqual(got["issues"], [])
        self.assertEqual(got["totals"]["export_inventory_fraction"]["percent"], 80.0)
        self.assertEqual(got["totals"]["export_inventory_fraction"]["denominator"], 10)
        self.assertFalse(got["fresh_body_verification"])
        self.assertIsNone(got["whole_project_percent"])

    def test_duplicate_identity_cannot_inflate_aggregate(self):
        second = dict(self.image, id="different-label-same-image")
        got = summarize(self.manifest([self.image, second]))
        self.assertIsNone(got["totals"]["export_inventory_fraction"]["percent"])
        self.assertIn("duplicate-target-provider-profile", got["images"][1]["issues"])

    def test_same_binary_under_distinct_profiles_is_explicitly_separate(self):
        second = dict(self.image, analysis_profile_digest="e" * 64)
        got = summarize(self.manifest([self.image, second]))
        self.assertEqual(got["totals"]["distinct_target_provider_profiles"], 2)
        self.assertEqual(got["totals"]["export_inventory_fraction"]["denominator"], 20)

    def test_incomplete_scope_or_stale_measurement_blocks_rate(self):
        for field in ("all_unfiltered_provider_inventory_rows_accounted_for", "index_matches_measurement_now"):
            with self.subTest(field=field):
                image = dict(self.image, **{field: False})
                got = summarize(self.manifest([image]))
                self.assertIsNone(got["images"][0]["export_inventory_fraction"]["percent"])
                self.assertIsNone(got["totals"]["export_inventory_fraction"]["percent"])

    def test_malformed_or_inconsistent_counts_fail_closed(self):
        examples = [
            dict(self.image, verified_written_files=9),
            dict(self.image, index_rows=13),
            dict(self.image, status_counts={"written": True}),
            dict(self.image, status_counts={"written": 8, "skipped": 4}),
            dict(self.image, target_sha256=[]),
        ]
        for image in examples:
            with self.subTest(image=image):
                got = summarize(self.manifest([image]))
                self.assertIsNone(got["totals"]["export_inventory_fraction"]["percent"])
                self.assertTrue(got["images"][0]["issues"])

    def test_pending_and_failed_jobs_are_preserved_without_success_credit(self):
        manifest = self.manifest()
        manifest["pending_job_receipts"] = [{"id": "pending", "state": "started"}]
        manifest["reviewed_job_receipts"] = [{"id": "failed", "reviewed_state": "provider_error",
                                              "receipt_sha256": "e" * 64}]
        got = summarize(manifest)
        self.assertEqual(got["totals"]["image_count"], 1)
        self.assertEqual(got["pending_job_receipts"], [{"id": "pending", "state": "started"}])
        self.assertEqual(got["jobs_without_successful_export_observation"][0]["id"], "failed")

    def test_warning_markers_never_become_semantic_denominator(self):
        image = copy.deepcopy(self.image)
        image["written_files_with_text_markers"] = {"halt_baddata": 8, "WARNING:": 8}
        got = summarize(self.manifest([image]))
        self.assertEqual(got["totals"]["export_inventory_fraction"]["percent"], 80.0)
        self.assertEqual(got["semantic_coverage"], "unknown")
        self.assertEqual(got["images"][0]["written_files_with_text_markers"]["halt_baddata"], 8)

    def test_version_two_preserves_skipped_jobs_without_export_credit(self):
        manifest = self.manifest()
        manifest["schema_version"] = 2
        manifest["skipped_job_receipts"] = [{"id": "arm32-other", "state": "dependency-not-validated", "reason": "ARM32 startup not yet verified"}]
        got = summarize(manifest)
        self.assertEqual(got["issues"], [])
        self.assertEqual(got["source_schema_version"], 2)
        self.assertEqual(got["totals"]["image_count"], 1)
        self.assertEqual(got["skipped_job_receipts"], manifest["skipped_job_receipts"])
        self.assertEqual(got["totals"]["export_inventory_fraction"]["denominator"], 10)
        self.assertIn("invalid-corpus-manifest", summarize(dict(manifest, schema_version=3))["issues"])

    def test_empty_or_invalid_manifest_has_no_percentage(self):
        for value in (None, [], {}, {"schema_version": 1, "images": None}):
            self.assertEqual(summarize(value)["issues"], ["invalid-corpus-manifest"])
        got = summarize(self.manifest([]))
        self.assertIsNone(got["totals"]["export_inventory_fraction"]["percent"])


if __name__ == "__main__":
    unittest.main()
