"""site/verify.sh: the live pages match public/, stamped or not. A fake curl serves a folder, so nothing touches the network."""
import os, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
CSP = "default-src 'none'"
CURL = """#!/usr/bin/env bash
while [ $# -gt 0 ]; do
  case "$1" in -D) hdrs=$2; shift ;; -o) out=$2; shift ;; https://*) url=$1 ;; esac
  shift
done
path=${url#https://*/} path=${path%%\\?*}
case "$path" in ""|*/) path=${path}index.html ;; esac
printf 'HTTP/2 200\\r\\ncontent-security-policy: %s\\r\\n' "$LIVE_CSP" >"$hdrs"
cat "$LIVE/$path" >"$out"
"""


class VerifyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        tmp = Path(self.tmp.name)
        self.repo, self.live, self.bin = tmp / "privacy", tmp / "live", tmp / "bin"
        (self.repo / "site").mkdir(parents=True)
        shutil.copy(ROOT / "site" / "verify.sh", self.repo / "site")
        self.public = self.repo / "public"
        (self.public / ".well-known").mkdir(parents=True)
        (self.public / "_headers").write_text(f"/*\n  Content-Security-Policy: {CSP}\n")
        (self.public / ".well-known" / "security.txt").write_text("Expires: later\n")
        self.page = self.public / "index.html"
        self.page.write_text('<a href="/commit/BUILD_SHA">BUILD_SHA</a>\n')
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")
        self.sha = self.git("rev-parse", "HEAD")[:7]
        shutil.copytree(self.public, self.live)
        self.serve(self.sha)
        self.bin.mkdir()
        (self.bin / "curl").write_text(CURL)
        (self.bin / "curl").chmod(0o755)

    def git(self, *args):
        return subprocess.run([*GIT, *args], cwd=self.repo, capture_output=True, text=True, check=True).stdout.strip()

    def serve(self, sha):
        (self.live / "index.html").write_text(f'<a href="/commit/{sha}">{sha}</a>\n')

    def verify(self, csp=CSP):
        env = {**os.environ, "PATH": f"{self.bin}:{os.environ['PATH']}", "LIVE": str(self.live), "LIVE_CSP": csp, "VERIFY_NEED": "1", "VERIFY_BUDGET": "1"}
        return subprocess.run(["bash", "site/verify.sh"], cwd=self.repo, env=env, capture_output=True, text=True)

    def test_an_unstamped_checkout_of_the_deployed_commit_passes_and_stays_unstamped(self):
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"public/index.html (stamped {self.sha})", r.stdout)
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_a_stamped_checkout_passes_as_in_the_deploy(self):
        self.page.write_text(self.page.read_text().replace("BUILD_SHA", self.sha))
        r = self.verify()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("(stamped", r.stdout)

    def test_another_commit_live_fails(self):
        self.serve("0000000")
        self.assertEqual(self.verify().returncode, 1)

    def test_a_live_page_nobody_stamped_fails(self):
        self.serve("BUILD_SHA")
        self.assertEqual(self.verify().returncode, 1)

    def test_a_wrong_csp_fails(self):
        self.assertEqual(self.verify(csp="default-src *").returncode, 1)


if __name__ == "__main__":
    unittest.main()
