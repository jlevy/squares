"""Lane r1112: read sqverify-fast direction records as data, and evaluate their poses.

`check_runs` decides whether a set of per-direction records and summaries covers the
whole declared net of a certificate, on the premises recomputed here (controls R0 to R5).
`pose_values` evaluates the exact capture at each record's least-bound centre under the
right reading of the format and under five wrong ones (controls W0 to W5).

The record layout was read from this repository's retained census file for T-232
(`mixed_n31_L59775.jsonl.gz`), not from the source's logs.

    python3 r1112_runs.py CAND.json.gz HOSONO.json.gz --records FILE.jsonl[.gz] ... \
        [--summary FILE.json] [--poses] --out OUT.json
"""

from __future__ import annotations

import argparse
import copy
import gzip
import json
import sys
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import r1112_common as rc  # noqa: E402


def tok(v: F) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def read_lines(paths: list[str]) -> tuple[list[dict], list[dict]]:
    records: list[dict] = []
    summaries: list[dict] = []
    for path in paths:
        data = Path(path).read_bytes()
        text = gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data
        if path.endswith(".json") and not path.endswith(".jsonl"):
            summaries.append(json.loads(text))
            continue
        for line in text.decode().splitlines():
            if not line.strip():
                continue
            doc = json.loads(line)
            (summaries if "kind" in doc and "r" not in doc else records).append(doc)
    return records, summaries


def expected_premises(cert: rc.Cert) -> dict[str, object]:
    assert cert.step is not None and cert.last is not None
    return {
        "B": tok(cert.core),
        "D": tok(cert.step),
        "L": tok(cert.side),
        "angle_count": cert.last + 1,
        "centre_domain": "per-bin",
        "expanded_points": 0,
        "expanded_rectangles": len(rc.expand(cert)),
        "expanded_segments": 0,
        "format": "M",
        "input_sha256": cert.raw_sha256,
        "mass_below_n": tok(cert.n - cert.total_mass),
        "mass_exact": tok(cert.total_mass),
        "n": cert.n,
        "net_last_tangent": tok(cert.last * cert.step),
        "net_origin": "proof_net",
        "shrink_bound": tok(cert.core * (1 + cert.step)),
        "source_rectangles": len(cert.rows),
    }


def check_runs(cert: rc.Cert, records: list[dict], summaries: list[dict]) -> dict[str, object]:
    assert cert.last is not None
    problems: list[str] = []
    want = expected_premises(cert)
    seen: dict[int, int] = {}
    for rec in records:
        seen[rec.get("r", -1)] = seen.get(rec.get("r", -1), 0) + 1
    missing = [r for r in range(cert.last + 1) if r not in seen]
    extra = sorted(r for r in seen if not (isinstance(r, int) and 0 <= r <= cert.last))
    repeated = sorted(r for r, k in seen.items() if k > 1)
    if missing:
        problems.append(f"{len(missing)} directions missing, first {missing[0]}")
    if extra:
        problems.append(f"records outside the net: {extra[:5]}")
    if repeated:
        problems.append(f"{len(repeated)} directions repeated, first {repeated[0]}")
    low: tuple[float, int] | None = None
    nodes = 0
    cpu = 0.0
    half = cert.side / 2
    for rec in records:
        r = rec.get("r", -1)
        if rec.get("verdict") != "verified":
            problems.append(f"direction {r}: verdict {rec.get('verdict')!r}")
        if rec.get("threshold") != "1":
            problems.append(f"direction {r}: threshold {rec.get('threshold')!r}")
        bound = rec.get("min_certified_lower_bound")
        if not isinstance(bound, float) or not bound >= 1.0:
            problems.append(f"direction {r}: bound {bound!r} below 1")
        elif low is None or bound < low[0]:
            low = (bound, r)
        cpu += float(rec.get("cpu_seconds", 0.0))
        method = rec.get("method")
        if method == "axis-vertex-sweep":
            if r != 0:
                problems.append(f"direction {r}: the axis sweep away from the axis")
        elif method == "interval-branch-and-bound":
            nodes += int(rec.get("nodes", 0))
            if rec.get("nodes") != 2 * rec.get("leaves", 0) - 1:
                problems.append(f"direction {r}: tree incomplete")
            box = rec.get("least_bound_box") or {}
            if isinstance(r, int) and 0 <= r <= cert.last and box:
                upper = rc.domain_upper(cert, r)
                for key in ("x", "y"):
                    v = F(box[key])
                    if not (half - F(1, 10**9) <= v <= upper + F(1, 10**9)):
                        problems.append(f"direction {r}: least-bound centre outside the quadrant")
        else:
            problems.append(f"direction {r}: method {method!r}")
    if not summaries:
        problems.append("no summary")
    sources: set[str] = set()
    compilers: set[str] = set()
    total_nodes = 0
    for doc in summaries:
        prem = doc.get("premises", {})
        for key, value in want.items():
            if prem.get(key) != value:
                problems.append(f"summary premise {key}: {prem.get(key)!r}, recomputed {value!r}")
        if doc.get("threshold") != "1":
            problems.append("summary threshold is not 1")
        if doc.get("refused_directions"):
            problems.append("summary lists refused directions")
        if doc.get("fault_injected_at_box") is not None:
            problems.append("summary of a fault-injected run")
        if doc.get("status") not in ("VERIFIED", "PARTIAL"):
            problems.append(f"summary status {doc.get('status')!r}")
        sources.add(str(doc.get("build", {}).get("source_sha256")))
        compilers.add(str(doc.get("build", {}).get("rustc")))
        total_nodes += int(doc.get("nodes", 0))
    if summaries and total_nodes != nodes:
        problems.append(f"summaries count {total_nodes} nodes, records {nodes}")
    if len(summaries) == 1 and summaries[0].get("status") != "VERIFIED":
        problems.append("a single summary that is not VERIFIED")
    return {
        "verdict": "RUNS_COVER_THE_NET" if not problems else "RUNS_DO_NOT_COVER_THE_NET",
        "records": len(records),
        "summaries": len(summaries),
        "problems": problems[:20],
        "problem_count": len(problems),
        "least_certified_bound": list(low) if low else None,
        "rotated_nodes": nodes,
        "direction_cpu_seconds": round(cpu, 1),
        "crate_source_sha256": sorted(sources),
        "rustc": sorted(compilers),
        "summary_statuses": sorted({str(d.get("status")) for d in summaries}),
        "premises_recomputed": want,
    }


def run_controls(cert: rc.Cert, records: list[dict], summaries: list[dict]) -> list[dict[str, object]]:
    def verdict(recs: list[dict], sums: list[dict]) -> str:
        return str(check_runs(cert, recs, sums)["verdict"])

    def with_record(r: int, **change: object) -> list[dict]:
        out = copy.deepcopy(records)
        for rec in out:
            if rec.get("r") == r:
                rec.update(change)
        return out

    def with_summary(path: tuple[str, ...], value: object) -> list[dict]:
        out = copy.deepcopy(summaries)
        node = out[0]
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        return out

    plain = tok(F(4999, 5000) * F(11956, 11955))
    cases = [
        ("R0", verdict(records, summaries), "RUNS_COVER_THE_NET"),
        ("R1", verdict([r for r in records if r.get("r") != 3000], summaries), "RUNS_DO_NOT_COVER_THE_NET"),
        ("R2", verdict(with_record(17, verdict="counterexample-candidate"), summaries), "RUNS_DO_NOT_COVER_THE_NET"),
        ("R3", verdict(with_record(50, min_certified_lower_bound=0.99999), summaries), "RUNS_DO_NOT_COVER_THE_NET"),
        ("R4", verdict(records, with_summary(("premises", "input_sha256"), "0" * 64)), "RUNS_DO_NOT_COVER_THE_NET"),
        ("R5", verdict(records, with_summary(("premises", "B"), plain)), "RUNS_DO_NOT_COVER_THE_NET"),
    ]
    return [{"id": i, "verdict": got, "expected": want, "as_planned": got == want} for i, got, want in cases]


def pose_of(rec: dict) -> tuple[F, F] | None:
    if rec.get("method") == "axis-vertex-sweep":
        arg = rec.get("argmin")
        return (F(arg[0]), F(arg[1])) if arg else None
    box = rec.get("least_bound_box")
    return (F(box["x"]), F(box["y"])) if box else None


def pose_values(cand: rc.Cert, base: rc.Cert, records: list[dict], every: int) -> dict[str, object]:
    """Exact captures at the logged least-bound centres, right reading and wrong ones."""
    assert cand.step is not None and base.step is not None
    plain = replace(cand, core=base.core * (cand.side / base.side))
    unscaled = replace(cand, rows=base.rows)
    swapped = replace(cand, rows=tuple((x0, x1, y0, y1, m) for x0, y0, x1, y1, m in cand.rows))
    readings: dict[str, tuple[rc.Cert, list, F, bool]] = {
        "W0": (cand, rc.expand(cand), cand.step, True),
        "W1": (cand, rc.expand(cand, images=False), cand.step, False),
        "W2": (unscaled, rc.expand(unscaled), cand.step, False),
        "W3": (swapped, [], cand.step, False),
        "W4": (cand, rc.expand(cand), base.step, False),
        "W5": (plain, rc.expand(cand), cand.step, True),
    }
    try:
        readings["W3"] = (swapped, rc.expand(swapped), cand.step, False)
    except ValueError:
        readings["W3"] = (swapped, [], cand.step, False)
    out: dict[str, object] = {}
    by_r = {rec["r"]: rec for rec in records}
    for name, (cert, rects, step, every_direction) in readings.items():
        below = 0
        count = 0
        least: tuple[float, int] | None = None
        least_margin: tuple[float, int] | None = None
        first_below = None
        for r in sorted(by_r):
            if not every_direction and r % every:
                continue
            pose = pose_of(by_r[r])
            if pose is None:
                continue
            if not rects:
                below += 1
                count += 1
                first_below = first_below if first_below is not None else r
                continue
            value = rc.capture(rects, cert.core, r * step, pose[0], pose[1])
            assert isinstance(value, F)
            logged = F(by_r[r]["min_certified_lower_bound"])
            count += 1
            if value < logged:
                below += 1
                first_below = first_below if first_below is not None else r
            if least is None or float(value) < least[0]:
                least = (float(value), r)
            margin = float(value - logged)
            if least_margin is None or margin < least_margin[0]:
                least_margin = (margin, r)
        verdict = "ACCEPTED" if below == 0 else "REFUSED"
        want = "ACCEPTED" if name == "W0" else "REFUSED"
        out[name] = {
            "poses": count,
            "poses_below_logged_bound": below,
            "first_direction_below": first_below,
            "least_exact_capture": list(least) if least else None,
            "least_exact_minus_logged": list(least_margin) if least_margin else None,
            "verdict": verdict,
            "expected": want,
            "as_planned": verdict == want,
            "note": "the reading has a row of no area" if not rects else None,
        }
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cand")
    ap.add_argument("hosono")
    ap.add_argument("--records", nargs="+", required=True)
    ap.add_argument("--poses", action="store_true")
    ap.add_argument("--every", type=int, default=25)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    cand, base = rc.load(args.cand), rc.load(args.hosono)
    records, summaries = read_lines(args.records)
    doc: dict[str, object] = {"program": "r1112_runs.py", "files": {p: rc.sha256_file(p) for p in args.records}}
    doc["runs"] = check_runs(cand, records, summaries)
    doc["controls"] = run_controls(cand, records, summaries)
    if args.poses:
        doc["poses"] = pose_values(cand, base, records, args.every)
    ok = all(c["as_planned"] for c in doc["controls"])  # type: ignore[union-attr]
    if args.poses:
        ok = ok and all(v["as_planned"] for v in doc["poses"].values())  # type: ignore[union-attr]
    doc["status"] = "AS_PLANNED" if ok else "NOT_AS_PLANNED"
    Path(args.out).write_text(json.dumps(doc, indent=1) + "\n")
    print(doc["status"], doc["runs"]["verdict"], doc["runs"]["problems"][:3])  # type: ignore[index]
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
