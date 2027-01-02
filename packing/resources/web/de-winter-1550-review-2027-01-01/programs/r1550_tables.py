"""The per-count tables of the review of issue 1550, made from the receipts so that no number is copied by hand.

    python3 -I r1550_tables.py OUT_DIR > OUT_DIR/tables.md

Reads replay-gcc.log, replay-clang.log, mass.json, record.json, scan-N.json, cover-N.log, startcover.txt,
step6.txt and widths.txt in OUT_DIR. A receipt that is missing gives "not run" in its cell.
"""

from __future__ import annotations

import json
import os
import re
import sys
from fractions import Fraction

NS = [37, 39, 50, 51, 65, 66, 67, 68, 69, 70, 82, 83, 84, 85, 86]


def replay(path: str) -> dict:
    out: dict = {}
    if not os.path.exists(path):
        return out
    cur: dict = {}
    for line in open(path):
        if m := re.match(r"side (\d+)/(\d+) = [\d.]+, (\d+) rows, total weight ([\d.]+), threshold ([\d.]+), quotient ([\d.]+) is (below|NOT below) (\d+)", line):
            cur = {"rows": int(m[3]), "weight": m[4], "theta": m[5], "quotient": m[6], "below": m[7] == "below"}
        elif m := re.match(r"(\d+) starting boxes, (\d+) last boxes", line):
            cur.update(start=int(m[1]), last=int(m[2]))
        elif m := re.match(r"(\d+) boxes tested, (\d+) more after halving, (\d+) failed", line):
            cur.update(tested=int(m[1]), more=int(m[2]), failed=int(m[3]))
        elif line.startswith("PROVED"):
            cur["proved"] = line.strip()
        elif m := re.match(r"n=(\d+) wall=([\d.]+) user=([\d.]+) sys=([\d.]+)", line):
            cur.update(wall=float(m[2]), user=float(m[3]), sys=float(m[4]))
        elif m := re.match(r"n=(\d+) exit=(\d+)", line):
            cur["exit"] = int(m[2])
            out[int(m[1])] = cur
            cur = {}
    return out


def cover(path: str) -> dict | None:
    if not os.path.exists(path):
        return None
    text = open(path).read()
    rec: dict = {"ranges": len(re.findall(r"\[PASS\]", text)), "fails": len(re.findall(r"\[FAIL\]", text))}
    if m := re.search(r"total: certified (\d+), outside the wall (\d+), evaluations (\d+), depth (\d+), uncovered (\d+)", text):
        rec.update(certified=int(m[1]), outside=int(m[2]), evaluations=int(m[3]), depth=int(m[4]), uncovered=int(m[5]))
    if m := re.search(r"VERDICT: (\w+( \w+)?)", text):
        rec["verdict"] = m[1]
    if m := re.search(r"time: real ([\d.]+) user ([\d.]+)", text):
        rec["user"] = float(m[2])
    if m := re.search(r"exit: (\d+)", text):
        rec["exit"] = int(m[1])
    return rec


def f(n: int) -> str:
    return f"{n:,}"


def main() -> int:
    out = sys.argv[1]
    g, c = replay(os.path.join(out, "replay-gcc.log")), replay(os.path.join(out, "replay-clang.log"))
    mass = {m["n"]: m for m in json.load(open(os.path.join(out, "mass.json")))}
    rec = {r["n"]: r for r in json.load(open(os.path.join(out, "record.json")))}
    sc = open(os.path.join(out, "startcover.txt")).read() if os.path.exists(os.path.join(out, "startcover.txt")) else ""
    s6 = open(os.path.join(out, "step6.txt")).read() if os.path.exists(os.path.join(out, "step6.txt")) else ""

    print("### A. The claims against the record\n")
    print("| $n$ | Claimed $s(n) \\ge$ | Held in both lower lanes | Improvement | Verified upper bound minus the claim |")
    print("| ---: | --- | --- | --- | ---: |")
    for n in NS:
        r = rec[n]
        same = r["reported_lower"] == r["verified_lower"]
        held = f"${r['reported_lower']}$ = {r['reported_lower_float']:.8f}, `{r['reported_lower_entry']}`" + ("" if same else f"; verified lane ${r['verified_lower']}$")
        print(f"| {n} | ${r['claim']}$ = {r['claim_float']:.8f} | {held} | ${r['claim_minus_reported_lower']}$ = {r['claim_minus_reported_lower_float']:.7f} | {r['upper_minus_claim_float']:.5f} |")

    print("\n### B. The replay of the author's program\n")
    print("| $n$ | Rows | Starting boxes | Last boxes | More after halving | Failed | Verdict, `g++` | Verdict, `clang++` | Wall and CPU seconds, `g++` |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |")
    tw = tu = cw = cu = 0.0
    for n in NS:
        a, b = g.get(n, {}), c.get(n, {})
        va = "`PROVED`, exit 0" if a.get("exit") == 0 and "proved" in a else "not proved"
        same = all(a.get(k) == b.get(k) for k in ("rows", "start", "last", "tested", "more", "failed", "proved", "weight", "theta", "quotient"))
        vb = ("`PROVED`, the same counts" if same else "`PROVED`, counts differ") if b.get("exit") == 0 and "proved" in b else "not proved"
        print(f"| {n} | {f(a['rows'])} | {f(a['start'])} | {f(a['last'])} | {a['more']} | {a['failed']} | {va} | {vb} | {a['wall']:.1f} and {a['user'] + a['sys']:.1f} |")
        tw += a["wall"]
        tu += a["user"] + a["sys"]
        cw += b.get("wall", 0)
        cu += b.get("user", 0) + b.get("sys", 0)
    print(f"\nTotals: `g++` {tw:.1f} s wall and {tu:.1f} CPU-seconds; `clang++` {cw:.1f} s wall and {cu:.1f} CPU-seconds.")

    print("\n### C. The mass, exactly\n")
    print("| $n$ | $M$ with all eight images | $\\theta$ | $n\\theta - M$ | $M/\\theta$ | Rows without and with a shift | Least gap of critical numbers |")
    print("| ---: | --- | --- | --- | ---: | --- | --- |")
    for n in NS:
        m = mass[n]
        th = Fraction(m["theta"])
        print(
            f"| {n} | ${m['mass']}$ = {m['mass_float']:.9f} | {float(th):.9f} | ${m['n_theta_minus_mass']}$ = {m['n_theta_minus_mass_float']:.3e} | "
            f"{m['mass_over_theta_float']:.9f} | {m['rows_without_shift']} and {m['rows_with_shift']} | ${m['least_gap_author']}$ |"
        )

    print("\n### D. The checks of this lane\n")
    print("| $n$ | `r1550_cover`: verdict | Boxes certified | Outside the wall | Depth | CPU seconds | Starting boxes cover the domain | Step 6, least margin | Least claim found minus $\\theta$ |")
    print("| ---: | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |")
    total = 0.0
    done = 0
    for n in NS:
        cv = cover(os.path.join(out, f"cover-{n}.log"))
        side = mass[n]["side"]
        scv = "covered, exact" if re.search(rf"side {side}: .*: COVERED", sc) else "not run"
        m6 = re.search(rf"^side {side}: .*least margin 1/2 - \|d\| = (\S+) = [\d.]+: HOLDS", s6, re.M)
        s6v = f"${m6[1]}$, holds" if m6 else "not run"
        sp = os.path.join(out, f"scan-{n}.json")
        slack = "not run"
        if os.path.exists(sp):
            e = json.load(open(sp))["exact"][0]
            slack = f"{e['claim_minus_threshold']:.3e}"
        if cv is None or "verdict" not in cv:
            print(f"| {n} | not run | | | | | {scv} | {s6v} | {slack} |")
            continue
        ok = cv.get("exit") == 0 and cv["verdict"].startswith("HOLDS") and cv["uncovered"] == 0 and cv["ranges"] == 8
        total += cv["user"]
        done += ok
        print(f"| {n} | {'holds, all eight ranges, none uncovered' if ok else 'NOT PROVED'} | {f(cv['certified'])} | {f(cv['outside'])} | {cv['depth']} | {cv['user']:.0f} | {scv} | {s6v} | {slack} |")
    print(f"\n`r1550_cover` held on {done} of 15 tables, in {total:.0f} CPU-seconds.")

    np = os.path.join(out, "nextside.txt")
    if os.path.exists(np):
        rows: dict = {}
        for line in open(np):
            m = re.match(r"n=(\d+) side (\d+)/1024 raised by (\S+) to \S+: least exact claim found ([\d.]+) at .*threshold ([\d.]+); threshold minus claim (\S+): (.*)", line)
            if m:
                rows.setdefault(int(m[1]), {})[m[3]] = (m[4], float(m[6]), m[7].startswith("NOT"))
        # a control of r1550_mutate.py may have found a tile where this search found none
        for n in NS:
            cp = os.path.join(out, f"controls-{n}", "controls.json")
            if n in rows and os.path.exists(cp):
                ctl = json.load(open(cp))["controls"]
                for key, name in (("1/1024", "side-raised-1"), ("1/256", "side-raised-4")):
                    t = ctl.get(name, {}).get("deficient_tile")
                    if t and t["below_threshold"] and key in rows[n] and t["threshold_minus_claim"] > rows[n][key][1]:
                        rows[n][key] = (f"{t['claim_float']:.9f}", t["threshold_minus_claim"], True)
        print("\n### E. The next sides up\n")
        print("| $n$ | $\\theta$ | Side raised by $1/1024$: least claim found | $\\theta$ minus it | Side raised by $4/1024$: least claim found | $\\theta$ minus it |")
        print("| ---: | ---: | ---: | --- | ---: | --- |")
        c1 = c4 = 0
        for n in NS:
            if n not in rows or len(rows[n]) < 2:
                continue
            a, b = rows[n]["1/1024"], rows[n]["1/256"]
            c1 += a[2]
            c4 += b[2]
            th = float(Fraction(mass[n]["theta"]))
            va = f"{a[1]:.3e}: not a certificate" if a[2] else f"{a[1]:.3e}: none below found"
            vb = f"{b[1]:.3e}: not a certificate" if b[2] else f"{b[1]:.3e}: none below found"
            print(f"| {n} | {th:.9f} | {a[0]} | {va} | {b[0]} | {vb} |")
        print(f"\nA tile below the threshold was found for {c1} of {len(rows)} tables at a side raised by $1/1024$ and for {c4} at a side raised by $4/1024$.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
