"""Maintained sqpack, contraction_margin, and measure_identity checks for #1127 Part 1.

Runs this repository's maintained tools (read-only against /Users/levy/wrk/github/squares):
1. sqpack.witness.exact_verify on n261-exact.yaml, n261-rational.yaml, n083.yaml, and
   diagnostic schema/polynomial-order audit of n234-witness.yaml.
2. devtools.contraction_margin (--no-routes) on standing main houses vs submitted
   rational enclosures and algebraic sides (Option D analysis).
3. devtools.measure_identity confirming every submitted certificate matches the existing
   registered design on main (no new layout claimed).
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import time
from typing import Any

import yaml

PACKING_ROOT = pathlib.Path("/Users/levy/wrk/github/squares/packing")
sys.path.insert(0, str(PACKING_ROOT / "src"))
sys.path.insert(0, str(PACKING_ROOT))

import sqpack.witness as sq_witness  # noqa: E402

INNER_ROOT = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/inner")
TMP_WORK = pathlib.Path("/Volumes/spud-ext3/tmp/r1127_exact11/maintained_tmp")
OUT_PATH = pathlib.Path(
    "/Volumes/spud-ext3/squares-intake-2026-12-06/staging/review-1127-exact11/"
    "packing/resources/web/de-winter-1127-exact11-review-2026-12-06/out/"
    "maintained-comparisons-receipt.json"
)
PYTHON = "/Users/levy/wrk/github/squares/packing/.venv/bin/python3"


def audit_witness_v2_files() -> dict[str, Any]:
    """Run sqpack.witness.exact_verify on all four Witness/v2 YAML files in the archive."""
    TMP_WORK.mkdir(parents=True, exist_ok=True)
    schema_src = PACKING_ROOT / "witnesses/witness.schema.yaml"
    shutil.copy2(schema_src, TMP_WORK / "witness.schema.yaml")

    results: dict[str, Any] = {}
    targets = [
        ("n261_exact", "n261/witness-v2/n261-exact.yaml"),
        ("n261_rational", "n261/witness-v2/n261-rational.yaml"),
        ("n083_rational", "n83/n083_exact_limit/n083.yaml"),
        ("n234_exact", "n234/n234-witness.yaml"),
    ]
    for key, rel in targets:
        src = INNER_ROOT / rel
        entry: dict[str, Any] = {"file": rel}
        # First test as-shipped in-place (checks whether schema file is shipped beside it)
        try:
            loaded = sq_witness.load_witness(src)
            receipt, report = sq_witness.exact_verify(loaded)
            entry["in_place_ok"] = bool(receipt["verification_passed"])
            entry["touching_pairs"] = report.touching_pairs
            entry["container_contacts"] = report.container_contacts
            entry["pairs_tested"] = report.pairs_tested
            entry["field_certificate"] = receipt.get("field_certificate")
        except (sq_witness.WitnessError, ValueError, RuntimeError) as exc:
            entry["in_place_ok"] = False
            entry["in_place_error"] = f"{type(exc).__name__}: {exc}"
            # Retry with witness.schema.yaml copied into TMP_WORK
            dst = TMP_WORK / src.name
            shutil.copy2(src, dst)
            try:
                loaded = sq_witness.load_witness(dst)
                receipt, report = sq_witness.exact_verify(loaded)
                entry["with_schema_ok"] = bool(receipt["verification_passed"])
                entry["touching_pairs"] = report.touching_pairs
                entry["container_contacts"] = report.container_contacts
                entry["pairs_tested"] = report.pairs_tested
                entry["field_certificate"] = receipt.get("field_certificate")
            except (sq_witness.WitnessError, ValueError, RuntimeError) as exc2:
                entry["with_schema_ok"] = False
                entry["with_schema_error"] = f"{type(exc2).__name__}: {exc2}"

        results[key] = entry

    # Diagnostic for n234-witness.yaml:
    # 1. Patch certificate block while keeping minimal_polynomial ['-7', '0', '1'].
    # 2. Reverse minimal_polynomial to ['1', '0', '-7'] and confirm exact_verify passes.
    raw_234 = yaml.safe_load((INNER_ROOT / "n234/n234-witness.yaml").read_text())
    raw_234["witness"]["certificate"] = {
        "kind": "exact-algebraic-sat",
        "replay": "diagnostic-test",
    }
    p_diag_asc = TMP_WORK / "n234-diag-asc.yaml"
    p_diag_asc.write_text(yaml.safe_dump(raw_234, sort_keys=False))
    diag: dict[str, Any] = {}
    try:
        loaded = sq_witness.load_witness(p_diag_asc)
        sq_witness.exact_verify(loaded)
        diag["with_cert_ascending_poly_ok"] = True
    except (sq_witness.WitnessError, ValueError, RuntimeError) as exc:
        diag["with_cert_ascending_poly_ok"] = False
        diag["with_cert_ascending_poly_error"] = f"{type(exc).__name__}: {exc}"

    raw_234["witness"]["scalar"]["minimal_polynomial"] = ["1", "0", "-7"]
    p_diag_desc = TMP_WORK / "n234-diag-desc.yaml"
    p_diag_desc.write_text(yaml.safe_dump(raw_234, sort_keys=False))
    loaded = sq_witness.load_witness(p_diag_desc)
    receipt, report = sq_witness.exact_verify(loaded)
    diag["with_cert_descending_poly_ok"] = bool(receipt["verification_passed"])
    diag["with_cert_descending_touching_pairs"] = report.touching_pairs
    diag["with_cert_descending_field_cert"] = receipt.get("field_certificate")
    results["n234_diagnostic"] = diag
    return results


def run_cli_json(cmd: list[str]) -> dict[str, Any]:
    proc = subprocess.run(
        cmd,
        cwd=str(PACKING_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {"ok": False, "returncode": proc.returncode, "stderr": proc.stderr.strip()[:500]}
    return {"ok": True, "data": json.loads(proc.stdout)}


def run_contraction_margins() -> dict[str, Any]:
    """Run devtools.contraction_margin (--no-routes) on standing main houses."""
    specs: list[tuple[int, str, str | None]] = [
        (
            55,
            "evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-55.cert",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n55/n55.cert'}",
        ),
        (
            83,
            "evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-83.cert",
            f"evand-cert:{INNER_ROOT / 'n83/n083_exact_limit/local83.cert'}",
        ),
        (84, "witness-center-basis:witnesses/known-best/n-084.yaml", None),
        (
            86,
            "witness-center-basis:witnesses/known-best/n-086.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n86/n86.cert'}",
        ),
        (
            206,
            "witness-center-basis:witnesses/known-best/n-206.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n206/n206.cert'}",
        ),
        (227, "witness-center-basis:witnesses/known-best/n-227.yaml", None),
        (
            234,
            "evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-234.cert",
            None,
        ),
        (
            236,
            "witness-center-basis:witnesses/known-best/n-236.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n236/n236.cert'}",
        ),
        (
            261,
            "witness-center-basis:witnesses/known-best/n-261.yaml",
            f"witness-center-basis:{INNER_ROOT / 'n261/witness-v2/n261-rational.yaml'}",
        ),
    ]
    out: dict[str, Any] = {}
    for n, house_target, against_target in specs:
        cmd = [
            PYTHON,
            "-m",
            "devtools.contraction_margin",
            "--n",
            str(n),
            "--no-routes",
            house_target,
        ]
        if against_target is not None:
            cmd.extend(["--against", against_target])
        res = run_cli_json(cmd)
        if res["ok"]:
            d = res["data"]
            ag = d.get("against") or {}
            out[str(n)] = {
                "ok": True,
                "margin_float": d.get("margin_float"),
                "one_minus_lambda_star": d.get("one_minus_lambda_star"),
                "binding_pair": d.get("binding_pair"),
                "against_gain_float": ag.get("gain_float"),
                "within_margin": ag.get("within_margin"),
                "gain_over_margin": ag.get("gain_over_margin"),
            }
        else:
            out[str(n)] = res
        sys.stdout.write(f"contraction n={n:3d} -> {out[str(n)]}\n")
    return out


def run_identity_checks() -> dict[str, Any]:
    """Run devtools.measure_identity comparing submitted certs against standing houses."""
    specs: list[tuple[int, str, str]] = [
        (
            55,
            "evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-55.cert",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n55/n55.cert'}",
        ),
        (
            83,
            "evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-83.cert",
            f"evand-cert:{INNER_ROOT / 'n83/n083_exact_limit/local83.cert'}",
        ),
        (
            86,
            "witness-center-basis:witnesses/known-best/n-086.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n86/n86.cert'}",
        ),
        (
            206,
            "witness-center-basis:witnesses/known-best/n-206.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n206/n206.cert'}",
        ),
        (
            236,
            "witness-center-basis:witnesses/known-best/n-236.yaml",
            f"evand-cert:{INNER_ROOT / 'extra_exact_sides_55_71_86_206_236/n236/n236.cert'}",
        ),
        (
            261,
            "witness-center-basis:witnesses/known-best/n-261.yaml",
            f"witness-center-basis:{INNER_ROOT / 'n261/witness-v2/n261-rational.yaml'}",
        ),
    ]
    out: dict[str, Any] = {}
    for n, house_target, sub_target in specs:
        cmd = [
            PYTHON,
            "-m",
            "devtools.measure_identity",
            "--n",
            str(n),
            house_target,
            sub_target,
        ]
        res = run_cli_json(cmd)
        if res["ok"]:
            d = res["data"]
            comp = d["pairs"][0] if "pairs" in d else d
            nc = comp.get("nearest_centre") or {}
            ct = comp.get("centred") or {}
            out[str(n)] = {
                "ok": True,
                "one_to_one": nc.get("one_to_one"),
                "largest_displacement": nc.get("largest_displacement"),
                "largest_turn_degrees": nc.get("largest_turn_degrees"),
                "centred_largest_move": ct.get("largest_move"),
                "centred_rms_move": ct.get("rms_move"),
                "centred_turned_beyond_1deg": ct.get("turned_beyond_1_deg"),
            }
        else:
            out[str(n)] = res
        sys.stdout.write(f"identity n={n:3d} -> {out[str(n)]}\n")
    return out


def main() -> None:
    t0 = time.monotonic()
    w_res = audit_witness_v2_files()
    cm_res = run_contraction_margins()
    id_res = run_identity_checks()
    elapsed = time.monotonic() - t0
    out = {
        "wall_seconds": round(elapsed, 3),
        "witness_v2_audit": w_res,
        "contraction_margins": cm_res,
        "identity_checks": id_res,
    }
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n")
    sys.stdout.write(f"Maintained comparisons done in {elapsed:.3f}s\n")


if __name__ == "__main__":
    main()
