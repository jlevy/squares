"""Run every program of this review in order, from scratch, into OUT_DIR.

A line-for-line port of ``s4n72_run_all.sh``, the shell runner the review ran, whose text is
kept byte for byte as ``../frozen/s4n72_run_all.sh.txt``. It was ported after the review
because the repository allows no shell entry point outside ``resources/``. It takes the
same arguments, runs the same programs in the same order under ``python -I``, writes the
same files under the same names (one ``NAME.stdout`` per step, ``timings.txt`` lines in the
same format, ``selftest.json`` and ``receipts.json``), and stops at the first step that
fails, with its exit status, as ``set -e`` did. The one change is that the ``project`` step
runs ``s4n72_project.py``, the port of ``s4n72_project.sh``, under ``python -I`` where the
shell runner ran ``bash s4n72_project.sh``. It uses the standard library only.

Usage::

    packing/.venv/bin/python -I s4n72_run_all.py PACKING_ROOT REPO MAIN_REV HEAD_REV OUT_DIR

PACKING_ROOT is the pull request's packing/ directory (a worktree at HEAD_REV), and REPO a
clone holding MAIN_REV and HEAD_REV (for the record scan).
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path


def main() -> None:
    if len(sys.argv) != 6:
        raise SystemExit(__doc__)
    w = Path(sys.argv[1]).resolve(strict=True)
    repo, main_rev, head_rev = sys.argv[2], sys.argv[3], sys.argv[4]
    out = Path(sys.argv[5])
    out.mkdir(parents=True, exist_ok=True)
    out = out.resolve()
    here = Path(__file__).resolve().parent
    py = [str(w / ".venv" / "bin" / "python"), "-I"]
    cert = str(w / "cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert")
    t532 = str(w / "resources/web/bailey-1467-n72-upper-2026-12-26/source/n072/n072.cert.json")
    run = w / "cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand"
    run = run / "n-072"
    house = str(w / "witnesses/known-best/n-072.yaml")
    view = str(run / "view-solved.yaml.gz")
    kkt = str(run / "solve/witness.exact.txt")

    def prog(name: str) -> str:
        return str(here / name)

    def t(name: str, *command: str) -> None:
        """Run one step with its stdout in NAME.stdout; stop as ``set -e`` would."""
        t0 = time.time()
        with (out / f"{name}.stdout").open("wb") as stdout:
            rc = subprocess.run(command, stdout=stdout, check=False).returncode
        if rc:
            raise SystemExit(128 - rc if rc < 0 else rc)
        line = f"{name:<22} {time.time() - t0:6.1f}s wall"
        print(line, flush=True)
        with (out / "timings.txt").open("a") as f:
            f.write(line + "\n")

    (out / "timings.txt").write_text("")
    t("selftest", *py, prog("s4n72_verify.py"), "selftest")
    shutil.copyfile(out / "selftest.stdout", out / "selftest.json")
    t("verify-new", *py, prog("s4n72_verify.py"), "verify", "evand", cert,
      "--out", str(out / "verify-regularized-cert.json"))
    t("verify-view", *py, prog("s4n72_verify.py"), "verify", "center-basis", view,
      "--out", str(out / "verify-view-solved.json"))
    t("verify-t532", *py, prog("s4n72_verify.py"), "verify", "bailey-json", t532,
      "--out", str(out / "verify-t532-cert.json"))
    t("verify-house", *py, prog("s4n72_verify.py"), "verify", "center-basis", house,
      "--out", str(out / "verify-house-n072.json"))
    t("controls", *py, prog("s4n72_verify.py"), "controls", cert,
      "--out", str(out / "controls-regularized.json"))
    t("margin", *py, prog("s4n72_margin.py"), t532, cert, "--out", str(out / "margin.json"))
    t("identity", *py, prog("s4n72_identity.py"), t532, cert, view, kkt, house,
      "--out", str(out / "identity.json"))
    t("kkt", *py, prog("s4n72_kkt.py"), kkt, "--out", str(out / "kkt.json"))
    t("novelty", *py, prog("s4n72_novelty.py"), repo, main_rev, head_rev,
      "--out", str(out / "novelty.json"))
    t("project", *py, prog("s4n72_project.py"), str(w), str(out / "project"))
    m = w / "cases/register_candidates/think-vaoh-2026-12-27/measure"
    t("receipts", *py, prog("s4n72_receipts.py"), str(m / "contraction-n072.json"),
      str(out / "project" / "contraction.json"), str(m / "identity-n072.json"),
      str(out / "project" / "identity.json"))
    shutil.copyfile(out / "receipts.stdout", out / "receipts.json")
    shutil.rmtree(here / "__pycache__", ignore_errors=True)


if __name__ == "__main__":
    main()
