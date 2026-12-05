import unittest

from app import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_home(self):
        data = self.client.get("/").get_json()
        self.assertEqual(data["status"], "running")

    def test_analyze_ok(self):
        res = self.client.post("/analyze", json={"code": "print(1)", "language": "python"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("issues", res.get_json())

    def test_analyze_empty_code(self):
        res = self.client.post("/analyze", json={"code": "  ", "language": "python"})
        self.assertEqual(res.status_code, 400)

    def test_analyze_bad_language(self):
        res = self.client.post("/analyze", json={"code": "x=1", "language": 5})
        self.assertEqual(res.status_code, 400)

    def test_fix_returns_report(self):
        res = self.client.post("/fix", json={"code": "if True\n    pass\n", "language": "python"})
        data = res.get_json()
        self.assertEqual(res.status_code, 200)
        self.assertIn("fixed_code", data)
        self.assertTrue(data["report"]["syntax_valid"])

    def test_run_is_disabled_by_default(self):
        res = self.client.post("/run", json={"code": "print(1)"})
        self.assertEqual(res.status_code, 403)

    def test_ai_fix_validates_input(self):
        res = self.client.post("/ai-fix", json={"code": ""})
        self.assertEqual(res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
