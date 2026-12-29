import contextlib
import io
import json
import os
import tempfile
import unittest

from spend.cli import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "e.json")

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["--file", self.path, *args])
        return code, out.getvalue()

    def test_add_and_list(self):
        self.assertEqual(self.run_cli("add", "2026-03-01", "food", "3.5", "tea"), (0, "added 1\n"))
        code, out = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertIn("3.50  tea", out)

    def test_summary(self):
        self.run_cli("add", "2026-03-01", "food", "3.5")
        self.run_cli("add", "2026-03-01", "home", "10")
        self.assertIn("total            13.50", self.run_cli("summary")[1])

    def test_data_file_is_json(self):
        self.run_cli("add", "2026-03-01", "food", "3.5")
        with open(self.path, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)[0]["cents"], 350)


if __name__ == "__main__":
    unittest.main()
