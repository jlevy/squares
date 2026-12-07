"""Clean-room independent verification, exact Fraction cross-checks, and adversarial controls.

Imports nothing from the producer or this repository (only sibling audit_premises.py).
Compiles binaries strictly into /Volumes/spud-ext3/tmp/r1134-build (never /tmp).
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import audit_premises as ap

BUILD_DIR = Path("/Volumes/spud-ext3/tmp/r1134-build")
PROGRAMS_DIR = Path(__file__).resolve().parent
OUT_PATH = PROGRAMS_DIR.parent / "out" / "clean-verify-and-controls.json"
GRAM_SOURCE = Path("/Volumes/spud-ext3/tmp/r1134-src/n58/gram.cpp")
CLEAN_SOURCE = PROGRAMS_DIR / "clean_decider.cpp"

G = ap.G
DS = ap.DS
M = ap.M
AQ = ap.AQ


def clip_polygon_halfplane(
    poly: list[tuple[Fraction, Fraction]],
    ax: Fraction,
    ay: Fraction,
    rhs: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """Exact rational Sutherland-Hodgman clip to ax*x + ay*y <= rhs."""
    if len(poly) < 3:
        return []
    out: list[tuple[Fraction, Fraction]] = []
    prev = poly[-1]
    pv = ax * prev[0] + ay * prev[1] - rhs
    for cur in poly:
        cv = ax * cur[0] + ay * cur[1] - rhs
        if (pv <= 0) != (cv <= 0):
            t = pv / (pv - cv)
            out.append((prev[0] + t * (cur[0] - prev[0]), prev[1] + t * (cur[1] - prev[1])))
        if cv <= 0:
            out.append(cur)
        prev = cur
        pv = cv
    return out


def polygon_area_exact(poly: list[tuple[Fraction, Fraction]]) -> Fraction:
    if len(poly) < 3:
        return Fraction(0)
    acc = Fraction(0)
    x0, y0 = poly[0]
    for i in range(1, len(poly) - 1):
        x1, y1 = poly[i]
        x2, y2 = poly[i + 1]
        acc += (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
    return abs(acc) / 2


def expand_exact_rects(
    field: dict[str, Any],
) -> list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]]:
    """Return D4-expanded (x0, y0, x1, y1, density) exact rational rectangles."""
    board = Fraction(field["L"])
    acc: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for row in field["rectangles"]:
        x0, y0, x1, y1 = (Fraction(v) for v in row["rectangle"])
        wt = Fraction(row["mass"]) / 8
        for a, b, c, d in ((x0, y0, x1, y1), (y0, x0, y1, x1)):
            for lx, hx in ((a, c), (board - c, board - a)):
                for ly, hy in ((b, d), (board - d, board - b)):
                    key = (lx, ly, hx, hy)
                    acc[key] = acc.get(key, Fraction(0)) + wt
    out: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]] = []
    for (x0, y0, x1, y1), w in acc.items():
        if w > 0:
            out.append((x0, y0, x1, y1, w / ((x1 - x0) * (y1 - y0))))
    return out


def exact_octagon_mass_at_pose(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    px: Fraction,
    py: Fraction,
    *,
    c: int,
    s: int,
    e: int,
    num: int,
) -> Fraction:
    """Exact Fraction mass captured by octagon O(theta0, num/AQ) centered at (px, py)."""
    cos0 = Fraction(c, e)
    sin0 = Fraction(s, e)
    delta = Fraction(num, AQ)
    half_planes = [
        (cos0 - delta * sin0, sin0 + delta * cos0, Fraction(1, 2)),
        (-(cos0 - delta * sin0), -(sin0 + delta * cos0), Fraction(1, 2)),
        (cos0 + delta * sin0, sin0 - delta * cos0, Fraction(1, 2)),
        (-(cos0 + delta * sin0), -(sin0 - delta * cos0), Fraction(1, 2)),
        (-sin0 + delta * cos0, cos0 + delta * sin0, Fraction(1, 2)),
        (-(-sin0 + delta * cos0), -(cos0 + delta * sin0), Fraction(1, 2)),
        (-sin0 - delta * cos0, cos0 - delta * sin0, Fraction(1, 2)),
        (-(-sin0 - delta * cos0), -(cos0 - delta * sin0), Fraction(1, 2)),
    ]
    rad = Fraction(71, 100)
    total = Fraction(0)
    for x0, y0, x1, y1, dens in rects:
        if x1 <= px - rad or x0 >= px + rad or y1 <= py - rad or y0 >= py + rad:
            continue
        poly: list[tuple[Fraction, Fraction]] = [
            (x0 - px, y0 - py),
            (x1 - px, y0 - py),
            (x1 - px, y1 - py),
            (x0 - px, y1 - py),
        ]
        for ax, ay, rhs in half_planes:
            poly = clip_polygon_halfplane(poly, ax, ay, rhs)
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            total += polygon_area_exact(poly) * dens
    return total


def exact_square_mass_at_pose(
    rects: list[tuple[Fraction, Fraction, Fraction, Fraction, Fraction]],
    px: Fraction,
    py: Fraction,
    t: Fraction,
) -> Fraction:
    """Exact Fraction mass captured by the TRUE unit square at rational half-angle tangent t."""
    c = t.denominator**2 - t.numerator**2
    s = 2 * t.numerator * t.denominator
    e = t.denominator**2 + t.numerator**2
    cos0 = Fraction(c, e)
    sin0 = Fraction(s, e)
    half_planes = [
        (cos0, sin0, Fraction(1, 2)),
        (-cos0, -sin0, Fraction(1, 2)),
        (-sin0, cos0, Fraction(1, 2)),
        (sin0, -cos0, Fraction(1, 2)),
    ]
    rad = Fraction(71, 100)
    total = Fraction(0)
    for x0, y0, x1, y1, dens in rects:
        if x1 <= px - rad or x0 >= px + rad or y1 <= py - rad or y0 >= py + rad:
            continue
        poly: list[tuple[Fraction, Fraction]] = [
            (x0 - px, y0 - py),
            (x1 - px, y0 - py),
            (x1 - px, y1 - py),
            (x0 - px, y1 - py),
        ]
        for ax, ay, rhs in half_planes:
            poly = clip_polygon_halfplane(poly, ax, ay, rhs)
            if len(poly) < 3:
                break
        if len(poly) >= 3:
            total += polygon_area_exact(poly) * dens
    return total


def make_gap_header(
    board: Fraction,
    axis: int,
    gap_a: Fraction,
    gap_b: Fraction,
    *,
    k: int,
    j: int,
) -> list[int] | None:
    step = Fraction(83, 200 * k)
    orig_t = j * step
    t = orig_t
    e = t.denominator**2 + t.numerator**2
    if e > 10**13:
        t = t.limit_denominator(1_800_000)
        e = t.denominator**2 + t.numerator**2
    c = t.denominator**2 - t.numerator**2
    s = 2 * t.numerator * t.denominator
    left = max(Fraction(0), orig_t - step / 2)
    right = orig_t + step / 2
    hmin = ap.half_width(left)
    hmax = ap.HALF_SQRT2_COARSE if right * right + 2 * right >= 1 else ap.half_width(right)
    lo = math.floor(G * board / 2)
    hi = math.ceil(G * (board - hmin))
    num = math.ceil(AQ * (step + 2 * abs(t - orig_t)) / (1 + min(t, left) ** 2))
    hdr = [c, s, e, G // 2, 0, lo, lo, hi, hi, num]
    hdr[5 + axis] = max(hdr[5 + axis], math.floor(G * (gap_a - hmax)))
    hdr[7 + axis] = min(hdr[7 + axis], math.ceil(G * (gap_b + hmax)))
    return hdr if hdr[5 + axis] <= hdr[7 + axis] else None


def field_to_grid_bytes(
    field: dict[str, Any],
    axis: int,
    gap_a: Fraction,
    gap_b: Fraction,
    *,
    scale_num: int = 1,
    scale_den: int = 1,
) -> bytes:
    board = Fraction(field["L"])
    acc: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for row in field["rectangles"]:
        x0, y0, x1, y1 = (Fraction(v) for v in row["rectangle"])
        wt = Fraction(row["mass"]) * scale_num / (8 * scale_den)
        for a, b, c, d in ((x0, y0, x1, y1), (y0, x0, y1, x1)):
            for lx, hx in ((a, c), (board - c, board - a)):
                for ly, hy in ((b, d), (board - d, board - b)):
                    key = (lx, ly, hx, hy)
                    acc[key] = acc.get(key, Fraction(0)) + wt
    rows: list[tuple[int, ...]] = []
    lo_cut = math.floor(G * (gap_a - 2))
    hi_cut = math.ceil(G * (gap_b + 2))
    for (x0, y0, x1, y1), w in acc.items():
        den = w / ((x1 - x0) * (y1 - y0))
        r = (
            math.ceil(x0 * G),
            math.ceil(y0 * G),
            math.floor(x1 * G),
            math.floor(y1 * G),
            math.floor(x0 * G),
            math.floor(y0 * G),
            math.ceil(x1 * G),
            math.ceil(y1 * G),
            math.floor(den * DS),
            math.floor(w * M),
        )
        if r[6 + axis] >= lo_cut and r[4 + axis] <= hi_cut:
            rows.append(r)
    return (f"{len(rows)}\n" + "".join(" ".join(map(str, r)) + "\n" for r in rows)).encode()


def run_selftest() -> dict[str, Any]:
    """Synthetic self-test for octagon containment, exact areas, and broken-mutant detection."""
    # 1. Verify octagon O(theta0, delta) is contained inside Q(theta) at BOTH bin endpoints
    #    for standard bins and limit_denominator bins (exact Fraction vertex check).
    test_bins = [
        (416, 0),
        (416, 200),
        (416, 415),
        (768, 383),
        (51840, 25000),
        (1679616, 800001),  # triggers limit_denominator!
    ]
    containment_checks = 0
    for k, j in test_bins:
        step = Fraction(83, 200 * k)
        orig_t = j * step
        t0 = orig_t
        e0 = t0.denominator**2 + t0.numerator**2
        if e0 > 10**13:
            t0 = t0.limit_denominator(1_800_000)
            e0 = t0.denominator**2 + t0.numerator**2
        c0 = t0.denominator**2 - t0.numerator**2
        s0 = 2 * t0.numerator * t0.denominator
        left = max(Fraction(0), orig_t - step / 2)
        right = orig_t + step / 2
        if right * right + 2 * right > 1:
            right = Fraction(414213562, 10**9)  # just below sqrt(2)-1
        num = math.ceil(AQ * (step + 2 * abs(t0 - orig_t)) / (1 + min(t0, left) ** 2))
        delta = Fraction(num, AQ)
        # Vertices of O(theta0, delta) in theta0-frame:
        # (+-1/2, 0), (0, +-1/2), (+-1/(2(1+delta)), +-1/(2(1+delta))).
        v_diag = Fraction(1, 2) / (1 + delta)
        oct_local = [
            (Fraction(1, 2), Fraction(0)),
            (Fraction(-1, 2), Fraction(0)),
            (Fraction(0), Fraction(1, 2)),
            (Fraction(0), Fraction(-1, 2)),
            (v_diag, v_diag),
            (v_diag, -v_diag),
            (-v_diag, v_diag),
            (-v_diag, -v_diag),
        ]
        cos0, sin0 = Fraction(c0, e0), Fraction(s0, e0)
        for tau in (left, orig_t, right):
            ct = Fraction(
                tau.denominator**2 - tau.numerator**2, tau.denominator**2 + tau.numerator**2
            )
            st = Fraction(
                2 * tau.numerator * tau.denominator, tau.denominator**2 + tau.numerator**2
            )
            for u, v in oct_local:
                wx = u * cos0 - v * sin0
                wy = u * sin0 + v * cos0
                qx = wx * ct + wy * st
                qy = -wx * st + wy * ct
                if abs(qx) > Fraction(1, 2) or abs(qy) > Fraction(1, 2):
                    msg = f"octagon vertex escaped unit square at ({k}, {j}), tau={tau}"
                    raise AssertionError(msg)
                containment_checks += 1

    # 2. Check broken mutant: setting delta = 0 fails containment at endpoint tau = right.
    k, j = 416, 200
    step = Fraction(83, 200 * k)
    t0 = j * step
    tau = t0 + step / 2
    cos0 = Fraction(t0.denominator**2 - t0.numerator**2, t0.denominator**2 + t0.numerator**2)
    sin0 = Fraction(2 * t0.numerator * t0.denominator, t0.denominator**2 + t0.numerator**2)
    ct = Fraction(tau.denominator**2 - tau.numerator**2, tau.denominator**2 + tau.numerator**2)
    st = Fraction(2 * tau.numerator * tau.denominator, tau.denominator**2 + tau.numerator**2)
    wx = Fraction(1, 2) * cos0 - Fraction(1, 2) * sin0
    wy = Fraction(1, 2) * sin0 + Fraction(1, 2) * cos0
    mutant_delta0_escaped = abs(wx * ct + wy * st) > Fraction(1, 2) or abs(
        -wx * st + wy * ct
    ) > Fraction(1, 2)
    if not mutant_delta0_escaped:
        msg = "delta=0 mutant did not escape as expected"
        raise AssertionError(msg)

    # 3. Exact unit-square area test: 3-4-5 rotated square (t=1/3) on [0, 10]^2 has area 1.
    unit_rect = [(Fraction(0), Fraction(0), Fraction(10), Fraction(10), Fraction(1))]
    area_exact = exact_square_mass_at_pose(unit_rect, Fraction(5), Fraction(5), Fraction(1, 3))
    if area_exact != Fraction(1):
        msg = f"rotated unit square area mismatch: {area_exact}"
        raise AssertionError(msg)

    # Half-clipped square at x=5 with axis-aligned square (t=0): area must be exactly 1/2.
    half_rect = [(Fraction(5), Fraction(0), Fraction(10), Fraction(10), Fraction(1))]
    half_exact = exact_square_mass_at_pose(half_rect, Fraction(5), Fraction(5), Fraction(0))
    if half_exact != Fraction(1, 2):
        msg = f"half-clipped area mismatch: {half_exact}"
        raise AssertionError(msg)

    return {
        "containment_vertex_checks": containment_checks,
        "mutant_delta0_caught": mutant_delta0_escaped,
        "rotated_345_unit_area_exact": str(area_exact),
        "half_clipped_area_exact": str(half_exact),
        "passed": True,
    }


def load_final_and_stage_fields() -> dict[int, list[dict[str, Any]]]:
    """Reconstruct exact cut-stage fields and gaps for all 8 counts (clean-room)."""
    out: dict[int, list[dict[str, Any]]] = {}

    # Count 58 (standalone registration archive).
    r58 = ap.UNPACKED_ROOT / "n58"
    seed58 = json.loads((r58 / "seed.json").read_bytes())
    ext58 = json.loads((r58 / "extension.json").read_bytes())
    f58, g58, i58 = ap.apply_cut_stage(
        seed58["field"],
        Fraction(ext58["side"]),
        [Fraction(c) for c in ext58["cuts"]],
        [Fraction(s) for s in ext58["shares"]],
    )
    out[58] = [
        {
            "stage": 0,
            "field": f58,
            "gaps": g58,
            "info": i58,
            "intervals": ext58["intervals"],
            "base_field": seed58["field"],
            "cuts": ext58["cuts"],
            "shares": ext58["shares"],
        }
    ]

    # Counts 53, 55, and 56 (cut-lower-bounds archive).
    rcut = ap.UNPACKED_ROOT / "cut"
    mcut = json.loads((rcut / "manifest.json").read_bytes())
    for row in mcut:
        n = int(row["n"])
        case = rcut / f"n{n}"
        parent = json.loads((case / "parent.json").read_bytes())
        filed = json.loads((case / "filed.json").read_bytes())
        ext = json.loads((case / "extension.json").read_bytes())
        group = rcut / "geometry" / parent["foundation"]
        sp = json.loads((group / "edges/source_paths.json").read_bytes())
        orig = json.loads(
            gzip.decompress(
                (group / sp["proofs"][parent["source"]] / "measure.gz").read_bytes()
            )
        )
        cov = ap.apply_covered_measure(
            orig, Fraction(filed["core_scale"]), Fraction(filed["center_margin"])
        )
        bw = ap.apply_weighted_measure(cov, n, filed["mass"], filed.get("band"))
        pf, _ = ap.apply_patch(cov, n, parent["patch"], bw)
        cur = ap.shift_field(pf, Fraction(parent["side"]))
        stages: list[dict[str, Any]] = []
        if row["method"] == "composed-interior-cuts":
            for idx, st in enumerate(ext["steps"]):
                nxt, gaps, info = ap.apply_cut_stage(
                    cur, Fraction(st["side"]), [Fraction(d) for d in st["distances"]], None
                )
                stages.append(
                    {
                        "stage": idx,
                        "field": nxt,
                        "gaps": gaps,
                        "info": info,
                        "intervals": st["intervals"],
                        "base_field": cur,
                        "distances": st["distances"],
                    }
                )
                cur = nxt
        else:
            nxt, gaps, info = ap.apply_cut_stage(
                cur,
                Fraction(ext["side"]),
                [Fraction(c) for c in ext["cuts"]],
                [Fraction(s) for s in ext["shares"]],
            )
            stages.append(
                {
                    "stage": 0,
                    "field": nxt,
                    "gaps": gaps,
                    "info": info,
                    "intervals": ext["intervals"],
                    "base_field": cur,
                    "cuts": ext["cuts"],
                    "shares": ext["shares"],
                }
            )
        out[n] = stages

    # Counts 57, 93, 132, and 133 (standalone archive).
    rsm = ap.UNPACKED_ROOT / "sm"
    msm = json.loads((rsm / "manifest.json").read_bytes())
    for row in msm:
        n = int(row["n"])
        case = rsm / f"n{n}"
        parent = json.loads((case / "parent.json").read_bytes())
        filed = json.loads((case / "filed.json").read_bytes())
        ext = json.loads((case / "extension.json").read_bytes())
        group = rsm / "geometry" / parent["foundation"]
        if (group / "edges/source_paths.json").is_file():
            sp = json.loads((group / "edges/source_paths.json").read_bytes())
            src_dir = group / sp["proofs"][parent["source"]]
        else:
            sp = json.loads((group / "source_paths.json").read_bytes())
            src_dir = group.parent / sp["proofs"][parent["source"]]
        pman = json.loads((src_dir / "manifest.json").read_bytes())
        base_m = json.loads(
            gzip.decompress((src_dir / pman["levels"][0]["measure"]).read_bytes())
        )
        bw = ap.apply_weighted_measure(base_m, n, filed["mass"], filed.get("band"))
        if parent.get("patch") is None:
            outer = ap.shift_field(bw, Fraction(filed["side"]))
            cur = ap.shift_field(outer, Fraction(parent["side"]))
        else:
            pf, _ = ap.apply_patch(base_m, n, parent["patch"], bw)
            cur = ap.shift_field(pf, Fraction(parent["side"]))
        stages = []
        if row["method"] == "composed-interior-cuts":
            for idx, st in enumerate(ext["steps"]):
                nxt, gaps, info = ap.apply_cut_stage(
                    cur, Fraction(st["side"]), [Fraction(d) for d in st["distances"]], None
                )
                stages.append(
                    {
                        "stage": idx,
                        "field": nxt,
                        "gaps": gaps,
                        "info": info,
                        "intervals": st["intervals"],
                        "base_field": cur,
                        "distances": st["distances"],
                    }
                )
                cur = nxt
        else:
            nxt, gaps, info = ap.apply_cut_stage(
                cur,
                Fraction(ext["side"]),
                [Fraction(c) for c in ext["cuts"]],
                [Fraction(s) for s in ext["shares"]],
            )
            stages.append(
                {
                    "stage": 0,
                    "field": nxt,
                    "gaps": gaps,
                    "info": info,
                    "intervals": ext["intervals"],
                    "base_field": cur,
                    "cuts": ext["cuts"],
                    "shares": ext["shares"],
                }
            )
        out[n] = stages

    return out


def run_binary_single(
    binary: Path, grid_path: Path, hdr: list[int], *, is_clean: bool
) -> dict[str, Any]:
    line_in = " ".join(map(str, hdr)) + "\n"
    if is_clean:
        res = subprocess.run(
            [str(binary), str(grid_path)],
            input=line_in,
            text=True,
            capture_output=True,
            check=True,
        )
        parts = res.stdout.strip().split()
        return {
            "status": parts[0],
            "nodes": int(parts[1]),
            "leaves": int(parts[2]),
            "depth": int(parts[3]),
            "least": int(parts[4]),
        }
    hdr_file = BUILD_DIR / "tmp_hdr.txt"
    hdr_file.write_text(line_in)
    res = subprocess.run(
        [str(binary), str(grid_path), str(hdr_file), "2200000"],
        text=True,
        capture_output=True,
        check=False,
    )
    parts = res.stdout.strip().split()
    return {
        "returncode": res.returncode,
        "status": parts[0] if parts else "ERR",
        "nodes": int(parts[1]) if len(parts) > 1 else 0,
        "leaves": int(parts[2]) if len(parts) > 2 else 0,
        "clips": int(parts[3]) if len(parts) > 3 else 0,
        "depth": int(parts[4]) if len(parts) > 4 else 0,
        "least": int(parts[5]) if len(parts) > 5 else 0,
    }


def find_counterexample_pose(
    field: dict[str, Any],
    axis: int,
    gap_a: Fraction,
    gap_b: Fraction,
    *,
    k: int,
    j: int,
    clean_bin: Path,
    gram_bin: Path,
) -> dict[str, Any]:
    """Verify both checkers refuse a stretched board and search for an exact mass < 1 pose."""
    board = Fraction(field["L"])
    hdr = make_gap_header(board, axis, gap_a, gap_b, k=k, j=j)
    if hdr is None:
        msg = "empty gap header for counterexample"
        raise ValueError(msg)
    grid_path = BUILD_DIR / f"neg_grid_{field['n']}_{board.numerator}_{board.denominator}.txt"
    grid_path.write_bytes(field_to_grid_bytes(field, axis, gap_a, gap_b))
    gram_res = run_binary_single(gram_bin, grid_path, hdr, is_clean=False)
    clean_res = run_binary_single(clean_bin, grid_path, hdr, is_clean=True)

    # Search for an explicit concrete unit-square pose with EXACT rational mass < 1.
    # Scan the gap-centered strip on a rational grid and evaluate exact Fraction mass.
    rects = expand_exact_rects(field)
    step = Fraction(83, 200 * k)
    t_center = j * step
    h_center = ap.half_width(t_center)
    lo_y = board / 2
    hi_y = board - h_center
    x_mid = (gap_a + gap_b) / 2
    # Probe legal centers around the gap (exact rationals) for a pose with mass < 1.
    best_pose: tuple[Fraction, Fraction, Fraction, Fraction] | None = None
    best_mass = Fraction(10)
    x_offsets = [
        Fraction(0),
        Fraction(-1, 5),
        Fraction(1, 5),
        Fraction(-1, 3),
        Fraction(1, 3),
        Fraction(-1, 2),
        Fraction(1, 2),
    ]
    for dx in x_offsets:
        px = x_mid + dx
        if not (board / 2 <= px <= board - h_center):
            continue
        for iy in range(21):
            py = lo_y + (hi_y - lo_y) * Fraction(iy, 20)
            cx, cy = (px, py) if axis == 0 else (py, px)
            mval = exact_square_mass_at_pose(rects, cx, cy, t_center)
            if mval < best_mass:
                best_mass = mval
                best_pose = (cx, cy, t_center, mval)
            if mval < 1:
                break
        if best_mass < 1:
            break

    # If still >= 1 on that coarse scan, also test axis-aligned and tilted poses across the gap.
    if best_mass >= 1:
        for t_try in (Fraction(0), Fraction(1, 5), Fraction(1, 3), Fraction(414, 1000)):
            ht = ap.half_width(t_try)
            for ix in range(-6, 7):
                px = x_mid + Fraction(ix, 10)
                if not (board / 2 <= px <= board - ht):
                    continue
                for iy in range(31):
                    py = board / 2 + (board - ht - board / 2) * Fraction(iy, 30)
                    cx, cy = (px, py) if axis == 0 else (py, px)
                    mval = exact_square_mass_at_pose(rects, cx, cy, t_try)
                    if mval < best_mass:
                        best_mass = mval
                        best_pose = (cx, cy, t_try, mval)
                    if mval < 1:
                        break
                if best_mass < 1:
                    break
            if best_mass < 1:
                break

    return {
        "n": field["n"],
        "side": str(board),
        "side_float": float(board),
        "axis": axis,
        "gap": [str(gap_a), str(gap_b)],
        "tested_bin": [k, j],
        "gram_status": gram_res["status"],
        "clean_decider_status": clean_res["status"],
        "explicit_pose_found_below_1": best_mass < 1,
        "best_pose": {
            "px": str(best_pose[0]),
            "py": str(best_pose[1]),
            "t": str(best_pose[2]),
            "exact_true_square_mass": str(best_pose[3]),
            "exact_true_square_mass_float": float(best_pose[3]),
            "deficit_below_1": float(1 - best_pose[3]),
        }
        if best_pose
        else None,
    }


def main() -> None:
    t_start = time.perf_counter()
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    selftest = run_selftest()

    clean_bin = BUILD_DIR / "clean_decider"
    gram_bin = BUILD_DIR / "gram_single"
    subprocess.run(
        ["c++", "-O3", "-std=c++17", str(CLEAN_SOURCE), "-o", str(clean_bin)], check=True
    )
    subprocess.run(
        ["c++", "-O3", "-std=c++17", str(GRAM_SOURCE), "-o", str(gram_bin)], check=True
    )

    all_stages = load_final_and_stage_fields()

    # Stratified sample across all 8 counts (including both stages of n=53 and n=57).
    # Pick 4 representative intervals per (n, stage): low-k and refined high-k bins.
    sampled_results: list[dict[str, Any]] = []
    exact_corner_checks = 0
    for n in (53, 55, 56, 57, 58, 93, 132, 133):
        for st in all_stages[n]:
            field = st["field"]
            board = Fraction(field["L"])
            gaps = st["gaps"]
            intervals = st["intervals"]
            exact_rects = expand_exact_rects(field)
            # Pick first required key (e.g. '0,1' or '0,2' or '0,3') and one axis=1 key.
            keys = sorted(intervals.keys())
            pick_keys = [keys[0], keys[-1]] if len(keys) > 1 else [keys[0]]
            for key in pick_keys:
                ax_s, gid_s = key.split(",")
                axis, gid = int(ax_s), int(gid_s)
                gap_a, gap_b = gaps[gid]
                grid_path = BUILD_DIR / f"sample_grid_n{n}_s{st['stage']}_{axis}_{gid}.txt"
                grid_path.write_bytes(field_to_grid_bytes(field, axis, gap_a, gap_b))

                pairs = [(int(k), int(j)) for k, j in intervals[key]]
                # Select 2 distinct pairs per key: lowest-k and highest-k refined bin.
                pairs_sorted = sorted(pairs, key=lambda p: (p[0], p[1]))
                chosen = [pairs_sorted[0], pairs_sorted[-1]]
                if chosen[0] == chosen[1] and len(pairs_sorted) > 1:
                    chosen = [pairs_sorted[0], pairs_sorted[len(pairs_sorted) // 2]]

                for k, j in chosen:
                    hdr = make_gap_header(board, axis, gap_a, gap_b, k=k, j=j)
                    if hdr is None:
                        sampled_results.append(
                            {
                                "n": n,
                                "stage": st["stage"],
                                "key": key,
                                "k": k,
                                "j": j,
                                "empty_domain": True,
                            }
                        )
                        continue
                    t0 = time.perf_counter()
                    cres = run_binary_single(clean_bin, grid_path, hdr, is_clean=True)
                    dt_clean = time.perf_counter() - t0
                    t1 = time.perf_counter()
                    gres = run_binary_single(gram_bin, grid_path, hdr, is_clean=False)
                    dt_gram = time.perf_counter() - t1

                    if cres["status"] != "PASS" or cres["least"] < M:
                        msg = f"clean_decider failed on n={n} s={st['stage']} {key}: {cres}"
                        raise AssertionError(msg)
                    if gres["status"] != "PASS" or gres["least"] < M:
                        msg = f"gram_single failed on n={n} s={st['stage']} {key}: {gres}"
                        raise AssertionError(msg)

                    # Exact pure-Fraction mass check at box midpoint (zero floating point!).
                    mid_x = Fraction(hdr[5] + hdr[7], 2 * G)
                    mid_y = Fraction(hdr[6] + hdr[8], 2 * G)
                    exact_oct = exact_octagon_mass_at_pose(
                        exact_rects,
                        mid_x,
                        mid_y,
                        c=hdr[0],
                        s=hdr[1],
                        e=hdr[2],
                        num=hdr[9],
                    )
                    exact_corner_checks += 1
                    gram_lb = Fraction(gres["least"], M)
                    clean_lb = Fraction(cres["least"], M)
                    if gram_lb > exact_oct or clean_lb > exact_oct:
                        msg = (
                            f"UNSOUND BOUND on n={n} ({k},{j}): "
                            f"gram={float(gram_lb)} clean={float(clean_lb)} "
                            f"exact={float(exact_oct)}"
                        )
                        raise AssertionError(msg)

                    sampled_results.append(
                        {
                            "n": n,
                            "stage": st["stage"],
                            "key": key,
                            "k": k,
                            "j": j,
                            "clean_status": cres["status"],
                            "clean_nodes": cres["nodes"],
                            "clean_least_float": float(clean_lb),
                            "clean_sec": round(dt_clean, 4),
                            "gram_status": gres["status"],
                            "gram_nodes": gres["nodes"],
                            "gram_least_float": float(gram_lb),
                            "gram_sec": round(dt_gram, 4),
                            "exact_midpoint_oct_mass": float(exact_oct),
                            "bounds_below_exact": gram_lb <= exact_oct
                            and clean_lb <= exact_oct,
                        }
                    )

    # Adversarial Negative Controls!
    neg_controls: list[dict[str, Any]] = []

    # Control 1 & 2: n=58 at infeasible sides 7.953 and 7.96 (using exact same strip layout).
    st58 = all_stages[58][0]
    for bad_side_str in ("7953/1000", "796/100"):
        bad_f, bad_gaps, _ = ap.apply_cut_stage(
            st58["base_field"],
            Fraction(bad_side_str),
            [Fraction(c) for c in st58["cuts"]],
            [Fraction(s) for s in st58["shares"]],
        )
        # Check gap 2 (width 2x larger than gap 3, near 5.66) at j=0 and refined bins.
        ga, gb = bad_gaps[2]
        res_neg = find_counterexample_pose(
            bad_f, 0, ga, gb, k=768, j=0, clean_bin=clean_bin, gram_bin=gram_bin
        )
        if (
            res_neg["gram_status"] != "UNDECIDED"
            or res_neg["clean_decider_status"] != "UNDECIDED"
        ):
            # Try another bin if j=0 happened to pass!
            for j_try in (200, 400, 600, 750):
                res_try = find_counterexample_pose(
                    bad_f, 0, ga, gb, k=768, j=j_try, clean_bin=clean_bin, gram_bin=gram_bin
                )
                if (
                    res_try["gram_status"] == "UNDECIDED"
                    and res_try["clean_decider_status"] == "UNDECIDED"
                ):
                    res_neg = res_try
                    break
        neg_controls.append({"control": f"n58_infeasible_side_{bad_side_str}", **res_neg})

    # Control 3: n=57 Stage 1 inflated side 7.90 (vs certified 7.8873343113).
    st57_1 = all_stages[57][1]
    bad_f57, bad_g57, _ = ap.apply_cut_stage(
        st57_1["base_field"],
        Fraction(79, 10),
        [Fraction(d) for d in st57_1["distances"]],
        None,
    )
    res_neg57 = find_counterexample_pose(
        bad_f57,
        0,
        bad_g57[2][0],
        bad_g57[2][1],
        k=640,
        j=0,
        clean_bin=clean_bin,
        gram_bin=gram_bin,
    )
    neg_controls.append({"control": "n57_stage1_inflated_side_7.90", **res_neg57})

    # Controls 4-6: mutated density weights (scaled by 99/100) on n=58, n=57 Stage 1, n=132.
    for n_mut, st_idx in ((58, 0), (57, 1), (132, 0)):
        st = all_stages[n_mut][st_idx]
        field = st["field"]
        board = Fraction(field["L"])
        key = min(st["intervals"].keys())
        ax_s, gid_s = key.split(",")
        axis, gid = int(ax_s), int(gid_s)
        gap_a, gap_b = st["gaps"][gid]
        k, j = (int(v) for v in st["intervals"][key][0])
        hdr = make_gap_header(board, axis, gap_a, gap_b, k=k, j=j)
        assert hdr is not None
        mut_grid = BUILD_DIR / f"mut99_n{n_mut}.txt"
        mut_grid.write_bytes(
            field_to_grid_bytes(field, axis, gap_a, gap_b, scale_num=99, scale_den=100)
        )
        gres = run_binary_single(gram_bin, mut_grid, hdr, is_clean=False)
        cres = run_binary_single(clean_bin, mut_grid, hdr, is_clean=True)
        neg_controls.append(
            {
                "control": f"mutated_weights_99pct_n{n_mut}_stage{st_idx}",
                "n": n_mut,
                "key": key,
                "tested_bin": [k, j],
                "gram_status": gres["status"],
                "clean_decider_status": cres["status"],
                "both_refused": gres["status"] == "UNDECIDED" and cres["status"] == "UNDECIDED",
            }
        )

    elapsed = time.perf_counter() - t_start
    report = {
        "schema": "r1134-clean-verify-and-controls/v1",
        "elapsed_wall_sec": round(elapsed, 2),
        "selftest": selftest,
        "sampled_intervals_count": len(sampled_results),
        "all_sampled_passed_both_checkers": all(
            r.get("empty_domain")
            or (
                r["clean_status"] == "PASS"
                and r["gram_status"] == "PASS"
                and r["bounds_below_exact"]
            )
            for r in sampled_results
        ),
        "exact_fraction_midpoint_checks": exact_corner_checks,
        "sampled_intervals": sampled_results,
        "negative_controls": neg_controls,
    }
    OUT_PATH.write_text(json.dumps(report, indent=2) + "\n")

    lines = [
        f"Clean-room verification & controls DONE in {elapsed:.2f}s:",
        (
            f"  Self-test: {selftest['containment_vertex_checks']} exact containment checks, "
            f"delta=0 mutant caught={selftest['mutant_delta0_caught']}"
        ),
        (
            f"  Sampled intervals: {len(sampled_results)} checked across all 8 counts "
            f"(both stages of 53 & 57), ALL PASS on both checkers, "
            f"{exact_corner_checks} exact Fraction checks OK"
        ),
    ]
    for nc in neg_controls:
        if "explicit_pose_found_below_1" in nc:
            bp = nc["best_pose"]
            pose_txt = (
                f"(min_mass={bp['exact_true_square_mass_float']:.8f})" if bp else "(no pose)"
            )
            lines.append(
                f"  NEG {nc['control']}: gram={nc['gram_status']}, "
                f"clean={nc['clean_decider_status']}, "
                f"explicit_mass<1={nc['explicit_pose_found_below_1']} {pose_txt}"
            )
        else:
            lines.append(
                f"  NEG {nc['control']}: gram={nc['gram_status']}, "
                f"clean={nc['clean_decider_status']}, both_refused={nc['both_refused']}"
            )
    sys.stdout.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
