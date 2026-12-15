"""Tests for `devtools.assemble_n1024_baselines`.

Covers exact `Q(sqrt(2))` arithmetic and builders (Friedman off-centre, Göbel
squares, Göbel strips, and corner-touching Göbel strips), `Witness/v2` export
and cross-verification against `sqpack.witness` and
`devtools.check_algebraic_witness_independent`, exact materialization and
verification of all 18 current L-border recipes, donor resolution and exact
deletion verification for all 17 monotonicity gaps, and CLI determinism and
export behavior.
"""

from __future__ import annotations

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from functools import cmp_to_key
from pathlib import Path
from typing import Any

import pytest

from cases.gobel_family import packing as gobel_family
from cases.gobel_offcentre import packing as offcentre_packing
from cases.gobel_strip import packing as gobel_strip
from devtools import assemble_n1024_baselines as baselines
from devtools import audit_n1024_sources as audit
from devtools import check_algebraic_witness_independent as alg_independent
from devtools import evand_exact_certificates as legacy
from sqpack.verify import check_unit_squares, exact_sign, separated
from sqpack.witness import (
    exact_verify,
    load_witness,
    materialize_exact_witness,
    validate_witness_document,
    witness_envelope,
)


@pytest.fixture(scope="module")
def current_bh() -> dict[int, audit.BeyondHorizonRow]:
    bh, _meta = audit.load_beyond_horizon_claims(
        baselines.ROOT / "frontier" / "source-coverage.yaml",
        n_min=baselines.DEFAULT_N_MIN,
        n_max=baselines.DEFAULT_N_MAX,
    )
    return bh


@pytest.fixture(scope="module")
def friedman_result(
    current_bh: dict[int, audit.BeyondHorizonRow],
) -> tuple[
    dict[str, Any], dict[int, tuple[list[baselines.Q2Square], baselines.Q2, dict[str, Any]]]
]:
    return baselines.assemble_friedman_offcentre(current_bh)


def test_q2_exact_arithmetic_and_ceiling_decimal() -> None:
    """Exact Q(sqrt(2)) sign, rational comparisons, and 12-place upward rounding."""
    assert baselines.q2_sign((Fraction(0), Fraction(0))) == 0
    assert baselines.q2_sign((Fraction(3), Fraction(-2))) > 0  # 3 > 2*sqrt(2)
    assert baselines.q2_sign((Fraction(7), Fraction(-5))) < 0  # 7 < 5*sqrt(2)
    # 21/2 + 13/2*sqrt(2) = 19.692388155425117... -> exact 12-place ceil is ...426
    s368 = (Fraction(21, 2), Fraction(13, 2))
    ceil12 = baselines.q2_ceiling_decimal(s368, places=12)
    assert ceil12 == "19.692388155426"
    assert baselines.q2_compare_fraction(s368, Fraction(ceil12)) < 0
    assert baselines.q2_compare_fraction(s368, Fraction(ceil12) - Fraction(1, 10**12)) > 0
    # Rational exact value rounds cleanly without overshoot
    assert baselines.q2_ceiling_decimal((Fraction(5, 2), Fraction(0)), places=4) == "2.5000"


def test_fast_q2_builders_match_reference_case_packages() -> None:
    """Fast Z[sqrt(2)] builders match the reference `cases/*` packages corner-for-corner."""
    for a, b in ((2, 3), (4, 6)):
        ref_sq, ref_side, _ = offcentre_packing.build(a, b)
        fast_sq, fast_side = baselines.build_friedman_offcentre_q2(a, b)
        assert tuple(ref_side.coeffs) == fast_side
        assert len(ref_sq) == len(fast_sq)
        for r_sq, f_sq in zip(ref_sq, fast_sq, strict=True):
            for (rx, ry), (fx, fy) in zip(r_sq, f_sq, strict=True):
                assert tuple(rx.coeffs) == fx
                assert tuple(ry.coeffs) == fy

    ref_gf_sq, ref_gf_side, _ = gobel_family.build(3, 4)
    fast_gf_sq, fast_gf_side = baselines.build_goebel_square_q2(3, 4)
    assert tuple(ref_gf_side.coeffs) == fast_gf_side
    assert len(ref_gf_sq) == len(fast_gf_sq) == 40

    ref_gs_sq, ref_gs_side, _ = gobel_strip.build(4)
    fast_gs_sq, fast_gs_side = baselines.build_goebel_strip_q2(4)
    assert tuple(ref_gs_side.coeffs) == fast_gs_side
    assert len(ref_gs_sq) == len(fast_gs_sq) == 27

    cs_sq, cs_side = baselines.build_goebel_corner_strip_q2(3)
    assert len(cs_sq) == 18
    assert cs_side == (Fraction(2), Fraction(2))
    assert baselines.verify_q2_packing_exact(cs_sq, cs_side).valid


def test_q2_verifier_negative_controls() -> None:
    """Exact Q(sqrt(2)) verifier rejects duplicates, extra column squares, and shrunk walls."""
    sqs, side = baselines.build_friedman_offcentre_q2(2, 3)
    assert baselines.verify_q2_packing_exact(sqs, side).valid

    dup = baselines.verify_q2_packing_exact([*sqs, sqs[0]], side)
    assert not dup.valid
    assert any("overlap" in msg for msg in dup.failures)

    # Extra column square stands above the top wall
    fe_sqs, fe_side, fe_field = baselines.to_field_packing(sqs, side)
    extra_fe = offcentre_packing.extra_column_square(2, fe_side, fe_field)
    extra_q2: baselines.Q2Square = [
        ((x.coeffs[0], x.coeffs[1]), (y.coeffs[0], y.coeffs[1])) for x, y in extra_fe
    ]
    overfull = baselines.verify_q2_packing_exact([*sqs, extra_q2], side)
    assert not overfull.valid
    assert any("y<=s" in msg for msg in overfull.failures)

    # Shrinking container side by 1/10^12 violates wall containment
    shrunk = baselines.verify_q2_packing_exact(sqs, (side[0] - Fraction(1, 10**12), side[1]))
    assert not shrunk.valid
    assert any("violates" in msg for msg in shrunk.failures)
    assert len(fe_sqs) == 26


def test_friedman_offcentre_enumeration_and_verification_325_1024(
    friedman_result: tuple[
        dict[str, Any], dict[int, tuple[list[baselines.Q2Square], baselines.Q2, dict[str, Any]]]
    ],
) -> None:
    """All 9 admissible Friedman off-centre packings and 5 improvements verify exactly."""
    summary, exportable = friedman_result
    assert summary["admissible_member_count"] == 9
    assert [m["n"] for m in summary["members"]] == [368, 437, 512, 543, 626, 715, 752, 849, 952]
    assert summary["all_members_verified"] is True
    assert summary["members_beating_grid"] == [368, 543, 626, 752, 849]
    assert len(summary["members_beating_goebel"]) == 9

    assert summary["improving_counts"] == [367, 368, 626, 848, 849]
    assert summary["all_improvements_verified"] is True
    assert sorted(exportable) == [367, 368, 626, 848, 849]

    by_n = {row["n"]: row for row in summary["improvements"]}
    assert by_n[368]["exact_side"] == "21/2 + 13/2*sqrt(2)"
    assert by_n[368]["prior_kind"] == "goebel_only"
    assert by_n[367]["donor_n"] == 368
    assert by_n[367]["deleted_squares"] == 1
    assert by_n[367]["delta"] > 0.011
    assert by_n[626]["exact_side"] == "27/2 + 17/2*sqrt(2)"
    assert by_n[626]["delta"] > 0.014
    assert by_n[849]["exact_side"] == "31/2 + 10*sqrt(2)"
    assert by_n[849]["delta"] > 0.014
    assert by_n[848]["donor_n"] == 849
    assert by_n[848]["deleted_squares"] == 1
    assert by_n[848]["delta"] > 0.014


def test_friedman_witness_v2_sqpack_and_independent_verifiers(
    friedman_result: tuple[
        dict[str, Any], dict[int, tuple[list[baselines.Q2Square], baselines.Q2, dict[str, Any]]]
    ],
) -> None:
    """Serialized Witness/v2 dicts pass schema, `sqpack`, and independent verifiers."""
    # Full all-pairs sqpack.witness.exact_verify on n = 26
    sqs26, side26 = baselines.build_friedman_offcentre_q2(2, 3)
    w26 = baselines.q2_to_witness_v2(
        "W-friedman-offcentre-n0026",
        sqs26,
        side26,
        source_path="packing/cases/gobel_offcentre/packing.py",
        limitations="Friedman off-centre test witness.",
    )
    validated26 = validate_witness_document(
        witness_envelope(w26),
        path=baselines.WITNESS_SCHEMA,
        fallback_schema=baselines.WITNESS_SCHEMA,
    )
    res26, rep26 = exact_verify(validated26)
    assert res26["verification_passed"] is True
    assert rep26.valid is True

    # Schema + sqpack exact materialization & verification + independent verifier at 368
    _summary, exportable = friedman_result
    sqs368, side368, _meta = exportable[368]
    w368 = baselines.q2_to_witness_v2(
        "W-friedman-offcentre-n0368",
        sqs368,
        side368,
        source_path="packing/cases/gobel_offcentre/packing.py",
        limitations="Friedman off-centre n=368 exact Q(sqrt(2)) witness.",
    )
    validated368 = validate_witness_document(
        witness_envelope(w368),
        path=baselines.WITNESS_SCHEMA,
        fallback_schema=baselines.WITNESS_SCHEMA,
    )
    fe_squares, fe_side = materialize_exact_witness(validated368)
    assert len(fe_squares) == 368
    assert check_unit_squares(fe_squares, exact_sign) == []
    # Check every corner against all 4 container walls with sqpack's exact_sign
    for sq in fe_squares:
        for px, py in sq:
            assert exact_sign(px) >= 0
            assert exact_sign(py) >= 0
            assert exact_sign(fe_side - px) >= 0
            assert exact_sign(fe_side - py) >= 0
    # Check every pair within exact centre distance sqrt(2) via sqpack.verify.separated
    centres = [
        (
            sum((p[0] for p in sq), fe_side.field.zero) / 4,
            sum((p[1] for p in sq), fe_side.field.zero) / 4,
        )
        for sq in fe_squares
    ]
    two = fe_side.field.rational(2)
    root2 = fe_side.field.alpha
    order = sorted(
        range(len(fe_squares)),
        key=cmp_to_key(lambda a, b: exact_sign(centres[a][0] - centres[b][0])),
    )
    pairs_checked = 0
    for pos, i in enumerate(order):
        cxi, cyi = centres[i]
        for j in order[pos + 1 :]:
            dx = centres[j][0] - cxi
            if exact_sign(dx - root2) >= 0:
                break
            dy = centres[j][1] - cyi
            if exact_sign(dy - root2) >= 0 or exact_sign(dy + root2) <= 0:
                continue
            if exact_sign(dx * dx + dy * dy - two) < 0:
                assert separated(fe_squares[i], fe_squares[j], exact_sign) is not None
                pairs_checked += 1
    assert pairs_checked == 697

    indep_res = alg_independent.check_witness(validated368)
    assert indep_res["verification_passed"] is True
    assert indep_res["n"] == 368


def test_goebel_only_and_all_goebel_constructions_325_1024(
    current_bh: dict[int, audit.BeyondHorizonRow],
) -> None:
    """All 27 Göbel-only counts and all 47 admissible Göbel members verify exactly."""
    summary, exportable = baselines.assemble_goebel_baselines(
        current_bh, verify_all_goebel=True
    )
    assert summary["admissible_members_total"] == 47
    assert summary["admissible_members_by_family"] == {
        "Göbel square": 19,
        "Göbel strip": 14,
        "corner-touching Göbel strip": 14,
    }
    assert summary["admissible_members_geometry_verified"] == 47
    assert summary["counts_beating_grid_total"] == 177

    assert summary["goebel_only_total"] == 27
    assert summary["goebel_only_by_family"] == {"Göbel square": 4, "Göbel strip": 23}
    assert summary["all_goebel_only_verified"] is True
    assert len(exportable) == 27
    assert all(row["proved_final"] for row in summary["goebel_only"])


def test_all_18_l_border_recipes_materialized_and_exact_verified(
    current_bh: dict[int, audit.BeyondHorizonRow],
) -> None:
    """All 18 current BH L-border recipes materialize and pass two-route exact verification."""
    summary, exportable = baselines.assemble_l_border_recipes(current_bh)
    assert summary["total_recipes"] == 18
    assert summary["verified_count"] == 18
    assert summary["all_verified"] is True
    assert summary["by_source"] == {
        "couzo-43f666c-2026-10-24": 14,
        "couzo-issue763-2026-10-23-recipes": 4,
    }
    assert summary["discrepancies"] == []
    assert summary["missing_builders"] == []
    assert summary["counts"] == [
        365,
        444,
        487,
        683,
        732,
        733,
        734,
        737,
        787,
        788,
        789,
        792,
        800,
        844,
        845,
        903,
        964,
        966,
    ]
    assert len(exportable) == 18

    # Negative controls on rational verifier using materialized n = 365 certificate
    cert365, _meta365 = exportable[365]
    dup_cert = legacy.Certificate(366, cert365.side, (*cert365.poses, cert365.poses[0]))
    assert not baselines.verify_rational_certificate_exact(dup_cert).valid
    shrunk_cert = legacy.Certificate(cert365.n, cert365.side - Fraction(1, 100), cert365.poses)
    assert not baselines.verify_rational_certificate_exact(shrunk_cert).valid


def test_monotonicity_gaps_lower_half_683_to_850(
    current_bh: dict[int, audit.BeyondHorizonRow],
    friedman_result: tuple[
        dict[str, Any], dict[int, tuple[list[baselines.Q2Square], baselines.Q2, dict[str, Any]]]
    ],
) -> None:
    """Monotonicity gaps in n = 325..850 (9 counts, including Friedman upgrades at 848/849)."""
    _fr_summary, fr_packings = friedman_result
    summary, exportable = baselines.assemble_monotonicity_gaps(
        current_bh, friedman_packings=fr_packings, n_min=325, n_max=850
    )
    assert summary["violation_count"] == 9
    assert summary["counts"] == [683, 690, 742, 743, 755, 804, 813, 848, 849]
    assert summary["all_bh_deletions_verified"] is True
    assert summary["all_best_donors_verified"] is True
    assert summary["upgraded_by_friedman_counts"] == [848, 849]
    assert sorted(exportable) == [683, 690, 742, 743, 755, 804, 813]

    by_n = {row["n"]: row for row in summary["gaps"]}
    assert by_n[848]["bh_donor"]["donor_n"] == 850
    assert by_n[848]["best_donor_with_friedman"]["donor_kind"] == "friedman_offcentre"
    assert by_n[848]["best_donor_with_friedman"]["donor_n"] == 849
    assert by_n[848]["best_donor_with_friedman"]["deleted_squares"] == 1
    assert by_n[849]["best_donor_with_friedman"]["donor_n"] == 849
    assert by_n[849]["best_donor_with_friedman"]["deleted_squares"] == 0
    assert Decimal(by_n[849]["best_donor_with_friedman"]["side_ceiling_12"]) < Decimal(
        by_n[849]["bh_donor"]["donor_bh_side"]
    )


def test_monotonicity_gaps_upper_half_851_to_1024(
    current_bh: dict[int, audit.BeyondHorizonRow],
    friedman_result: tuple[
        dict[str, Any], dict[int, tuple[list[baselines.Q2Square], baselines.Q2, dict[str, Any]]]
    ],
) -> None:
    """Monotonicity gaps in n = 851..1024 (remaining 8 of the 17 violations)."""
    _fr_summary, fr_packings = friedman_result
    summary, exportable = baselines.assemble_monotonicity_gaps(
        current_bh, friedman_packings=fr_packings, n_min=851, n_max=1024
    )
    assert summary["violation_count"] == 8
    assert summary["counts"] == [863, 908, 917, 923, 934, 969, 988, 990]
    assert summary["all_bh_deletions_verified"] is True
    assert summary["all_best_donors_verified"] is True
    assert summary["upgraded_by_friedman_counts"] == []
    assert sorted(exportable) == [863, 908, 917, 923, 934, 969, 988, 990]

    # Cross-check exact total across the full range matches audit_n1024_sources (17 = 9 + 8)
    full_mono = audit.check_bh_monotonicity(current_bh)
    assert full_mono["violation_count"] == 17
    assert full_mono["nontrivial_count"] == 14
    assert full_mono["rounding_level_count"] == 3


def test_cli_summary_json_determinism_and_witness_export(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """CLI emits summary, byte-identical JSON manifests, and schema-valid Witness/v2 files."""
    json_a = tmp_path / "manifest_a.json"
    json_b = tmp_path / "manifest_b.json"
    export_yaml_dir = tmp_path / "witnesses_yaml"
    export_json_dir = tmp_path / "witnesses_json"

    # Window 365..370 hits Friedman (367, 368), Goebel-only (369), and L-border recipe (365).
    rc_a = baselines.main(
        [
            "--n-min",
            "365",
            "--n-max",
            "370",
            "--summary",
            "--json-out",
            str(json_a),
            "--export-witnesses-dir",
            str(export_yaml_dir),
        ]
    )
    assert rc_a == 0
    stdout_a = capsys.readouterr().out
    assert "Overall exact verification: PASS" in stdout_a
    assert "Friedman off-centre Q(sqrt(2))" in stdout_a
    assert "Current BH L-border recipes: 1/1" in stdout_a

    rc_b = baselines.main(
        [
            "--n-min",
            "365",
            "--n-max",
            "370",
            "--json-out",
            str(json_b),
            "--export-witnesses-dir",
            str(export_json_dir),
            "--export-format",
            "json",
        ]
    )
    assert rc_b == 0
    assert capsys.readouterr().out == ""

    data_a = json.loads(json_a.read_text(encoding="utf-8"))
    data_b = json.loads(json_b.read_text(encoding="utf-8"))
    # Strip format-dependent export block and verify canonical JSON determinism
    data_a.pop("exported_witnesses")
    data_b.pop("exported_witnesses")
    assert json.dumps(data_a, sort_keys=True) == json.dumps(data_b, sort_keys=True)

    # Validate every exported YAML witness against witness.schema.yaml and index.json SHA-256s
    index = json.loads((export_yaml_dir / "index.json").read_text(encoding="utf-8"))
    assert index["total_witnesses"] == 4
    assert index["by_category"] == {
        "friedman_offcentre": 2,
        "goebel_only": 1,
        "l_border_recipes": 1,
    }
    for entry in index["witnesses"]:
        file_path = export_yaml_dir / entry["path"]
        assert file_path.is_file()
        assert hashlib.sha256(file_path.read_bytes()).hexdigest() == entry["sha256"]
        loaded = load_witness(file_path, fallback_schema=baselines.WITNESS_SCHEMA)
        assert loaded["id"] == entry["id"]
        assert loaded["n"] == entry["n"]

    # Also verify JSON export parses and validates cleanly
    json_index = json.loads((export_json_dir / "index.json").read_text(encoding="utf-8"))
    assert json_index["total_witnesses"] == 4
    sample_doc = json.loads(
        (export_json_dir / "friedman_offcentre" / "n-0368.json").read_text(encoding="utf-8")
    )
    validated_json = validate_witness_document(
        sample_doc,
        path=baselines.WITNESS_SCHEMA,
        fallback_schema=baselines.WITNESS_SCHEMA,
    )
    assert validated_json["n"] == 368
