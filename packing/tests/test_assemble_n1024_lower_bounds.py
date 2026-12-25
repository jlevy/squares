"""Unit and contract tests for `devtools.assemble_n1024_lower_bounds`.

Every test in this module is self-contained and never requires an `attic/` checkout.
"""

from __future__ import annotations

import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import jsonschema
import pytest
import yaml

from devtools import assemble_n1024_lower_bounds as asm
from devtools import audit_n1024_sources as audit


@pytest.fixture(scope="module")
def t180_intervals() -> tuple[audit.T180Interval, ...]:
    intervals = audit.load_t180_intervals(asm.DEFAULT_T180_INTERVALS)
    assert intervals is not None
    assert len(intervals) == 34
    return intervals


@pytest.fixture(scope="module")
def assembled_325_1024(
    t180_intervals: tuple[audit.T180Interval, ...],
) -> dict[str, Any]:
    return asm.assemble_lower_bounds(n_min=325, n_max=1024, t180_intervals=t180_intervals)


def test_exact_family_counts_and_statuses_325_1024(
    assembled_325_1024: dict[str, Any],
) -> None:
    assert assembled_325_1024["range"] == {"n_min": 325, "n_max": 1024, "total": 700}
    summary = assembled_325_1024["summary"]
    assert summary["by_family"] == {
        "general": 588,
        "k^2": 14,
        "k^2-1": 14,
        "k^2-2": 14,
        "k^2-3": 14,
        "k^2-4": 14,
        "k^2-5": 14,
        "k^2-6": 14,
        "k^2-7": 14,
    }
    assert summary["by_status"] == {"open": 588, "proved": 112}
    assert summary["by_reported_status"] == {"open": 588, "proved": 112}
    assert summary["by_verified_theorem"] == {
        "T-064": 14,
        "T-084": 14,
        "T-086": 14,
        "T-180": 588,
        "T-427": 42,
        "T-442": 3,
        "T-443": 11,
        "trivial-k2": 14,
    }
    assert summary["by_reported_theorem"] == {
        "T-064": 14,
        "T-081": 14,
        "T-084": 14,
        "T-086": 14,
        "T-180": 588,
        "T-298": 14,
        "T-427": 14,
        "T-442": 3,
        "T-443": 11,
        "trivial-k2": 14,
    }
    assert summary["t180_beats_t083"] == 672
    assert summary["t180_reaches_k"] == 42


def test_boundary_records_and_small_k_thresholds(
    t180_intervals: tuple[audit.T180Interval, ...],
) -> None:
    # Band k = 32: 1016..1024 covers general + all 8 verified exact families (c = 0..7).
    by_n = {n: asm.assemble_lower_bound_entry(n, t180_intervals) for n in range(1016, 1025)}

    assert by_n[1024]["family"] == "k^2"
    assert by_n[1024]["status"] == "proved"
    assert by_n[1024]["reported_status"] == "proved"
    assert by_n[1024]["verified_lower_bound"]["value"] == "32"
    assert by_n[1024]["verified_lower_bound_source"]["theorem_id"] == "trivial-k2"

    assert by_n[1023]["family"] == "k^2-1"
    assert by_n[1023]["status"] == "proved"
    assert by_n[1023]["verified_lower_bound_source"]["theorem_id"] == "T-084"

    assert by_n[1022]["family"] == "k^2-2"
    assert by_n[1022]["status"] == "proved"
    assert by_n[1022]["verified_lower_bound_source"]["theorem_id"] == "T-086"

    assert by_n[1021]["family"] == "k^2-3"
    assert by_n[1021]["status"] == "proved"
    assert by_n[1021]["verified_lower_bound_source"]["theorem_id"] == "T-064"

    assert by_n[1020]["family"] == "k^2-4"
    assert by_n[1020]["status"] == "proved"
    assert by_n[1020]["reported_status"] == "proved"
    assert by_n[1020]["verified_lower_bound_source"]["theorem_id"] == "T-427"
    assert by_n[1020]["verified_lower_bound_source"]["rungs"] == "V3/C3"
    assert by_n[1020]["reported_lower_bound"]["value"] == "32"
    assert by_n[1020]["reported_lower_bound_source"]["theorem_id"] == "T-081"
    assert by_n[1020]["reported_lower_bound_source"]["rungs"] == "V0/C1"

    assert by_n[1019]["family"] == "k^2-5"
    assert by_n[1019]["status"] == "proved"
    assert by_n[1019]["reported_status"] == "proved"
    assert by_n[1019]["verified_lower_bound_source"]["theorem_id"] == "T-427"
    assert by_n[1019]["verified_lower_bound_source"]["rungs"] == "V3/C3"
    assert by_n[1019]["reported_lower_bound"]["value"] == "32"
    assert by_n[1019]["reported_lower_bound_source"]["theorem_id"] == "T-298"
    assert by_n[1019]["reported_lower_bound_source"]["rungs"] == "V0/C1"

    assert by_n[1018]["family"] == "k^2-6"
    assert by_n[1018]["status"] == "proved"
    assert by_n[1018]["reported_status"] == "proved"
    assert by_n[1018]["verified_lower_bound_source"]["theorem_id"] == "T-427"

    assert by_n[1017]["family"] == "k^2-7"
    assert by_n[1017]["status"] == "proved"
    assert by_n[1017]["reported_status"] == "proved"
    assert by_n[1017]["verified_lower_bound_source"]["theorem_id"] == "T-443"

    # At k = 19..21 (e.g. n = 354 = 19^2 - 7), T-442 proves s(k^2 - 7) = k at V3/C3.
    entry_354 = asm.assemble_lower_bound_entry(354, t180_intervals)
    assert entry_354["status"] == "proved"
    assert entry_354["verified_lower_bound_source"]["theorem_id"] == "T-442"

    assert by_n[1016]["family"] == "general"
    assert by_n[1016]["status"] == "open"
    assert by_n[1016]["reported_status"] == "open"
    assert by_n[1016]["verified_lower_bound_source"]["theorem_id"] == "T-180"
    assert by_n[1016]["verified_lower_bound_source"]["rungs"] == "V3/C3"
    assert by_n[1016]["reported_lower_bound_source"]["theorem_id"] == "T-180"
    assert (
        by_n[1016]["verified_lower_bound"]["value"]
        == (by_n[1016]["reported_lower_bound"]["value"])
    )

    # Check min_k enforcement for small k (1..48).
    assert asm.exact_family_spec_for(22) is None  # 5^2 - 3, below T-064 min_k=6
    assert asm.exact_family_spec_for(33) is not None  # 6^2 - 3
    assert asm.exact_family_spec_for(12) is None  # 4^2 - 4, below T-081 min_k=5
    assert asm.exact_family_spec_for(21) is not None  # 5^2 - 4
    assert asm.exact_family_spec_for(31) is None  # 6^2 - 5, below T-298 min_k=7
    assert asm.exact_family_spec_for(44) is not None  # 7^2 - 5


def test_extended_rows_agree_with_registered_results_yaml_scopes(
    assembled_325_1024: dict[str, Any],
) -> None:
    """E7 parity guard: every verified V3/C3 optimality result covering n in 325..1024
    in results.yaml must be marked proved in assembled extended rows."""
    results_doc = yaml.safe_load(asm.DEFAULT_RESULTS_PATH.read_text(encoding="utf-8"))
    by_n = {int(rec["n"]): rec for rec in assembled_325_1024["records"]}
    results_by_id = {row["id"]: row for row in results_doc["results"]}

    # Every assembled verified theorem id must exist at V3/C3 in results.yaml.
    for rec in assembled_325_1024["records"]:
        tid = rec["verified_lower_bound_source"]["theorem_id"]
        if tid == "trivial-k2":
            continue
        assert tid in results_by_id, f"n={rec['n']} references unknown result {tid}"
        r = results_by_id[tid]
        assert r["verification"] == "V3", (
            f"n={rec['n']} cites {tid} ({r['verification']}/{r['confirmation']}) as verified"
        )
        assert r["confirmation"] == "C3", (
            f"n={rec['n']} cites {tid} ({r['verification']}/{r['confirmation']}) as verified"
        )

    # Every registered V3/C3 optimality result with explicit n_values in 325..1024
    # (T-426, T-427, T-442, T-443, and earlier k^2 - c families) must appear proved.
    for row in results_doc["results"]:
        if row.get("kind") != "optimality":
            continue
        if row.get("verification") != "V3" or row.get("confirmation") != "C3":
            continue
        scope = row.get("scope") or {}
        for n in scope.get("n_values") or ():
            if 325 <= n <= 1024:
                assert by_n[n]["status"] == "proved", (
                    f"n={n} is proved V3/C3 by {row['id']} in results.yaml "
                    f"but assembled status is {by_n[n]['status']!r}"
                )
    # Uniform families T-427 (c <= 6, k >= 14) and T-443 (c = 7, k >= 22) close all c <= 7.
    for k in range(19, 33):
        for c in range(8):
            n = k * k - c
            assert by_n[n]["status"] == "proved", f"n={n} ({k}^2 - {c}) should be proved"


def test_assembled_payloads_conform_to_case_v2_schema(
    assembled_325_1024: dict[str, Any],
) -> None:
    schema_path = asm.DEFAULT_FRONTIER_DIR / "square-packing-case.schema.yaml"
    schema = yaml.load(schema_path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    verified_schema = {
        "$schema": schema["$schema"],
        "$defs": schema["$defs"],
        "$ref": "#/$defs/verifiedLower",
    }
    reported_schema = {
        "$schema": schema["$schema"],
        "$defs": schema["$defs"],
        "$ref": "#/$defs/reportedLower",
    }
    v_validator = jsonschema.Draft202012Validator(verified_schema)
    r_validator = jsonschema.Draft202012Validator(reported_schema)

    for record in assembled_325_1024["records"]:
        v_errors = list(v_validator.iter_errors(record["verified_lower_bound"]))
        r_errors = list(r_validator.iter_errors(record["reported_lower_bound"]))
        assert v_errors == [], f"n={record['n']} verifiedLower schema error: {v_errors}"
        assert r_errors == [], f"n={record['n']} reportedLower schema error: {r_errors}"


def test_zero_contradictions_against_in_repo_upper_bounds(
    assembled_325_1024: dict[str, Any],
) -> None:
    check = asm.check_upper_bound_contradictions(
        assembled_325_1024["records"],
        packing_root=asm.ROOT,
        evand_root=None,
    )
    assert check["checked_counts"] == 700
    assert check["verified_contradiction_count"] == 0
    assert check["reported_contradiction_count"] == 0
    assert check["evand_claim_contradiction_count"] == 0
    assert check["all_ok"] is True


def test_contradiction_checker_catches_invalid_lower_bound(tmp_path: Path) -> None:
    fake_frontier = tmp_path / "frontier"
    fake_frontier.mkdir(parents=True)
    # Create an impossible lower bound > ceil(sqrt(325)) = 19.
    bad_record = {
        "n": 325,
        "k": 19,
        "status": "open",
        "reported_status": "open",
        "verified_lower_bound": {"value": "19.5"},
        "reported_lower_bound": {"value": "19.5"},
    }
    check = asm.check_upper_bound_contradictions([bad_record], packing_root=tmp_path)
    assert check["all_ok"] is False
    assert check["verified_contradiction_count"] == 1
    assert check["reported_contradiction_count"] == 1


def test_cross_check_live_frontier_n049_to_n324(
    t180_intervals: tuple[audit.T180Interval, ...],
) -> None:
    xcheck = asm.cross_check_frontier(
        packing_root=asm.ROOT,
        n_min=49,
        n_max=324,
        t180_intervals=t180_intervals,
    )
    assert xcheck["checked_count"] == 276
    assert xcheck["disagreement_count"] == 0
    assert xcheck["all_ok"] is True
    # Since 15 December 2026, T-403 (#1246) supersedes both T-083 and T-180 on every open
    # count in 49..324, so all non-optimal counts in 49..324 are verified/reported overrides.
    assert xcheck["exact_verified_matches_by_theorem"].get("T-083", 0) == 0
    assert xcheck["exact_verified_matches_by_theorem"]["T-084"] == 11
    assert xcheck["exact_verified_matches_by_theorem"]["T-086"] == 11
    assert xcheck["exact_verified_matches_by_theorem"]["trivial-k2"] == 12
    assert xcheck["exact_reported_matches_by_theorem"].get("T-180", 0) == 0
    assert xcheck["verified_override_count"] > 0
    assert xcheck["reported_override_count"] > 0


def test_verify_minimal_polynomial_positive_fixtures() -> None:
    # Fixture 1: n=126 quadratic 4s^2 - 60s + 153 = 0, root (15 + 6*sqrt(2))/2.
    res_126 = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[153, -60, 4],
        s_interval=(
            Fraction(
                "11742640687119285146405066072629094235709/1000000000000000000000000000000000000000"
            ),
            Fraction(
                "11742640687119285146405066272629094235709/1000000000000000000000000000000000000000"
            ),
        ),
        s_cert=Fraction("11742640687119285146522492579501/1000000000000000000000000000000"),
        reported_ub_str="11.7426406871192852",
    )
    assert res_126["degree"] == 2
    assert res_126["is_primitive"] is True
    assert res_126["leading_positive"] is True
    assert res_126["is_irreducible_over_Z"] is True
    assert res_126["source_interval_isolates"] is True
    assert res_126["cert_bracket_isolates"] is True
    assert res_126["same_isolated_root"] is True
    assert res_126["exact_order_s_cert_vs_root"] == 1
    assert res_126["soundness_ok"] is True
    assert res_126["canonical_exact_form"] == "(15+6*sqrt(2))/2"
    assert res_126["minimal_polynomial_text"] == "4s^2-60s+153"
    assert len(res_126["root_100_low"].split(".")[1]) == 100
    assert Decimal(res_126["signed_gap_s_cert_minus_root"]) > 0

    # Fixture 2: n=301 quartic 4s^4 - 272s^3 + 6924s^2 - 78184s + 330337 = 0.
    res_301 = asm.verify_minimal_polynomial_candidate(
        n=301,
        poly_ascending=[330337, -78184, 6924, -272, 4],
        s_interval=(
            Fraction(
                "178466671928434897829433144909582979088797/10000000000000000000000000000000000000000"
            ),
            Fraction(
                "178466671928434897829433146909582979088797/10000000000000000000000000000000000000000"
            ),
        ),
        s_cert=Fraction("17846667192843489783121781262887/1000000000000000000000000000000"),
        reported_ub_str="17.846667192843489783121781262887",
    )
    assert res_301["degree"] == 4
    assert res_301["soundness_ok"] is True
    assert res_301["canonical_exact_form"].startswith(
        "root(4s^4-272s^3+6924s^2-78184s+330337, "
    )

    # Fixture 3: Synthetic irreducible cubic s^3 - 2 = 0 with outward rational ceiling.
    s_cert_cube = Fraction("1259921049894873164768/1000000000000000000000")
    res_cube = asm.verify_minimal_polynomial_candidate(
        n=999,
        poly_ascending=[-2, 0, 0, 1],
        s_interval=(Fraction("1259921049/1000000000"), Fraction("1259921050/1000000000")),
        s_cert=s_cert_cube,
        reported_ub_str="1.259921049894873164768",
    )
    assert res_cube["soundness_ok"] is True
    assert res_cube["exact_order_s_cert_vs_root"] == 1


def test_verify_minimal_polynomial_negative_controls() -> None:
    lo = Fraction(
        "11742640687119285146405066072629094235709/1000000000000000000000000000000000000000"
    )
    hi = Fraction(
        "11742640687119285146405066272629094235709/1000000000000000000000000000000000000000"
    )
    valid_cert = Fraction("11742640687119285146522492579501/1000000000000000000000000000000")

    # 1. Negative gap (s_cert < s*): soundness violation!
    bad_cert = Fraction("11742640687119285146300000000000/1000000000000000000000000000000")
    neg_gap = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[153, -60, 4],
        s_interval=(lo, hi),
        s_cert=bad_cert,
        reported_ub_str="11.7426406871192851",
    )
    assert neg_gap["exact_order_s_cert_vs_root"] == -1
    assert neg_gap["s_cert_ge_root"] is False
    assert neg_gap["soundness_ok"] is False

    # 2. Reducible polynomial: (4s^2 - 60s + 153)(s - 1) = 4s^3 - 64s^2 + 213s - 153
    reducible = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[-153, 213, -64, 4],
        s_interval=(lo, hi),
        s_cert=valid_cert,
        reported_ub_str="11.7426406871192852",
    )
    assert reducible["is_irreducible_over_Z"] is False
    assert reducible["soundness_ok"] is False

    # 3. Non-primitive polynomial: 2 * (4s^2 - 60s + 153)
    non_prim = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[306, -120, 8],
        s_interval=(lo, hi),
        s_cert=valid_cert,
        reported_ub_str="11.7426406871192852",
    )
    assert non_prim["is_primitive"] is False
    assert non_prim["soundness_ok"] is False

    # 4. Negative leading coefficient: -(4s^2 - 60s + 153)
    neg_lead = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[-153, 60, -4],
        s_interval=(lo, hi),
        s_cert=valid_cert,
        reported_ub_str="11.7426406871192852",
    )
    assert neg_lead["leading_positive"] is False
    assert neg_lead["soundness_ok"] is False

    # 5. Non-isolating interval (no root in [12, 13] for 4s^2 - 60s + 153)
    no_root = asm.verify_minimal_polynomial_candidate(
        n=126,
        poly_ascending=[153, -60, 4],
        s_interval=(Fraction(12), Fraction(13)),
        s_cert=valid_cert,
        reported_ub_str="11.7426406871192852",
    )
    assert no_root["source_interval_isolates"] is False
    assert no_root["soundness_ok"] is False


def test_audit_evand_exact_forms_self_contained_fixture(tmp_path: Path) -> None:
    # Build minimal fake evand checkout and fake packing root with 2 counts:
    # n=126 (in exact-side-register.json as staged-house) and n=99 (reported-only).
    evand_root = tmp_path / "evand"
    (evand_root / "search" / "exact" / "cur" / "data").mkdir(parents=True)
    (evand_root / "search" / "exact" / "minpoly" / "data").mkdir(parents=True)
    (evand_root / "search" / "exact" / "cur" / "data" / "n-126.minpoly.json.gz").write_bytes(
        b"x"
    )
    (evand_root / "search" / "exact" / "minpoly" / "data" / "n-99.minpoly.json.gz").write_bytes(
        b"x"
    )

    cur_results = [
        {
            "n": 126,
            "S": "11.7426406871192851464050661726",
            "S_poly_ascending": [153, -60, 4],
            "S_degree": 2,
            "S_interval": [
                "11742640687119285146405066072629094235709/1000000000000000000000000000000000000000",
                "11742640687119285146405066272629094235709/1000000000000000000000000000000000000000",
            ],
            "data": "cur/data/n-126.minpoly.json.gz",
        }
    ]
    exact_forms = [
        {
            "n": 99,
            "status": "exact",
            "S": "1.25992104989487316476721060728",
            "S_poly_ascending": [-2, 0, 0, 1],
            "S_degree": 3,
            "S_interval": ["1259921049/1000000000", "1259921050/1000000000"],
            "verify_exact": True,
            "lean_packs": False,
            "data": "minpoly/data/n-99.minpoly.json.gz",
        }
    ]
    (evand_root / "search" / "exact" / "cur" / "results.json").write_text(
        json.dumps(cur_results), encoding="utf-8"
    )
    (evand_root / "search" / "exact" / "exact_forms.json").write_text(
        json.dumps(exact_forms), encoding="utf-8"
    )

    packing_root = tmp_path / "packing"
    (packing_root / "frontier").mkdir(parents=True)
    s_cert_126 = "11742640687119285146522492579501/1000000000000000000000000000000"
    case_126 = {
        "packing": {
            "n": 126,
            "reported_upper_bound": {
                "value": "11.7426406871192852",
                "algebraic_degree": 1,
                "exact_form": s_cert_126,
                "minimal_polynomial": None,
                "source_key": "[Test]",
            },
            "verified_upper_bound": {
                "value": "11.7426406871192852",
                "exact_form": s_cert_126,
            },
        }
    }
    case_99 = {
        "packing": {
            "n": 99,
            "reported_upper_bound": {
                "value": "1.259921049894873164768",
                "algebraic_degree": None,
                "exact_form": None,
                "minimal_polynomial": None,
                "source_key": "[Test]",
            },
            "verified_upper_bound": {
                "value": "1.259921049894873164768",
                "exact_form": "1259921049894873164768/1000000000000000000000",
            },
        }
    }
    (packing_root / "frontier" / "n-126.md").write_text(
        f"---\n{yaml.safe_dump(case_126)}---\n# s(126)\n", encoding="utf-8"
    )
    (packing_root / "frontier" / "n-099.md").write_text(
        f"---\n{yaml.safe_dump(case_99)}---\n# s(99)\n", encoding="utf-8"
    )
    reg = {
        "entries": [
            {
                "n": 126,
                "subject": "staged-house",
                "polynomial": "4s^2-60s+153",
                "stated_by": {"results": [{"id": "T-193", "rungs": "V3/C3"}]},
                "staged": {"bead": "think-ot5c", "why": "no writer"},
            }
        ]
    }
    (packing_root / "frontier" / "exact-side-register.json").write_text(
        json.dumps(reg), encoding="utf-8"
    )

    result = asm.audit_evand_exact_forms(
        evand_root, packing_root=packing_root, counts=(126, 99)
    )
    assert result["summary"]["all_ok"] is True
    assert result["summary"]["verified_staged_in_register_count"] == 1
    assert result["summary"]["reported_only_count"] == 1
    by_n = {e["n"]: e for e in result["entries"]}
    assert by_n[126]["evidential_tier"] == "verified-staged"
    assert by_n[126]["in_exact_side_register"] is True
    assert by_n[126]["evand_data_present"] is True
    assert by_n[99]["evidential_tier"] == "reported"
    assert by_n[99]["in_exact_side_register"] is False


def test_cli_determinism(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out1 = tmp_path / "run1.json"
    out2 = tmp_path / "run2.json"

    rc1 = asm.main(["--n-min", "325", "--n-max", "365", "--json-out", str(out1), "--summary"])
    stdout1 = capsys.readouterr().out
    rc2 = asm.main(["--n-min", "325", "--n-max", "365", "--json-out", str(out2), "--summary"])
    stdout2 = capsys.readouterr().out

    assert rc1 == 0
    assert rc2 == 0
    assert out1.read_text(encoding="utf-8") == out2.read_text(encoding="utf-8")
    assert stdout1 == stdout2
    parsed = json.loads(out1.read_text(encoding="utf-8"))
    assert parsed["all_ok"] is True
    assert parsed["assembled"]["range"] == {"n_min": 325, "n_max": 365, "total": 41}
