"""Synthetic checks for overlapping diagnostics and occurrence/file separation."""
import importlib.util
from pathlib import Path
import unittest

path = Path(__file__).resolve().parents[1] / "scripts/audit_pseudocode_warnings.py"
spec = importlib.util.spec_from_file_location("warning_audit", path)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class DiagnosticCounts(unittest.TestCase):
    def test_overlapping_markers_are_one_affected_file_but_several_occurrences(self):
        value = audit.analyze(b"/* WARNING: Bad instruction - Truncating control flow here */\n"
                              b"halt_baddata();\n"
                              b"/* WARNING: Could not recover jumptable at 0x10. */\n"
                              b"/* WARNING: Treating indirect jump as call */\n")
        count = audit.zero()
        audit.add(count, value, True)
        self.assertEqual(count["files_with_any_diagnostic"], 1)
        self.assertEqual(count["category_files"]["bad_instruction_or_halt"], 1)
        self.assertEqual(count["category_occurrences"]["bad_instruction_or_halt"], 2)
        self.assertEqual(count["warning_record_occurrences"], 3)
        self.assertEqual(count["category_occurrences"]["other_warning"], 0)
        self.assertEqual(sum(count["category_files"].values()), 3)

    def test_repeated_unreachable_blocks_and_other_warning_are_distinct(self):
        value = audit.analyze(b"/* WARNING: Removing unreachable block (ram,0x10) */\n"
                              b"/* WARNING: Removing unreachable block (ram,0x20) */\n"
                              b"/* WARNING: Type propagation algorithm not settling */\n")
        count = audit.zero()
        audit.add(count, value, True)
        audit.add(count, value, False)
        self.assertEqual(count["written_files"], 2)
        self.assertEqual(count["files_with_any_diagnostic"], 2)
        self.assertEqual(count["category_files"]["unreachable_block"], 2)
        self.assertEqual(count["category_occurrences"]["unreachable_block"], 4)
        self.assertEqual(count["category_occurrences"]["other_warning"], 2)
        self.assertEqual(count["freshly_read_and_hashed_files"], 1)
        self.assertEqual(count["reused_without_body_read_files"], 1)


if __name__ == "__main__":
    unittest.main()
