#!/usr/bin/env python3
"""Both exact routes, the register comparison and the tamper controls for issue 1277.

Route 1 is this repository's maintained verifier (``sqpack.witness.load_witness`` and
``exact_verify`` on the GMP backend). Route 2 is ``r1277_exact.py``. Each control of
``controls-plan.json`` writes a mutated Witness/v2 file to a scratch directory and asks
both routes to decide it from the file.

Run with the project interpreter, ``-I -B``, each witness given as ``N=PATH``::

    python3 -I -B r1277_run.py --packing PACKING --claims controls-plan.json \\
        --commit SHA --scratch DIR --out-dir OUT 127=PATH 232=PATH ...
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

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1277_exact as exact  # noqa: E402
from sqpack.witness import WitnessError, exact_verify, load_witness  # noqa: E402

EPS = Fraction(1, 10**30)


def lit(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def route1(path: Path, schema: Path) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        witness = load_witness(path, fallback_schema=schema)
        result, _ = exact_verify(witness, rational_backend="gmp")
    except WitnessError as error:
        return {"accepted": False, "refused_at": "load_witness", "detail": f"{error.kind}: {error}"[:300], "seconds": round(time.perf_counter() - started, 2)}
    return {
        "accepted": bool(result["verification_passed"]),
        "n": result["n"],
        "side": result["side"],
        "pairs_tested": result["pairs_tested"],
        "minimum_containment_clearance": result["minimum_containment_clearance"],
        "minimum_best_pair_gap": result["minimum_best_pair_gap"],
        "failures": [str(f)[:200] for f in result["failures"][:5]],
        "failure_count": len(result["failures"]),
        "seconds": round(time.perf_counter() - started, 2),
    }


def route2(path: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    started = time.perf_counter()
    raw = exact.decide_text(path.read_text(encoding="utf-8"))
    out = exact.jsonable(raw)
    out["failure_count"] = len(out["failures"])
    out["failures"] = out["failures"][:5]
    out["accepted"] = out.pop("valid")
    out["seconds"] = round(time.perf_counter() - started, 2)
    return raw, out


def shift(record: dict[str, Any], representation: str, dx: Fraction, dy: Fraction) -> None:
    if representation == "center-basis":
        cx, cy = (Fraction(str(v)) for v in record["center"])
        record["center"] = [lit(cx + dx), lit(cy + dy)]
    else:
        record["corners"] = [[lit(Fraction(str(x)) + dx), lit(Fraction(str(y)) + dy)] for x, y in record["corners"]]


def tightest_axis(first: exact.Square, second: exact.Square) -> tuple[exact.Point, Fraction, int]:
    """The edge direction of the largest gap, the gap, and the side the second lies on."""
    c1, u1, v1 = exact._frame(first)
    c2, u2, v2 = exact._frame(second)
    best: tuple[exact.Point, Fraction, int] | None = None
    for axis, (ou, ov) in ((u1, (u2, v2)), (v1, (u2, v2)), (u2, (u1, v1)), (v2, (u1, v1))):
        d = (c2[0] - c1[0]) * axis[0] + (c2[1] - c1[1]) * axis[1]
        reach = exact.HALF + (abs(ou[0] * axis[0] + ou[1] * axis[1]) + abs(ov[0] * axis[0] + ov[1] * axis[1])) / 2
        gap = abs(d) - reach
        if best is None or gap > best[1]:
            best = (axis, gap, 1 if d >= 0 else -1)
    assert best is not None
    return best


def frontier_bound(packing: Path, n: int) -> Fraction:
    text = (packing / "frontier" / f"n-{n}.md").read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---", 2)[1])

    def find(node: Any) -> Any:
        if isinstance(node, dict):
            if "verified_upper_bound" in node:
                return node["verified_upper_bound"]
            for value in node.values():
                found = find(value)
                if found is not None:
                    return found
        return None

    bound = find(front)
    return Fraction(str(bound["exact_form"]).replace(" ", "").replace("\n", ""))


def controls(document: dict[str, Any], raw: dict[str, Any], scratch: Path, schema: Path, n: int) -> list[dict[str, Any]]:
    witness = document["witness"]
    representation = witness["representation"]
    _, side, squares, _ = exact.squares_of(witness)
    i, j = raw["least_pair"]
    axis, gap, sign = tightest_axis(squares[i], squares[j])
    assert gap == raw["least_pair_gap"]
    top = max(max(p[0], p[1]) for square in squares for p in square)
    tilted = next((k for k, s in enumerate(squares) if s[0][1] != s[1][1] and s[0][0] != s[1][0]), 0)
    rows: list[dict[str, Any]] = []

    def run(name: str, expect: bool, what: str, mutate: Any) -> None:
        mutated = copy.deepcopy(document)
        mutate(mutated["witness"])
        path = scratch / f"n{n}-{name}.yaml"
        path.write_text(yaml.safe_dump(mutated, sort_keys=False, width=10**9), encoding="utf-8")
        r1 = route1(path, schema)
        _, r2 = route2(path)
        path.unlink()
        rows.append(
            {
                "n": n,
                "control": name,
                "mutation": what,
                "expected_accepted": expect,
                "route1_accepted": r1["accepted"],
                "route2_accepted": r2["accepted"],
                "as_expected": r1["accepted"] == expect and r2["accepted"] == expect,
                "route1": {k: r1.get(k) for k in ("refused_at", "detail", "failure_count", "failures", "minimum_best_pair_gap", "minimum_containment_clearance", "seconds") if r1.get(k) is not None},
                "route2": {k: r2.get(k) for k in ("failure_count", "failures", "least_pair_gap", "least_wall_clearance", "touching_pairs", "overlapping_pairs", "method_disagreements", "seconds")},
            }
        )
        print(f"  n={n} {name}: expected {'accept' if expect else 'refuse'}; route1 {r1['accepted']} route2 {r2['accepted']}", flush=True)

    def close(extra: Fraction) -> Any:
        move = -sign * (gap + extra)
        return lambda w: shift(w["squares"][j], representation, move * axis[0], move * axis[1])

    run("K1a", True, f"square {j} moved by the exact gap toward square {i}: contact", close(Fraction(0)))
    run("K1b", False, f"square {j} moved 1e-30 past contact with square {i}", close(EPS))
    run("K2a", True, "side lowered to the largest corner coordinate", lambda w: w.__setitem__("side", lit(top)))
    run("K2b", False, "side lowered 1e-30 below the largest corner coordinate", lambda w: w.__setitem__("side", lit(top - EPS)))
    run("K3a", False, "last record dropped, n unchanged", lambda w: w["squares"].pop())

    def duplicate(w: dict[str, Any]) -> None:
        kept_id = w["squares"][-1].get("id")
        w["squares"][-1] = copy.deepcopy(w["squares"][0])
        w["squares"][-1]["id"] = kept_id

    run("K3b", False, "last record overwritten with a copy of the first", duplicate)

    def stretch(w: dict[str, Any]) -> None:
        record = w["squares"][tilted]
        if representation == "center-basis":
            a, b = record["basis"]
            record["basis"] = [lit(Fraction(str(a)) * (1 + EPS)), str(b)]
        else:
            x, y = record["corners"][0]
            record["corners"][0] = [lit(Fraction(str(x)) + EPS), str(y)]

    run("K4", False, f"square {tilted}: basis or one corner off by 1e-30", stretch)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("witnesses", nargs="+", help="N=PATH")
    parser.add_argument("--packing", type=Path, required=True)
    parser.add_argument("--claims", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--no-controls", action="store_true")
    args = parser.parse_args()
    schema = args.packing / "witnesses" / "witness.schema.yaml"
    claimed = json.loads(args.claims.read_text(encoding="utf-8"))["claimed_12_place_ceilings"]
    decisions: list[dict[str, Any]] = []
    control_rows: list[dict[str, Any]] = []
    for spec in args.witnesses:
        label, _, name = spec.partition("=")
        n, path = int(label), Path(name)
        data = path.read_bytes()
        print(f"n={n} {path.name} {len(data)} bytes", flush=True)
        r1 = route1(path, schema)
        raw, r2 = route2(path)
        row: dict[str, Any] = {
            "n": n,
            "file": path.name,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "source_commit": args.commit,
            "route1_sqpack_gmp": r1,
            "route2_r1277_exact": r2,
        }
        if raw["valid"]:
            side: Fraction = raw["side"]
            top = ceiling = exact.ceiling(side)
            claim = claimed[str(n)]
            house = Fraction(str(yaml.load((args.packing / "witnesses" / "known-best" / f"n-{n}.yaml").read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)["witness"]["side"]))
            register = frontier_bound(args.packing, n)
            del top
            row["bound"] = {
                "side_exact": f"{side.numerator}/{side.denominator}",
                "side_decimal_40": exact.decimal(side),
                "side_terminating_places": exact.terminating_places(side),
                "ceiling_12": ceiling,
                "ceiling_brackets_side": Fraction(ceiling) - Fraction(1, 10**12) < side <= Fraction(ceiling),
                "claimed_12": claim,
                "ceiling_equals_claim": ceiling == claim,
                "side_at_most_claim": side <= Fraction(claim),
                "claim_minus_side": exact.scientific(Fraction(claim) - side),
                "register_exact_digits": [len(str(register.numerator)), len(str(register.denominator))],
                "register_decimal_40": exact.decimal(register),
                "register_ceiling_12": exact.ceiling(register),
                "house_witness_side_equals_register": house == register,
                "side_below_register": side < register,
                "margin_register_minus_side": exact.scientific(register - side, 10),
                "margin_decimal_40": exact.decimal(register - side),
                "routes_agree_on_side": Fraction(r1["side"]) == Fraction(exact.decimal(side)) if r1.get("side") else None,
            }
            print(f"  both routes: route1 {r1['accepted']} ({r1['seconds']} s) route2 {r2['accepted']} ({r2['seconds']} s); ceiling {ceiling} claim {claim}; margin {row['bound']['margin_register_minus_side']}", flush=True)
            if not args.no_controls and r1["accepted"]:
                document = yaml.load(data.decode("utf-8"), Loader=yaml.CSafeLoader)
                control_rows += controls(document, raw, args.scratch, schema, n)
        else:
            print(f"  route1 {r1['accepted']} route2 False: {r2['failures'][:2]}", flush=True)
        decisions.append(row)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    (args.out_dir / "decisions.json").write_text(json.dumps(decisions, indent=2) + "\n", encoding="utf-8")
    if not args.no_controls:
        summary = {
            "controls": len(control_rows),
            "as_expected": sum(1 for r in control_rows if r["as_expected"]),
            "unexpected": [f"{r['n']}:{r['control']}" for r in control_rows if not r["as_expected"]],
            "rows": control_rows,
        }
        (args.out_dir / "controls.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(f"CONTROLS {summary['as_expected']}/{summary['controls']} unexpected={summary['unexpected']}")
    accepted = sum(1 for d in decisions if d["route1_sqpack_gmp"]["accepted"] and d["route2_r1277_exact"]["accepted"])
    print(f"DECISIONS {accepted}/{len(decisions)} accepted by both routes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
