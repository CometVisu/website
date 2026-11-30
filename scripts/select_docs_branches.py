import json
import re
import subprocess
import sys
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True
    ).strip()


def select_branches(repo, branches):
    if not isinstance(branches, list) or not all(isinstance(b, str) for b in branches):
        raise ValueError("The documentation branch list must contain strings")
    if len(set(branches)) != len(branches) or not {"master", "develop"} <= set(branches):
        raise ValueError("The branch list must contain master and develop exactly once")
    for branch in branches:
        if branch not in ("master", "develop") and not re.fullmatch(r"release-1\.\d+", branch):
            raise ValueError(f"Unsupported documentation branch: {branch}")

    selected = []
    for branch in ["master", "develop", *(b for b in branches if b not in ("master", "develop"))]:
        git(repo, "fetch", "--no-tags", "--depth=1", "origin", f"refs/heads/{branch}")
        sha = git(repo, "rev-parse", "FETCH_HEAD^{commit}")
        package = json.loads(git(repo, "show", f"{sha}:package.json"))
        version = package["version"]
        match = re.fullmatch(r"(\d+\.\d+)\.\d+.*", version)
        if not match:
            raise ValueError(f"Invalid documentation version for {branch}: {version}")
        path = match.group(1)
        previous = next((item for item in selected if item["path"] == path), None)
        if previous:
            if branch.startswith("release-") and previous["branch"] == "master":
                print(f"Skipping {branch}: master already provides {path}", file=sys.stderr)
                continue
            raise ValueError(f"Branches {previous['branch']} and {branch} both target {path}")
        selected.append({"branch": branch, "sha": sha, "path": path, "version": version})
    return selected


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: select_docs_branches.py <git-repository> <branch-list.json>")
    branches = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    selected = select_branches(Path(sys.argv[1]), branches)
    print(json.dumps({"include": selected}, separators=(",", ":")))


if __name__ == "__main__":
    main()
