"""Lane r1198: how a packing sits against another one, of the same count or not.

usage: r1198_compare.py OUT_JSON LABEL=FORMAT:PATH ... -- VIEW:AGAINST ...

FORMAT is ``cdjson`` (centre-direction JSON, plain or .gz), ``evandcert``
(``n S`` then rows ``x y t``, t the tangent of the half-angle) or ``cbyaml``
(a rational centre-basis Witness/v2, plain or .gz). Sides are read and
subtracted exactly. Everything else here is a measurement in binary64 on the
rounded poses, with thresholds no finer than 1e-9; it decides nothing about a
bound and is not part of the frozen checker (written after the checker ran,
before any program of the source was read).

For VIEW:AGAINST, the squares of AGAINST are carried by each of the eight
symmetries of its own box and by each of four corner alignments (shifted by 0
or by the difference of the sides on each axis); for each of the 32 placements
every square of VIEW is given its nearest centre in AGAINST. The placement of
least total squared distance is reported.
"""

from __future__ import annotations

import gzip
import json
import math
import os
import re
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402

THRESHOLDS = (1e-9, 1e-6, 1e-3, 1e-2, 1e-1)


def read_text(path: str) -> str:
    if path.endswith(".gz"):
        with gzip.open(path, "rt", encoding="ascii") as fh:
            return fh.read()
    with open(path, encoding="ascii") as fh:
        return fh.read()


def load(fmt: str, path: str) -> tuple[Fr, list[tuple[Fr, Fr, Fr, Fr]]]:
    """The exact side and the rows (cx, cy, ux, uy)."""
    text = read_text(path)
    rows: list[tuple[Fr, Fr, Fr, Fr]] = []
    if fmt == "cdjson":
        doc = json.loads(text)
        for r in doc["squares"]:
            cx, cy, ux, uy = (ex.scalar(v) for v in r)
            rows.append((cx, cy, ux, uy))
        return ex.scalar(doc["side"]), rows
    if fmt == "evandcert":
        lines = [ln for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]
        n_text, side_text = lines[0].split()
        for ln in lines[1:]:
            x, y, t = (ex.scalar(v) for v in ln.split())
            rows.append((x, y, (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)))
        if len(rows) != int(n_text):
            raise ex.ReaderError("row count differs from the header")
        return ex.scalar(side_text), rows
    if fmt == "cbyaml":
        side = None
        vals: list[Fr] = []
        in_squares = False
        for ln in text.splitlines():
            if not in_squares:
                m = re.fullmatch(r"  side: (\S+)", ln)
                if m and side is None:
                    side = ex.scalar(m.group(1).strip("'"))
                if ln == "  squares:":
                    in_squares = True
                continue
            m = re.fullmatch(r"    - (\S+)", ln)
            if m:
                vals.append(ex.scalar(m.group(1).strip("'")))
            elif not re.fullmatch(r"  - id: \S+|    (center|basis):", ln):
                break
        if side is None or len(vals) % 4:
            raise ex.ReaderError("not a centre-basis witness this reader knows")
        for k in range(0, len(vals), 4):
            rows.append((vals[k], vals[k + 1], vals[k + 2], vals[k + 3]))
        return side, rows
    raise ex.ReaderError(f"unknown format {fmt}")


def poses(rows: list[tuple[Fr, Fr, Fr, Fr]]) -> list[tuple[float, float, float]]:
    """(x, y, angle modulo 90 degrees in [0, 90))."""
    out = []
    for cx, cy, ux, uy in rows:
        a = math.degrees(math.atan2(float(uy), float(ux))) % 90.0
        if 90.0 - a < 1e-12:
            a = 0.0
        out.append((float(cx), float(cy), a))
    return out


def angle_gap(a: float, b: float) -> float:
    d = abs(a - b) % 90.0
    return min(d, 90.0 - d)


SYMMETRIES = (
    ("identity", lambda x, y, s: (x, y), False),
    ("quarter turn", lambda x, y, s: (s - y, x), False),
    ("half turn", lambda x, y, s: (s - x, s - y), False),
    ("three quarter turn", lambda x, y, s: (y, s - x), False),
    ("reflection x -> S - x", lambda x, y, s: (s - x, y), True),
    ("reflection y -> S - y", lambda x, y, s: (x, s - y), True),
    ("transpose", lambda x, y, s: (y, x), True),
    ("anti-transpose", lambda x, y, s: (s - y, s - x), True),
)


def census(p: list[tuple[float, float, float]]) -> dict:
    turned = [a for _, _, a in p if a != 0.0]
    clusters: dict[float, int] = {}
    for a in turned:
        key = round(a, 2)
        clusters[key] = clusters.get(key, 0) + 1
    top = sorted(clusters.items(), key=lambda kv: (-kv[1], kv[0]))[:12]
    return {
        "squares": len(p),
        "axis_parallel": len(p) - len(turned),
        "turned": len(turned),
        "turned_below_45_degrees": sum(1 for a in turned if a < 45.0),
        "turned_above_45_degrees": sum(1 for a in turned if a > 45.0),
        "turned_angle_range_mod_90_degrees": [min(turned), max(turned)] if turned else None,
        "angle_clusters_at_0.01_degrees": len(clusters),
        "largest_clusters_degrees_count": [[k, v] for k, v in top],
    }


def place(view, against, s_view: float, s_against: float) -> dict:  # noqa: ANN001
    delta = s_view - s_against
    results = []
    for name, fn, mirror in SYMMETRIES:
        moved = [(*fn(x, y, s_against), (90.0 - a) % 90.0 if mirror else a) for x, y, a in against]
        for ox in (0.0, delta):
            for oy in (0.0, delta):
                total = 0.0
                near = []
                for x, y, a in view:
                    best, bi = 1e300, -1
                    for k, (rx, ry, _ra) in enumerate(moved):
                        d = (x - rx - ox) ** 2 + (y - ry - oy) ** 2
                        if d < best:
                            best, bi = d, k
                    total += best
                    near.append((math.sqrt(best), bi, angle_gap(a, moved[bi][2])))
                results.append((total, name, (ox != 0.0, oy != 0.0), near))
    results.sort(key=lambda r: r[0])
    total, name, anchor, near = results[0]
    dists = sorted(d for d, _, _ in near)
    used = {k for _, k, _ in near}
    close = [(d, g) for d, _, g in near if d <= 0.1]
    turned = [(d, g) for (d, _, g), (_, _, a) in zip(near, view, strict=True) if a != 0.0]
    turned_close = [(d, g) for d, g in turned if d <= 0.1]
    return {
        "placements_tried": len(results),
        "best_symmetry_of_against": name,
        "best_alignment": {"shifted_in_x_by_side_difference": anchor[0], "shifted_in_y_by_side_difference": anchor[1]},
        "total_squared_distance": total,
        "runner_up": {"symmetry": results[1][1], "total_squared_distance": results[1][0]},
        "worst_placement_total_squared_distance": results[-1][0],
        "view_squares": len(view),
        "against_squares": len(against),
        "distinct_nearest_squares_used": len(used),
        "nearest_is_one_to_one": len(used) == len(view),
        "view_squares_with_nearest_within": {f"{t:g}": sum(1 for d in dists if d <= t) for t in THRESHOLDS},
        "nearest_distance_median": dists[len(dists) // 2],
        "nearest_distance_largest": dists[-1],
        "of_those_within_0.1": {
            "count": len(close),
            "angle_within_1e-3_degrees": sum(1 for _, g in close if g <= 1e-3),
            "angle_within_0.1_degrees": sum(1 for _, g in close if g <= 0.1),
            "angle_within_1_degree": sum(1 for _, g in close if g <= 1.0),
        },
        "turned_squares_of_view": {
            "count": len(turned),
            "nearest_within_1e-3": sum(1 for d, _ in turned if d <= 1e-3),
            "nearest_within_0.1": len(turned_close),
            "within_0.1_and_angle_within_1e-3_degrees": sum(1 for _, g in turned_close if g <= 1e-3),
            "within_0.1_and_angle_within_0.1_degrees": sum(1 for _, g in turned_close if g <= 0.1),
            "within_0.1_and_angle_within_1_degree": sum(1 for _, g in turned_close if g <= 1.0),
        },
    }


def main(argv: list[str]) -> int:
    out_path = argv[1]
    split = argv.index("--")
    packs = {}
    out: dict = {"lane": "r1198", "inputs": {}, "pairs": []}
    for spec in argv[2:split]:
        label, rest = spec.split("=", 1)
        fmt, path = rest.split(":", 1)
        side, rows = load(fmt, path)
        p = poses(rows)
        packs[label] = (side, p)
        out["inputs"][label] = {
            "format": fmt,
            "file": os.path.basename(path),
            "side": ex.frac_str(side),
            "side_floor_40": ex.dec_floor(side, 40),
            "census": census(p),
        }
    for spec in argv[split + 1 :]:
        v, a = spec.split(":")
        sv, pv = packs[v]
        sa, pa = packs[a]
        rec = {
            "view": v,
            "against": a,
            "side_of_against_minus_side_of_view_exact": ex.frac_str(sa - sv),
            "side_of_against_minus_side_of_view": ex.sci(sa - sv, 12),
            "nearest_centres": place(pv, pa, float(sv), float(sa)),
        }
        out["pairs"].append(rec)
        nc = rec["nearest_centres"]
        print(
            f"{v} in {a}: side gap {rec['side_of_against_minus_side_of_view']} best={nc['best_symmetry_of_against']} "
            f"one_to_one={nc['nearest_is_one_to_one']} within={nc['view_squares_with_nearest_within']} "
            f"largest={nc['nearest_distance_largest']:.4f} total2={nc['total_squared_distance']:.4f}",
            flush=True,
        )
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
