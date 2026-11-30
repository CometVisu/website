import contextlib
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from select_docs_branches import select_branches


class SelectDocsBranchesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "source"
        self.checkout = Path(self.temp.name) / "checkout"
        self.source.mkdir()
        self.run_git(self.source, "init", "-q")
        self.run_git(self.source, "config", "user.name", "Test")
        self.run_git(self.source, "config", "user.email", "test@example.invalid")
        self.commit_branch("master", "1.0.0")
        self.commit_branch("develop", "1.1.0-dev")
        self.commit_branch("release-1.0", "1.0.1")
        self.commit_branch("release-1.2", "1.2.0")
        subprocess.run(["git", "clone", "-q", str(self.source), str(self.checkout)], check=True)

    @staticmethod
    def run_git(repo, *args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()

    def commit_branch(self, branch, version):
        self.run_git(self.source, "checkout", "-q", "-B", branch)
        (self.source / "package.json").write_text(json.dumps({"version": version}), encoding="utf-8")
        self.run_git(self.source, "add", "package.json")
        self.run_git(self.source, "commit", "-q", "--allow-empty", "-m", version)

    def test_selects_current_heads_and_master_wins_collision(self):
        self.commit_branch("develop", "1.1.1-dev")
        with contextlib.redirect_stderr(io.StringIO()):
            selected = select_branches(
                self.checkout, ["release-1.0", "develop", "release-1.2", "master"]
            )
        self.assertEqual([(item["branch"], item["path"]) for item in selected],
                         [("master", "1.0"), ("develop", "1.1"), ("release-1.2", "1.2")])
        self.assertEqual(selected[1]["sha"], self.run_git(self.source, "rev-parse", "develop"))
        self.assertEqual(selected[1]["version"], "1.1.1-dev")

    def test_rejects_old_release_and_duplicate_version(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            select_branches(self.checkout, ["master", "develop", "release-0.12"])
        self.commit_branch("release-1.2", "1.1.2")
        with self.assertRaisesRegex(ValueError, "both target 1.1"):
            select_branches(self.checkout, ["master", "develop", "release-1.2"])

    def test_missing_branch_fails(self):
        with self.assertRaises(subprocess.CalledProcessError):
            select_branches(self.checkout, ["master", "develop", "release-1.9"])


if __name__ == "__main__":
    unittest.main()
