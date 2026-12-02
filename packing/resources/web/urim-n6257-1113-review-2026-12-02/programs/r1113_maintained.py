"""Lane r1113, after the findings' freeze: the certificate through this repository's tools.

    python r1113_maintained.py CERT DESCRIBE.json OUT.json     (from packing/, project venv)

Unlike the lane's other programs this one imports the repository: it hands the parameters
r1113_describe.py read from the certificate to ``devtools.filled_end_checker``, the
maintained checker of the filled-end lemma, and asks three things of it:

- ``decide``: does the lemma decide the row (n, S, K, bV, tV, yV, bH, tH, yH), and do its
  parameter controls refuse;
- ``write_out``: is the packing the lemma writes for that row the certificate, square for
  square;
- ``replay_row``: do both maintained exact routes of ``devtools.couzo_678_replay`` pass
  that written-out packing and refuse its six controls.
"""

from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_reader as reader
from devtools import filled_end_checker as fe


def main(argv: list[str]) -> int:
    cert = reader.read_path(argv[1])
    with open(argv[2], encoding="ascii") as stream:
        p = json.load(stream)["parameters_as_a_filled_end_row"]
    row = fe.FilledEnd(
        n=int(p["n"]),
        side=Fraction(p["side_exact"]),
        k=int(p["K"]),
        width_v=int(p["bV"]),
        tilt_v=Fraction(p["tV"]),
        lift_v=Fraction(p["yV"]),
        width_h=int(p["bH"]),
        tilt_h=Fraction(p["tH"]),
        lift_h=Fraction(p["yH"]),
    )
    found = fe.decide(row)
    controls = fe.controls(row)
    written = fe.write_out(row)
    theirs = [(Fraction(q.x), Fraction(q.y), Fraction(q.t)) for q in written.poses]
    mine = [(s.x, s.y, s.t) for s in cert.squares]
    replay = fe.replay_row(row)
    receipt = {
        "program": "r1113_maintained.py",
        "certificate_sha256": cert.sha256,
        "row": p,
        "lemma_decision": found,
        "lemma_controls": controls,
        "lemma_controls_refused": sum(1 for c in controls if c["refused"]),
        "written_out": {
            "squares": len(theirs),
            "side_equals_the_certificate's": Fraction(written.side) == cert.side,
            "same_squares_in_the_same_order": theirs == mine,
            "same_squares_in_any_order": sorted(theirs) == sorted(mine),
        },
        "replay": replay,
    }
    with open(argv[3], "w", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=1, default=str)
        stream.write("\n")
    print(json.dumps({"lemma": found["verdict"], "capacity": found["capacity"], "surplus": found["surplus"], "controls_refused": f"{receipt['lemma_controls_refused']} of {len(controls)}", "written_out": receipt["written_out"], "routes_verified": replay["verified"], "cpu": replay["cpu_seconds"]}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
