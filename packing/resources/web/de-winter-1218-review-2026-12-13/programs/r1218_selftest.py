"""Lane r1218: self-tests of the new K10 driver (K0l).

usage: r1218_selftest.py OUT_JSON SCRATCH_DIR

Nothing here reads the subject or a file of the repository: every input is
synthetic. The deciders and the readers are tested by ``r1198_selftest.py`` and
``r1214_selftest.py``, run separately from this packet's byte-identical copies;
this file borrows the synthetic file writers of the second. Standard library
only; run with ``-I``.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_selftest as st14  # noqa: E402
import r1218_controls as rc18  # noqa: E402

RESULTS: list[dict] = []
H = Fr(1, 2)


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append({"id": "K0l", "name": name, "ok": bool(ok), "detail": detail})


CASE = """---
title: synthetic
packing:
  n: 3
  reported_upper_bound:
    value: '7'
    exact_form: 7
    evidence:
    - E-synthetic
  verified_upper_bound:
    value: '6'
    exact_form: {exact}
    evidence:
    - E-synthetic
  reported_lower_bound:
    value: '1'
    exact_form: 1
---
"""

WITNESS = """softschema:
  contract: packing.squares:Witness/v2
witness:
  id: W-synthetic
  n: 3
  side: {side}
  square_size: '1'
  squares:
  - id: 1
"""


def refuses(fn, text: str) -> tuple[bool, str]:  # noqa: ANN001
    try:
        fn(text)
    except ex.ReaderError as exc:
        return True, str(exc)
    return False, "accepted"


def readers() -> None:
    v = rc18.register_side_from_case(CASE.format(exact="6"))
    record("case record: the verified exact_form is read, not the reported one above it", v == 6, str(v))
    v = rc18.register_side_from_case(CASE.format(exact="23/4"))
    record("case record: a rational exact_form p/q is read exactly", v == Fr(23, 4), str(v))
    two = CASE.format(exact="6") + "  verified_upper_bound:\n    exact_form: 6\n"
    for name, text in (
        ("a second verified_upper_bound block", two),
        ("an exact_form that is not a rational (a surd)", CASE.format(exact="1+sqrt(2)")),
        ("no exact_form in the block", CASE.replace("    exact_form: {exact}\n", "").format()),
        ("no verified_upper_bound block", CASE.replace("verified_upper_bound", "other_bound").format(exact="6")),
    ):
        ok, why = refuses(rc18.register_side_from_case, text)
        record(f"case record refused: {name}", ok, why)
    for text, want in ((WITNESS.format(side="13/2"), Fr(13, 2)), (WITNESS.format(side="'13/2'"), Fr(13, 2)), (WITNESS.format(side="6"), Fr(6))):
        v = rc18.register_side_from_witness(text)
        record(f"witness: the side {text.split('side: ')[1].split(chr(10))[0]} is read exactly", v == want, str(v))
    for name, text in (
        ("two side lines", WITNESS.format(side="6").replace("  square_size", "  side: 7\n  square_size")),
        ("no side line", WITNESS.format(side="6").replace("  side: 6\n", "")),
        ("a side that is not a rational", WITNESS.format(side="six")),
    ):
        ok, why = refuses(rc18.register_side_from_witness, text)
        record(f"witness refused: {name}", ok, why)
    record("half_up rounds 0.001479977652 to 0.00147998 at 8 places", rc18.half_up(Fr("0.001479977652"), 8) == "0.00147998", rc18.half_up(Fr("0.001479977652"), 8))
    record("half_up rounds 0.0014799749 to 0.00147997 at 8 places", rc18.half_up(Fr("0.0014799749"), 8) == "0.00147997", rc18.half_up(Fr("0.0014799749"), 8))


SYNTHETIC_ISSUE = {
    "register_ceiling_12": "6.000000000000",
    "decrease_issue": "1.00000000",
    "decrease_readme": "1.000000000000E+0",
    "decrease_triage": "1.00000000000000E+0",
    "kaggle_figure": "5.000000000003",
    "kaggle_difference": "3.00E-12",
}


def write(path: str, text: str) -> str:
    with open(path, "w", encoding="ascii", newline="") as fh:
        fh.write(text)
    return path


def end_to_end(scratch: str) -> None:
    rows_t = [(H, H, 0), (Fr(8, 5), H, 0), (Fr(43, 10), Fr(43, 10), H)]
    rows_b = [(H, H, 1, 0), (Fr(8, 5), H, 1, 0), (Fr(43, 10), Fr(43, 10), Fr(3, 5), Fr(4, 5))]
    cpath = write(os.path.join(scratch, "synthetic.cert"), st14.cert_text(3, 5, rows_t))
    ypath = write(os.path.join(scratch, "synthetic.yaml"), st14.yaml_text(3, 5, rows_b))
    case = write(os.path.join(scratch, "case.md"), CASE.format(exact="6"))
    case_other = write(os.path.join(scratch, "case-other.md"), CASE.format(exact="7"))
    wit = write(os.path.join(scratch, "witness.yaml"), WITNESS.format(side="6"))
    own = {"n": 199, "side": "6", "lambda_star": "1", "contracted_side": "6", "margin": "0", "routes_accept": True}
    base = {"n": 172, "side": "5", "lambda_star": "99/100", "contracted_side": "99/20", "margin": "1/20", "routes_accept": True}
    own_p = write(os.path.join(scratch, "own.json"), json.dumps(own))
    base_p = write(os.path.join(scratch, "base.json"), json.dumps(base))
    bad_base = dict(base, side="4")
    bad_base_p = write(os.path.join(scratch, "base-bad.json"), json.dumps(bad_base))
    d12, d24 = "5.000000000000", "5.000000000000000000000000"

    saved = dict(rc18.ISSUE)

    def run(name: str, issue: dict, case_path: str, base_path: str) -> tuple[int, dict]:
        rc18.ISSUE.clear()
        rc18.ISSUE.update(issue)
        out = os.path.join(scratch, f"controls-{name}.json")
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink):
            code = rc18.main(["x", cpath, ypath, "3", out, d12, d24, case_path, wit, own_p, base_path])
        with open(out, encoding="ascii") as fh:
            return code, json.load(fh)

    try:
        code, ctl = run("match", SYNTHETIC_ISSUE, case, base_p)
        ok = code == 0 and ctl["unexpected"] == 0 and ctl["as_expected"] >= 40
        record("controls program on synthetic files with matching figures: nothing unexpected", ok, f"rc={code} records={ctl['records']} as_expected={ctl['as_expected']} probes={ctl['probes']} unexpected={ctl['unexpected']}")
        ids = {r["id"] for r in ctl["controls"]}
        want = {"K1", "K1b", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "K10"}
        record("every control K1 to K10 produced a record", want <= ids, str(sorted(want - ids)))
        refused = [r for r in ctl["controls"] if r.get("kind") == "must-refuse"]
        ok = len(refused) >= 20 and all(r["observed"]["verdict"] == "REFUSED" for r in refused if "observed" in r)
        record("every must-refuse control on the synthetic files was refused", ok, f"must-refuse={len(refused)}")
        k10 = [r for r in ctl["controls"] if r["id"] == "K10"]
        record("K10: ten records, all reproduced or agreeing on the matching figures", len(k10) == 10 and all(r["as_expected"] is True for r in k10), str([r["as_expected"] for r in k10]))
        by = {r["what"]: r["observed"] for r in k10}
        d = by.get("T-285's side less the side of the certificate, at the issue's 8 places", {})
        record("K10 subtracts the two sides exactly (6 - 5)", d.get("exact") == "1" and d.get("truncated") == "1.00000000", str(d))
        t = by.get("T-285's base at first contact with its L written on it (contracted base side plus one) less the side of the certificate, and the gain over that margin", {})
        ok = t.get("gain_exact_sci", "").startswith("9.5") and t.get("gain_over_margin", "").startswith("1.90000e+1") and t.get("through_equals_register_less_the_margin") is True
        record("K10 through the L step: 99/20 + 1 - 5 = 19/20, 19 margins of 1/20, and R less the margin", ok, str(t))
        f = by.get("T-285 at first contact less the side of the certificate, and the gain over its margin", {})
        record("K10 at first contact: a margin of 0 gives no ratio", f.get("gain_over_margin") is None and f.get("gain_positive") is True, str(f))

        off = dict(SYNTHETIC_ISSUE, decrease_issue="1.00000001", kaggle_difference="4.00E-12")
        code, ctl = run("differ", off, case, base_p)
        k10 = [r for r in ctl["controls"] if r["id"] == "K10"]
        probes = [r for r in k10 if r["as_expected"] is None]
        ok = code == 0 and ctl["unexpected"] == 0 and len(probes) == 2
        record("K10 reports two figures written not to match as differences, not as failures", ok, f"probes={len(probes)} unexpected={ctl['unexpected']}")

        code, ctl = run("other-case", SYNTHETIC_ISSUE, case_other, base_p)
        bad = [r for r in ctl["controls"] if r["as_expected"] is False]
        ok = code == 1 and len(bad) >= 1 and bad[0]["id"] == "K10" and "must-accept" == bad[0]["kind"]
        record("K10: a case record that disagrees with the witness is unexpected, and the program exits 1", ok, f"rc={code} unexpected={ctl['unexpected']}")

        code, ctl = run("bad-base", SYNTHETIC_ISSUE, case, bad_base_p)
        bad = [r for r in ctl["controls"] if r["as_expected"] is False]
        ok = code == 1 and any("through its L step" in r["what"] for r in bad)
        record("K10: a base receipt whose side is not R - 1 is unexpected", ok, f"rc={code} unexpected={ctl['unexpected']}")
    finally:
        rc18.ISSUE.clear()
        rc18.ISSUE.update(saved)
    record("the module's own figures are restored after the synthetic runs", rc18.ISSUE == saved, "")


def main(argv: list[str]) -> int:
    scratch = argv[2]
    os.makedirs(scratch, exist_ok=True)
    readers()
    end_to_end(scratch)
    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"lane": "r1218", "tests": len(RESULTS), "passed": passed, "results": RESULTS}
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
