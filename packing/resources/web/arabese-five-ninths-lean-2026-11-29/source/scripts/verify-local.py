"""Judge fresh Challenge and Solution exports with the pinned Palomar checker policy."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

PIPELINE = "351a8fde2398f75215fc3e4ada37061d0ef4f151"
ROOT = Path(__file__).resolve().parents[1]


def run(args, **kwargs):
    return subprocess.run(args, check=True, cwd=kwargs.pop("cwd", ROOT), **kwargs)


def output(args):
    return run(args, capture_output=True, text=True).stdout.strip()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pipeline", type=Path, help="pinned public PalomarSubmission checkout")
    parser.add_argument("--checker", type=Path, help="existing SHA-verified con-ron update")
    args = parser.parse_args()
    pipeline = args.pipeline.resolve()
    if output(["git", "-C", pipeline, "rev-parse", "HEAD"]) != PIPELINE:
        raise ValueError("Palomar verifier revision differs from the expected pin")
    if output(["git", "-C", pipeline, "status", "--porcelain", "--untracked-files=no"]):
        raise ValueError("Palomar verifier checkout has tracked modifications")
    sys.path.insert(0, str(pipeline))
    from scripts import verify_submission as verifier
    from scripts.checker_updates import materialize_checker, selected_revision
    from scripts.kernel_outcomes import con_ron_outcome

    toolchain = (ROOT / "lean-toolchain").read_text().strip()
    prefix = Path(output(["lean", "--print-prefix"])).resolve()
    if toolchain != "leanprover/lean4:v4.35.0" or "version 4.35.0," not in output(["lean", "--version"]):
        raise ValueError("Activate the pinned Lean toolchain")
    config = verifier.load_comparator_config(ROOT / "comparator.json")
    targets = verifier.comparator_export_targets(config, verifier.primitive_targets(prefix))
    print("Pipeline", PIPELINE, "toolchain", toolchain, flush=True)
    run(["lake", "build", "Challenge", "Solution"])
    run(["bash", "scripts/axioms.sh"])
    # Store temp exports on the project filesystem, away from small system tmpfs mounts.
    with tempfile.TemporaryDirectory(prefix="comparison-", dir=ROOT / ".lake") as temp:
        work = Path(temp).resolve()
        canonical = work / "canonical"
        canonical.mkdir()
        deps = json.loads((ROOT / "lake-manifest.json").read_text())["packages"]
        pkg = ROOT / ".lake/packages"
        paths = [pkg / p["name"] / ".lake/build/lib/lean" for p in deps]
        env = dict(os.environ, LEAN_PATH=os.pathsep.join(str(p) for p in paths))
        # This statement build has no project or Solution outputs on its import path.
        shutil.copyfile(ROOT / "Challenge.lean", canonical / "Challenge.lean")
        run([prefix / "bin/lean", "-o", "Challenge.olean", "Challenge.lean"], cwd=canonical, env=env)
        env["LEAN_PATH"] = str(canonical) + os.pathsep + env["LEAN_PATH"]
        for module in ("Challenge", "Solution"):
            file = work / (module + ".ndjson")
            command = [prefix / "bin/leanexport", module, "--", *targets]
            with file.open("wb") as stream:
                if module == "Challenge":
                    run(command, cwd=canonical, env=env, stdout=stream)
                else:
                    run(["lake", "env", *command], stdout=stream)
            print(module, "export bytes", file.stat().st_size, "sha256", sha(file), flush=True)
        private_config = work / "judge.json"
        config.pop("enable_nanoda", None)
        config["external_kernels"] = {"nanoda": [str(prefix / "bin/nanoda_bin")]}
        private_config.write_text(json.dumps(config))
        judge = work / "judge"
        judge.mkdir()
        command = [prefix / "bin/lake", "comparator", "--config", private_config,
                   "--challenge-from-export", work / "Challenge.ndjson",
                   "--solution-from-export", work / "Solution.ndjson"]
        if not Path("/run/user").is_dir():
            # Minimal containers may lack this standard mount point. Provide it
            # in an outer private namespace, retaining Comparator's own sandbox.
            command = ["bwrap", "--ro-bind", "/", "/", "--tmpfs", "/run", "--dir",
                       "/run/user", "--tmpfs", "/tmp", "--dev", "/dev", "--proc", "/proc",
                       "--ro-bind", prefix, prefix, "--ro-bind", work, work,
                       "--bind", judge, judge, "--setenv", "TMPDIR", "/tmp",
                       "--unshare-net", "--", *command]
        run(command, cwd=judge)
        print("Mandatory Comparator comparison, permitted axioms, Lean and NanoDa: accepted", flush=True)
        if args.checker:
            checker = args.checker.resolve()
        else:
            checker, _ = materialize_checker(toolchain, prefix / "bin/con-ron", work / "checker-update")
        revision = selected_revision(toolchain)
        if not revision or sha(checker) != revision["binary_sha256"]:
            raise ValueError("con-ron binary differs from Palomar checker policy")
        process = subprocess.run([checker, f"--jobs={verifier.CON_RON_JOBS}", "--verified", work / "Solution.ndjson"],
                                 cwd=judge, capture_output=True, text=True)
        result = con_ron_outcome(process.returncode, process.stdout, process.stderr)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        if result["status"] not in {"accepted", "declined"}:
            raise RuntimeError("con-ron rejected the proof or failed operationally")


if __name__ == "__main__":
    main()
