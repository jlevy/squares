"""De Winter's own weight audit, run on the three certificates of issues 1523 and 1524.

By lane-r1523. The issues say the reporter's files passed "his exact weight audit"
(`verify.audit`). That function, `audit(row)` of the retained verify.py, reads
`witnesses/<n>.txt` under the folder of verify.py and one row of bounds.csv, and the
script's own entry point first checks the folder's SHA256SUMS, so it cannot be pointed
at another file from the command line. This program loads the retained verify.py as a
module without running its main, sets its ROOT to a temporary folder that holds the
certificate as `witnesses/<n>.txt`, and calls `audit` with the row the issue implies
(n, the stated side, and the bound main holds as `previous`). The function is de
Winter's, unmodified; only the folder it reads is replaced. It is then called on a copy
with one density set to -1, the damage the issues describe, which it must refuse.

Usage: r1523_audit.py DATA_DIR REPO OUT_JSON
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

DW = "packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines"
VERIFY_SHA256 = "1d7928a565c08d4c9ba13d0624400229839825ec256f0a4d01919bcd99cd9331"  # its line in SHA256SUMS
ROWS = {
    "53": {"n": "53", "side": "7.67612", "previous": "7.67599426"},
    "54": {"n": "54", "side": "7.73885132", "previous": "7.73856132"},
    "54b": {"n": "54", "side": "7.73886132", "previous": "7.73856132"},
}


def main() -> None:
    data, repo, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    source = repo / DW / "verify.py"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == VERIFY_SHA256
    spec = importlib.util.spec_from_file_location("dw_verify", source)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # defines the functions; main() runs only as a script
    out = {"verify_py_sha256": VERIFY_SHA256}
    for label, row in ROWS.items():
        n = int(row["n"])
        text = (data / f"{label}.txt").read_text(encoding="ascii")
        with tempfile.TemporaryDirectory() as tmp:
            mod.ROOT = Path(tmp)
            (Path(tmp) / "witnesses").mkdir()
            target = Path(tmp) / "witnesses" / f"{n}.txt"
            target.write_text(text, encoding="ascii")
            cost, threshold = mod.audit(row)
            lines = text.splitlines()
            first = lines[3].split()
            first[0] = "-1"
            lines[3] = " ".join(first)
            target.write_text("\n".join(lines) + "\n", encoding="ascii")
            try:
                mod.audit(row)
                damaged = "ACCEPTED"
            except SystemExit as stop:
                damaged = str(stop)
        out[label] = {"cost": cost, "threshold": threshold, "n_times_threshold": n * threshold,
                       "margin": n * threshold - cost, "damaged_copy": damaged}
        print(f"{label}: audit returns cost {cost}, T {threshold}; n T - cost = {n * threshold - cost}; damaged copy: {damaged}")
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
