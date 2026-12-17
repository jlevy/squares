#!/usr/bin/env python3
"""Route 1, Route 2, the subject controls and the standing comparison for issue 1318.

Written by lane-r1318 with r1318_exact.py, after the folder's READMEs and data files
were read and before any program of the source was opened.

  Route 1   sqpack.witness.exact_verify(rational_backend="gmp") over all pairs, on the
            Witness/v2 file as submitted. The document is validated as if it sat beside
            this repository's schema, so no file of the source can supply one, and a
            document naming any other schema is refused.
  Route 2   r1318_exact.py, twice per subject: on the integer certificate (.txt) and on
            the Witness/v2 file read with the json module. The two must agree exactly
            with each other and with Route 1 on side, least wall clearance and least
            pair gap.
  Controls  K1 to K4 of controls-plan.json, each a whole Witness/v2 document written as
            JSON, decided by both routes; each must be refused by both.
  Standing  n-NNNN.yaml of corpus/n-325-1024/witnesses/v1, held to the digest its
            _receipt.json lists, decided by both routes (Route 2 through PyYAML and
            r1318_exact.from_center_basis), and compared with the new side exactly.

One document is decided at a time. Run with the project interpreter and -I:

    python3 -I r1318_run.py --src SRC/kaggle_level_dec17 --standing-dir DIR \
        --schema packing/witnesses/witness.schema.yaml --work DIR --out DIR [--counts 544]
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this lane's own programs only
import r1318_exact as clean

import sqpack.witness as sq
from sqpack.witness import WitnessError, exact_verify

F = Fraction

EPS = F(1, 10**30)
CLAIMED12 = {544: "23.794129545300", 581: "24.593774881787", 902: "30.514078774062"}


def digest(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def route1(path: Path, schema: Path) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        document = sq.load_yaml(path.read_text(encoding="utf-8"))
        named = (
            (document.get("softschema") or {}).get("schema")
            if isinstance(document, dict)
            else None
        )
        if named is not None and named != schema.name:
            kind, text = "schema-name", f"softschema.schema is {named!r}, not {schema.name!r}"
            raise WitnessError(kind, text)  # noqa: TRY301
        witness = sq.validate_witness_document(document, path=schema.parent / path.name)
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
        "claim_as_submitted": inner.get("claim"),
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


def route2_json(path: Path) -> dict[str, Any]:
    try:
        return clean.decide(clean.parse_witness_json(path.read_text(encoding="utf-8")))
    except clean.Refused as error:
        return {"valid": False, "problems": [f"refused at load: {error}"]}


def route2_pin(path: Path) -> dict[str, Any]:
    try:
        return clean.decide(clean.parse_pin(path.read_text(encoding="ascii")))
    except clean.Refused as error:
        return {"valid": False, "problems": [f"refused at load: {error}"]}


def route2_standing(path: Path) -> dict[str, Any]:
    document = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    try:
        return clean.decide(clean.from_center_basis(document))
    except clean.Refused as error:
        return {"valid": False, "problems": [f"refused at load: {error}"]}


def same(r1: dict[str, Any], r2: dict[str, Any]) -> bool:
    """Exact agreement of Route 1 and Route 2 on side and both least margins."""
    try:
        return (
            F(r1["side"]) == F(r2["side"])
            and F(r1["minimum_containment_clearance"]) == F(r2["least_wall_clearance"])
            and F(r1["minimum_best_pair_gap"]) == F(r2["least_pair_gap"])
            and bool(r2["least_pair_gap_is_global"])
        )
    except KeyError, TypeError, ValueError:
        return False


def shifted(corners: list[list[str]], dx: F, dy: F) -> list[list[str]]:
    return [[str(F(x) + dx), str(F(y) + dy)] for x, y in corners]


def mutants(document: dict[str, Any]) -> dict[str, tuple[dict[str, Any], str]]:
    """The four frozen subject controls, each a whole document."""
    packing = clean.parse_witness_corners(document)
    decision = clean.decide(packing)
    if not decision["valid"]:
        message = f"subject is not valid, no controls: {decision['problems'][:3]}"
        raise SystemExit(message)
    i, j = decision["least_pair"]
    gap = F(decision["least_pair_gap"])
    quads = [clean.counter_clockwise(q) for q in packing.quads]
    best: tuple[F, clean.Point, int] | None = None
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
    out: dict[str, tuple[dict[str, Any], str]] = {}

    k1 = copy.deepcopy(document)
    square = k1["witness"]["squares"][j]
    square["corners"] = shifted(
        square["corners"], direction * step * axis[0], direction * step * axis[1]
    )
    out["K1_tightest_pair_overlap"] = (
        k1,
        f"square {j} moved gap + 1e-30 toward square {i} (0-based)",
    )

    extent = max(max(x, y) for quad in quads for x, y in quad)
    k2 = copy.deepcopy(document)
    k2["witness"]["side"] = str(extent - EPS)
    out["K2_box_shrink"] = (k2, "side set to the greatest corner coordinate - 1e-30")

    k3 = copy.deepcopy(document)
    x, y = k3["witness"]["squares"][0]["corners"][1]
    k3["witness"]["squares"][0]["corners"][1] = [str(F(x) + EPS), y]
    out["K3_unit_deform"] = (
        k3,
        "corner 1 of square 0 moved 1e-30 in x (the file stores corners)",
    )

    k4 = copy.deepcopy(document)
    k4["witness"]["squares"][-1]["corners"] = copy.deepcopy(
        k4["witness"]["squares"][0]["corners"]
    )
    out["K4_duplicate_square"] = (k4, "last square given the first square's corners")
    return out


def receipt_digest(receipt: dict[str, Any], name: str) -> str | None:
    for entry in receipt.get("files", []):
        if entry.get("path") == name:
            return entry.get("sha256")
    return None


def say(*parts: object) -> None:
    sys.stdout.write(" ".join(str(p) for p in parts) + "\n")
    sys.stdout.flush()


def subject(n: int, folder: Path, schema: Path) -> tuple[dict[str, Any], dict[str, Any], bool]:
    witness = folder / "witnesses" / f"n-{n:04d}.yaml"
    pin = folder / "witnesses" / f"n-{n:04d}.txt"
    r1 = route1(witness, schema)
    say(n, "route1", r1["valid"], r1.get("seconds"))
    r2w = route2_json(witness)
    say(n, "route2 witness", r2w["valid"], r2w.get("seconds"))
    r2p = route2_pin(pin)
    say(n, "route2 pin", r2p["valid"], r2p.get("seconds"))
    agree = same(r1, r2w) and same(r1, r2p)
    side = F(r2p["side"]) if r2p.get("side") else None
    claimed = F(CLAIMED12[n])
    extra = {
        "claimed12": CLAIMED12[n],
        "side_le_claimed": side is not None and side <= claimed,
        "claimed_is_exact_ceil12": side is not None and clean.ceil_at(side, 12) == claimed,
        "routes_agree_exactly": agree,
    }
    ok = bool(
        r1["valid"]
        and r2w["valid"]
        and r2p["valid"]
        and agree
        and extra["claimed_is_exact_ceil12"]
    )
    row1 = {**r1, **digest(witness), **extra}
    row2 = {"witness_json": {**r2w, **digest(witness)}, "pin": {**r2p, **digest(pin)}, **extra}
    return row1, row2, ok


def controls(n: int, folder: Path, schema: Path, work: Path) -> tuple[dict[str, Any], bool]:
    witness = folder / "witnesses" / f"n-{n:04d}.yaml"
    document = json.loads(witness.read_text(encoding="utf-8"))
    rows: dict[str, Any] = {}
    ok = True
    for name, (mutant, note) in mutants(document).items():
        path = work / f"n-{n:04d}-{name}.yaml"
        path.write_text(json.dumps(mutant), encoding="utf-8")
        r1 = route1(path, schema)
        r2 = route2_json(path)
        refused1, refused2 = not r1["valid"], not r2["valid"]
        say(n, name, "refused", refused1, refused2, r1.get("seconds"))
        rows[name] = {
            "perturbation": note,
            "route1_refused": refused1,
            "route1_reason": r1.get("error") or r1.get("failures_first"),
            "route1_failure_count": r1.get("failure_count"),
            "route2_refused": refused2,
            "route2_reason": r2.get("problems"),
            "route2_method_ab_disagreements": r2.get("method_ab_disagreements"),
            "route2_least_pair_gap": r2.get("least_pair_gap"),
            "route2_least_wall_clearance": r2.get("least_wall_clearance"),
        }
        ok = ok and refused1 and refused2
        path.unlink()
    return rows, ok


def standing(n: int, directory: Path, schema: Path, new_side: F) -> tuple[dict[str, Any], bool]:
    path = directory / f"n-{n:04d}.yaml"
    receipt = json.loads((directory / "_receipt.json").read_text(encoding="utf-8"))
    r1 = route1(path, schema)
    r2 = route2_standing(path)
    say(n, "standing", r1["valid"], r2["valid"], r1.get("seconds"))
    d = digest(path)
    listed = receipt_digest(receipt, path.name)
    old = F(r2["side"])
    row = {
        **d,
        "receipt_sha256": listed,
        "receipt_match": listed == d["sha256"],
        "route1_valid": r1["valid"],
        "route2_valid": r2["valid"],
        "routes_agree_exactly": same(r1, r2),
        "side": str(old),
        "side_decimal_20": clean.decimal_text(old, 20),
        "side_ceil12": clean.decimal_text(clean.ceil_at(old, 12), 12),
        "least_pair_gap": r2.get("least_pair_gap"),
        "least_wall_clearance": r2.get("least_wall_clearance"),
        "touching_pairs": r2.get("touching_pairs"),
        "wall_contacts": r2.get("wall_contacts"),
        "route1_pairs_tested": r1.get("pairs_tested"),
        "route1_seconds": r1.get("seconds"),
        "new_side": str(new_side),
        "margin_exact": str(old - new_side),
        "margin_decimal_30": clean.decimal_text(old - new_side, 30),
        "new_strictly_below_standing": new_side < old,
    }
    ok = bool(
        row["receipt_match"] and r1["valid"] and r2["valid"] and row["routes_agree_exactly"]
    )
    return row, ok and new_side < old


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--standing-dir", type=Path, required=True)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--counts", type=int, nargs="*", default=[544, 581, 902])
    parser.add_argument("--skip-controls", action="store_true")
    args = parser.parse_args()
    schema = args.schema.resolve()
    args.work.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    meta = {"program": "r1318_run.py", "python": sys.version.split()[0]}
    all_ok = True
    for n in args.counts:
        folder = args.src / f"n{n}"
        row1, row2, ok = subject(n, folder, schema)
        all_ok = all_ok and ok
        outputs: dict[str, Any] = {"route1-sqpack": row1, "route2-cleanroom": row2}
        row_s, ok_s = standing(n, args.standing_dir, schema, F(row2["pin"]["side"]))
        outputs["standing-comparison"] = row_s
        all_ok = all_ok and ok_s
        if not args.skip_controls:
            rows, ok_c = controls(n, folder, schema, args.work)
            outputs["controls"] = {
                "controls_total": len(rows),
                "refused_by_both": sum(
                    r["route1_refused"] and r["route2_refused"] for r in rows.values()
                ),
                "controls": rows,
            }
            all_ok = all_ok and ok_c
        for name, payload in outputs.items():
            target = args.out / f"{name}-n{n:04d}.json"
            target.write_text(
                json.dumps({**meta, "n": n, **payload}, indent=1) + "\n", encoding="utf-8"
            )
        say(
            n,
            "side_ceil12",
            row2["pin"].get("side_ceil12"),
            "agree",
            row1["routes_agree_exactly"],
            "ok",
            ok,
            ok_s,
        )
    say("ALL_OK", all_ok, "wall", round(time.perf_counter() - started, 1))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
