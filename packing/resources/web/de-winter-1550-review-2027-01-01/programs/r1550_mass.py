"""Exact facts about one selector table of issue 1550, read from the table alone.

    python3 -I r1550_mass.py TABLE.dat [TABLE.dat ...] [--json OUT]

Written for the stage 4 review of issue 1550. It shares no code with the author's
verify.cpp. It reads the text table as whitespace-separated integers:

    SIDE U nh ns W
    nh heights, in units 1/U
    ns + 1 piece ends, in units 1/U
    rows
    rows lines of: line piece weight f[14]    (weight in units 1/W per unit length,
                                               f in units 1/128)
    n tn td                                   (count, threshold tn/td)

and prints, in exact rationals: the shape of the table, the total weight
M = 8 * sum w (b - a), n * theta, the sign of n * theta - M, the largest threshold
count the mass still excludes, and the least gap between critical coordinates. It
decides nothing about coverage.
"""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction


def read(path: str) -> dict:
    with open(path, "rb") as fh:
        raw = fh.read()
    words = raw.split()
    vals = []
    for w in words:
        s = w.decode("ascii")
        body = s[1:] if s[:1] in "+-" else s
        if not body.isdigit():
            raise ValueError(f"{path}: not an integer: {s!r}")
        vals.append(int(s))
    side, u, nh, ns, wden = vals[:5]
    at = 5
    heights = vals[at : at + nh]
    at += nh
    ends = vals[at : at + ns + 1]
    at += ns + 1
    rows_n = vals[at]
    at += 1
    rows = []
    for _ in range(rows_n):
        line, piece, w = vals[at : at + 3]
        f = vals[at + 3 : at + 17]
        at += 17
        rows.append((line, piece, w, tuple(f)))
    n, tn, td = vals[at : at + 3]
    at += 3
    if at != len(vals):
        raise ValueError(f"{path}: {len(vals) - at} integers after the threshold")
    return {
        "path": path,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "crlf": raw.count(b"\r\n"),
        "lf": raw.count(b"\n"),
        "side": side,
        "u": u,
        "nh": nh,
        "ns": ns,
        "wden": wden,
        "heights": heights,
        "ends": ends,
        "rows": rows,
        "n": n,
        "tn": tn,
        "td": td,
    }


def facts(t: dict) -> dict:
    side, u, wden = t["side"], t["u"], t["wden"]
    heights, ends, rows = t["heights"], t["ends"], t["rows"]
    problems = []
    if u & (u - 1):
        problems.append("U is not a power of two")
    if side % 2:
        problems.append("SIDE is odd")
    if ends[0] != 0 or 2 * ends[-1] != side:
        problems.append("the piece ends do not run from 0 to half the side")
    if any(a >= b for a, b in zip(ends, ends[1:])):
        problems.append("the piece ends do not increase")
    if any(h <= 0 or 2 * h > side for h in heights) or any(a >= b for a, b in zip(heights, heights[1:])):
        problems.append("the heights are not increasing in (0, side/2]")
    raw = 0
    zero = 0
    seen = set()
    dup = 0
    wmax = 0
    fmax = 0
    per_key: dict = {}
    for line, piece, w, f in rows:
        if not (0 <= line < t["nh"] and 0 <= piece < t["ns"] and w > 0):
            problems.append("a row is out of range or has no positive weight")
            continue
        raw += w * (ends[piece + 1] - ends[piece])
        zero += not any(f)
        key = (line, piece, f)
        dup += key in seen
        seen.add(key)
        wmax = max(wmax, w)
        fmax = max(fmax, max(abs(x) for x in f))
        per_key[(line, f)] = per_key.get((line, f), 0) + 1
    mass = Fraction(8 * raw, wden * u)
    theta = Fraction(t["tn"], t["td"])
    n = t["n"]
    margin = n * theta - mass
    # the least threshold at which the mass still excludes n squares, and the count the mass excludes at this threshold
    crit = {u // 2, side // 2}
    for v in set(heights) | set(ends):
        for s in (-1, 1):
            for c in (v + s * u // 2, side - v - s * u // 2):
                if u <= 2 * c <= side:
                    crit.add(c)
    cs = sorted(crit)
    gap = min(b - a for a, b in zip(cs, cs[1:]))
    hcrit = {u // 2, side // 2}
    for v in set(heights):
        for s in (-1, 1):
            for c in (v + s * u // 2, side - v - s * u // 2):
                if u <= 2 * c <= side:
                    hcrit.add(c)
    hs = sorted(hcrit)
    hgap = min(b - a for a, b in zip(hs, hs[1:]))
    return {
        "n": n,
        "side": f"{side}/{u}",
        "side_float": side / u,
        "rows": len(rows),
        "rows_without_shift": zero,
        "rows_with_shift": len(rows) - zero,
        "repeated_rows": dup,
        "line_shift_groups": len(per_key),
        "heights": t["nh"],
        "pieces": t["ns"],
        "heights_equal_ends": heights == ends[1:],
        "least_height": f"{heights[0]}/{u}",
        "greatest_height": f"{heights[-1]}/{u}",
        "greatest_weight": f"{wmax}/{wden}",
        "greatest_shift": f"{fmax}/128",
        "mass": f"{mass.numerator}/{mass.denominator}",
        "mass_float": float(mass),
        "theta": f"{t['tn']}/{t['td']}",
        "n_theta_float": float(n * theta),
        "n_theta_minus_mass": f"{margin.numerator}/{margin.denominator}",
        "n_theta_minus_mass_float": float(margin),
        "mass_below_n_theta": margin > 0,
        "mass_over_theta_float": float(mass / theta),
        "n_minus_mass_over_theta_float": float(n - mass / theta),
        "least_theta_that_works": f"{(mass / n).numerator}/{(mass / n).denominator}",
        "least_theta_that_works_float": float(mass / n),
        "critical_coordinates_author": len(cs),
        "least_gap_author": f"{gap}/{u}",
        "critical_coordinates_heights_only": len(hs),
        "least_gap_heights_only": f"{hgap}/{u}",
        "bytes": t["bytes"],
        "sha256": t["sha256"],
        "crlf_line_ends": t["crlf"],
        "lf_line_ends": t["lf"],
        "problems": problems,
    }


def main(argv: list[str]) -> int:
    out = None
    paths = []
    i = 0
    while i < len(argv):
        if argv[i] == "--json":
            out = argv[i + 1]
            i += 2
        else:
            paths.append(argv[i])
            i += 1
    allf = []
    bad = 0
    for p in paths:
        try:
            f = facts(read(p))
        except (ValueError, IndexError) as e:
            print(f"REFUSED when read: {p.rsplit('/', 1)[-1]}: {str(e).rsplit('/', 1)[-1] or type(e).__name__}")
            bad += 1
            continue
        allf.append(f)
        ok = f["mass_below_n_theta"] and not f["problems"]
        bad += not ok
        print(
            f"n={f['n']} side={f['side']}={f['side_float']:.7f} rows={f['rows']} "
            f"(no shift {f['rows_without_shift']}, shift {f['rows_with_shift']}, repeated {f['repeated_rows']}) "
            f"heights={f['heights']} pieces={f['pieces']}"
        )
        print(f"   M = {f['mass']} = {f['mass_float']:.12f}")
        print(f"   theta = {f['theta']}; n theta = {f['n_theta_float']:.12f}")
        print(
            f"   n theta - M = {f['n_theta_minus_mass']} = {f['n_theta_minus_mass_float']:.3e} "
            f"({'positive: the mass is below n theta' if f['mass_below_n_theta'] else 'NOT positive'})"
        )
        print(
            f"   M / theta = {f['mass_over_theta_float']:.9f}, below n by {f['n_minus_mass_over_theta_float']:.3e}; "
            f"least theta the mass allows = M / n = {f['least_theta_that_works_float']:.12f}"
        )
        print(
            f"   critical coordinates (heights and piece ends) {f['critical_coordinates_author']}, least gap {f['least_gap_author']}; "
            f"(heights only) {f['critical_coordinates_heights_only']}, least gap {f['least_gap_heights_only']}"
        )
        print(
            f"   greatest weight {f['greatest_weight']}, greatest shift {f['greatest_shift']}, "
            f"heights {f['least_height']} to {f['greatest_height']}, heights equal piece ends: {f['heights_equal_ends']}"
        )
        print(f"   {f['bytes']} bytes, sha256 {f['sha256']}, CRLF {f['crlf_line_ends']} of {f['lf_line_ends']} line ends")
        if f["problems"]:
            print("   PROBLEMS:", "; ".join(f["problems"]))
    if out:
        with open(out, "w") as fh:
            json.dump(allf, fh, indent=1)
            fh.write("\n")
    print(f"{len(allf)} tables, {bad} with a mass not below n theta or a malformed shape")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
