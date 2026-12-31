"""Negative controls on the three certificates of issues 1523 and 1524, by lane-r1523.

Each control is a damaged copy of a certificate, built here from the pinned file. It is
given to the retained check.cpp (2 threads) and to the retained cross.cpp (its 32 parts,
two at a time, stopped at the first part that refuses). A control is REFUSED when the
program exits non-zero and prints no PASS line. Every run has an empty environment and
no network.

For every control this program first recomputes, with its own integers, what the damage
does to the counting inequality (C, n T, the margin), so that a refusal can be read as
"the total no longer fits" (the programs' assertion) or "some square is not covered"
(UNDECIDED).

The controls, per certificate:
  weight_up_to_margin_zero       one density raised by one unit, chosen so that C = n T
  weight_up_to_margin_negative   one density raised by the least amount that gives C > n T
  knot_moved_one_unit            one knot moved by one unit of 1/G, its mirror image left
  height_moved_mirrored_0.001    the heaviest movable height and its mirror image moved 10^6 units inward
  height_moved_mirrored_1e-6     the same height and its mirror image moved 10^3 units
  height_moved_mirrored_1_unit   the same height and its mirror image moved one unit
  side_header_plus_1, _plus_2    the side in the header raised, nothing else
  side_raised_one_claim_unit     the side raised by one unit of the claim's last decimal, the upper half
                                 of the heights and knots moved with it (the middle segment stretched)
  side_raised_2_units            the same by 2 units of 1/G, the least the format allows
  heaviest_line_3pct_lighter, threshold_up_0.1pct, one_square_fewer, threshold_minus_1
                                 the four cases of de Winter's tests/damage.py
  inner_segment_emptied          the heaviest segment on a height more than two units from
                                 the walls, set to zero
  one_weight_minus_1             the damage the issues report: one density set to -1

It also measures how sharp the coverage is, with check.cpp alone: the largest d for which
the certificate still passes with threshold T + d and the same weights (bisection; a run
that neither passes nor refuses within the time limit counts as not passing). cross.cpp
is then run once at that largest threshold.

With --baseline it runs only that measurement, on de Winter's own certificates at 53 and
54 as main retains them, so that the room the new certificates leave can be set beside
the room of the certificates the checker was reviewed on.

Usage: r1523_controls.py DATA_DIR BUILD_DIR WORK_DIR OUT_JSON
       r1523_controls.py --baseline REPO BUILD_DIR WORK_DIR OUT_JSON
"""

from __future__ import annotations

import json
import re
import resource
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

G = 10**9
PARTS = 32
CLAIM_UNIT = {"53": 10**4, "54": 10, "54b": 10}  # one unit of the last decimal of 7.67612, 7.73885132 and 7.73886132
Rows = list[list[int]]


def cpu() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def sealed(cmd: list[str], timeout: float | None = None) -> tuple[int | None, str, str]:
    try:
        p = subprocess.run(["env", "-i", "unshare", "-n", *cmd], capture_output=True, text=True, check=False, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, "", "timeout"
    return p.returncode, p.stdout, p.stderr


def says(out: str, err: str) -> str:
    """The first line a program printed, or the assertion that stopped it, without the path."""
    m = re.search(r"(\w+\.cpp):(\d+):.*Assertion `(.*)' failed", err)
    if m:
        return f"assertion at {m.group(1)}:{m.group(2)}: {m.group(3)[:110]}"
    lines = out.strip().splitlines() or err.strip().splitlines()
    return lines[0][:160] if lines else ""


def audit(rows: Rows) -> dict[str, Any]:
    """The counting inequality of a (possibly damaged) file, or why it cannot be formed."""
    n, g, side, t, h, k = rows[0]
    ys, ks, table = rows[1], rows[2], rows[3:]
    a, b = (h + 1) // 2, (k + 1) // 2
    notes = []
    if g != G:
        notes.append("G")
    if side % 2:
        notes.append("odd side")
    if len(ys) != h or len(ks) != k + 1 or len(table) != a or any(len(r) != b for r in table):
        notes.append("shape")
        return {"format": notes}
    if any(p >= q for p, q in zip(ys, ys[1:])) or any(p >= q for p, q in zip(ks, ks[1:])):
        notes.append("order")
    if any(p + q != side for p, q in zip(ys, reversed(ys))) or any(p + q != side for p, q in zip(ks, reversed(ks))):
        notes.append("symmetry")
    if ks[0] != 0 or ks[-1] != side:
        notes.append("knots do not span the side")
    if min(x for r in table for x in r) < 0:
        notes.append("negative density")
    cost = 0
    for i in range(h):
        r = table[min(i, h - 1 - i)]
        for j in range(k):
            cost += 2 * (-(-r[min(j, k - 1 - j)] * (ks[j + 1] - ks[j]) // G))
    return {"format": notes or "well formed", "C": cost, "nT": n * t, "margin": n * t - cost}


def write(path: Path, rows: Rows) -> None:
    path.write_text("\n".join(" ".join(map(str, r)) for r in rows) + "\n", encoding="ascii")


def copy(rows: Rows) -> Rows:
    return [list(r) for r in rows]


def controls(label: str, rows: Rows) -> dict[str, Rows]:
    n, _, side, t, h, k = rows[0]
    a, b = (h + 1) // 2, (k + 1) // 2
    base = audit(rows)
    margin = base["margin"]
    out: dict[str, Rows] = {}

    # One density raised: the least change that brings the margin to zero, and below zero.
    def raised(i: int, j: int, d: int) -> int:
        """The margin after density (i, j) of the folded table is raised by d."""
        length = rows[2][j + 1] - rows[2][j]
        w = rows[3 + i][j]
        copies = (1 if 2 * i == h - 1 else 2) * (1 if 2 * j == k - 1 else 2)
        return margin - 2 * copies * (-(-(w + d) * length // G) - -(-w * length // G))

    zero = negative = None
    for d in range(1, 400):
        for i in range(a):
            for j in range(b):
                got = raised(i, j, d)
                if zero is None and got == 0:
                    zero = (i, j, d)
                if negative is None and got < 0:
                    negative = (i, j, d)
        if negative:
            break
    for name, pick in (("weight_up_to_margin_zero", zero), ("weight_up_to_margin_negative", negative)):
        if pick:
            m = copy(rows)
            m[3 + pick[0]][pick[1]] += pick[2]
            assert audit(m)["margin"] == raised(*pick)
            out[f"{name} (row {pick[0]}, column {pick[1]}, +{pick[2]})"] = m

    m = copy(rows)
    m[2][1] += 1
    out["knot_moved_one_unit"] = m

    # The heaviest height of the lower half that has room to move 10^6 units inward.
    ys, ks = rows[1], rows[2]
    mass = [sum(rows[3 + i][min(j, k - 1 - j)] * (ks[j + 1] - ks[j]) for j in range(k)) for i in range(a)]
    movable = [i for i in range(a - 1) if ys[i + 1] - ys[i] > 2 * 10**6]
    hv = max(movable, key=lambda i: mass[i])
    for name, d in (("height_moved_mirrored_0.001", 10**6), ("height_moved_mirrored_1e-6", 10**3), ("height_moved_mirrored_1_unit", 1)):
        m = copy(rows)
        m[1][hv] += d
        m[1][h - 1 - hv] -= d
        out[f"{name} (height {hv} at {ys[hv]})"] = m

    for d in (1, 2):
        m = copy(rows)
        m[0][2] += d
        out[f"side_header_plus_{d}"] = m
    for name, d in (("side_raised_one_claim_unit", CLAIM_UNIT[label]), ("side_raised_2_units", 2)):
        m = copy(rows)
        m[0][2] += d
        m[1] = [y + d if 2 * y > side else y for y in ys]
        m[2] = [x + d if 2 * x > side else x for x in ks]
        out[f"{name} (+{d})"] = m

    heavy = max(range(a), key=lambda i: sum(rows[3 + i]))
    m = copy(rows)
    m[3 + heavy] = [x * 97 // 100 for x in m[3 + heavy]]
    out[f"heaviest_line_3pct_lighter (row {heavy})"] = m
    # The heaviest single segment among the heights more than two units from both walls.
    inner = [(rows[3 + i][j] * (ks[j + 1] - ks[j]), i, j) for i in range(a) if ys[i] > 2 * G for j in range(b) if rows[3 + i][j]]
    _, zi, zj = max(inner)
    m = copy(rows)
    m[3 + zi][zj] = 0
    out[f"inner_segment_emptied (row {zi} at height {ys[zi]}, column {zj})"] = m
    m = copy(rows)
    m[0][3] = t * 1001 // 1000
    out["threshold_up_0.1pct"] = m
    m = copy(rows)
    m[0][0] = n - 1
    out["one_square_fewer"] = m
    m = copy(rows)
    m[0][3] = t - 1
    out["threshold_minus_1"] = m
    m = copy(rows)
    m[3][0] = -1
    out["one_weight_minus_1"] = m
    assert margin > 0
    return out


def run_check(build: Path, path: Path, timeout: float | None = None) -> dict[str, Any]:
    t0, c0 = time.time(), cpu()
    rc, out, err = sealed([str(build / "check"), str(path), "2"], timeout)
    lines = out.strip().splitlines()
    first = says(out, err)
    return {"rc": rc, "passes": rc == 0 and len(lines) == 1 and lines[0].startswith("PASS "), "refused": rc not in (0, None) and "PASS" not in out,
            "says": first, "undecided_lines": sum(1 for ln in lines if ln.startswith("UNDECIDED")), "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2)}


def run_cross(build: Path, path: Path) -> dict[str, Any]:
    t0, c0 = time.time(), cpu()
    done = 0
    with ThreadPoolExecutor(2) as pool:
        for lo in range(0, PARTS, 2):
            res = list(pool.map(lambda i: sealed([str(build / "cross"), str(path), str(i), str(PARTS)]), range(lo, lo + 2)))
            done += 2
            bad = [(rc, out, err) for rc, out, err in res if rc != 0 or not out.startswith("PASS ")]
            if bad:
                rc, out, err = bad[0]
                return {"rc": rc, "passes": False, "refused": rc != 0 and "PASS" not in out, "says": says(out, err), "parts_run": done,
                        "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2)}
    return {"rc": 0, "passes": True, "refused": False, "says": f"all {PARTS} parts PASS", "parts_run": done,
            "wall_s": round(time.time() - t0, 2), "cpu_s": round(cpu() - c0, 2)}


def sharpness(build: Path, work: Path, n: str, rows: Rows) -> dict[str, Any]:
    t = rows[0][3]
    trail = []

    def passes(d: int) -> bool:
        m = copy(rows)
        m[0][3] = t + d
        p = work / f"sharp-{n}.txt"
        write(p, m)
        r = run_check(build, p, timeout=900)
        trail.append({"d": d, "rc": r["rc"], "passes": r["passes"], "says": r["says"][:100], "cpu_s": r["cpu_s"]})
        print(f"  sharp {n}: T + {d}: {'PASS' if r['passes'] else 'not passed'} (rc {r['rc']}, cpu {r['cpu_s']})", flush=True)
        return bool(r["passes"])

    lo, hi = 0, t // 1000
    assert passes(lo)
    if passes(hi):
        return {"note": "still passes at T + T/1000", "trail": trail}
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    m = copy(rows)
    m[0][3] = t + lo
    p = work / f"sharp-{n}.txt"
    write(p, m)
    second = run_cross(build, p)
    print(f"  sharp {n}: cross.cpp at T + {lo}: {second['says']} (cpu {second['cpu_s']})", flush=True)
    return {"T": t, "largest_d_that_passes": lo, "least_d_that_does_not": hi, "relative": f"{lo / t:.3e}",
            "margin_at_T_plus_d": audit(m)["margin"], "cross_at_T_plus_d": second, "runs": len(trail), "trail": trail}


DW = "packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/source/lower_bounds_dec22_lines/witnesses"


def baseline() -> None:
    repo, build, work, out_path = (Path(x) for x in sys.argv[2:6])
    work.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {}
    for n in ("53", "54"):
        rows = [[int(x) for x in ln.split()] for ln in (repo / DW / f"{n}.txt").read_text(encoding="ascii").splitlines()]
        result[n] = {"original": audit(rows), "sharpness": sharpness(build, work, f"de-winter-{n}", rows)}
        sh = result[n]["sharpness"]
        print(f"de Winter's {n}: T {sh['T']}, largest d that passes {sh['largest_d_that_passes']} (relative {sh['relative']})", flush=True)
    result["cpu_s_children"] = round(cpu(), 1)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    if sys.argv[1] == "--baseline":
        baseline()
        return
    data, build, work, out_path = (Path(x) for x in sys.argv[1:5])
    work.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = {}
    for n in CLAIM_UNIT:
        rows = [[int(x) for x in ln.split()] for ln in (data / f"{n}.txt").read_text(encoding="ascii").splitlines()]
        entry: dict[str, Any] = {"original": audit(rows), "controls": []}
        for name, m in controls(n, rows).items():
            p = work / f"control-{n}.txt"
            write(p, m)
            row = {"control": name, "audit": audit(m), "check": run_check(build, p), "cross": run_cross(build, p)}
            row["refused_by_both"] = row["check"]["refused"] and row["cross"]["refused"]
            entry["controls"].append(row)
            print(f"{n} {name}: audit {row['audit']}; check rc {row['check']['rc']} {row['check']['says'][:90]!r}; "
                  f"cross rc {row['cross']['rc']} after {row['cross']['parts_run']} parts {row['cross']['says'][:90]!r}", flush=True)
        entry["sharpness"] = sharpness(build, work, n, rows)
        entry["refused_by_both"] = sum(1 for r in entry["controls"] if r["refused_by_both"])
        entry["passed_by_either"] = [r["control"] for r in entry["controls"] if r["check"]["passes"] or r["cross"]["passes"]]
        result[n] = entry
        print(f"{n}: {entry['refused_by_both']} of {len(entry['controls'])} controls refused by both programs; passed by either: {entry['passed_by_either']}", flush=True)
    result["cpu_s_children"] = round(cpu(), 1)
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
