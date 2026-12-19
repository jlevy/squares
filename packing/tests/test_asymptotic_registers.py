"""Schema and cross-reference checks for asymptotic, general, and open-question registers."""

from __future__ import annotations

import re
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


@pytest.mark.parametrize(
    "data_file",
    [
        "asymptotic-waste-bounds.yaml",
        "general-theorems.yaml",
        "open-questions.yaml",
    ],
)
def test_no_unquoted_yaml_hash_truncation(data_file: str) -> None:
    """Single-line YAML scalars containing ' #' must be quoted so issue refs stay intact."""
    lines = (FRONTIER / data_file).read_text(encoding="utf-8").splitlines()
    in_block = False
    block_indent = 0
    offenders: list[str] = []
    for lineno, line in enumerate(lines, 1):
        stripped = line.lstrip()
        indent = len(line) - len(stripped)
        if in_block:
            if stripped == "" or indent > block_indent:
                continue
            in_block = False
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"^[a-z_]+:\s*[>|][+-]?\s*$", stripped):
            in_block = True
            block_indent = indent
            continue
        if re.search(r"\s#", line):
            match = re.match(r"^\s*-?\s*[a-z_]+:\s*(.*)$", line)
            value = match.group(1) if match else stripped
            quoted = (value.startswith('"') and value.endswith('"')) or (
                value.startswith("'") and value.endswith("'")
            )
            if not quoted:
                offenders.append(f"{data_file}:{lineno}: {line.strip()}")
    assert offenders == []
