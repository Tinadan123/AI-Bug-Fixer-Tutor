import ast
import unittest

from services.auto_fixer import generate_safe_fixes


class AutoFixerTests(unittest.TestCase):
    def test_adds_missing_colon(self):
        fixed, changes = generate_safe_fixes("def hi()\n    return 1\n", "python")
        self.assertEqual(fixed, "def hi():\n    return 1\n")
        self.assertTrue(any("colon" in c for c in changes))

    def test_smart_quotes(self):
        fixed, _ = generate_safe_fixes("print(“hi”)\n", "python")
        self.assertEqual(fixed, 'print("hi")\n')

    def test_fixes_add_function_operator(self):
        fixed, changes = generate_safe_fixes("def add(a, b):\n    return a - b\n", "python")
        self.assertIn("a + b", fixed)
        self.assertTrue(any("operator" in c for c in changes))

    def test_valid_code_is_not_touched(self):
        code = 'text = """\nif you see this\n"""\nprint(text)\n'
        fixed, changes = generate_safe_fixes(code, "python")
        self.assertEqual(fixed, code)
        self.assertEqual(changes, ["No automatic fix found. Manual correction is needed."])

    def test_result_is_valid_python(self):
        fixed, _ = generate_safe_fixes("for i in range(3)\n    print(i)\n", "python")
        ast.parse(fixed)

    def test_other_language_unchanged(self):
        code = "console.log(1)"
        fixed, _ = generate_safe_fixes(code, "javascript")
        self.assertEqual(fixed, code)


if __name__ == "__main__":
    unittest.main()
