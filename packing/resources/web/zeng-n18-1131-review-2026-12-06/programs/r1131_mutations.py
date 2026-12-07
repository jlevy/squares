"""Test source standard-library witness verifiers under -O and targeted mutations."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

SOURCE_DIR = Path("/Volumes/spud-ext3/squares-intake-2026-12-06/sources/zeng-1131")
TMP_DIR = Path("/Volumes/spud-ext3/tmp/r1131_mut")
OUT_PATH = Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1131/"
    "packing/resources/web/zeng-n18-1131-review-2026-12-06/out/source-script-checks.json"
)


def run_py(script: Path, arg: Path, *, opt: bool = False) -> dict[str, Any]:
    cmd = [sys.executable, "-I"]
    if opt:
        cmd.append("-O")
    cmd.extend([str(script), str(arg)])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return {
        "returncode": proc.returncode,
        "stdout": proc.stdout.strip(),
        "stderr": proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "",
    }


def main() -> None:
    TMP_DIR.mkdir(parents=True, exist_ok=True)
    witness_path = SOURCE_DIR / "n18-14flat-wide-exact.json"
    orig_data = json.loads(witness_path.read_text(encoding="utf-8"))

    mut_overlap = json.loads(json.dumps(orig_data))
    for sq in mut_overlap["squares"]:
        if sq["name"] == "B":
            sq["center"][0] = ["2", "0"]
    mut_overlap_path = TMP_DIR / "mut_overlap.json"
    mut_overlap_path.write_text(json.dumps(mut_overlap), encoding="utf-8")

    mut_side = json.loads(json.dumps(orig_data))
    mut_side["side"] = ["349/100", "1/2"]
    mut_side_path = TMP_DIR / "mut_side.json"
    mut_side_path.write_text(json.dumps(mut_side), encoding="utf-8")

    results: dict[str, Any] = {}
    for name in ("n18_wide_exact.py", "n18_wide_support_check.py"):
        sp = SOURCE_DIR / name
        results[name] = {
            "normal": run_py(sp, witness_path, opt=False),
            "under_O": run_py(sp, witness_path, opt=True),
            "mut_overlap": run_py(sp, mut_overlap_path, opt=False),
            "mut_side": run_py(sp, mut_side_path, opt=False),
        }

    audit_src = (SOURCE_DIR / "n18_fifteen_audit.py").read_text(encoding="utf-8")
    controls_src = (SOURCE_DIR / "n18_fifteen_controls.py").read_text(encoding="utf-8")
    results["debug_guard_audit"] = {
        "n18_wide_exact_has_debug_guard": "__debug__"
        in (SOURCE_DIR / "n18_wide_exact.py").read_text(encoding="utf-8"),
        "n18_wide_support_check_has_debug_guard": "__debug__"
        in (SOURCE_DIR / "n18_wide_support_check.py").read_text(encoding="utf-8"),
        "n18_fifteen_audit_has_debug_guard": "__debug__" in audit_src,
        "n18_fifteen_audit_assert_count": audit_src.count("assert "),
        "n18_fifteen_controls_has_debug_guard": "__debug__" in controls_src,
        "n18_fifteen_controls_assert_count": controls_src.count("assert "),
    }

    OUT_PATH.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    sys.stdout.write(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
