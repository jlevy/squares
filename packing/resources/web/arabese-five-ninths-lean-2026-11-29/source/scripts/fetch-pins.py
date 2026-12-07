"""Materialize exact Git source pins in standard Lake locations using shallow fetches."""
import json
from pathlib import Path
import subprocess
import tempfile

project = Path(__file__).resolve().parents[1]
manifest = json.loads((project / "lake-manifest.json").read_text())
packages = project / manifest["packagesDir"]
packages.mkdir(parents=True, exist_ok=True)


def git(cwd, *args):
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


for item in manifest["packages"]:
    path = packages / item["name"]
    revision = item["rev"]
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=packages) as temp:
            work = Path(temp) / "repo"
            work.mkdir()
            git(work, "init", "--quiet")
            git(work, "remote", "add", "origin", item["url"])
            git(work, "fetch", "--quiet", "--depth=1", "--no-tags", "origin", revision)
            git(work, "checkout", "--quiet", "--detach", revision)
            work.rename(path)
    if git(path, "rev-parse", "HEAD") != revision or git(path, "status", "--porcelain", "--untracked-files=no"):
        raise SystemExit(f"Mismatch in {item['name']}. Use a fresh checkout.")
    print(item["name"], revision, flush=True)
