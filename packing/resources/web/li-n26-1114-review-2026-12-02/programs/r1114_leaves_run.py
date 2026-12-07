"""C7 on the published leaf-domain files (issue 1114): plumbing around the frozen r1114_leaf.py.

Written by review lane r1114 AFTER the checker freeze, after reading the source's record
tables. It decides nothing itself: every verdict is r1114_leaf.verify_chk's.

Usage:
  python -I r1114_leaves_run.py --table SRC/recheck/trees_e1check2.csv --chk-root DIR
      --grid GRID270.txt --headers H1.json [H2.json ...] --out OUT.json

Inputs, all published data of the source:
  * the table of the 807 statement trees (class, pattern as `h=(sw,fx,fy); roles m0 .. m14`
    with the roles in the order 0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 15, 16, 18, 22, 24, corner,
    group, grid size K, number of H leaves, name of the leaf-domain file);
  * the leaf-domain files written by the source's e1check2 (records/trees_L0.zip and
    records/trees_L0_local.zip, unpacked under DIR);
  * the base grid of 270 bins. The source does not publish it as a file; GRID270.txt was
    rebuilt with the source's generator function make_spec.build_grid and is used here only
    if the SHA-256 of its lines equals the grid digest that the source's header records
    (cert_fheaders.json and others, given with --headers) carry for certificates of 271
    breakpoints;
  * six banded grids, built here from the base grid by the rule of docs/PIECES_SPEC.md
    Section 1 and used only if their digests occur in the header records: bw and by as that
    document defines them (522 and 526 bins); r2, x3 and x4 as open_case/RESULTS.md
    describes them in prose (286, 482 and 542 bins); and the grid of 346 bins, whose bands
    (bins 0-6, 263-269 and 91-114 cut in three) no document of the release states and which
    was found by searching band positions until the digest matched.
A tree on a grid whose digest is not matched is reported as not checked.

What the result means: for each leaf domain the source's tree checker wrote, the statement
holds on the whole domain by this lane's interval program. Whether those domains are what
the certificates derive rests on the source's e1check2, which wrote them.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import r1114_leaf as leaf  # noqa: E402

ROLES = (0, 1, 3, 4, 6, 7, 9, 10, 12, 14, 15, 16, 18, 22, 24)
X3 = [(0, 6, 3), (263, 269, 3), (91, 108, 3), (154, 191, 3), (201, 236, 3)]
BANDS = {
    "bw": [(0, 20, 3), (64, 105, 3), (164, 205, 3), (249, 269, 3)],      # PIECES_SPEC Section 1, K = 522
    "by": [(0, 20, 3), (140, 225, 3), (249, 269, 3)],                      # PIECES_SPEC Section 1, K = 526
    "r2": [(92, 107, 2)],                                                  # open_case/RESULTS.md table C1, K = 286
    "x3": X3,                                                              # the same table, K = 482
    "x4": X3 + [(120, 149, 3)],                                            # RESULTS.md D2 (40 to 50 degrees), K = 542
    "g346": [(0, 6, 3), (263, 269, 3), (91, 114, 3)],                      # found by search over bands, K = 346
}


def digest(grid) -> str:
    return hashlib.sha256("\n".join("%d %d" % pq for pq in grid).encode()).hexdigest()


def banded(base, bands):
    """Every bin of a band (lo, hi, f) is cut in f equal parts of t (PIECES_SPEC Section
    1). The text form is that of the source's open_case/mk_spec_bands.py: the f breakpoints
    that start the parts of a band bin are written over f*q, every other one over q."""
    fac = {}
    for lo, hi, f in bands:
        for a in range(lo, hi + 1):
            fac[a] = max(fac.get(a, 1), f)
    q = base[0][1]
    out = []
    for a in range(len(base) - 1):
        p, p2 = base[a][0], base[a + 1][0]
        assert base[a][1] == q and base[a + 1][1] == q
        f = fac.get(a, 1)
        if f > 1:
            out += [(p * (f - j) + p2 * j, q * f) for j in range(f)]
        else:
            out.append((p, q))
    out.append(base[-1])
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True)
    ap.add_argument("--chk-root", required=True)
    ap.add_argument("--grid", required=True)
    ap.add_argument("--headers", nargs="+", required=True)
    ap.add_argument("--status")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    base = [tuple(int(t) for t in ln.split()) for ln in Path(args.grid).read_text().split("\n") if ln.strip()]
    recorded = {}
    for hp in args.headers:
        for name, d in json.loads(Path(hp).read_text()).items():
            if isinstance(d, dict) and "grid_sha256" in d:
                n = d.get("n_grid") or (d["K"] + 1 if "K" in d else None)
                recorded.setdefault((n, d["grid_sha256"]), []).append(name)
    grids = {}
    info = {"base_grid_digest": digest(base),
            "base_grid_digest_in_header_records": len(recorded.get((271, digest(base)), []))}
    if info["base_grid_digest_in_header_records"]:
        grids[270] = [base]
    variants = {}
    for name, bands in BANDS.items():
        for form, gg in (("as_mk_spec_bands", banded(base, bands)),):
            dg = digest(gg)
            hits = len(recorded.get((len(gg), dg), []))
            variants[name] = {"breakpoints": len(gg), "digest": dg, "in_header_records": hits}
            if hits:
                grids.setdefault(len(gg) - 1, []).append(gg)
    info["banded_grids"] = variants
    info["recorded_grid_digests"] = {f"{n}:{d[:12]}": len(v) for (n, d), v in sorted(recorded.items(), key=lambda kv: str(kv[0]))}
    side = None
    if args.status:
        with open(args.status, newline="", encoding="utf-8") as fh:
            side = {"(" + r["cls"].replace(" ", ",") + ")" for r in csv.DictReader(fh) if r["group"] == "trees"}
    chks = {p.name: p for p in Path(args.chk_root).rglob("*.chk")}
    with open(args.table, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    mu = F(1, 10000)
    tally = {"trees": 0, "no_leaf_file": 0, "grid_not_available": 0, "checked_trees": 0, "leaves": 0,
             "verified": 0, "count_differs": 0, "failed_trees": []}
    per_source: dict = {}
    per_class: dict = {}
    min_margin = None
    for r in rows:
        tally["trees"] += 1
        src = r["source"]
        ps = per_source.setdefault(src, {"trees": 0, "checked_trees": 0, "leaves_in_table": 0, "leaves_checked": 0,
                                         "verified": 0, "no_leaf_file": 0, "grid_not_available": 0})
        ps["trees"] += 1
        ps["leaves_in_table"] += int(r["H_leaves"] or 0)
        pc = per_class.setdefault(r["cls"], {"side_case": (r["cls"] in side) if side is not None else None,
                                             "sources": [], "trees": 0, "checked_trees": 0, "leaves_in_table": 0,
                                             "verified": 0})
        if src not in pc["sources"]:
            pc["sources"].append(src)
        pc["trees"] += 1
        pc["leaves_in_table"] += int(r["H_leaves"] or 0)
        if r["chk"] not in chks:
            tally["no_leaf_file"] += 1
            ps["no_leaf_file"] += 1
            continue
        K = int(r["K"])
        if K not in grids:
            tally["grid_not_available"] += 1
            ps["grid_not_available"] += 1
            continue
        m = re.match(r"h=\((\d),(\d),(\d)\); roles ((?:\d+ ?){15})$", r["pattern"])
        if not m:
            tally["failed_trees"].append({"chk": r["chk"], "why": "pattern not parsed"})
            continue
        marks = [int(t) for t in m.group(4).split()]
        pattern = {"h": [int(m.group(i)) for i in (1, 2, 3)], "role_mark": dict(zip(ROLES, marks))}
        best = None
        for g in grids[K]:
            res = leaf.verify_chk(str(chks[r["chk"]]), g, pattern, int(r["corner"]), int(r["group"]), mu)
            if best is None or res["verified"] > best["verified"]:
                best = res
        tally["checked_trees"] += 1
        ps["checked_trees"] += 1
        pc["checked_trees"] += 1
        tally["leaves"] += best["leaves"]
        ps["leaves_checked"] += best["leaves"]
        tally["verified"] += best["verified"]
        ps["verified"] += best["verified"]
        pc["verified"] += best["verified"]
        if best["leaves"] != int(r["H_leaves"] or 0):
            tally["count_differs"] += 1
        if best["verified"] != best["leaves"]:
            tally["failed_trees"].append({"chk": r["chk"], "sel": [r["corner"], r["group"]], "leaves": best["leaves"],
                                          "verified": best["verified"], "first": best["failed"][:2]})
        if best["min_margin"] is not None:
            min_margin = best["min_margin"] if min_margin is None else min(min_margin, best["min_margin"])
    tally["min_margin"] = min_margin
    ok = tally["checked_trees"] > 0 and tally["verified"] == tally["leaves"] and tally["count_differs"] == 0
    out = {"verdict": "ALL_CHECKED_LEAVES_VERIFIED" if ok else "ATTENTION", "grids": info, "tally": tally,
           "per_source": per_source, "per_class": per_class}
    Path(args.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    sys.stdout.write(f"{out['verdict']} trees={tally['trees']} checked_trees={tally['checked_trees']} "
                     f"leaves={tally['leaves']} verified={tally['verified']} no_leaf_file={tally['no_leaf_file']} "
                     f"grid_not_available={tally['grid_not_available']} min_margin={min_margin}\n")
    sys.stdout.write(json.dumps(per_source) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
