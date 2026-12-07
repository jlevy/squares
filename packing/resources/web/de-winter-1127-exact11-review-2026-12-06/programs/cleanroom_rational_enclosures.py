"""Clean-room exact rational verifier for the six .cert files and n083.yaml (#1127 Part 1).

Uses exact gmpy2.mpq rational arithmetic (zero tolerance, no distance filter) to
verify unit-square norms, wall containment, all unordered pairs (separating axes
cross-checked by corner projection), sharp negative controls, and exact comparison
against standing houses on main.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import time
from typing import Any

import gmpy2
import yaml
from mpmath import mp

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
FRONTIER_ROOT = pathlib.Path("/Users/levy/wrk/github/squares/packing/frontier")
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "cleanroom-rational-enclosures-receipt.json"
)


def mpq_from_str(s: str) -> Any:
    return gmpy2.mpq(s.strip())


def mpq_to_sci(x: Any, sig: int = 12) -> str:
    mp.dps = 120
    val = mp.mpf(int(x.numerator)) / mp.mpf(int(x.denominator))
    return str(mp.nstr(val, sig))


def parse_cert(path: pathlib.Path) -> tuple[int, Any, list[tuple[Any, Any, Any, Any]]]:
    """Parse ASCII .cert file into (n, side, [(cx, cy, ux, uy), ...]) in exact mpq."""
    raw = path.read_bytes()
    raw.decode("ascii")
    lines = [
        ln.strip()
        for ln in raw.decode("ascii").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    header = lines[0].split()
    assert len(header) == 2
    n = int(header[0])
    side = mpq_from_str(header[1])
    assert len(lines) == n + 1, f"Expected {n} rows, got {len(lines) - 1}"
    one = gmpy2.mpq(1)
    two = gmpy2.mpq(2)
    squares: list[tuple[Any, Any, Any, Any]] = []
    for row in lines[1:]:
        toks = row.split()
        assert len(toks) == 3
        cx = mpq_from_str(toks[0])
        cy = mpq_from_str(toks[1])
        t = mpq_from_str(toks[2])
        denom = one + t * t
        ux = (one - t * t) / denom
        uy = (two * t) / denom
        assert ux * ux + uy * uy == one
        squares.append((cx, cy, ux, uy))
    return n, side, squares


def verify_rational_packing(
    squares: list[tuple[Any, Any, Any, Any]],
    side: Any,
    *,
    cross_check_corners: bool = True,
) -> dict[str, Any]:
    """Exact verification of walls and all unordered pairs in gmpy2.mpq."""
    n = len(squares)
    half = gmpy2.mpq(1, 2)
    one = gmpy2.mpq(1)
    zero = gmpy2.mpq(0)
    if side <= zero:
        return {"ok": False, "reason": "nonpositive side"}

    ex_lo: list[Any] = []
    ex_hi: list[Any] = []
    ey_lo: list[Any] = []
    ey_hi: list[Any] = []

    wall_violations = 0
    wall_contacts = 0
    min_wall: Any | None = None
    min_wall_info: tuple[int, str] | None = None

    for i, (cx, cy, ux, uy) in enumerate(squares):
        vx, vy = -uy, ux
        assert ux * ux + uy * uy == one
        assert vx * vx + vy * vy == one
        assert ux * vx + uy * vy == zero
        hx = half * (abs(ux) + abs(vx))
        hy = half * (abs(uy) + abs(vy))
        xlo, xhi = cx - hx, cx + hx
        ylo, yhi = cy - hy, cy + hy
        ex_lo.append(xlo)
        ex_hi.append(xhi)
        ey_lo.append(ylo)
        ey_hi.append(yhi)
        for wname, m in [
            ("left", xlo),
            ("right", side - xhi),
            ("bottom", ylo),
            ("top", side - yhi),
        ]:
            if m < zero:
                wall_violations += 1
            elif m == zero:
                wall_contacts += 1
            if min_wall is None or m < min_wall:
                min_wall = m
                min_wall_info = (i, wname)

    pair_overlaps = 0
    pair_contacts = 0
    aabb_sep = 0
    edge_sep = 0
    corner_disagree = 0
    min_pair: Any | None = None
    min_pair_ids: tuple[int, int] | None = None

    for i in range(n):
        cxi, cyi, uxi, uyi = squares[i]
        vxi, vyi = -uyi, uxi
        xlo_i, xhi_i = ex_lo[i], ex_hi[i]
        ylo_i, yhi_i = ey_lo[i], ey_hi[i]
        for j in range(i + 1, n):
            mx1 = ex_lo[j] - xhi_i
            mx2 = xlo_i - ex_hi[j]
            my1 = ey_lo[j] - yhi_i
            my2 = ylo_i - ey_hi[j]
            cb = mx1
            cb = max(cb, mx2)
            cb = max(cb, my1)
            cb = max(cb, my2)
            if cb > zero:
                aabb_sep += 1
                if min_pair is None or cb < min_pair:
                    min_pair = cb
                    min_pair_ids = (i, j)
                continue

            edge_sep += 1
            cxj, cyj, uxj, uyj = squares[j]
            vxj, vyj = -uyj, uxj
            dx, dy = cxj - cxi, cyj - cyi
            best_m: Any | None = None
            best_axis = (uxi, uyi)
            for ax, ay in ((uxi, uyi), (vxi, vyi), (uxj, uyj), (vxj, vyj)):
                proj = abs(dx * ax + dy * ay)
                hi = half * (abs(uxi * ax + uyi * ay) + abs(vxi * ax + vyi * ay))
                hj = half * (abs(uxj * ax + uyj * ay) + abs(vxj * ax + vyj * ay))
                m = proj - hi - hj
                if best_m is None or m > best_m:
                    best_m = m
                    best_axis = (ax, ay)
            assert best_m is not None
            if cross_check_corners:
                ax, ay = best_axis
                ci = [
                    (cxi + sx * half * uxi + sy * half * vxi) * ax
                    + (cyi + sx * half * uyi + sy * half * vyi) * ay
                    for sx in (-1, 1)
                    for sy in (-1, 1)
                ]
                cj = [
                    (cxj + sx * half * uxj + sy * half * vxj) * ax
                    + (cyj + sx * half * uyj + sy * half * vyj) * ay
                    for sx in (-1, 1)
                    for sy in (-1, 1)
                ]
                mb = max(min(cj) - max(ci), min(ci) - max(cj))
                if mb != best_m:
                    corner_disagree += 1
            if best_m < zero:
                pair_overlaps += 1
            elif best_m == zero:
                pair_contacts += 1
            if min_pair is None or best_m < min_pair:
                min_pair = best_m
                min_pair_ids = (i, j)

    return {
        "ok": wall_violations == 0 and pair_overlaps == 0 and corner_disagree == 0,
        "n": n,
        "total_pairs": n * (n - 1) // 2,
        "wall_violations": wall_violations,
        "wall_contacts": wall_contacts,
        "min_wall_sci": mpq_to_sci(min_wall) if min_wall is not None else None,
        "min_wall_info": list(min_wall_info) if min_wall_info is not None else None,
        "pair_overlaps": pair_overlaps,
        "pair_contacts": pair_contacts,
        "aabb_separated": aabb_sep,
        "edge_axis_needed": edge_sep,
        "corner_disagreements": corner_disagree,
        "min_pair_sci": mpq_to_sci(min_pair) if min_pair is not None else None,
        "min_pair_ids": list(min_pair_ids) if min_pair_ids is not None else None,
    }


def main() -> None:
    t0 = time.monotonic()
    cases = [
        (55, "extra_exact_sides_55_71_86_206_236/n55/n55.cert"),
        (71, "extra_exact_sides_55_71_86_206_236/n71/n71.cert"),
        (83, "n83/n083_exact_limit/local83.cert"),
        (86, "extra_exact_sides_55_71_86_206_236/n86/n86.cert"),
        (206, "extra_exact_sides_55_71_86_206_236/n206/n206.cert"),
        (236, "extra_exact_sides_55_71_86_206_236/n236/n236.cert"),
    ]

    results: dict[str, Any] = {}
    for n, rel in cases:
        p = INNER_ROOT / rel
        n_parsed, side, squares = parse_cert(p)
        assert n_parsed == n
        geom = verify_rational_packing(squares, side, cross_check_corners=True)

        # Compare against main frontier verified upper bound
        fm = yaml.safe_load((FRONTIER_ROOT / f"n-{n:03d}.md").read_text().split("---", 2)[1])[
            "packing"
        ]
        s_main = mpq_from_str(fm["verified_upper_bound"]["exact_form"])
        diff_main = s_main - side

        # Sharp negative controls:
        # 1. Exact right/top extent: accept at exact contact, reject 1e-110 below it
        half = gmpy2.mpq(1, 2)
        max_rt = max(
            max(cx + half * (abs(ux) + abs(uy)), cy + half * (abs(ux) + abs(uy)))
            for cx, cy, ux, uy in squares
        )
        eps_sharp = gmpy2.mpq(1, 10**110)
        r_wall_at = verify_rational_packing(squares, max_rt, cross_check_corners=False)
        r_wall_neg = verify_rational_packing(
            squares, max_rt - eps_sharp, cross_check_corners=False
        )
        dup = list(squares)
        dup[-1] = squares[0]
        r_dup = verify_rational_packing(dup, side, cross_check_corners=False)
        flipped = [(cx, cy, ux, -uy) for cx, cy, ux, uy in squares]
        r_flip = verify_rational_packing(flipped, side, cross_check_corners=False)

        entry: dict[str, Any] = {
            "file": rel,
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "bytes": p.stat().st_size,
            "side_decimal_30": mpq_to_sci(side, 32),
            "main_verified_decimal_30": mpq_to_sci(s_main, 32),
            "strictly_below_main": bool(diff_main > 0),
            "gain_over_main_sci": mpq_to_sci(diff_main, 12),
            "geometry": geom,
            "controls": {
                "side_at_contact_accepted": r_wall_at["ok"] and r_wall_at["wall_contacts"] > 0,
                "side_past_contact_rejected": not r_wall_neg["ok"],
                "duplicate_square_rejected": not r_dup["ok"],
                "reversed_rotation_rejected": not r_flip["ok"],
                "reversed_rotation_overlaps": r_flip["pair_overlaps"],
            },
        }
        # For n=83 also verify n083.yaml matches local83.cert exactly
        if n == 83:
            yp = INNER_ROOT / "n83/n083_exact_limit/n083.yaml"
            yw = yaml.safe_load(yp.read_text())["witness"]
            y_side = mpq_from_str(yw["side"])
            mismatches = 0 if y_side == side and len(yw["squares"]) == n else 1
            for (cx, cy, ux, uy), yrow in zip(squares, yw["squares"], strict=True):
                if (
                    mpq_from_str(yrow["center"][0]) != cx
                    or mpq_from_str(yrow["center"][1]) != cy
                    or mpq_from_str(yrow["basis"][0]) != ux
                    or mpq_from_str(yrow["basis"][1]) != uy
                ):
                    mismatches += 1
            entry["n083_yaml_sha256"] = hashlib.sha256(yp.read_bytes()).hexdigest()
            entry["n083_yaml_mismatches"] = mismatches

        results[str(n)] = entry
        all_ctrls = all(v for k, v in entry["controls"].items() if k.endswith("rejected"))
        sys.stdout.write(
            f"n={n:3d} ok={geom['ok']} below_main={entry['strictly_below_main']} "
            f"gain={entry['gain_over_main_sci']} min_wall={geom['min_wall_sci']} "
            f"min_pair={geom['min_pair_sci']} ctrls={all_ctrls}\n"
        )

    elapsed = time.monotonic() - t0
    out = {"wall_seconds": round(elapsed, 3), "cases": results}
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Done in {elapsed:.3f}s\n")


if __name__ == "__main__":
    main()
