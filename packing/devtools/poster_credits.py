#!/usr/bin/env python3
"""Softschema-enforced poster print-credits registry loader, assembler, and coverage audit.

Loads `packing/atlas/known-best/poster-credits.yaml`, validates its Draft 2020-12 schema
and repository semantic invariants (contributor foreign keys, canonical print labels,
date parsing, and retained print-font glyph coverage), assembles chronologically ordered
credit groups for any horizon `1..max_n`, and audits upstream frontier/attribution sources
so every active contributor resolves unambiguously without alias duplication.
"""

from __future__ import annotations

import argparse
import functools
import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

import yaml
from jsonschema_rs import Draft202012Validator

from devtools import atlas_credit_attributions, atlas_print_font
from sqpack.contributors import (
    PEOPLE_DIR,
    ContributorError,
    ContributorRegistry,
    load_contributors,
)
from sqpack.yamlio import load_yaml, safe_load

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
DEFAULT_POSTER_CREDITS_PATH = ROOT / "atlas/known-best/poster-credits.yaml"
DEFAULT_ATTRIBUTIONS_PATH = ROOT / "atlas/known-best/credit-attributions.json"
DEFAULT_FRONTIER_DIR = ROOT / "frontier"

CONTRACT = "packing.squares:PosterCredits/v1"
ENVELOPE = "poster_credits"
CATEGORY_KEYS: tuple[str, ...] = (
    "packings",
    "lower_bounds",
    "optimality",
    "formalizations",
)
PROVER_ORDER: tuple[str, ...] = ("Lean", "HOL Light")

_OPTIMALITY_ROLES = frozenset({"theorem-author", "direct-prerequisite-proof-author"})
_FORMALIZATION_ROLES = frozenset(
    {"formalization-proof-contributor", "verification-infrastructure-or-execution"}
)


class PosterCreditsError(ValueError):
    """Raised when the poster-credits registry violates its schema or semantic invariants."""


@dataclass(frozen=True, slots=True)
class CreditRoleRecord:
    """One contributor's chronological credit in a single print-credit category."""

    category: str
    first_date: str | None
    horizon_min_n: int
    sources: tuple[str, ...]
    provers: tuple[str, ...] = ()
    standing: str = "printed"
    note: str | None = None


@dataclass(frozen=True, slots=True)
class PosterCreditEntry:
    """One unique contributor entry with canonical printed label, foreign key, and aliases."""

    label: str
    entity_kind: str
    credits: tuple[CreditRoleRecord, ...]
    contributor_id: str | None = None
    aliases: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class PosterCreditCategory:
    """Category definition carrying its printed prefix and editorial scope description."""

    key: str
    prefix: str
    description: str


@dataclass(frozen=True, slots=True)
class PosterCreditsRegistry:
    """Validated poster print-credits registry covering `credit_scope[0]..credit_scope[1]`."""

    credit_scope: tuple[int, int]
    chronology_policy: str
    categories: tuple[PosterCreditCategory, ...]
    entries: tuple[PosterCreditEntry, ...]


@dataclass(frozen=True, slots=True)
class CreditGroup:
    """One assembled, chronologically ordered credit clause for a requested horizon."""

    key: str
    prefix: str
    names: tuple[str, ...]

    def format_line(self) -> str:
        """Render the complete prose credit line (`<prefix> <name1>, <name2>, ...`)."""
        return f"{self.prefix} {', '.join(self.names)}"


@functools.cache
def _validator(schema_path: Path) -> Draft202012Validator:
    return Draft202012Validator(load_yaml(schema_path.read_text(encoding="utf-8")))


@functools.cache
def _load_default_people() -> ContributorRegistry:
    return load_contributors(REPO / "packing" / PEOPLE_DIR, repo=REPO)


def _load_people(repo: Path) -> ContributorRegistry:
    """Load contributor profiles under `repo` (cached for the default repository)."""
    if repo.resolve() == REPO.resolve():
        return _load_default_people()
    for candidate in (repo / "packing" / PEOPLE_DIR, repo / PEOPLE_DIR):
        if candidate.is_dir():
            return load_contributors(candidate, repo=repo)
    return load_contributors(repo=repo)


def _check_font_glyphs(label: str) -> None:
    """Verify every character of `label` has a glyph in the retained print faces."""
    if not all(font_path.is_file() for font_path in atlas_print_font.FONT_PATHS):
        return
    for italic in (False, True):
        face = atlas_print_font.design(italic=italic)
        missing = [ch for ch in label if ord(ch) not in face.glyphs]
        if missing:
            style = "italic" if italic else "upright"
            raise PosterCreditsError(
                f"label {label!r} contains characters missing from retained {style} "
                f"atlas print font: {missing!r}"
            )


def _parse_softschema_document(path: Path) -> tuple[dict[str, Any], Path]:
    """Read a `pure-yaml` softschema artifact, validate its quartet, and locate its schema."""
    try:
        raw = load_yaml(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        raise PosterCreditsError(f"{path.name}: invalid or ambiguous YAML: {error}") from error
    if not isinstance(raw, dict):
        raise PosterCreditsError(f"{path.name}: root YAML value must be a mapping")
    meta = raw.get("softschema")
    if not isinstance(meta, dict):
        raise PosterCreditsError(f"{path.name}: missing softschema metadata block")
    if meta.get("contract") != CONTRACT:
        raise PosterCreditsError(
            f"{path.name}: softschema.contract is {meta.get('contract')!r}, "
            f"expected {CONTRACT!r}"
        )
    if meta.get("envelope") != ENVELOPE:
        raise PosterCreditsError(
            f"{path.name}: softschema.envelope is {meta.get('envelope')!r}, "
            f"expected {ENVELOPE!r}"
        )
    if meta.get("status") != "enforced":
        raise PosterCreditsError(
            f"{path.name}: softschema.status is {meta.get('status')!r}, expected 'enforced'"
        )
    schema_rel = meta.get("schema")
    if not isinstance(schema_rel, str) or not schema_rel.strip():
        raise PosterCreditsError(f"{path.name}: softschema.schema missing")
    extra_roots = set(raw) - {"softschema", ENVELOPE}
    if extra_roots:
        raise PosterCreditsError(
            f"{path.name}: unexpected root keys outside softschema/{ENVELOPE}: "
            f"{sorted(extra_roots)}"
        )
    payload = raw.get(ENVELOPE)
    if not isinstance(payload, dict):
        raise PosterCreditsError(f"{path.name}: missing {ENVELOPE!r} envelope mapping")
    schema_path = (path.parent / schema_rel).resolve()
    if not schema_path.is_file():
        raise PosterCreditsError(f"{path.name}: declared schema not found: {schema_rel}")
    return cast(dict[str, Any], payload), schema_path


def _validate_semantics(
    payload: Mapping[str, Any], *, repo: Path
) -> tuple[
    tuple[int, int],
    str,
    tuple[PosterCreditCategory, ...],
    tuple[PosterCreditEntry, ...],
]:
    scope = payload["credit_scope"]
    first_n, last_n = int(scope[0]), int(scope[1])
    if first_n > last_n:
        raise PosterCreditsError(f"credit_scope [{first_n}, {last_n}] has first_n > last_n")

    categories: list[PosterCreditCategory] = []
    seen_category_keys: set[str] = set()
    for raw_cat in payload["categories"]:
        key = str(raw_cat["key"])
        if key in seen_category_keys:
            raise PosterCreditsError(f"duplicate category key {key!r}")
        seen_category_keys.add(key)
        categories.append(
            PosterCreditCategory(
                key=key,
                prefix=str(raw_cat["prefix"]),
                description=str(raw_cat["description"]),
            )
        )
    if seen_category_keys != set(CATEGORY_KEYS):
        missing = sorted(set(CATEGORY_KEYS) - seen_category_keys)
        raise PosterCreditsError(f"categories must cover {CATEGORY_KEYS}; missing {missing}")

    raw_entries = payload["entries"]
    needs_people = any("contributor_id" in raw_entry for raw_entry in raw_entries)
    try:
        people = _load_people(repo) if needs_people else None
    except (ContributorError, OSError) as error:
        raise PosterCreditsError(f"failed to load contributor profiles: {error}") from error

    entries: list[PosterCreditEntry] = []
    seen_labels: dict[str, str] = {}
    seen_ids: set[str] = set()
    seen_spellings: dict[str, str] = {}

    for raw_entry in raw_entries:
        label = str(raw_entry["label"])
        folded_label = label.casefold()
        if folded_label in seen_labels:
            conflict = seen_labels[folded_label]
            raise PosterCreditsError(
                f"duplicate contributor label {label!r} (conflicts with {conflict!r})"
            )
        seen_labels[folded_label] = label
        _check_font_glyphs(label)

        contributor_id: str | None = raw_entry.get("contributor_id")
        if contributor_id is not None:
            if contributor_id in seen_ids:
                raise PosterCreditsError(f"duplicate contributor_id {contributor_id!r}")
            seen_ids.add(contributor_id)
            assert people is not None
            person = people.by_id.get(contributor_id)
            if person is None:
                raise PosterCreditsError(
                    f"entry {label!r}: contributor_id {contributor_id!r} "
                    f"not found in {PEOPLE_DIR}"
                )
            expected_label = person.surname or person.display_name
            if label != expected_label:
                raise PosterCreditsError(
                    f"entry {label!r}: contributor_id {contributor_id!r} requires canonical "
                    f"label {expected_label!r}"
                )

        aliases = tuple(str(alias) for alias in raw_entry.get("aliases", ()))
        entry_spellings = {label, *aliases}
        for spelling in sorted(entry_spellings):
            key = spelling.strip().casefold()
            previous = seen_spellings.get(key)
            if previous is not None and previous != label:
                raise PosterCreditsError(
                    f"ambiguous spelling {spelling!r} claimed by both "
                    f"{previous!r} and {label!r}"
                )
            seen_spellings[key] = label

        seen_roles: set[str] = set()
        role_records: list[CreditRoleRecord] = []
        for raw_credit in raw_entry["credits"]:
            category = str(raw_credit["category"])
            if category in seen_roles:
                raise PosterCreditsError(
                    f"entry {label!r}: duplicate credit for category {category!r}"
                )
            seen_roles.add(category)

            first_date: str | None = raw_credit["first_date"]
            if first_date is not None:
                try:
                    # Parses via atlas_credit_attributions._date_interval via its public API.
                    atlas_credit_attributions.chronological_names({label: first_date})
                except ValueError as error:
                    raise PosterCreditsError(
                        f"entry {label!r} ({category}): invalid first_date "
                        f"{first_date!r}: {error}"
                    ) from error

            horizon_min_n = int(raw_credit["horizon_min_n"])
            if horizon_min_n > last_n:
                raise PosterCreditsError(
                    f"entry {label!r} ({category}): horizon_min_n {horizon_min_n} exceeds "
                    f"credit_scope last_n {last_n}"
                )

            raw_provers = raw_credit.get("provers")
            if category == "formalizations":
                if not raw_provers:
                    raise PosterCreditsError(
                        f"entry {label!r}: formalizations credit requires non-empty provers"
                    )
                provers = tuple(str(p) for p in raw_provers)
            else:
                if raw_provers is not None:
                    raise PosterCreditsError(
                        f"entry {label!r} ({category}): provers is only allowed "
                        "for formalizations"
                    )
                provers = ()

            sources = tuple(str(s) for s in raw_credit["sources"])
            standing = str(raw_credit.get("standing", "printed"))
            if standing not in {"printed", "acknowledgment"}:
                raise PosterCreditsError(
                    f"entry {label!r} ({category}): invalid standing {standing!r}"
                )
            note = str(raw_credit["note"]) if "note" in raw_credit else None
            role_records.append(
                CreditRoleRecord(
                    category=category,
                    first_date=first_date,
                    horizon_min_n=horizon_min_n,
                    sources=sources,
                    provers=provers,
                    standing=standing,
                    note=note,
                )
            )

        entries.append(
            PosterCreditEntry(
                label=label,
                entity_kind=str(raw_entry["entity_kind"]),
                credits=tuple(role_records),
                contributor_id=contributor_id,
                aliases=aliases,
            )
        )

    return (
        (first_n, last_n),
        str(payload["chronology_policy"]),
        tuple(categories),
        tuple(entries),
    )


def load_poster_credits(
    path: Path = DEFAULT_POSTER_CREDITS_PATH, *, repo: Path = REPO
) -> PosterCreditsRegistry:
    """Load, schema-validate, and semantically verify a `PosterCredits/v1` YAML registry."""
    payload, schema_path = _parse_softschema_document(path)
    validator = _validator(schema_path)
    schema_errors = sorted(
        validator.iter_errors(payload), key=lambda err: list(err.instance_path)
    )
    if schema_errors:
        formatted = "; ".join(
            f"{'/'.join(str(x) for x in err.instance_path) or '<root>'}: {err.message}"
            for err in schema_errors
        )
        raise PosterCreditsError(f"{path.name}: schema validation failed: {formatted}")
    credit_scope, chronology_policy, categories, entries = _validate_semantics(
        payload, repo=repo
    )
    return PosterCreditsRegistry(
        credit_scope=credit_scope,
        chronology_policy=chronology_policy,
        categories=categories,
        entries=entries,
    )


def credits_for_horizon(
    registry: PosterCreditsRegistry,
    max_n: int,
    *,
    include_acknowledgments: bool = False,
) -> tuple[CreditGroup, ...]:
    """Assemble chronologically ordered print-credit groups active in `1..max_n`.

    By default only `standing == "printed"` role records appear in poster text, matching
    `credit-attributions.json`'s separation of current credited authors from metadata-only
    method/historical acknowledgments.
    """
    if max_n < 1:
        raise PosterCreditsError(f"max_n must be >= 1, got {max_n}")
    groups: list[CreditGroup] = []
    for category in registry.categories:
        dates: dict[str, str | None] = {}
        active_provers: set[str] = set()
        for entry in registry.entries:
            for credit in entry.credits:
                if credit.category != category.key or credit.horizon_min_n > max_n:
                    continue
                if not include_acknowledgments and credit.standing != "printed":
                    continue
                dates[entry.label] = credit.first_date
                active_provers.update(credit.provers)
        if not dates:
            continue
        names = atlas_credit_attributions.chronological_names(dates)
        if category.key == "formalizations":
            ordered_provers = [p for p in PROVER_ORDER if p in active_provers]
            ordered_provers.extend(sorted(active_provers - set(PROVER_ORDER)))
            prefix = f"{category.prefix} ({', '.join(ordered_provers)}) by"
        else:
            prefix = category.prefix
        groups.append(CreditGroup(key=category.key, prefix=prefix, names=names))
    return tuple(groups)


def credit_paragraphs_for_atlas(
    registry: PosterCreditsRegistry,
    max_n: int = 324,
    *,
    combined_optimality_clause: bool = True,
) -> tuple[atlas_credit_attributions.CreditParagraph, ...]:
    """Assemble `CreditParagraph` blocks consumable by `build_known_best_atlas` and posters.

    When `combined_optimality_clause` is true (matching the existing `1..100` / `1..324`
    poster layout), optimality proofs and formalizations share one two-clause paragraph;
    otherwise all four categories are returned as distinct paragraphs.
    """
    groups = {group.key: group for group in credits_for_horizon(registry, max_n)}
    paragraphs: list[atlas_credit_attributions.CreditParagraph] = []
    if "packings" in groups:
        g = groups["packings"]
        paragraphs.append(
            atlas_credit_attributions.CreditParagraph(
                "packing", (atlas_credit_attributions.CreditClause(g.prefix, g.names),)
            )
        )
    if "lower_bounds" in groups:
        g = groups["lower_bounds"]
        paragraphs.append(
            atlas_credit_attributions.CreditParagraph(
                "lower-bound", (atlas_credit_attributions.CreditClause(g.prefix, g.names),)
            )
        )
    opt = groups.get("optimality")
    form = groups.get("formalizations")
    if combined_optimality_clause:
        clauses: list[atlas_credit_attributions.CreditClause] = []
        if opt is not None:
            clauses.append(atlas_credit_attributions.CreditClause(opt.prefix, opt.names))
        if form is not None:
            form_prefix = form.prefix[0].lower() + form.prefix[1:]
            clauses.append(atlas_credit_attributions.CreditClause(form_prefix, form.names))
        if clauses:
            paragraphs.append(
                atlas_credit_attributions.CreditParagraph("optimality", tuple(clauses))
            )
    else:
        if opt is not None:
            paragraphs.append(
                atlas_credit_attributions.CreditParagraph(
                    "optimality",
                    (atlas_credit_attributions.CreditClause(opt.prefix, opt.names),),
                )
            )
        if form is not None:
            paragraphs.append(
                atlas_credit_attributions.CreditParagraph(
                    "formalizations",
                    (atlas_credit_attributions.CreditClause(form.prefix, form.names),),
                )
            )
    return tuple(paragraphs)


def _resolution_index(
    registry: PosterCreditsRegistry, *, repo: Path
) -> tuple[dict[str, PosterCreditEntry], list[str]]:
    """Map every case-folded label, alias, and linked profile spelling to its entry."""
    people: ContributorRegistry | None = None
    if any(entry.contributor_id is not None for entry in registry.entries):
        people = _load_people(repo)
    index: dict[str, PosterCreditEntry] = {}
    errors: list[str] = []
    for entry in registry.entries:
        spellings = {entry.label, *entry.aliases}
        if entry.contributor_id is not None and people is not None:
            person = people.by_id.get(entry.contributor_id)
            if person is not None:
                spellings.add(person.display_name)
                spellings.update(person.aliases)
                if person.real_name:
                    spellings.add(person.real_name)
                if person.surname:
                    spellings.add(person.surname)
        for spelling in sorted(spellings):
            key = spelling.strip().casefold()
            existing = index.get(key)
            if existing is not None and existing.label != entry.label:
                errors.append(
                    f"ambiguous alias {spelling!r} maps to both {existing.label!r} "
                    f"and {entry.label!r}"
                )
            else:
                index[key] = entry
    return index, errors


def _parse_frontier_packing(path: Path) -> Mapping[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) < 3:
        raise PosterCreditsError(f"{path}: missing YAML frontmatter")
    doc = safe_load(parts[1])
    if not isinstance(doc, Mapping) or not isinstance(doc.get("packing"), Mapping):
        raise PosterCreditsError(f"{path}: frontmatter missing 'packing' mapping")
    return cast(Mapping[str, Any], doc["packing"])


def audit_coverage(
    registry: PosterCreditsRegistry,
    *,
    frontier_dirs: Sequence[Path] = (),
    attributions_path: Path | None = None,
    repo: Path = REPO,
) -> list[str]:
    """Verify every upstream attribution and frontier contributor resolves to `registry`."""
    index, errors = _resolution_index(registry, repo=repo)

    def check_contributor(
        raw_name: str,
        category: str,
        origin: str,
        *,
        case_n: int | None = None,
        require_printed: bool = True,
    ) -> None:
        key = raw_name.strip().casefold()
        entry = index.get(key)
        if entry is None:
            errors.append(f"{origin}: uncovered {category} contributor {raw_name!r}")
            return
        credit = next((item for item in entry.credits if item.category == category), None)
        if credit is None:
            errors.append(
                f"{origin}: contributor {raw_name!r} (resolved to {entry.label!r}) "
                f"lacks {category!r} credit"
            )
            return
        if require_printed and credit.standing != "printed":
            errors.append(
                f"{origin}: active {category} contributor {entry.label!r} has "
                f"standing={credit.standing!r}, expected 'printed'"
            )
        if case_n is not None and credit.horizon_min_n > case_n:
            errors.append(
                f"{origin}: contributor {entry.label!r} ({category}) has "
                f"horizon_min_n={credit.horizon_min_n} > n={case_n}"
            )

    attr_file = (
        attributions_path
        if attributions_path is not None
        else repo / "packing/atlas/known-best/credit-attributions.json"
    )
    if attr_file.is_file():
        attributions = json.loads(attr_file.read_text(encoding="utf-8"))
        for item in attributions["lower_bounds"]["contributors"]:
            roles = set(item.get("roles", ()))
            check_contributor(
                str(item["name"]),
                "lower_bounds",
                f"{attr_file.name}:lower_bounds.contributors",
                require_printed="current-bound-source-author" in roles,
            )
        for group in attributions["lower_bounds"].get("case_groups", ()):
            cases = group.get("cases") or ()
            min_case = min(int(c) for c in cases) if cases else None
            for author in group.get("primary_authors", ()):
                check_contributor(
                    str(author),
                    "lower_bounds",
                    f"{attr_file.name}:lower_bounds.case_groups",
                    case_n=min_case,
                )
        for item in attributions["optimality"]["contributors"]:
            roles = set(item.get("roles", ()))
            if roles & _OPTIMALITY_ROLES:
                check_contributor(
                    str(item["name"]), "optimality", f"{attr_file.name}:optimality.contributors"
                )
            if roles & _FORMALIZATION_ROLES:
                check_contributor(
                    str(item["name"]),
                    "formalizations",
                    f"{attr_file.name}:optimality.contributors",
                )

    candidate_dirs: list[Path] = []
    default_frontier = repo / "packing/frontier"
    if default_frontier.is_dir():
        candidate_dirs.append(default_frontier)
    candidate_dirs.extend(frontier_dirs)

    seen_dirs: set[Path] = set()
    for directory in candidate_dirs:
        resolved = directory.resolve()
        if resolved in seen_dirs:
            continue
        seen_dirs.add(resolved)
        if not resolved.is_dir():
            errors.append(f"frontier directory not found: {directory}")
            continue
        for case_path in sorted(resolved.glob("n-*.md")):
            packing = _parse_frontier_packing(case_path)
            n = int(packing["n"])
            k = math.isqrt(n - 1) + 1
            origin = f"{directory.name}/{case_path.name}"

            reported_upper = packing.get("reported_upper_bound") or {}
            if isinstance(reported_upper, Mapping):
                raw_val = reported_upper.get("value")
                is_grid = raw_val is not None and abs(float(raw_val) - k) <= 1e-9
                if not is_grid:
                    for field in ("found_by", "improved_by"):
                        for name in reported_upper.get(field) or ():
                            check_contributor(str(name), "packings", origin, case_n=n)

            reported_lower = packing.get("reported_lower_bound") or {}
            if isinstance(reported_lower, Mapping):
                is_proved = packing.get("status") == "proved"
                for name in reported_lower.get("proved_by") or ():
                    check_contributor(str(name), "lower_bounds", origin, case_n=n)
                    if is_proved:
                        check_contributor(str(name), "optimality", origin, case_n=n)

    return sorted(set(errors))


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for validating and summarizing the poster-credits registry."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--path",
        type=Path,
        default=DEFAULT_POSTER_CREDITS_PATH,
        help="Path to the PosterCredits/v1 YAML registry.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate schema, semantic invariants, and 1..324 (plus --frontier-dir) coverage.",
    )
    parser.add_argument(
        "--frontier-dir",
        action="append",
        type=Path,
        default=[],
        help="Additional frontier case directory to include in coverage audit (repeatable).",
    )
    parser.add_argument(
        "--max-n",
        type=int,
        default=None,
        help="Case-count horizon for --summary (defaults to registry credit_scope[1]).",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print the assembled chronological credit lines for --max-n.",
    )
    args = parser.parse_args(argv)

    try:
        registry = load_poster_credits(args.path)
    except (PosterCreditsError, OSError, yaml.YAMLError) as error:
        print(f"FAIL {args.path}: {error}", file=sys.stderr)
        return 1

    if args.check:
        coverage_errors = audit_coverage(registry, frontier_dirs=args.frontier_dir)
        if coverage_errors:
            for err in coverage_errors:
                print(f"FAIL coverage: {err}", file=sys.stderr)
            return 1
        print(
            f"OK {args.path.name}: {len(registry.entries)} entries, "
            f"scope {registry.credit_scope[0]}..{registry.credit_scope[1]}, "
            "schema, semantics, and coverage checks passed"
        )

    if args.summary or not args.check:
        horizon = args.max_n if args.max_n is not None else registry.credit_scope[1]
        try:
            groups = credits_for_horizon(registry, horizon)
        except PosterCreditsError as error:
            print(f"FAIL --max-n {horizon}: {error}", file=sys.stderr)
            return 1
        for group in groups:
            print(group.format_line())

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
