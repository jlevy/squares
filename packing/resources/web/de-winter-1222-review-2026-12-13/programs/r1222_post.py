"""Lane r1228 (issue 1222), after the findings freeze: the archive, and a closure measurement.

Written after the findings were frozen and after the archive's README.md,
derived-lower-bounds.csv and verify_derived.py had been read. The frozen findings do not
rest on it.

1. The archive: its SHA-256 against the triage pin, and its three members read from the
   zip in memory (nothing is extracted), with their digests.
2. The CSV against this lane's out/derive-1222.json and the case records on main: every
   row's bound, rule, source count, premise value and the target's verified lower bound,
   exactly; the four decimal columns against the exact values.
3. A closure of main's verified lower lane over n = 1..324 under deletion, t-layer
   integer borders and q-fold tilings (s(q^2 n) <= q s(n)), in rigorous rational
   intervals: which counts move, with k = floor(sqrt n) as in the issue and with k the
   floor of the count's verified lower bound. Then the same closure with issue 1228's 39
   claimed values added as if they were registered, to list what the import of that
   issue would move beyond them. A measurement; it decides nothing.

    python3 -I r1222_post.py ZIP DERIVE.json REPO_ROOT OUT.json
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from fractions import Fraction as Q
from pathlib import Path

import yaml

ZIP_SHA256 = "355b90ded1069c289e2e56e657eed79543cc53b2748005cb2587d90f7e2f5df0"
MEMBERS = ("lower-derived-21/README.md", "lower-derived-21/derived-lower-bounds.csv", "lower-derived-21/verify_derived.py")
RAT = r"-?\d+(?:/\d+)?"
DIGITS = 40
TOP = 324


def tok(v: Q) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def sqrt_interval(c: Q, digits: int = DIGITS) -> tuple[Q, Q]:
    p, q = c.numerator, c.denominator
    scale = 10**digits
    r = math.isqrt(p * q * scale * scale)
    exact = r * r == p * q * scale * scale
    return Q(r, q * scale), Q(r if exact else r + 1, q * scale)


def interval(form: str) -> tuple[Q, Q]:
    """A rational interval containing the value of an exact form; anything unknown is refused."""
    s = form.replace(" ", "").replace("√", "sqrt")
    if re.fullmatch(RAT, s):
        v = Q(s)
        return v, v
    m = re.fullmatch(rf"\(?({RAT})\)?\+\(?({RAT})\)?\*?sqrt\(({RAT})\)", s)
    if m:
        a, b, c = Q(m.group(1)), Q(m.group(2)), Q(m.group(3))
        lo, hi = sqrt_interval(c)
        return (a + b * lo, a + b * hi) if b >= 0 else (a + b * hi, a + b * lo)
    m = re.fullmatch(rf"({RAT})\+sqrt(\d+)/(\d+)", s)  # the CSV's "4 + √2/2"
    if m:
        a, c, d = Q(m.group(1)), Q(m.group(2)), Q(m.group(3))
        lo, hi = sqrt_interval(c)
        return a + lo / d, a + hi / d
    m = re.fullmatch(r"1/2\+sqrt\((\d+)-floor\(sqrt\((\d+)\)\)\+1/4\)", s)
    if m and m.group(1) == m.group(2):
        n = int(m.group(1))
        lo, hi = sqrt_interval(Q(n - math.isqrt(n)) + Q(1, 4))
        return Q(1, 2) + lo, Q(1, 2) + hi
    m = re.fullmatch(r"root\(P_\w+,([0-9.]+)\)", s)
    if m:  # n = 11 only: a closed count given by a named root and 32 decimals
        v = Q(m.group(1))
        ulp = Q(1, 10 ** len(m.group(1).split(".")[1]))
        return v - ulp, v + ulp
    raise ValueError(f"unparsed exact form: {form!r}")


def floor_places(v: Q, places: int) -> Q:
    scale = 10**places
    return Q(math.floor(v * scale), scale)


def lanes(root: Path, n: int) -> dict[str, object]:
    text = (root / "packing" / "frontier" / f"n-{n:03d}.md").read_text(encoding="utf-8")
    front = yaml.safe_load(text.split("---")[1])["packing"]
    out: dict[str, object] = {}
    for key in ("verified_lower_bound", "verified_upper_bound"):
        block = front.get(key) or {}
        form = block.get("exact_form")
        out[key] = str(form) if form is not None else None
    return out


def same(a: tuple[Q, Q], b: tuple[Q, Q]) -> bool:
    """Equal values: both exact and equal, or the same exact form reaching the same bracket."""
    return a == b


def check_archive(zip_path: Path) -> tuple[dict[str, object], dict[str, bytes]]:
    data = zip_path.read_bytes()
    out: dict[str, object] = {"zip_bytes": len(data), "zip_sha256": hashlib.sha256(data).hexdigest()}
    out["zip_sha256_matches_pin"] = out["zip_sha256"] == ZIP_SHA256
    members: dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = [i.filename for i in zf.infolist() if not i.is_dir()]
        out["members"] = names
        for name in MEMBERS:
            members[name] = zf.read(name)
    out["member_sha256"] = {k: hashlib.sha256(v).hexdigest() for k, v in members.items()}
    out["member_bytes"] = {k: len(v) for k, v in members.items()}
    return out, members


def check_csv(text: str, derive: dict[str, object], root: Path) -> dict[str, object]:
    rows = list(csv.DictReader(io.StringIO(text)))
    mine = {int(r["n"]): r for r in derive["checked"]}  # type: ignore[union-attr]
    checked = []
    for r in rows:
        n, m = int(r["n"]), int(r["premise_n"])
        d = mine.get(n)
        bound = interval(r["derived_lower_bound"])
        here = lanes(root, n)
        src = lanes(root, m)
        vl = interval(str(here["verified_lower_bound"]))
        vu = interval(str(here["verified_upper_bound"]))
        prem = interval(str(src["verified_lower_bound"]))
        rule = r["rule"]
        km = re.fullmatch(r"L-extension \(k = (\d+)\)", rule)
        t = 1 if km else (0 if rule == "monotonicity" else None)
        out: dict[str, object] = {"n": n, "m": m, "rule": rule}
        out["in_issue_table_and_lane_derivation"] = d is not None
        out["source_count_matches"] = d is not None and int(d["m"]) == m
        out["width_matches"] = d is not None and t is not None and int(d["t"]) == t
        out["k_is_floor_sqrt_n"] = km is None or int(km.group(1)) == math.isqrt(n)
        out["bound_equals_lane_bound"] = d is not None and same(bound, interval(str(d["bound"])))
        out["premise_bound_is_main_verified_lower_at_m"] = same(interval(r["premise_bound"]), prem)
        out["verified_lower_now_is_main_at_n"] = same(interval(r["verified_lower_now"]), vl)
        out["bound_is_premise_minus_t"] = t is not None and same(bound, (prem[0] - t, prem[1] - t))
        lo, hi = bound
        out["decimal_is_floor"] = floor_places(lo, 12) == floor_places(hi, 12) == Q(r["decimal_floor_12dp"])
        out["verified_lower_decimal_is_floor"] = floor_places(vl[0], 12) == floor_places(vl[1], 12) == Q(r["verified_lower_now_decimal"])
        g_lo, g_hi = lo - vl[1], hi - vl[0]
        out["gain_is_floor"] = floor_places(g_lo, 12) == floor_places(g_hi, 12) == Q(r["gain_floor_12dp"])
        u_lo, u_hi = vu[0] - hi, vu[1] - lo
        gap = Q(r["gap_to_verified_upper"])
        out["gap_floor"] = floor_places(u_lo, 12) == floor_places(u_hi, 12) == gap
        out["gap_rounded"] = round(u_lo * 10**12) == round(u_hi * 10**12) == gap * 10**12
        out["gap_within_one_unit"] = abs((u_lo + u_hi) / 2 - gap) <= Q(1, 10**12)
        out["premise_result"] = r["premise_result"]
        out["register_result_now"] = r["register_result_now"]
        keys = ["in_issue_table_and_lane_derivation", "source_count_matches", "width_matches", "k_is_floor_sqrt_n", "bound_equals_lane_bound",
                "premise_bound_is_main_verified_lower_at_m", "verified_lower_now_is_main_at_n", "bound_is_premise_minus_t", "decimal_is_floor",
                "verified_lower_decimal_is_floor", "gain_is_floor", "gap_within_one_unit"]  # fmt: skip
        out["ok"] = all(out[k] is True for k in keys)
        checked.append(out)
    return {
        "rows": len(rows),
        "counts_equal_issue_table": sorted(int(r["n"]) for r in rows) == sorted(mine),
        "all_ok": all(c["ok"] for c in checked) and len(rows) == 21,
        "gap_column_floor_rows": sum(1 for c in checked if c["gap_floor"]),
        "gap_column_rounded_rows": sum(1 for c in checked if c["gap_rounded"]),
        "checked": checked,
    }


# Issue 1228's claimed values (all strict), as the issue states them; used only in the
# second closure, as if registered.
J = Q(1, 1386)
CLAIMS_1228: dict[int, Q] = {
    **{n: Q(v) for n, v in ((37, "6.5"), (42, "6.8729"), (50, "7.4375"), (65, "8.366602"), (66, "8.445"), (67, "8.5"), (74, "8.8882"),
                            (83, "9.383"), (84, "9.45"), (85, "9.5"), (93, "9.9"), (104, "10.45"), (127, "11.5"))},
    128: Q(23, 2), 129: Q(23, 2), 151: Q(25, 2), 152: Q(25, 2), 153: Q(25, 2), 154: Q(25, 2),
    177: Q(27, 2), 178: Q(27, 2), 179: Q(27, 2), 180: Q(27, 2) + J,
    205: Q(29, 2), 206: Q(29, 2), 207: Q(29, 2) + J, 208: Q(29, 2) + J,
    235: Q(31, 2), 236: Q(31, 2) + J, 237: Q(31, 2) + J, 238: Q(31, 2) + J,
    267: Q(33, 2) + J, 268: Q(33, 2) + J, 269: Q(33, 2) + J, 270: Q(33, 2) + J,
    301: Q(35, 2) + Q(1, 1470), 302: Q(35, 2) + Q(1, 1470), 303: Q(35, 2) + Q(1, 1470), 304: Q(35, 2) + Q(1, 1470),
}  # fmt: skip


def closure(base: dict[int, tuple[Q, Q]], k_rule: str) -> dict[str, object]:
    """Raise each count's interval to the best rigorous candidate until nothing moves.

    A candidate moves a count only when its lower end exceeds the count's upper end;
    a candidate whose interval overlaps the count's is recorded as undecided and not used.
    """
    val = dict(base)
    how: dict[int, list[object]] = {}
    undecided: set[tuple[int, str]] = set()
    passes = 0
    while True:
        passes += 1
        best_upto = [0] * (TOP + 1)  # index of the greatest lower end among 1..c
        for c in range(1, TOP + 1):
            prev = best_upto[c - 1]
            best_upto[c] = c if prev == 0 or val[c][0] > val[prev][0] else prev
        moved = False
        for n in range(1, TOP + 1):
            cands: list[tuple[tuple[Q, Q], list[object]]] = []
            if n > 1:
                m = best_upto[n - 1]
                cands.append((val[m], ["deletion", m]))
            k = math.isqrt(n) if k_rule == "sqrt" else max(math.isqrt(n), math.floor(val[n][0]))
            t = 1
            while True:
                cap = n + (k + t) ** 2 - k * k
                m = best_upto[min(cap, TOP)]
                lo, hi = val[m]
                cands.append(((lo - t, hi - t), ["border", m, t, k]))
                if cap >= TOP:
                    break
                t += 1
            q = 2
            while q * q * n <= TOP:
                lo, hi = val[q * q * n]
                cands.append(((lo / q, hi / q), ["tiling", q * q * n, q]))
                q += 1
            for (lo, hi), why in cands:
                if lo > val[n][1]:
                    val[n] = (lo, hi)
                    how[n] = why
                    moved = True
                elif hi > val[n][0] and lo <= val[n][1] and (lo, hi) != val[n]:
                    undecided.add((n, json.dumps(why)))
        if not moved:
            break
    moved_counts = sorted(n for n in how if val[n][0] > base[n][1])
    return {
        "k_rule": k_rule,
        "passes": passes,
        "moved": moved_counts,
        "moves": {str(n): {"from": float(base[n][0]), "to": float(val[n][0]), "least_gain": float(val[n][0] - base[n][1]), "last_rule": how[n]} for n in moved_counts},
        "undecided": sorted({n for n, _ in undecided if n not in how}),
        "final": {str(n): [tok(val[n][0]), tok(val[n][1])] for n in moved_counts},
    }


def main() -> int:
    zip_path, derive_path, root, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    archive, members = check_archive(zip_path)
    derive = json.loads(derive_path.read_text(encoding="utf-8"))
    table = check_csv(members["lower-derived-21/derived-lower-bounds.csv"].decode("utf-8"), derive, root)
    base = {n: interval(str(lanes(root, n)["verified_lower_bound"])) for n in range(1, TOP + 1)}
    issue_counts = sorted(int(r["n"]) for r in derive["checked"])
    with_sqrt = closure(base, "sqrt")
    with_vl = closure(base, "verified-lower")
    raised = dict(base)
    for n, v in CLAIMS_1228.items():
        if v > raised[n][1]:
            raised[n] = (v, v)
    after_1228 = closure(raised, "verified-lower")
    beyond = sorted(set(after_1228["moved"]) - set(CLAIMS_1228))  # type: ignore[arg-type]
    doc = {
        "program": "r1222_post.py",
        "written": "after the findings freeze",
        "archive": archive,
        "csv": table,
        "closure_main_k_sqrt": with_sqrt,
        "closure_main_k_verified_lower": with_vl,
        "closure_main_equals_issue_21": with_sqrt["moved"] == issue_counts and with_vl["moved"] == issue_counts,
        "closure_with_issue_1228_values": after_1228,
        "closure_with_issue_1228_beyond_its_39": beyond,
    }
    out_path.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"POST archive_pin={archive['zip_sha256_matches_pin']} csv_rows={table['rows']} csv_all_ok={table['all_ok']} "
          f"gap_floor={table['gap_column_floor_rows']} gap_rounded={table['gap_column_rounded_rows']}")  # fmt: skip
    print(f"CLOSURE main k=sqrt moved={with_sqrt['moved']} undecided={with_sqrt['undecided']}")
    print(f"CLOSURE main k=floor(VL) moved={with_vl['moved']} undecided={with_vl['undecided']}")
    print(f"CLOSURE equals the issue's 21: {doc['closure_main_equals_issue_21']}")
    print(f"CLOSURE with 1228's values: beyond its 39 = {beyond}")
    return 0 if archive["zip_sha256_matches_pin"] and table["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
