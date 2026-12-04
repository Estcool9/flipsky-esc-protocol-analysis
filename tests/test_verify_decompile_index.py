import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.verify_decompile_index import verify


class IndexVerificationTests(unittest.TestCase):
    def test_integrity_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            p = root / "f.c"
            p.write_bytes(b"synthetic test")
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            row = {"address": "0x1", "status": "written", "relative_path": "f.c", "sha256": digest}
            index = root / "decompile-index.json"
            index.write_text(json.dumps({"functions": [row, {"address": "0x2", "status": "external"}],
                                         "latest_run": {"selected": 3}}))
            got = verify(index)
            self.assertEqual(got["verified_written_files"], 1)
            self.assertEqual(got["selected_in_latest_run"], 3)
            self.assertEqual(got["issues"], [])
            self.assertEqual(got["semantic_coverage"], "unknown")
            p.write_bytes(b"tampered")
            self.assertEqual(verify(index)["issues"][0]["issue"], "hash-mismatch")
            index.write_text(json.dumps({"functions": [row, row]}))
            self.assertIn("duplicate-address", [x["issue"] for x in verify(index)["issues"]])

    def test_outside_and_missing(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            index = root / "index.json"
            index.write_text(json.dumps({"functions": [
                {"address": "0x1", "status": "written", "relative_path": "../outside.c", "sha256": "0" * 64},
                {"address": "0x2", "status": "written", "relative_path": "missing.c", "sha256": "0" * 64},
            ]}))
            self.assertEqual([x["issue"] for x in verify(index)["issues"]],
                             ["path-outside-export", "missing-file"])

    def test_duplicates_cannot_inflate_verified_file_count(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "f.c").write_bytes(b"fixture")
            row = {"address": "ram:0x01", "status": "written", "relative_path": "f.c",
                   "sha256": hashlib.sha256(b"fixture").hexdigest()}
            rows = [row, dict(row, address="ram:0x1"), dict(row, address="ram:0x2")]
            index = root / "index.json"
            index.write_text(json.dumps({"functions": rows, "latest_run": {"selected": 1}}))
            result = verify(index)
            self.assertEqual(result["index_rows"], 3)
            self.assertEqual(result["distinct_indexed_addresses"], 2)
            self.assertEqual(result["verified_written_files"], 1)
            self.assertEqual(result["status_counts"], {"written": 3})
            self.assertEqual([x["issue"] for x in result["issues"]],
                             ["duplicate-address", "output-file-reused"])
            # A resumed subset selection must never become a coverage denominator.
            self.assertEqual(result["selected_in_latest_run"], 1)
            self.assertEqual(result["semantic_coverage"], "unknown")

    def test_invalid_schema_produces_machine_readable_issues(self):
        examples = [
            ([], "invalid-index-schema"),
            ({}, "invalid-functions-list"),
            ({"functions": {}}, "invalid-functions-list"),
            ({"functions": [None]}, "invalid-function-row"),
            ({"functions": [{"address": [], "status": "external"}]}, "invalid-address"),
            ({"functions": [{"address": "0x1", "status": []}]}, "invalid-status"),
            ({"functions": [], "latest_run": []}, "invalid-latest-run"),
            ({"functions": [], "latest_run": {"selected": True}}, "invalid-selected-count"),
        ]
        with tempfile.TemporaryDirectory() as d:
            index = Path(d) / "index.json"
            for content, issue in examples:
                with self.subTest(issue=issue):
                    index.write_text(json.dumps(content))
                    self.assertIn(issue, [x["issue"] for x in verify(index)["issues"]])
            index.write_text("{truncated")
            self.assertEqual(verify(index)["issues"], [{"issue": "invalid-json"}])
            self.assertEqual(verify(Path(d) / "absent.json")["issues"],
                             [{"issue": "index-read-error"}])

    def test_symlink_cannot_escape_export_root(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            outside = root / "outside.c"
            outside.write_bytes(b"fixture")
            export = root / "export"
            export.mkdir()
            (export / "link.c").symlink_to(outside)
            index = export / "index.json"
            index.write_text(json.dumps({"functions": [
                {"address": "0x1", "status": "written", "relative_path": "link.c",
                 "sha256": hashlib.sha256(b"fixture").hexdigest()}
            ]}))
            result = verify(index)
            self.assertEqual(result["verified_written_files"], 0)
            self.assertEqual(result["issues"], [{"address": "0x1", "issue": "path-outside-export"}])
