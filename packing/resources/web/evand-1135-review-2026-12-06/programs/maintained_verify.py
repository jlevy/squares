"""Maintained project exact verification (`sqpack` both routes + sharp controls) for #1135.

Runs this repository's two maintained exact rational verification routes
(`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent.check_squares`)
plus 7 sharp and gross negative controls (`devtools.upper_bound_sharp_controls`:
side lowered to extent and 1e-30 past, tightest pair closed to contact and 1e-30 past,
near-wall shift to contact and 1e-30 past, and duplicate square) on all 16 certificates
of issue #1135 (8 primary and 8 regularized).

Invoke from `packing/` using the project interpreter:
    .venv/bin/python3 maintained_verify.py --source-dir SRC --out OUT.json --workers 4
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

from devtools import evand_exact_certificates as legacy
from devtools import upper_bound_sharp_controls as sharp

CERTS: tuple[tuple[int, str, bool], ...] = (
    (209, "s209_1204.cert", True),
    (209, "s209_1204_regularized.cert", False),
    (229, "s229_1204.cert", True),
    (229, "s229_1204_regularized.cert", False),
    (234, "s234_1204.cert", True),
    (234, "s234_1204_regularized.cert", False),
    (240, "s240_1204.cert", True),
    (240, "s240_1204_regularized.cert", False),
    (261, "s261_1204.cert", True),
    (261, "s261_1204_regularized.cert", False),
    (271, "s271_1204.cert", True),
    (271, "s271_1204_regularized.cert", False),
    (273, "s273_1204.cert", True),
    (273, "s273_1204_regularized.cert", False),
    (308, "s308_1204.cert", True),
    (308, "s308_1204_regularized.cert", False),
)

PROFILE: dict[str, str] = {
    "witness_prefix": "W-evand-1135-review-n",
    "claim_limitations": (
        "Complete #1135 rational centre/half-angle certificate converted exactly. "
        "Certifies finite feasibility at the header side only."
    ),
}


SELECTED_CONTROLS: tuple[tuple[str, str], ...] = (
    (sharp.SIDE_LOWERED, "at-contact"),
    (sharp.SIDE_LOWERED, "past-contact"),
    (sharp.TIGHTEST_PAIR, "at-contact"),
    (sharp.TIGHTEST_PAIR, "past-contact"),
    (sharp.NEAR_WALL, "at-contact"),
    (sharp.NEAR_WALL, "past-contact"),
    (sharp.DUPLICATE, "gross"),
)


def _emit(line: str) -> None:
    sys.stdout.write(f"{line}\n")
    sys.stdout.flush()


def verify_one_maintained(
    entry: tuple[int, str, bool],
    candidates_dir_str: str,
) -> dict[str, Any]:
    """Run both maintained exact routes and full sharp controls on one certificate."""
    n, filename, is_primary = entry
    t0 = time.perf_counter()
    path = Path(candidates_dir_str) / filename
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()

    cert = legacy.parse(raw.decode("utf-8"), expected_n=n)
    verdicts = sharp.decide(cert, PROFILE, rational_backend="gmp")
    controls = list(
        sharp.iter_control_rows(
            cert,
            PROFILE,
            rational_backend="gmp",
            selected=SELECTED_CONTROLS,
        )
    )

    positive_ok = all(
        bool(verdicts[route]["passed"]) and not verdicts[route]["failures"]
        for route in sharp.ROUTES
    )
    controls_ok = all(bool(row["as_expected"]) for row in controls)

    # Compact control summary for receipt readability alongside full per-control verdicts.
    control_summary = [
        {
            "control": row["control"],
            "where": row["where"],
            "as_expected": bool(row["as_expected"]),
            "exact_verify_passed": bool(row["routes"]["exact_verify"]["passed"]),
            "exact_verify_failures": row["routes"]["exact_verify"]["failures"],
            "independent_passed": bool(row["routes"]["independent"]["passed"]),
            "independent_failures": row["routes"]["independent"]["failures"],
        }
        for row in controls
    ]

    return {
        "n": n,
        "filename": filename,
        "is_primary": is_primary,
        "sha256": sha256,
        "side": legacy.literal(cert.side),
        "positive_passed": positive_ok,
        "routes": verdicts,
        "controls_count": len(controls),
        "controls_all_as_expected": controls_ok,
        "controls": control_summary,
        "elapsed_seconds": round(time.perf_counter() - t0, 3),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run maintained sqpack routes and sharp controls on issue #1135."
    )
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    t_start = time.perf_counter()
    candidates_dir = Path(args.source_dir) / "search" / "packer" / "candidates"

    results: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [
            pool.submit(verify_one_maintained, entry, str(candidates_dir)) for entry in CERTS
        ]
        for fut in futures:
            rec = fut.result()
            results.append(rec)
            _emit(
                f"MAINTAINED {rec['filename']}: pos_ok={rec['positive_passed']} "
                f"controls={rec['controls_count']} ctrl_ok={rec['controls_all_as_expected']} "
                f"({rec['elapsed_seconds']}s)"
            )

    all_ok = all(r["positive_passed"] and r["controls_all_as_expected"] for r in results)
    receipt = {
        "schema": "evand-1135-maintained-receipt/v1",
        "source_commit": "e4fa0bc3cf12b7a3212a53608415cac8f541c0d8",
        "rational_backend": "gmp",
        "routes": list(sharp.ROUTES),
        "all_passed": all_ok,
        "total_controls_evaluated": sum(r["controls_count"] for r in results),
        "total_wall_seconds": round(time.perf_counter() - t_start, 3),
        "certificates": results,
    }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    _emit(
        f"DONE all_passed={all_ok} total_controls={receipt['total_controls_evaluated']} "
        f"wall={receipt['total_wall_seconds']}s out={out_path}"
    )
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
