"""Exercise the real GNU tool output using ELF fixtures that are never executed."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from scripts.compare_elf_symbols import inventory


@unittest.skipUnless(all(shutil.which(x) for x in ("gcc", "readelf", "c++filt")),
                     "GNU compiler/binutils required for synthetic ELF fixtures")
class ElfSymbolComparisonTests(unittest.TestCase):
    def test_large_sizes_aliases_and_candidate_matches(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            libraries = []
            for side in ("left", "right"):
                source, library = root / (side + ".c"), root / (side + ".so")
                source.write_text(
                    'int common(void) { __asm__ volatile(".space 131072"); return 0; }\n'
                    'extern int alias(void) __attribute__((alias("common")));\n'
                    'extern void imported(void);\n'
                    'void uses_import(void) { imported(); }\n'
                    f'int {side}_only(void) {{ return 1; }}\n'
                )
                subprocess.run(["gcc", "-shared", "-fPIC", str(source), "-o", str(library)],
                               check=True, capture_output=True)
                libraries.append(library)
            symbols = inventory(libraries[0])
            self.assertGreaterEqual(symbols["common"][0]["size"], 131072)
            self.assertEqual(symbols["common"][0]["value"], symbols["alias"][0]["value"])
            self.assertNotIn("imported", symbols)
            script = Path(__file__).resolve().parents[1] / "scripts" / "compare_elf_symbols.py"
            result = json.loads(subprocess.check_output(
                [sys.executable, str(script), *(str(p) for p in libraries)], text=True))
            self.assertEqual(result["only_left"], ["left_only"])
            self.assertEqual(result["only_right"], ["right_only"])
            matches = {x["symbol"] for x in result["candidate_matches"]}
            self.assertTrue({"common", "alias", "uses_import"} <= matches)
            self.assertEqual(result["common_count"], len(matches))
            self.assertEqual(result["semantic_equivalence"], "not-established")
