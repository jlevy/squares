"""Lane r1552 (2 January 2027, think-ffk2): the 30 witnesses the source's Lean files state
as lists of tiles, read as text and decided by this repository's two exact routes, with no
Lean and none of the source's programs.

usage: r1552_lean_witnesses.py LEAN_DIR AGAINST_MAIN_JSON OUT_JSON [check]

LEAN_DIR is the pin's lean-asymptotic/SquarePackingAsymptotic. Each `def rN : List Tile`
of SubIntegerLayouts1..3.lean is a list of ⟨x, y, p⟩: a unit square with centre
(x, y) / 10^13 and half-angle tangent p / 10^13, which is how the source's
IntegerCertificate.lean reads a tile (Tile.pose: cosine (10^26 - p²)/(10^26 + p²), sine
2·10^13·p/(10^26 + p²)). Each `theorem rN_ok : ok L rN = true` states a side L / 10^13. The
side the headline theorems state is the row of bank1 or bank2 in SubIntegerFamilies.lean,
k + t / 10^10. With `check`, each list is decided in the box of side L / 10^13 by
devtools.evand_arrangement_reports.run_case (positive), both routes, GMP backend.
Always: the count, the two sides, and each beside the comparison r1552_against_main.py
wrote (main's side at the count, and the archive's own side). Run from packing/.
"""

import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path


def packing_root() -> Path:
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "devtools").is_dir() and (p / "frontier").is_dir():
            return p
    raise SystemExit("run from packing/")


PACKING = packing_root()
sys.path.insert(0, str(PACKING))

from devtools import evand_arrangement_reports as kernel  # noqa: E402
from devtools import upper_bound_reports as ubr  # noqa: E402

UNIT = 10**13
TILE = re.compile(r"⟨(\d+), (\d+), (-?\d+)⟩")
LIST = re.compile(r"def r(\d+) : List Tile := \[(.*?)\]", re.S)
OK = re.compile(r"theorem r(\d+)_ok : ok (\d+) r\d+ = true := by decide \+kernel")
BANK = re.compile(r"def bank(\d) : List \(ℕ × ℕ × ℕ\) :=\s*\[(.*?)\]", re.S)
ROW = re.compile(r"\((\d+), (\d+), (\d+)\)")


def main() -> None:
    lean, against, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    check = sys.argv[4:] == ["check"]
    tiles: dict[int, list[tuple[int, int, int]]] = {}
    sides: dict[int, int] = {}
    for part in (1, 2, 3):
        text = (lean / f"SubIntegerLayouts{part}.lean").read_text(encoding="utf-8")
        for m in LIST.finditer(text):
            tiles[int(m.group(1))] = [tuple(int(v) for v in t) for t in TILE.findall(m.group(2))]
        for m in OK.finditer(text):
            sides[int(m.group(1))] = int(m.group(2))
    families = (lean / "SubIntegerFamilies.lean").read_text(encoding="utf-8")
    stated: dict[int, dict] = {}
    for m in BANK.finditer(families):
        for k, e, t in ROW.findall(m.group(2)):
            k, e, t = int(k), int(e), int(t)
            stated[k * k + e] = {"bank": int(m.group(1)), "k": k, "e": e, "t": t}
    assert sorted(tiles) == sorted(sides) == sorted(stated) and len(tiles) == 30
    rows = {r["n"]: r for r in json.loads(against.read_text(encoding="utf-8"))["rows"]}
    result = []
    for n in sorted(tiles):
        s = stated[n]
        K = s["k"] + 1
        assert len(tiles[n]) == n == K * K - K + (n - (K * K - K))
        lean_side = Fraction(sides[n], UNIT)
        assert lean_side == s["k"] + Fraction(s["t"], 10**10), n
        r = rows[n]
        main_side, archive_side = Fraction(r["main_side_exact"]), Fraction(r["side_exact"])
        rec = {
            "n": n,
            "K": K,
            "j": n - (K * K - K),
            "bank": s["bank"],
            "lean_side": f"{sides[n] // UNIT}.{sides[n] % UNIT:013d}".rstrip("0"),
            "below_K_by": f"{float(K - lean_side):.6e}",
            "tilted_tiles": sum(1 for t in tiles[n] if t[2] != 0),
            "distinct_tangents": len({t[2] for t in tiles[n]}),
            "archive_tier": r["attribution_tier"],
            "archive_credit": r["baseline_source"],
            "archive_side_ceil12": r["side_ceil12"],
            "lean_minus_archive": f"{float(lean_side - archive_side):.3e}",
            "main_side_ceil12": r["main_side_ceil12"],
            "main_holder": r["main_holder"],
            "main_below_K": main_side < K,
            "lean_minus_main": f"{float(lean_side - main_side):.3e}",
        }
        if check:
            cert = ubr._certificate(  # noqa: SLF001
                n, lean_side,
                [(Fraction(x, UNIT), Fraction(y, UNIT), Fraction(p, UNIT)) for x, y, p in tiles[n]],
            )
            t = time.process_time()
            v = kernel.run_case(
                cert, "positive", witness_prefix="W-lane-r1552-lean-n",
                claim_limitations="Review measurement of a tile list read from a Lean source file.",
                rational_backend="gmp",
            )
            ev, ind = v["exact_verify"], v["independent"]
            rec["exact_verify_passed"] = ev.get("verification_passed")
            rec["independent_passed"] = ind.get("verification_passed")
            rec["pairs"] = [ev.get("pairs_tested"), ind.get("pairs_tested")]
            rec["min_wall"] = f"{float(Fraction(str(ind.get('minimum_containment_clearance')))):.3e}"
            rec["min_pair_gap"] = f"{float(Fraction(str(ind.get('minimum_best_pair_gap')))):.3e}"
            rec["cpu"] = round(time.process_time() - t, 1)
        result.append(rec)
        print(json.dumps(rec, ensure_ascii=False), flush=True)
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
