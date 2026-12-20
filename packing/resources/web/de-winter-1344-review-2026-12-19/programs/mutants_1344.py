"""Independent negative / mutant controls for #1344 under UBSan (-Wall -Wextra -fsanitize=undefined -O2)."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
from fractions import Fraction as Q
from pathlib import Path

WORK = Path("/Users/levy/wrk/github/squares-tmp/review-1344-n325-733-lb")
PKG = WORK / "repo" / "lower_bounds_dec19_area"
V2_BIN = WORK / "bin" / "v2_cover_ubsan"
LINE_BIN = WORK / "bin" / "line_check_ubsan"
ORIG_LINE_BIN = WORK / "bin" / "line_orig_ubsan"

sys.path.insert(0, str(PKG))
import inputs  # noqa: E402
import replay  # noqa: E402
from area import G, ceil  # noqa: E402


def load_row(n: int) -> dict:
    for fn in ("bounds.csv", "prior.csv"):
        with (PKG / fn).open() as f:
            for r in csv.DictReader(f):
                if int(r["n"]) == n:
                    return r
    raise KeyError(n)


def run_mutants() -> None:
    results = []

    # M1: Area density scaled by 99/100 on n=731 (root 0, stride 84)
    row731 = load_row(731)
    raw731 = (PKG / "data/731.txt").read_text().splitlines()
    vals = [str((int(x) * 99) // 100) for x in raw731[2].split()]
    tampered = ("\n".join([raw731[0], raw731[1], " ".join(vals)]) + "\n").encode()
    _, L, total, body_rows = inputs.prepare(tampered)
    _, alw_text = replay.budget(731, total)
    body = f"0 {ceil(G * L / 2)} {row731['levels']}\n" + body_rows + alw_text
    p = subprocess.run([str(V2_BIN), "0", "84"], input=body, text=True, capture_output=True)
    assert p.returncode == 1 and "Undecided root 0" in p.stderr, (p.returncode, p.stderr)
    results.append({"id": "1344-M1", "target": "v2src/cover.cpp (UBSan)", "mutation": "data/731.txt densities * 99/100", "exit_code": p.returncode, "stderr": p.stderr.strip(), "rejected": True})

    # M2: Area side length inflated (+0.5% on V) on n=731 (root 0, stride 84)
    hdr = list(map(int, raw731[0].split()))
    # Scale V and all knots z by 1005, S by 1000 -> L increases by +0.5%
    n0, V0, N0, S0, D0 = hdr
    z0 = list(map(int, raw731[1].split()))
    z_new = [x * 1005 for x in z0]
    tampered_side = (f"{n0} {V0*1005} {N0} {S0*1000} {D0}\n" + " ".join(map(str, z_new)) + "\n" + raw731[2] + "\n").encode()
    # Use a zero allowance schedule to test pure geometry rejection at inflated L
    _, L2, _, body_rows2 = inputs.prepare(tampered_side)
    body2 = f"0 {ceil(G * L2 / 2)} {row731['levels']}\n" + body_rows2 + "0 0\n"
    p2 = subprocess.run([str(V2_BIN), "0", "84"], input=body2, text=True, capture_output=True)
    assert p2.returncode == 1 and "Undecided root 0" in p2.stderr, (p2.returncode, p2.stderr)
    results.append({"id": "1344-M2", "target": "v2src/cover.cpp (UBSan)", "mutation": "data/731.txt side L * 1.005", "exit_code": p2.returncode, "stderr": p2.stderr.strip(), "rejected": True})

    # M3a: Budget breach via inflated base_credit on n=362 (smallest bounds.csv margin ~6.86e-5)
    row362 = load_row(362)
    orig_root = replay.ROOT
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        (tdir / "allowances").mkdir()
        alw362 = (PKG / "allowances/362.txt").read_text().splitlines()
        base0, cnt0 = map(int, alw362[0].split())
        alw362[0] = f"{base0 + 10**12} {cnt0}"
        (tdir / "allowances/362.txt").write_text("\n".join(alw362) + "\n")
        replay.ROOT = tdir
        try:
            replay.budget(362, Q(row362["mass"]))
            raise AssertionError("M3a unexpectedly accepted!")
        except ValueError as exc:
            assert "nonpositive proof margin" in str(exc)
            results.append({"id": "1344-M3a", "target": "replay.py:budget", "mutation": "allowances/362.txt base_credit + 10^12", "error": str(exc), "rejected": True})
        finally:
            replay.ROOT = orig_root

    # M3b: Broken allowance symmetry on n=731
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        (tdir / "allowances").mkdir()
        alw731 = (PKG / "allowances/731.txt").read_text().splitlines()
        # Find first off-diagonal entry and perturb it
        mutated = False
        for idx in range(1, len(alw731)):
            i, j, v = map(int, alw731[idx].split())
            if i != j:
                alw731[idx] = f"{i} {j} {v + 1}"
                mutated = True
                break
        assert mutated
        (tdir / "allowances/731.txt").write_text("\n".join(alw731) + "\n")
        replay.ROOT = tdir
        try:
            replay.budget(731, Q(row731["mass"]))
            raise AssertionError("M3b unexpectedly accepted!")
        except ValueError as exc:
            assert "asymmetric allowances" in str(exc)
            results.append({"id": "1344-M3b", "target": "replay.py:budget", "mutation": "allowances/731.txt off-diagonal +1", "error": str(exc), "rejected": True})
        finally:
            replay.ROOT = orig_root

    # M4: Line weights scaled by 99/100 on n=351 (both check.cpp and original.cpp under UBSan)
    params351 = (PKG / "lines/data/351/params").read_text().split()
    k, r, n, d, T, b = params351
    lines351 = (PKG / "lines/data/351/lines.txt").read_text().splitlines()
    scaled_lines = "\n".join(" ".join(str((int(x) * 99) // 100) for x in ln.split()) for ln in lines351) + "\n"
    with tempfile.TemporaryDirectory() as td:
        tf = Path(td) / "lines.txt"
        tf.write_text(scaled_lines)
        for label, exe in [("1344-M4a", LINE_BIN), ("1344-M4b", ORIG_LINE_BIN)]:
            pl = subprocess.run([str(exe), k, r, n, d, T, str(tf), "0", "64", b], text=True, capture_output=True)
            assert pl.returncode == 1 and "UNDECIDED" in pl.stderr, (label, pl.returncode, pl.stderr)
            results.append({"id": label, "target": f"{exe.name} (UBSan)", "mutation": "lines/data/351/lines.txt weights * 99/100", "exit_code": pl.returncode, "stderr": pl.stderr.strip(), "rejected": True})

    # M5: Line threshold raised by +500,000 on n=351
    T_high = str(int(T) + 500_000)
    p5 = subprocess.run([str(LINE_BIN), k, r, n, d, T_high, str(PKG / "lines/data/351/lines.txt"), "0", "64", b], text=True, capture_output=True)
    assert p5.returncode == 1 and "UNDECIDED" in p5.stderr, (p5.returncode, p5.stderr)
    results.append({"id": "1344-M5", "target": "lines/check.cpp (UBSan)", "mutation": "lines/data/351 threshold T + 500,000", "exit_code": p5.returncode, "stderr": p5.stderr.strip(), "rejected": True})

    # M6: Broken reflection symmetry in lines/data/351/lines.txt
    asym_lines = [ln.split() for ln in lines351]
    asym_lines[0][0] = str(int(asym_lines[0][0]) + 1)
    with tempfile.TemporaryDirectory() as td:
        tf = Path(td) / "lines_asym.txt"
        tf.write_text("\n".join(" ".join(row) for row in asym_lines) + "\n")
        p6 = subprocess.run([str(LINE_BIN), k, r, n, d, T, str(tf), "0", "64", b], text=True, capture_output=True)
        assert p6.returncode != 0, p6.returncode
        results.append({"id": "1344-M6", "target": "lines/check.cpp (UBSan)", "mutation": "lines/data/351/lines.txt [0][0] + 1 (broken symmetry)", "exit_code": p6.returncode, "stderr": p6.stderr.strip(), "rejected": True})

    (WORK / "mutants_1344_receipt.json").write_text(json.dumps({"all_rejected": True, "count": len(results), "mutants": results}, indent=2))
    print(f"ALL {len(results)}/{len(results)} NEGATIVE/MUTANT CONTROLS REJECTED!")
    for m in results:
        print(f"  {m['id']}: {m['target']} -> {m.get('exit_code', 'ValueError')} ({m.get('stderr') or m.get('error')})")


if __name__ == "__main__":
    run_mutants()
