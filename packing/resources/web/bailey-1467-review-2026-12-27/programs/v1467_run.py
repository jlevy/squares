#!/usr/bin/env python3
"""Both exact routes, the encodings, the copies and the controls for issue 1467 (n = 72).

Written by lane-v-1227 after the source's certificate, witness, README and licences had
been read as text, and before any route ran. No program of the source is opened or run.
Two programs of this repository's earlier review packets are imported unchanged from
their places: `r1318_exact.py` of the 1318 packet (Route 2) and `rub_run.py` of the 23
December packet, whose `route1`, `same`, `corners_document` and `mutants` are Route 1,
the agreement test and the five controls of that review.

  Custody     every retained source file against the import packet's subtree manifest.
  Certificate n072.cert.json read here with `json` and `Fraction` only, and written as a
              pin (`n H D`, then `x y t`, D the least common denominator), the 1318
              format, so Route 2 reads it with its own `parse_pin`.
  Route 1     sqpack.witness on the Witness/v2 file: as submitted, validated as if it sat
              beside this repository's schema; then on the admitted copy, whose corner
              strings are the source's and whose only changes the receipt names.
  Route 2     r1318_exact.decide on the pin, on the witness as submitted (a PyYAML
              mapping) and on the admitted copy (read with `json`).
  Agreement   side, least wall clearance and least pair gap equal across the routes;
              the pin and the witness give the same corners in file order.
  Copies      a centre-basis copy built from the certificate, for the maintained
              measurement tools, held to both routes and to the pin's corners.
  Standing    W-known-best-n072 on both routes, and the exact gain.
  Controls    K0, K1, K2, K4, K5 of the precedent, and KS1 and KS2 at exact contact and
              1e-60 past it, each a corners document in JSON decided by both routes.

    python3 -I v1467_run.py --source DIR --manifest FILE --standing FILE \
        --schema packing/witnesses/witness.schema.yaml --exact DIR --precedent DIR \
        --work DIR --out DIR
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
import time
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Any

import yaml

F = Fraction
RATIONAL = re.compile(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?")
SHARP = F(1, 10**60)
N = 72
CLAIMED12 = "8.999562863581"
STATED_SIDE = (
    "89995628635800467964949993500516855554773/10000000000000000000000000000000000000000"
)
CERTIFICATE = "n072/n072.cert.json"
WITNESS = "n072/n072_witness.yaml"
CLAIM = {
    "coordinate_provenance": "reported",
    "method": "exact-algebraic",
    "limitations": (
        "Admitted copy of a review lane: the source's corners unchanged, ids renumbered "
        "from 1 and this claim block added so this repository's loader reads it."
    ),
}


def digest(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def text_digest(text: str) -> dict[str, Any]:
    data = text.encode("utf-8")
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def say(*parts: object) -> None:
    sys.stdout.write(" ".join(str(p) for p in parts) + "\n")
    sys.stdout.flush()


def custody(source: Path, manifest: Path) -> dict[str, Any]:
    listed: dict[str, str] = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        sha, _, rel = line.partition("  ")
        listed[rel.removeprefix("./")] = sha
    rows = []
    for path in sorted(p for p in source.rglob("*") if p.is_file()):
        rel = path.relative_to(source).as_posix()
        d = digest(path)
        rows.append({"path": rel, **d, "listed_sha256": listed.get(rel)})
        rows[-1]["match"] = rows[-1]["listed_sha256"] == d["sha256"]
    return {
        "manifest": manifest.name,
        "manifest_rows": len(listed),
        "retained_files": len(rows),
        "retained_bytes": sum(r["bytes"] for r in rows),
        "all_retained_match": all(r["match"] for r in rows),
        "listed_not_retained": sorted(set(listed) - {r["path"] for r in rows}),
        "files": rows,
    }


def rational(value: object, where: str) -> F:
    if not isinstance(value, str) or not RATIONAL.fullmatch(value):
        message = f"{where}: not a rational string"
        raise SystemExit(message)
    return F(value)


def read_certificate(path: Path) -> dict[str, Any]:
    """The certificate as numbers, and the same numbers as pin text."""
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict):
        raise SystemExit("certificate is not an object")
    if document.get("format") != "square-packing-certificate/1":
        raise SystemExit("certificate format is not square-packing-certificate/1")
    n = document.get("n")
    squares = document.get("squares")
    if type(n) is not int or n != N or not isinstance(squares, list) or len(squares) != n:
        raise SystemExit("certificate does not state 72 squares")
    side = rational(document.get("side"), "side")
    poses: list[tuple[F, F, F]] = []
    for index, square in enumerate(squares):
        if not isinstance(square, dict) or set(square) != {"x", "y", "t"}:
            message = f"square {index} is not exactly x, y, t"
            raise SystemExit(message)
        poses.append(
            tuple(rational(square[key], f"square {index} {key}") for key in ("x", "y", "t"))
        )
    common = lcm(side.denominator, *(v.denominator for pose in poses for v in pose))
    scaled = [[v * common for v in pose] for pose in poses]
    if (
        any(v.denominator != 1 for row in scaled for v in row)
        or (side * common).denominator != 1
    ):
        raise SystemExit("common denominator does not clear every value")
    lines = [f"{n} {int(side * common)} {common}"]
    lines += [" ".join(str(int(v)) for v in row) for row in scaled]
    pin = "\n".join(lines) + "\n"
    ts = [pose[2] for pose in poses]
    return {
        "side": side,
        "poses": poses,
        "pin": pin,
        "record": {
            "top_level_keys": sorted(document),
            "meta": document.get("meta"),
            "n": n,
            "side": str(side),
            "side_is_stated_side": side == F(STATED_SIDE),
            "common_denominator": str(common),
            "common_denominator_digits": len(str(common)),
            "common_denominator_is_power_of_ten": str(common)
            == "1" + "0" * (len(str(common)) - 1),
            "squares_with_t_zero": sum(t == 0 for t in ts),
            "distinct_t": len(set(ts)),
            "t_range": [str(min(ts)), str(max(ts))],
            "pin": text_digest(pin),
        },
    }


def schema_problems(witness: Any, schema_path: Path, sq: Any) -> list[dict[str, str]]:
    """Every problem the witness schema finds, for the record (the loader stops at one)."""
    from jsonschema import Draft202012Validator  # noqa: PLC0415

    schema = sq.load_yaml(schema_path.read_text(encoding="utf-8"))
    found = sorted(
        Draft202012Validator(schema).iter_errors(witness), key=lambda error: list(error.path)
    )
    return [
        {"at": ".".join(str(p) for p in e.path) or "witness", "message": e.message[:160]}
        for e in found
    ]


def route1_as_submitted(path: Path, schema: Path, sq: Any) -> dict[str, Any]:
    started = time.perf_counter()
    text = path.read_text(encoding="utf-8")
    document = sq.load_yaml(text)
    inner = document.get("witness") if isinstance(document, dict) else None
    row: dict[str, Any] = {
        "softschema_as_submitted": document.get("softschema")
        if isinstance(document, dict)
        else None,
        "witness_keys_as_submitted": sorted(inner) if isinstance(inner, dict) else None,
        "schema_problems": schema_problems(inner, schema, sq)
        if isinstance(inner, dict)
        else None,
    }
    try:
        witness = sq.validate_witness_document(document, path=schema.parent / path.name)
        result, _ = sq.exact_verify(witness, rational_backend="gmp")
        row |= {"loader_as_submitted": "accepted", "valid": bool(result["verification_passed"])}
    except (sq.WitnessError, KeyError, TypeError, ValueError) as error:
        row |= {
            "loader_as_submitted": "refused",
            "valid": False,
            "error_kind": getattr(error, "kind", type(error).__name__),
            "error": str(error)[:300],
        }
    row["seconds"] = round(time.perf_counter() - started, 2)
    return row


def admitted_copy(document: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    inner = copy.deepcopy(document["witness"])
    changes: list[str] = []
    squares = []
    for k, square in enumerate(inner["squares"]):
        if set(square) != {"id", "corners"}:
            message = f"square {k} is not exactly id and corners"
            raise SystemExit(message)
        squares.append({"id": k + 1, "corners": square["corners"]})
    if [s["id"] for s in inner["squares"]] != list(range(len(squares))):
        raise SystemExit("source ids are not 0 to n - 1 in file order")
    changes.append("square ids 0 to 71 in file order renumbered 1 to 72")
    inner["squares"] = squares
    if "claim" in inner:
        raise SystemExit("the source witness has a claim block; this copy would replace it")
    inner["claim"] = CLAIM
    changes.append("witness.claim added: reported, exact-algebraic, a limitations line")
    meta = dict(document["softschema"])
    added = {"schema": "witness.schema.yaml", "envelope": "witness", "status": "enforced"}
    for key, value in added.items():
        if key in meta:
            message = f"softschema already names {key}"
            raise SystemExit(message)
        meta[key] = value
    changes.append(
        "softschema.schema, envelope and status added (witness.schema.yaml, witness, enforced)"
    )
    return {"softschema": meta, "witness": inner}, changes


def center_basis_copy(side: F, poses: list[tuple[F, F, F]]) -> dict[str, Any]:
    squares = []
    for k, (x, y, t) in enumerate(poses, start=1):
        c, s = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        squares.append({"id": k, "center": [str(x), str(y)], "basis": [str(c), str(s)]})
    return {
        "softschema": {
            "contract": "packing.squares:Witness/v2",
            "schema": "witness.schema.yaml",
            "envelope": "witness",
            "status": "enforced",
        },
        "witness": {
            "id": "W-lane-v-1227-n072-center-basis",
            "n": len(poses),
            "side": str(side),
            "square_size": "1",
            "representation": "center-basis",
            "scalar": {"kind": "rational"},
            "coordinates": {
                "origin": "lower-left",
                "axes": "x-right-y-up",
                "angle_unit": "not-applicable",
            },
            "claim": {
                **CLAIM,
                "limitations": (
                    "Centre-basis copy of a review lane, built from n072.cert.json: centre "
                    "(x, y), basis ((1 - t^2)/(1 + t^2), 2t/(1 + t^2)). For the maintained "
                    "measurement tools; not a result."
                ),
            },
            "squares": squares,
        },
    }


def r2(clean: Any, loader: Any) -> dict[str, Any]:
    try:
        return clean.decide(loader())
    except clean.Refused as error:
        return {"valid": False, "problems": [f"refused at load: {error}"]}


def same_corners(a: Any, b: Any) -> dict[str, Any]:
    in_order = a.side == b.side and a.quads == b.quads
    as_sets = a.side == b.side and [set(q) for q in a.quads] == [set(q) for q in b.quads]
    return {
        "same_side": a.side == b.side,
        "same_corners_in_order": in_order,
        "same_corner_sets": as_sets,
    }


def sharp_controls(clean: Any, rub: Any, packing: Any) -> dict[str, tuple[Any, str, bool]]:
    """KS1 and KS2: exact contact (accepted) and 1e-60 past it (refused)."""
    decision = clean.decide(packing)
    side, base = packing.side, list(packing.quads)
    i, j = decision["least_pair"]
    gap = F(decision["least_pair_gap"])
    quads = [clean.counter_clockwise(q) for q in base]
    best: tuple[F, Any, int] | None = None
    for quad in (quads[i], quads[j]):
        for axis in (clean.sub(quad[1], quad[0]), clean.sub(quad[2], quad[1])):
            ilo, ihi = clean.shadow(quads[i], axis)
            jlo, jhi = clean.shadow(quads[j], axis)
            for value, direction in ((jlo - ihi, -1), (ilo - jhi, 1)):
                if best is None or value > best[0]:
                    best = (value, axis, direction)
    assert best is not None
    assert best[0] == gap
    _, axis, direction = best
    out: dict[str, tuple[Any, str, bool]] = {}
    for name, step, note, refuse in (
        ("KS1_pair_contact", gap, "moved by exactly the least gap", False),
        ("KS1_pair_past_1e-60", gap + SHARP, "moved by the least gap + 1e-60", True),
    ):
        moved = list(base)
        moved[j] = rub.shift(base[j], direction * step * axis[0], direction * step * axis[1])
        out[name] = (
            rub.corners_document(side, moved),
            f"square {j} {note} toward square {i} (0-based), along the pair's best axis",
            refuse,
        )
    extent = max(max(x, y) for quad in base for x, y in quad)
    out["KS2_box_at_extent"] = (
        rub.corners_document(extent, base),
        "side set to the greatest corner coordinate",
        False,
    )
    out["KS2_box_past_1e-60"] = (
        rub.corners_document(extent - SHARP, base),
        "side set to the greatest corner coordinate - 1e-60",
        True,
    )
    return out


def run_controls(
    clean: Any, rub: Any, packing: Any, schema: Path, work: Path
) -> dict[str, Any]:
    plan = {**rub.mutants(clean, packing), **sharp_controls(clean, rub, packing)}
    rows: dict[str, Any] = {}
    for name, (mutant, note, must_refuse) in plan.items():
        path = work / f"control-{name}.json"
        path.write_text(json.dumps(mutant), encoding="utf-8")
        c1 = rub.route1(path, schema)
        c2 = r2(clean, lambda p=path: clean.parse_witness_json(p.read_text(encoding="utf-8")))
        refused1, refused2 = not c1["valid"], not c2["valid"]
        as_expected = (
            (refused1 and refused2) if must_refuse else (not refused1 and not refused2)
        )
        margins: dict[str, Any] = {}
        if name == "KS1_pair_contact":
            margins = {
                "route1_least_pair_gap_is_0": c1.get("minimum_best_pair_gap") is not None
                and F(c1["minimum_best_pair_gap"]) == 0,
                "route2_least_pair_gap_is_0": c2.get("least_pair_gap") == "0",
            }
        if name == "KS2_box_at_extent":
            margins = {
                "route1_least_wall_clearance_is_0": c1.get("minimum_containment_clearance")
                is not None
                and F(c1["minimum_containment_clearance"]) == 0,
                "route2_least_wall_clearance_is_0": c2.get("least_wall_clearance") == "0",
            }
        as_expected = as_expected and all(margins.values())
        say(name, "refused", refused1, refused2, "as_expected", as_expected)
        rows[name] = {
            "perturbation": note,
            "must_be_refused": must_refuse,
            "document": {"file": path.name, **digest(path)},
            "route1_refused": refused1,
            "route1_reason": c1.get("error") or c1.get("failures_first"),
            "route1_failure_count": c1.get("failure_count"),
            "route1_least_pair_gap": c1.get("minimum_best_pair_gap"),
            "route1_least_wall_clearance": c1.get("minimum_containment_clearance"),
            "route2_refused": refused2,
            "route2_reason": c2.get("problems"),
            "route2_method_ab_disagreements": c2.get("method_ab_disagreements"),
            "route2_least_pair_gap": c2.get("least_pair_gap"),
            "route2_least_wall_clearance": c2.get("least_wall_clearance"),
            **margins,
            "as_expected": as_expected,
        }
    return {
        "controls_total": len(rows),
        "as_expected": sum(r["as_expected"] for r in rows.values()),
        "controls": rows,
    }


def strings(value: Any) -> Any:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: strings(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [strings(v) for v in value]
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    for name in (
        "source",
        "manifest",
        "standing",
        "schema",
        "exact",
        "precedent",
        "work",
        "out",
    ):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.exact.resolve()))
    sys.path.insert(0, str(args.precedent.resolve()))
    import r1318_exact as clean  # noqa: PLC0415
    import rub_run as rub  # noqa: PLC0415

    sq = rub.sq
    args.work.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    schema = args.schema.resolve()
    meta = {"program": "v1467_run.py", "python": sys.version.split()[0], "n": N, "issue": 1467}
    write = lambda name, payload: (args.out / name).write_text(  # noqa: E731
        json.dumps({**meta, **strings(payload)}, indent=1) + "\n", encoding="utf-8"
    )

    held = custody(args.source, args.manifest)
    write("custody.json", held)
    say("custody", held["retained_files"], "match", held["all_retained_match"])

    certificate = read_certificate(args.source / CERTIFICATE)
    pin_path = args.work / "n072.pin"
    pin_path.write_text(certificate["pin"], encoding="ascii")
    witness_path = args.source / WITNESS
    submitted = yaml.load(witness_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    admitted, changes = admitted_copy(submitted)
    admitted_text = json.dumps(admitted)
    admitted_path = args.work / "n072-admitted-corners.json"
    admitted_path.write_text(admitted_text, encoding="utf-8")
    corners_unchanged = [s["corners"] for s in admitted["witness"]["squares"]] == [
        s["corners"] for s in submitted["witness"]["squares"]
    ]
    basis = center_basis_copy(certificate["side"], certificate["poses"])
    basis_path = args.work / "n072-center-basis.json"
    basis_path.write_text(json.dumps(basis), encoding="utf-8")

    r1_submitted = route1_as_submitted(witness_path, schema, sq)
    r1 = rub.route1(admitted_path, schema)
    r1_basis = rub.route1(basis_path, schema)
    say("route1 submitted", r1_submitted["loader_as_submitted"], r1_submitted.get("error", ""))
    say("route1 admitted", r1["valid"], r1.get("seconds"), "basis", r1_basis["valid"])

    r2_submitted = r2(clean, lambda: clean.parse_witness_corners(submitted))
    r2_admitted = r2(clean, lambda: clean.parse_witness_json(admitted_text))
    r2_pin = r2(clean, lambda: clean.parse_pin(certificate["pin"]))
    r2_basis = r2(clean, lambda: clean.from_center_basis(basis))
    say("route2 submitted", r2_submitted["valid"], r2_submitted.get("problems"))
    say(
        "route2 admitted",
        r2_admitted["valid"],
        "pin",
        r2_pin["valid"],
        "basis",
        r2_basis["valid"],
    )

    packing_w = clean.parse_witness_json(admitted_text)
    packing_p = clean.parse_pin(certificate["pin"])
    packing_b = clean.from_center_basis(basis)
    side = packing_p.side
    agreement = {
        "route1_vs_route2_admitted": rub.same(r1, r2_admitted),
        "route1_vs_route2_pin": rub.same(r1, r2_pin),
        "route1_basis_vs_route2_pin": rub.same(r1_basis, r2_pin),
        "pin_vs_witness": same_corners(packing_p, packing_w),
        "basis_vs_pin": same_corners(packing_b, packing_p),
        "certificate_side_is_witness_side": certificate["side"]
        == F(str(submitted["witness"]["side"])),
        "submitted_only_problem_is_ids": r2_submitted.get("problems")
        == ["ids do not run 1..n in file order"],
    }
    bound = {
        "side": side,
        "side_decimal_50": clean.decimal_text(side, 50),
        "claimed12": CLAIMED12,
        "side_le_claimed": side <= F(CLAIMED12),
        "claimed_is_exact_ceil12": clean.ceil_at(side, 12) == F(CLAIMED12),
        "below_9_exact": F(9) - side,
        "below_9_decimal_45": clean.decimal_text(F(9) - side, 45),
        "claimed12_below_9": F(9) - F(CLAIMED12),
    }
    copies = {
        "pin": {"file": pin_path.name, **digest(pin_path)},
        "admitted_corners": {
            "file": admitted_path.name,
            **digest(admitted_path),
            "changes": changes,
            "corner_strings_unchanged": corners_unchanged,
        },
        "center_basis": {"file": basis_path.name, **digest(basis_path)},
    }
    write("certificate-read.json", certificate["record"])
    write("copies.json", copies)
    write(
        "route1-sqpack-n0072.json",
        {
            "witness_as_submitted": {**r1_submitted, **digest(witness_path)},
            "admitted_copy": {**r1, **copies["admitted_corners"]},
            "center_basis_copy": {**r1_basis, **copies["center_basis"]},
        },
    )
    write(
        "route2-cleanroom-n0072.json",
        {
            "pin": {**r2_pin, **copies["pin"]},
            "witness_as_submitted_via_pyyaml": {**r2_submitted, **digest(witness_path)},
            "admitted_copy_via_json": {**r2_admitted, **copies["admitted_corners"]},
            "center_basis_copy": {**r2_basis, **copies["center_basis"]},
        },
    )
    write("agreement-n0072.json", {"agreement": agreement, "bound": bound})

    standing = args.standing
    s1 = rub.route1(standing, schema, beside=standing)
    s2 = r2(
        clean,
        lambda: clean.parse_witness_corners(
            yaml.load(standing.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        ),
    )
    old = F(s2["side"]) if s2.get("side") else None
    write(
        "standing-comparison-n0072.json",
        {
            "standing_file": standing.name,
            **digest(standing),
            "standing_witness_id": s1.get("witness_id"),
            "route1_valid": s1["valid"],
            "route2_valid": s2["valid"],
            "routes_agree_exactly": rub.same(s1, s2),
            "side": old,
            "touching_pairs_route2": s2.get("touching_pairs"),
            "least_pair_gap": s2.get("least_pair_gap"),
            "new_side": side,
            "gain_exact": None if old is None else old - side,
            "gain_decimal_45": None if old is None else clean.decimal_text(old - side, 45),
            "new_strictly_below_standing": None if old is None else side < old,
        },
    )
    say("standing", s1["valid"], s2["valid"], old)

    controls = run_controls(clean, rub, packing_w, schema, args.work)
    write("controls-n0072.json", controls)

    ok = bool(
        held["all_retained_match"]
        and r1["valid"]
        and r1_basis["valid"]
        and r2_admitted["valid"]
        and r2_pin["valid"]
        and r2_basis["valid"]
        and agreement["route1_vs_route2_admitted"]
        and agreement["route1_vs_route2_pin"]
        and agreement["route1_basis_vs_route2_pin"]
        and agreement["pin_vs_witness"]["same_corners_in_order"]
        and agreement["basis_vs_pin"]["same_corners_in_order"]
        and agreement["certificate_side_is_witness_side"]
        and bound["claimed_is_exact_ceil12"]
        and side < 9
        and controls["as_expected"] == controls["controls_total"]
    )
    say("side", bound["side_decimal_50"], "ceil12", bound["claimed_is_exact_ceil12"])
    say("ALL_OK", ok, "controls", controls["as_expected"], "/", controls["controls_total"])
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
