"""Self-contained unit tests for ``devtools.assemble_n1024_packings``.

Never requires gitignored ``attic/`` checkouts in CI. Covers:
- Exact rational half-angle tangent unit-length identity (``ux^2 + uy^2 == 1``,
  ``ux . uy == 0`` over ``Fraction``) and minimal outward dilation.
- Schema validation and two-route exact verification (spatial and exhaustive
  ``sqpack.witness.exact_verify`` + ``check_rational_witness_independent`` /
  ``check_algebraic_witness_independent``) plus negative controls.
- Strict exact downward monotonicity tightening (1-square deletion across both
  rational and ``Q(sqrt(2))`` donors, re-verified on both routes).
- Source priority tie-breaking (``grid > exact_algebraic > exact_cert > geiserx_f64``
  ``> evand_seed``) and dual-attribution + ``claim_only_note`` metadata preservation.
- Resumable staging (full and crash-recovered) and byte-deterministic ``manifest.json``
  generation in ``tmp_path``, plus lower-bound consistency checks.
"""

from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

from devtools import assemble_n1024_baselines as baselines
from devtools import assemble_n1024_packings as ap
from devtools import evand_exact_certificates as legacy
from sqpack.witness import load_witness, validate_witness_document, witness_envelope


def _n5_tilted_poses_rad(*, center_shrink: float = 1.0) -> list[tuple[float, float, float]]:
    """Canonical 5-square tilted packing (s = 2 + sqrt(2)/2) as float64 (x, y, rad)."""
    s = 2.0 + math.sqrt(2.0) / 2.0
    mid = s / 2.0
    raw = [
        (0.5, 0.5, 0.0),
        (s - 0.5, 0.5, 0.0),
        (0.5, s - 0.5, 0.0),
        (s - 0.5, s - 0.5, 0.0),
        (mid, mid, math.pi / 4.0),
    ]
    return [
        (mid + (x - mid) * center_shrink, mid + (y - mid) * center_shrink, ang)
        for x, y, ang in raw
    ]


def test_half_angle_tangent_exact_unit_basis_identity() -> None:
    """``ux = (c, s), uy = (-s, c)`` from ``t = tan(theta/2)`` is exact orthonormal over Q."""
    angles = [0.0, 1e-16, math.pi / 4.0, 0.31415926535, 1.23456789, -0.42, 2.75]
    for theta in angles:
        t = ap.half_angle_tangent_exact(theta)
        assert isinstance(t, Fraction)
        assert t.denominator <= 10**15
        c, s = ap.basis_from_half_tangent(t)
        ux = (c, s)
        uy = (-s, c)
        assert ux[0] * ux[0] + ux[1] * ux[1] == Fraction(1)
        assert uy[0] * uy[0] + uy[1] * uy[1] == Fraction(1)
        assert ux[0] * uy[0] + ux[1] * uy[1] == Fraction(0)

    # Axis-aligned and near-axis-aligned angles snap to exact t = 0 -> basis = (1, 0)
    assert ap.half_angle_tangent_exact(0.0) == Fraction(0)
    assert ap.half_angle_tangent_exact(math.pi / 2.0) == Fraction(0)
    assert ap.basis_from_half_tangent(Fraction(0)) == (Fraction(1), Fraction(0))


def test_rational_dilation_and_both_exact_routes_on_tilted_packing() -> None:
    """Tilted non-grid packing promotes cleanly and passes both exact verification routes."""
    # Slightly shrunk poses (~1e-13 overlap) force escalation from delta=0 to delta=1e-12.
    poses = _n5_tilted_poses_rad(center_shrink=1.0 - 1e-13)
    cert, delta = ap.dilate_poses_to_certificate(5, poses)
    assert delta == Fraction(1, 10**12)
    assert cert.n == 5
    assert abs(float(cert.side) - (2.0 + math.sqrt(2.0) / 2.0)) < 1e-10

    attr = ap.Attribution(
        author="Test Author",
        source_name="Synthetic tilted test packing",
        source_url="https://example.invalid/n5",
        source_date="2026-12-09",
        evand_credit={"who": "Test Upstream", "catalog": "evand/square-packing@06d9a459"},
    )
    witness = ap.build_rational_witness_v2(
        witness_id="W-n1024-n0005",
        cert=cert,
        source_tier="evand_seed",
        attribution=attr,
        source_path="packing/tests/test_assemble_n1024_packings.py",
        limitations="Synthetic tilted test witness.",
    )

    validated = validate_witness_document(
        witness_envelope(witness),
        path=ap.WITNESS_SCHEMA,
        fallback_schema=ap.WITNESS_SCHEMA,
    )
    assert validated["representation"] == "center-basis"
    assert validated["scalar"] == {"kind": "rational"}

    # Verify on BOTH spatial exact routes AND exhaustive exact_verify / check_squares routes
    res_spatial = ap.verify_witness_two_route(witness, exhaustive=False)
    assert res_spatial.passed is True
    assert res_spatial.route1_ok is True
    assert res_spatial.route2_ok is True

    res_exhaustive = ap.verify_witness_two_route(witness, exhaustive=True)
    assert res_exhaustive.passed is True
    assert res_exhaustive.route1_ok is True
    assert res_exhaustive.route2_ok is True
    assert res_exhaustive.pairs_tested == 10

    # Negative control: shrink side slightly -> BOTH routes refuse
    bad_side = dict(witness)
    bad_side["side"] = legacy.literal(cert.side - Fraction(1, 10**9))
    bad_res = ap.verify_witness_two_route(bad_side, exhaustive=False)
    assert bad_res.passed is False
    assert bad_res.route1_ok is False
    assert bad_res.route2_ok is False

    # Negative control: duplicate square 1 over square 2 -> BOTH routes refuse
    bad_overlap = dict(witness)
    bad_sqs = [dict(sq) for sq in witness["squares"]]
    bad_sqs[1] = dict(bad_sqs[0], id=2)
    bad_overlap["squares"] = bad_sqs
    overlap_res = ap.verify_witness_two_route(bad_overlap, exhaustive=False)
    assert overlap_res.passed is False
    assert overlap_res.route1_ok is False
    assert overlap_res.route2_ok is False


def test_algebraic_q2_witness_passes_both_exact_routes() -> None:
    """Friedman off-centre Q(sqrt(2)) witness passes sqpack and independent algebraic routes."""
    sqs26, side26 = baselines.build_friedman_offcentre_q2(2, 3)
    attr = ap.Attribution(
        author="Erich Friedman",
        source_name="Friedman off-centre Q(sqrt(2)) family",
        source_url="https://erich-friedman.github.io/packing/squinsqu/",
        source_date="1998",
    )
    witness = ap.build_algebraic_witness_v2(
        witness_id="W-n1024-n0026",
        squares=sqs26,
        side=side26,
        source_tier="friedman_offcentre",
        attribution=attr,
        source_path="packing/cases/gobel_offcentre/packing.py",
        limitations="Friedman off-centre n=26 exact test witness.",
    )
    res = ap.verify_witness_two_route(witness)
    assert res.passed is True
    assert res.route1_ok is True
    assert res.route2_ok is True
    assert res.field == "Q(sqrt(2))"


def test_monotonicity_deletion_tightening_rational_and_algebraic(tmp_path: Path) -> None:
    """Downward sweep replaces side(n) > side(n+1) with verified 1-square deletion."""
    # Case 1: Rational donor at n=6 (tilted n=5 + 1 extra? Use grid n=9 vs bloated n=8).
    # Build valid 5-square tilted rational packing (side ~2.7071) at n=5, and an intentionally
    # bloated 4-square grid packing (side = 3 > 2.7071) at n=4 -> n=4 must tighten from n=5.
    poses5 = _n5_tilted_poses_rad(center_shrink=1.0 + 1e-10)
    cert5, _delta = ap.dilate_poses_to_certificate(5, poses5)
    assert cert5.side < Fraction(3)

    bloated_poses4 = tuple(
        legacy.Pose(
            Fraction(i % 2) + Fraction(1, 2), Fraction(i // 2) + Fraction(1, 2), Fraction(0)
        )
        for i in range(4)
    )
    cert4_bloated = legacy.Certificate(4, Fraction(3), bloated_poses4)

    attr4 = ap.Attribution(
        author="Bloated Author",
        source_name="Bloated n=4",
        evand_credit={"who": "Original n=4 credit"},
    )
    attr5 = ap.Attribution(
        author="Tilted Donor Author",
        source_name="Tilted n=5 donor",
        source_url="https://example.invalid/n5",
        source_date="2026-12-01",
    )
    w4 = ap.build_rational_witness_v2(
        witness_id="W-n1024-n0004",
        cert=cert4_bloated,
        source_tier="grid",
        attribution=attr4,
        source_path="packing/tests/test_assemble_n1024_packings.py",
        limitations="Intentionally loose n=4 witness for monotonicity test.",
    )
    w5 = ap.build_rational_witness_v2(
        witness_id="W-n1024-n0005",
        cert=cert5,
        source_tier="evand_seed",
        attribution=attr5,
        source_path="packing/tests/test_assemble_n1024_packings.py",
        limitations="Tilted n=5 donor witness.",
    )
    r4 = ap.verify_witness_two_route(w4)
    r5 = ap.verify_witness_two_route(w5)
    assert r4.passed
    assert r5.passed

    sha4 = ap.write_witness_yaml(tmp_path / "n-0004.yaml", w4)
    sha5 = ap.write_witness_yaml(tmp_path / "n-0005.yaml", w5)
    entries: dict[int, dict[str, Any]] = {
        4: ap.manifest_entry_from_witness(
            n=4,
            witness=w4,
            verify_res=r4,
            source_tier="grid",
            attribution=attr4,
            evand_ref=2.0,
            sha256_hex=sha4,
        ),
        5: ap.manifest_entry_from_witness(
            n=5,
            witness=w5,
            verify_res=r5,
            source_tier="evand_seed",
            attribution=attr5,
            evand_ref=float(cert5.side),
            sha256_hex=sha5,
        ),
    }

    deletions = ap.enforce_monotonicity_sweep(entries, tmp_path, counts=[4, 5])
    assert len(deletions) == 1
    assert deletions[0]["n"] == 4
    assert deletions[0]["derived_by_deletion_from"] == 5
    assert deletions[0]["improvement"] > 0.29

    assert entries[4]["derived_by_deletion_from"] == 5
    assert entries[4]["side_exact"] == entries[5]["side_exact"]
    assert entries[4]["route1_ok"] is True
    assert entries[4]["route2_ok"] is True
    assert entries[4]["author"] == "Tilted Donor Author"
    assert entries[4]["evand_credit"] == {"who": "Original n=4 credit"}

    reloaded = load_witness(tmp_path / "n-0004.yaml", fallback_schema=ap.WITNESS_SCHEMA)
    assert reloaded["n"] == 4
    assert len(reloaded["squares"]) == 4
    assert reloaded["certificate"]["derived_by_deletion_from"] == 5
    assert ap.verify_witness_two_route(reloaded, exhaustive=True).passed is True

    # Case 2: Algebraic Q(sqrt(2)) donor (n=26 Friedman off-centre, side=7/2+3/2*sqrt(2)~5.6213)
    # tightens a bloated rational packing (n=25, side=6) via exact cross-field comparison.
    alg_dir = tmp_path / "cross_field"
    sqs26, side26 = baselines.build_friedman_offcentre_q2(2, 3)
    w26 = ap.build_algebraic_witness_v2(
        witness_id="W-n1024-n0026",
        squares=sqs26,
        side=side26,
        source_tier="friedman_offcentre",
        attribution=ap.Attribution(author="Erich Friedman", source_name="Friedman off-centre"),
        source_path="packing/cases/gobel_offcentre/packing.py",
        limitations="Friedman off-centre donor n=26.",
    )
    cert25_base = ap.build_canonical_grid_certificate(25)
    cert25 = legacy.Certificate(25, Fraction(6), cert25_base.poses)
    w25 = ap.build_rational_witness_v2(
        witness_id="W-n1024-n0025",
        cert=cert25,
        source_tier="grid",
        attribution=ap.Attribution(author="Grid", source_name="Bloated n=25"),
        source_path="packing/devtools/assemble_n1024_packings.py",
        limitations="Bloated rational n=25 witness for cross-field monotonicity test.",
    )
    r25 = ap.verify_witness_two_route(w25)
    r26 = ap.verify_witness_two_route(w26)
    assert r25.passed
    assert r26.passed
    sha25 = ap.write_witness_yaml(alg_dir / "n-0025.yaml", w25)
    sha26 = ap.write_witness_yaml(alg_dir / "n-0026.yaml", w26)
    cross_entries: dict[int, dict[str, Any]] = {
        25: ap.manifest_entry_from_witness(
            n=25,
            witness=w25,
            verify_res=r25,
            source_tier="grid",
            attribution=ap.Attribution(author="Grid", source_name="Integer grid"),
            evand_ref=5.0,
            sha256_hex=sha25,
        ),
        26: ap.manifest_entry_from_witness(
            n=26,
            witness=w26,
            verify_res=r26,
            source_tier="friedman_offcentre",
            attribution=ap.Attribution(
                author="Erich Friedman", source_name="Friedman off-centre"
            ),
            evand_ref=ap.q2_to_float(side26),
            sha256_hex=sha26,
        ),
    }
    cross_dels = ap.enforce_monotonicity_sweep(cross_entries, alg_dir, counts=[25, 26])
    assert len(cross_dels) == 1
    assert cross_dels[0]["n"] == 25
    assert cross_entries[25]["kind"] == "algebraic-number-field"
    assert cross_entries[25]["derived_by_deletion_from"] == 26
    assert cross_entries[25]["route1_ok"] is True
    assert cross_entries[25]["route2_ok"] is True


def test_source_priority_tie_breaking_and_dual_attribution() -> None:
    """Tie-breaking follows grid > algebraic > cert > geiserx > evand within 1e-8."""
    ev_credit = {
        "who": "Upstream Author",
        "src": "Kaggle notebook",
        "date": "2026-11-20",
        "catalog": "evand/square-packing@06d9a459",
    }

    def _cand(
        tier: ap.SourceTier,
        side: float,
        *,
        exact_q: Fraction | None = None,
        exact_q2: ap.Q2 | None = None,
        claim_note: str | None = None,
    ) -> ap.CandidateSource:
        return ap.CandidateSource(
            n=400,
            tier=tier,
            side_float=side,
            side_exact_q=exact_q,
            side_exact_q2=exact_q2,
            attribution=ap.Attribution(
                author=f"author-{tier}",
                source_name=f"source-{tier}",
                source_url=f"https://example.invalid/{tier}",
                source_date="2026-12-01",
                evand_credit=ev_credit,
                claim_only_note=claim_note,
            ),
        )

    # 1. All tiers tying within 1e-8 -> grid wins
    tie_all = [
        _cand("evand_seed", 20.0 - 5e-9),
        _cand("geiserx_f64", 20.0 - 4e-9),
        _cand("franciscouzo_cert", 20.0 - 3e-9, exact_q=Fraction(20)),
        _cand("goebel", 20.0, exact_q2=(Fraction(20), Fraction(0))),
        _cand("grid", 20.0, exact_q=Fraction(20), claim_note="claim-only note"),
    ]
    w_grid = ap.select_best_candidate(tie_all)
    assert w_grid.tier == "grid"
    assert w_grid.attribution.claim_only_note == "claim-only note"
    assert w_grid.attribution.evand_credit == ev_credit

    # 2. Algebraic beats exact_cert, geiserx, and evand within 1e-8
    tie_alg = [
        _cand("evand_seed", 19.692388155425),
        _cand("geiserx_f64", 19.692388155426),
        _cand("franciscouzo_cert", 19.692388155427, exact_q=Fraction("19.692388155427")),
        _cand("goebel", 19.707106781187, exact_q2=(Fraction(19), Fraction(1, 2))),
        _cand(
            "friedman_offcentre",
            19.69238815542512,
            exact_q2=(Fraction(21, 2), Fraction(13, 2)),
        ),
    ]
    assert ap.select_best_candidate(tie_alg).tier == "friedman_offcentre"

    # 3. Exact cert beats geiserx and evand within 1e-8; smallest exact cert wins inside tier
    tie_cert = [
        _cand("evand_seed", 18.786944252065),
        _cand("geiserx_f64", 18.786944252700),
        _cand("franciscouzo_cert", 18.786944255000, exact_q=Fraction("18.786944255")),
        _cand("in_repo_cert", 18.786944251906, exact_q=Fraction("18.786944251906")),
    ]
    assert ap.select_best_candidate(tie_cert).tier == "in_repo_cert"

    # 4. Equal exact side between in_repo_cert and franciscouzo_cert prefers franciscouzo credit
    equal_certs = [
        _cand("in_repo_cert", 18.5, exact_q=Fraction(37, 2)),
        _cand("franciscouzo_cert", 18.5, exact_q=Fraction(37, 2)),
    ]
    assert ap.select_best_candidate(equal_certs).tier == "franciscouzo_cert"

    # 5. geiserx_f64 beats evand_seed within 1e-8; evand_seed wins if strictly better by > 1e-8
    assert (
        ap.select_best_candidate(
            [_cand("evand_seed", 18.5995354647), _cand("geiserx_f64", 18.5995354671)]
        ).tier
        == "geiserx_f64"
    )
    assert (
        ap.select_best_candidate(
            [_cand("evand_seed", 18.5995300000), _cand("geiserx_f64", 18.5995354671)]
        ).tier
        == "evand_seed"
    )


def test_resumable_staging_and_deterministic_manifest(tmp_path: Path) -> None:
    """Resumable staging writes valid Witness/v2 files and byte-deterministic manifest.json."""
    mock_attic = tmp_path / "attic"
    evand_data = mock_attic / "evand-square-packing" / "site" / "www" / "data"
    evand_data.mkdir(parents=True)
    # Build a minimal frontier.json for counts 5, 6, 9, 10 (all resolved by grid or Göbel!).
    cells = [
        {
            "n": 5,
            "k": 3,
            "s": 2.0 + math.sqrt(2.0) / 2.0,
            "st": "match",
            "cr": {"who": "Frits Göbel", "src": "Ellsworth", "date": "1979"},
        },
        {
            "n": 6,
            "k": 3,
            "s": 3.0,
            "st": "claim-only",
            "claim": {"s": 2.999, "team": "TestTeam", "date": "2026-11-15"},
        },
        {"n": 9, "k": 3, "s": 3.0, "st": "grid"},
        {
            "n": 10,
            "k": 4,
            "s": 3.0 + math.sqrt(2.0) / 2.0,
            "st": "match",
            "cr": {"who": "Frits Göbel", "src": "Ellsworth", "date": "1979"},
        },
    ]
    (evand_data / "frontier.json").write_text(
        json.dumps({"meta": {"nmax": 10}, "cells": cells}), encoding="utf-8"
    )
    (evand_data / "frontier.bin").write_bytes(b"")

    out_dir = tmp_path / "staging"
    manifest1 = ap.assemble_packings(
        output_dir=out_dir,
        packing_root=tmp_path / "empty_packing",
        attic_dir=mock_attic,
        counts=[5, 6, 9, 10],
        workers=1,
        resume=False,
    )
    manifest_path = out_dir / "manifest.json"
    bytes1 = manifest_path.read_bytes()

    assert manifest1["all_verified"] is True
    assert manifest1["verified_both_routes"] == 4
    assert manifest1["monotonicity_violations"] == 0
    assert manifest1["lower_bound_contradictions_count"] == 0
    assert manifest1["by_source_tier"] == {"goebel": 2, "grid": 2}

    by_n = {row["n"]: row for row in manifest1["entries"]}
    assert by_n[6]["claim_only_note"] is not None
    assert "TestTeam" in by_n[6]["claim_only_note"]
    assert by_n[5]["kind"] == "algebraic-number-field"
    assert by_n[9]["kind"] == "rational"
    assert by_n[9]["side_exact"] == "3"

    required_keys = {
        "n",
        "side_exact",
        "side_float",
        "kind",
        "source_tier",
        "author",
        "source_name",
        "source_url",
        "source_date",
        "evand_ref",
        "route1_ok",
        "route2_ok",
        "delta_vs_evand",
        "sha256",
        "derived_by_deletion_from",
    }
    for n in (5, 6, 9, 10):
        row = by_n[n]
        assert required_keys <= set(row)
        wpath = out_dir / f"n-{n:04d}.yaml"
        assert wpath.is_file()
        assert hashlib.sha256(wpath.read_bytes()).hexdigest() == row["sha256"]
        loaded = load_witness(wpath, fallback_schema=ap.WITNESS_SCHEMA)
        assert loaded["n"] == n

    # Resume run: witness files untouched and manifest.json byte-identical
    mtimes_before = {n: (out_dir / f"n-{n:04d}.yaml").stat().st_mtime_ns for n in (5, 6, 9, 10)}
    manifest2 = ap.assemble_packings(
        output_dir=out_dir,
        packing_root=tmp_path / "empty_packing",
        attic_dir=mock_attic,
        counts=[5, 6, 9, 10],
        workers=1,
        resume=True,
    )
    assert manifest_path.read_bytes() == bytes1
    assert manifest2 == manifest1
    mtimes_after = {n: (out_dir / f"n-{n:04d}.yaml").stat().st_mtime_ns for n in (5, 6, 9, 10)}
    assert mtimes_after == mtimes_before

    # Crash-recovery resume (manifest deleted, witness YAMLs intact) -> identical manifest
    manifest_path.unlink()
    ap.assemble_packings(
        output_dir=out_dir,
        packing_root=tmp_path / "empty_packing",
        attic_dir=mock_attic,
        counts=[5, 6, 9, 10],
        workers=1,
        resume=True,
    )
    assert manifest_path.read_bytes() == bytes1


def test_lower_bound_contradiction_detection(tmp_path: Path) -> None:
    """Lower-bound check catches an impossible upper bound strictly below s(9) = 3."""
    bad_cert = legacy.Certificate(
        9,
        Fraction(5, 2),  # 2.5 < 3 = proved lower bound for n=9
        ap.build_canonical_grid_certificate(9).poses,
    )
    w9 = ap.build_rational_witness_v2(
        witness_id="W-n1024-n0009",
        cert=bad_cert,
        source_tier="grid",
        attribution=ap.Attribution(author="Test", source_name="Synthetic"),
        source_path="packing/tests/test_assemble_n1024_packings.py",
        limitations="Synthetic impossible side for lower-bound check.",
    )
    ap.write_witness_yaml(tmp_path / "n-0009.yaml", w9)
    entries = {9: {"n": 9, "side_exact": "5/2"}}
    contradictions = ap.check_lower_bound_consistency(entries, tmp_path, counts=[9])
    assert len(contradictions) == 2
    assert {item["lane"] for item in contradictions} == {
        "verified_lower_bound",
        "reported_lower_bound",
    }
    with pytest.raises(ValueError, match="cannot select from an empty candidate list"):
        ap.select_best_candidate([])
