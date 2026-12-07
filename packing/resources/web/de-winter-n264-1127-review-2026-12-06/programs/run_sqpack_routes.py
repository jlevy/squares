"""Run both maintained `sqpack` exact routes and sharp controls on `n264.cert`.

Uses `devtools.evand_exact_certificates`, `devtools.evand_arrangement_reports`, and
`devtools.upper_bound_sharp_controls` with the GMP exact rational backend
(`rational_backend="gmp"`), recording:
  1. Both maintained routes (`exact_verify` and `independent`) on `n264.cert`.
  2. Sharp positive and negative controls through both maintained routes:
     - `side-lowered-past-wall-contact` (at contact and `1e-30` past)
     - `tightest-pair-closed-past-contact` (at contact and `1e-30` past)
     - `squares-moved-past-near-wall-contact` (at contact and `1e-30` past)
     - `square-enlarged-past-wall-contact` (square 2 enlarged `1e-30` past left wall)
     - `duplicate-square` (row 2 replaced by copy of row 1)
     - `negate-tilt-square-6` (most-tilted square sign flipped)
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from typing import Any

from devtools import evand_arrangement_reports as kernel
from devtools import evand_exact_certificates as legacy
from devtools import upper_bound_sharp_controls as sharp

PROFILE = {
    "witness_prefix": "W-review-1127-n",
    "claim_limitations": (
        "Stage 4 review replay of Joost de Winter's n=264 certificate (#1127 Part 2) "
        "through both maintained exact routes and sharp controls."
    ),
}


def run_control(
    name: str,
    verdicts: dict[str, dict[str, Any]],
    *,
    expect_pass: bool,
    expect_failures: list[str],
    started: float,
) -> dict[str, Any]:
    """Assemble one control row and verify both routes match expectations."""
    ok = True
    for route_v in verdicts.values():
        if bool(route_v["passed"]) != expect_pass:
            ok = False
        if sorted(route_v["failures"]) != sorted(expect_failures):
            ok = False
    return {
        "control": name,
        "expect_pass": expect_pass,
        "expect_failures": sorted(expect_failures),
        "verdicts": verdicts,
        "ok": ok,
        "wall_seconds": round(time.monotonic() - started, 3),
    }


def main(argv: list[str]) -> int:
    """Run both routes and sharp controls, writing a JSON receipt."""
    if len(argv) != 3:
        sys.stderr.write("usage: run_sqpack_routes.py <n264.cert> <out.json>\n")
        return 2

    cert_path = Path(argv[1])
    out_path = Path(argv[2])
    raw = cert_path.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()

    t0 = time.monotonic()
    cert = legacy.parse(raw.decode("ascii"), expected_n=264)
    base_verdicts = sharp.decide(cert, PROFILE, rational_backend="gmp")
    t_base = time.monotonic() - t0

    controls: list[dict[str, Any]] = []
    t_ctrl_start = time.monotonic()

    # 1-2. Side lowered to exact wall contact, and 1e-30 past contact.
    for past in (False, True):
        st = time.monotonic()
        mut = kernel.sharp_input(cert, sharp.SIDE_LOWERED, past=past)
        verdicts = sharp.decide(mut, PROFILE, rational_backend="gmp")
        controls.append(
            run_control(
                f"{sharp.SIDE_LOWERED}:{'past-contact' if past else 'at-contact'}",
                verdicts,
                expect_pass=not past,
                expect_failures=[sharp.CONTAINER] if past else [],
                started=st,
            )
        )

    # 3-4. Tightest pair closed to exact contact, and 1e-30 past contact.
    for past in (False, True):
        st = time.monotonic()
        mut = kernel.sharp_input(cert, sharp.TIGHTEST_PAIR, past=past)
        verdicts = sharp.decide(mut, PROFILE, rational_backend="gmp")
        controls.append(
            run_control(
                f"{sharp.TIGHTEST_PAIR}:{'past-contact' if past else 'at-contact'}",
                verdicts,
                expect_pass=not past,
                expect_failures=[sharp.OVERLAP] if past else [],
                started=st,
            )
        )

    # 5-6. All squares moved toward near wall (left/bottom) to contact, and 1e-30 past.
    for past in (False, True):
        st = time.monotonic()
        mut = sharp.near_wall(cert, past=past)
        verdicts = sharp.decide(mut, PROFILE, rational_backend="gmp")
        controls.append(
            run_control(
                f"{sharp.NEAR_WALL}:{'past-contact' if past else 'at-contact'}",
                verdicts,
                expect_pass=not past,
                expect_failures=[sharp.CONTAINER] if past else [],
                started=st,
            )
        )

    # 7. Enlarged square 2 past left wall (5e-59 + 1e-30): fails shape, container, overlap.
    st = time.monotonic()
    corners = legacy.corner_squares(cert)
    growth = Fraction(1, 2 * 10**58) + sharp.EPSILON
    enlarged = [*corners]
    enlarged[1] = sharp.enlarge(cert.poses[1], growth)
    expected_enlarged = sharp.predicted_failures(enlarged, 1, growth, cert.side)
    verdicts = sharp.decide_corners(cert, enlarged, PROFILE, rational_backend="gmp")
    controls.append(
        run_control(
            "square-2-enlarged-past-left-wall",
            verdicts,
            expect_pass=False,
            expect_failures=expected_enlarged,
            started=st,
        )
    )

    # 8. Duplicate square (gross control).
    st = time.monotonic()
    dup_poses = (cert.poses[0], cert.poses[0], *cert.poses[2:])
    dup_cert = replace(cert, poses=dup_poses)
    verdicts = sharp.decide(dup_cert, PROFILE, rational_backend="gmp")
    controls.append(
        run_control(
            sharp.DUPLICATE,
            verdicts,
            expect_pass=False,
            expect_failures=[sharp.OVERLAP],
            started=st,
        )
    )

    # 9. Negate tilt of square 6 (most-tilted square).
    st = time.monotonic()
    neg_poses = list(cert.poses)
    p6 = neg_poses[5]
    neg_poses[5] = replace(p6, t=-p6.t)
    neg_cert = replace(cert, poses=tuple(neg_poses))
    verdicts = sharp.decide(neg_cert, PROFILE, rational_backend="gmp")
    controls.append(
        run_control(
            "negate-tilt-square-6",
            verdicts,
            expect_pass=False,
            expect_failures=[sharp.OVERLAP],
            started=st,
        )
    )

    t_ctrl = time.monotonic() - t_ctrl_start
    base_ok = all(bool(v["passed"]) for v in base_verdicts.values())
    all_controls_ok = all(bool(row["ok"]) for row in controls)

    receipt: dict[str, Any] = {
        "certificate": {
            "name": cert_path.name,
            "sha256": sha,
            "bytes": len(raw),
            "n": cert.n,
            "side": legacy.literal(cert.side),
        },
        "rational_backend": "gmp",
        "base_routes": {
            "all_passed": base_ok,
            "verdicts": base_verdicts,
            "wall_seconds": round(t_base, 3),
        },
        "sharp_controls": {
            "count": len(controls),
            "passed": sum(1 for row in controls if row["ok"]),
            "all_passed": all_controls_ok,
            "wall_seconds": round(t_ctrl, 3),
            "rows": controls,
        },
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    sys.stdout.write(
        f"SQPACK_ROUTES base_ok={base_ok} "
        f"sharp_controls={receipt['sharp_controls']['passed']}/{len(controls)} "
        f"wall={t_base:.1f}s+{t_ctrl:.1f}s\n"
    )
    return 0 if (base_ok and all_controls_ok) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
