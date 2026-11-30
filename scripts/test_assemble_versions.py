import json
import tempfile
import unittest
from pathlib import Path

from assemble_versions import assemble


class AssembleVersionsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.static = Path(self.temp.name)
        self.selected = [
            {"branch": "master", "path": "1.0", "version": "1.0.0"},
            {"branch": "develop", "path": "1.1", "version": "1.1.0-dev"},
        ]
        for item in self.selected:
            for language in ("de", "en"):
                page = self.static / "docs" / language / item["path"] / "manual" / "index.html"
                page.parent.mkdir(parents=True)
                page.write_text(item["branch"], encoding="utf-8")
            for kind in ("demo", "api"):
                page = self.static / kind / item["path"] / "index.html"
                page.parent.mkdir(parents=True)
                page.write_text(f'{kind}-{item["branch"]}', encoding="utf-8")

    def test_builds_version_metadata_aliases_and_legacy_redirects(self):
        assemble(self.static, self.selected)
        for language in ("de", "en"):
            root = self.static / "docs" / language
            metadata = json.loads((root / "versions.json").read_text())
            self.assertEqual(metadata["versions"], ["1.0.0|1.0", "1.1.0-dev|1.1"])
            self.assertEqual(metadata["symlinks"], {"latest": "1.0", "develop": "1.1"})
            for alias, branch in (("latest", "master"), ("develop", "develop")):
                self.assertEqual((root / alias / "manual/index.html").read_text(), branch)
                self.assertFalse((root / alias).is_symlink())
        for kind in ("demo", "api"):
            root = self.static / kind
            self.assertEqual((root / "1.0/index.html").read_text(), f"{kind}-master")
            self.assertEqual((root / "1.1/index.html").read_text(), f"{kind}-develop")
            self.assertEqual((root / "latest/index.html").read_text(), f"{kind}-master")
            self.assertEqual((root / "develop/index.html").read_text(), f"{kind}-develop")
            self.assertIn('location.replace("develop/" + location.search + location.hash)',
                          (root / "index.html").read_text())

    def test_missing_manual_fails(self):
        (self.static / "docs/de/1.1/manual/index.html").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "Missing manual for de/1.1"):
            assemble(self.static, self.selected)

    def test_missing_api_fails(self):
        (self.static / "api/1.0/index.html").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "Missing api for 1.0"):
            assemble(self.static, self.selected)


if __name__ == "__main__":
    unittest.main()
