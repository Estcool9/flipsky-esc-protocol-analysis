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
                {"address": "0x1", "status": "written", "relative_path": "../outside.c", "sha256": "0"},
                {"address": "0x2", "status": "written", "relative_path": "missing.c", "sha256": "0"},
            ]}))
            self.assertEqual([x["issue"] for x in verify(index)["issues"]],
                             ["path-outside-export", "missing-file"])
