"""tools/shared.py: an app owes a check until it confirms, and again when shared wording changes; a new date alone is not a change."""
import json, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SharedTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        shutil.copytree(ROOT / "src", self.repo / "src")
        shutil.copytree(ROOT / "tools", self.repo / "tools")
        apps = {"isopix": {"repo": "x/isopix", "confirmed": {}}, "minefield": {"repo": "x/minefield", "confirmed": {}},
                "server": {"repo": "x/server", "shared": ["rules"], "confirmed": {}}}
        (self.repo / "apps.json").write_text(json.dumps(apps))

    def run_tool(self, *args):
        return subprocess.run(["python3", "tools/shared.py", *args], cwd=self.repo, capture_output=True, text=True)

    def test_every_app_is_listed(self):
        apps = json.loads((ROOT / "apps.json").read_text())
        for policy in (ROOT / "src").glob("*/policy.md"):
            self.assertIn(policy.parent.name, apps)

    def test_owed_until_confirmed_and_again_after_a_change(self):
        out = self.run_tool("owed").stdout
        self.assertIn("isopix (x/isopix): has not confirmed src/_shared/rules.md, src/_shared/feedback.md", out)
        self.assertIn("server (x/server): has not confirmed src/_shared/rules.md", out)
        self.assertIn("minefield (x/minefield): nothing owed", out)
        self.assertEqual(self.run_tool("confirm", "isopix", "abc1234").returncode, 0)
        self.assertIn("nothing owed", self.run_tool("owed", "isopix").stdout)
        self.assertIn("has not confirmed", self.run_tool("owed", "server").stdout)
        rules = self.repo / "src/_shared/rules.md"
        text = rules.read_text()
        rules.write_text(text.replace("updated: ", "updated: 1", 1))
        self.assertIn("nothing owed", self.run_tool("owed", "isopix").stdout)
        rules.write_text(text + "\nOne more promise.\n")
        out = self.run_tool("owed", "isopix").stdout
        self.assertIn("rules.md", out)
        self.assertNotIn("feedback.md", out)

    def test_refuses_an_unknown_app_and_a_bad_sha(self):
        self.assertNotEqual(self.run_tool("owed", "nope").returncode, 0)
        self.assertNotEqual(self.run_tool("confirm", "isopix", "main").returncode, 0)


if __name__ == "__main__":
    unittest.main()
