"""Do the maintained receipts and this lane's own arithmetic agree? (after the findings' freeze)

    python -I -B r264_agree.py CERT T343.yaml.gz MAINTAINED_PAIR.json MAINTAINED_OWN.json AGAINST.json OUT.json

Reads the two receipts `devtools.contraction_margin` wrote (T-343 against the
certificate, and the certificate alone), this lane's `against-T343.json`, and the two
certificates through this lane's own readers, and compares exact rationals: the two
sides, T-343's contracted side, its margin, the gain, and the sign of the contracted
side less the new side. Decides nothing of its own; it imports only this lane's code.
"""

from __future__ import annotations

import gzip
import json
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_against
import r264_decide
import r264_reader


def main(argv: list[str]) -> int:
    cert_path, old_path, pair_path, own_path, against_path, out_path = argv[1:7]
    new_side = r264_reader.read_path(cert_path).side
    with open(old_path, "rb") as handle:
        old_side, _ = r264_against.read_corners(gzip.decompress(handle.read()))
    with open(pair_path, encoding="ascii") as handle:
        pair = json.load(handle)
    with open(own_path, encoding="ascii") as handle:
        own = json.load(handle)
    with open(against_path, encoding="ascii") as handle:
        mine = json.load(handle)["option_d"]
    contracted = F(pair["contracted_side"])
    beyond = contracted - new_side
    checks = {
        "T-343's side: maintained equals this lane's reading": F(pair["side"]) == old_side,
        "the certificate's side: maintained equals this lane's reading": F(pair["against"]["side"]) == new_side,
        "T-343's contracted side: maintained equals this lane's": contracted == F(mine["t343_contracted_side_fraction"]),
        "T-343's margin: maintained equals side less contracted side": F(pair["margin"]) == old_side - contracted,
        "the gain: maintained equals the difference of the sides": F(pair["against"]["gain"]) == old_side - new_side,
        "T-343's binding pair: both say 1 and 6": pair["binding_pair"] == mine["t343_binding_pair"] == [1, 6],
        "contracted side less new side: this lane's fraction equals the maintained difference": beyond
        == F(mine["t343_contracted_side_less_new_side_fraction"]),
        "within_margin: maintained says false, and the new side is below the contracted side": pair["against"]["within_margin"]
        is False
        and beyond > 0,
        "maintained routes accept T-343 and T-343 contracted": pair["routes_accept"] is True
        and all(route["passed"] and not route["failures"] for route in pair["certificate_routes"].values())
        and all(route["passed"] and not route["failures"] for route in pair["routes"].values()),
        "maintained routes accept the certificate": own["routes_accept"] is True
        and all(route["passed"] and not route["failures"] for route in own["certificate_routes"].values()),
        "the certificate's own margin: maintained says 0 with lambda* = 1, bound by 1 and 6": own["margin"] == "0"
        and own["lambda_star"] == "1"
        and own["binding_pair"] == [1, 6],
        "the maintained receipts read the published bytes": own["certificate"]["sha256"]
        == pair["against"]["certificate"]["sha256"]
        == "f235010f0811e10fd948b69db6605cda9b0506ff52b2524d7faef6fbceae67ac",
    }
    sci = r264_decide.sci
    receipt = {
        "program": "r264_agree.py",
        "python": sys.version.split()[0],
        "checks": checks,
        "all_agree": all(checks.values()),
        "exact": {
            "t343_side_less_new_side": sci(old_side - new_side, 16),
            "t343_margin": sci(old_side - contracted, 16),
            "gain_over_margin": sci((old_side - new_side) / (old_side - contracted), 16),
            "t343_contracted_side_less_new_side": sci(beyond, 16),
            "t343_contracted_side_less_new_side_fraction": r264_decide.show(beyond),
            "as_a_share_of_the_margin": sci(beyond / (old_side - contracted), 8),
            "as_a_share_of_the_side": sci(beyond / new_side, 8),
            "t343_contracted_side": r264_decide.fixed(contracted, 40),
            "new_side": r264_decide.fixed(new_side, 40),
            "first_decimal_place_at_which_they_differ": next(
                k for k in range(1, 60) if int(contracted * 10**k) != int(new_side * 10**k)
            ),
        },
        "maintained_cpu_seconds": {"pair": pair["cpu_seconds"], "own": own["cpu_seconds"]},
    }
    with open(out_path, "w", encoding="ascii") as handle:
        json.dump(receipt, handle, indent=1)
        handle.write("\n")
    for name, ok in checks.items():
        print("agree" if ok else "DIFFER", name)
    print(json.dumps({k: v for k, v in receipt["exact"].items() if "fraction" not in k}, indent=1))
    print("ALL_AGREE" if receipt["all_agree"] else "NOT ALL AGREE")
    return 0 if receipt["all_agree"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
