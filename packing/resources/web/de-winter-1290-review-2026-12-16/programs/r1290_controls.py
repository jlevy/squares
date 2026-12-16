"""Negative controls for issue 1290: every checker that accepted an original is shown a
mutant it must refuse.

Run only after every program below was read in full. The author's programs run from
mutated copies under `env -i`, in a network namespace without interfaces, with a wall cap.
Written after the checker freeze.

Usage: python -I r1290_controls.py SOURCE_EXTRACT CLEANROOM_BINARY WORK_DIR PYTHON OUT_JSON

SOURCE_EXTRACT holds `s94_proof/` and `lower_bounds_dec16/`. WORK_DIR must be new or empty.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path


def run(cmd: list[str], cwd: Path, tmp: Path, cap: int = 1500) -> dict[str, object]:
    full = ["env", "-i", "PATH=/usr/bin:/bin", f"TMPDIR={tmp}", "timeout", str(cap), "unshare", "-n", *cmd]
    t0 = time.perf_counter()
    p = subprocess.run(full, cwd=cwd, capture_output=True, text=True, check=False)
    return {
        "exit": p.returncode,
        "wall_s": round(time.perf_counter() - t0, 1),
        "stdout_tail": p.stdout.strip().splitlines()[-3:],
        "stderr_tail": [ln[:300] for ln in p.stderr.strip().splitlines()[-3:]],
        # What the checker itself said, as distinct from the driver's traceback.
        "checker_said": [
            ln[:300]
            for ln in p.stderr.splitlines()
            if ln.startswith(("FAIL", "Unresolved", "UNDECIDED")) or "Assertion" in ln or "rror:" in ln
        ][:4],
    }


def scale_rows(path: Path, num: int, den: int, skip_rows: int = 0, cols: slice | None = None) -> None:
    rows = path.read_text(encoding="ascii").splitlines()
    out = rows[:skip_rows]
    for row in rows[skip_rows:]:
        vals = [int(v) for v in row.split()]
        if cols is None:
            vals = [v * num // den for v in vals]
        out.append(" ".join(str(v) for v in vals))
    path.write_text("\n".join(out) + "\n", encoding="ascii")


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise SystemExit(f"{path.name}: expected exactly one {old!r}, found {text.count(old)}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def main() -> None:
    src, binary, work, py, out_path = (Path(a) for a in sys.argv[1:6])
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        raise SystemExit("WORK_DIR is not empty")
    tmp = work / "tmp"
    tmp.mkdir()
    results: dict[str, object] = {}

    def save() -> None:
        out_path.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")

    # Clean-room n = 94 checker: its own mutation flags, on the unchanged certificate.
    cert = src / "s94_proof" / "certificates"
    results["cleanroom_s94_lines_scaled_99_100"] = run(
        [str(binary), str(cert), "0", "1", "--scale-lines", "99", "100"], work, tmp)
    results["cleanroom_s94_threshold_raised_to_1"] = run(
        [str(binary), str(cert), "0", "1", "--threshold", "1000000000"], work, tmp)
    save()

    # The author's n = 94 checker on two mutated certificate folders.
    for name, edit in (("lines_scaled_99_100", "lines"), ("threshold_raised_to_1", "threshold")):
        folder = work / f"s94-{name}"
        shutil.copytree(src / "s94_proof", folder)
        if edit == "lines":
            scale_rows(folder / "certificates" / "lines.txt", 99, 100)
        else:
            replace_once(folder / "certificates" / "points.txt", "35 999960000\n", "35 1000000000\n")
        results[f"author_s94_{name}"] = run([str(py), "-I", "-B", "check.py", "--jobs", "2"], folder, tmp)
        save()
    # The author's own twelve rejection tests for the same checker.
    folder = work / "s94-own-tests"
    shutil.copytree(src / "s94_proof", folder)
    results["author_s94_own_rejection_tests"] = run([str(py), "-I", "-B", "tests/run_tests.py"], folder, tmp)
    save()

    lb = src / "lower_bounds_dec16"
    # The author's k = 12..31 geometry checker: line masses scaled, and the thresholds raised.
    for name in ("masses_scaled_99_100", "thresholds_raised"):
        folder = work / f"k6-{name}"
        shutil.copytree(lb / "analytical" / "eighteen", folder)
        if name == "masses_scaled_99_100":
            replace_once(folder / "check.cpp", "            val[i][j] = v;\n", "            v = v / 100 * 99;\n            val[i][j] = v;\n")
            replace_once(
                folder / "check.cpp",
                "    assert(total == (k == 15 ? 103646837526LL : k == 13 ? 80446835198LL : 68881656694LL));\n",
                "",
            )
        else:
            replace_once(folder / "check.cpp", "base = wall ? 999970000 : 999475000;", "base = wall ? 1001970000 : 1001475000;")
        results[f"author_k12_31_{name}"] = run([str(py), "-I", "-B", "verify.py"], folder, tmp)
        save()

    # The author's n = 115 checker.
    for name in ("masses_scaled_99_100", "threshold_raised"):
        folder = work / f"s115-{name}"
        shutil.copytree(lb / "eleven", folder)
        if name == "masses_scaled_99_100":
            replace_once(folder / "check.cpp", "            val[i][j] = v;\n", "            v = v / 100 * 99;\n            val[i][j] = v;\n")
            replace_once(folder / "check.cpp", "    assert(k == 11 && 2 * total == 114999519768LL);\n", "")
            replace_once(folder / "check.cpp", "            assert(val[i][j] == val[110-i][j]);\n", "")
            replace_once(folder / "check.cpp", "            assert(val[i][j] == val[i][109-j]);\n", "")
        else:
            replace_once(folder / "check.cpp", "if (!root(x, y, a, G, lower, md) || lower < G)", "if (!root(x, y, a, G + 2000000, lower, md) || lower < G + 2000000)")
        results[f"author_s115_{name}"] = run([str(py), "-I", "-B", "verify.py"], folder, tmp)
        save()

    # The author's shortened-board checker at n = 75: line weights scaled, and the board
    # lengthened from 8.987 to 8.992 with the certificate unchanged.
    for name in ("lines_scaled_99_100", "board_side_raised_to_8_992"):
        folder = work / f"s75-{name}"
        shutil.copytree(lb / "analytical" / "shifted", folder)
        if name == "lines_scaled_99_100":
            scale_rows(folder / "75" / "lines.txt", 99, 100)
        else:
            replace_once(folder / "verify.py", "CASES = {75: (9, 13000000), 114: (11, 49900000)}", "CASES = {75: (9, 8000000), 114: (11, 49900000)}")
        results[f"author_s75_{name}"] = run([str(py), "-I", "-B", "verify.py", "75"], folder, tmp)
        save()

    refused = {k: (isinstance(v, dict) and v["exit"] not in (0, 124)) for k, v in results.items() if k != "author_s94_own_rejection_tests"}
    own = results["author_s94_own_rejection_tests"]
    results["summary"] = {
        "mutants": len(refused),
        "mutants_refused": sum(refused.values()),
        "not_refused": sorted(k for k, ok in refused.items() if not ok),
        "author_own_tests_pass": isinstance(own, dict) and own["exit"] == 0,
    }
    save()
    sys.stdout.write(json.dumps(results["summary"]) + "\n")


if __name__ == "__main__":
    main()
