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
    assert by_id["Q-025"]["status"] == "disproved"
    assert any(q.get("dynamic_metric") == "first_open_plateau" for q in doc["questions"])
    assert any(q.get("dynamic_metric") == "c_star_staircase" for q in doc["questions"])


def test_schema_rejects_missing_id_empty_rungs_and_duplicate_array_items() -> None:
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    asym_validator = _validator("asymptotic-waste-bounds.schema.yaml")

    bad_no_id = copy.deepcopy(asym)
    del bad_no_id["upper_bounds"][0]["id"]
    assert list(asym_validator.iter_errors(bad_no_id))

    bad_rungs = copy.deepcopy(asym)
    bad_rungs["lower_bounds"][0]["rungs"] = {}
    assert list(asym_validator.iter_errors(bad_rungs))

    bad_dupes = copy.deepcopy(asym)
    bad_dupes["lower_bounds"][0]["contributors"] = ["hakan-karakus", "hakan-karakus"]
    assert list(asym_validator.iter_errors(bad_dupes))

    gen = _load_without_softschema("general-theorems.yaml")
    gen_validator = _validator("general-theorems.schema.yaml")

    bad_gen_rungs = copy.deepcopy(gen)
    bad_gen_rungs["theorems"][0]["rungs"] = {"S": 3}
    assert list(gen_validator.iter_errors(bad_gen_rungs))

    bad_gen_theme = copy.deepcopy(gen)
    bad_gen_theme["theorems"][0]["theme"] = "not_a_theme"
    assert list(gen_validator.iter_errors(bad_gen_theme))

    qs = _load_without_softschema("open-questions.yaml")
    q_validator = _validator("open-questions.schema.yaml")
    bad_q = copy.deepcopy(qs)
    bad_q["questions"][0]["related_ids"] = ["A-013", "A-013"]
    assert list(q_validator.iter_errors(bad_q))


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
    """Guards key corrections from think-10om / think-lp4u across the three registers."""
    asym = _load_without_softschema("asymptotic-waste-bounds.yaml")
    gen = _load_without_softschema("general-theorems.yaml")
    qs = _load_without_softschema("open-questions.yaml")

    pending_by_id = {row["id"]: row for row in asym["pending_intake"]}
    above_by_id = {row["id"]: row for row in asym["above_integer_bounds"]}
    fixed_by_id = {row["id"]: row for row in asym["fixed_deficit_families"]}
    theorems_by_id = {row["id"]: row for row in gen["theorems"]}
    errata_by_id = {row["id"]: row for row in gen["errata"]}
    q_by_id = {row["id"]: row for row in qs["questions"]}

    # think-m52h: G-002 reflects T-180 V3/C3 via T-456
    assert theorems_by_id["G-002"]["status"] == "verified"
    assert theorems_by_id["G-002"]["rungs"] == {"V": 3, "C": 3, "S": 4}
    assert "T-456" in theorems_by_id["G-002"]["result_ids"]

    # think-t34s: A-030 carries the exact T-083 radical, not an O(k^{-3}) remainder
    assert "O(k^{-3})" not in above_by_id["A-030"]["display_bound"]
    assert "(2k - 1)^2 + 4" in above_by_id["A-030"]["display_bound"]

    # think-mt3q: Q-012 restricted to k >= 2
    assert r"k \ge 2" in q_by_id["Q-012"]["statement"]

    # think-ob6y: pending explicit Karakuş 6e51f3b4 claims surfaced under pending_intake
    assert "A-045" in pending_by_id
    assert "1800 L^{3/5}" in pending_by_id["A-045"]["claim"]
    assert "36 L^{2/3}" in pending_by_id["A-045"]["claim"]

    # think-58m8: Erdős #106 rational check recorded cleanly in Q-025
    assert "68073/547596200" in q_by_id["Q-025"]["current_state"]
    assert "136" in q_by_id["Q-025"]["current_state"]

    # think-81kr & think-yw7e: historical backfill IDs and D-304
    assert "T-471" in fixed_by_id["A-038"]["result_ids"]
    assert {"T-470", "T-472"}.issubset(set(theorems_by_id["G-010"]["result_ids"]))
    assert "T-476" in theorems_by_id["G-011"]["result_ids"]
    assert theorems_by_id["G-011"]["year"] == 1997
    assert "T-470" in errata_by_id["E-005"]["result_ids"]
    assert "D-304" in errata_by_id["E-008"]["defect_ids"]
