"""Schema and cross-reference checks for asymptotic, general, and open-question registers."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft202012Validator

from devtools import validate_schemas

FRONTIER = Path(__file__).resolve().parents[1] / "frontier"


def _load_without_softschema(name: str) -> dict[str, Any]:
    doc = yaml.safe_load((FRONTIER / name).read_text(encoding="utf-8"))
    doc.pop("softschema")
    return doc


def _validator(schema_name: str) -> Draft202012Validator:
    schema = yaml.safe_load((FRONTIER / schema_name).read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def _inline_yaml_hash_comments(raw_text: str) -> list[str]:
    """Return lines containing YAML '#' comments after non-whitespace content.

    Uses PyYAML's scanner token spans so '#' inside quoted scalars and block scalars
    (including sequence-item block scalars like '- note: >') is preserved while any
    inline YAML comment — including after a quoted scalar — is caught.
    """
    covered = bytearray(len(raw_text))
    for token in yaml.scan(raw_text):
        if isinstance(token, yaml.ScalarToken):
            start = token.start_mark.index
            end = token.end_mark.index
            covered[start:end] = b"\x01" * (end - start)

    offenders: list[str] = []
    offset = 0
    for lineno, line in enumerate(raw_text.splitlines(keepends=True), 1):
        content = line.rstrip("\r\n")
        stripped = content.lstrip()
        if stripped and not stripped.startswith("#"):
            for col, ch in enumerate(content):
                if ch == "#" and not covered[offset + col]:
                    offenders.append(f"line {lineno}: {stripped}")
                    break
        offset += len(line)
    return offenders


@pytest.mark.parametrize(
    ("data_file", "schema_file"),
    [
        ("asymptotic-waste-bounds.yaml", "asymptotic-waste-bounds.schema.yaml"),
        ("general-theorems.yaml", "general-theorems.schema.yaml"),
        ("open-questions.yaml", "open-questions.schema.yaml"),
    ],
)
def test_register_validates_against_draft_2020_12_schema(
    data_file: str, schema_file: str
) -> None:
    validator = _validator(schema_file)
    document = _load_without_softschema(data_file)
    errors = [error.message for error in validator.iter_errors(document)]
    assert errors == []


def test_cross_register_invariants_pass() -> None:
    assert validate_schemas.asymptotic_register_checks() == []


def test_asymptotic_register_assigns_unique_ids_and_preserves_upper_bound_guard() -> None:
    doc = _load_without_softschema("asymptotic-waste-bounds.yaml")
    seen: list[str] = []
    for section in (
        "upper_bounds",
        "lower_bounds",
        "deficiency_upper_bounds",
        "above_integer_bounds",
        "fixed_deficit_families",
        "pending_intake",
        "related_results",
    ):
        rows = doc.get(section, [])
        assert rows, f"expected non-empty {section}"
        for row in rows:
            assert "id" in row, f"missing id in {section}"
            seen.append(row["id"])
            if section == "upper_bounds":
                assert "constant" not in row
    assert len(seen) == len(set(seen))


def test_open_questions_cite_evan_daniel_and_erdos_106() -> None:
    doc = _load_without_softschema("open-questions.yaml")
    urls = {src["url"] for src in doc["sources_acknowledged"]}
    assert "https://evand.github.io/square-packing/problems.html" in urls
    assert (
        "https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean" in urls
    )
    assert "https://www.erdosproblems.com/106" in urls
    by_id = {q["id"]: q for q in doc["questions"]}
    assert by_id["Q-001"]["status"] == "disproved"
    assert by_id["Q-021"]["status"] == "partially_resolved"
    assert by_id["Q-025"]["status"] == "reported_disproved"
    assert any(q.get("dynamic_metric") == "first_open_plateau" for q in doc["questions"])
    assert any(q.get("dynamic_metric") == "c_star_staircase" for q in doc["questions"])


def test_schema_rejects_missing_id_hand_typed_rungs_and_duplicate_array_items() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    asym_validator = _validator("asymptotic-waste-bounds.schema.yaml")

    bad_no_id = copy.deepcopy(asym)
    del bad_no_id["upper_bounds"][0]["id"]
    assert list(asym_validator.iter_errors(bad_no_id))

    # E8: hand-typed rungs are rejected by the schema on every section.
    bad_rungs = copy.deepcopy(asym)
    bad_rungs["lower_bounds"][0]["rungs"] = {"V": 5, "C": 5, "S": 5}
    assert list(asym_validator.iter_errors(bad_rungs))

    bad_dupes = copy.deepcopy(asym)
    bad_dupes["lower_bounds"][0]["contributors"] = ["hakan-karakus", "hakan-karakus"]
    assert list(asym_validator.iter_errors(bad_dupes))

    # E26: pending_intake requires neutral short_label.
    bad_pending = copy.deepcopy(asym)
    del bad_pending["pending_intake"][0]["short_label"]
    assert list(asym_validator.iter_errors(bad_pending))

    # E35: 4-digit T-1000 result IDs are accepted by schema patterns.
    four_digit = copy.deepcopy(asym)
    four_digit["upper_bounds"][0]["result_ids"] = ["T-1000"]
    assert list(asym_validator.iter_errors(four_digit)) == []

    gen = _load_without_softschema("general-theorems.yaml")
    gen_validator = _validator("general-theorems.schema.yaml")

    bad_gen_rungs = copy.deepcopy(gen)
    bad_gen_rungs["theorems"][0]["rungs"] = {"V": 3, "C": 3}
    assert list(gen_validator.iter_errors(bad_gen_rungs))

    bad_gen_theme = copy.deepcopy(gen)
    bad_gen_theme["theorems"][0]["theme"] = "not_a_theme"
    assert list(gen_validator.iter_errors(bad_gen_theme))

    qs = _load_without_softschema("open-questions.yaml")
    q_validator = _validator("open-questions.schema.yaml")
    bad_q = copy.deepcopy(qs)
    bad_q["questions"][0]["related_ids"] = ["A-013", "A-013"]
    assert list(q_validator.iter_errors(bad_q))


def test_cross_checks_enforce_e1_rigidity_e8_rungs_and_e26_roles() -> None:
    """Negative tests for Review E1 (rigidity_claims), E8 (derived rungs), and E26 (roles)."""
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")

    # E1: claiming n=40 is locally-rigid contradicts n-040.md (rigidity.property: undetermined).
    bad_gen = copy.deepcopy(gen)
    g15 = next(row for row in bad_gen["theorems"] if row["id"] == "G-015")
    g15["rigidity_claims"] = [{"n": 40, "property": "locally-rigid"}]
    # E8: status='verified' with no result_ids fails, and hand-typed rungs fail.
    g06 = next(row for row in bad_gen["theorems"] if row["id"] == "G-006")
    g06["status"] = "verified"
    g06["rungs"] = {"V": 3, "C": 3}
    # E26: contributor_roles referencing a slug absent from contributors fails.
    g02 = next(row for row in bad_gen["theorems"] if row["id"] == "G-002")
    g02["contributor_roles"]["evan-daniel"] = "verification"

    bad_asym = copy.deepcopy(asym)
    # E8: row with result_ids cannot also set evidence_class; row without result_ids needs it.
    bad_asym["upper_bounds"][0]["evidence_class"] = "literature"
    a09 = next(row for row in bad_asym["lower_bounds"] if row["id"] == "A-009")
    del a09["evidence_class"]
    # E8: overlapping result_ids and alternate_result_ids fail.
    a17 = next(row for row in bad_asym["deficiency_upper_bounds"] if row["id"] == "A-017")
    a17["alternate_result_ids"] = ["T-163"]

    errs = validate_schemas.asymptotic_register_checks(
        bad_asym, general_doc=bad_gen, questions_doc=qs
    )
    assert any("rigidity_claims n=40 states 'locally-rigid'" in e for e in errs)
    assert any("status 'verified' requires load-bearing result_ids" in e for e in errs)
    assert any("hand-typed rungs are forbidden" in e for e in errs)
    assert any("contributor_roles names slugs not in contributors" in e for e in errs)
    assert any("must not set evidence_class" in e for e in errs)
    assert any("must declare a non-rung evidence_class" in e for e in errs)
    assert any("result_ids and alternate_result_ids overlap" in e for e in errs)


def test_a_contributor_credit_names_a_contributor_and_a_result_of_its_row() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")
    assert (
        validate_schemas.asymptotic_register_checks(asym, general_doc=gen, questions_doc=qs)
        == []
    )
    credited = copy.deepcopy(gen)
    g16 = next(r for r in credited["theorems"] if r["id"] == "G-016")
    g16["contributor_credits"]["hiroaki-hosono"]["result_id"] = "T-250"
    g16["contributor_credits"]["evan-daniel"] = {"label": "Lean", "result_id": "T-452"}
    errs = validate_schemas.asymptotic_register_checks(
        asym, general_doc=credited, questions_doc=qs
    )
    assert any("G-016" in e and "T-250, not one of the row's results" in e for e in errs)
    assert any("G-016" in e and "'evan-daniel', not a contributor" in e for e in errs)

    # T-163 is Kevin Fang's own theorem, not Evan Daniel's formalization of it.
    misread = copy.deepcopy(asym)
    a17 = next(r for r in misread["deficiency_upper_bounds"] if r["id"] == "A-017")
    a17["contributor_credits"]["evan-daniel"]["result_id"] = "T-163"
    errs = validate_schemas.asymptotic_register_checks(
        misread, general_doc=gen, questions_doc=qs
    )
    assert any("A-017" in e and "T-163, one of the row's load-bearing" in e for e in errs)


def test_cross_checks_reject_missing_id_bypass_and_invalid_references() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")

    # Removing id must NOT bypass contributor/result/path checks (A1).
    bad_asym = copy.deepcopy(asym)
    row = bad_asym["upper_bounds"][0]
    del row["id"]
    row["contributors"] = ["nonexistent-contributor-slug"]
    row["result_ids"] = ["T-9999"]
    row["review_artifact"] = "does/not/exist.md"
    errs = validate_schemas.asymptotic_register_checks(
        bad_asym, general_doc=gen, questions_doc=qs
    )
    assert any("missing required id" in e for e in errs)
    assert any("nonexistent-contributor-slug" in e for e in errs)
    assert any("T-9999" in e for e in errs)
    assert any("does/not/exist.md" in e for e in errs)


def test_cross_checks_reject_absolute_and_parent_traversal_paths() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")

    abs_readme = str((validate_schemas.REPO / "README.md").resolve())
    bad_asym = copy.deepcopy(asym)
    bad_asym["lower_bounds"][0]["review_artifact"] = abs_readme
    bad_gen = copy.deepcopy(gen)
    bad_gen["theorems"][0]["repo_refs"] = ["packing/../README.md"]
    errs = validate_schemas.asymptotic_register_checks(
        bad_asym, general_doc=bad_gen, questions_doc=qs
    )
    assert any("repository-relative without '..'" in e and abs_readme in e for e in errs)
    assert any(
        "repository-relative without '..'" in e and "packing/../README.md" in e for e in errs
    )


def test_cross_checks_reject_duplicates_mismatches_aliases_and_themes() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")

    bad_asym = copy.deepcopy(asym)
    bad_asym["upper_bounds"][0]["constant"] = "1"
    bad_asym["upper_bounds"][0]["standing"] = "erroneous"
    bad_asym["upper_bounds"][1]["id"] = bad_asym["upper_bounds"][0]["id"]
    bad_asym["fixed_deficit_families"][1]["deficit"] = bad_asym["fixed_deficit_families"][0][
        "deficit"
    ]
    # Aliased rows (canonical_id set) must not carry contributors.
    aliased = next(row for row in bad_asym["lower_bounds"] if row.get("canonical_id"))
    aliased["contributors"] = ["evan-daniel"]

    bad_gen = copy.deepcopy(gen)
    bad_gen["themes"].append(dict(bad_gen["themes"][0]))
    bad_gen["theorems"][0]["theme"] = "undeclared_theme"

    bad_qs = copy.deepcopy(qs)
    # Linking an aliased A-NNN row in open-questions.related_ids must fail.
    bad_qs["questions"][0]["related_ids"] = [aliased["id"], "Z-999"]

    errs = validate_schemas.asymptotic_register_checks(
        bad_asym, general_doc=bad_gen, questions_doc=bad_qs
    )
    assert any("must not carry a constant key" in e for e in errs)
    assert any("status/standing erroneous mismatch" in e for e in errs)
    assert any("asymptotic-waste-bounds: duplicate ids" in e for e in errs)
    assert any("duplicate deficits" in e for e in errs)
    assert any("must not carry contributors" in e for e in errs)
    assert any("general-theorems.themes: duplicate keys" in e for e in errs)
    assert any("undeclared theme 'undeclared_theme'" in e for e in errs)
    assert any(f"unknown or non-canonical related_id {aliased['id']}" in e for e in errs)
    assert any("unknown or non-canonical related_id Z-999" in e for e in errs)


def test_inline_yaml_hash_detector_handles_edge_cases() -> None:
    good = (
        "# Full-line comment #123 is fine\n"
        'title: "quoted #123"   \n'
        "items:\n"
        "  - note: >\n"
        "      block scalar with #1290 and #1306\n"
    )
    assert _inline_yaml_hash_comments(good) == []

    bad_unquoted = "note: reviewed in #1290\n"
    assert len(_inline_yaml_hash_comments(bad_unquoted)) == 1

    bad_after_quote = 'note: "quoted" # "dropped comment"\n'
    assert len(_inline_yaml_hash_comments(bad_after_quote)) == 1


@pytest.mark.parametrize(
    "data_file",
    [
        "asymptotic-waste-bounds.yaml",
        "general-theorems.yaml",
        "open-questions.yaml",
    ],
)
def test_no_unquoted_yaml_hash_truncation(data_file: str) -> None:
    """No inline YAML '#' comments may silently truncate scalar values in the registers."""
    raw = (FRONTIER / data_file).read_text(encoding="utf-8")
    assert _inline_yaml_hash_comments(raw) == []


def test_math_correctness_review_invariants() -> None:
    """Guards Review E and computed mathematical invariants across the three registers."""
    from cases.asymptotic import deficiency_family as family  # noqa: PLC0415

    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")
    results_doc = yaml.safe_load((FRONTIER / "results.yaml").read_text(encoding="utf-8"))
    results_by_id = {row["id"]: row for row in results_doc["results"]}

    upper_by_id = {row["id"]: row for row in asym["upper_bounds"]}
    lower_by_id = {row["id"]: row for row in asym["lower_bounds"]}
    defic_by_id = {row["id"]: row for row in asym["deficiency_upper_bounds"]}
    pending_by_id = {row["id"]: row for row in asym["pending_intake"]}
    above_by_id = {row["id"]: row for row in asym["above_integer_bounds"]}
    fixed_by_id = {row["id"]: row for row in asym["fixed_deficit_families"]}
    related_by_id = {row["id"]: row for row in asym["related_results"]}
    theorems_by_id = {row["id"]: row for row in gen["theorems"]}
    errata_by_id = {row["id"]: row for row in gen["errata"]}
    q_by_id = {row["id"]: row for row in qs["questions"]}

    # E8: zero hand-typed rungs anywhere; rungs derive conservatively from results.yaml.
    assert validate_schemas.derive_row_rungs(theorems_by_id["G-002"], results_by_id) == {
        "V": 3,
        "C": 3,
        "S": 4,
    }
    assert validate_schemas.derive_row_rungs(fixed_by_id["A-038"], results_by_id) == {
        "V": 3,
        "C": 0,
        "S": 4,
    }
    assert validate_schemas.derive_row_rungs(upper_by_id["A-006"], results_by_id) == {
        "V": 3,
        "C": 1,
        "S": 5,
    }
    assert validate_schemas.derive_row_rungs(upper_by_id["A-007"], results_by_id) == {
        "V": 3,
        "C": 1,
        "S": 4,
    }
    assert "T-498" in related_by_id["A-025"]["result_ids"]
    assert "T-493" in lower_by_id["A-008"]["result_ids"]
    assert "T-499" in above_by_id["A-029"]["result_ids"]
    assert "T-500" in above_by_id["A-029"]["result_ids"]
    assert "T-480" in theorems_by_id["G-020"]["result_ids"]

    # E1: G-015 rigidity claims match n-005, n-028, n-040 case records.
    g15_claims = {c["n"]: c["property"] for c in theorems_by_id["G-015"]["rigidity_claims"]}
    assert g15_claims == {5: "locally-rigid", 28: "locally-rigid", 40: "undetermined"}

    # E3: Karimi split out of G-011 into standalone G-026 (not transient, 5,601 counts).
    assert theorems_by_id["G-011"]["authors"] == ["Erich Friedman"]
    assert theorems_by_id["G-026"]["authors"] == ["Mohsen Karimi"]
    assert theorems_by_id["G-026"]["status"] != "transient"
    assert "5,601" in theorems_by_id["G-026"]["scope"]

    # E9/E12: deficiency_family.leader_summary() matches A-019, A-020, and A-024 regimes.
    summary = family.leader_summary()
    assert f"{summary['hosono_first_beats_daniel']:,}" in defic_by_id["A-019"]["regime"]
    assert f"{summary['daniel_last_strict_win_vs_hosono']:,}" in defic_by_id["A-019"]["regime"]
    runs = [
        f"{lo}..{hi}" if lo < hi else str(lo)
        for lo, hi in summary["daniel_sole_lead_runs_below_45"]
    ]
    led = f"at k = {', '.join(runs[:-1])}, and {runs[-1]};"
    assert led in defic_by_id["A-019"]["regime"]
    corollary = " ".join(defic_by_id["A-019"]["corollary"].split())
    tie = summary["hosono_first_ties_daniel"]
    assert f"from 40 to {tie - 1:,} but" in corollary
    assert f"ties it first at {tie:,}, is first smaller at" in corollary
    assert f"every k from {summary['hosono_permanent_strict_lead_from']:,}" in corollary
    ryu_wins = [
        k
        for k, value in family.fang_theorem_a.RYU_THEOREM_1_6.items()
        if 40 <= k < tie and value < family.daniel_layers(k)
    ]
    assert ryu_wins == [10**5]
    assert "but Ryu's Theorem 1.6 value at 10^5." in corollary
    arslanov = [k for k in range(12, 200) if k - 1 < family.daniel_layers(k)]
    assert arslanov == [*range(12, 28), 29, 30, 31]
    case = " ".join(defic_by_id["A-019"]["complementary_case"].split())
    assert "k - 1 (T-517, from k = 12) is smaller at 12 to 27 and 29 to 31" in case
    a17_note = " ".join(defic_by_id["A-017"]["record_scope"]["assessment"]["note"].split())
    assert (
        f"is first smaller than Daniel's bound at k = {summary['hosono_first_beats_daniel']:,}"
        f", and is smaller at every k from {summary['hosono_permanent_strict_lead_from']:,}."
    ) in a17_note
    # G-026: the deficiency bounds that lead over Karimi's counts, K = 35 to 100.
    fang_two = [
        k
        for k in range(35, 101)
        if family.fang.theorem_two(k)
        <= min(family.daniel_layers(k), family.fang_theorem_a.theorem_a(k))
    ]
    assert fang_two == [36, 37, 38, 39]
    assert all(
        min(family.daniel_layers(k), family.fang_theorem_a.theorem_a(k))
        < min(family.wand125_theorem_1(k), family.ryu_theorem_1_3(k), k - 1)
        for k in range(35, 101)
    )
    assert (
        "Daniel, A-019, and Fang, A-020, the smallest at K = 35 to 100 except 36 to 39, "
        "where Fang's Theorem 2, A-017, is smaller or ties"
    ) in theorems_by_id["G-026"]["note"]
    least = " ".join(defic_by_id["A-020"]["corollary"].split())
    assert f"the family at {summary['fang_a_strictly_least_count']:,} of 42" in least
    assert f"{summary['daniel_last_tie_vs_hosono']:,}" in defic_by_id["A-019"]["regime"]
    assert f"{summary['fang_a_last_strict_win_vs_hosono']:,}" in defic_by_id["A-020"]["regime"]
    assert f"{summary['fang_a_last_tie_vs_hosono']:,}" in defic_by_id["A-020"]["regime"]
    assert f"{summary['hosono_first_global_tie']:,}" in defic_by_id["A-024"]["regime"]
    assert f"{summary['hosono_first_strict_global_lead']:,}" in defic_by_id["A-024"]["regime"]
    assert f"{summary['hosono_permanent_strict_lead_from']:,}" in defic_by_id["A-024"]["regime"]

    # E15: no stale "NOT IN THE REGISTER" notes remain in asymptotic-waste-bounds.yaml.
    raw_asym = (FRONTIER / "asymptotic-waste-bounds.yaml").read_text(encoding="utf-8")
    assert "NOT IN THE REGISTER" not in raw_asym

    # E16: E-001/002/004 no longer refuted; E-008 separates D-304 from archive slips.
    assert errata_by_id["E-001"]["status"] == "proof_flawed"
    assert errata_by_id["E-002"]["status"] == "proof_flawed"
    assert errata_by_id["E-004"]["status"] == "unproved"
    assert errata_by_id["E-008"]["defect_ids"] == ["D-304"]

    # E14 / E26 / E28 / E29 / E30 / E31: reviewed promotions, pending items, and citations.
    assert "A-032" in above_by_id
    assert above_by_id["A-032"]["evidence_class"] == "review_audited"
    assert upper_by_id["A-045"]["standing"] == "historical"
    assert upper_by_id["A-048"]["evidence_class"] == "review_audited"
    assert upper_by_id["A-053"]["evidence_class"] == "review_audited"
    for reviewed_low in ("A-047", "A-049", "A-050", "A-051", "A-052", "A-054"):
        assert lower_by_id[reviewed_low]["evidence_class"] == "review_audited"
    assert "A-046" in pending_by_id
    assert theorems_by_id["G-012"]["authors"] == ["Greg Martin"]
    assert theorems_by_id["G-022"]["year"] == 2022
    assert "Göbel" not in q_by_id["Q-003"]["attributed_to"]
    assert "Conjecture 6.21" not in q_by_id["Q-007"]["current_state"]
    assert "T-464" in q_by_id["Q-013"]["related_ids"]
    assert "68073/547596200" in q_by_id["Q-025"]["current_state"]
    assert r"k \ge 2" in q_by_id["Q-012"]["statement"]
    # think-ihnq: Q-022 keeps Daniel's s(n) not in Z hypothesis, since s(32) = 6 = 2 s(8)
    # (T-051, T-084) is equality at a non-square n with an integral optimum.
    for field in ("statement", "table_bound"):
        assert q_by_id["Q-022"][field].startswith(r"s(n) \notin \mathbb{Z} \implies ")
    assert "s(n) is not an integer" in q_by_id["Q-022"]["popover_prose"]
    assert "s(32) = 6 = 2 s(8)" in q_by_id["Q-022"]["current_state"]
    assert "(2k - 1)^2 + 4" in above_by_id["A-030"]["display_bound"]

    # Round 5 invariants: weak ceiling in G-019, 0.4877 in Q-016, no m-collision in Q-021,
    # G-016 formalization role for Hosono, and fixed_deficit_families verified rung guard.
    assert r"\le 38200/9977" in theorems_by_id["G-019"]["table_bound"]
    assert "0.4877" in q_by_id["Q-016"]["current_state"]
    assert "(b + 1)" in q_by_id["Q-021"]["current_state"]
    assert theorems_by_id["G-016"]["contributor_roles"]["hiroaki-hosono"] == "formalization"

    bad_asym = copy.deepcopy(asym)
    bad_asym["fixed_deficit_families"][0]["standing"] = "verified"
    bad_asym["fixed_deficit_families"][0]["result_ids"] = []
    bad_asym["fixed_deficit_families"][0]["evidence_class"] = "elementary"
    errs = validate_schemas.asymptotic_register_checks(
        bad_asym, general_doc=gen, questions_doc=qs
    )
    assert any("standing 'verified' requires load-bearing result_ids" in e for e in errs)


def test_retrieved_local_paths_exist() -> None:
    """Every asymptotic row claiming retrieved: true with a local path must resolve."""
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    resources = FRONTIER.parent / "resources"
    missing: list[str] = []
    sections = ("upper_bounds", "lower_bounds", "deficiency_upper_bounds", "related_results")
    for section in sections:
        for row in asym.get(section, []):
            local = row.get("local")
            if row.get("retrieved") is not True or not local:
                continue
            rel = str(local)
            exts = (".pdf", ".tex", ".md", ".txt", ".html")
            candidates = [resources / rel, *(resources / f"{rel}{ext}" for ext in exts)]
            if not any(path.exists() for path in candidates):
                missing.append(f"{row['id']}: {rel}")
    assert not missing, f"missing retrieved local paths: {missing}"
