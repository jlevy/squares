"""A local link must survive moving the checkout to the CI runner."""

from __future__ import annotations

from pathlib import Path

import pytest

from devtools import check_documentation
from devtools.check_documentation import _link_problems, _main_link_problems


def test_only_declared_cargo_outputs_are_outside_document_map(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rustdoc licenses are generated; ordinary target-named paths stay checked."""
    generated = tmp_path / "packing/sqsearch/target/doc/static.files/SourceSerif4-LICENSE.md"
    exact_generated = tmp_path / "packing/sqverify_exact/target/doc/static.files/LICENSE.md"
    native_generated = tmp_path / "packing/n17_kernel_verify/target/doc/static.files/LICENSE.md"
    authored = tmp_path / "docs/target/README.md"
    similar = tmp_path / "packing/sqsearch/target-not-generated/README.md"
    for path in (generated, exact_generated, native_generated, authored, similar):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Document\n")
    synopsis = tmp_path / "SYNOPSIS.md"
    synopsis.write_text("# Synopsis\n")
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    monkeypatch.setattr(check_documentation, "MAP", tmp_path / "docs/project/document-map.yaml")
    monkeypatch.setattr(check_documentation, "is_vendored", lambda _: False)
    monkeypatch.setattr(check_documentation, "LAYOUT_PENDING", frozenset())
    monkeypatch.setattr(
        check_documentation,
        "load_map",
        lambda: {
            "documents": [],
            "collections": [],
            "exclusions": [{"pattern": "SYNOPSIS.md"}],
        },
    )
    assert check_documentation.check() == [
        "unmapped durable document: docs/target/README.md",
        "unmapped durable document: packing/sqsearch/target-not-generated/README.md",
    ]


def test_glob_collections_cover_docs_and_explicit_entries_override(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Regular Markdown glob collections need no softschema, and explicit documents override."""
    footer = f"\n<!-- {check_documentation.FOOTER} -->\n"
    review = tmp_path / "docs/project/reviews/review-2026-12-24-live.md"
    old_review = tmp_path / "docs/project/reviews/review-2026-12-23-old.md"
    readme = tmp_path / "README.md"
    stray = tmp_path / "stray.md"
    for path in (review, old_review, readme, stray):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {path.stem}\n{footer}", encoding="utf-8")

    document_map = {
        "documents": [
            {
                "path": "README.md",
                "role": "orientation",
                "authority": "definitive",
                "lifecycle": "maintained",
            },
            {
                "path": "docs/project/reviews/review-2026-12-23-old.md",
                "role": "review",
                "authority": "record",
                "lifecycle": "superseded",
                "superseded_by": "README.md",
            },
        ],
        "collections": [
            {
                "pattern": "docs/project/reviews/review-*.md",
                "role": "review",
                "authority": "record",
                "lifecycle": "retained",
            }
        ],
        "exclusions": [],
    }
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    monkeypatch.setattr(check_documentation, "MAP", tmp_path / "docs/project/document-map.yaml")
    monkeypatch.setattr(check_documentation, "is_vendored", lambda _: False)
    monkeypatch.setattr(check_documentation, "LAYOUT_PENDING", frozenset())
    monkeypatch.setattr(check_documentation, "load_map", lambda: document_map)

    assert check_documentation.check() == ["unmapped durable document: stray.md"]
    live_entry = check_documentation.resolve_entry(
        "docs/project/reviews/review-2026-12-24-live.md", document_map
    )
    old_entry = check_documentation.resolve_entry(
        "docs/project/reviews/review-2026-12-23-old.md", document_map
    )
    assert live_entry is not None
    assert live_entry["lifecycle"] == "retained"
    assert old_entry is not None
    assert old_entry["lifecycle"] == "superseded"
    assert old_entry["superseded_by"] == "README.md"


def test_overlapping_collections_are_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two glob collections matching the same file fail unambiguously."""
    footer = f"\n<!-- {check_documentation.FOOTER} -->\n"
    review = tmp_path / "docs/project/reviews/review-2026-12-24-overlap.md"
    review.parent.mkdir(parents=True, exist_ok=True)
    review.write_text(f"# Review\n{footer}", encoding="utf-8")

    document_map = {
        "documents": [],
        "collections": [
            {
                "pattern": "docs/project/reviews/*.md",
                "role": "review",
                "authority": "record",
                "lifecycle": "retained",
            },
            {
                "pattern": "docs/project/reviews/review-*.md",
                "role": "review",
                "authority": "record",
                "lifecycle": "retained",
            },
        ],
        "exclusions": [],
    }
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    monkeypatch.setattr(check_documentation, "MAP", tmp_path / "docs/project/document-map.yaml")
    monkeypatch.setattr(check_documentation, "is_vendored", lambda _: False)
    monkeypatch.setattr(check_documentation, "LAYOUT_PENDING", frozenset())
    monkeypatch.setattr(check_documentation, "load_map", lambda: document_map)

    assert check_documentation.check() == [
        (
            "document map collections cover paths more than once: "
            "['docs/project/reviews/review-2026-12-24-overlap.md']"
        )
    ]


# Exercise the link scanner directly; a whole document-map fixture would hide the case.
# pyright: reportPrivateUsage=false


def test_existing_absolute_link_is_rejected_but_relative_link_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    target = tmp_path / "proof.md"
    target.write_text("# Proof\n")
    report = tmp_path / "report.md"
    report.write_text("[Proof](proof.md)\n")
    assert _link_problems(report) == []
    report.write_text(f"[Proof]({target.as_posix()})\n")
    problems = _link_problems(report)
    assert len(problems) == 1
    assert "absolute local link" in problems[0]


def test_a_link_quoted_in_a_fenced_code_block_is_not_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A quoted line of another file keeps its links as text; outside the fence they count."""
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    report = tmp_path / "report.md"
    quoted = "| [Row](docs/elsewhere.md) | record |"
    report.write_text(f"Text.\n\n```\n{quoted}\n```\n\n~~~~text\n{quoted}\n~~~~\n")
    assert _link_problems(report) == []
    # A shorter or other fence does not close it; an unclosed fence runs to the end.
    report.write_text(f"````\n```\n{quoted}\n~~~\n{quoted}\n")
    assert _link_problems(report) == []
    report.write_text(f"```\n{quoted}\n```\n{quoted}\n")
    assert _link_problems(report) == ["report.md: dead link -> docs/elsewhere.md"]


def test_a_link_to_main_is_held_to_the_tree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GitHub does not redirect a moved file, so a `main` address must name one that is here."""
    monkeypatch.setattr(check_documentation, "REPO", tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/kept.md").write_text("# Kept\n")
    base = "https://github.com/jlevy/squares"
    report = tmp_path / "report.md"
    report.write_text(
        f"[Kept]({base}/blob/main/docs/kept.md#kept) and <{base}/tree/main/docs>.\n"
        f"Moved: {base}/blob/main/docs/moved.md.\n"
        f"[Pinned]({base}/blob/0123abc/docs/moved.md)\n"
        f"```\n{base}/blob/main/docs/quoted.md\n```\n"
    )
    assert _main_link_problems(report) == ["report.md: dead link to main -> docs/moved.md"]


def test_heading_ids_are_github_slugger_ids() -> None:
    """`_slugs` is kpress's github-slugger port, as GitHub's own ids are. An ASCII-only rule
    let review F1's `#doa-zdens-…` pass the gate; a `\\w` rule then kept `k²`'s superscript,
    which GitHub drops, and dropped decomposed accents, which GitHub keeps (#897)."""
    import unicodedata  # noqa: PLC0415

    slugs = check_documentation._slugs  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    heading = "## Do\u011fa \u00d6zden\u2019s certificate (T-264)\n"
    assert slugs(heading * 2) == {
        "do\u011fa-\u00f6zdens-certificate-t-264",
        "do\u011fa-\u00f6zdens-certificate-t-264-1",
    }
    assert slugs("## Evan Daniel\u2019s certificate (T-257)\n") == {
        "evan-daniels-certificate-t-257"
    }
    # H-252's heading, whose id GitHub renders as `h-252-the-next-member-of-the-k--4-family`.
    assert slugs("# H-252: The Next Member of the k\u00b2 \u2212 4 Family\n") == {
        "h-252-the-next-member-of-the-k--4-family"
    }
    assert slugs("## x\u2082 and \u00bd\n") == {"x-and-"}
    decomposed = unicodedata.normalize("NFD", "\u00d6zden")
    assert slugs(f"## {decomposed}\n") == {unicodedata.normalize("NFD", "\u00f6zden")}
