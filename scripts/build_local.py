import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from assemble_versions import assemble
from select_docs_branches import select_branches


ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / ".build"
REPOSITORY = os.environ.get("COMETVISU_REPOSITORY", "https://github.com/CometVisu/CometVisu.git")


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def main():
    if len(sys.argv) > 2:
        raise SystemExit("Usage: build_local.py [static-directory]")
    static = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else ROOT / "static"
    BUILD.mkdir(exist_ok=True)
    repository = BUILD / "repository"
    if not repository.exists():
        run("git", "init", str(repository))
    run("git", "-C", str(repository), "config", "--local", "remote.origin.url", REPOSITORY)
    run("git", "-C", str(repository), "config", "--local", "remote.origin.fetch",
        "+refs/heads/*:refs/remotes/origin/*")

    branches = json.loads((ROOT / "scripts/docs-branches.json").read_text(encoding="utf-8"))
    selected = select_branches(repository, branches)
    build_script = ROOT / "scripts/build_branch.sh"
    build_hash = hashlib.sha256(build_script.read_bytes()).hexdigest()[:16]
    cache = BUILD / "cache"
    cache.mkdir(exist_ok=True)

    for item in selected:
        key = f'{item["branch"]}-{item["sha"]}-{build_hash}'
        cached = cache / key
        if not (cached / ".complete").is_file():
            with tempfile.TemporaryDirectory(prefix="cometvisu-build-", dir=BUILD) as temp:
                temp = Path(temp)
                checkout = temp / "checkout"
                output = temp / "static"
                run("git", "init", str(checkout))
                run("git", "-C", str(checkout), "fetch", "--depth=1", str(repository), item["sha"])
                run("git", "-C", str(checkout), "checkout", "--detach", "FETCH_HEAD")
                run("git", "-C", str(checkout), "submodule", "update", "--init", "--recursive")
                venv = temp / "venv"
                run(sys.executable, "-m", "venv", str(venv))
                run(str(venv / "bin/pip"), "install", "-r", str(checkout / "utils/requirements.txt"))
                run("npm", "ci", cwd=checkout)
                env = os.environ.copy()
                env["PATH"] = str(venv / "bin") + os.pathsep + env["PATH"]
                run("bash", str(build_script), str(checkout), str(output), item["branch"], item["path"], env=env)
                (output / ".complete").touch()
                if cached.exists():
                    shutil.rmtree(cached)
                output.rename(cached)
        else:
            print(f'Using cached build for {item["branch"]} ({item["sha"]})', flush=True)

    with tempfile.TemporaryDirectory(prefix="cometvisu-output-", dir=BUILD) as temp:
        output = Path(temp)
        for item in selected:
            cached = cache / f'{item["branch"]}-{item["sha"]}-{build_hash}'
            for kind, path in (("docs/de", item["path"]), ("docs/en", item["path"]),
                               ("demo", item["path"]), ("api", item["path"])):
                source = cached / kind / path
                target = output / kind / path
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(source, target)
        assemble(output, selected)
        static.mkdir(parents=True, exist_ok=True)
        for kind in ("docs", "demo", "api"):
            target = static / kind
            if target.is_symlink() or target.is_file():
                target.unlink()
            elif target.exists():
                shutil.rmtree(target)
            shutil.move(str(output / kind), str(target))


if __name__ == "__main__":
    main()
