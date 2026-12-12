"""Unit tests for `devtools.audit_n1024_sources`.

Covers exact-family and universal lower-bound formulas, Friedman's off-centre
construction table, monotonicity detection, `frontier.bin` validation, synthetic
end-to-end fixtures (including mock `evand/square-packing` trees so CI never
depends on `attic/evand-square-packing`), CLI outputs, and a live repository
audit without `--evand-root`.
"""

from __future__ import annotations

import json
import math
import struct
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
import yaml

from devtools import audit_n1024_sources as audit


def _write_case(
    frontier_dir: Path,
    *,
    n: int,
    ub_value: str,
    status: str = "open",
    reported_status: str = "open",
    exact_form: str | None = None,
    algebraic_degree: int | None = None,
    minimal_polynomial: Any = None,
    reported_lb: str | None = None,
    reported_lb_source: str | None = None,
    verified_lb: str | None = None,
) -> None:
    payload = {
        "title": f"s({n}) — test case",
        "packing": {
            "n": n,
            "status": status,
            "reported_status": reported_status,
            "reported_upper_bound": {
                "value": ub_value,
                "exact_form": exact_form,
                "algebraic_degree": algebraic_degree,
                "minimal_polynomial": minimal_polynomial,
                "construction_method": "test",
                "source_key": "[Test]",
            },
            "verified_upper_bound": {"value": ub_value},
            "reported_lower_bound": (
                {"value": reported_lb, "kind": "counting", "source_key": reported_lb_source}
                if reported_lb is not None
                else None
            ),
            "verified_lower_bound": (
                {"value": verified_lb} if verified_lb is not None else None
            ),
        },
    }
    front = yaml.safe_dump(payload, sort_keys=False)
    (frontier_dir / f"n-{n:03d}.md").write_text(
        f"---\n{front}---\n# s({n})\n",
        encoding="utf-8",
    )


def _write_frontier_bin(
    path: Path, packed_cells: list[tuple[int, int]], *, bad_nan: bool = False
) -> None:
    """Write a little-endian float32 x,y,angle + uint8 r,g,b frontier.bin payload."""
    total_squares = sum(n for _, n in packed_cells)
    floats = bytearray()
    colors = bytearray()
    for idx in range(total_squares):
        x = float("nan") if (bad_nan and idx == 0) else 0.5
        floats.extend(struct.pack("<fff", x, 0.5, 0.0))
        colors.extend(bytes((37, 114, 96)))
    path.write_bytes(bytes(floats) + bytes(colors))


def _build_synthetic_workspace(tmp_path: Path) -> tuple[Path, Path]:
    """Build a self-contained packing root and mock evand checkout for n = 1..370."""
    packing_root = tmp_path / "packing"
    frontier_dir = packing_root / "frontier"
    frontier_dir.mkdir(parents=True)

    # Create representative cases inside 1..324.
    _write_case(
        frontier_dir,
        n=1,
        ub_value="1.0",
        status="proved",
        reported_status="proved",
        exact_form="1",
        algebraic_degree=1,
        reported_lb="1.0",
        verified_lb="1.0",
    )
    _write_case(
        frontier_dir,
        n=106,
        ub_value="10.61234567890123",
        exact_form=None,
        algebraic_degree=None,
        reported_lb="10.45",
        reported_lb_source="[wand125 closed form 2026-10-14]",
        verified_lb="10.31",
    )
    _write_case(
        frontier_dir,
        n=117,
        ub_value="11.0",
        status="open",
        reported_status="proved",
        exact_form="11",
        algebraic_degree=1,
        reported_lb="11.0",
        reported_lb_source="[EvanDaniel k2m4]",
        verified_lb="10.8561575886",
    )
    _write_case(
        frontier_dir,
        n=126,
        ub_value="11.742640687119285",
        exact_form="11742640687119285/1000000000000000",
        algebraic_degree=1,
        reported_lb="11.30",
        reported_lb_source="[Test]",
        verified_lb="11.20",
    )
    _write_case(
        frontier_dir,
        n=301,
        ub_value="17.83456789012345",
        exact_form=None,
        algebraic_degree=None,
        reported_lb="17.40",
        reported_lb_source="[Test]",
        verified_lb="17.35",
    )

    # Beyond-horizon claims in 325..370:
    # - 325: tied with evand
    # - 326: improved by evand
    # - 327: BH better than evand
    # - 328: monotonicity violation (larger than 329)
    # - 329: smaller than 328
    # - 367: worse than Friedman off-centre at 368 (19.692388...)
    # - 369: above-classical-construction (not current)
    coverage = {
        "last_reviewed": "2026-12-08",
        "beyond_horizon_claims": [
            {
                "n": 325,
                "source_id": "src-a",
                "claim": "upper-bound",
                "value": "18.535533905933",
                "assurance": "reported",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 326,
                "source_id": "src-a",
                "claim": "upper-bound",
                "value": "18.560000000000",
                "assurance": "reported",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 326,
                "source_id": "src-old",
                "claim": "upper-bound",
                "value": "18.610000000000",
                "assurance": "reported",
                "disposition": "superseded",
                "superseded_by": "src-a",
            },
            {
                "n": 327,
                "source_id": "src-b",
                "claim": "upper-bound",
                "value": "18.570000000000",
                "assurance": "verified",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 328,
                "source_id": "src-a",
                "claim": "upper-bound",
                "value": "18.620000000000",
                "assurance": "reported",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 329,
                "source_id": "src-b",
                "claim": "upper-bound",
                "value": "18.610000000000",
                "assurance": "verified",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 367,
                "source_id": "src-a",
                "claim": "upper-bound",
                "value": "19.704232790737",
                "assurance": "reported",
                "disposition": "tracked-outside-case-corpus",
            },
            {
                "n": 369,
                "source_id": "src-old",
                "claim": "upper-bound",
                "value": "19.740417287556",
                "assurance": "reported",
                "disposition": "above-classical-construction",
                "construction": "19 + 1/2*sqrt(2)",
            },
        ],
    }
    (frontier_dir / "source-coverage.yaml").write_text(
        yaml.safe_dump(coverage, sort_keys=False),
        encoding="utf-8",
    )

    # Mock evand checkout
    evand_root = tmp_path / "evand"
    www_data = evand_root / "site" / "www" / "data"
    www_data.mkdir(parents=True)
    exact_dir = evand_root / "search" / "exact"
    cur_data_dir = exact_dir / "cur" / "data"
    cur_data_dir.mkdir(parents=True)

    # Seven non-grid cells covering tie, improved, bh_better, and all four evand-new
    # subcategories.
    packed_specs: dict[int, tuple[float, str, dict[str, Any], dict[str, Any] | None]] = {
        325: (
            18.535533905932738,
            "match",
            {"who": "AuthorA", "src": "GitHub", "url": "https://example.org/a"},
            None,
        ),
        326: (
            18.550000000000,
            "behind",
            {
                "who": "AuthorB",
                "src": "Kaggle competition notebook",
                "url": "https://example.org/b",
            },
            {"s": 18.545, "team": "TeamOne", "date": "2026-12-01"},
        ),
        327: (
            18.580000000000,
            "match",
            {
                "who": "AuthorB",
                "src": "Kaggle competition notebook",
                "url": "https://example.org/b",
            },
            None,
        ),
        331: (
            18.707106781186548,
            "match",
            {
                "who": "Frits Göbel",
                "src": "Ellsworth's catalogue",
                "url": "https://example.org/k",
            },
            None,
        ),
        345: (
            18.995000000000,
            "behind",
            {
                "who": "AuthorC",
                "src": "Kaggle competition notebook",
                "url": "https://example.org/c",
            },
            {"s": 18.991, "team": "TeamTwo", "date": "2026-12-02"},
        ),
        368: (
            19.69238815542512,
            "match",
            {"who": "AuthorA", "src": "GitHub", "url": "https://example.org/a"},
            None,
        ),
        369: (
            19.695000000000,
            "match",
            {
                "who": "AuthorC",
                "src": "Kaggle competition notebook",
                "url": "https://example.org/c",
            },
            None,
        ),
    }

    cells: list[dict[str, Any]] = []
    # Add representative n <= 324 cells
    for n, s_val, st in (
        (106, 10.61234567890123, "match"),
        (117, 11.0, "grid"),
        (126, 11.742640687119285, "behind"),
        (301, 17.83456789012345, "match"),
    ):
        k = audit.ceil_sqrt(n)
        cell: dict[str, Any] = {"n": n, "k": k, "c": k * k - n, "s": s_val, "st": st}
        if st == "behind":
            cell["claim"] = {"s": s_val - 0.001, "team": "TeamBelow", "date": "2026-12-01"}
            cell["gap"] = 0.001
        cells.append(cell)

    offset = 0
    packed_layout: list[tuple[int, int]] = []
    for n in range(325, 371):
        k = audit.ceil_sqrt(n)
        c = k * k - n
        if n in packed_specs:
            s_val, st, cr, claim = packed_specs[n]
            cell = {"n": n, "k": k, "c": c, "s": s_val, "st": st, "cr": cr, "off": offset}
            if claim is not None:
                cell["claim"] = claim
                cell["gap"] = s_val - float(claim["s"])
            cells.append(cell)
            packed_layout.append((offset, n))
            offset += n
        elif n == 350:
            cells.append(
                {
                    "n": n,
                    "k": k,
                    "c": c,
                    "s": float(k),
                    "st": "claim-only",
                    "claim": {"s": 18.999, "team": "TeamClaim", "date": "2026-12-03"},
                }
            )
        else:
            cells.append({"n": n, "k": k, "c": c, "s": float(k), "st": "grid"})

    _write_frontier_bin(www_data / "frontier.bin", packed_layout)
    frontier_json = {
        "meta": {
            "built": "2026-12-05",
            "nmax": 370,
            "tol": 1e-8,
            "bin": {"file": "frontier.bin", "squares": offset},
        },
        "cells": cells,
    }
    (www_data / "frontier.json").write_text(json.dumps(frontier_json), encoding="utf-8")

    # index.json (with one older record at 106 and one >324 record at 626)
    index_json = {
        "records": {
            "1": {"n": 1, "s_dec": "1", "best_s": "1.0"},
            "106": {"n": 106, "s_dec": "10.620000000000", "best_s": "10.620000000000"},
            "626": {"n": 626, "s_dec": "25.52081528017130", "best_s": "25.52081528017130"},
        },
        "files": {},
        "checks": {},
    }
    (www_data / "index.json").write_text(json.dumps(index_json), encoding="utf-8")

    # lower_bounds.json (106 repo higher; 117 evand higher than verified, tied with reported)
    lower_bounds_json = {
        "meta": {"updated": "2026-10-17"},
        "sources": {},
        "1": {"best": {"value": 1.0, "source": "trivial-square"}},
        "106": {"best": {"value": 10.31, "source": "Karakus2026"}},
        "117": {"best": {"value": 11.0, "source": "EvanDaniel2026"}},
        "126": {"best": {"value": 11.20, "source": "Karakus2026"}},
        "301": {"best": {"value": 17.35, "source": "Karakus2026"}},
    }
    (www_data / "lower_bounds.json").write_text(json.dumps(lower_bounds_json), encoding="utf-8")

    # exact_forms.json and cur/results.json
    exact_forms = [
        {"n": 1, "status": "exact", "S": "1.0", "S_degree": 1, "lean_packs": True},
        {
            "n": 106,
            "status": "exact",
            "S": "10.61234567890123",
            "S_degree": 32,
            "lean_packs": False,
        },
        {"n": 117, "status": "exact", "S": "11.0", "S_degree": 1, "lean_packs": True},
        {"n": 126, "status": "open", "S": "11.742640687119285"},
        {"n": 301, "status": "open", "S": "17.83456789012345"},
    ]
    (exact_dir / "exact_forms.json").write_text(json.dumps(exact_forms), encoding="utf-8")

    cur_results = [
        {
            "n": 126,
            "S": "11.742640687119285",
            "S_degree": 2,
            "status": "new (open on 10-07)",
        },
        {
            "n": 301,
            "S": "17.83456789012345",
            "S_degree": 4,
            "status": "new (open on 10-07)",
        },
    ]
    (exact_dir / "cur" / "results.json").write_text(json.dumps(cur_results), encoding="utf-8")
    (exact_dir / "cur" / "crosscheck.json").write_text(
        json.dumps([{"n": 126}, {"n": 301}]),
        encoding="utf-8",
    )
    (cur_data_dir / "n-126.minpoly.json.gz").write_bytes(b"")
    (cur_data_dir / "n-301.minpoly.json.gz").write_bytes(b"")

    return packing_root, evand_root


@pytest.mark.parametrize(
    ("n", "expected_id", "expected_status"),
    [
        (1, "trivial-k2", "verified"),
        (361, "trivial-k2", "verified"),
        (3, None, None),  # T-084 starts at k >= 3 (n = 8)
        (8, "T-084", "verified"),
        (360, "T-084", "verified"),
        (2, "T-086", "verified"),
        (359, "T-086", "verified"),
        (22, None, None),  # T-064 starts at k >= 6 (n = 33)
        (33, "T-064", "verified"),
        (358, "T-064", "verified"),
        (12, None, None),  # T-081 starts at k >= 5 (n = 21)
        (21, "T-081", "reported"),
        (357, "T-081", "reported"),
        (31, None, None),  # T-298 starts at k >= 7 (n = 44)
        (44, "T-298", "reported"),
        (356, "T-298", "reported"),
        (355, None, None),
    ],
)
def test_exact_family_thresholds(
    n: int, expected_id: str | None, expected_status: str | None
) -> None:
    match = audit.exact_family_for(n)
    if expected_id is None:
        assert match is None
    else:
        assert match is not None
        assert match.theorem_id == expected_id
        assert match.status == expected_status
        assert match.side == audit.ceil_sqrt(n)


def test_karakus_t083_and_hosono_t180_bounds() -> None:
    assert audit.karakus_t083_lower_bound(7) is None
    assert audit.karakus_t083_lower_bound(9) is None
    lb_360 = audit.karakus_t083_lower_bound(360)
    assert lb_360 is not None
    assert lb_360 == Decimal(19)
    lb_350 = audit.karakus_t083_lower_bound(350)
    assert lb_350 is not None
    assert Decimal(18) < lb_350 < Decimal(19)

    # Synthetic single-interval T-180 check + graceful None handling
    assert audit.hosono_t180_lower_bound(350, None) is None
    assert audit.hosono_t180_lower_bound(48, ()) is None
    assert audit.hosono_t180_lower_bound(64, ()) is None
    iv = audit.T180Interval(
        index=1,
        d0=Fraction(0),
        d1=Fraction(1),
        alpha=Fraction(1, 2),
        beta=Fraction(1, 4),
    )
    res = audit.hosono_t180_lower_bound(50, [iv])
    assert res is not None
    val, idx = res
    assert idx == 1
    assert val > Decimal(7)


def test_friedman_offcentre_table_members_and_deletion() -> None:
    table = audit.build_friedman_offcentre_table(900)
    for n, expected_p, expected_q, expected_from in (
        (11, Fraction(5, 2), Fraction(1), 11),
        (26, Fraction(7, 2), Fraction(3, 2), 26),
        (85, Fraction(11, 2), Fraction(3), 85),
        (367, Fraction(21, 2), Fraction(13, 2), 368),
        (368, Fraction(21, 2), Fraction(13, 2), 368),
        (626, Fraction(27, 2), Fraction(17, 2), 626),
        (849, Fraction(31, 2), Fraction(10), 849),
    ):
        form = table[n]
        assert form is not None
        assert (form.p, form.q, form.count) == (expected_p, expected_q, expected_from)


def test_bh_monotonicity_classification() -> None:
    empty = audit.check_bh_monotonicity({})
    assert empty["violation_count"] == 0

    rows = {
        400: audit.BeyondHorizonRow(
            400,
            "s1",
            "upper-bound",
            Decimal("20.50"),
            "20.50",
            "reported",
            "tracked-outside-case-corpus",
            None,
        ),
        401: audit.BeyondHorizonRow(
            401,
            "s2",
            "upper-bound",
            Decimal("20.49"),
            "20.49",
            "verified",
            "tracked-outside-case-corpus",
            None,
        ),
        402: audit.BeyondHorizonRow(
            402,
            "s1",
            "upper-bound",
            Decimal("20.600000000005"),
            "20.600000000005",
            "reported",
            "tracked-outside-case-corpus",
            None,
        ),
        403: audit.BeyondHorizonRow(
            403,
            "s2",
            "upper-bound",
            Decimal("20.600000000000"),
            "20.600000000000",
            "reported",
            "tracked-outside-case-corpus",
            None,
        ),
    }
    res = audit.check_bh_monotonicity(rows)
    assert res["checked_rows"] == 4
    assert res["violation_count"] == 2
    assert res["nontrivial_count"] == 1
    assert res["rounding_level_count"] == 1
    by_n = {v["n"]: v for v in res["violations"]}
    assert by_n[400]["witness_n"] == 401
    assert by_n[400]["nontrivial"] is True
    assert by_n[402]["witness_n"] == 403
    assert by_n[402]["nontrivial"] is False


def test_validate_frontier_bin_refusals(tmp_path: Path) -> None:
    evand_root = tmp_path / "evand"
    data_dir = evand_root / "site" / "www" / "data"
    data_dir.mkdir(parents=True)
    meta = {
        "meta": {"bin": {"file": "frontier.bin", "squares": 5}},
        "cells": [{"n": 5, "off": 0}],
    }

    # Missing file
    missing = audit.validate_frontier_bin(evand_root, meta)
    assert missing["present"] is False
    assert missing["valid"] is False

    # Wrong byte length
    (data_dir / "frontier.bin").write_bytes(b"\x00" * 10)
    wrong_len = audit.validate_frontier_bin(evand_root, meta)
    assert wrong_len["present"] is True
    assert wrong_len["valid"] is False
    assert any("byte length" in err for err in wrong_len["errors"])

    # NaN coordinate
    _write_frontier_bin(data_dir / "frontier.bin", [(0, 5)], bad_nan=True)
    nan_check = audit.validate_frontier_bin(evand_root, meta)
    assert nan_check["valid"] is False
    assert nan_check["non_finite_floats"] == 1

    # Offset gap
    _write_frontier_bin(data_dir / "frontier.bin", [(0, 5)])
    gap_meta = {
        "meta": {"bin": {"file": "frontier.bin", "squares": 5}},
        "cells": [{"n": 2, "off": 0}, {"n": 3, "off": 3}],
    }
    gap_check = audit.validate_frontier_bin(evand_root, gap_meta)
    assert gap_check["valid"] is False
    assert gap_check["contiguous_offsets"] is False


def test_synthetic_end_to_end_with_evand_and_cli(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    packing_root, evand_root = _build_synthetic_workspace(tmp_path)
    json_out = tmp_path / "out" / "audit.json"
    md_out = tmp_path / "out" / "audit.md"

    rc = audit.main(
        [
            "--packing-root",
            str(packing_root),
            "--evand-root",
            str(evand_root),
            "--n-max",
            "370",
            "--json-out",
            str(json_out),
            "--md-out",
            str(md_out),
        ]
    )
    assert rc == 0
    stdout = capsys.readouterr().out
    assert "Square-packing source audit: n = 1..370" in stdout
    assert json_out.is_file()
    assert md_out.is_file()

    report = json.loads(json_out.read_text(encoding="utf-8"))
    assert report["corpus"]["count"] == 5
    assert report["beyond_horizon"]["current_count"] == 6
    assert report["beyond_horizon"]["by_disposition"] == {
        "above-classical-construction": 1,
        "superseded": 1,
        "tracked-outside-case-corpus": 6,
    }
    assert report["bh_monotonicity"]["violation_count"] == 1
    assert report["bh_monotonicity"]["violations"][0]["n"] == 328
    assert report["bh_monotonicity"]["violations"][0]["witness_n"] == 329

    part = report["partition_325_1024"]
    assert part["total"] == 46
    assert sum(part["counts"].values()) == 46
    assert [row["n"] for row in part["bh_beaten_by_friedman_offcentre"]] == [367]
    assert part["counts"]["friedman_offcentre_only"] == 6  # 362..366 and 368

    ev = report["evand"]
    assert ev["frontier_bin"]["valid"] is True
    assert ev["frontier_bin"]["non_finite_floats"] == 0

    h2h = ev["head_to_head_325_1024"]
    assert h2h["non_grid_packings_total"] == 7
    assert h2h["new_count"] == 4  # 331, 345, 368, 369
    assert h2h["new_subcategory_counts"] == {
        "friedman_offcentre_matched": 1,
        "goebel_improved_by_evand": 1,
        "goebel_matched": 1,
        "pure_grid_before_evand": 1,
    }
    assert h2h["improved_count"] == 1  # 326
    assert h2h["tie_count"] == 1  # 325
    assert h2h["bh_better_count"] == 1  # 327
    assert h2h["claim_only_count"] == 1  # 350
    assert h2h["behind_count"] == 2  # 326, 345
    assert h2h["lower_bound_contradictions"] == []

    below = ev["below_horizon_parity"]
    assert below["frontier_le_324"]["counts"] == {"tie": 4}
    assert below["frontier_le_324"]["behind_claims_count"] == 1
    assert below["index_json"]["diffs_vs_repo_ub_count"] == 1
    assert below["index_json"]["gt_324_records"] == {"626": "25.52081528017130"}
    assert below["lower_bounds_json"]["vs_reported_lower_bound"] == {"repo_higher": 3, "tie": 2}
    assert below["lower_bounds_json"]["vs_verified_lower_bound"] == {
        "evand_higher": 1,
        "tie": 4,
    }

    ef = below["exact_forms_parity"]
    assert [row["n"] for row in ef["exact_forms"]["actionable_repo_missing_exact"]] == [106]
    assert [row["n"] for row in ef["cur"]["actionable_repo_missing_exact"]] == [301]
    assert [row["n"] for row in ef["cur"]["actionable_repo_rational_only"]] == [126]


def test_live_repository_audit_without_evand() -> None:
    """Audit the real repository without requiring attic/evand-square-packing."""
    report = audit.run_audit()
    assert report["evand"] is None
    assert report["corpus"]["count"] == 324
    assert (report["corpus"]["n_min"], report["corpus"]["n_max"]) == (1, 324)

    part = report["partition_325_1024"]
    assert part["total"] == 700
    assert sum(part["counts"].values()) == 700
    assert part["exact_k2_minus_0_5_total"] == 84
    assert part["exact_k2_minus_0_5_verified"] == 56
    assert part["exact_k2_minus_0_5_reported"] == 28
    assert part["bh_in_exact_k2_minus_0_5"] == []
    assert part["bh_ge_grid"] == []
    assert part["bh_beaten_by_goebel"] == []

    ulb = report["universal_lower_bounds"]
    assert ulb["t083_applicable_325_to_nmax"] == 686
    assert ulb["t180_intervals_loaded"] is True
    assert ulb["t180_interval_count"] == 34
    assert ulb["t180_beats_t083_325_to_nmax"] == 672
    assert ulb["t180_equals_grid_325_to_nmax"] == 42
    assert ulb["lower_above_upper_contradictions"] == []

    assert len(report["bands"]) == 14
    assert sum(band["total"] for band in report["bands"]) == 700
    assert report["bands"][0]["k"] == 19
    assert report["bands"][-1]["k"] == 32

    mono = report["bh_monotonicity"]
    assert mono["checked_rows"] == report["beyond_horizon"]["current_count"]
    assert mono["violation_count"] == len(mono["violations"])
    assert mono["nontrivial_count"] + mono["rounding_level_count"] == mono["violation_count"]

    # Every Markdown table row rendered without --evand-root has matching cell counts.
    md = audit.render_markdown(report)
    assert "# Source Audit Summary: $n = 1\\ldots1024$" in md
    expected_cols: int | None = None
    for line in md.splitlines():
        if line.startswith("|"):
            cols = line.count("|") - 1
            if expected_cols is None:
                expected_cols = cols
            else:
                assert cols == expected_cols, line
        else:
            expected_cols = None
    assert math.isclose(
        float(report["per_n"][367]["friedman_offcentre_side_decimal"]),
        19.69238815542512,
        abs_tol=1e-9,
    )
