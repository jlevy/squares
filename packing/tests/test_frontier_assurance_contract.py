#!/usr/bin/env python3
"""Behavior checks for the frontier assurance contract."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from cases.gobel5.verify_exact import verify as verify_gobel5
from cases.gobel10.verify_exact import verify as verify_gobel10
from devtools.check_basic_bounds import (
    check_case_basic_bounds,
    replay_grid_witnesses,
    verify_grid,
)
from devtools.migrate_frontier_v2 import apply_assurance_audits, migrate_case
from devtools.render_research_tables import compact_bound, same_bound
from sqpack import assurance
from sqpack.assurance import (
    check_case_semantics,
    check_evidence_semantics,
    check_experiment_semantics,
)
from sqpack.known_best import GRID_SAMPLE_STRIDE, sampled_sequence


def numerical_evidence() -> dict[str, object]:
    """Return one complete multiprecision numerical check."""
    return {
        "id": "E-n029-numerical",
        "claim": "witness-feasibility",
        "scope": {"n_values": [29]},
        "assurance": "numerically-checked",
        "method": "numerical-multiprecision",
        "performed_by": "repository",
        "relationship_to_generator": "independent-implementation",
        "source_key": "[Kingbird n=29 SVG]",
        "precision": {"decimal_digits": 160, "rounding": "nearest"},
        "tolerance": "1e-80",
        "replay": (
            "uv run --frozen python -m cases.kingbird29.verify_svg "
            "resources/papers/kingbird-square-29-provenance.svg"
        ),
        "replay_status": "passed",
        "verifiers": ["V-kingbird29-verify-svg"],
        "limitations": "Does not certify exact feasibility or optimality.",
        "blocker": {"kind": "mathematics", "detail": "No formal existence certificate."},
        "source_reviewed": "2026-08-24",
    }


def verified_evidence() -> dict[str, object]:
    """Return one complete exact-algebraic replay record."""
    return {
        "id": "E-grid-exact",
        "claim": "exact-value",
        "scope": {"n_min": 1, "n_max": 100},
        "assurance": "verified",
        "method": "exact-algebraic",
        "performed_by": "repository",
        "relationship_to_generator": "independent-implementation",
        "origin": "replayed-here",
        "certificate": "frontier/n-029.md#verified-upper-bound",
        "replay": "uv run --frozen python -m devtools.check_basic_bounds",
        "replay_status": "passed",
        "verifiers": ["V-check-basic-bounds"],
        "limitations": "Establishes the grid fallback, not the reported record.",
        "source_reviewed": "2026-08-24",
    }


def valid_case() -> dict[str, object]:
    """Return a case whose verified bounds prove an exact value."""
    bound = {"value": "3", "exact_form": "3", "evidence": ["E-grid-exact"]}
    return {
        "n": 9,
        "reported_status": "proved",
        "status": "proved",
        "source_reviewed": "2026-08-24",
        "reported_upper_bound": {
            "value": "3",
            "exact_form": "3",
            # The catalogue pictures n = 9 and says nothing about its rigidity. That
            # silence is transcribed, not converted into a claim that it can move.
            "catalogue_rigid": "not-stated",
            "construction_method": "trivial-grid",
            "source_key": "[Kingbird]",
            "evidence": ["E-grid-exact"],
        },
        "verified_upper_bound": deepcopy(bound),
        "reported_lower_bound": {
            "value": "3",
            "exact_form": "3",
            "kind": "perfect-square",
            "source_key": None,
            "evidence": ["E-grid-exact"],
        },
        "verified_lower_bound": deepcopy(bound),
        "rigidity": None,
        "evidence": ["E-grid-exact"],
        "conflicts": [],
        "blockers": [],
        "resources": [],
    }


def valid_experiment() -> dict[str, object]:
    """Return the assurance-bearing fields used by experiment checks."""
    return {
        "subject": {
            "assurance": "numerically-checked",
            "method": "numerical-f64",
            "precision": {"binary_bits": 53, "rounding": "nearest-even"},
            "tolerance": "1e-10",
        },
        "results": [
            {
                "shape": "record",
                "beat_record": False,
            }
        ],
    }


def require_error(errors: list[str], fragment: str) -> None:
    """Require one diagnostic fragment without coupling tests to ordering."""
    assert any(fragment in error for error in errors), errors


def schema(name: str) -> Draft202012Validator:
    """Load one frontier schema through the same engine as the repository gate."""
    path = Path(__file__).resolve().parent.parent / "frontier" / name
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(document)
    return Draft202012Validator(document)


def main() -> int:
    numeric = numerical_evidence()
    exact = verified_evidence()
    assert check_evidence_semantics(numeric) == []
    assert check_evidence_semantics(exact) == []

    bad = deepcopy(numeric)
    bad["assurance"] = "verified"
    bad["origin"] = "replayed-here"
    require_error(check_evidence_semantics(bad), "numerical method cannot support verified")

    bad = deepcopy(exact)
    bad["certificate"] = None
    require_error(check_evidence_semantics(bad), "requires certificate and replay")

    historical = deepcopy(numeric)
    historical["precision"] = "unrecorded-historical"
    historical["tolerance"] = "unrecorded-historical"
    require_error(check_evidence_semantics(historical), "dated migration annotation")

    evidence = {"E-grid-exact": exact}
    case = valid_case()
    assert check_case_semantics(case, evidence) == []

    bad_case = deepcopy(case)
    bad_case["verified_lower_bound"] = {
        "value": "2.9",
        "exact_form": "29/10",
        "evidence": ["E-grid-exact"],
    }
    require_error(check_case_semantics(bad_case, evidence), "proved requires matching")

    bad_case = deepcopy(case)
    bad_case["evidence"] = ["E-does-not-exist"]
    require_error(check_case_semantics(bad_case, evidence), "unknown evidence")

    stale_blocker = deepcopy(case)
    stale_blocker["blockers"] = [
        {
            "kind": "mathematics",
            "detail": (
                "No formal certificate currently supports the tighter reported upper bound."
            ),
            "evidence": ["E-grid-exact"],
        }
    ]
    require_error(check_case_semantics(stale_blocker, evidence), "stale formal-upper-gap")

    unmarked_gap = deepcopy(case)
    unmarked_gap["reported_upper_bound"]["value"] = "2.9"  # type: ignore[index]
    unmarked_gap["reported_upper_bound"]["exact_form"] = None  # type: ignore[index]
    unmarked_gap["reported_upper_bound"]["evidence"] = []  # type: ignore[index]
    require_error(
        check_case_semantics(unmarked_gap, evidence),
        "formal upper trails report without a blocker",
    )

    shared_evidence_gap = deepcopy(case)
    shared_evidence_gap["reported_upper_bound"]["value"] = "2.9"  # type: ignore[index]
    shared_evidence_gap["reported_upper_bound"]["exact_form"] = None  # type: ignore[index]
    require_error(
        check_case_semantics(shared_evidence_gap, evidence),
        "formal upper trails report without a blocker",
    )

    experiment = valid_experiment()
    assert check_experiment_semantics(experiment) == []
    experiment["results"][0]["beat_record"] = True  # type: ignore[index]
    require_error(check_experiment_semantics(experiment), "beat_record requires verified")

    evidence_schema = schema("frontier-evidence.schema.yaml")
    evidence_schema.validate({"last_reviewed": "2026-08-24", "evidence": [numeric, exact]})
    case_schema = schema("square-packing-case.schema.yaml")
    case_schema.validate(case)
    malformed_case = deepcopy(case)
    malformed_case["verification_tier"] = "polished"
    malformed_serialized = yaml.safe_load(yaml.safe_dump(malformed_case))
    assert list(case_schema.iter_errors(malformed_serialized))

    legacy = {
        "n": 29,
        "status": "open",
        "upper_bound": {
            "value": 5.93383346267692,
            "value_str": "5.93383346267692",
            "exact_form": None,
            "method": "simulated_annealing",
            "found_by": ["Thomas Schadt"],
            "improved_by": ["David Ellsworth"],
            "catalogue_pictured": True,
        },
        "lower_bound": {
            "value": 5.472135955,
            "exact_form": None,
            "kind": "nagamochi",
            "source_key": "[Nagamochi 2005]",
        },
        "conjectured_optimum": "5.93383346267692",
        "priority_notes": [],
        "resources": [],
    }
    migrated = migrate_case(legacy)
    assert migrated["reported_upper_bound"]["value"] == "5.93383346267692"  # type: ignore[index]
    assert migrated["verified_upper_bound"]["exact_form"] == "6"  # type: ignore[index]
    assert migrated["verified_lower_bound"]["exact_form"] == (  # type: ignore[index]
        "sqrt(29 - 2*floor(sqrt(29)) + 1) + 1"
    )
    assert migrated["status"] == "open"

    audited_legacy = deepcopy(legacy)
    audited_legacy["n"] = 10
    audited_legacy["upper_bound"] = {
        **legacy["upper_bound"],
        "value": 3.70710678118654,
        "value_str": "3.70710678118654",
        "exact_form": "3 + (1/2)sqrt(2)",
    }
    audited_legacy["lower_bound"] = {
        **legacy["lower_bound"],
        "value": 3.707106781187,
        "exact_form": None,
        "kind": "unavoidable_points",
    }
    audited = apply_assurance_audits(migrate_case(audited_legacy))
    assert audited["status"] == "proved"
    assert audited["verified_upper_bound"]["evidence"] == [  # type: ignore[index]
        "E-n010-gobel-upper"
    ]

    assert verify_grid(5).valid
    assert verify_gobel5().valid
    assert verify_gobel10().valid
    basic_case = migrate_case(
        {
            **legacy,
            "n": 7,
            "upper_bound": {**legacy["upper_bound"], "value": 3, "value_str": "3"},
        }
    )
    assert check_case_basic_bounds(basic_case) == []
    malformed_bound = deepcopy(basic_case)
    malformed_bound["verified_upper_bound"]["exact_form"] = "2"  # type: ignore[index]
    require_error(check_case_basic_bounds(malformed_bound), "grid upper bound")

    # The reader-facing atlas preserves source precision and compares at the declared
    # scale. A longer exact rendering of the same value is not a conflict, while a
    # difference hidden by the old eight-decimal display remains visible.
    assert compact_bound({"value": "5.93383346267692", "exact_form": None}) == (
        "`5.93383346267692`"
    )
    assert (
        compact_bound(
            {
                "value": "5.472135955",
                "exact_form": "sqrt(29 - 2*floor(sqrt(29)) + 1) + 1",
            }
        )
        == "`1 + √20`"
    )
    assert (
        compact_bound(
            {
                "value": "5.93388579986236485799813026",
                "exact_form": ("296694289993118242899906513/50000000000000000000000000"),
            }
        )
        == "`296694289993118242899906513/50000000000000000000000000`"
    )
    assert same_bound(
        {"value": "3.87708359002281", "exact_form": None},
        {"value": "3.87708359002281417", "exact_form": "root(P, interval)"},
    )
    assert not same_bound(
        {"value": "5.93383346267692", "exact_form": None},
        {"value": "5.93388579986236485799813026", "exact_form": None},
    )
    assert not same_bound(
        {"value": "4.67553009360455", "exact_form": None},
        {"value": "5", "exact_form": "5"},
    )
    assert not same_bound(
        {"value": "1.000000001", "exact_form": None},
        {"value": "1.000000009", "exact_form": None},
    )

    print("frontier assurance contract selftest passed")
    return 0


def test_frontier_assurance_contract() -> None:
    assert main() == 0


if __name__ == "__main__":
    raise SystemExit(main())


def external_proof() -> dict[str, object]:
    """One complete external published proof, of the shape the register carries six of."""
    return {
        "id": "E-example-external-proof",
        "claim": "lower-bound",
        "scope": {"n_values": [7]},
        "assurance": "verified",
        "method": "published-proof",
        "performed_by": "source-author",
        "novelty": "previously-published",
        "relationship_to_generator": "not-applicable",
        "origin": "external",
        "source_key": "[Example 1999]",
        "replay_status": "not-attempted",
        "proof": {
            "source": "resources/papers/example.pdf",
            "theorem": "Theorem 1",
            "scope": "every n at least 7",
            "pinpoints": "page 3",
            "assumptions": "none beyond the stated hypotheses",
        },
        "limitations": "External published proof.",
        "source_reviewed": "2026-08-30",
        "external_review": {"state": "not-reviewed", "date": "2026-08-30"},
    }


def test_an_external_proof_must_say_whether_anyone_read_it() -> None:
    """`verified` on someone else's argument is legitimate; silence about it is not.

    A published proof proves its claim whether or not we read it, so this does not change
    the assurance. What it changes is whether a reader can tell which verified claims rest
    on an argument nobody here has worked through -- and `[Stromquist 2003]`'s n = 11
    argument needed a source-distinct repair, so the distinction is not hypothetical.
    """
    record = external_proof()
    assert check_evidence_semantics(record) == []

    silent = {key: value for key, value in record.items() if key != "external_review"}
    assert any(
        "must declare external_review.state" in error
        for error in check_evidence_semantics(silent)
    )


def test_reading_a_proof_does_not_promote_it() -> None:
    """An informal review is a reading, not a formal check; the method is unchanged.

    `proof-assistant-checked` is the formal lane and is a different thing entirely. If
    reviewing a proof upgraded its method, the register would lose the distinction between
    a careful human reading and a machine-checked proof object.
    """
    record = external_proof()
    record["external_review"] = {
        "state": "informally-verified",
        "date": "2026-08-30",
        "note": "Worked through Theorem 1; no error found.",
    }
    assert check_evidence_semantics(record) == []
    assert record["method"] == "published-proof"


def test_a_defect_found_in_a_source_is_recordable() -> None:
    """The case the layer exists for: we read it and it was wrong."""
    record = external_proof()
    record["external_review"] = {
        "state": "defect-found",
        "date": "2026-08-30",
        "note": "The printed figure omits a case; proved separately rather than repaired.",
    }
    assert check_evidence_semantics(record) == []


def test_every_external_proof_in_the_register_declares_its_review() -> None:
    path = Path(__file__).resolve().parent.parent / "frontier" / "evidence.yaml"
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    external = [
        record
        for record in document["evidence"]
        if record.get("method") in {"published-proof", "proof-audited"}
        and record.get("origin") in {"external", "independently-external"}
    ]
    # 7 since 2026-10-03: Bašić and Slivková's piercing bound (T-087) declares its read.
    # 8 since 2026-10-24: Kevin Fang's note v0.9 (T-163) declares that no one here has
    # read its proofs yet (not-reviewed).
    # 9 since 2026-12-02: zengxiaohan66-ui's case exclusion at 18 squares (T-345) declares
    # its read, the stage 4 review of that day (informally-verified).
    # 10 since 2026-12-07: zengxiaohan66-ui's transverse B/C branch exclusion at 18 squares
    # (T-356) declares its read, the stage 4 review of 6 December 2026 (informally-verified).
    # 11 since 2026-12-07: zengxiaohan66-ui's four-tilted case exclusion at 18 squares
    # (T-358) declares its read, the stage 4 review of 6 December 2026 (informally-verified).
    # 14 since 2026-12-07: Joost de Winter's exact side polynomials for n = 83, 84, 86
    # (T-359..T-361) declare their reads from the 6 December review (informally-verified).
    # 21 since 2026-12-15: Joost de Winter's seven exact side polynomials for n = 206, 240,
    # 292 (#1247, T-410..T-412) and n = 71, 273, 304, 308 (#1248, T-413..T-416) declare
    # their reads from the 14 December blind Stage 4 reviews (informally-verified).
    # 38 since 2026-12-24: seventeen pre-project historical published-proof records
    # backfilled for T-477..T-529 (think-pz9e), each declaring its external_review state.
    assert len(external) == 38, "the count moved; check the new record declares its review"
    for record in external:
        assert record["external_review"]["state"] in {
            "not-reviewed",
            "informally-verified",
            "defect-found",
        }, record["id"]


def test_a_pool_worker_replays_the_same_verdicts_as_this_process() -> None:
    """The grid replay's pool divides the work rather than changing it.

    `check_basic_bounds` runs the exact rational replay through a process pool sized by
    `sqpack.workers.worker_count`, which is what let the whole replay move to the deep
    gate rather than be thinned there too. A pool is only allowed to be faster: the
    verdicts, their keys and their order have to be what one process produces, because
    the tool prints its failures in frontier-document order and a run that reordered them
    would be a different report of the same facts.

    Measured on 2026-09-07 over the whole corpus at `n=1..324`: 34.81s serial, 18.58s at
    two workers, 9.97s at four, over 34.8s, 36.6s and 38.5s of cpu -- so the pool divides
    the work rather than adding any -- and the whole run's stdout was byte-for-byte
    identical at one worker and at four. This holds the same property as an assertion, on
    a handful of sizes chosen to cross a perfect square, its predecessor and its
    successor, where the grid's own side changes.
    """
    numbers = [1, 2, 8, 9, 10, 16, 17]

    serial = replay_grid_witnesses(numbers, 1)
    pooled = replay_grid_witnesses(numbers, 3)

    assert pooled == serial
    assert list(pooled) == list(serial) == numbers
    assert all(failures == [] for failures in serial.values())


def test_the_sampled_replay_is_a_stride_over_the_grid_cases() -> None:
    """What the pull request replays, and what it therefore does not.

    The sample is every `GRID_SAMPLE_STRIDE`th case that claims a grid witness, taken
    from the first, so it is the same set on every run and it reaches the 224 cases the
    2026-09-07 widening added. A count would not: which cases claim `E-basic-grid-upper`
    is a frontier fact that falls as constructions are found, and a stride over the
    corpus range would thin the sample by however many non-grid cases it landed on.
    """
    grid = [3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15]

    assert sampled_sequence(grid, 1) == tuple(grid)
    assert sampled_sequence(grid, GRID_SAMPLE_STRIDE) == (3, 14)
    assert sampled_sequence(grid, len(grid) + 1) == (3,)
    with pytest.raises(ValueError, match="stride must be positive"):
        sampled_sequence(grid, 0)


def conditional_theorem(*discharged_by: str) -> dict[str, object]:
    """A kernel-checked theorem "H implies s(9) = 3" whose hypothesis H is not proved in
    the proof assistant, the shape of the two Bentz-family Lean builds."""
    record = verified_evidence()
    record.update(
        {
            "id": "E-conditional-lean",
            "scope": {"n_values": [9]},
            "method": "proof-assistant-checked",
            "relationship_to_generator": "same-implementation",
            "proof": {
                "source": "Sqpack/Example.lean",
                "theorem": "example_of_h (h : H) : minSide 9 = 3",
                "scope": "under the one hypothesis H",
                "pinpoints": "Sqpack/Example.lean",
                "assumptions": ["H, the theorem's one hypothesis."],
                "conditional_on": [{"hypothesis": "H", "discharged_by": list(discharged_by)}],
            },
        }
    )
    return record


def test_a_conditional_theorem_cites_what_discharges_its_hypothesis() -> None:
    """A theorem proved only under a hypothesis is verified as the implication, so the
    record says what discharges the hypothesis, and a verified bound cites it only
    beside that run. E-k2m4-evand-bentz4-lean-build, ValidTilt9 implies s(k^2 - 4) = k,
    read as a verified exact value with no condition until 2026-10-06 (lane R9)."""
    premise = verified_evidence()
    premise.update({"id": "E-premise-replay", "claim": "lower-bound"})
    theorem = conditional_theorem("E-premise-replay")
    evidence = {"E-grid-exact": verified_evidence(), "E-premise-replay": premise}
    schema("frontier-evidence.schema.yaml").validate(
        {"last_reviewed": "2026-10-06", "evidence": [premise, theorem]}
    )
    assert assurance.conditional_problems({**evidence, "E-conditional-lean": theorem}) == []
    assert assurance.undischarged(theorem, evidence) == []

    case = valid_case()
    lanes = {**evidence, "E-conditional-lean": theorem}
    alone_in_lane = ["E-conditional-lean"]
    case["verified_lower_bound"] = {"value": "3", "exact_form": "3", "evidence": alone_in_lane}
    require_error(
        check_case_semantics(case, lanes),
        "E-conditional-lean is conditional on H, and the bound cites nothing that "
        "discharges it",
    )
    beside = ["E-premise-replay", "E-conditional-lean"]
    case["verified_lower_bound"] = {"value": "3", "exact_form": "3", "evidence": beside}
    assert check_case_semantics(case, lanes) == []

    # Nothing discharges it: it is a conditional theorem, and every view says so.
    alone = conditional_theorem()
    assert assurance.undischarged(alone, evidence) == ["H"]
    unreplayed = {**premise, "replay_status": "not-attempted"}
    require_error(
        assurance.conditional_problems(
            {"E-premise-replay": unreplayed, "E-conditional-lean": theorem}
        ),
        "is not a verified replay with a passing status",
    )
    require_error(
        assurance.conditional_problems({"E-conditional-lean": theorem}),
        "discharged by unknown evidence E-premise-replay",
    )
    narrow = {**premise, "scope": {"n_values": [8]}}
    require_error(
        assurance.conditional_problems(
            {"E-premise-replay": narrow, "E-conditional-lean": theorem}
        ),
        "whose scope does not cover this entry's",
    )


def test_the_inventory_says_which_theorems_are_conditional() -> None:
    """The register's conditional theorems: two Lean builds, s(k^2 - 3) = k under Valid7,
    which the qx2 and wand125 replays discharge here, and s(k^2 - 4) = k under ValidTilt9,
    which nothing here has replayed; and since 24 October 2026 Kevin Fang's published note
    (T-163), whose finite premise, the 18 pieces of Propositions 4 and 5, the replay of the
    14 October review's exact checker discharges here (review A of pull request 781)."""
    from devtools import render_evidence_inventory  # noqa: PLC0415

    path = Path(__file__).resolve().parent.parent / "frontier" / "evidence.yaml"
    records = yaml.safe_load(path.read_text(encoding="utf-8"))["evidence"]
    by_id = {record["id"]: record for record in records}
    conditional = {
        record["id"]: assurance.undischarged(record, by_id)
        for record in records
        if assurance.conditions(record)
    }
    assert conditional == {
        "E-k2m3-evand-bentz-lean-build": [],
        "E-k2m4-evand-bentz4-lean-build": ["ValidTilt9"],
        "E-fang-excess-note-proof": [],
    }
    assert render_evidence_inventory.claim_text(
        by_id["E-fang-excess-note-proof"], by_id
    ).endswith("discharged by `E-fang-excess-pieces-exact-replay`")
    assert render_evidence_inventory.claim_text(
        by_id["E-k2m4-evand-bentz4-lean-build"], by_id
    ) == ("exact-value, conditional on ValidTilt9, not replayed here")
    text = (path.parent / "INVENTORY.md").read_text(encoding="utf-8")
    assert (
        "| `E-k2m4-evand-bentz4-lean-build` | 0 | exact-value, conditional on ValidTilt9, "
        "not replayed here | verified |"
    ) in text
    assert "| `E-k2m4-evand-bentz4-lean-build` | 0 | exact-value | verified |" not in text
