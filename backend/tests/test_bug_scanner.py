import unittest

from services.bug_scanner import analyze_code


def titles(report):
    return [issue["title"] for issue in report["issues"]]


class PythonScanTests(unittest.TestCase):
    def test_syntax_error_is_reported(self):
        report = analyze_code("def f(\n", "python")
        self.assertIn("Python syntax error", titles(report))
        self.assertFalse(report["syntax_valid"])

    def test_clean_code_has_no_issues(self):
        report = analyze_code("def hello():\n    return 1\n\nprint(hello())\n", "python")
        self.assertEqual(report["issues"], [])
        self.assertTrue(report["syntax_valid"])

    def test_operator_mismatch(self):
        report = analyze_code("def add(a, b):\n    return a - b\n", "python")
        self.assertIn("Possible logical operator mismatch", titles(report))

    def test_bare_except_and_secret(self):
        code = 'password = "abc123"\ntry:\n    pass\nexcept:\n    pass\n'
        found = titles(analyze_code(code, "python"))
        self.assertIn("Bare except clause", found)
        self.assertIn("Possible hard-coded secret", found)

    def test_no_false_alarm_for_arguments_and_imports(self):
        code = (
            "from math import sqrt\n"
            "def run(callback, value):\n"
            "    return callback(sqrt(value))\n"
        )
        self.assertNotIn(
            "Possible undefined function or name",
            titles(analyze_code(code, "python")),
        )

    def test_really_undefined_name_is_reported(self):
        report = analyze_code("print(missing_function(3))\n", "python")
        self.assertIn("Possible undefined function or name", titles(report))


class GenericScanTests(unittest.TestCase):
    def test_javascript_console_log_and_todo(self):
        report = analyze_code("console.log(1); // TODO\n", "javascript")
        self.assertIn("Console debug statement", titles(report))

    def test_unclosed_bracket(self):
        report = analyze_code("function a() {\n  return 1;\n", "javascript")
        self.assertIn("Possibly unclosed bracket", titles(report))

    def test_chunk_count(self):
        report = analyze_code("\n".join(["x"] * 501), "javascript")
        self.assertEqual(report["chunks_processed"], 3)


if __name__ == "__main__":
    unittest.main()
