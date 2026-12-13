"""Lane r1214: self-tests of the two new readers and the adapted programs (K0h to K0k).

usage: r1214_selftest.py OUT_JSON SCRATCH_DIR

Nothing here reads the subject. Standard library only; run with ``-I``. The
deciders themselves are tested by ``r1198_selftest.py`` (K0a to K0g), which is
run separately from this packet's byte-identical copy.
"""

from __future__ import annotations

import contextlib
import gzip
import io
import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402

E40 = Fr(1, 10**40)
RESULTS: list[dict] = []


def record(test_id: str, name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"id": test_id, "name": name, "ok": bool(ok), "detail": detail})


def fs(x: Fr | int) -> str:
    return ex.frac_str(Fr(x))


def cert_text(n: int, side: Fr | int, rows: list[tuple], comments: tuple[str, ...] = ("# x y t",)) -> str:
    lines = [*comments, f"{n} {fs(side)}"]
    lines += [" ".join(fs(v) for v in r) for r in rows]
    return "\n".join(lines) + "\n"


YAML_HEAD = """softschema:
  contract: packing.squares:Witness/v2
  schema: https://example.invalid/witness.schema.yaml
  envelope: witness
  status: enforced
witness:
  id: W-test
  n: {n}
  side: '{side}'
  square_size: '1'
  representation: center-basis
  scalar:
    kind: rational
  coordinates:
    origin: lower-left
    axes: x-right-y-up
    angle_unit: not-applicable
  claim:
    coordinate_provenance: reported
    method: exact-algebraic
    limitations: A synthetic file.
  squares:
"""


def yaml_text(n: int, side: Fr | int, rows: list[tuple]) -> str:
    out = [YAML_HEAD.format(n=n, side=fs(side))]
    for k, (cx, cy, ux, uy) in enumerate(rows, 1):
        out.append(f"  - id: {k}\n    center: ['{fs(cx)}', '{fs(cy)}']\n    basis: ['{fs(ux)}', '{fs(uy)}']\n")
    return "".join(out)


def summary(r: dict) -> str:
    return f"{r['verdict']} {r['failures']} A={r['method_a']} B={r['method_b']} walls={r['walls']['negative']}/{r['walls']['zero']}"


H = Fr(1, 2)
GRID_T = [(H, H, 0), (3 * H, H, 0), (H, 3 * H, 0), (3 * H, 3 * H, 0)]
GRID_B = [(x, y, 1, 0) for x, y, _ in GRID_T]
EDGE_T = [(Fr(3, 2), H, 0), (Fr(7, 5), Fr(17, 10), H)]
EDGE_B = [(Fr(3, 2), H, 1, 0), (Fr(7, 5), Fr(17, 10), Fr(3, 5), Fr(4, 5))]


def valid(r: dict, touching: int, walls: int) -> bool:
    return (
        r["verdict"] == "VALID"
        and r["method_a"]["touching"] == touching
        and r["method_a"]["overlap"] == 0
        and r["method_b"]["clip_positive"] == 0
        and r["walls"]["zero"] == walls
    )


# ------------------------------------------------------------------ K0h


def k0h(scratch: str) -> None:
    ft = fm.parse_tangent_cert(cert_text(4, 2, GRID_T))
    fb = fm.parse_centre_basis_yaml(yaml_text(4, 2, GRID_B))
    r = ex.decide(ft.packing, 4)
    record("K0h", "tangent form, grid 2 by 2 in side 2: six touching pairs, eight wall contacts", valid(r, 6, 8), summary(r))
    r = ex.decide(fb.packing, 4)
    record("K0h", "centre-basis form, the same grid", valid(r, 6, 8), summary(r))
    c = ex.compare_forms(ft.packing, fb.packing)
    record("K0h", "the two forms of the grid are the same packing in the same order", c["same_packing_exactly"] and c["same_order"], "")

    record("K0h", "the half-angle tangent 1/2 gives the direction (3/5, 4/5)", fm.tangent_direction(H) == (Fr(3, 5), Fr(4, 5)), str(fm.tangent_direction(H)))
    ft = fm.parse_tangent_cert(cert_text(2, Fr(12, 5), EDGE_T))
    fb = fm.parse_centre_basis_yaml(yaml_text(2, Fr(12, 5), EDGE_B))
    r = ex.decide(ft.packing, 2)
    record("K0h", "tangent form, 3-4-5 square corner on an edge, side 12/5: one touching pair, two wall contacts", valid(r, 1, 2), summary(r))
    r = ex.decide(fb.packing, 2)
    record("K0h", "centre-basis form, the same two squares", valid(r, 1, 2), summary(r))
    c = ex.compare_forms(ft.packing, fb.packing)
    record("K0h", "the two forms of the 3-4-5 packing are the same packing", c["same_packing_exactly"] and c["same_order"], "")
    moved = fm.parse_tangent_cert(cert_text(2, Fr(12, 5), [EDGE_T[0], (Fr(7, 5), Fr(17, 10) - E40, H)]))
    r = ex.decide(moved.packing, 2)
    ok = r["verdict"] == "REFUSED" and r["failures"] == ["overlap"] and r["method_b"]["clip_positive"] == 1
    record("K0h", "tangent form, the 3-4-5 square moved 1e-40 into the edge: refused by A and B", ok, summary(r))

    base = fm.square_from_tangent(Fr(7, 5), Fr(17, 10), H)
    same = [fm.same_square(base, fm.square_from_tangent(Fr(7, 5), Fr(17, 10), t)) for t in (Fr(-2), Fr(3), Fr(-1, 3))]
    record("K0h", "t, -1/t, (1 + t)/(1 - t) and (t - 1)/(t + 1) give the same square exactly", all(same), str(same))
    other = fm.square_from_tangent(Fr(7, 5), Fr(17, 10), Fr(1, 3))
    record("K0h", "another tangent gives another square", not fm.same_square(base, other), "")
    mirror = fm.square_from_tangent(Fr(7, 5), Fr(17, 10), -H)
    ok = fm.same_square(mirror, base.mirrored_in_place()) and not fm.same_square(mirror, base)
    record("K0h", "the tangent -t gives the mirror image of the corners, another square", ok, "")
    mirror = fm.square_from_basis(Fr(7, 5), Fr(17, 10), Fr(3, 5), Fr(-4, 5))
    record("K0h", "the basis (c, -s) gives the mirror image of the corners", fm.same_square(mirror, base.mirrored_in_place()), "")
    quarter = fm.square_from_basis(Fr(7, 5), Fr(17, 10), Fr(-4, 5), Fr(3, 5))
    record("K0h", "the quarter-turned basis gives the same square", fm.same_square(quarter, base), "")
    record("K0h", "every tangent gives an exactly unit square", all(fm.square_from_tangent(Fr(0), Fr(0), Fr(p, q)).unit for p in range(-7, 8) for q in (1, 3, 10**20 + 1)), "")

    ft0 = fm.parse_tangent_cert(cert_text(4, 2, GRID_T, comments=()))
    ft2 = fm.parse_tangent_cert(cert_text(4, 2, GRID_T, comments=("# one", "# two")))
    ok = len(ft0.packing.squares) == len(ft2.packing.squares) == 4 and ft0.packing.side == ft2.packing.side == 2
    record("K0h", "a tangent file with no comment line and with two is read alike", ok, "")
    gz = os.path.join(scratch, "grid.cert.gz")
    with gzip.open(gz, "wt", encoding="ascii", newline="") as fh:
        fh.write(cert_text(4, 2, GRID_T))
    plain = os.path.join(scratch, "grid.cert")
    with open(plain, "w", encoding="ascii", newline="") as fh:
        fh.write(cert_text(4, 2, GRID_T))
    a, b = fm.read_tangent_cert(gz), fm.read_tangent_cert(plain)
    record("K0h", "a gzipped tangent file is read as the plain one", ex.compare_forms(a.packing, b.packing)["same_order"], "")
    dec = fm.parse_tangent_cert("2 2.4\n1.5 0.5 0\n1.4 1.7 0.5\n")
    record("K0h", "plain decimals are read as the rationals they denote", ex.compare_forms(dec.packing, ft.packing)["same_order"], "")

    ok = fm.sci_round(Fr(12345, 10), 3) == "1.23e+3" and fm.sci_round(Fr(12355, 10), 3) == "1.24e+3"
    ok = ok and fm.sci_round(Fr(9996, 1000), 3) == "1.00e+1" and fm.sci_round(Fr(-29770665, 10**15), 4) == "-2.977e-8"
    ok = ok and fm.sci_round(Fr(0), 5) == "0" and ex.sci(Fr(12355, 10), 3) == "1.23e+3"
    record("K0h", "sci_round rounds half away from zero where sci truncates", ok, "")


# ------------------------------------------------------------------ K0i


def refuses(fn, text: str) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(text)
    except ex.ReaderError as exc:
        return True, str(exc)[:70]
    return False, "accepted"


def k0i() -> None:
    good_t = cert_text(2, Fr(12, 5), EDGE_T)
    good_b = yaml_text(2, Fr(12, 5), EDGE_B)
    row2 = "7/5 17/10 1/2\n"
    cen2 = "    center: ['7/5', '17/10']\n"
    bas2 = "    basis: ['3/5', '4/5']\n"
    assert row2 in good_t and cen2 in good_b and bas2 in good_b
    t = fm.parse_tangent_cert
    b = fm.parse_centre_basis_yaml
    cases = [
        ("tangent: zero denominator", t, good_t.replace(row2, "7/5 17/0 1/2\n")),
        ("tangent: nan", t, good_t.replace(row2, "7/5 nan 1/2\n")),
        ("tangent: inf", t, good_t.replace(row2, "7/5 17/10 inf\n")),
        ("tangent: exponent token", t, good_t.replace(row2, "7/5 17e-1 1/2\n")),
        ("tangent: row with two numbers", t, good_t.replace(row2, "7/5 17/10\n")),
        ("tangent: row with four numbers", t, good_t.replace(row2, "7/5 17/10 1/2 0\n")),
        ("tangent: header with one token", t, good_t.replace("2 12/5\n", "2\n")),
        ("tangent: header with three tokens", t, good_t.replace("2 12/5\n", "2 12/5 1\n")),
        ("tangent: header count not a natural number", t, good_t.replace("2 12/5\n", "-2 12/5\n")),
        ("tangent: header count a decimal", t, good_t.replace("2 12/5\n", "2.0 12/5\n")),
        ("tangent: side zero", t, good_t.replace("2 12/5\n", "2 0\n")),
        ("tangent: side negative", t, good_t.replace("2 12/5\n", "2 -12/5\n")),
        ("tangent: blank line after the header", t, good_t.replace(row2, "\n" + row2)),
        ("tangent: blank last line", t, good_t + "\n"),
        ("tangent: comment line after the header", t, good_t.replace(row2, "# note\n" + row2)),
        ("tangent: trailing text", t, good_t + "end\n"),
        ("tangent: no final newline", t, good_t[:-1]),
        ("tangent: two spaces between numbers", t, good_t.replace(row2, "7/5  17/10 1/2\n")),
        ("tangent: a tab between numbers", t, good_t.replace(row2, "7/5\t17/10 1/2\n")),
        ("tangent: a leading space", t, good_t.replace(row2, " " + row2)),
        ("tangent: carriage returns", t, good_t.replace("\n", "\r\n")),
        ("tangent: no header at all", t, "# only a comment\n"),
        ("tangent: an empty file", t, ""),
        ("basis: zero denominator", b, good_b.replace(cen2, "    center: ['7/5', '17/0']\n")),
        ("basis: NaN", b, good_b.replace(cen2, "    center: ['7/5', '.nan']\n")),
        ("basis: missing coordinate", b, good_b.replace(cen2, "    center: ['7/5']\n")),
        ("basis: three coordinates", b, good_b.replace(cen2, "    center: ['7/5', '17/10', '0']\n")),
        ("basis: missing basis", b, good_b.replace(bas2, "")),
        ("basis: missing center", b, good_b.replace(cen2, "")),
        ("basis: zero basis", b, good_b.replace(bas2, "    basis: ['0', '0']\n")),
        ("basis: unquoted coordinates", b, good_b.replace(cen2, "    center: [7/5, 17/10]\n")),
        ("basis: second side", b, good_b.replace("  square_size", "  side: '3'\n  square_size")),
        ("basis: unexpected header line", b, good_b.replace("  n: 2\n", "  n: 2\n  tolerance: 1e-9\n")),
        ("basis: another representation", b, good_b.replace("center-basis\n", "corners\n")),
        ("basis: another origin", b, good_b.replace("lower-left\n", "container-center\n")),
        ("basis: another scalar kind", b, good_b.replace("kind: rational\n", "kind: decimal\n")),
        ("basis: square id out of sequence", b, good_b.replace("  - id: 2\n", "  - id: 3\n")),
        ("basis: side zero", b, good_b.replace("side: '12/5'", "side: '0'")),
        ("basis: square_size not 1", b, good_b.replace("square_size: '1'", "square_size: '2'")),
        ("basis: count not a natural number", b, good_b.replace("  n: 2\n", "  n: two\n")),
        ("basis: trailing line", b, good_b + "  note: x\n"),
        ("basis: no final newline", b, good_b[:-1]),
        ("basis: no squares block", b, good_b.split("  squares:\n")[0]),
    ]
    for name, fn, text in cases:
        ok, detail = refuses(fn, text)
        record("K0i", name + " is refused by the reader", ok, detail)
    for name, form in (
        ("tangent", fm.parse_tangent_cert(good_t.replace("2 12/5\n", "3 12/5\n"))),
        ("basis", fm.parse_centre_basis_yaml(good_b.replace("  n: 2\n", "  n: 3\n"))),
    ):
        r = ex.decide(form.packing, 2)
        record("K0i", f"{name}: a declared count that differs from the number of squares is refused by the count", r["failures"] == ["count"], summary(r))
    r = ex.decide(fm.parse_tangent_cert(good_t).packing, 3)
    record("K0i", "tangent: an expected count that differs is refused by the count", r["failures"] == ["count"], summary(r))


# ------------------------------------------------------------------ K0j


def k0j() -> None:
    for f, word in ((1 + E40, "larger"), (1 - E40, "smaller")):
        rows = list(EDGE_B)
        cx, cy, ux, uy = rows[1]
        rows[1] = (cx, cy, f * ux, f * uy)
        form = fm.parse_centre_basis_yaml(yaml_text(2, Fr(12, 5), rows))
        r = ex.decide(form.packing, 2)
        nu = r["not_unit"][0] if r["not_unit"] else {}
        ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and nu.get("square") == 2
        ok = ok and nu.get("larger_than_unit") == (word == "larger")
        record("K0j", f"centre-basis form, a basis scaled {word} by 1e-40: NOT_UNIT", ok, summary(r))
    rows = list(EDGE_B)
    rows[1] = (Fr(7, 5), Fr(17, 10), Fr(3, 5), Fr(4, 5) + E40)
    r = ex.decide(fm.parse_centre_basis_yaml(yaml_text(2, Fr(12, 5), rows)).packing, 2)
    ok = r["verdict"] == "REFUSED" and "shape" in r["failures"] and r["not_unit_count"] == 1
    record("K0j", "centre-basis form, a basis (3/5, 4/5 + 1e-40): NOT_UNIT", ok, summary(r))
    rows = [(H, H, 1 - E40, 0)]
    r = ex.decide(fm.parse_centre_basis_yaml(yaml_text(1, 2, rows)).packing, 1)
    ok = r["verdict"] == "REFUSED" and r["failures"] == ["shape"]
    record("K0j", "centre-basis form, a lone square with basis (1 - 1e-40, 0): refused by shape alone", ok, summary(r))


# ------------------------------------------------------------------ K0k


def k0k(scratch: str) -> None:
    """The check and controls programs end to end on a synthetic pair of files."""
    import r1214_check
    import r1214_controls

    rows_t = [(H, H, 0), (Fr(8, 5), H, 0), (Fr(43, 10), Fr(43, 10), H)]
    rows_b = [(H, H, 1, 0), (Fr(8, 5), H, 1, 0), (Fr(43, 10), Fr(43, 10), Fr(3, 5), Fr(4, 5))]
    cpath, ypath = os.path.join(scratch, "synthetic.cert"), os.path.join(scratch, "synthetic.yaml")
    old = os.path.join(scratch, "synthetic-older.cert")
    for path, text in ((cpath, cert_text(3, 5, rows_t)), (ypath, yaml_text(3, 5, rows_b)), (old, cert_text(3, 6, rows_t, comments=()))):
        with open(path, "w", encoding="ascii", newline="") as fh:
            fh.write(text)
    d12, d24 = "5.000000000000", "5.000000000000000000000000"
    sink = io.StringIO()
    with contextlib.redirect_stdout(sink):
        rc_check = r1214_check.main(["x", cpath, ypath, "3", os.path.join(scratch, "synthetic-check.json"), d24, d12])
        rc_controls = r1214_controls.main(["x", cpath, ypath, "3", os.path.join(scratch, "synthetic-controls.json"), d12, d24, old])
    with open(os.path.join(scratch, "synthetic-check.json"), encoding="ascii") as fh:
        chk = json.load(fh)
    with open(os.path.join(scratch, "synthetic-controls.json"), encoding="ascii") as fh:
        ctl = json.load(fh)
    fc = chk["forms_compared"]
    ok = rc_check == 0 and chk["verdict"] == "VALID" and fc["same_packing_exactly"] and fc["same_order"]
    ok = ok and fc["rows_with_equal_centre_and_basis_equal_to_tangent_direction"] == 3
    ok = ok and all(v["issue_decimal_is_the_ceiling"] for f in chk["forms"].values() for v in f["side_facts"].values())
    record("K0k", "check program on synthetic files: VALID, both forms the same packing, both decimals the ceiling", ok, f"rc={rc_check}")
    ok = rc_controls == 0 and ctl["unexpected"] == 0 and ctl["as_expected"] >= 40
    record("K0k", "controls program on synthetic files: nothing unexpected", ok, f"rc={rc_controls} records={ctl['records']} as_expected={ctl['as_expected']} probes={ctl['probes']} unexpected={ctl['unexpected']}")
    refused = [r for r in ctl["controls"] if r.get("kind") == "must-refuse"]
    ok = len(refused) >= 20 and all(r["observed"]["verdict"] == "REFUSED" for r in refused if "observed" in r)
    record("K0k", "every must-refuse control on the synthetic files was refused", ok, f"must-refuse={len(refused)}")
    ids = {r["id"] for r in ctl["controls"]}
    want = {"K1", "K1b", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "K10"}
    record("K0k", "every control K1 to K10 produced a record", want <= ids, str(sorted(want - ids)))
    k9 = [r for r in ctl["controls"] if r["id"] == "K9"]
    record("K0k", "K9 restated the turned square twice and both were accepted", len(k9) == 2 and all(r["as_expected"] is True for r in k9), str(len(k9)))
    k10 = {r["what"]: r for r in ctl["controls"] if r["id"] == "K10"}
    diff = k10.get("T-370's side less the side of the certificate", {}).get("observed", {})
    ok = diff.get("exact") == "1" and diff.get("truncated", "").startswith("1.000000000000e+0")
    record("K0k", "K10 subtracts the two sides exactly (6 - 5 on the synthetic files)", ok, str(diff.get("exact")))


def main(argv: list[str]) -> int:
    scratch = argv[2]
    k0h(scratch)
    k0i()
    k0j()
    k0k(scratch)
    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"lane": "r1214", "tests": len(RESULTS), "passed": passed, "results": RESULTS}
    with open(argv[1], "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    for r in RESULTS:
        if not r["ok"]:
            print("FAIL", r["id"], r["name"], r["detail"])
    print(f"SELFTEST {passed}/{len(RESULTS)}")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
