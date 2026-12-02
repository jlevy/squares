"""Lane r1113: decide a certificate file and write the receipt.

    python -I -B r1113_check.py CERT N SIDE SHA256 OUT.json [--no-exhaustive]

N, SIDE (p/q) and SHA256 are what the claim states; ``-`` skips a comparison. The verdict
is the packing's alone; the comparisons are reported beside it.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections import Counter
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r1113_decide
import r1113_reader as reader


def cpu() -> float:
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


def main(argv: list[str]) -> int:
    path, n_text, side_text, sha_text, out = argv[1:6]
    exhaustive = "--no-exhaustive" not in argv[6:]
    started, cpu0 = time.time(), cpu()
    cert = reader.read_path(path)
    facts = r1113_decide.decide(cert.side, cert.squares, exhaustive)
    n = cert.n
    clear = facts["clearances"]
    walls = {}
    for w, name in enumerate(r1113_decide.WALLS):
        least = min(cl[w] for cl in clear)
        walls[name] = {
            "least_clearance": str(least),
            "least_clearance_display": reader.scientific(least),
            "squares_at_least": sum(1 for cl in clear if cl[w] == least),
            "first_square_at_least": next(k + 1 for k, cl in enumerate(clear) if cl[w] == least),
        }
    tilts = Counter(sq.t for sq in cert.squares)
    least = r1113_decide.least_positive(facts["margins"])
    positive = sorted(m for m in facts["margins"].values() if m > 0)
    decades = Counter()
    for m in positive:
        text = reader.scientific(m, 2)
        decades[int(text.split("e")[1])] += 1
    receipt = {
        "program": "r1113_check.py",
        "certificate": {"path": os.path.basename(path), "sha256": cert.sha256, "bytes": os.path.getsize(path)},
        "n": n,
        "side": str(cert.side),
        "side_display": reader.decimal(cert.side, 40),
        "noncanonical_scalars": cert.noncanonical,
        "claim": {
            "n_as_stated": None if n_text == "-" else n == int(n_text),
            "side_as_stated": None if side_text == "-" else cert.side == Fraction(side_text),
            "sha256_as_stated": None if sha_text == "-" else cert.sha256 == sha_text,
        },
        "tilts": [
            {"t": str(t), "t_display": reader.decimal(t, 15), "squares": count}
            for t, count in sorted(tilts.items(), key=lambda item: -item[1])
        ],
        "walls": walls,
        "wall_crossings": facts["crossings"],
        "wall_contacts": len(facts["wall_contacts"]),
        "pairs": n * (n - 1) // 2,
        "route_g": {
            "candidates_d2_at_most_2": facts["candidates"],
            "overlapping_by_A": facts["overlapping_a"],
            "overlapping_by_B": facts["overlapping_b"],
            "touching": len(facts["touching"]),
            "strictly_apart_candidates": len(positive),
            "least_positive_margin": None
            if least is None
            else {"pair": list(least[0]), "margin": str(least[1]), "display": reader.scientific(least[1])},
            "positive_margins_by_decade": {str(k): v for k, v in sorted(decades.items())},
        },
        "route_e": facts["route_e"],
        "problems": facts["problems"],
        "verdict": "ACCEPT" if facts["accepted"] else "REFUSE",
        "python": sys.version.split()[0],
        "cpu_seconds": round(cpu() - cpu0, 1),
        "wall_seconds": round(time.time() - started, 1),
    }
    with open(out, "w", encoding="ascii") as stream:
        json.dump(receipt, stream, indent=1)
        stream.write("\n")
    print(
        f"{receipt['verdict']} {n} squares, side {reader.decimal(cert.side, 30)}, "
        f"{facts['candidates']} candidates, {len(facts['touching'])} touching, "
        f"{len(facts['overlapping_a'])} overlapping, {len(facts['crossings'])} wall crossings, "
        f"{len(facts['problems'])} problems"
    )
    return 0 if facts["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
