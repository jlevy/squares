"""Run the project's own checkers on the regularized bound at 72, for comparison only.

A line-for-line port of ``s4n72_project.sh``, the shell runner the review ran, whose text is
kept byte for byte as ``../frozen/s4n72_project.sh.txt``. It was ported after the review
because the repository allows no shell entry point outside ``resources/``. It takes the
same arguments, runs the same steps in the same order, and writes the same files under the
same names and formats: ``inputs.sha256`` as ``sha256sum`` writes it, one ``NAME.out`` and
``NAME.err`` per step, ``steps.txt`` lines ``NAME exit=N wall=X.Xs``, and
``worktree-status.txt``. It uses the standard library only.

Nothing here is this review's code except the wrapper s4n72_runmod.py, which lets the
project's modules run under ``python -I``. Every program it calls is the project's:
``packing-witness verify`` (sqpack.cli.witness) with both rational backends, on the run's
center-basis view and on this review's corners copy of the certificate (s4n72_corners.py),
devtools.check_rational_witness_independent, the batch's replay
(devtools.register_candidates ... check --replay), devtools.contraction_margin and
devtools.measure_identity, with the commands the batch README gives.

Usage::

    packing/.venv/bin/python -I s4n72_project.py PACKING_ROOT OUT_DIR
"""

from __future__ import annotations

import gzip
import hashlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

CERT = "cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert"
VIEW = (
    "cases/regularized_drawings/think-307l-2026-12-27/adopt-2026-12-27-n72-evand/n-072/"
    "view-solved.yaml.gz"
)
VERIFY = (
    "import sys; from sqpack.cli.witness import main; sys.argv=['packing-witness','verify',"
    "'--json','--rational-backend','{backend}',sys.argv[1]]; sys.exit(main())"
)


def tee(line: str, path: Path) -> None:
    """Print one line and append it to ``path``, as ``| tee -a`` does."""
    print(line, flush=True)
    with path.open("a") as f:
        f.write(line + "\n")


def step(w: Path, out: Path, name: str, *command: str) -> None:
    """Run one step from ``w`` into NAME.out and NAME.err; record its exit and wall time."""
    t0 = time.time()
    with (out / f"{name}.out").open("wb") as o, (out / f"{name}.err").open("wb") as e:
        rc = subprocess.run(command, cwd=w, stdout=o, stderr=e, check=False).returncode
    t1 = time.time()
    if rc < 0:  # killed by a signal: report it as the shell's $? does
        rc = 128 - rc
    tee(f"{name} exit={rc} wall={t1 - t0:.1f}s", out / "steps.txt")


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    w = Path(sys.argv[1]).resolve(strict=True)
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    out = out.resolve()
    here = Path(__file__).resolve().parent
    py = str(w / ".venv" / "bin" / "python")
    run = [py, "-I", str(here / "s4n72_runmod.py"), str(w)]

    # A plain copy of the retained solved view beside a copy of the witness schema, which
    # its softschema block names relatively.
    (out / "w").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(w / "witnesses" / "witness.schema.yaml", out / "w" / "witness.schema.yaml")
    view = out / "w" / "view-solved.yaml"
    with gzip.open(w / VIEW, "rb") as src, view.open("wb") as dst:
        shutil.copyfileobj(src, dst)
    # As ``sha256sum`` writes them: each file under the name it was given, relative to the
    # packing root or absolute.
    lines = [
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n"
        for name, path in ((CERT, w / CERT), (VIEW, w / VIEW), (str(view), view))
    ]
    (out / "inputs.sha256").write_text("".join(lines))

    (out / "steps.txt").write_text("")
    for backend in ("gmp", "fraction"):
        step(w, out, f"witness-verify-{backend}", py, "-I", "-c",
             VERIFY.format(backend=backend), str(view))
    # The independent checker reads corners witnesses only, so the center-basis view is
    # refused (kept as a record of that refusal); s4n72_corners.py writes the certificate's
    # corners.
    corners = out / "w" / "regularized-corners.yaml"
    step(w, out, "independent-center-basis", *run,
         "devtools.check_rational_witness_independent", str(view))
    step(w, out, "corners-copy", py, "-I", str(here / "s4n72_corners.py"), CERT, str(corners))
    step(w, out, "independent-corners", *run,
         "devtools.check_rational_witness_independent", str(corners))
    for backend in ("gmp", "fraction"):
        step(w, out, f"witness-verify-corners-{backend}", py, "-I", "-c",
             VERIFY.format(backend=backend), str(corners))
    step(w, out, "replay", *run, "devtools.register_candidates", "think-vaoh-2026-12-27",
         "check", "--replay")
    step(w, out, "contraction", *run, "devtools.contraction_margin", "--n", "72",
         "T-532=packet:bailey-1467-n72-upper-2026-12-26",
         "--against", f"regularized=evand-cert:{CERT}", "--out", str(out / "contraction.json"))
    step(w, out, "identity", *run, "devtools.measure_identity", "--n", "72",
         f"regularized=evand-cert:{CERT}", "T-532=packet:bailey-1467-n72-upper-2026-12-26",
         "--out", str(out / "identity.json"))
    status = subprocess.run(["git", "-C", str(w), "status", "--porcelain"],
                            stdout=subprocess.PIPE, check=True).stdout
    (out / "worktree-status.txt").write_bytes(status)
    changes = status.count(b"\n")  # as ``wc -l`` counts
    tee(f"worktree changes: {changes}", out / "steps.txt")


if __name__ == "__main__":
    main()
