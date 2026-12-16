"""Second-kernel pass over obstruction modules built here, for the review of issue 1293.

This lane's own program. For each `Mask` module the replay log shows built, it exports the
module's theorem `covered<mask>` (for all i in its list, Excluded i) with everything under it
using the toolchain's leanexport, and checks the export with nanoda_bin, permitting only
propext, Classical.choice and Quot.sound. One module at a time, 30-minute cap each, under
`env -i` and `unshare -n`. The export is deleted after its digest is taken.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

S = Path("/SCRATCH")
TOOL = S / "lean-home/.elan/toolchains/leanprover--lean4---v4.36.0/bin"
OUT = S / "r1293/build"
WORK = S / "r1293/nanoda"
V = "ConjectureLab.Pack18.Verified."
LEAN_PATH = (WORK / "LEAN_PATH.txt").read_text().strip()


def run(cmd: list[str], env: dict[str, str], stdout, cap: float) -> tuple[int, float]:
    t0 = time.time()
    try:
        rc = subprocess.run(["unshare", "-n", "--", *cmd], env=env, stdout=stdout,
                            stderr=subprocess.PIPE, timeout=cap).returncode
    except subprocess.TimeoutExpired:
        rc = -9
    return rc, time.time() - t0


def main() -> int:
    deadline = time.time() + float(sys.argv[1]) * 60
    log = OUT / "second-kernel-log.jsonl"
    while time.time() < deadline and not (OUT / "STOP3").exists():
        done = {json.loads(x)["module"] for x in log.read_text().splitlines()} if log.exists() else set()
        built = [json.loads(x) for x in (OUT / "replay-log.jsonl").read_text().splitlines()]
        todo = [r["module"] for r in built if r["module"].startswith(V + "Mask") and r["rc"] == 0
                and r["module"] not in done]
        if not todo:
            time.sleep(20)
            continue
        m = todo[0]
        mask = m[len(V) + 4:]
        const = f"{V}covered{mask}"
        exp = WORK / f"mask{mask}.export"
        with open(exp, "wb") as fh:
            rc1, s1 = run([str(TOOL / "leanexport"), m, "--", const],
                          {"PATH": f"{TOOL}:/usr/bin:/bin", "HOME": str(S / "lean-home"),
                           "LEAN_PATH": LEAN_PATH}, fh, 600)
        size = exp.stat().st_size
        h = hashlib.sha256()
        with open(exp, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        cfg = WORK / f"mask{mask}.json"
        cfg.write_text(json.dumps({
            "export_file_path": str(exp), "use_stdin": False,
            "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
            "unpermitted_axiom_hard_error": True, "nat_extension": True, "string_extension": True,
            "pp_declars": [const], "pp_to_stdout": True, "print_success_message": True}, indent=1))
        rc2, s2, last = -1, 0.0, ""
        if rc1 == 0:
            with open(WORK / f"mask{mask}.out", "wb") as fh:
                rc2, s2 = run([str(TOOL / "nanoda_bin"), str(cfg)], {"PATH": "/usr/bin:/bin"}, fh, 1800)
            last = (WORK / f"mask{mask}.out").read_text().strip().splitlines()[-1]
        exp.unlink()
        with open(log, "a") as fh:
            fh.write(json.dumps({"module": m, "constant": const, "export_rc": rc1,
                                 "export_seconds": round(s1, 1), "export_bytes": size,
                                 "export_sha256": h.hexdigest(), "nanoda_rc": rc2,
                                 "nanoda_seconds": round(s2, 1), "last_line": last}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
