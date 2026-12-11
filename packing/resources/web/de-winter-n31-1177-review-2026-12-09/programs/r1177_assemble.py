"""Lane r1177: assemble this lane's decision, and map the source's intervals onto it.

Written AFTER the checker freeze and after the source's programs were read; it computes
no capture. It reads the receipts of r1177_decide.py (the default net) and
r1177_refine.py (the bins the default core could not decide), collects every DECIDED
bin as a closed interval of half-angle tangents, and asks the frozen r1177_cover.gaps
whether they cover [0, 41422/100000], which contains [0, sqrt 2 - 1].

With --source RESULTS.json (the list the source's own evaluate() builds, dumped by one
added line in a scratch copy of weighted_wall.py: rows [axis, k, j, line]) it also
  - recomputes the source's receipt digest and count from that list,
  - decides, per axis, whether the source's spans [83(2j-1)/(400k), 83(2j+1)/(400k)]
    cover the same target (the exact cover of the 4,988 intervals),
  - runs control K2b: one interval removed (first, interior, last of each axis), and one
    interval's end moved inward by 1/(400 k_max 1000),
  - maps every source interval onto this lane's DECIDED bins that meet it.

    python3 r1177_assemble.py DEFAULT.json REFINE.json --certificate CERT.json \
        --source RESULTS.json --out OUT.json
"""

from __future__ import annotations

import argparse
import bisect
import gzip
import hashlib
import json
import sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1177_common as rc  # noqa: E402
import r1177_cover  # noqa: E402

FOLD_TARGET = F(41422, 100000)


def span(k: int, j: int) -> tuple[F, F]:
    """The source's angle interval for (k, j), as boundary.check_cover defines it."""
    return F(83 * (2 * j - 1), 400 * k), F(83 * (2 * j + 1), 400 * k)


def read(path: str) -> object:
    """A JSON receipt, plain or gzip (the packet keeps the two large ones compacted and gzipped)."""
    data = Path(path).read_bytes()
    return json.loads(gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("default")
    ap.add_argument("refine")
    ap.add_argument("--certificate")
    ap.add_argument("--source")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    base = read(args.default)
    fine = read(args.refine)
    assert isinstance(base, dict) and isinstance(fine, dict)
    same = all(base[k] == fine[k] for k in ("old_side", "eta", "new_side", "mass_factor_applied"))
    same = same and base["certificate"]["sha256"] == fine["certificate"]["sha256"]

    decided: list[tuple[F, F]] = []
    tally: dict[str, int] = {}
    refined_parents = {int(r["parent"]) for r in fine["parent_rows"]}
    left_over: list[int] = []
    for rec in base["records"]:
        verdict = rec["verdict"]
        if int(rec["key"]) in refined_parents:
            tally["default bins handed to the refinement"] = tally.get("default bins handed to the refinement", 0) + 1
            continue
        tally[f"default {verdict}"] = tally.get(f"default {verdict}", 0) + 1
        if verdict == "DECIDED":
            decided.append((F(rec["bin"][0]), F(rec["bin"][1])))
        elif verdict != "VACUOUS":
            left_over.append(int(rec["key"]))
    for leaf in fine["leaves"]:
        tally[f"refined {leaf['verdict']}"] = tally.get(f"refined {leaf['verdict']}", 0) + 1
        if leaf["verdict"] == "DECIDED":
            decided.append((F(leaf["bin"][0]), F(leaf["bin"][1])))
    found = r1177_cover.gaps(decided, F(0), FOLD_TARGET)
    bounds = [float(r["least_accepted_bound"]) for r in base["records"] if r["verdict"] == "DECIDED" and int(r["key"]) not in refined_parents]
    bounds += [float(r["least_accepted_bound"]) for r in fine["leaves"] if r["verdict"] == "DECIDED"]
    poses = [r for r in [*base["records"], *fine["leaves"]] if "least_pose_capture" in r and r["verdict"] == "DECIDED"]
    low = min(poses, key=lambda r: float(r["least_pose_capture"])) if poses else None
    doc: dict[str, object] = {
        "program": "r1177_assemble.py",
        "receipts_agree_on_the_field_and_sides": same,
        "certificate_sha256": base["certificate"]["sha256"],
        "old_side": base["old_side"],
        "eta": base["eta"],
        "new_side": base["new_side"],
        "total_mass": fine["total_mass"],
        "tally": tally,
        "bins_left_undecided": left_over,
        "decided_intervals": len(decided),
        "target": ["0", rc.tok(FOLD_TARGET)],
        "target_is_above_the_fold": not rc.below_fold(FOLD_TARGET),
        "cover_gaps": [[rc.tok(a), rc.tok(b)] for a, b in found],
        "least_accepted_bound": min(bounds),
        "boxes": int(base["summary"]["boxes"]) + int(fine["boxes"]),
        "cpu_seconds": round(float(base["cpu_seconds_total"]) + float(fine["cpu_seconds_total"]), 1),
    }
    if low is not None:
        doc["least_exact_core_capture_found"] = {"capture": low["least_pose_capture"], "bin": low["bin"], "centre": low["least_pose"]}
    ok = same and not found and not left_over and doc["target_is_above_the_fold"] is True
    ok = ok and not any(k.startswith("refined ") and k != "refined DECIDED" for k in tally)
    doc["status"] = "DECIDED" if ok else "NOT_DECIDED"

    if args.source:
        rows = read(args.source)
        assert isinstance(rows, list)
        digest = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
        src: dict[str, object] = {"rows": len(rows), "digest_recomputed": digest}
        if args.certificate:
            cert = json.loads(Path(args.certificate).read_text())
            src["certificate_wall_checks"] = cert["wall_checks"]
            src["certificate_wall_digest"] = cert["wall_digest"]
            src["count_and_digest_match"] = cert["wall_checks"] == len(rows) and cert["wall_digest"] == digest
        src["all_pass_lines"] = all(str(r[3]).split()[0] == "PASS" and int(str(r[3]).split()[5]) >= 2**48 for r in rows)
        starts = sorted(decided)
        lefts = [a for a, _ in starts]
        per_axis: list[dict[str, object]] = []
        mapped = 0
        unmapped: list[list[int]] = []
        kmax = max(int(r[1]) for r in rows)
        for axis in (0, 1):
            pairs = sorted({(int(r[1]), int(r[2])) for r in rows if int(r[0]) == axis})
            spans = sorted(span(k, j) for k, j in pairs)
            whole = r1177_cover.gaps(spans, F(0), FOLD_TARGET)
            levels: dict[int, int] = {}
            for k, _ in pairs:
                levels[k] = levels.get(k, 0) + 1
            removed: list[dict[str, object]] = []
            for name, idx in (("first", 0), ("interior", len(spans) // 2), ("last below the target", max(i for i, s in enumerate(spans) if s[0] < FOLD_TARGET))):
                rest = spans[:idx] + spans[idx + 1 :]
                got = r1177_cover.gaps(rest, F(0), FOLD_TARGET)
                removed.append({"removed": name, "span": [rc.tok(spans[idx][0]), rc.tok(spans[idx][1])], "gaps": [[rc.tok(a), rc.tok(b)] for a, b in got]})
            nudge = F(1, 400 * kmax * 1000)
            idx = len(spans) // 3
            moved = [*spans[:idx], (spans[idx][0], spans[idx][1] - nudge), *spans[idx + 1 :]]
            got = r1177_cover.gaps(moved, F(0), FOLD_TARGET)
            # the mapping: every point of the source's span that a folded square can have lies in a DECIDED bin
            for k, j in pairs:
                a, b = span(k, j)
                a, b = max(a, F(0)), min(b, FOLD_TARGET)
                if a > b:
                    mapped += 1  # wholly above the target: holds no folded square
                    continue
                i = max(0, bisect.bisect_right(lefts, a) - 1)
                local = [s for s in starts[i : i + 4000] if s[0] <= b and s[1] >= a]
                if r1177_cover.gaps(local, a, b):
                    unmapped.append([axis, k, j])
                else:
                    mapped += 1
            per_axis.append(
                {
                    "axis": axis,
                    "intervals": len(pairs),
                    "by_level_k": {str(k): v for k, v in sorted(levels.items())},
                    "narrowest_span": rc.tok(min(b - a for a, b in spans)),
                    "cover_gaps": [[rc.tok(a), rc.tok(b)] for a, b in whole],
                    "K2b_removed": removed,
                    "K2b_end_moved_inward": {"by": rc.tok(nudge), "gaps": [[rc.tok(a), rc.tok(b)] for a, b in got]},
                }
            )
        src["axes"] = per_axis
        src["cover_exact"] = all(not a["cover_gaps"] for a in per_axis)
        src["K2b_pass"] = all(all(r["gaps"] for r in a["K2b_removed"]) and a["K2b_end_moved_inward"]["gaps"] for a in per_axis)  # type: ignore[index,union-attr]
        src["intervals_mapped_onto_decided_bins"] = mapped
        src["intervals_not_mapped"] = unmapped
        doc["source"] = src
    rc.dump(doc, args.out)
    brief = {k: doc[k] for k in ("status", "tally", "decided_intervals", "cover_gaps", "least_accepted_bound", "boxes", "cpu_seconds")}
    sys.stdout.write(json.dumps(brief) + "\n")
    if args.source:
        s = doc["source"]
        assert isinstance(s, dict)
        sys.stdout.write(json.dumps({k: s[k] for k in s if k != "axes"}) + "\n")
    return 0 if doc["status"] == "DECIDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
