"""Summarize the receipts of r1115_run_search.sh and check the best family packing exactly.

Usage: python -I r1115_summarize.py SEARCH_DIR OUT_JSON

Written after the checker freezes; it decides nothing about the claim by itself. For
each run it reports the starts by kind, how many ended valid (violation <= 1e-9), the
least side by kind, the best configuration's tilts and how many valid results lie below
603/125. For the family run it turns the best floating-point configuration into a
rational packing whose two tilts are exactly inside [36, 54] degrees and passes it to
the exact checker r1115_exact.py (loaded from this directory by path): the side that
comes back is an exactly verified upper bound for the least side in the family.
"""

from __future__ import annotations

import importlib.util
import json
import lzma
import math
import sys
from fractions import Fraction as Fr
from pathlib import Path

THRESHOLD = 603 / 125


def load_exact():
    path = Path(__file__).resolve().parent / "r1115_exact.py"
    spec = importlib.util.spec_from_file_location("r1115_exact", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def summarize(path: Path) -> dict[str, object]:
    starts: dict[str, int] = {}
    valid: dict[str, int] = {}
    least: dict[str, float] = {}
    below = 0
    args = None
    end = None
    bases = []
    if path.suffix == ".xz":
        text = lzma.open(path, "rt", encoding="utf-8").read()
    else:
        text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        rec = json.loads(line)
        if rec.get("event") == "begin":
            args = rec["args"]
        elif rec.get("event") == "base":
            bases.append({k: v for k, v in rec.items() if k != "event"})
        elif rec.get("event") == "end":
            end = rec
        elif "kind" in rec:
            kind = rec["kind"]
            group = "lattice (all place pairs, one start each)" if kind.startswith("lattice-") and "extra" not in kind else kind
            starts[group] = starts.get(group, 0) + 1
            if rec["valid"]:
                valid[group] = valid.get(group, 0) + 1
                least[group] = min(least.get(group, math.inf), rec["side"])
                below += rec["side"] < THRESHOLD - 1e-9
    out: dict[str, object] = {
        "file": path.name.removesuffix(".xz"),
        "family": None if args is None else {k: args[k] for k in ("parallel", "tilted", "lo", "hi", "seed", "seconds")},
        "completed": end is not None,
        "starts_by_kind": starts,
        "valid_by_kind": valid,
        "least_side_by_kind": least,
        "starts_total": sum(starts.values()),
        "valid_total": sum(valid.values()),
        "valid_below_603_125": below,
        "base_packings": bases,
    }
    if end is not None:
        out["cpu_seconds"] = end["cpu_seconds"]
        out["best_side"] = end["best_side"]
        out["best_kind"] = end["best_kind"]
        out["best_label"] = end["best_label"]
        cfg = end.get("best_config")
        if cfg:
            n = len(cfg["x"])
            tilted = [i for i in range(n) if abs(cfg["angle_deg"][i]) > 1e-12]
            out["best_tilted_squares"] = [
                {"x": round(cfg["x"][i], 9), "y": round(cfg["y"][i], 9), "angle_deg": round(cfg["angle_deg"][i], 9)}
                for i in tilted
            ]
            out["best_config"] = cfg
    return out


def exact_family(cfg: dict[str, object]) -> dict[str, object]:
    """A rational packing in the family near cfg, checked by the exact checker."""
    ex = load_exact()
    denom = 10**9
    side = Fr(float(cfg["side"])).limit_denominator(denom)  # type: ignore[arg-type]
    sqs = []
    for x, y, a in zip(cfg["x"], cfg["y"], cfg["angle_deg"], strict=True):  # type: ignore[arg-type]
        if abs(a) <= 1e-12:
            t = Fr(0)
        else:
            t = Fr(math.tan(math.radians(a) / 2)).limit_denominator(10**6)
            # move t inside [tan 18, tan 27] if rounding left it outside
            while not ex.tilt_in_range(t):
                t += Fr(1, 10**7) if a < 45 else -Fr(1, 10**7)
        sqs.append((Fr(x).limit_denominator(denom), Fr(y).limit_denominator(denom), t))
    lam = Fr(1)
    for _ in range(200):
        cand = {"side": str(lam * side), "squares": [[str(lam * x), str(lam * y), str(t)] for x, y, t in sqs]}
        res = ex.check(cand, family=True)
        if res["verdict"] == "PACKING_VALID":
            return {"packing": cand, "result": res}
        need = max(-res["worst_wall_slack"], -(res["worst_pair_gap"] or 0.0), 1e-12)
        lam *= 1 + Fr(3 * need).limit_denominator(10**15)
    raise SystemExit("no exact packing reached")


def main() -> int:
    search = Path(sys.argv[1])
    out: dict[str, object] = {"runs": {}}
    for path in sorted([*search.glob("*.jsonl"), *search.glob("*.jsonl.xz")]):
        out["runs"][path.name.split(".jsonl")[0]] = summarize(path)  # type: ignore[index]
    fam = out["runs"].get("family-36")  # type: ignore[union-attr]
    if fam and fam.get("best_config"):
        out["family_best_exact"] = exact_family(fam["best_config"])
    free = search / "k2-k3-free.json"
    if free.exists():
        out["free"] = json.loads(free.read_text(encoding="utf-8"))
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    brief = {
        name: {k: run.get(k) for k in ("family", "starts_total", "valid_total", "valid_below_603_125", "best_side", "best_kind", "best_tilted_squares", "cpu_seconds")}
        for name, run in out["runs"].items()  # type: ignore[union-attr]
    }
    print(json.dumps(brief, indent=1))
    if "family_best_exact" in out:
        print(json.dumps(out["family_best_exact"]["result"], indent=1))  # type: ignore[index]
    return 0


if __name__ == "__main__":
    sys.exit(main())
