"""Exact replay of Ender Bailey's packing of 72 squares (issue 1467), on this repository's routes.

Written by lane-t-1227 of the 27 December 2026 intake pass (bead think-307l). It reads the
two retained files of the packet as data and runs nothing of the source.

`devtools.upper_bound_reports` has no adapter for the source's certificate format,
``square-packing-certificate/1`` (``format``, ``n``, ``side`` and ``squares`` of ``{x, y,
t}`` rational strings, centres in ``[0, S]^2`` and ``t = tan(theta/2)``), and its
``witness-corners`` adapter refuses the source's Witness/v2 copy, whose ``softschema``
names no schema file and whose witness has no ``claim`` block. Until one lands this
program does what ``upper_bound_reports certify`` and ``sharp-controls`` would do, through
the same maintained entry points:

1. **read.** ``source/n072/n072.cert.json`` is read with the standard ``json`` module; the
   object must hold exactly those four fields and may hold ``meta``, an object of strings
   that is the source's prose, read and not believed; ``n`` must be 72 and each square exactly
   ``x``, ``y`` and ``t``, each read by ``upper_bound_reports._literal``, the bounded reader
   every adapter uses, into the kernel's exact centre/half-angle certificate
   (``upper_bound_reports._certificate``). ``upper_bound_reports.admit`` holds its exact
   side to the issue's printed ``8.999562863581``;
2. **jobs.** ``evand_arrangement_reports.run_case``, with GMP rationals, for each of its
   three jobs (the certificate, a duplicated square and a square moved outside), on its
   two exact routes: ``sqpack.witness.exact_verify`` on the certificate's exact
   centre-basis witness, and ``devtools.check_rational_witness_independent`` on its
   corners;
3. **sharp controls.** ``upper_bound_sharp_controls.control_rows``, the maintained six
   controls at exact contact and 1e-30 past it, on both routes, written in that module's
   receipt format so that ``upper_bound_reports PACKET sharp-controls --check`` can hold it
   once the packet's certificate has an adapter;
4. **the source's witness.** ``devtools.check_rational_witness_independent.check`` on
   ``source/n072/n072_witness.yaml`` as retained, and an exact comparison of its corners
   with the certificate's (``evand_exact_certificates.corner_squares``), square by square
   as sets of four points;
5. **clean room.** ``r1318_exact.py`` of the #1318 review packet, a verifier written with
   the standard library alone and pinned by its SHA-256 here, run under ``python -I`` on
   the certificate written in that program's ``pin`` form (``n H D``, then ``x y t`` as
   integers over the common denominator ``D``), which this program writes beside the
   receipt and digests.

It writes ``receipts/exact-replay.json``, ``receipts/sharp-controls.json`` and
``receipts/n072.pin``. From ``packing/``, with the project interpreter::

    .venv/bin/python3 -I resources/web/bailey-1467-n72-upper-2026-12-26/replay/r1467_replay.py
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
import time
from fractions import Fraction
from math import lcm
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
PACKET = HERE.parent
PACKING = PACKET.parents[2]
sys.path.insert(0, str(PACKING))

from devtools import check_rational_witness_independent as independent  # noqa: E402
from devtools import evand_arrangement_reports as kernel  # noqa: E402
from devtools import evand_exact_certificates as legacy  # noqa: E402
from devtools import upper_bound_reports as reports  # noqa: E402
from devtools import upper_bound_sharp_controls as sharp  # noqa: E402

N = 72
OFFERED = "8.999562863581"
STANDING = Fraction(9)
CERTIFICATE = PACKET / "source" / "n072" / "n072.cert.json"
WITNESS = PACKET / "source" / "n072" / "n072_witness.yaml"
CLEAN_ROOM = PACKING / "resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py"
RECEIPTS = PACKET / "receipts"
PROFILE = {
    "witness_prefix": "W-bailey-1467-n",
    "claim_limitations": (
        "Complete issue-1467 rational centre/half-angle certificate n072/n072.cert.json at "
        "ender-bailey/square-packing-results@50b18cdae2e1aac9221c0ec362d213eafeb172c5, "
        "converted exactly. Certifies this feasible upper-bound construction, not novelty, "
        "KKT, local minimality or global optimality."
    ),
}
FIELDS = {"format", "n", "side", "squares"}
SOURCE_FORMAT = "square-packing-certificate/1"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_certificate(raw: bytes) -> legacy.Certificate:
    """The source's JSON, read exactly; see the module docstring, step 1."""
    value = json.loads(raw.decode("utf-8"))
    if (
        type(value) is not dict
        or not FIELDS <= set(value) <= FIELDS | {"meta"}
        or value["format"] != SOURCE_FORMAT
    ):
        raise reports.ReportError("not a square-packing-certificate/1 object")
    meta = value.get("meta", {})
    if type(meta) is not dict or not all(type(item) is str for item in meta.values()):
        raise reports.ReportError("meta is not an object of strings")
    squares = reports._squares(value, N)  # noqa: SLF001
    rows = []
    for index, square in enumerate(squares, start=1):
        if type(square) is not dict or set(square) != {"x", "y", "t"}:
            raise reports.ReportError(f"square {index}: exactly x, y and t")
        where = f"n={N} square {index}"
        rows.append(tuple(reports._literal(square[key], where) for key in ("x", "y", "t")))  # noqa: SLF001
    side = reports._literal(value["side"], f"n={N} side")  # noqa: SLF001
    return reports._certificate(N, side, rows)  # noqa: SLF001


def jobs(certificate: legacy.Certificate) -> list[dict[str, Any]]:
    rows = []
    for control in kernel.JOBS:
        case = kernel.run_case(certificate, control, rational_backend="gmp", **PROFILE)
        rows.append(
            {
                "control": control,
                "exact_verify": {
                    key: case["exact_verify"][key]
                    for key in (
                        "verification_passed",
                        "pairs_tested",
                        "minimum_containment_clearance",
                        "minimum_best_pair_gap",
                        "failures",
                    )
                },
                "independent": {
                    key: case["independent"][key]
                    for key in (
                        "verification_passed",
                        "pairs_tested",
                        "minimum_containment_clearance",
                        "minimum_best_pair_gap",
                        "failures",
                    )
                    if key in case["independent"]
                },
                "cpu_seconds": case["cpu_seconds"],
                "as_expected": (
                    case["exact_verify"]["verification_passed"]
                    is case["independent"]["verification_passed"]
                    is (control == "positive")
                ),
            }
        )
    return rows


def witness_comparison(certificate: legacy.Certificate) -> dict[str, Any]:
    document = reports.load_yaml(WITNESS.read_text(encoding="utf-8"))
    witness = document["witness"]
    stated = witness["squares"]
    ours = legacy.corner_squares(certificate)
    equal = len(stated) == len(ours) and all(
        {(Fraction(x), Fraction(y)) for x, y in square["corners"]} == set(mine)
        for square, mine in zip(stated, ours, strict=True)
    )
    in_order = all(
        [(Fraction(x), Fraction(y)) for x, y in square["corners"]] == list(mine)
        for square, mine in zip(stated, ours, strict=True)
    )
    return {
        "witness": WITNESS.relative_to(PACKING.parent).as_posix(),
        "witness_sha256": sha256(WITNESS),
        "witness_ids": [stated[0]["id"], stated[-1]["id"]],
        "same_side": Fraction(witness["side"]) == certificate.side,
        "same_squares_as_point_sets": equal,
        "same_corner_order": in_order,
        "independent_on_witness_as_retained": independent.check(WITNESS, rational_backend="gmp"),
    }


def pin_text(certificate: legacy.Certificate) -> str:
    values = [certificate.side] + [v for p in certificate.poses for v in (p.x, p.y, p.t)]
    d = lcm(*(value.denominator for value in values))
    lines = [f"{N} {certificate.side * d} {d}"]
    lines += [f"{p.x * d} {p.y * d} {p.t * d}" for p in certificate.poses]
    return "\n".join(lines) + "\n"


def clean_room(certificate: legacy.Certificate) -> dict[str, Any]:
    pin = RECEIPTS / "n072.pin"
    pin.write_text(pin_text(certificate), encoding="ascii")
    started = time.monotonic()
    done = subprocess.run(  # noqa: S603
        [sys.executable, "-I", str(CLEAN_ROOM), "--pin", str(pin)],
        capture_output=True,
        text=True,
        check=False,
    )
    verdict = json.loads(done.stdout)
    return {
        "program": CLEAN_ROOM.relative_to(PACKING.parent).as_posix(),
        "program_sha256": sha256(CLEAN_ROOM),
        "pin": pin.relative_to(PACKING.parent).as_posix(),
        "pin_sha256": sha256(pin),
        "exit_code": done.returncode,
        "wall_seconds": round(time.monotonic() - started, 2),
        "verdict": verdict,
    }


def main() -> int:
    RECEIPTS.mkdir(exist_ok=True)
    certificate = read_certificate(CERTIFICATE.read_bytes())
    reports.admit(certificate, OFFERED)
    job_rows = jobs(certificate)
    controls = sharp.control_rows(certificate, PROFILE, rational_backend="gmp")
    sharp_receipt = {
        "format": sharp.FORMAT,
        "packet": PACKET.name,
        "n": N,
        "certificate": CERTIFICATE.relative_to(PACKING.parent).as_posix(),
        "side": legacy.literal(certificate.side),
        "epsilon": legacy.literal(sharp.EPSILON),
        "routes": list(sharp.ROUTES),
        "controls": controls,
        "all_as_expected": all(row["as_expected"] for row in controls),
    }
    comparison = witness_comparison(certificate)
    room = clean_room(certificate)
    positive = job_rows[0]
    agree = (
        positive["exact_verify"]["minimum_containment_clearance"]
        == positive["independent"]["minimum_containment_clearance"]
        and positive["exact_verify"]["minimum_best_pair_gap"]
        == positive["independent"]["minimum_best_pair_gap"]
    )
    tilted = sum(pose.t != 0 for pose in certificate.poses)
    receipt = {
        "format": "bailey-1467-exact-replay-v1",
        "program": Path(__file__).resolve().relative_to(PACKING.parent).as_posix(),
        "python": platform.python_version(),
        "certificate": CERTIFICATE.relative_to(PACKING.parent).as_posix(),
        "certificate_sha256": sha256(CERTIFICATE),
        "n": N,
        "side": legacy.literal(certificate.side),
        "offered": OFFERED,
        "admitted": True,
        "standing_side": str(STANDING),
        "margin_below_standing": legacy.literal(STANDING - certificate.side),
        "tilted_squares": tilted,
        "jobs": job_rows,
        "routes_agree_on_wall_and_gap": agree,
        "source_witness": comparison,
        "clean_room": room,
        "sharp_controls_all_as_expected": sharp_receipt["all_as_expected"],
    }
    receipt["all_as_expected"] = bool(
        all(row["as_expected"] for row in job_rows)
        and agree
        and comparison["same_side"]
        and comparison["same_squares_as_point_sets"]
        and comparison["independent_on_witness_as_retained"]["verification_passed"]
        and room["exit_code"] == 0
        and room["verdict"]["valid"]
        and Fraction(room["verdict"]["side"]) == certificate.side
        and sharp_receipt["all_as_expected"]
    )
    (RECEIPTS / "sharp-controls.json").write_text(
        json.dumps(sharp_receipt, indent=1) + "\n", encoding="utf-8"
    )
    (RECEIPTS / "exact-replay.json").write_text(
        json.dumps(receipt, indent=1, default=str) + "\n", encoding="utf-8"
    )
    sys.stdout.write(f"all_as_expected={receipt['all_as_expected']}\n")
    return 0 if receipt["all_as_expected"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
