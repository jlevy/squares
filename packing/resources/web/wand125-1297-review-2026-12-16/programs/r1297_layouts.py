"""R2 of review lane r1297: are a source's optimal layouts the eight images of Trump's packing?

Clean-room, written before any file of the reviewed source was opened. It builds the
project's exact packing over `Q(u)` (`cases.trump11.packing.build`), verifies it with the
exact separating-axis verifier (`sqpack.verify.verify_packing`, `exact_sign`), forms its
eight images under the symmetries of the box `[0, T]^2`, verifies each, and decides that
the eight differ pairwise as unlabelled layouts.

A layout is the set of its tiles and a tile is the set of its four corners, each corner
a pair of elements of `Q(u)` held by exact coefficients. Relabelling the tiles and
re-describing one tile by a quarter turn therefore change nothing.

A source's layouts are read from a JSON transcription: a list of layouts, each a list of
eleven tiles, each tile either `{"corners": [[x, y] * 4]}` or `{"centre": [x, y],
"axis": [p, q]}` with `(p, q)` a unit vector along one side. Every scalar is an
expression in `u` (the half-angle tangent), `T` (the side), `c` and `s` (cosine and sine
of the tilt, `(1 - u^2)/(1 + u^2)` and `2u/(1 + u^2)`) and rationals, with `+ - * /` and
integer powers; it is evaluated in `Q(u)`, never in floating point.

Usage, from `packing/`:

    PYTHONPATH=. uv run --frozen --all-extras --group dev python \
        resources/web/wand125-1297-review-2026-12-16/programs/r1297_layouts.py \
        [--source LAYOUTS.json] [--witness witnesses/known-best/n-011.yaml]
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

from cases.trump11 import packing as trump11
from sqpack.field import FieldElement, NumberField
from sqpack.verify import exact_sign, verify_packing

Corner = tuple[FieldElement, FieldElement]
Tile = list[Corner]
Key = frozenset[frozenset[tuple[tuple[Fraction, ...], tuple[Fraction, ...]]]]

#: The eight symmetries of the box, as (name, map on a point given the side).
SYMMETRIES = (
    ("identity", lambda x, y, _t: (x, y)),
    ("rotate-90", lambda x, y, t: (t - y, x)),
    ("rotate-180", lambda x, y, t: (t - x, t - y)),
    ("rotate-270", lambda x, y, t: (y, t - x)),
    ("mirror-x", lambda x, y, t: (t - x, y)),
    ("mirror-y", lambda x, y, t: (x, t - y)),
    ("transpose", lambda x, y, _t: (y, x)),
    ("anti-transpose", lambda x, y, t: (t - y, t - x)),
)


def key(tiles: list[Tile]) -> Key:
    """The unlabelled layout: a set of tiles, each a set of corners, exact."""
    return frozenset(
        frozenset((tuple(x.coeffs), tuple(y.coeffs)) for x, y in tile) for tile in tiles
    )


def images(tiles: list[Tile], side: FieldElement) -> dict[str, list[Tile]]:
    return {
        name: [[move(x, y, side) for x, y in tile] for tile in tiles]
        for name, move in SYMMETRIES
    }


class Evaluator:
    """Expressions over `Q(u)` in the names `u`, `T`, `c`, `s`."""

    def __init__(self, field: NumberField, side: FieldElement) -> None:
        self.field = field
        u = field.alpha
        one = field.rational(1)
        self.names = {
            "u": u,
            "T": side,
            "c": (one - u * u) / (one + u * u),
            "s": (field.rational(2) * u) / (one + u * u),
        }

    def __call__(self, text: object) -> FieldElement:
        if isinstance(text, int):
            return self.field.rational(text)
        return self._eval(ast.parse(str(text), mode="eval").body)

    def _eval(self, node: ast.expr) -> FieldElement:
        value: FieldElement | None = None
        if isinstance(node, ast.Constant) and isinstance(node.value, int):
            value = self.field.rational(node.value)
        elif isinstance(node, ast.Name) and node.id in self.names:
            value = self.names[node.id]
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            value = -self._eval(node.operand)
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            exponent = node.right
            if isinstance(exponent, ast.Constant) and isinstance(exponent.value, int):
                value = self._eval(node.left) ** exponent.value
        elif isinstance(node, ast.BinOp):
            left, right = self._eval(node.left), self._eval(node.right)
            if isinstance(node.op, ast.Add):
                value = left + right
            elif isinstance(node.op, ast.Sub):
                value = left - right
            elif isinstance(node.op, ast.Mult):
                value = left * right
            elif isinstance(node.op, ast.Div):
                value = left / right
        if value is None:
            msg = f"not read: {ast.dump(node)}"
            raise ValueError(msg)
        return value


def tile_of(spec: dict[str, Any], evaluate: Evaluator) -> Tile:
    if "corners" in spec:
        return [(evaluate(x), evaluate(y)) for x, y in spec["corners"]]
    cx, cy = (evaluate(v) for v in spec["centre"])
    p, q = (evaluate(v) for v in spec["axis"])
    if not (p * p + q * q - evaluate(1)).is_zero():
        msg = "the axis is not a unit vector"
        raise ValueError(msg)
    half = evaluate(1) / evaluate(2)
    signs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    return [
        (
            cx + half * (evaluate(a) * p - evaluate(b) * q),
            cy + half * (evaluate(a) * q + evaluate(b) * p),
        )
        for a, b in signs
    ]


def centre(tile: Tile, field: NumberField) -> tuple[Fraction, Fraction]:
    """The midpoint of a rational enclosure of the tile's centre."""
    quarter = field.rational(Fraction(1, 4))
    total_x = tile[0][0] + tile[1][0] + tile[2][0] + tile[3][0]
    total_y = tile[0][1] + tile[1][1] + tile[2][1] + tile[3][1]
    (ax, bx), (ay, by) = field.enclose(total_x * quarter), field.enclose(total_y * quarter)
    return (ax + bx) / 2, (ay + by) / 2


def place_witness(
    path: Path, standard: dict[str, list[Tile]], field: NumberField, tolerance: Fraction
) -> dict[str, Any]:
    """Which images the registered decimal witness lies within `tolerance` of, by centres
    and by angle modulo a quarter turn."""
    witness = yaml.safe_load(path.read_text(encoding="utf-8"))["witness"]
    field.refine_to(60)
    points = [
        (Fraction(sq["center"][0]), Fraction(sq["center"][1]), float(sq["angle"]) % 90.0)
        for sq in witness["squares"]
    ]
    matched: dict[str, str] = {}
    for name, tiles in standard.items():
        left = list(points)
        worst = Fraction(0)
        for tile in tiles:
            x, y = centre(tile, field)
            edge = (float(tile[1][0] - tile[0][0]), float(tile[1][1] - tile[0][1]))
            angle = math.degrees(math.atan2(edge[1], edge[0])) % 90.0
            near = [
                p
                for p in left
                if max(abs(p[0] - x), abs(p[1] - y)) <= tolerance
                and min(abs(p[2] - angle), 90.0 - abs(p[2] - angle)) < 1e-6
            ]
            if len(near) != 1:
                break
            worst = max(worst, abs(near[0][0] - x), abs(near[0][1] - y))
            left.remove(near[0])
        else:
            matched[name] = f"{float(worst):.3e}"
    return {
        "witness": witness["id"],
        "tolerance": str(tolerance),
        "images_within_tolerance": matched,
    }


def standard_images() -> tuple[
    dict[str, list[Tile]], FieldElement, NumberField, dict[str, Any]
]:
    squares, side, field = trump11.build()
    standard = images([list(sq) for sq in squares], side)
    reports = {
        name: verify_packing(tiles, side, sign=exact_sign) for name, tiles in standard.items()
    }
    keys = {name: key(tiles) for name, tiles in standard.items()}
    summary = {
        "side_40_digits": field.decimal(side, 40),
        "images_valid": {name: bool(r.valid) for name, r in reports.items()},
        "touching_pairs": {name: r.touching_pairs for name, r in reports.items()},
        "container_contacts": {name: r.container_contacts for name, r in reports.items()},
        "distinct_unlabelled_layouts": len(set(keys.values())),
    }
    return standard, side, field, summary


def compare(
    source: list[list[dict[str, Any]]],
    standard: dict[str, list[Tile]],
    side: FieldElement,
    field: NumberField,
) -> dict[str, Any]:
    evaluate = Evaluator(field, side)
    by_key = {key(tiles): name for name, tiles in standard.items()}
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for index, layout in enumerate(source):
        tiles = [tile_of(spec, evaluate) for spec in layout]
        report = verify_packing(tiles, side, sign=exact_sign)
        name = by_key.get(key(tiles))
        if name is not None:
            seen.add(name)
        rows.append(
            {"index": index, "tiles": len(tiles), "valid": bool(report.valid), "image": name}
        )
    missing = sorted(set(standard) - seen)
    return {
        "layouts": rows,
        "source_layouts": len(source),
        "distinct_images_named": len(seen),
        "images_missing": missing,
        "every_source_layout_is_an_image": all(r["image"] is not None for r in rows),
        "every_source_layout_valid": all(r["valid"] for r in rows),
        "set_equal_to_the_eight_images": bool(
            not missing and len(source) == 8 and all(r["image"] is not None for r in rows)
        ),
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--source", type=Path)
    parser.add_argument("--witness", type=Path)
    parser.add_argument("--expect-refusal", action="store_true")
    args = parser.parse_args(argv)
    standard, side, field, summary = standard_images()
    report: dict[str, Any] = {"standard": summary}
    ok = all(summary["images_valid"].values()) and summary["distinct_unlabelled_layouts"] == 8
    if args.witness:
        report["witness"] = place_witness(args.witness, standard, field, Fraction(1, 10**30))
        ok = ok and len(report["witness"]["images_within_tolerance"]) == 1
    if args.source:
        source = json.loads(args.source.read_text(encoding="utf-8"))
        report["source"] = compare(source, standard, side, field)
        equal = bool(report["source"]["set_equal_to_the_eight_images"])
        ok = ok and (equal != args.expect_refusal)
    report["ok"] = bool(ok)
    sys.stdout.write(json.dumps(report, indent=2) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
