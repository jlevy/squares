#!/usr/bin/env python3
"""Route 1 (sqpack exact, GMP, all pairs), subject controls K1-K4 on both routes, and the
exact comparison with the standing witnesses, for the review of issue 1278.

Version 2, written after the eleven witness files were fetched and their non-geometry
keys read, and before any program of the source was opened. It differs from the frozen
r1278_route1_controls.py in two places, both in route1():

  1. A document with no softschema.schema is read with the loader's own default name,
     witness.schema.yaml, where version 1 refused it. Any other name is still refused.
  2. The document is first validated exactly as submitted and that verdict is kept as
     loader_as_submitted. If it is refused and the only cause is a missing `claim`
     block, the review adds REVIEW_CLAIM to the parsed mapping in memory, validates
     again, and decides the geometry; the row then says claim_added_by_review. No
     coordinate, side, count or id is touched. Eight of the eleven subjects need this.

Reads Witness/v2 files as data. Run with the project interpreter and -I:

    python3 -I r1278_route1_controls.py --subjects subjects.json --standing-dir DIR \
        --schema packing/witnesses/witness.schema.yaml --work DIR --out DIR

subjects.json maps each count to {"path": ..., "claimed12": "..."}; --standing-dir holds
n-NNNN.yaml of corpus/n-325-1024/witnesses/v1 and its _receipt.json.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import time
from fractions import Fraction as F
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this lane's own programs only
import r1278_exact as clean  # noqa: E402

import sqpack.witness as sq  # noqa: E402
from sqpack.witness import WitnessError, exact_verify  # noqa: E402

EPS = F(1, 10**30)
REVIEW_CLAIM = {
    "coordinate_provenance": "reported",
    "method": "exact-algebraic",
    "limitations": "Claim block added by the stage 4 review of issue 1278; the file has none.",
}
SCHEMA: Path | None = None


def route1(path: Path) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        # The loader resolves softschema.schema beside the file it is given. The subject is
        # untrusted, so the document is validated as if it sat beside this repository's own
        # schema, and a file naming any other schema is refused here.
        assert SCHEMA is not None
        document = sq.load_yaml(path.read_text(encoding="utf-8"))
        named = (document.get("softschema") or {}).get("schema") if isinstance(document, dict) else None
        if named is not None and named != SCHEMA.name:
            raise WitnessError("schema-name", f"softschema.schema is {named!r}, not {SCHEMA.name!r}")
        as_submitted = "accepted"
        claim_added = False
        try:
            witness = sq.validate_witness_document(document, path=SCHEMA.parent / path.name)
        except WitnessError as error:
            as_submitted = f"refused: {error.kind}: {str(error)[:200]}"
            inner = document.get("witness") if isinstance(document, dict) else None
            if not isinstance(inner, dict) or "claim" in inner:
                raise
            document = {**document, "witness": {**inner, "claim": dict(REVIEW_CLAIM)}}
            witness = sq.validate_witness_document(document, path=SCHEMA.parent / path.name)
            claim_added = True
        result, report = exact_verify(witness, rational_backend="gmp")
    except (WitnessError, ValueError, ZeroDivisionError, KeyError, TypeError) as error:
        return {
            "valid": False,
            "refused_at": "load-or-materialize",
            "error": f"{type(error).__name__}: {str(error)[:300]}",
            "seconds": round(time.perf_counter() - started, 2),
        }
    return {
        "valid": bool(result["verification_passed"]),
        "loader_as_submitted": as_submitted,
        "softschema_schema_named": named,
        "claim_added_by_review": claim_added,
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


def route2(path: Path) -> dict[str, Any]:
    try:
        return clean.decide(clean.unwrap(clean.load(path)))
    except clean.Refused as error:
        return {"valid": False, "problems": [str(error)]}


def _init(schema: Path) -> None:
    global SCHEMA
    SCHEMA = schema


def both(path: Path) -> dict[str, Any]:
    return {"route1": route1(path), "route2": route2(path)}


def text(value: F) -> str:
    return str(value)


def shift_square(entry: dict[str, Any], representation: str, dx: F, dy: F) -> None:
    if representation == "corners":
        entry["corners"] = [
            [text(clean.rational(x) + dx), text(clean.rational(y) + dy)] for x, y in entry["corners"]
        ]
    else:
        x, y = entry["center"]
        entry["center"] = [text(clean.rational(x) + dx), text(clean.rational(y) + dy)]


def mutants(raw: dict[str, Any]) -> dict[str, tuple[dict[str, Any], str]]:
    """The four frozen subject controls of controls-plan.json, each a whole document."""
    enveloped = isinstance(raw.get("witness"), dict)
    inner = {
        name: (({**raw, "witness": mutant} if enveloped else mutant), note)
        for name, (mutant, note) in _mutants(clean.unwrap(raw)).items()
    }
    return inner


def _mutants(document: dict[str, Any]) -> dict[str, tuple[dict[str, Any], str]]:
    representation = document["representation"]
    quads, side, problems = clean.corners_of(document)
    if problems:
        raise SystemExit(f"subject is not valid, no controls: {problems[:3]}")
    decision = clean.decide(document)
    i, j = decision["least_pair"]
    gap = F(decision["least_pair_gap"])
    # the edge normal on which the pair's gap is attained, and the way square j moves
    best = None
    for quad in (quads[i], quads[j]):
        for k in (0, 1):
            axis = clean.sub(quad[k + 1], quad[k])
            ilo, ihi = clean.shadow(quads[i], axis)
            jlo, jhi = clean.shadow(quads[j], axis)
            for value, direction in ((jlo - ihi, -1), (ilo - jhi, 1)):
                if best is None or value > best[0]:
                    best = (value, axis, direction)
    assert best is not None and best[0] == gap
    _, axis, direction = best
    step = gap + EPS
    out: dict[str, tuple[dict[str, Any], str]] = {}

    k1 = copy.deepcopy(document)
    shift_square(k1["squares"][j], representation, direction * step * axis[0], direction * step * axis[1])
    out["K1_tightest_pair_overlap"] = (k1, f"square {j} moved gap + 1e-30 toward square {i}")

    extent = max(max(x, y) for quad in quads for x, y in quad)
    if document["coordinates"]["origin"] != "lower-left":
        raise SystemExit("K2 is written for lower-left coordinates")
    k2 = copy.deepcopy(document)
    k2["side"] = text(extent - EPS)
    out["K2_box_shrink"] = (k2, "side set to greatest corner coordinate - 1e-30")

    k3 = copy.deepcopy(document)
    first = k3["squares"][0]
    if representation == "corners":
        x, y = first["corners"][1]
        first["corners"][1] = [text(clean.rational(x) + EPS), y]
        note = "corner 1 of square 0 moved 1e-30 in x"
    else:
        c, s = first["basis"]
        first["basis"] = [text(clean.rational(c) + EPS), s]
        note = "basis cosine of square 0 raised by 1e-30"
    out["K3_corner_deform"] = (k3, note)

    k4 = copy.deepcopy(document)
    last = k4["squares"][-1]
    for key in ("corners", "center", "basis"):
        if key in k4["squares"][0]:
            last[key] = copy.deepcopy(k4["squares"][0][key])
    out["K4_duplicate_square"] = (k4, "last square given the first square's geometry")
    return out


def digest(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main() -> int:
    global SCHEMA
    parser = argparse.ArgumentParser()
    parser.add_argument("--subjects", type=Path, required=True)
    parser.add_argument("--standing-dir", type=Path)
    parser.add_argument("--schema", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--skip-controls", action="store_true")
    args = parser.parse_args()
    SCHEMA = args.schema.resolve()
    subjects = {int(n): v for n, v in json.loads(args.subjects.read_text()).items()}
    args.work.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()

    jobs: list[tuple[str, int, Path]] = [("subject", n, Path(v["path"])) for n, v in subjects.items()]
    receipt = None
    if args.standing_dir:
        receipt = json.loads((args.standing_dir / "_receipt.json").read_text())
        for n in subjects:
            jobs.append(("standing", n, args.standing_dir / f"n-{n:04d}.yaml"))
    control_notes: dict[tuple[int, str], str] = {}
    if not args.skip_controls:
        for n, v in subjects.items():
            for name, (mutant, note) in mutants(clean.load(Path(v["path"]))).items():
                path = args.work / f"n{n:04d}-{name}.yaml"
                path.write_text(yaml.dump(mutant, Dumper=yaml.CSafeDumper, sort_keys=False, width=10**9))
                control_notes[(n, name)] = note
                jobs.append((name, n, path))

    with Pool(args.workers, initializer=_init, initargs=(args.schema.resolve(),)) as pool:
        results = pool.map(both, [job[2] for job in jobs], chunksize=1)

    route1_out: dict[str, Any] = {}
    route2_out: dict[str, Any] = {}
    standing: dict[str, Any] = {}
    controls: dict[str, Any] = {}
    ok = True
    for (kind, n, path), result in zip(jobs, results, strict=True):
        r1, r2 = result["route1"], result["route2"]
        key = f"{n}"
        if kind == "subject":
            agree = (
                r1.get("side") == r2.get("side")
                and r1.get("minimum_containment_clearance") == r2.get("least_wall_clearance")
                and r1.get("minimum_best_pair_gap") == r2.get("least_pair_gap")
            )
            side = F(r2["side"])
            claimed = F(subjects[n]["claimed12"])
            extra = {
                **digest(path),
                "side_ceil12": clean.decimal_text(clean.ceil12(side), 12),
                "side_decimal_40": clean.decimal_text(side, 40),
                "claimed12": subjects[n]["claimed12"],
                "side_le_claimed": side <= claimed,
                "claimed_is_exact_ceil12": clean.ceil12(side) == claimed,
                "routes_agree_exactly": agree,
            }
            route1_out[key] = {**r1, **extra}
            route2_out[key] = {**r2, **extra}
            ok = ok and r1["valid"] and r2["valid"] and agree
        elif kind == "standing":
            assert receipt is not None
            d = digest(path)
            listed = receipt_digest(receipt, path.name)
            standing[key] = {
                **d,
                "receipt_sha256": listed,
                "receipt_match": listed == d["sha256"],
                "route1_valid": r1["valid"],
                "route2_valid": r2["valid"],
                "side": r1.get("side"),
                "route2_side": r2.get("side"),
                "minimum_best_pair_gap": r1.get("minimum_best_pair_gap"),
                "minimum_containment_clearance": r1.get("minimum_containment_clearance"),
                "route1_seconds": r1.get("seconds"),
            }
        else:
            refused1, refused2 = not r1["valid"], not r2["valid"]
            controls.setdefault(key, {})[kind] = {
                "perturbation": control_notes[(n, kind)],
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

    comparison: dict[str, Any] = {}
    for key, row in standing.items():
        new = F(route2_out[key]["side"])
        old = F(row["side"]) if row["side"] else None
        if old is None:
            continue
        comparison[key] = {
            "standing_side": str(old),
            "standing_ceil12": clean.decimal_text(clean.ceil12(old), 12),
            "standing_decimal_20": clean.decimal_text(old, 20),
            "new_side": str(new),
            "new_ceil12": clean.decimal_text(clean.ceil12(new), 12),
            "margin_exact": str(old - new),
            "margin_decimal_20": clean.decimal_text(old - new, 20),
            "new_strictly_below_standing": new < old,
            "standing_valid_both_routes": row["route1_valid"] and row["route2_valid"],
            "standing_receipt_match": row["receipt_match"],
        }
    args.out.mkdir(parents=True, exist_ok=True)
    meta = {"program": "r1278_route1_controls_v2.py", "python": sys.version.split()[0]}
    (args.out / "route1-sqpack.json").write_text(json.dumps({**meta, "subjects": route1_out}, indent=1) + "\n")
    (args.out / "route2-cleanroom.json").write_text(json.dumps({**meta, "subjects": route2_out}, indent=1) + "\n")
    if standing:
        (args.out / "standing-comparison.json").write_text(
            json.dumps({**meta, "standing": standing, "comparison": comparison}, indent=1) + "\n"
        )
    if controls:
        total = sum(len(v) for v in controls.values())
        refused = sum(c["route1_refused"] and c["route2_refused"] for v in controls.values() for c in v.values())
        (args.out / "controls.json").write_text(
            json.dumps({**meta, "controls_total": total, "refused_by_both": refused, "controls": controls}, indent=1) + "\n"
        )
        print(f"controls refused by both routes: {refused}/{total}")
    for key in route1_out:
        print(
            key, "R1", route1_out[key]["valid"], "R2", route2_out[key]["valid"],
            "agree", route1_out[key]["routes_agree_exactly"], route1_out[key]["side_ceil12"],
            "<=claimed", route1_out[key]["side_le_claimed"],
            comparison.get(key, {}).get("margin_decimal_20"),
        )
    print("ALL_OK", ok, "wall", round(time.perf_counter() - started, 1))
    return 0 if ok else 1


def receipt_digest(receipt: Any, name: str) -> str | None:
    """Find the SHA-256 the partition receipt lists for a file, whatever its layout."""
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            names = {str(v) for k, v in node.items() if k in ("path", "name", "file", "key") and isinstance(v, str)}
            if any(v == name or v.endswith("/" + name) for v in names):
                for k, v in node.items():
                    if "sha256" in k and isinstance(v, str):
                        found.append(v)
            for k, v in node.items():
                if (k == name or str(k).endswith("/" + name)) and isinstance(v, str):
                    found.append(v)
                elif (k == name or str(k).endswith("/" + name)) and isinstance(v, dict):
                    found.extend(x for kk, x in v.items() if "sha256" in kk and isinstance(x, str))
                walk(v)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(receipt)
    return found[0] if found else None


if __name__ == "__main__":
    raise SystemExit(main())
