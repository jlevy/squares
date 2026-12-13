"""Lane r1224, written after the checker freeze: what the replays' receipts say.

Subcommands:
  compare REPLAY AUTHOR --out OUT
      Compares an r1185 replay receipt with the author's receipt for the same field:
      parameters, field digest, every cell's verdict, leaf count, leaf digest, box count,
      jobs, least accepted bound and lowest estimates, and the exact unit-square list.
  leaves REPLAY WORKDIR --out OUT
      Recomputes every cell's leaf digest from the replay's leaf files, and checks the bin
      rule exactly for every bin the leaves use (this lane's r1224_exact.core_of_bin and
      bin_rule, not r1185's).
  poses REPLAY --out POSES.json [--kind all|core|unit]
      The poses for the exact samples: every lowest-estimate pose of every cell as the
      core of side B = 1 - 2z at the bin's midpoint (K6), and every row of the replay's
      exact unit-square list (K5), each carrying the value r1185 reported there.
  summary DIR NAME... --out OUT
      One row per field from the receipts in DIR (compare-, leaves-, cover-, check-,
      premises-, search-, search2- and corner-exact-NAME.json, where present): the
      tables of the review and the packet README are read from it.
  check EXACT.json --out OUT
      Reads r1224_sample.py exact's output on those poses: K5 holds when this lane's exact
      value equals r1185's as a rational at every listed unit square; K6 holds when no
      r1185 core estimate exceeds this lane's exact core capture by more than 1e-9 (the
      plan's stop condition) and reports the least difference.
  compact IN OUT
      Shrinks a receipt for the packet, changing presentation only: a "path" is cut to its
      file name; inside a list, an exact rational longer than 80 characters under "capture"
      or "exact" is replaced by its SHA-256 under "<key>_sha256", the float beside it
      staying; entries outside lists (the least pose of a run) keep their exact values, so
      summary still reads the compacted files. A .gz target is gzipped with a zero
      timestamp.

Decides nothing about a bound by itself. Imports only the standard library and this
lane's modules. Disclosed in the packet README as written after the checker freeze.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import r1224_exact as rx  # noqa: E402

PARAMS = ("program", "n", "field_side", "sigma", "width", "pad", "board_side", "mass_factor_applied", "levels", "per_unit",
          "maxboxes", "cells_per_axis", "requested", "tree", "field_premises", "measure_premises", "status")
CELL = ("verdict", "leaves", "leaves_by_level", "leaves_sha256", "boxes", "jobs", "partial", "gaps", "left_count",
        "least_accepted_bound", "lowest_estimates")
LEVEL0 = 296


def load(path: str) -> dict:
    raw = Path(path).read_bytes()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return json.loads(raw)


def cmd_compare(a: argparse.Namespace) -> int:
    r, w = load(a.replay), load(a.author)
    params = {k: r.get(k) == w.get(k) for k in PARAMS}
    params["field_sha256"] = r["field"]["sha256"] == w["field"]["sha256"]
    rc = {(c["i"], c["j"]): c for c in r["records"]}
    wc = {(c["i"], c["j"]): c for c in w["records"]}
    differ: dict[str, list[list[int]]] = {k: [] for k in CELL}
    for key in sorted(set(rc) | set(wc)):
        for k in CELL:
            if key not in rc or key not in wc or rc[key].get(k) != wc[key].get(k):
                differ[k].append(list(key))
    summ = {k: r["summary"].get(k) == w["summary"].get(k) for k in r["summary"] if k != "cpu_seconds_branch_and_bound"}
    rl, wl = r.get("lowest_exact_unit_squares", []), w.get("lowest_exact_unit_squares", [])
    strip = ("tangent", "centre", "exact")
    lowest_same = None if not wl else [{k: x.get(k) for k in strip} for x in rl] == [{k: x.get(k) for k in strip} for x in wl]
    doc = {
        "program": "r1224_receipts.py compare",
        "replay": Path(a.replay).name,
        "author": Path(a.author).name,
        "field_sha256": r["field"]["sha256"],
        "parameters_equal": params,
        "cells": {"replay": len(rc), "author": len(wc)},
        "cells_differing": {k: v for k, v in differ.items()},
        "summary_equal": summ,
        "summary_replay": r["summary"],
        "summary_author": w["summary"],
        "lowest_exact_unit_squares": {"replay": len(rl), "author": len(wl), "same_rows_in_order": lowest_same},
        "cpu": {"replay_branch_and_bound": r["summary"].get("cpu_seconds_branch_and_bound"),
                "author_branch_and_bound": w["summary"].get("cpu_seconds_branch_and_bound"),
                "author_this_invocation": w.get("cpu_seconds_this_invocation"),
                "replay_wall": r.get("wall_seconds_this_invocation")},
        "identical_except_cpu": all(params.values()) and not any(differ.values()) and all(summ.values()),
    }
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    nd = {k: len(v) for k, v in differ.items() if v}
    print(f"COMPARE {Path(a.replay).name} vs {Path(a.author).name}: identical_except_cpu={doc['identical_except_cpu']} "
          f"params_bad={[k for k, v in params.items() if not v]} cells_differ={nd} lowest_same={lowest_same}")
    return 0


def cmd_leaves(a: argparse.Namespace) -> int:
    r = load(a.replay)
    work = Path(a.workdir)
    bins: set[tuple[int, int]] = set()
    bad_digest, missing = [], []
    for rec in r["records"]:
        path = work / f"leaves-{rec['i']}-{rec['j']}.json"
        if not path.exists():
            missing.append([rec["i"], rec["j"]])
            continue
        leaves = json.loads(path.read_text(encoding="utf-8"))
        digest = hashlib.sha256(json.dumps(leaves).encode()).hexdigest()
        if digest != rec["leaves_sha256"] or len(leaves) != rec["leaves"]:
            bad_digest.append([rec["i"], rec["j"]])
        for lv, idx, *_ in leaves:
            bins.add((int(lv), int(idx)))
    tmax = Fraction(259, 625)
    worst_z, rule_fail, range_fail = Fraction(0), [], []
    for lv, idx in sorted(bins):
        if not (0 <= lv <= r["levels"] and 0 <= idx < LEVEL0 * 4**lv):
            range_fail.append([lv, idx])
            continue
        lo, hi = rx.bin_interval(lv, idx)
        m, z, side = rx.core_of_bin(lo, hi)
        if not (0 <= lo < m < hi <= tmax and rx.bin_rule(z, side)):
            rule_fail.append([lv, idx])
        worst_z = max(worst_z, z)
    doc = {
        "program": "r1224_receipts.py leaves",
        "replay": Path(a.replay).name,
        "cells": len(r["records"]),
        "leaf_files_missing": missing,
        "digest_or_count_differs": bad_digest,
        "distinct_bins": len(bins),
        "bins_by_level": {str(lv): sum(1 for b in bins if b[0] == lv) for lv in range(r["levels"] + 1)},
        "bins_out_of_range": range_fail,
        "bins_failing_rule": rule_fail,
        "largest_z": str(worst_z),
        "largest_z_float": float(worst_z),
        "ok": not missing and not bad_digest and not range_fail and not rule_fail,
    }
    Path(a.out).write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(f"LEAVES {Path(a.replay).name}: ok={doc['ok']} bins={len(bins)} digests_bad={len(bad_digest)} "
          f"rule_fail={len(rule_fail)} zmax={float(worst_z):.3g}")
    return 0 if doc["ok"] else 1


def cmd_poses(a: argparse.Namespace) -> int:
    r = load(a.replay)
    poses: list[dict[str, str]] = []
    for rec in r["records"]:
        for k, (est, lv, idx, x, y) in enumerate(rec.get("lowest_estimates", [])):
            lo, hi = rx.bin_interval(int(lv), int(idx))
            m, z, side = rx.core_of_bin(lo, hi)
            poses.append({"label": f"core:{rec['i']},{rec['j']}:{k}", "kind": "core", "x": str(Fraction(x)), "y": str(Fraction(y)),
                          "t": str(m), "side": str(side), "r1185_estimate": repr(float(est)), "level": str(lv), "index": str(idx)})
    for k, row in enumerate(r.get("lowest_exact_unit_squares", [])):
        poses.append({"label": f"unit:{k}", "kind": "unit", "x": str(Fraction(row["centre"][0])), "y": str(Fraction(row["centre"][1])),
                      "t": str(Fraction(row["tangent"])), "side": "1", "r1185_exact": str(Fraction(row["exact"])),
                      "r1185_core_estimate": repr(float(row["core_estimate"])), "level": str(row["level"]), "index": str(row["index"])})
    if a.kind != "all":
        poses = [p for p in poses if p["kind"] == a.kind]
    Path(a.out).write_text(json.dumps(poses, indent=0) + "\n", encoding="utf-8")
    print(f"POSES {Path(a.replay).name}: core={sum(p['kind'] == 'core' for p in poses)} unit={sum(p['kind'] == 'unit' for p in poses)}")
    return 0


def cmd_check(a: argparse.Namespace) -> int:
    doc = load(a.exact)
    res = doc["results"]
    k5 = [x for x in res if x.get("kind") == "unit"]
    k6 = [x for x in res if x.get("kind") == "core"]
    k5_bad = [x["label"] for x in k5 if Fraction(x["capture"]) != Fraction(x["r1185_exact"])]
    diffs = sorted((float(Fraction(x["capture"]) - Fraction(x["r1185_estimate"])), x["label"]) for x in k6)
    k6_bad = [lab for d, lab in diffs if d < -1e-9]
    least_unit = min(k5, key=lambda x: Fraction(x["capture"])) if k5 else None
    least_core = min(k6, key=lambda x: Fraction(x["capture"])) if k6 else None
    out = {
        "program": "r1224_receipts.py check",
        "exact": Path(a.exact).name,
        "field": doc["field"],
        "K5": {"rows": len(k5), "all_inside_board": all(x["inside_board"] for x in k5), "unequal": k5_bad, "holds": bool(k5) and not k5_bad},
        "K6": {"poses": len(k6), "estimate_above_exact_by_more_than_1e-9": k6_bad, "holds": bool(k6) and not k6_bad,
               "least_exact_minus_estimate": diffs[0] if diffs else None, "largest_exact_minus_estimate": diffs[-1] if diffs else None},
        "least_unit_square": least_unit,
        "least_core": least_core,
    }
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    lu = least_unit["capture_float"] if least_unit else None
    print(f"CHECK {doc['field']}: K5 holds={out['K5']['holds']} ({len(k5)} rows) K6 holds={out['K6']['holds']} ({len(k6)} poses, "
          f"least exact-est={diffs[0][0] if diffs else None!r}) least unit={lu!r}")
    return 0 if out["K5"]["holds"] and out["K6"]["holds"] else 1


def _shrink(node: object, in_list: bool) -> object:
    if isinstance(node, dict):
        out: dict[str, object] = {}
        for key, value in node.items():
            if key == "path" and isinstance(value, str):
                out[key] = Path(value).name
            elif in_list and key in ("capture", "exact") and isinstance(value, str) and len(value) > 80:
                out[f"{key}_sha256"] = hashlib.sha256(value.encode()).hexdigest()
            else:
                out[key] = _shrink(value, in_list)
        return out
    if isinstance(node, list):
        return [_shrink(v, True) for v in node]
    return node


def cmd_compact(a: argparse.Namespace) -> int:
    src, dst = Path(a.src), Path(a.dst)
    doc = _shrink(load(a.src), False)
    if dst.suffix == ".gz":
        data = (json.dumps(doc, separators=(",", ":")) + "\n").encode()
        with dst.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as out:
            out.write(data)
    else:
        dst.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8")
    print(src.name, src.stat().st_size, "->", dst.name, dst.stat().st_size)
    return 0


def _opt(path: Path) -> dict | None:
    if path.exists():
        return load(str(path))
    gz = path.with_name(path.name + ".gz")
    return load(str(gz)) if gz.exists() else None


def cmd_summary(a: argparse.Namespace) -> int:
    d = Path(a.dir)
    rows = []
    for name in a.names:
        row: dict[str, object] = {"name": name}
        prem = _opt(d / f"premises-{name}.json")
        if prem:
            row.update({"premises_ok": prem["ok"], "rows": prem["premises"]["rows"], "rectangles": prem["measure"]["distinct_rectangles"],
                        "n_minus_total": prem["premises"]["n_minus_total"], "field_sha256": prem["field"]["sha256"]})
        comp = _opt(d / f"compare-{name}.json")
        if comp:
            sr = comp["summary_replay"]
            row.update({"replay_identical_to_author": comp["identical_except_cpu"], "cells": sr["cells"], "verdicts": sr["verdicts"],
                        "leaves": sr["leaves"], "boxes": sr["boxes"], "least_accepted_bound": sr["least_accepted_bound"],
                        "cpu_bnb_here": comp["cpu"]["replay_branch_and_bound"], "cpu_author": comp["cpu"]["author_this_invocation"],
                        "wall_here": comp["cpu"]["replay_wall"]})
        lv = _opt(d / f"leaves-{name}.json")
        if lv:
            row.update({"leaf_digests_ok": lv["ok"], "distinct_bins": lv["distinct_bins"]})
        cv = _opt(d / f"cover-{name}.json")
        if cv:
            row.update({"cover_exact": cv["covered"], "cover_gaps": cv["gaps"]})
        ck = _opt(d / f"check-{name}.json")
        if ck:
            row.update({"K5": ck["K5"]["holds"], "K5_rows": ck["K5"]["rows"], "K6": ck["K6"]["holds"], "K6_poses": ck["K6"]["poses"],
                        "K6_least_exact_minus_estimate": ck["K6"]["least_exact_minus_estimate"][0] if ck["K6"]["least_exact_minus_estimate"] else None,
                        "least_core_exact": ck["least_core"]["capture_float"] if ck["least_core"] else None})
        cands = []
        for kind, fname, key in (("r1185 list", f"check-{name}.json", "least_unit_square"), ("search", f"search-{name}.json", "least_inside_board"),
                                 ("dense search", f"search2-{name}.json", "least_inside_board"), ("corner", f"corner-exact-{name}.json", "least_inside_board")):
            doc = _opt(d / fname)
            if doc and doc.get(key):
                r = doc[key]
                cands.append((Fraction(r["capture"]), kind, r))
        if cands:
            c, kind, r = min(cands, key=lambda z: z[0])
            row.update({"least_unit_capture": float(c), "least_unit_capture_minus_1": float(c - 1), "least_found_by": kind,
                        "least_pose": {k: r[k] for k in ("label", "x", "y", "t")},
                        "least_by_source": {k: float(z[0]) for z in cands for k in [z[1]]}})
        rows.append(row)
    Path(a.out).write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    for row in rows:
        print(json.dumps({k: v for k, v in row.items() if k not in ("field_sha256", "least_pose", "verdicts")}))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("compare")
    p.add_argument("replay")
    p.add_argument("author")
    p.add_argument("--out", required=True)
    p = sub.add_parser("leaves")
    p.add_argument("replay")
    p.add_argument("workdir")
    p.add_argument("--out", required=True)
    p = sub.add_parser("poses")
    p.add_argument("replay")
    p.add_argument("--out", required=True)
    p.add_argument("--kind", choices=("all", "core", "unit"), default="all")
    p = sub.add_parser("check")
    p.add_argument("exact")
    p.add_argument("--out", required=True)
    p = sub.add_parser("summary")
    p.add_argument("dir")
    p.add_argument("names", nargs="+")
    p.add_argument("--out", required=True)
    p = sub.add_parser("compact")
    p.add_argument("src")
    p.add_argument("dst")
    a = ap.parse_args()
    cmds = {"compare": cmd_compare, "leaves": cmd_leaves, "poses": cmd_poses, "check": cmd_check, "summary": cmd_summary,
            "compact": cmd_compact}
    return cmds[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
