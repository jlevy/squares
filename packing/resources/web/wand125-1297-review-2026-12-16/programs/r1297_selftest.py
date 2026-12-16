"""R4 of review lane r1297: the synthetic controls K0a-K0l of `controls-plan.json`.

Clean-room, written and run before any file of the reviewed source was opened. It reads
nothing of the submission. Run from `packing/`:

    PYTHONPATH=. uv run --frozen --all-extras --group dev python \
        resources/web/wand125-1297-review-2026-12-16/programs/r1297_selftest.py OUT.json
"""

from __future__ import annotations

import json
import sys
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

import r1297_endpoint as endpoint
import r1297_layouts as layouts
import r1297_lean_scan as lean_scan

from sqpack.verify import exact_sign, verify_packing

WITNESS = Path(__file__).resolve().parents[4] / "witnesses/known-best/n-011.yaml"

TOKEN_SAMPLES = {
    "sorry": "theorem a : True := by sorry",
    "admit": "theorem b : True := by admit",
    "axiom": "axiom c : False",
    "native_decide": "theorem d : 1 = 1 := by native_decide",
    "+native": "theorem e : 1 = 1 := by decide +native",
    "native := true": "theorem f : 1 = 1 := by decide (config := { native := true })",
    "ofReduceBool": "#check Lean.ofReduceBool",
    "reduceBool": "#check Lean.reduceBool",
    "trustCompiler": "#check Lean.trustCompiler",
    "implemented_by": "@[implemented_by g] def h := 1",
    "extern": '@[extern "c_fn"] def i : Nat := 1',
    "unsafe": "unsafe def j := 1",
    "partial": "partial def k (n : Nat) : Nat := k n",
    "opaque": "opaque l : Nat",
    "sorryAx": "#check sorryAx",
    "skipKernelTC": "set_option debug.skipKernelTC true",
    "elab": 'elab "m" : tactic => pure ()',
    "macro": 'macro "n" : tactic => `(tactic| rfl)',
    "syntax": 'syntax "o" : term',
    "notation": 'notation "p" => 1',
    "run_cmd": "run_cmd pure ()",
    "#eval": "#eval 1",
    "initialize": "initialize pure ()",
    "instance": "instance : Inhabited Nat := ⟨0⟩",
    "Classical.choose": "noncomputable def q := Classical.choose r",
}


def scanner_controls() -> dict[str, Any]:
    code = "\n".join(TOKEN_SAMPLES.values()) + "\n"
    hits = lean_scan.scan_text(code)["tokens"]
    # `decide` rides on two samples; `reduceBool` also matches inside `ofReduceBool`'s
    # sample only through its own line. Every listed token is required at least once,
    # and exactly once where no other sample carries it.
    shared = {"decide": 2, "set_option": 0}
    once = {name: hits.get(name, 0) for name in TOKEN_SAMPLES if name not in shared}
    decoys = (
        "-- "
        + " ".join(TOKEN_SAMPLES.values()).replace("\n", " ")
        + "\n/- outer /- inner sorry native_decide -/ axiom x : False\nunsafe def y := 1 -/\n"
        + 'def s : String := "sorry axiom native_decide #eval unsafe \\" admit"\n'
        + "def partial_sum := 1\ndef opaque_thing := 2\n"
    )
    decoy_hits = lean_scan.scan_text(decoys)["tokens"]
    return {
        "K0k": {"counts": once, "passed": all(v == 1 for v in once.values())},
        "K0l": {"counts": decoy_hits, "passed": not decoy_hits},
    }


def endpoint_controls() -> dict[str, Any]:
    record = endpoint.record()
    mutated = list(endpoint.S_PUBLISHED)
    mutated[-1] += 1
    rounded = Fraction("3.877083590022814177307897060101")
    specs = {
        "K0b": {"kind": "poly", "coeffs": mutated, "interval": ["3877/1000", "3878/1000"]},
        "K0c": {
            "kind": "poly",
            "coeffs": list(endpoint.S_PUBLISHED),
            "interval": ["0", "3"],
        },
        "K0d": {
            "kind": "poly",
            "coeffs": [rounded.denominator, -rounded.numerator],
            "interval": ["3877/1000", "3878/1000"],
        },
        # 2 + (2 + sin a)/(cos a + sin a) with cos a = (1-g^2)/(1+g^2), sin a = 2g/(1+g^2):
        # (2(1+g^2) + 2g)/(1 - g^2 + 2g) + 2.
        "K0e": {
            "kind": "rational-function",
            "gen_coeffs": list(endpoint.U_POLY),
            "gen_interval": list(endpoint.U_INTERVAL),
            "num": "2*(1 + g**2) + 2*g + 2*(1 - g**2 + 2*g)",
            "den": "1 - g**2 + 2*g",
        },
    }
    verdicts = {name: endpoint.same_number(spec) for name, spec in specs.items()}
    return {
        "K0a": {
            "record": record,
            "passed": bool(
                record["equals_published"]
                and record["published_irreducible"]
                and record["published_roots_in_T_interval"] == 1
                and record["u_roots_in_interval"] == 1
            ),
        },
        "K0b": {**verdicts["K0b"], "passed": not verdicts["K0b"]["same_number"]},
        "K0c": {**verdicts["K0c"], "passed": not verdicts["K0c"]["same_number"]},
        "K0d": {**verdicts["K0d"], "passed": not verdicts["K0d"]["same_number"]},
        "K0e": {**verdicts["K0e"], "passed": bool(verdicts["K0e"]["same_number"])},
    }


def layout_controls() -> dict[str, Any]:
    standard, side, field, summary = layouts.standard_images()
    names = list(standard)
    base = standard["rotate-90"]
    relabelled = [tile[2:] + tile[:2] for tile in reversed(base)]
    shift = field.rational(Fraction(1, 10**9))
    moved = [list(tile) for tile in base]
    moved[8] = [(x + shift, y) for x, y in moved[8]]
    moved_report = verify_packing(moved, side, sign=exact_sign)
    keys = {layouts.key(tiles) for tiles in standard.values()}
    duplicated = [standard[name] for name in names[:7]] + [standard[names[0]]]
    duplicated_keys = {layouts.key(tiles) for tiles in duplicated}
    witness = layouts.place_witness(WITNESS, standard, field, Fraction(1, 10**30))
    return {
        "K0f": {
            **summary,
            "passed": all(summary["images_valid"].values())
            and summary["distinct_unlabelled_layouts"] == 8,
        },
        "K0g": {"passed": layouts.key(relabelled) == layouts.key(base)},
        "K0h": {
            "is_one_of_the_eight": layouts.key(moved) in keys,
            "exact_verifier_valid": bool(moved_report.valid),
            "passed": layouts.key(moved) not in keys,
        },
        "K0i": {
            "distinct": len(duplicated_keys),
            "missing": len(keys - duplicated_keys),
            "passed": len(duplicated_keys) == 7 and len(keys - duplicated_keys) == 1,
        },
        "K0j": {**witness, "passed": len(witness["images_within_tolerance"]) == 1},
    }


def main(argv: list[str]) -> int:
    with tempfile.TemporaryDirectory() as scratch:
        sample = Path(scratch) / "A.lean"
        sample.write_text("import Mathlib\ntheorem t : True := trivial\n", encoding="utf-8")
        walked = lean_scan.scan(Path(scratch))
    report: dict[str, Any] = {
        **endpoint_controls(),
        **layout_controls(),
        **scanner_controls(),
        "scanner_walk": {"files": walked["files"], "import_roots": walked["import_roots"]},
    }
    report["passed"] = all(v["passed"] for k, v in report.items() if k.startswith("K0"))
    text = json.dumps(report, indent=2) + "\n"
    if argv:
        Path(argv[0]).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
