import json
import shutil
import sys
from pathlib import Path

from fix_docs_navigation import fix_documentation_tree


def assemble(static, selected):
    branches = {item["branch"]: item for item in selected}
    aliases = {"latest": branches["master"]["path"], "develop": branches["develop"]["path"]}
    versions = [
        f'{item["version"]}|{item["path"]}'
        for item in sorted(selected, key=lambda item: tuple(map(int, item["path"].split("."))))
    ]

    for language in ("de", "en"):
        root = static / "docs" / language
        for item in selected:
            if not (root / item["path"] / "manual" / "index.html").is_file():
                raise FileNotFoundError(f"Missing manual for {language}/{item['path']}")
        for alias, target in aliases.items():
            (root / alias).symlink_to(target, target_is_directory=True)
        (root / "versions.json").write_text(
            json.dumps({"versions": versions, "symlinks": aliases}), encoding="utf-8"
        )

    fix_documentation_tree(static / "docs")

    for language in ("de", "en"):
        root = static / "docs" / language
        for alias, target in aliases.items():
            (root / alias).unlink()
            shutil.copytree(root / target, root / alias)

    for kind in ("demo", "api"):
        root = static / kind
        for item in selected:
            if not (root / item["path"] / "index.html").is_file():
                raise FileNotFoundError(f"Missing {kind} for {item['path']}")
        for alias, target in aliases.items():
            shutil.copytree(root / target, root / alias)
        (root / "index.html").write_text(
            '<!doctype html><meta charset="utf-8">'
            '<script>location.replace("develop/" + location.search + location.hash)</script>'
            '<a href="develop/">Continue</a>\n',
            encoding="utf-8",
        )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: assemble_versions.py <static-directory> <matrix-json>")
    assemble(Path(sys.argv[1]), json.loads(sys.argv[2])["include"])
