#!/usr/bin/env python3
"""Route 1, Route 2, the controls and the standing comparison for issues 1359 to 1372.

Written by lane-rub after the folders' listings, READMEs and data files were read and
before any program of either source was opened. Adapted from r1318_run.py of the 1318
packet, which this lane read before its plan freeze. The clean-room verifier is that
packet's r1318_exact.py, imported unchanged from its place.

  Route 1   sqpack.witness.exact_verify(rational_backend="gmp") over all pairs, on the
            Witness/v2 file as submitted, validated as if it sat beside this
            repository's schema.
  Route 2   r1318_exact.decide, twice per subject: on the integer certificate (.pin,
            read by r1318_exact.parse_pin, so no input file and no parser is shared with
            Route 1) and on the Witness/v2 file, which is block YAML in center-basis
            form and so reaches r1318_exact.from_center_basis through PyYAML.
            The two must agree with each other and with Route 1 exactly on side, least
            wall clearance and least pair gap, and the two encodings must give the same
            four corners for every square in file order.
  Controls  K0 (the subject rewritten as a corners document, which both routes must
            ACCEPT) and K1, K2, K4, K5 of controls-plan.json, each a whole corners
            Witness/v2 document in JSON, which both routes must refuse.
  Standing  the standing witness of the count, held to the partition receipt's digest
            where one exists, decided by both routes and compared exactly.

    python3 -I rub_run.py --subjects subjects.json --src-dw DIR --src-cu DIR \
        --standing-dir DIR --standing-110 FILE --schema packing/witnesses/witness.schema.yaml \
        --exact DIR_OF_r1318_exact --work DIR --out DIR [--counts 548 ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

import sqpack.witness as sq
from sqpack.witness import WitnessError, exact_verify

F = Fraction
EPS = F(1, 10**30)
SCALE = 1 - F(1, 10**9)


def digest(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def say(*parts: object) -> None:
    sys.stdout.write(" ".join(str(p) for p in parts) + "\n")
    sys.stdout.flush()


def route1(path: Path, schema: Path, beside: Path | None = None) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        document = sq.load_yaml(path.read_text(encoding="utf-8"))
        named = (
            (document.get("softschema") or {}).get("schema")
            if isinstance(document, dict)
            else None
        )
        if beside is None and named is not None and named != schema.name:
            kind, text = "schema-name", f"softschema.schema is {named!r}"
            raise WitnessError(kind, text)  # noqa: TRY301
        witness = sq.validate_witness_document(
            document, path=beside or schema.parent / path.name
        )
        result, report = exact_verify(witness, rational_backend="gmp")
    except (WitnessError, ValueError, ZeroDivisionError, KeyError, TypeError) as error:
        return {
            "valid": False,
            "refused_at": "load-or-materialize",
            "error": f"{type(error).__name__}: {str(error)[:300]}",
            "seconds": round(time.perf_counter() - started, 2),
        }
    inner = document["witness"] if isinstance(document, dict) and "witness" in document else {}
    return {
        "valid": bool(result["verification_passed"]),
        "loader_as_submitted": "accepted",
        "softschema_schema_named": named,
        "witness_id": inner.get("id"),
        "claim_as_submitted": inner.get("claim"),
        "source_as_submitted": inner.get("source"),
        "representation": inner.get("representation"),
        "n": result["n"],
        "side": result["side"],
        "pairs_tested": result["pairs_tested"],
        "touching_pairs": getattr(report, "touching_pairs", None),
        "container_contacts": getattr(report, "container_contacts", None),
        "minimum_containment_clearance": result["minimum_containment_clearance"],
        "minimum_best_pair_gap": result["minimum_best_pair_gap"],
        "failure_count": len(result["failures"]),
        "failures_first": [list(f) for f in result["failures"][:4]],
        "seconds": round(time.perf_counter() - started, 2),
    }


def same(r1: dict[str, Any], r2: dict[str, Any]) -> bool:
    try:
        return (
            F(r1["side"]) == F(r2["side"])
            and F(r1["minimum_containment_clearance"]) == F(r2["least_wall_clearance"])
            and F(r1["minimum_best_pair_gap"]) == F(r2["least_pair_gap"])
            and bool(r2["least_pair_gap_is_global"])
        )
    except KeyError, TypeError, ValueError:
        return False


def corners_document(side: F, quads: list[Any]) -> dict[str, Any]:
    body: dict[str, Any] = {
        "id": "W-lane-rub-control",
        "n": len(quads),
        "side": str(side),
        "square_size": "1",
        "representation": "corners",
        "scalar": {"kind": "rational"},
        "coordinates": {
            "origin": "lower-left",
            "axes": "x-right-y-up",
            "angle_unit": "not-applicable",
        },
        "claim": {
            "coordinate_provenance": "reported",
            "method": "exact-algebraic",
            "limitations": "A control document of a review lane; not a result.",
        },
        "squares": [
            {"id": k, "corners": [[str(x), str(y)] for x, y in quad]}
            for k, quad in enumerate(quads, start=1)
        ],
    }
    return {
        "softschema": {
            "contract": "packing.squares:Witness/v2",
            "schema": "witness.schema.yaml",
            "envelope": "witness",
            "status": "enforced",
        },
        "witness": body,
    }


def shift(quad: Any, dx: F, dy: F) -> Any:
    return tuple((x + dx, y + dy) for x, y in quad)


def mutants(clean: Any, packing: Any) -> dict[str, tuple[Any, str, bool]]:
    """name -> (document, note, must_be_refused)."""
    decision = clean.decide(packing)
    if not decision["valid"]:
        raise SystemExit(f"subject is not valid, no controls: {decision['problems'][:3]}")
    side = packing.side
    base = list(packing.quads)
    out: dict[str, tuple[Any, str, bool]] = {
        "K0_unchanged_corners": (
            corners_document(side, base),
            "the subject rewritten as corners, unchanged",
            False,
        )
    }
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
    step = gap + EPS
    k1 = list(base)
    k1[j] = shift(base[j], direction * step * axis[0], direction * step * axis[1])
    out["K1_tightest_pair_overlap"] = (
        corners_document(side, k1),
        f"square {j} moved gap + 1e-30 toward square {i} (0-based)",
        True,
    )
    extent = max(max(x, y) for quad in base for x, y in quad)
    out["K2_box_shrink"] = (
        corners_document(extent - EPS, base),
        "side set to the greatest corner coordinate - 1e-30",
        True,
    )
    k4 = list(base)
    k4[-1] = base[0]
    out["K4_duplicate_square"] = (
        corners_document(side, k4),
        "last square given the first square's corners",
        True,
    )
    k5 = []
    for quad in base:
        cx = sum(p[0] for p in quad) / 4
        cy = sum(p[1] for p in quad) / 4
        k5.append(shift(quad, (SCALE - 1) * cx, (SCALE - 1) * cy))
    out["K5_scale_1e-9"] = (
        corners_document(side * SCALE, k5),
        "every centre and the side multiplied by 1 - 1e-9, each square translated rigidly",
        True,
    )
    return out


def r2(clean: Any, loader: Any) -> dict[str, Any]:
    try:
        return clean.decide(loader())
    except clean.Refused as error:
        return {"valid": False, "problems": [f"refused at load: {error}"]}


def load_basis(clean: Any, path: Path) -> Any:
    document = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    return clean.from_center_basis(document)


def run_count(clean: Any, subject: dict[str, Any], args: argparse.Namespace) -> bool:
    n = subject["n"]
    src = args.src_dw if subject["source"] == "dw" else args.src_cu
    witness, pin = src / subject["witness"], src / subject["pin"]
    schema = args.schema.resolve()
    meta = {
        "program": "rub_run.py",
        "python": sys.version.split()[0],
        "n": n,
        "issue": subject["issue"],
    }
    outputs: dict[str, Any] = {}

    r1 = route1(witness, schema)
    say(n, "route1", r1["valid"], r1.get("seconds"), r1.get("error", ""))
    r2w = r2(clean, lambda: load_basis(clean, witness))
    r2p = r2(clean, lambda: clean.parse_pin(pin.read_text(encoding="ascii")))
    say(n, "route2", r2w["valid"], r2p["valid"])
    agree = same(r1, r2w) and same(r1, r2p)
    packing_w = load_basis(clean, witness)
    packing_p = clean.parse_pin(pin.read_text(encoding="ascii"))
    encodings_equal = packing_w.side == packing_p.side and packing_w.quads == packing_p.quads
    side = packing_p.side
    claimed = F(subject["claimed12"])
    extra = {
        "claimed12": subject["claimed12"],
        "side_le_claimed": side <= claimed,
        "claimed_is_exact_ceil12": clean.ceil_at(side, 12) == claimed,
        "routes_agree_exactly": agree,
        "encodings_same_corners_in_file_order": encodings_equal,
    }
    ok = bool(
        r1["valid"]
        and r2w["valid"]
        and r2p["valid"]
        and agree
        and encodings_equal
        and side <= claimed
    )
    outputs["route1-sqpack"] = {**r1, **digest(witness), **extra}
    outputs["route2-cleanroom"] = {
        "witness_center_basis_via_pyyaml": {**r2w, **digest(witness)},
        "pin": {**r2p, **digest(pin)},
        **extra,
    }

    if n == 110:
        spath, listed = args.standing_110, None
    else:
        spath = args.standing_dir / f"n-{n:04d}.yaml"
        receipt = json.loads((args.standing_dir / "_receipt.json").read_text(encoding="utf-8"))
        listed = next((e["sha256"] for e in receipt["files"] if e["path"] == spath.name), None)
    s1 = route1(spath, schema, beside=spath if n == 110 else None)
    s2 = r2(clean, lambda: load_basis(clean, spath))
    d = digest(spath)
    old = F(s2["side"]) if s2.get("side") else None
    say(n, "standing", s1["valid"], s2["valid"], s1.get("seconds"))
    row = {
        **d,
        "standing_file": spath.name,
        "receipt_sha256": listed,
        "receipt_match": None if n == 110 else listed == d["sha256"],
        "standing_witness_id": s1.get("witness_id"),
        "route1_valid": s1["valid"],
        "route1_error": s1.get("error"),
        "route2_valid": s2["valid"],
        "routes_agree_exactly": same(s1, s2),
        "side": None if old is None else str(old),
        "side_decimal_20": None if old is None else clean.decimal_text(old, 20),
        "least_pair_gap": s2.get("least_pair_gap"),
        "touching_pairs": s2.get("touching_pairs"),
        "route1_seconds": s1.get("seconds"),
        "new_side": str(side),
        "gain_exact": None if old is None else str(old - side),
        "gain_decimal_30": None if old is None else clean.decimal_text(old - side, 30),
        "new_strictly_below_standing": None if old is None else side < old,
    }
    outputs["standing-comparison"] = row
    ok_s = bool(
        s1["valid"]
        and s2["valid"]
        and row["routes_agree_exactly"]
        and row["receipt_match"] is not False
        and old is not None
        and side < old
    )

    ok_c = True
    if r2w["valid"] and not args.skip_controls:
        rows: dict[str, Any] = {}
        for name, (mutant, note, must_refuse) in mutants(clean, packing_w).items():
            path = args.work / f"n-{n:04d}-{name}.yaml"
            path.write_text(json.dumps(mutant), encoding="utf-8")
            c1 = route1(path, schema)
            c2 = r2(
                clean, lambda p=path: clean.parse_witness_json(p.read_text(encoding="utf-8"))
            )
            refused1, refused2 = not c1["valid"], not c2["valid"]
            as_expected = (
                (refused1 and refused2) if must_refuse else (not refused1 and not refused2)
            )
            say(
                n,
                name,
                "refused",
                refused1,
                refused2,
                "as_expected",
                as_expected,
                c1.get("seconds"),
            )
            rows[name] = {
                "perturbation": note,
                "must_be_refused": must_refuse,
                "route1_refused": refused1,
                "route1_reason": c1.get("error") or c1.get("failures_first"),
                "route1_failure_count": c1.get("failure_count"),
                "route2_refused": refused2,
                "route2_reason": c2.get("problems"),
                "route2_method_ab_disagreements": c2.get("method_ab_disagreements"),
                "route2_least_pair_gap": c2.get("least_pair_gap"),
                "route2_least_wall_clearance": c2.get("least_wall_clearance"),
                "as_expected": as_expected,
            }
            ok_c = ok_c and as_expected
            path.unlink()
        outputs["controls"] = {
            "controls_total": len(rows),
            "as_expected": sum(r["as_expected"] for r in rows.values()),
            "controls": rows,
        }
    for name, payload in outputs.items():
        target = args.out / f"{name}-n{n:04d}.json"
        target.write_text(json.dumps({**meta, **payload}, indent=1) + "\n", encoding="utf-8")
    say(
        n,
        "DONE ceil12",
        r2p.get("side_ceil12"),
        "ok",
        ok,
        "standing_ok",
        ok_s,
        "controls_ok",
        ok_c,
    )
    return ok and ok_s and ok_c


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--subjects", type=Path, required=True)
    parser.add_argument("--src-dw", type=Path, required=True)
    parser.add_argument("--src-cu", type=Path, required=True)
    parser.add_argument("--standing-dir", type=Path, required=True)
    parser.add_argument("--standing-110", type=Path, required=True)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--exact", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--counts", type=int, nargs="*")
    parser.add_argument("--skip-controls", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.exact.resolve()))
    import r1318_exact as clean  # noqa: PLC0415

    args.work.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    subjects = json.loads(args.subjects.read_text(encoding="utf-8"))["subjects"]
    all_ok = True
    for subject in subjects:
        if args.counts and subject["n"] not in args.counts:
            continue
        all_ok = run_count(clean, subject, args) and all_ok
    say("ALL_OK", all_ok)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
