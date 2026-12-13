"""Lane r1218: controls K1 to K10 of ``controls-plan.json`` on the subject.

usage: r1218_controls.py TANGENT_CERT CENTRE_BASIS_YAML EXPECTED_N OUT_JSON D12 D24
       REGISTER_CASE_MD REGISTER_WITNESS_YAML CONTRACTION_OWN_JSON CONTRACTION_BASE_JSON

K1 to K9 are the methods of ``r1214_controls.Run`` and K7 and K8 its functions
``k7`` and ``k8``, all reused byte for byte, with the readers of ``r1214_forms``.
K10 is new: the arithmetic of this issue's figures against T-285 as ``main``
holds it (``packing/frontier/n-199.md`` and ``packing/witnesses/known-best/n-199.yaml``)
and against T-285's two first-contact receipts in its import packet.

K10 decides nothing about the bound. A figure that is reproduced is recorded with
``as_expected`` true, one that differs with ``as_expected`` null and the
difference stated, as K10 of lane r1214 did; the two readings of T-285's side,
and each receipt's side against it, must agree, and a disagreement is recorded
as unexpected.

Standard library only; run with ``-I``. Written before the checker ran on the
subject and before any program, README, note or replay log of the source was
read.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_exact as ex  # noqa: E402
import r1214_controls as rc  # noqa: E402
import r1214_forms as fm  # noqa: E402

# The figures this issue prints, and two that reached the lane through the triage.
ISSUE = {
    "register_ceiling_12": "14.614689853284",
    "decrease_issue": "0.00147998",
    "decrease_readme": "1.479977652137E-3",
    "decrease_triage": "1.47997765213696E-3",
    "kaggle_figure": "14.613209875634229",
    "kaggle_difference": "2.79E-12",
}

_EXACT = re.compile(r"    exact_form: ([0-9]+(?:/[0-9]+)?)")
_SIDE = re.compile(r"  side: '?([0-9]+(?:/[0-9]+)?)'?")
_TOP_KEY = re.compile(r"  [A-Za-z_]+:.*")


def register_side_from_case(text: str) -> Fr:
    """The ``exact_form`` of ``verified_upper_bound`` in a case record's frontmatter."""
    lines = text.split("\n")
    starts = [k for k, line in enumerate(lines) if line == "  verified_upper_bound:"]
    if len(starts) != 1:
        raise ex.ReaderError(f"{len(starts)} verified_upper_bound blocks, not one")
    found = []
    for line in lines[starts[0] + 1 :]:
        if _TOP_KEY.fullmatch(line) or not line.startswith("  "):
            break
        m = _EXACT.fullmatch(line)
        if m:
            found.append(m.group(1))
    if len(found) != 1:
        raise ex.ReaderError(f"{len(found)} exact_form lines in verified_upper_bound, not one")
    return ex.scalar(found[0])


def register_side_from_witness(text: str) -> Fr:
    """The one ``side`` line of a witness file's header, before ``squares``."""
    head = text.split("\n  squares:\n", 1)[0].split("\n")
    found = [m.group(1) for line in head if (m := _SIDE.fullmatch(line))]
    if len(found) != 1 or sum(1 for line in head if line.startswith("  side:")) != 1:
        raise ex.ReaderError("not exactly one side line in the witness header")
    return ex.scalar(found[0])


def issue_decimal_places(text: str) -> int:
    return len(text.split(".")[1])


def half_up(x: Fr, places: int) -> str:
    """``x`` rounded half up at ``places`` decimals, exactly (x >= 0)."""
    return ex.dec_floor(x + Fr(1, 2 * 10**places), places)


def k10(side: Fr, case_path: str, witness_path: str, own_path: str, base_path: str) -> list[dict]:
    out: list[dict] = []

    def rec(what: str, expected: str, observed: dict, ok: bool | None, kind: str = "arithmetic") -> None:
        out.append({"id": "K10", "kind": kind, "what": what, "expected": expected, "observed": observed, "as_expected": ok})

    with open(case_path, encoding="utf-8") as fh:
        r_case = register_side_from_case(fh.read())
    with open(witness_path, encoding="ascii") as fh:
        r_wit = register_side_from_witness(fh.read())
    rec(
        "T-285's exact side as main holds it: the case record's verified exact_form against the house witness's side",
        "equal",
        {"case_record": ex.frac_str(r_case), "witness": ex.frac_str(r_wit), "equal": r_case == r_wit},
        r_case == r_wit,
        "must-accept",
    )
    r = r_case
    c12 = ex.dec_ceil(r, 12)
    rec("T-285's side rounded up at 12 places", ISSUE["register_ceiling_12"], {"ceiling_12": c12, "floor_16": ex.dec_floor(r, 16)}, True if c12 == ISSUE["register_ceiling_12"] else None)

    gap = r - side
    places = issue_decimal_places(ISSUE["decrease_issue"])
    obs = {"exact": ex.frac_str(gap), "truncated": ex.dec_floor(gap, places), "rounded": half_up(gap, places), "sci_15": ex.sci(gap, 15), "positive": gap > 0}
    rec("T-285's side less the side of the certificate, at the issue's 8 places", ISSUE["decrease_issue"], obs, True if ISSUE["decrease_issue"] in (obs["truncated"], obs["rounded"]) and gap > 0 else None)
    for key, who in (("decrease_readme", "the README, as the triage quotes it"), ("decrease_triage", "the triage")):
        want = rc.issue_sci(ISSUE[key])
        sig = len(ISSUE[key].split("E")[0].replace(".", ""))
        obs = {"truncated": ex.sci(gap, sig), "rounded": fm.sci_round(gap, sig)}
        rec(f"the same difference against {who}", want, obs, True if want in obs.values() else None)

    with open(own_path, encoding="ascii") as fh:
        own = json.load(fh)
    lam = ex.scalar(own["lambda_star"])
    own_side = ex.scalar(own["side"])
    contracted = ex.scalar(own["contracted_side"])
    margin = ex.scalar(own["margin"])
    ok = own["n"] == 199 and own_side == r and contracted == lam * own_side and own["routes_accept"] is True
    rec(
        "T-285's first-contact receipt at 199: its side is T-285's, and its contracted side is lambda* times it",
        "agree",
        {"n": own["n"], "side_equals_register": own_side == r, "lambda_star": ex.frac_str(lam), "contracted_equals_lambda_times_side": contracted == lam * own_side, "margin": ex.frac_str(margin), "routes_accept": own["routes_accept"]},
        ok,
        "must-accept",
    )
    gain = contracted - side
    rec(
        "T-285 at first contact less the side of the certificate, and the gain over its margin",
        "the gain positive; over a margin of 0 no ratio",
        {"gain_exact_sci": ex.sci(gain, 15), "gain_positive": gain > 0, "margin": ex.frac_str(margin), "gain_over_margin": None if margin == 0 else ex.sci(gain / margin, 6)},
        True if gain > 0 else None,
    )

    with open(base_path, encoding="ascii") as fh:
        base = json.load(fh)
    b_side = ex.scalar(base["side"])
    b_contracted = ex.scalar(base["contracted_side"])
    b_lam = ex.scalar(base["lambda_star"])
    b_margin = ex.scalar(base["margin"])
    ok = base["n"] == 172 and b_side == r - 1 and b_contracted == b_lam * b_side and base["routes_accept"] is True
    rec(
        "T-285's first-contact receipt through its L step: the base at 172 has side R - 1, and its contracted side is lambda* times it",
        "agree",
        {"n": base["n"], "side_equals_register_less_one": b_side == r - 1, "one_minus_lambda_star_sci": ex.sci(1 - b_lam, 7), "contracted_equals_lambda_times_side": b_contracted == b_lam * b_side, "margin_sci": ex.sci(b_margin, 7), "routes_accept": base["routes_accept"]},
        ok,
        "must-accept",
    )
    through = b_contracted + 1
    gain = through - side
    rec(
        "T-285's base at first contact with its L written on it (contracted base side plus one) less the side of the certificate, and the gain over that margin",
        "the gain positive and beyond the margin",
        {"gain_exact_sci": ex.sci(gain, 15), "gain_positive": gain > 0, "margin_sci": ex.sci(b_margin, 7), "gain_over_margin": None if b_margin == 0 else ex.sci(gain / b_margin, 6), "through_equals_register_less_the_margin": through == r - b_margin},
        True if gain > b_margin > 0 else None,
    )

    k = Fr(ISSUE["kaggle_figure"])
    want = rc.issue_sci(ISSUE["kaggle_difference"])
    sig = len(ISSUE["kaggle_difference"].split("E")[0].replace(".", ""))
    diff = k - side
    obs = {"exact_sci": ex.sci(diff, 12), "truncated": ex.sci(diff, sig), "rounded": fm.sci_round(diff, sig), "positive": diff > 0}
    rec("the issue's Kaggle figure, as printed (its digits stop there), less the side of the certificate", want, obs, True if want in (obs["truncated"], obs["rounded"]) else None)
    return out


def main(argv: list[str]) -> int:
    cert_path, yaml_path, n_text, out_path, d12, d24, case_path, witness_path, own_path, base_path = argv[1:11]
    n = int(n_text)
    t0 = time.process_time()
    forms = {fm.TANGENT: fm.read_tangent_cert(cert_path), fm.BASIS: fm.read_centre_basis_yaml(yaml_path)}
    records: list[dict] = []
    for name, form in forms.items():
        run = rc.Run(form, n)
        print(f"[{name}] base {run.base['verdict']}", flush=True)
        run.k1()
        run.k1b()
        run.k2(d12)
        run.k3()
        run.k4()
        run.k5()
        run.k6()
        run.k9()
        records.extend(run.records)
        records.append(rc.k8(form.packing.side, d12, name))
        records.append(rc.k8(form.packing.side, d24, name))
    records.extend(rc.k7(forms[fm.TANGENT].packing, forms[fm.BASIS].packing))
    records.extend(k10(forms[fm.TANGENT].packing.side, case_path, witness_path, own_path, base_path))
    unexpected = [r for r in records if r["as_expected"] is False]
    probes = [r for r in records if r["as_expected"] is None]
    out = {
        "lane": "r1218",
        "expected_n": n,
        "records": len(records),
        "as_expected": sum(1 for r in records if r["as_expected"] is True),
        "probes": len(probes),
        "unexpected": len(unexpected),
        "cpu_seconds": round(time.process_time() - t0, 1),
        "controls": records,
    }
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(f"CONTROLS n={n} records={len(records)} as_expected={out['as_expected']} probes={len(probes)} unexpected={len(unexpected)} cpu={out['cpu_seconds']}s")
    return 0 if not unexpected else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
