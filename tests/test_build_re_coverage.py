import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.build_re_coverage import build


class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.identity = {"target_sha256": "a" * 64, "provider": {"id": "ghidra", "name": "Ghidra", "version": "12.2"},
                         "analysis_profile_digest": "b" * 64}
        self.inventory = dict(self.identity, schema_version=1, complete=True,
                              evidence_id="ev_fixture_inventory", functions=[
                                  {"address": "0x01", "is_external": False},
                                  {"address": "0x2", "is_external": False, "is_thunk": True},
                                  {"address": "EXTERNAL:0x1", "is_external": True},
                              ])
        self.index = dict(self.identity, latest_run={"selected": 1}, functions=[])
        self.write_export("0x1", "one.c", b"synthetic pseudocode")
        self.index["functions"].append({"address": "EXTERNAL:0x1", "status": "external"})

    def write_export(self, address, filename, content):
        (self.root / filename).write_bytes(content)
        self.index["functions"].append({"address": address, "status": "written",
                                        "relative_path": filename,
                                        "sha256": hashlib.sha256(content).hexdigest()})

    def run_report(self, ledger=None):
        inv_path, index_path = self.root / "inventory.json", self.root / "index.json"
        inv_path.write_text(json.dumps(self.inventory))
        index_path.write_text(json.dumps(self.index))
        ledger_path = None
        if ledger is not None:
            ledger_path = self.root / "ledger.json"
            ledger_path.write_text(json.dumps(ledger))
        return build(inv_path, index_path, ledger_path)

    def test_denominator_is_native_inventory_not_latest_selection(self):
        got = self.run_report()
        self.assertEqual(got["issues"], [])
        self.assertEqual(got["export_fraction"]["percent"], 50.0)
        self.assertEqual(got["export_fraction"]["numerator"], 1)
        self.assertEqual(got["export_fraction"]["denominator"], 2)
        self.assertEqual(got["inventory_counts"]["external_functions"], 1)
        self.assertEqual(got["inventory_counts"]["nonexternal_thunks"], 1)
        self.assertIsNone(got["whole_project_percent"])
        self.assertEqual(got["functional_equivalence"], "unknown")

    def test_each_identity_mismatch_blocks_percentage(self):
        for field in self.identity:
            with self.subTest(field=field):
                original = self.inventory[field]
                self.inventory[field] = "other" if field == "provider" else "c" * 64
                got = self.run_report()
                self.assertIsNone(got["export_fraction"]["percent"])
                self.assertIn("inventory-export-identity-mismatch",
                              got["export_fraction"]["unavailable_reasons"])
                self.inventory[field] = original

    def test_partial_or_unattributed_inventory_blocks_percentage(self):
        self.inventory["complete"] = False
        self.assertIn("incomplete-provider-inventory",
                      self.run_report()["export_fraction"]["unavailable_reasons"])
        self.inventory["complete"] = True
        self.inventory.pop("evidence_id")
        self.assertIn("missing-inventory-evidence",
                      self.run_report()["export_fraction"]["unavailable_reasons"])

    def test_unknown_external_and_duplicate_inventory_cannot_inflate_coverage(self):
        self.inventory["functions"].append({"address": "0x001", "is_external": False})
        self.inventory["functions"][1].pop("is_external")
        got = self.run_report()
        self.assertIsNone(got["export_fraction"]["percent"])
        self.assertEqual(got["inventory_counts"]["distinct_addresses"], 3)
        self.assertEqual(got["inventory_counts"]["unknown_external_classification"], 1)
        self.assertIn("duplicate-inventory-address", got["export_fraction"]["unavailable_reasons"])

    def test_tampered_or_missing_pseudocode_blocks_percentage(self):
        (self.root / "one.c").write_bytes(b"changed")
        got = self.run_report()
        self.assertIsNone(got["export_fraction"]["percent"])
        self.assertFalse(got["export_fraction"]["numerator_is_hash_verified"])
        (self.root / "one.c").unlink()
        self.assertIsNone(self.run_report()["export_fraction"]["percent"])

    def test_orphan_export_and_external_status_conflict(self):
        self.index["functions"].extend([
            {"address": "0x99", "status": "failed"},
            {"address": "0x2", "status": "external"},
        ])
        reasons = self.run_report()["export_fraction"]["unavailable_reasons"]
        self.assertIn("export-address-outside-inventory", reasons)
        self.assertIn("external-status-conflicts-with-inventory", reasons)

    def test_hash_valid_bad_decompilation_is_not_semantic_coverage(self):
        self.write_export("0x2", "two.c", b"void FUN_2() { halt_baddata(); }")
        got = self.run_report()
        self.assertEqual(got["export_fraction"]["percent"], 100.0)
        self.assertEqual(got["review"]["reviewed_usable_exports"], 0)
        self.assertIsNone(got["review"]["application_contract_fraction"]["percent"])
        self.assertEqual(got["original_source_recovery"], "not-claimed")

    def ledger(self, rows):
        return dict(self.identity, schema_version=1, functions=rows)

    def application_row(self):
        return {"address": "0x1", "classification": "application",
                "ownership_evidence": ["ev_classification"], "semantic_status": "documented",
                "contract_id": "frame-construction", "semantic_evidence": ["docs/frame.md#contract"],
                "pseudocode_quality": "usable", "quality_evidence": ["ev_disassembly_check"]}

    def test_unclassified_functions_block_application_wide_semantic_percentage(self):
        got = self.run_report(self.ledger([self.application_row()]))
        self.assertEqual(got["review"]["documented_application_contracts"], 1)
        self.assertEqual(got["review"]["classification_counts"]["unknown"], 1)
        self.assertIsNone(got["review"]["application_contract_fraction"]["percent"])
        self.assertEqual(got["review"]["reviewed_usable_exports"], 1)

    def test_documented_contract_rate_requires_complete_evidenced_ownership(self):
        rows = [self.application_row(), {"address": "0x2", "classification": "third_party",
                                         "ownership_evidence": ["ev_qt_symbol"]}]
        got = self.run_report(self.ledger(rows))
        self.assertEqual(got["review"]["issues"], [])
        self.assertEqual(got["review"]["application_contract_fraction"]["percent"], 100.0)
        self.assertEqual(got["functional_equivalence"], "unknown")

    def test_unevidenced_review_does_not_count_and_duplicate_is_rejected(self):
        row = self.application_row()
        row.pop("semantic_evidence")
        got = self.run_report(self.ledger([row, row]))
        self.assertEqual(got["review"]["documented_application_contracts"], 0)
        self.assertIsNone(got["review"]["application_contract_fraction"]["percent"])
        codes = [item["issue"] for item in got["review"]["issues"]]
        self.assertIn("semantic-claim-without-contract-evidence", codes)
        self.assertIn("duplicate-ledger-address", codes)

    def test_cross_build_ledger_and_orphan_review_are_rejected(self):
        ledger = self.ledger([dict(self.application_row(), address="0x99")])
        ledger["target_sha256"] = "c" * 64
        got = self.run_report(ledger)
        self.assertEqual(got["export_fraction"]["percent"], 50.0)
        self.assertIsNone(got["review"]["application_contract_fraction"]["percent"])
        codes = [item["issue"] for item in got["review"]["issues"]]
        self.assertIn("ledger-identity-mismatch", codes)
        self.assertIn("ledger-address-not-native", codes)

    def test_corrupt_json_schema_and_empty_native_inventory(self):
        p = self.root / "bad.json"
        p.write_text("{broken")
        got = build(p, self.root / "missing.json")
        self.assertIsNone(got["export_fraction"])
        self.assertEqual(got["issues"][0]["issue"], "inventory-read-or-json-error")
        self.inventory["functions"] = []
        self.index["functions"] = []
        got = self.run_report()
        self.assertIsNone(got["export_fraction"]["percent"])
        self.assertEqual(got["export_fraction"]["unavailable_reasons"], ["empty-denominator"])


if __name__ == "__main__":
    unittest.main()
