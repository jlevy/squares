"""Lane r1214: decide the packing of issue 1214 from both of its data forms.

usage: r1214_check.py TANGENT_CERT CENTRE_BASIS_YAML EXPECTED_N OUT_JSON DECIMAL [DECIMAL ...]

Each form is decided on its own by methods A and B of ``r1198_exact`` (reused
byte for byte); then the two forms are compared as sets of exact squares, and
the exact side is compared with each decimal the issue states. Standard library
only; run with ``-I``.

Written before any program of the source's folder ``n210`` was read.
"""

from __future__ import annotations

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1198_check as chk  # noqa: E402
import r1198_exact as ex  # noqa: E402
import r1214_forms as fm  # noqa: E402


def main(argv: list[str]) -> int:
    cert_path, yaml_path, n_text, out_path = argv[1:5]
    decimals = argv[5:]
    n = int(n_text)
    t0 = time.process_time()
    out: dict = {"lane": "r1214", "expected_n": n, "files": [chk.digest(cert_path), chk.digest(yaml_path)], "forms": {}}
    forms = {}
    for name, reader, path in (
        (fm.TANGENT, fm.read_tangent_cert, cert_path),
        (fm.BASIS, fm.read_centre_basis_yaml, yaml_path),
    ):
        t1 = time.process_time()
        form = reader(path)
        forms[name] = form
        p = form.packing
        res = ex.decide(p, n)
        entry = ex.public(res)
        entry["side_facts"] = {d: chk.side_facts(p.side, d) for d in decimals}
        entry["shape_facts"] = chk.shape_facts(p)
        if name == fm.TANGENT:
            ts = [r[2] for r in form.rows]
            entry["tangent_facts"] = {
                "zero": sum(1 for t in ts if t == 0),
                "negative": sum(1 for t in ts if t < 0),
                "positive": sum(1 for t in ts if t > 0),
                "distinct_nonzero": len({t for t in ts if t != 0}),
            }
        else:
            defects = [r[2] * r[2] + r[3] * r[3] - 1 for r in form.rows]
            entry["basis_facts"] = {
                "unit_exactly": sum(1 for d in defects if d == 0),
                "not_unit": sum(1 for d in defects if d != 0),
                "distinct_bases": len({(r[2], r[3]) for r in form.rows}),
            }
        entry["cpu_seconds"] = round(time.process_time() - t1, 1)
        out["forms"][name] = entry
        print(
            f"{name}: {res['verdict']} n={res['n_squares']} pairs={res['pairs_total']} "
            f"A={res['method_a']} B={res['method_b']} walls={res['walls']['negative']}/"
            f"{res['walls']['zero']}/{res['walls']['positive']} least={res['least_positive_margin']}",
            flush=True,
        )
    out["forms_compared"] = ex.compare_forms(forms[fm.TANGENT].packing, forms[fm.BASIS].packing)
    # the basis of each YAML square against the direction its tangent gives
    same_dir = 0
    if len(forms[fm.TANGENT].rows) == len(forms[fm.BASIS].rows):
        for rt, rb in zip(forms[fm.TANGENT].rows, forms[fm.BASIS].rows, strict=True):
            if fm.tangent_direction(rt[2]) == (rb[2], rb[3]) and rt[:2] == rb[:2]:
                same_dir += 1
    out["forms_compared"]["rows_with_equal_centre_and_basis_equal_to_tangent_direction"] = same_dir
    verdicts = [out["forms"][k]["verdict"] for k in out["forms"]]
    out["verdict"] = "VALID" if all(v == "VALID" for v in verdicts) else "REFUSED"
    out["cpu_seconds"] = round(time.process_time() - t0, 1)
    with open(out_path, "w", encoding="ascii") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    ceil_ok = all(out["forms"][fm.TANGENT]["side_facts"][d]["issue_decimal_is_the_ceiling"] for d in decimals)
    print(
        f"CHECK n={n} verdict={out['verdict']} same_packing={out['forms_compared']['same_packing_exactly']} "
        f"ceilings_ok={ceil_ok} cpu={out['cpu_seconds']}s"
    )
    return 0 if out["verdict"] == "VALID" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
