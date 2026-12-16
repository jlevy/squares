"""Exact loader and premise checker for a JSON rectangle field (review of issue 1286).

Clean-room: written before either attachment of issue 1286 or the upstream archive was
downloaded. The format (`n`, `L`, `rectangles[].rectangle`, `rectangles[].mass`,
`total_mass`, `points`) is known from this repository's 1246 review packet, not from the
source's programs.

Decides nothing about capture. It reads the field in `Fraction`, expands every row to its
eight images under the symmetries of the frame square (mass/8 on each image, coincident
images summed), and checks the premises a mass argument needs.
"""

from __future__ import annotations

import gzip
import io
import json
import zipfile
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any

Rect = tuple[Fraction, Fraction, Fraction, Fraction, Fraction]


def _frac(value: Any) -> Fraction:
    if isinstance(value, bool):
        raise ValueError("boolean where a number was expected")
    if isinstance(value, (int, Fraction)):
        return Fraction(value)
    if isinstance(value, str):
        return Fraction(value.strip())
    raise ValueError(f"unsupported number {value!r}")


def read_field_bytes(zip_path: Path | None, member: str | None, path: Path | None) -> bytes:
    """Return the raw bytes of the field file, from a zip member or a plain path."""
    if zip_path is not None:
        if member is None:
            raise ValueError("--member is required with --zip")
        with zipfile.ZipFile(zip_path) as zf:
            return zf.read(member)
    if path is None:
        raise ValueError("no field given")
    return path.read_bytes()


def parse_field(raw: bytes) -> dict[str, Any]:
    """Parse gzip or plain JSON with every number read exactly."""
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.GzipFile(fileobj=io.BytesIO(raw)).read()
    doc = json.loads(raw.decode("utf-8"), parse_float=Fraction, parse_int=int)
    if not isinstance(doc, dict):
        raise ValueError("field is not a JSON object")
    return doc


@dataclass(frozen=True)
class Field:
    n: int
    frame: Fraction
    rows: tuple[Rect, ...]
    declared_total: Fraction | None
    points: int


def field_from_doc(doc: dict[str, Any]) -> Field:
    rows: list[Rect] = []
    for item in doc["rectangles"]:
        x0, y0, x1, y1 = (_frac(v) for v in item["rectangle"])
        rows.append((x0, y0, x1, y1, _frac(item["mass"])))
    declared = _frac(doc["total_mass"]) if "total_mass" in doc else None
    points = len(doc.get("points") or [])
    return Field(int(doc["n"]), _frac(doc["L"]), tuple(rows), declared, points)


def d4_images(r: Rect, frame: Fraction) -> list[tuple[Fraction, Fraction, Fraction, Fraction]]:
    x0, y0, x1, y1, _m = r
    fx0, fx1 = frame - x1, frame - x0
    fy0, fy1 = frame - y1, frame - y0
    return [
        (x0, y0, x1, y1),
        (fx0, y0, fx1, y1),
        (x0, fy0, x1, fy1),
        (fx0, fy0, fx1, fy1),
        (y0, x0, y1, x1),
        (fy0, x0, fy1, x1),
        (y0, fx0, y1, fx1),
        (fy0, fx0, fy1, fx1),
    ]


def expand(field: Field) -> dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction]:
    out: dict[tuple[Fraction, Fraction, Fraction, Fraction], Fraction] = {}
    for r in field.rows:
        eighth = r[4] / 8
        for img in d4_images(r, field.frame):
            out[img] = out.get(img, Fraction(0)) + eighth
    return out


def premises(field: Field, side: Fraction) -> dict[str, Any]:
    """Exact premises of the mass argument on the concentric board of the given side."""
    errors: list[str] = []
    if field.points:
        errors.append("NONEMPTY_POINTS")
    if field.frame <= 0 or side < field.frame:
        errors.append("FRAME_NOT_INSIDE_BOARD")
    total = Fraction(0)
    for idx, (x0, y0, x1, y1, m) in enumerate(field.rows):
        if not (x0 < x1 and y0 < y1):
            errors.append(f"DEGENERATE_RECT:{idx}")
        if x0 < 0 or y0 < 0 or x1 > field.frame or y1 > field.frame:
            errors.append(f"RECT_OUT_OF_FRAME:{idx}")
        if m <= 0:
            errors.append(f"NONPOSITIVE_MASS:{idx}")
        total += m
    if field.declared_total is not None and field.declared_total != total:
        errors.append("DECLARED_TOTAL_MISMATCH")
    if total >= field.n:
        errors.append("TOTAL_MASS_GE_N")
    images = expand(field)
    if sum(images.values(), Fraction(0)) != total:
        errors.append("EXPANSION_MASS_MISMATCH")
    symmetric = True
    for (x0, y0, x1, y1), m in images.items():
        for img in d4_images((x0, y0, x1, y1, m), field.frame):
            if images.get(img) != m:
                symmetric = False
                break
        if not symmetric:
            break
    if not symmetric:
        errors.append("EXPANSION_NOT_SYMMETRIC")
    return {
        "ok": not errors,
        "errors": errors[:20],
        "n": field.n,
        "frame": str(field.frame),
        "side": str(side),
        "rows": len(field.rows),
        "distinct_rectangles": len(images),
        "total_mass": str(total),
        "n_minus_total": str(Fraction(field.n) - total),
        "declared_total": None if field.declared_total is None else str(field.declared_total),
        "symmetric": symmetric,
    }


def centred_rects(field: Field) -> list[Rect]:
    """The expanded rectangles with the frame centre at the origin."""
    half = field.frame / 2
    return [
        (x0 - half, y0 - half, x1 - half, y1 - half, m)
        for (x0, y0, x1, y1), m in sorted(expand(field).items())
    ]


def scale_masses(field: Field, factor: Fraction) -> Field:
    rows = tuple((x0, y0, x1, y1, m * factor) for x0, y0, x1, y1, m in field.rows)
    declared = None if field.declared_total is None else field.declared_total * factor
    return Field(field.n, field.frame, rows, declared, field.points)
