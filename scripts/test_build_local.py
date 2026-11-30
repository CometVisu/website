import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_local


class BuildLocalTest(unittest.TestCase):
    def test_builds_and_reuses_each_branch_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            scripts = root / "scripts"
            scripts.mkdir()
            (scripts / "docs-branches.json").write_text('["master", "develop"]')
            (scripts / "build_branch.sh").write_text("build")
            selected = [
                {"branch": "master", "sha": "a" * 40, "path": "1.0", "version": "1.0.0"},
                {"branch": "develop", "sha": "b" * 40, "path": "1.1", "version": "1.1.0-dev"},
            ]
            builds = []

            def fake_run(*args, **kwargs):
                if args[:2] == ("git", "init"):
                    Path(args[2]).mkdir(parents=True)
                elif args[0] == "bash":
                    _, _, _, output, branch, version = args
                    builds.append(branch)
                    for directory in (f"docs/de/{version}/manual", f"docs/en/{version}/manual",
                                      f"demo/{version}", f"api/{version}"):
                        index = Path(output) / directory / "index.html"
                        index.parent.mkdir(parents=True)
                        index.write_text(branch)

            with patch.object(build_local, "ROOT", root), \
                 patch.object(build_local, "BUILD", root / ".build"), \
                 patch.object(build_local, "select_branches", return_value=selected), \
                 patch.object(build_local, "run", side_effect=fake_run), \
                 patch("sys.argv", ["build_local.py"]):
                build_local.main()
                build_local.main()

            self.assertEqual(builds, ["master", "develop"])
            self.assertEqual((root / "static/demo/latest/index.html").read_text(), "master")
            self.assertEqual((root / "static/api/develop/index.html").read_text(), "develop")
            versions = json.loads((root / "static/docs/en/versions.json").read_text())
            self.assertEqual(versions["versions"], ["1.0.0|1.0", "1.1.0-dev|1.1"])


if __name__ == "__main__":
    unittest.main()
