"""Decide a certificate file against a stated count and digest (lane r264).

    python -I -B r264_check.py CERT COUNT SHA256|- OUT.json

Prints one line, ACCEPT or REFUSE, and writes the receipt. The claim checked is
``s(COUNT) <= S`` with ``S`` the side the file's header states.
"""

from __future__ import annotations

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import r264_decide
import r264_reader


def check(path: str, count: int, digest: str | None, workers: int = 2) -> dict:
    """The receipt of one certificate file."""
    started = time.time()
    cpu = time.process_time()
    receipt: dict[str, object] = {
        "program": "r264_check.py",
        "python": sys.version.split()[0],
        "file": os.path.basename(path),
        "claimed_count": count,
        "stated_sha256": digest,
    }
    try:
        certificate = r264_reader.read_path(path)
    except r264_reader.ReadError as error:
        receipt.update(verdict="REFUSE", problems=[f"H1: the reader refuses the file: {error}"])
        return receipt
    side = certificate.side
    receipt["read"] = {
        "sha256": certificate.sha256,
        "length": certificate.length,
        "n": certificate.n,
        "comments": certificate.comments,
        "blank_lines": certificate.blank_lines,
        "carriage_returns": certificate.carriage_returns,
        "final_newline": certificate.final_newline,
        "scalar_forms": certificate.forms,
        "scalars_not_in_lowest_terms": certificate.not_lowest_terms,
        "negative_zeros": certificate.negative_zero,
        "longest_scalar_characters": certificate.longest_scalar,
    }
    receipt["side"] = {
        "fraction": r264_decide.show(side),
        "decimal_truncated": r264_decide.fixed(side, 60),
        "numerator_digits": len(str(side.numerator)),
        "denominator_digits": len(str(side.denominator)),
    }
    problems: list[str] = []
    if certificate.n != count:
        problems.append(f"H1: the file has {certificate.n} squares, the claim {count}")
    if digest is not None and certificate.sha256 != digest:
        problems.append("H2: the file's SHA-256 is not the stated one")
    decision = r264_decide.decide(side, certificate.rows, workers)
    problems.extend(decision.pop("problems"))
    decision.pop("verdict")
    receipt["verdict"] = "ACCEPT" if not problems else "REFUSE"
    receipt["problems"] = problems
    receipt.update(decision)
    receipt["cpu_seconds_parent"] = round(time.process_time() - cpu, 2)
    receipt["wall_seconds"] = round(time.time() - started, 2)
    return receipt


def brief(text: str) -> str:
    """A scientific-notation string cut to seven digits."""
    mantissa, _, exponent = text.partition("e")
    return mantissa[:8] + ("e" + exponent if exponent else "")


def main(argv: list[str]) -> int:
    path, count, digest, out = argv[1:5]
    receipt = check(path, int(count), None if digest == "-" else digest)
    with open(out, "w", encoding="ascii") as handle:
        json.dump(receipt, handle, indent=1)
        handle.write("\n")
    if "pairs" in receipt:
        pairs = receipt["pairs"]
        walls = receipt["walls"]
        least = pairs["least_margin"]
        print(
            f"{receipt['verdict']} {receipt['squares']} squares, side "
            f"{receipt['side']['decimal_truncated'][:36]}, {pairs['decided']} pairs, "
            f"{pairs['touching_count']} touching, {len(pairs['overlapping_by_a'])} overlapping "
            f"by A, {len(pairs['overlapping_by_b'])} by B, {len(walls['outside_by_a'])} wall "
            f"crossings by A, {len(walls['outside_by_b'])} by B, least margin "
            f"{brief(least['decimal']) if least else 'none'} {least['pair'] if least else ''}, "
            f"{len(receipt['problems'])} problems"
        )
    else:
        print(f"REFUSE {receipt['problems'][0]}")
    for problem in receipt["problems"]:
        print("  problem:", problem)
    return 0 if receipt["verdict"] == "ACCEPT" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
