"""Independent exact rational comparison against T-343 and vitamoon/vitamoon@d8b6574.

Uses Python standard library only (`fractions.Fraction`, `decimal.Decimal`, `gzip`,
`json`, `math`, `pathlib`, `re`, `sys`, `time`).

Re-computes from raw certificate data:
  1. T-343's exact side, exact uniform contraction factor lambda*, exact side after
     uniform contraction to first contact, and exact contraction margin.
  2. Exact gains of de Winter's `n264.cert` (#1127 Part 2) over:
     - T-343 (standing house on `main`)
     - T-343 contracted to first contact (Option D test, `within_margin`)
     - Kaelan Yim's `vitamoon/vitamoon@d8b6574` (from its retained review receipt)
  3. Exact identity / displacement / orientation / contact-graph comparison with T-343.
  4. Exact rational agreement check with `devtools.contraction_margin` receipts.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import re
import sys
import time
from decimal import Decimal, localcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

HALF = Fraction(1, 2)
RATIONAL_RE = re.compile(r"^-?[0-9]+(?:/[1-9][0-9]*)?$")


def parse_frac(token: str) -> Fraction:
    """Parse a strict rational string `p` or `p/q`."""
    cleaned = token.strip().strip("'\"")
    if not RATIONAL_RE.fullmatch(cleaned):
        raise ValueError(f"invalid rational token: {token!r}")
    if "/" not in cleaned:
        return Fraction(int(cleaned), 1)
    num_s, den_s = cleaned.split("/", 1)
    return Fraction(int(num_s), int(den_s))


def frac_str(value: Fraction) -> str:
    """Serialize Fraction as `p/q` (or `p` if denominator is 1)."""
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def frac_sci(value: Fraction, sig: int = 12) -> str:
    """Render Fraction to compact scientific/decimal notation."""
    if value == 0:
        return "0"
    with localcontext() as ctx:
        ctx.prec = max(sig + 25, 50)
        dec = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{dec:.{sig}g}"


def frac_dec(value: Fraction, places: int = 30) -> str:
    """Render Fraction to fixed decimal places."""
    with localcontext() as ctx:
        ctx.prec = max(places + 30, 80)
        dec = Decimal(value.numerator) / Decimal(value.denominator)
        return f"{dec:.{places}f}"


def read_evand_cert(
    path: Path,
) -> tuple[Fraction, list[tuple[Fraction, Fraction, Fraction, Fraction]]]:
    """Read `evand-cert` into `(side, [(cx, cy, ux, uy), ...])`."""
    lines = [
        line.strip()
        for line in path.read_text(encoding="ascii").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    header = lines[0].split()
    n = int(header[0])
    side = parse_frac(header[1])
    squares: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []
    for row_line in lines[1:]:
        x_s, y_s, t_s = row_line.split()
        x = parse_frac(x_s)
        y = parse_frac(y_s)
        t = parse_frac(t_s)
        d = 1 + t * t
        ux = (1 - t * t) / d
        uy = (2 * t) / d
        squares.append((x, y, ux, uy))
    if len(squares) != n:
        raise ValueError(f"row count mismatch: {len(squares)} != {n}")
    return side, squares


def read_t343_corners_gz(
    path: Path,
) -> tuple[str, Fraction, list[tuple[Fraction, Fraction, Fraction, Fraction]]]:
    """Read T-343's compressed corners YAML into `(sha256, side, [(cx, cy, ux, uy)])`."""
    raw = gzip.decompress(path.read_bytes())
    sha = hashlib.sha256(raw).hexdigest()
    lines = raw.decode("utf-8").splitlines()
    side: Fraction | None = None
    squares: list[tuple[Fraction, Fraction, Fraction, Fraction]] = []

    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if s.startswith("side: "):
            side = parse_frac(s.split(": ", 1)[1])
        elif s == "corners:":
            # Each corner is either inline `- [x, y]` or 3 lines `- - x\n  - y`.
            pts: list[tuple[Fraction, Fraction]] = []
            j = i + 1
            while j < len(lines) and len(pts) < 4:
                cur = lines[j].strip()
                if cur.startswith("- [") and cur.endswith("]"):
                    inner = cur[3:-1].split(",")
                    pts.append((parse_frac(inner[0]), parse_frac(inner[1])))
                    j += 1
                elif cur.startswith("- - "):
                    px = parse_frac(cur[4:])
                    py = parse_frac(lines[j + 1].strip().removeprefix("- "))
                    pts.append((px, py))
                    j += 2
                else:
                    j += 1
            if len(pts) != 4:
                raise ValueError(f"expected 4 corners near line {i + 1}")
            cx = (pts[0][0] + pts[1][0] + pts[2][0] + pts[3][0]) / 4
            cy = (pts[0][1] + pts[1][1] + pts[2][1] + pts[3][1]) / 4
            ux = pts[1][0] - pts[0][0]
            uy = pts[1][1] - pts[0][1]
            if ux * ux + uy * uy != 1:
                raise ValueError("T-343 corner edge does not have unit length")
            squares.append((cx, cy, ux, uy))
            i = j
            continue
        i += 1

    if side is None or len(squares) != 264:
        raise ValueError(f"unexpected T-343 parse: side={side}, count={len(squares)}")
    return sha, side, squares


def exact_contraction(
    side: Fraction,
    squares: list[tuple[Fraction, Fraction, Fraction, Fraction]],
) -> dict[str, Any]:
    """Compute exact uniform contraction factor lambda*, contracted side, and contact graph."""
    n = len(squares)
    half_extents = [(abs(ux) + abs(uy)) * HALF for _, _, ux, uy in squares]
    lam = Fraction(0)
    bind = (0, 0)
    near_1e8: set[tuple[int, int]] = set()
    thresh = Fraction(1, 10**8)

    for i in range(n):
        xi, yi, uxi, uyi = squares[i]
        vxi, vyi = -uyi, uxi
        for j in range(i + 1, n):
            xj, yj, uxj, uyj = squares[j]
            vxj, vyj = -uyj, uxj
            dx = xj - xi
            dy = yj - yi
            c_rel = abs(uxi * uxj + uyi * uyj)
            s_rel = abs(uxi * vxj + uyi * vyj)
            req = (1 + c_rel + s_rel) * HALF
            max_proj = max(
                abs(uxi * dx + uyi * dy),
                abs(vxi * dx + vyi * dy),
                abs(uxj * dx + uyj * dy),
                abs(vxj * dx + vyj * dy),
            )
            margin = max_proj - req
            if margin < 0:
                raise ValueError(f"overlapping pair {(i + 1, j + 1)}")
            if margin <= thresh:
                near_1e8.add((i + 1, j + 1))
            pair_lam = req / max_proj
            if pair_lam > lam:
                lam = pair_lam
                bind = (i + 1, j + 1)

    cx_min = min(lam * squares[k][0] - half_extents[k] for k in range(n))
    cx_max = max(lam * squares[k][0] + half_extents[k] for k in range(n))
    cy_min = min(lam * squares[k][1] - half_extents[k] for k in range(n))
    cy_max = max(lam * squares[k][1] + half_extents[k] for k in range(n))
    contracted_side = max(cx_max - cx_min, cy_max - cy_min)
    margin = side - contracted_side
    return {
        "lambda_star": lam,
        "binding_pair": list(bind),
        "contracted_side": contracted_side,
        "margin": margin,
        "near_pairs_1e8": near_1e8,
    }


def reduced_angle_deg(ux: Fraction, uy: Fraction) -> float:
    """Return orientation angle in (-45, 45] degrees relative to nearest axis."""
    ang = math.degrees(math.atan2(float(uy), float(ux))) % 90.0
    if ang > 45.0:
        ang -= 90.0
    return ang


def angle_diff_mod90_deg(u1: tuple[Fraction, Fraction], u2: tuple[Fraction, Fraction]) -> float:
    """Smallest rotation in degrees between two square orientations (mod 90 deg)."""
    a1 = math.degrees(math.atan2(float(u1[1]), float(u1[0]))) % 90.0
    a2 = math.degrees(math.atan2(float(u2[1]), float(u2[0]))) % 90.0
    diff = abs(a1 - a2)
    return min(diff, 90.0 - diff)


def main(argv: list[str]) -> int:
    """Run exact comparisons and check agreement with maintained contraction receipts."""
    if len(argv) != 7:
        sys.stderr.write(
            "usage: compare_records.py <n264.cert> <T343.yaml.gz> <yim-check.json> "
            "<contraction-T343-vs-dewinter.json> <contraction-dewinter.json> <out.json>\n"
        )
        return 2

    t0 = time.monotonic()
    cert_path = Path(argv[1])
    t343_path = Path(argv[2])
    yim_check_path = Path(argv[3])
    c_vs_path = Path(argv[4])
    c_own_path = Path(argv[5])
    out_path = Path(argv[6])

    dw_side, dw_sq = read_evand_cert(cert_path)
    t343_sha, t343_side, t343_sq = read_t343_corners_gz(t343_path)

    yim_data = json.loads(yim_check_path.read_text(encoding="utf-8"))
    yim_side = parse_frac(str(yim_data["side"]["fraction"]))

    t343_c = exact_contraction(t343_side, t343_sq)
    dw_c = exact_contraction(dw_side, dw_sq)

    t343_contracted = t343_c["contracted_side"]
    t343_margin = t343_c["margin"]

    gain_over_t343 = t343_side - dw_side
    gain_over_t343_contracted = t343_contracted - dw_side
    gain_over_margin = gain_over_t343 / t343_margin
    within_margin = dw_side >= t343_contracted

    gain_over_yim = yim_side - dw_side
    gain_ratio_vs_yim = gain_over_t343 / (t343_side - yim_side)

    # Pair-by-pair displacement and orientation comparison (in file order, verified 1-to-1).
    disps: list[tuple[float, int]] = []
    turns: list[tuple[float, int]] = []
    exact_same_orient = 0
    for idx in range(264):
        x1, y1, u1x, u1y = dw_sq[idx]
        x2, y2, u2x, u2y = t343_sq[idx]
        dist = math.hypot(float(x1 - x2), float(y1 - y2))
        disps.append((dist, idx + 1))
        # Exact orientation equivalence modulo 90 degrees:
        same_mod90 = (
            (u1x == u2x and u1y == u2y)
            or (u1x == -u2x and u1y == -u2y)
            or (u1x == -u2y and u1y == u2x)
            or (u1x == u2y and u1y == -u2x)
        )
        if same_mod90:
            exact_same_orient += 1
        turns.append((angle_diff_mod90_deg((u1x, u1y), (u2x, u2y)), idx + 1))

    max_disp, max_disp_sq = max(disps)
    rms_disp = math.sqrt(sum(d * d for d, _ in disps) / 264.0)
    max_turn, max_turn_sq = max(turns)
    turned_gt_1e6 = sum(1 for t_deg, _ in turns if t_deg > 1e-6)
    turned_gt_1e3 = sum(1 for t_deg, _ in turns if t_deg > 1e-3)
    turned_gt_1e1 = sum(1 for t_deg, _ in turns if t_deg > 0.1)

    t343_near: set[tuple[int, int]] = t343_c["near_pairs_1e8"]
    dw_near: set[tuple[int, int]] = dw_c["near_pairs_1e8"]
    shared_near = t343_near & dw_near
    only_t343_near = t343_near - dw_near
    only_dw_near = dw_near - t343_near

    # Check exact rational agreement with `devtools.contraction_margin` receipts.
    c_vs = json.loads(c_vs_path.read_text(encoding="utf-8"))
    c_own = json.loads(c_own_path.read_text(encoding="utf-8"))

    agreements = {
        "t343_side": parse_frac(c_vs["side"]) == t343_side,
        "t343_lambda_star": parse_frac(c_vs["lambda_star"]) == t343_c["lambda_star"],
        "t343_binding_pair": c_vs["binding_pair"] == t343_c["binding_pair"],
        "t343_contracted_side": parse_frac(c_vs["contracted_side"]) == t343_contracted,
        "t343_margin": parse_frac(c_vs["margin"]) == t343_margin,
        "dw_side": parse_frac(c_vs["against"]["side"]) == dw_side,
        "gain_over_t343": parse_frac(c_vs["against"]["gain"]) == gain_over_t343,
        "within_margin": bool(c_vs["against"]["within_margin"]) == within_margin,
        "dw_own_lambda_star": parse_frac(c_own["lambda_star"]) == dw_c["lambda_star"],
        "dw_own_binding_pair": c_own["binding_pair"] == dw_c["binding_pair"],
        "dw_own_margin": parse_frac(c_own["margin"]) == dw_c["margin"],
    }
    all_agree = all(agreements.values())

    receipt: dict[str, Any] = {
        "t343": {
            "uncompressed_sha256": t343_sha,
            "side_exact": frac_str(t343_side),
            "side_dec30": frac_dec(t343_side, 30),
            "lambda_star_exact": frac_str(t343_c["lambda_star"]),
            "one_minus_lambda_star_approx": frac_sci(1 - t343_c["lambda_star"]),
            "binding_pair": t343_c["binding_pair"],
            "contracted_side_exact": frac_str(t343_contracted),
            "contracted_side_dec30": frac_dec(t343_contracted, 30),
            "contraction_margin_exact": frac_str(t343_margin),
            "contraction_margin_approx": frac_sci(t343_margin),
            "near_pairs_1e8": len(t343_near),
        },
        "de_winter_f077f87": {
            "side_exact": frac_str(dw_side),
            "side_dec30": frac_dec(dw_side, 30),
            "lambda_star_exact": frac_str(dw_c["lambda_star"]),
            "one_minus_lambda_star_approx": frac_sci(1 - dw_c["lambda_star"]),
            "binding_pair": dw_c["binding_pair"],
            "contraction_margin_approx": frac_sci(dw_c["margin"]),
            "near_pairs_1e8": len(dw_near),
        },
        "against_t343": {
            "gain_exact": frac_str(gain_over_t343),
            "gain_approx": frac_sci(gain_over_t343, 15),
            "relative_gain_approx": frac_sci(gain_over_t343 / t343_side, 6),
            "gain_over_t343_contracted_exact": frac_str(gain_over_t343_contracted),
            "gain_over_t343_contracted_approx": frac_sci(gain_over_t343_contracted, 15),
            "gain_over_margin_approx": frac_sci(gain_over_margin, 12),
            "within_margin": within_margin,
        },
        "against_yim_d8b6574": {
            "yim_side_exact": frac_str(yim_side),
            "yim_side_dec30": frac_dec(yim_side, 30),
            "gain_over_yim_exact": frac_str(gain_over_yim),
            "gain_over_yim_approx": frac_sci(gain_over_yim, 15),
            "relative_gain_over_yim_approx": frac_sci(gain_over_yim / yim_side, 6),
            "gain_ratio_over_t343_vs_yim": frac_sci(gain_ratio_vs_yim, 8),
        },
        "geometry_diff_vs_t343": {
            "max_centre_displacement": round(max_disp, 9),
            "max_centre_displacement_square": max_disp_sq,
            "rms_centre_displacement": round(rms_disp, 9),
            "exact_same_orientation_mod90": exact_same_orient,
            "max_turn_deg": round(max_turn, 6),
            "max_turn_square": max_turn_sq,
            "turned_gt_1e-6_deg": turned_gt_1e6,
            "turned_gt_1e-3_deg": turned_gt_1e3,
            "turned_gt_0p1_deg": turned_gt_1e1,
            "t343_near_pairs_1e8": len(t343_near),
            "dw_near_pairs_1e8": len(dw_near),
            "shared_near_pairs_1e8": len(shared_near),
            "only_in_t343_1e8": len(only_t343_near),
            "only_in_dw_1e8": len(only_dw_near),
            "only_in_t343_pairs": [list(p) for p in sorted(only_t343_near)],
            "only_in_dw_pairs": [list(p) for p in sorted(only_dw_near)],
        },
        "maintained_agreement": {
            "all_agree": all_agree,
            "checks": agreements,
        },
        "wall_seconds": round(time.monotonic() - t0, 3),
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    sys.stdout.write(
        f"COMPARE all_agree={all_agree} gain_t343={frac_sci(gain_over_t343, 10)} "
        f"gain_contracted={frac_sci(gain_over_t343_contracted, 10)} "
        f"gain_over_margin={frac_sci(gain_over_margin, 8)} "
        f"within_margin={within_margin} "
        f"gain_yim={frac_sci(gain_over_yim, 10)} "
        f"shared_contacts={len(shared_near)}/{len(t343_near)}/{len(dw_near)}\n"
    )
    return 0 if all_agree else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
