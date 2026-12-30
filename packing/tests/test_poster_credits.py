"""Schema, semantic, horizon-assembly, and coverage tests for `devtools.poster_credits`."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml

from devtools import atlas_print_font, build_known_best_atlas, poster_credits, validate_schemas
from sqpack.contributors import load_contributors
from sqpack.yamlio import load_yaml

PACKING = Path(__file__).resolve().parent.parent
STAGING_325_1024 = PACKING / "storage/local/staging/frontier-325-1024"
SCHEMA_SRC = PACKING / "atlas/known-best/poster-credits.schema.yaml"


def _minimal_doc() -> dict[str, Any]:
    return {
        "softschema": {
            "contract": poster_credits.CONTRACT,
            "schema": "poster-credits.schema.yaml",
            "envelope": poster_credits.ENVELOPE,
            "status": "enforced",
        },
        "poster_credits": {
            "credit_scope": [1, 324],
            "chronology_policy": "Earliest evidenced date, preserving precision.",
            "categories": [
                {
                    "key": "packings",
                    "prefix": "Best packings due to",
                    "description": "Packing authors.",
                },
                {
                    "key": "lower_bounds",
                    "prefix": "Lower bounds due to",
                    "description": "Lower-bound authors.",
                },
                {
                    "key": "optimality",
                    "prefix": "Optimality proofs due to",
                    "description": "Optimality proof authors.",
                },
                {
                    "key": "formalizations",
                    "prefix": "Formalizations",
                    "description": "Formalization authors.",
                },
            ],
            "entries": [
                {
                    "label": "Göbel",
                    "contributor_id": "f-gobel",
                    "entity_kind": "person",
                    "aliases": ["Frits Göbel"],
                    "credits": [
                        {
                            "category": "packings",
                            "first_date": "1979",
                            "horizon_min_n": 5,
                            "sources": ["[Göbel 1979]"],
                        },
                        {
                            "category": "lower_bounds",
                            "first_date": "1979",
                            "horizon_min_n": 5,
                            "sources": ["[Göbel 1979]"],
                        },
                        {
                            "category": "optimality",
                            "first_date": "1979",
                            "horizon_min_n": 5,
                            "sources": ["[Göbel 1979]"],
                        },
                    ],
                },
                {
                    "label": "Vlasenko",
                    "contributor_id": "andrey-vlasenko",
                    "entity_kind": "person",
                    "aliases": ["chelokot", "Andrey Vlasenko"],
                    "credits": [
                        {
                            "category": "formalizations",
                            "first_date": "2026-08-29",
                            "horizon_min_n": 2,
                            "provers": ["Lean"],
                            "sources": ["T-238"],
                        },
                    ],
                },
            ],
        },
    }


def _write_temp_registry(tmp_path: Path, doc: dict[str, Any]) -> Path:
    (tmp_path / "poster-credits.schema.yaml").write_text(
        SCHEMA_SRC.read_text(encoding="utf-8"), encoding="utf-8"
    )
    target = tmp_path / "poster-credits.yaml"
    target.write_text(
        yaml.safe_dump(doc, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return target


def test_committed_registry_passes_schema_and_softschema_contract() -> None:
    path = validate_schemas.POSTER_CREDITS
    assert path == poster_credits.DEFAULT_POSTER_CREDITS_PATH
    assert path in validate_schemas.corpus_paths()[1]
    assert validate_schemas.check(path) == []

    raw = load_yaml(path.read_text(encoding="utf-8"))
    assert raw["softschema"] == {
        "contract": "packing.squares:PosterCredits/v1",
        "schema": "poster-credits.schema.yaml",
        "envelope": "poster_credits",
        "status": "enforced",
    }
    assert set(raw) == {"softschema", "poster_credits"}


def test_foreign_key_integrity_and_identity_separation() -> None:
    registry = poster_credits.load_poster_credits()
    people = load_contributors()
    by_label = {entry.label: entry for entry in registry.entries}

    assert registry.credit_scope == (1, 1024)
    assert len(by_label) == len(registry.entries)

    seen_ids: set[str] = set()
    for entry in registry.entries:
        if entry.contributor_id is not None:
            assert entry.contributor_id not in seen_ids
            seen_ids.add(entry.contributor_id)
            person = people.by_id[entry.contributor_id]
            assert entry.label == (person.surname or person.display_name)

    # chelokot resolves to Vlasenko with no alias duplication.
    assert "chelokot" not in by_label
    assert by_label["Vlasenko"].contributor_id == "andrey-vlasenko"
    assert "chelokot" in by_label["Vlasenko"].aliases

    # Mishapolk resolves to Polkovskyi via mykhailo-polkovskyi profile surname.
    assert "Mishapolk" not in by_label
    assert by_label["Polkovskyi"].contributor_id == "mykhailo-polkovskyi"
    assert "Mishapolk" in by_label["Polkovskyi"].aliases

    # Michael Lingzhi Li is NOT linked to can-li.
    assert by_label["Li"].contributor_id is None
    assert "Michael Lingzhi Li" in by_label["Li"].aliases

    # Mira (Mira-acc) and Mira Cult (Mira-Cult) are distinct identities.
    assert by_label["Mira"].contributor_id == "mira"
    assert by_label["Mira Cult"].contributor_id is None

    # Non-printable emoji stripped from display label, raw spelling kept in aliases.
    assert "😼" not in by_label["Cats and boxes"].label
    assert "Cats and boxes 😼" in by_label["Cats and boxes"].aliases


def test_all_labels_have_complete_print_font_glyph_coverage() -> None:
    registry = poster_credits.load_poster_credits()
    for italic in (False, True):
        face = atlas_print_font.design(italic=italic)
        for entry in registry.entries:
            missing = [ch for ch in entry.label if ord(ch) not in face.glyphs]
            assert missing == [], (
                f"{entry.label!r} missing glyphs in italic={italic}: {missing}"
            )


def test_credits_for_horizon_counts_chronology_and_dynamic_provers() -> None:
    registry = poster_credits.load_poster_credits()

    # Tiny horizon omits empty categories cleanly.
    assert poster_credits.credits_for_horizon(registry, 1) == ()

    # At n = 4 only Lean formalizations are active (Lee HOL Light starts at n = 5).
    g4 = {g.key: g for g in poster_credits.credits_for_horizon(registry, 4)}
    assert "packings" not in g4
    assert g4["formalizations"].prefix == "Formalizations (Lean) by"
    assert g4["formalizations"].names == ("Vlasenko", "Daniel", "Karakuş")

    # At n = 5 HOL Light joins Lean in deterministic order.
    g5 = {g.key: g for g in poster_credits.credits_for_horizon(registry, 5)}
    assert g5["packings"].names == ("Göbel",)
    assert g5["formalizations"].prefix == "Formalizations (Lean, HOL Light) by"
    assert g5["formalizations"].names == ("Vlasenko", "Daniel", "Karakuş", "Lee")

    # Horizon counts across 100, 324, 1024 grow monotonically with real min_n values.
    g100 = {g.key: g for g in poster_credits.credits_for_horizon(registry, 100)}
    g324 = {g.key: g for g in poster_credits.credits_for_horizon(registry, 324)}
    g1024 = {g.key: g for g in poster_credits.credits_for_horizon(registry, 1024)}

    # Bailey joins every horizon's packings at 72 since the adoption of 27 December 2026
    # (T-532, think-307l), and Dewever (Nevska) joins 324 and 1024 at 304 since the
    # adoption of 28 December 2026 (T-575, #1443).
    assert len(g100["packings"].names) == 25
    assert len(g324["packings"].names) == 35
    assert len(g1024["packings"].names) == 45
    # Printed lower_bounds exclude metadata-only method/historical acknowledgments
    # (Burns, Mira, Massaccesi, Tokoharu, Levy), matching credit-attributions.json policy.
    # Bailey joins every horizon's lower_bounds at 41 since Wave 6 PR 2 (T-553, #1468).
    assert len(g100["lower_bounds"].names) == 37
    assert len(g324["lower_bounds"].names) == 39
    assert len(g1024["lower_bounds"].names) == 39
    assert "Park" in g100["lower_bounds"].names
    for ack_name in ("Burns", "Mira", "Massaccesi", "Tokoharu", "Levy"):
        assert ack_name not in g1024["lower_bounds"].names
    g1024_all = {
        g.key: g
        for g in poster_credits.credits_for_horizon(
            registry, 1024, include_acknowledgments=True
        )
    }
    assert len(g1024_all["lower_bounds"].names) == 44
    for ack_name in ("Burns", "Mira", "Massaccesi", "Tokoharu", "Levy"):
        assert ack_name in g1024_all["lower_bounds"].names
    assert "Levy" in g1024["optimality"].names
    assert len(g100["optimality"].names) == 24
    assert len(g324["optimality"].names) == 25
    assert len(g1024["optimality"].names) == 25
    assert len(g100["formalizations"].names) == 13
    assert len(g324["formalizations"].names) == 13
    assert len(g1024["formalizations"].names) == 13

    # Verify chronological ordering invariants and absence of alias duplicates.
    for groups in (g100, g324, g1024):
        for group in groups.values():
            assert len(group.names) == len(set(group.names))
            assert "chelokot" not in group.names
            assert "Mishapolk" not in group.names

    assert g1024["packings"].names[:5] == (
        "Göbel",
        "Trump",
        "Wainwright",
        "Hämäläinen",
        "Stenlund",
    )
    assert g1024["packings"].names[-2:] == ("DeVincentis", "hmbelvedere")
    assert g1024["lower_bounds"].names[:4] == ("Göbel", "Stromquist", "Friedman", "El Moumni")
    assert g1024["optimality"].names[:4] == ("Göbel", "Stromquist", "Friedman", "El Moumni")
    assert g1024["formalizations"].names[:3] == ("Vlasenko", "Daniel", "Hosono")
    assert g1024["formalizations"].names[-2:] == ("Karakuş", "Lee")
    assert "Kristiansen" not in g324["packings"].names
    assert "Kristiansen" in g1024["packings"].names
    assert "Green" not in g100["lower_bounds"].names
    assert "Green" in g324["lower_bounds"].names


def test_dynamic_prover_formatting_handles_single_and_combined_provers(tmp_path: Path) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"][1]["credits"][0]["provers"] = ["HOL Light"]
    path = _write_temp_registry(tmp_path, doc)
    registry = poster_credits.load_poster_credits(path)
    groups = {g.key: g for g in poster_credits.credits_for_horizon(registry, 10)}
    assert groups["formalizations"].prefix == "Formalizations (HOL Light) by"


def test_audit_coverage_passes_on_committed_and_staged_horizons() -> None:
    registry = poster_credits.load_poster_credits()
    extra = (STAGING_325_1024,) if STAGING_325_1024.is_dir() else ()
    assert poster_credits.audit_coverage(registry, frontier_dirs=extra) == []


def test_audit_coverage_reports_uncovered_frontier_contributor(tmp_path: Path) -> None:
    registry = poster_credits.load_poster_credits()
    fake_frontier = tmp_path / "extra-frontier"
    fake_frontier.mkdir()
    (fake_frontier / "n-0999.md").write_text(
        "---\n"
        "packing:\n"
        "  n: 999\n"
        "  status: open\n"
        "  reported_upper_bound:\n"
        "    value: '31.5'\n"
        "    found_by: ['Unregistered Example Finder']\n"
        "  reported_lower_bound:\n"
        "    value: '31.1'\n"
        "    proved_by: ['Unregistered Example Prover']\n"
        "---\n",
        encoding="utf-8",
    )
    problems = poster_credits.audit_coverage(registry, frontier_dirs=(fake_frontier,))
    assert any("Unregistered Example Finder" in err for err in problems)
    assert any("Unregistered Example Prover" in err for err in problems)


def test_negative_duplicate_label(tmp_path: Path) -> None:
    doc = _minimal_doc()
    dup = copy.deepcopy(doc["poster_credits"]["entries"][0])
    del dup["contributor_id"]
    dup["label"] = "göbel"
    doc["poster_credits"]["entries"].append(dup)
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match="duplicate contributor label"):
        poster_credits.load_poster_credits(path)


def test_negative_unknown_contributor_id(tmp_path: Path) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"][0]["contributor_id"] = "nonexistent-person"
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match="not found"):
        poster_credits.load_poster_credits(path)


def test_negative_mismatched_surname_label(tmp_path: Path) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"][1]["label"] = "chelokot"
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match="canonical label 'Vlasenko'"):
        poster_credits.load_poster_credits(path)


@pytest.mark.parametrize(
    ("bad_date", "match"),
    [
        ("2026-02-30", "invalid first_date"),
        ("2026-10-01T12:00:00", "schema validation failed"),
        ("2026/10/01", "schema validation failed"),
    ],
)
def test_negative_bad_first_date(tmp_path: Path, bad_date: str, match: str) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"][0]["credits"][0]["first_date"] = bad_date
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match=match):
        poster_credits.load_poster_credits(path)


def test_negative_missing_required_fields_and_provers_contract(tmp_path: Path) -> None:
    # Missing required sources field.
    doc = _minimal_doc()
    del doc["poster_credits"]["entries"][0]["credits"][0]["sources"]
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match="schema validation failed"):
        poster_credits.load_poster_credits(path)

    # Missing required provers on formalizations credit.
    doc2 = _minimal_doc()
    del doc2["poster_credits"]["entries"][1]["credits"][0]["provers"]
    path2 = _write_temp_registry(tmp_path, doc2)
    with pytest.raises(poster_credits.PosterCreditsError, match="schema validation failed"):
        poster_credits.load_poster_credits(path2)

    # Unexpected provers on non-formalizations credit.
    doc3 = _minimal_doc()
    doc3["poster_credits"]["entries"][0]["credits"][0]["provers"] = ["Lean"]
    path3 = _write_temp_registry(tmp_path, doc3)
    with pytest.raises(poster_credits.PosterCreditsError, match="schema validation failed"):
        poster_credits.load_poster_credits(path3)


def test_negative_unprintable_label_glyph(tmp_path: Path) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"].append(
        {
            "label": "Cats and boxes 😼",
            "entity_kind": "handle",
            "credits": [
                {
                    "category": "packings",
                    "first_date": "2026",
                    "horizon_min_n": 100,
                    "sources": ["[evand square-packing 2026-12-09]"],
                }
            ],
        }
    )
    path = _write_temp_registry(tmp_path, doc)
    with pytest.raises(poster_credits.PosterCreditsError, match="missing from retained"):
        poster_credits.load_poster_credits(path)


def test_validate_schemas_check_enforces_poster_credits_semantics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    doc = _minimal_doc()
    doc["poster_credits"]["entries"][1]["label"] = "chelokot"
    path = _write_temp_registry(tmp_path, doc)
    monkeypatch.setattr(validate_schemas, "POSTER_CREDITS", path)
    problems = validate_schemas.check(path)
    assert len(problems) == 1
    assert "canonical label 'Vlasenko'" in problems[0]


def test_consolidated_credit_paragraphs_shared_with_known_best_atlas() -> None:
    """Both `build_known_best_atlas` and `render_poster_n1024` share `PosterCredits/v1`."""
    paragraphs = build_known_best_atlas.consolidated_credit_paragraphs(324)
    assert [p.key for p in paragraphs] == ["packing", "lower-bound", "optimality"]
    assert paragraphs[0].clauses[0].prefix == "Best packings due to"
    assert len(paragraphs[0].names) == 35  # 34 before Dewever joined at 304 (T-575)
    assert paragraphs[1].clauses[0].prefix == "Lower bounds due to"
    assert len(paragraphs[1].names) == 39  # 38 before Bailey joined at 41 (T-553)
    assert len(paragraphs[2].clauses) == 2
    assert paragraphs[2].clauses[0].prefix == "Optimality proofs due to"
    assert paragraphs[2].clauses[1].prefix == "formalizations (Lean, HOL Light) by"

    separate = build_known_best_atlas.consolidated_credit_paragraphs(
        1024, combined_optimality_clause=False
    )
    assert [p.key for p in separate] == [
        "packing",
        "lower-bound",
        "optimality",
        "formalizations",
    ]
    assert len(separate[0].names) == 45  # 44 before Dewever joined at 304 (T-575)


def test_audit_coverage_rejects_active_author_marked_as_acknowledgment(tmp_path: Path) -> None:
    raw = load_yaml(
        (PACKING / "atlas/known-best/poster-credits.yaml").read_text(encoding="utf-8")
    )
    for entry in raw["poster_credits"]["entries"]:
        if entry["label"] == "Stromquist":
            for credit in entry["credits"]:
                if credit["category"] == "lower_bounds":
                    credit["standing"] = "acknowledgment"
    path = _write_temp_registry(tmp_path, raw)
    registry = poster_credits.load_poster_credits(path)
    problems = poster_credits.audit_coverage(registry)
    assert any("Stromquist" in err and "expected 'printed'" in err for err in problems)


def test_cli_check_and_summary(capsys: pytest.CaptureFixture[str]) -> None:
    status = poster_credits.main(["--check", "--max-n", "324", "--summary"])
    assert status == 0
    out = capsys.readouterr().out
    assert "OK poster-credits.yaml:" in out
    assert "Best packings due to " in out
    assert "Lower bounds due to " in out
    assert "Optimality proofs due to " in out
    assert "Formalizations (Lean, HOL Light) by " in out
