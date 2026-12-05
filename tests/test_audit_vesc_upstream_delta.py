import unittest

from scripts.audit_vesc_upstream_delta import (
    AuditError, enum_values, function_record, git_blob_sha, value_delta,
)


class UpstreamSourceAuditTests(unittest.TestCase):
    def test_git_blob_hash_uses_git_object_header(self):
        self.assertEqual(git_blob_sha(b"hello\n"), "ce013625030ba8dba906f756967f9e9ca394464a")

    def test_function_scanner_ignores_braces_in_comments_and_literals(self):
        source = 'int f(int x) {\n const char *s = "}"; /* } */\n if (x) { x++; }\n}\nint g() { return 0; }\n'
        result = function_record(source, "f")
        self.assertEqual((result["start_line"], result["end_line"]), (1, 4))
        self.assertIsNone(function_record(source, "missing"))

    def test_overloaded_selector_is_rejected(self):
        with self.assertRaisesRegex(AuditError, "ambiguous"):
            function_record("int f(int x) {return x;}\nint f() {return 1;}\n", "f")

    def test_unterminated_function_is_rejected(self):
        with self.assertRaisesRegex(AuditError, "unterminated"):
            function_record("int f() { if (1) { return 1; }", "f")

    def test_simple_enum_preserves_gaps_implicit_values_and_ignores_comments(self):
        source = "typedef enum { A = 0, B, /* FAKE=900, */ C=0x22, // D=5,\n E } Kind;"
        self.assertEqual(enum_values(source, "Kind"), {"A": 0, "B": 1, "C": 34, "E": 35})

    def test_macro_enum_expression_is_unknown_not_guessed(self):
        with self.assertRaisesRegex(AuditError, "unsupported"):
            enum_values("typedef enum { A=BASE+1 } Kind;", "Kind")

    def test_raw_cpp_strings_are_explicitly_out_of_scope(self):
        with self.assertRaisesRegex(AuditError, "raw C\\+\\+"):
            function_record('int f() { auto x = R"(})"; return 1; }', "f")

    def test_delta_preserves_changed_values_and_absence(self):
        self.assertEqual(value_delta({"A": 1, "B": 2}, {"B": 3, "C": 4}), {
            "added": {"C": 4}, "removed": {"A": 1},
            "changed": {"B": {"previous": 2, "current": 3}},
        })


if __name__ == "__main__":
    unittest.main()
