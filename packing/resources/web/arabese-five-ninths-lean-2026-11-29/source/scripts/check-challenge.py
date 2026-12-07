"""Audit the full imported environment of Challenge with the pinned Palomar verifier."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PIPELINE = "351a8fde2398f75215fc3e4ada37061d0ef4f151"


def output(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pipeline", type=Path)
    args = parser.parse_args()
    pipeline = args.pipeline.resolve()
    assert output("git", "rev-parse", "HEAD", cwd=pipeline) == PIPELINE
    assert not output("git", "status", "--porcelain", "--untracked-files=no", cwd=pipeline)
    sys.path.insert(0, str(pipeline))
    from scripts import verify_submission as verifier

    prefix = Path(output("lean", "--print-prefix")).resolve()
    roots = list(dict.fromkeys([Path(x).resolve() for x in
        output("lake", "env", "printenv", "LEAN_SRC_PATH").split(os.pathsep) if x]
        + [prefix / "src/lean", prefix / "src/lean/lake"]))
    with tempfile.TemporaryDirectory() as temp:
        probe = Path(temp) / "ReadClosure.lean"
        probe.write_text('import Challenge\n\nrun_cmd do\n  for m in (← Lean.getEnv).allImportedModuleNames do\n    IO.println s!"MODULE {m}"\n')
        names = output("lake", "env", "lean", probe).splitlines()
    paths = []
    for line in names:
        assert line.startswith("MODULE "), line
        name = line.removeprefix("MODULE ")
        if name == "Challenge":
            continue
        rel = Path(*name.split(".")).with_suffix(".lean")
        matches = [r / rel for r in roots if (r / rel).is_file()]
        if len(set(matches)) != 1:
            raise ValueError(f"Ambiguous or missing source for {name}: {matches}")
        paths.append(matches[0])

    official, _ = verifier.allowed_roots()
    rule = next(r for r in official if r["repository"] == "leanprover-community/mathlib4")
    assert rule["include_semver_release_tags"] and rule["include_pinned_manifest_closure"]
    packages = ROOT / ".lake/packages"
    mathlib = packages / "mathlib"
    actual = {a["name"]: a for a in verifier.manifest_packages(ROOT)}
    revision = output("git", "rev-parse", "HEAD", cwd=mathlib)
    tag = output("git", "ls-remote", "https://github.com/" + rule["repository"], "refs/tags/v4.35.0")
    assert revision == tag.split()[0] == actual["mathlib"]["revision"]
    allowed = {"mathlib": (rule["repository"], rule["trust_level"])}
    for dep in verifier.manifest_packages(mathlib):
        name = dep["name"]
        assert dep["revision"] == actual[name]["revision"] == output("git", "rev-parse", "HEAD", cwd=packages / name)
        assert dep["repository"] == actual[name]["repository"]
        allowed[name] = allowed["mathlib"]
    assert set(allowed) == set(actual)
    report = verifier.audit_challenge_sources(ROOT, checkout=ROOT, dependency_sources=paths,
        lean_prefix=prefix, allowlist=allowed, writable_directories=[])
    assert not report["untrusted_sources"] and report["trust_level"] == "high"
    report.update(source="Challenge.lean", mathlib=revision, pipeline=PIPELINE,
                  core_sources=sum(p.is_relative_to(prefix) for p in paths))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
