"""Compare issue #1135 certificates against standing houses on `main` (`da68599e`).

Performs:
1. Exact rational side comparisons against `packing/frontier/n-NNN.md` (`verified_upper_bound`
   and `reported_upper_bound`), checking issue #1135's "register before it" table.
2. Exact algebraic refutation of `n-234.md`'s `conjectured_optimum: (29 + sqrt(7))/2`.
3. `devtools.measure_identity` for all 8 primary certificates against the standing house
   witnesses, for all 8 regularized certificates against their primary certificates, and
   for n=271 against T-219 (`evand-n271-2026-10-17`), T-161 (`couzo-certificates-2026-10-12`),
   and T-151 (`squish-500-fourth-request-2026-10-11`) to confirm Couzo start-credit lineage.
4. `devtools.contraction_margin` for all 8 standing houses against the new primary certs
   (using `--no-routes` on houses for speed; full routes on n=271 vs T-219 are run separately)
   to confirm none is an Option D restatement and measure exact gain-over-slack ratios.
5. Source-point diagnostics: exact dilation ratio against `.exact.txt`, exact gap of n=261's
   disclosed open contact (squares 1 and 185), and exact comparison of n=308 primary vs
   regularized view (orientation-only rigid packing check).

Invoke from `packing/` using the project interpreter:
    .venv/bin/python3 compare_houses.py --source-dir SRC --out-dir OUT_DIR
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import time
from decimal import Decimal, getcontext
from fractions import Fraction
from pathlib import Path
from typing import Any

from devtools import evand_exact_certificates as legacy
from sqpack.yamlio import safe_load

COUNTS: tuple[int, ...] = (209, 229, 234, 240, 261, 271, 273, 308)

ISSUE_REGISTER_BEFORE: dict[int, str] = {
    209: "14.946223226447",
    229: "15.650161513877",
    234: "15.822875655533",
    240: "15.969685337531",
    261: "16.678779875343",
    271: "16.948947733714",
    273: "16.983925962651",
    308: "17.997149121275",
}

HOUSE_RESULT_IDS: dict[int, str] = {
    209: "T-174",
    229: "T-225",
    234: "T-101/T-155",
    240: "T-174",
    261: "T-174",
    271: "T-219",
    273: "T-174",
    308: "T-221",
}


def _emit(line: str) -> None:
    sys.stdout.write(f"{line}\n")
    sys.stdout.flush()


def ceil_decimal(val: Fraction, places: int = 12) -> str:
    scale = 10**places
    q = math.ceil(val * scale)
    whole, frac = divmod(q, scale)
    return f"{whole}.{frac:0{places}d}"


def load_case_frontmatter(frontier_dir: Path, n: int) -> dict[str, Any]:
    text = (frontier_dir / f"n-{n}.md").read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        raise ValueError(f"missing YAML frontmatter in n-{n}.md")
    doc = safe_load(parts[1])
    if not isinstance(doc, dict) or not isinstance(doc.get("packing"), dict):
        raise TypeError(f"unexpected frontmatter shape in n-{n}.md")
    return dict(doc["packing"])


def parse_exact_txt_side(path: Path) -> Decimal:
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        tokens = stripped.split()
        return Decimal(tokens[1])
    raise ValueError(f"no header line found in {path}")


def run_module_json(
    packing_dir: Path,
    module: str,
    cli_args: list[str],
    out_file: Path,
) -> dict[str, Any]:
    cmd = [sys.executable, "-m", module, *cli_args, "--out", str(out_file)]
    proc = subprocess.run(
        cmd,
        cwd=str(packing_dir),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        msg = proc.stderr.strip() or proc.stdout.strip()
        raise RuntimeError(f"{module} failed (rc={proc.returncode}): {msg}")
    return dict(json.loads(out_file.read_text(encoding="utf-8")))


def exact_sat_gap_pair(pose_a: legacy.Pose, pose_b: legacy.Pose) -> Fraction:
    """Exact separating-axis gap between two Pose objects."""
    dx = pose_b.x - pose_a.x
    dy = pose_b.y - pose_a.y
    ua_x, ua_y = pose_a.basis
    va_x, va_y = -ua_y, ua_x
    ub_x, ub_y = pose_b.basis
    vb_x, vb_y = -ub_y, ub_x
    c_rel = ua_x * ub_x + ua_y * ub_y
    s_rel = ua_x * vb_x + ua_y * vb_y
    thresh = Fraction(1, 2) + (abs(c_rel) + abs(s_rel)) * Fraction(1, 2)
    return max(
        abs(ua_x * dx + ua_y * dy) - thresh,
        abs(va_x * dx + va_y * dy) - thresh,
        abs(ub_x * dx + ub_y * dy) - thresh,
        abs(vb_x * dx + vb_y * dy) - thresh,
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compare issue #1135 certificates against standing houses on main."
    )
    parser.add_argument("--source-dir", required=True)
    parser.add_argument("--packing-dir", default=".")
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()

    t_start = time.perf_counter()
    getcontext().prec = 100

    packing_dir = Path(args.packing_dir).resolve()
    frontier_dir = packing_dir / "frontier"
    candidates_dir = Path(args.source_dir).resolve() / "search" / "packer" / "candidates"
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    sub_dir = out_dir / "subreceipts"
    sub_dir.mkdir(parents=True, exist_ok=True)

    per_count: dict[str, Any] = {}

    for n in COUNTS:
        primary_path = candidates_dir / f"s{n}_1204.cert"
        reg_path = candidates_dir / f"s{n}_1204_regularized.cert"
        exact_txt_path = candidates_dir / f"s{n}_1204.exact.txt"
        if n == 234:
            # n-234.yaml is Kingbird's decimal center-angle witness; the verified exact
            # rational house certificate is T-101 (`evand-square-packing-2026-10-05`).
            house_spec = (
                "evand-cert:resources/web/evand-square-packing-2026-10-05/"
                "square-packing/s12/search/exact/batch/certs/n-234.cert"
            )
        else:
            house_spec = f"witness-center-basis:witnesses/known-best/n-{n}.yaml"

        cert = legacy.parse(primary_path.read_text(encoding="utf-8"), expected_n=n)
        reg_cert = legacy.parse(reg_path.read_text(encoding="utf-8"), expected_n=n)
        case = load_case_frontmatter(frontier_dir, n)

        ver_exact_str = str(case["verified_upper_bound"]["exact_form"])
        rep_exact_str = str(case["reported_upper_bound"]["exact_form"])
        ver_val_str = str(case["verified_upper_bound"]["value"])
        rep_val_str = str(case["reported_upper_bound"]["value"])
        house_ver = Fraction(ver_exact_str)
        gain_vs_verified = house_ver - cert.side
        house_ver_ceil12 = ceil_decimal(house_ver, 12)

        # For n=234, reported exact_form is algebraic `(29/2) + (1/2)sqrt(7)`.
        reported_strictly_beaten: bool
        gain_vs_reported_float: float
        conjecture_refutation: dict[str, Any] | None = None
        if n == 234:
            # Exact algebraic proof that S < (29 + sqrt(7))/2:
            # Equivalent to 2*S - 29 < sqrt(7); since 2*S - 29 > 0, iff (2*S - 29)^2 < 7.
            two_s_minus_29 = 2 * cert.side - 29
            sq_diff = Fraction(7) - two_s_minus_29 * two_s_minus_29
            reported_strictly_beaten = two_s_minus_29 > 0 and sq_diff > 0
            sqrt7 = Decimal(7).sqrt()
            conj_val = (Decimal(29) + sqrt7) / Decimal(2)
            s_dec = Decimal(cert.side.numerator) / Decimal(cert.side.denominator)
            gap_dec = conj_val - s_dec
            gain_vs_reported_float = float(gap_dec)
            conjecture_refutation = {
                "conjectured_optimum_frontmatter": str(case.get("conjectured_optimum")),
                "conjectured_exact_form": rep_exact_str,
                "conjectured_decimal_30": f"{conj_val:.30f}",
                "two_S_minus_29_positive": two_s_minus_29 > 0,
                "seven_minus_square_positive": sq_diff > 0,
                "exact_refutation_proved": reported_strictly_beaten,
                "gap_decimal_20": f"{gap_dec:.20f}",
                "gap_float": float(gap_dec),
            }
        else:
            house_rep = Fraction(rep_exact_str)
            reported_strictly_beaten = cert.side < house_rep
            gain_vs_reported_float = float(house_rep - cert.side)

        # Exact dilation check against .exact.txt.
        s_star = parse_exact_txt_side(exact_txt_path)
        s_cert_dec = Decimal(cert.side.numerator) / Decimal(cert.side.denominator)
        dilated = s_star * (Decimal(1) + Decimal("1e-20"))
        dilation_excess = s_cert_dec - dilated

        # 1. Identity: primary vs house witness.
        id_house = run_module_json(
            packing_dir,
            "devtools.measure_identity",
            [
                "--n",
                str(n),
                f"evand-1135=evand-cert:{primary_path}",
                f"house-{HOUSE_RESULT_IDS[n]}={house_spec}",
            ],
            sub_dir / f"identity-n{n}-vs-house.json",
        )
        # 2. Identity: regularized vs primary.
        id_reg = run_module_json(
            packing_dir,
            "devtools.measure_identity",
            [
                "--n",
                str(n),
                f"evand-1135-reg=evand-cert:{reg_path}",
                f"evand-1135=evand-cert:{primary_path}",
            ],
            sub_dir / f"identity-n{n}-reg-vs-primary.json",
        )

        # 3. Contraction margin of house vs new primary cert (fast --no-routes across all 8;
        # full routes for 271 vs T-219 are saved separately).
        cm_house = run_module_json(
            packing_dir,
            "devtools.contraction_margin",
            [
                "--n",
                str(n),
                "--no-routes",
                f"house-{HOUSE_RESULT_IDS[n]}={house_spec}",
                "--against",
                f"evand-1135=evand-cert:{primary_path}",
            ],
            sub_dir / f"contraction-n{n}-house-vs-1135.json",
        )

        extra_lineage: dict[str, Any] = {}
        if n == 271:
            id_271_lineage = run_module_json(
                packing_dir,
                "devtools.measure_identity",
                [
                    "--n",
                    "271",
                    f"evand-1135=evand-cert:{primary_path}",
                    "T-219=packet:evand-n271-2026-10-17",
                    "T-161=packet:couzo-certificates-2026-10-12",
                    "T-151=packet:squish-500-fourth-request-2026-10-11",
                ],
                sub_dir / "identity-n271-lineage.json",
            )
            extra_lineage["n271_lineage"] = id_271_lineage["pairs"]

        if n == 261:
            # Measure disclosed open contact pair (0, 184) in 0-based = (1, 185) in 1-based.
            gap_1_185 = exact_sat_gap_pair(cert.poses[0], cert.poses[184])
            gap_dec = Decimal(gap_1_185.numerator) / Decimal(gap_1_185.denominator)
            extra_lineage["n261_open_contact"] = {
                "pair_1based": [1, 185],
                "pair_0based": [0, 184],
                "gap_float": float(gap_1_185),
                "gap_decimal_15": f"{gap_dec:.15f}",
            }

        if n == 308:
            # Verify whether regularized cert is identical to primary up to orientation/order.
            reg_comp = id_reg["pairs"][0]
            extra_lineage["n308_rigid_regularized_check"] = {
                "same_exact_side": cert.side == reg_cert.side,
                "best_symmetry": reg_comp["assignment"]["symmetry"],
                "nearest_one_to_one": reg_comp["nearest_centre"]["one_to_one"],
                "largest_move": reg_comp["assignment"]["largest_move"],
                "largest_turn_degrees": reg_comp["assignment"]["largest_turn_degrees"],
                "beyond_0_01": reg_comp["assignment"]["moved_beyond"]["1e-2"],
                "beyond_0_1": reg_comp["assignment"]["moved_beyond"]["1e-1"],
            }

        house_comp = id_house["pairs"][0]
        reg_comp = id_reg["pairs"][0]
        against_cm = cm_house["against"]

        per_count[str(n)] = {
            "n": n,
            "house_result": HOUSE_RESULT_IDS[n],
            "new_side_exact": f"{cert.side.numerator}/{cert.side.denominator}",
            "new_side_ceil12": ceil_decimal(cert.side, 12),
            "house_verified_value": ver_val_str,
            "house_verified_ceil12": house_ver_ceil12,
            "house_reported_value": rep_val_str,
            "issue_register_before": ISSUE_REGISTER_BEFORE[n],
            "issue_register_before_matches_house_ceil12": (
                ISSUE_REGISTER_BEFORE[n] == house_ver_ceil12
            ),
            "strictly_beats_verified": gain_vs_verified > 0,
            "strictly_beats_reported": reported_strictly_beaten,
            "gain_vs_verified_float": float(gain_vs_verified),
            "gain_vs_reported_float": gain_vs_reported_float,
            "exact_txt_side_30": f"{s_star:.30f}",
            "dilation_1p1e20_excess_float": float(dilation_excess),
            "conjecture_refutation": conjecture_refutation,
            "house_contraction": {
                "lambda_star": cm_house["lambda_star"],
                "one_minus_lambda_star": cm_house["one_minus_lambda_star"],
                "binding_pair": cm_house["binding_pair"],
                "contraction_margin_float": float(Fraction(cm_house["margin"])),
                "gain_float": float(Fraction(against_cm["gain"])),
                "gain_over_margin": against_cm["gain_over_margin"],
                "within_margin_option_d_restatement": against_cm["within_margin"],
            },
            "tilts": id_house["tilts"],
            "identity_vs_house": {
                "nearest_one_to_one": house_comp["nearest_centre"]["one_to_one"],
                "best_symmetry": house_comp["assignment"]["symmetry"],
                "largest_move": house_comp["assignment"]["largest_move"],
                "beyond_0_1": house_comp["assignment"]["moved_beyond"]["1e-1"],
                "beyond_0_01": house_comp["assignment"]["moved_beyond"]["1e-2"],
                "largest_turn_degrees": house_comp["assignment"]["largest_turn_degrees"],
                "bands": house_comp["bands"],
                "centred": house_comp["centred"],
            },
            "identity_reg_vs_primary": {
                "nearest_one_to_one": reg_comp["nearest_centre"]["one_to_one"],
                "best_symmetry": reg_comp["assignment"]["symmetry"],
                "largest_move": reg_comp["assignment"]["largest_move"],
                "beyond_0_1": reg_comp["assignment"]["moved_beyond"]["1e-1"],
                "beyond_0_01": reg_comp["assignment"]["moved_beyond"]["1e-2"],
                "largest_turn_degrees": reg_comp["assignment"]["largest_turn_degrees"],
                "centred": reg_comp["centred"],
            },
            **extra_lineage,
        }

        _emit(
            f"COMPARE n={n}: beats_ver={gain_vs_verified > 0} "
            f"gain={float(gain_vs_verified):.6e} "
            f"within_margin={against_cm['within_margin']} "
            f"1to1={house_comp['nearest_centre']['one_to_one']} "
            f"gt0.1={house_comp['assignment']['moved_beyond']['1e-1']} "
            f"reg_before_match={ISSUE_REGISTER_BEFORE[n] == house_ver_ceil12}"
        )

    summary = {
        "schema": "evand-1135-house-comparison/v1",
        "main_commit": "da68599e60",
        "source_commit": "e4fa0bc3cf12b7a3212a53608415cac8f541c0d8",
        "all_strictly_beat_verified": all(
            v["strictly_beats_verified"] for v in per_count.values()
        ),
        "all_strictly_beat_reported": all(
            v["strictly_beats_reported"] for v in per_count.values()
        ),
        "any_option_d_restatement": any(
            v["house_contraction"]["within_margin_option_d_restatement"]
            for v in per_count.values()
        ),
        "elapsed_seconds": round(time.perf_counter() - t_start, 3),
        "counts": per_count,
    }

    out_file = out_dir / "house-comparison.json"
    out_file.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    _emit(f"DONE house comparison in {summary['elapsed_seconds']}s -> {out_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
