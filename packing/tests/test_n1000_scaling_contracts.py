"""Scaling contracts for four-digit case counts (n >= 1000) without flipping the corpus horizon.

Guards three invariants introduced by think-5yyf before KNOWN_BEST_CORPUS widens:
- numeric path parsing and sorting (`case_number_from_path`, `sorted_case_paths`) order
  three- and four+-digit filenames numerically rather than lexicographically;
- all seven updated JSON/YAML schemas accept valid n = 1000 and n = 1024 records while
  continuing to reject n = 0, malformed filenames, and composite dimension drift;
- `LEGACY_WALK_HORIZON == 324` keeps the frozen Oct/Nov 2026 beyond-horizon walks,
  intake ledgers, Göbel construction bounds, and upper-bound reports invariant and
  explicitly separated from live `KNOWN_BEST_CORPUS`.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema_rs import Draft202012Validator, ValidationError

from devtools import (
    audit_ds7_lower_bounds,
    beyond_horizon_replay,
    census_drawing_regularity,
    check_certificate_citations,
    flip_regularization,
    goebel_construction,
    intake_ledger,
    upper_bound_reports,
)
from sqpack.known_best import (
    KNOWN_BEST_CORPUS,
    LEGACY_WALK_HORIZON,
    CorpusRange,
    case_number_from_path,
    sorted_case_paths,
)
from sqpack.yamlio import load_yaml
from workbench_tools import check_layout

ROOT = Path(__file__).resolve().parent.parent
FRONTIER = ROOT / "frontier"
ATLAS = ROOT / "atlas" / "known-best"


def _validator(schema_path: Path) -> Draft202012Validator:
    return Draft202012Validator(load_yaml(schema_path.read_text(encoding="utf-8")))


# --------------------------------------------------------------------------------------
# case_number_from_path & sorted_case_paths
# --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("n-001.md", 1),
        ("packing/frontier/n-099.md", 99),
        ("packing/frontier/n-100.md", 100),
        ("packing/frontier/n-999.md", 999),
        ("packing/frontier/n-1000.md", 1000),
        ("packing/frontier/n-1024.md", 1024),
        ("packing/atlas/known-best/regularized/n-001-regularized.yaml.gz", 1),
        ("packing/atlas/known-best/regularized/n-1000-regularized.yaml.gz", 1000),
        ("packing/atlas/known-best/regularized/n-1024-regularized.yaml.gz", 1024),
        ("run/n-001", 1),
        ("run/n-1024", 1024),
        ("n-001-regularized", 1),
        ("n-1024-regularized", 1024),
    ],
)
def test_case_number_from_path_parses_three_and_four_digit_stems(
    raw: str, expected: int
) -> None:
    assert case_number_from_path(Path(raw)) == expected


@pytest.mark.parametrize(
    "raw",
    [
        "n-0.md",
        "n-000.md",
        "n-000-regularized.yaml.gz",
        "n-abc.md",
        "n-1000foo.md",
        "README.md",
        "case-1000.md",
    ],
)
def test_case_number_from_path_rejects_invalid_names(raw: str) -> None:
    with pytest.raises(ValueError, match="case path"):
        case_number_from_path(Path(raw))


def test_sorted_case_paths_orders_numerically_across_1000_boundary() -> None:
    inputs = [
        Path("n-1024.md"),
        Path("n-1000-regularized.yaml.gz"),
        Path("n-100.md"),
        Path("n-999.md"),
        Path("n-1000.md"),
        Path("n-099.md"),
    ]
    # Lexicographic sort puts n-1000.md before n-999.md; sorted_case_paths must not.
    lexicographic = [path.name for path in sorted(inputs)]
    assert lexicographic.index("n-1000.md") < lexicographic.index("n-999.md")

    ordered = [path.name for path in sorted_case_paths(inputs)]
    assert ordered == [
        "n-099.md",
        "n-100.md",
        "n-999.md",
        "n-1000-regularized.yaml.gz",
        "n-1000.md",
        "n-1024.md",
    ]


# --------------------------------------------------------------------------------------
# Schema scaling contracts (all 7 updated schemas)
# --------------------------------------------------------------------------------------


def _case_payload(n: int) -> dict[str, Any]:
    return {
        "n": n,
        "reported_status": "proved",
        "status": "proved",
        "source_reviewed": "2026-12-08",
        "reported_upper_bound": {
            "value": "32",
            "exact_form": "32",
            "catalogue_rigid": "not-stated",
            "construction_method": "trivial-grid",
            "source_key": "[Kingbird]",
            "catalogue_pictured": False,
            "evidence": ["E-basic-grid-upper"],
        },
        "verified_upper_bound": {
            "value": "32",
            "exact_form": "32",
            "evidence": ["E-basic-grid-upper"],
        },
        "reported_lower_bound": {
            "value": "32",
            "exact_form": "32",
            "kind": "area",
            "source_key": None,
            "evidence": ["E-basic-area-lower"],
        },
        "verified_lower_bound": {
            "value": "32",
            "exact_form": "32",
            "evidence": ["E-basic-area-lower"],
        },
        "rigidity": None,
        "evidence": ["E-basic-grid-upper", "E-basic-area-lower"],
        "conflicts": [],
        "blockers": [],
        "resources": [],
        "regularization": {
            "note": "Regularized view for scaling check.",
            "items": [
                {
                    "by": "project",
                    "credit": "Project",
                    "generator": "regularize_axis_components/2",
                    "side": "same",
                    "of": None,
                    "view": (
                        f"packing/atlas/known-best/regularized/n-{n:03d}-regularized.yaml.gz"
                    ),
                }
            ],
        },
    }


def test_square_packing_case_schema_accepts_n1000_n1024_and_rejects_invalid() -> None:
    validator = _validator(FRONTIER / "square-packing-case.schema.yaml")
    for n in (1000, 1024):
        validator.validate(_case_payload(n))

    zero = _case_payload(1000)
    zero["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero)

    for bad_view in (
        "packing/atlas/known-best/regularized/n-12-regularized.yaml.gz",
        "packing/atlas/known-best/regularized/n-abc-regularized.yaml.gz",
        "packing/atlas/known-best/regularized/n-1024.yaml.gz",
    ):
        malformed = _case_payload(1024)
        malformed["regularization"]["items"][0]["view"] = bad_view
        with pytest.raises(ValidationError):
            validator.validate(malformed)


def _results_payload(n: int) -> dict[str, Any]:
    return {
        "last_reviewed": "2026-12-08",
        "results": [
            {
                "id": "T-001",
                "kind": "upper-bound",
                "registered": "2026-12-08",
                "landed": "2026-12-08",
                "established": "2026-12-08",
                "headline": f"`s({n}) ≤ 32`",
                "claim": f"s({n}) <= 32.",
                "scope": {"n_values": [n]},
                "verification": "V3",
                "confirmation": "C3",
                "significance": {
                    "score": 1,
                    "rationale": "Synthetic scaling test.",
                    "scored": "2026-12-08",
                    "by": "test suite",
                },
                "novelty": "common-knowledge",
                "evidence": ["E-basic-grid-upper"],
                "artifacts": [f"packing/frontier/n-{n:03d}.md"],
                "next_rung": "None.",
            }
        ],
        "regularized_drawings": {
            "index": "packing/atlas/known-best/regularized/index.json",
            "unregistered": [],
            "items": [
                {
                    "n": n,
                    "of": "T-001",
                    "by": "project",
                    "method": "regularize_axis_components/2",
                    "side": "same",
                    "identity": {"basis": "measured", "moved": 0},
                    "view": (
                        f"packing/atlas/known-best/regularized/n-{n:03d}-regularized.yaml.gz"
                    ),
                }
            ],
        },
    }


def test_results_schema_accepts_n1000_n1024_and_rejects_invalid() -> None:
    validator = _validator(FRONTIER / "results.schema.yaml")
    for n in (1000, 1024):
        validator.validate(_results_payload(n))

    zero = _results_payload(1000)
    zero["regularized_drawings"]["items"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero)

    for bad_view in (
        "packing/atlas/known-best/regularized/n-12-regularized.yaml.gz",
        "packing/atlas/known-best/regularized/n-abc-regularized.yaml.gz",
    ):
        malformed = _results_payload(1024)
        malformed["regularized_drawings"]["items"][0]["view"] = bad_view
        with pytest.raises(ValidationError):
            validator.validate(malformed)


def _exact_side_payload(n: int) -> dict[str, Any]:
    return {
        "contract": "packing.squares:ExactSideRegister/v1",
        "generated_by": "python -m devtools.exact_side_register --update",
        "spec": "docs/project/specs/active/plan-2026-10-25-exact-side-register.md",
        "totals": {
            "entries": 1,
            "counts": 1,
            "subjects": {"house": 1, "staged-house": 0, "configuration": 0},
            "intervals": {"decided": 1, "measured": 0, "reported": 0},
            "largest_decided_degree": 2,
        },
        "entries": [
            {
                "n": n,
                "subject": "house",
                "configuration": None,
                "stated_by": {
                    "results": [{"id": "T-001", "kind": "upper-bound", "rungs": "V3/C3"}],
                    "source_key": "[Kingbird]",
                    "evidence": ["E-basic-grid-upper"],
                },
                "degree": 2,
                "polynomial": "s^2-2",
                "reference": None,
                "measured": None,
                "form": "sqrt(2)",
                "interval": {"low": "1.41421356", "high": "1.41421357", "basis": "decided"},
                "irreducible": "decided",
                "house": {
                    "results": ["T-001"],
                    "relation": "is",
                    "gap": None,
                    "basis": "decided",
                },
                "staged": None,
            }
        ],
    }


def test_exact_side_register_schema_accepts_n1000_n1024_and_rejects_zero() -> None:
    validator = _validator(FRONTIER / "exact-side-register.schema.yaml")
    for n in (1000, 1024):
        validator.validate(_exact_side_payload(n))

    zero = _exact_side_payload(1000)
    zero["entries"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero)


def test_known_best_atlas_schema_accepts_n1000_n1024_and_keeps_composite_assertions() -> None:
    validator = _validator(ATLAS / "known-best-atlas.schema.yaml")
    manifest = json.loads((ATLAS / "manifest.json").read_text(encoding="utf-8"))["atlas"]

    def entry_for(n: int) -> dict[str, Any]:
        return {
            "n": n,
            "frontier_path": f"frontier/n-{n:03d}.md",
            "reported_side": "32.0",
            "source": {
                "kind": "exact-grid",
                "path": f"frontier/n-{n:03d}.md",
                "source_n": n,
                "listed_n": [n],
                "derivation": "canonical row-major subset of an exact integer grid",
            },
            "witness": {
                "id": f"W-known-best-n{n:03d}",
                "path": f"witnesses/known-best/n-{n:03d}.yaml",
                "coordinate_provenance": "verified",
                "method": "exact-algebraic",
            },
            "rendering": {
                "path": f"atlas/known-best/rendering/n-{n:03d}.svg",
                "renderer": "sqpack deterministic house renderer",
            },
            "chunk_annotation": {
                "status": "holdout",
                "path": None,
                "note": "Holdout case.",
            },
        }

    widened = {
        "range": {"first_n": 1, "last_n": 1024, "count": 1024},
        "generated_by": manifest["generated_by"],
        "policy": manifest["policy"],
        "composites": copy.deepcopy(manifest["composites"]),
        "entries": [entry_for(1000), entry_for(1024)],
    }
    validator.validate(widened)

    # Composite assertions for known-best-1-100 and known-best-1-324 remain intact.
    bad_composite = copy.deepcopy(widened)
    poster = next(c for c in bad_composite["composites"] if c["stem"] == "known-best-1-324")
    poster["svg"]["width"] = 1
    with pytest.raises(ValidationError):
        validator.validate(bad_composite)

    zero = copy.deepcopy(widened)
    zero["entries"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero)

    for mutation in (
        lambda entry: entry.__setitem__("frontier_path", "frontier/n-12.md"),
        lambda entry: entry["witness"].__setitem__("id", "W-known-best-n12"),
        lambda entry: entry["witness"].__setitem__("path", "witnesses/known-best/n-12.yaml"),
        lambda entry: entry["rendering"].__setitem__(
            "path", "atlas/known-best/rendering/n-12.svg"
        ),
    ):
        malformed = copy.deepcopy(widened)
        mutation(malformed["entries"][0])
        with pytest.raises(ValidationError):
            validator.validate(malformed)


def _flip_payload(entries: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "contract": "packing.squares:FlipRegularization/v1",
        "generated_by": "python -m devtools.flip_regularization --update",
        "policy_document": "docs/project/policies/regularization-policy.md",
        "rule": "docs/project/policies/regularization-policy.md#13-flip-regularization",
        "totals": {
            "counts": len(entries),
            "identity": len(entries),
            "turned": 0,
            "decided_by": {
                "quadrants": len(entries),
                "grid-4": 0,
                "grid-8": 0,
                "grid-16": 0,
                "squares": 0,
            },
            "poses": [
                {"rotate": 0, "flip": False, "reads_as": "unchanged", "counts": len(entries)},
                {"rotate": 90, "flip": False, "reads_as": "quarter turn ccw", "counts": 0},
                {"rotate": 180, "flip": False, "reads_as": "half turn", "counts": 0},
                {"rotate": 270, "flip": False, "reads_as": "quarter turn cw", "counts": 0},
                {"rotate": 0, "flip": True, "reads_as": "mirror falling", "counts": 0},
                {"rotate": 90, "flip": True, "reads_as": "mirror lr", "counts": 0},
                {"rotate": 180, "flip": True, "reads_as": "mirror rising", "counts": 0},
                {"rotate": 270, "flip": True, "reads_as": "mirror tb", "counts": 0},
            ],
        },
        "entries": entries,
    }


def test_flip_regularization_schema_accepts_n1000_n1024_and_rejects_invalid() -> None:
    validator = _validator(ATLAS / "flip-regularization.schema.yaml")
    entries = [
        {
            "n": 1000,
            "drawn": "house",
            "rendering": "packing/atlas/known-best/rendering/n-1000.svg",
            "rotate": 0,
            "flip": False,
            "decided_by": "quadrants",
            "quadrants": [1.0, 1.0, 0.9, 0.9],
        },
        {
            "n": 1024,
            "drawn": "view",
            "rendering": "packing/atlas/known-best/regularized/rendering/n-1024.svg",
            "rotate": 0,
            "flip": False,
            "decided_by": "quadrants",
            "quadrants": [1.0, 1.0, 1.0, 1.0],
        },
    ]
    validator.validate(_flip_payload(entries))

    zero = copy.deepcopy(entries)
    zero[0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(_flip_payload(zero))

    for bad_rendering in (
        "packing/atlas/known-best/rendering/n-12.svg",
        "packing/atlas/known-best/rendering/n-abc.svg",
    ):
        malformed = copy.deepcopy(entries)
        malformed[0]["rendering"] = bad_rendering
        with pytest.raises(ValidationError):
            validator.validate(_flip_payload(malformed))


def _default_drawings_payload(n: int) -> dict[str, Any]:
    return {
        "contract": "packing.squares:DefaultDrawings/v2",
        "generated_by": "python -m devtools.default_drawings --update",
        "policy_document": "docs/project/policies/regularization-policy.md",
        "rule": "docs/project/policies/regularization-policy.md#11-the-improvement-rule",
        "measured_by": "devtools.regularize_select.today",
        "measures": ["light_axis"],
        "totals": {
            "views": 1,
            "regularized": 1,
            "house": 0,
            "states": {
                "regularized": 1,
                "regular-as-published": 0,
                "decided-no-better": 0,
                "regularization-owed": 0,
                "exempt": 0,
                "pending": 0,
            },
        },
        "entries": [
            {
                "n": n,
                "default": "regularized",
                "reason": "better on light_axis",
                "generator": "evand-regularize",
                "view": f"packing/atlas/known-best/regularized/n-{n:03d}-regularized.yaml.gz",
                "exact_routes": True,
                "side": {
                    "view_minus_U": "0.000e+00",
                    "named_above_U": False,
                    "against_house": "same",
                },
                "house_exact": True,
                "better": ["light_axis"],
                "worse": [],
                "measures": {"light_axis": {"view": 0, "house": 1}},
            }
        ],
        "states": [
            {
                "n": n,
                "state": "regularized",
                "drawn": "view",
                "generator": "evand-regularize",
                "witness": {
                    "id": f"W-known-best-n{n:03d}",
                    "source": "[Kingbird]",
                    "path": f"frontier/n-{n:03d}.md",
                    "revision": None,
                    "side": "32",
                },
                "measures": {"light_axis": 0},
                "decisions": [
                    {"generator": "evand-regularize", "run": "r1", "outcome": "admit"}
                ],
                "lapsed": None,
                "why": "Regularized view admitted.",
            }
        ],
    }


def test_default_drawings_schema_accepts_n1000_n1024_and_rejects_invalid() -> None:
    validator = _validator(ATLAS / "default-drawings.schema.yaml")
    for n in (1000, 1024):
        validator.validate(_default_drawings_payload(n))

    zero_entry = _default_drawings_payload(1000)
    zero_entry["entries"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero_entry)

    zero_state = _default_drawings_payload(1000)
    zero_state["states"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero_state)

    for bad_view in (
        "packing/atlas/known-best/regularized/n-12-regularized.yaml.gz",
        "packing/atlas/known-best/regularized/n-abc-regularized.yaml.gz",
    ):
        malformed = _default_drawings_payload(1024)
        malformed["entries"][0]["view"] = bad_view
        with pytest.raises(ValidationError):
            validator.validate(malformed)


def _bound_citations_payload(n: int) -> dict[str, Any]:
    return {
        "generated_by": "python -m devtools.build_bound_citations",
        "entries": [{"n": n, "record": f"n-{n:03d}", "upper": None, "lower": None}],
    }


def test_bound_citations_schema_accepts_n1000_n1024_and_rejects_invalid() -> None:
    validator = _validator(ATLAS / "bound-citations.schema.yaml")
    for n in (1000, 1024):
        validator.validate(_bound_citations_payload(n))

    zero = _bound_citations_payload(1000)
    zero["entries"][0]["n"] = 0
    with pytest.raises(ValidationError):
        validator.validate(zero)

    for bad_record in ("n-12", "n-abc", "n-1024.md"):
        malformed = _bound_citations_payload(1024)
        malformed["entries"][0]["record"] = bad_record
        with pytest.raises(ValidationError):
            validator.validate(malformed)


# --------------------------------------------------------------------------------------
# LEGACY_WALK_HORIZON & frozen walk invariance
# --------------------------------------------------------------------------------------


def test_legacy_walk_horizon_and_frozen_walk_invariance() -> None:
    corpus = KNOWN_BEST_CORPUS
    assert corpus == CorpusRange(first_n=1, last_n=324)
    assert LEGACY_WALK_HORIZON == 324

    assert beyond_horizon_replay.HORIZON == LEGACY_WALK_HORIZON == 324
    history_counts = beyond_horizon_replay.HISTORY_COUNTS
    assert history_counts == range(325, 1025)
    assert upper_bound_reports.HORIZON == LEGACY_WALK_HORIZON == 324
    assert intake_ledger.HORIZON == LEGACY_WALK_HORIZON == 324
    assert goebel_construction.HORIZON == LEGACY_WALK_HORIZON == 324
    assert check_certificate_citations.HORIZON == LEGACY_WALK_HORIZON == 324

    assert corpus.numbers == flip_regularization.COUNTS
    assert corpus.numbers == census_drawing_regularity.COUNTS
    assert corpus.last_n == audit_ds7_lower_bounds.MAX_N


def test_workbench_check_layout_record_line_matches_four_digit_counts() -> None:
    for line in ("recordn-001", "recordn-324", "recordn-999", "recordn-1000", "recordn-1024"):
        assert check_layout.RECORD_LINE.fullmatch(line) is not None
    assert check_layout.RECORD_LINE.fullmatch("recordn-12") is None
