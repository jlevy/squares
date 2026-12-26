#!/usr/bin/env python3
"""Validate every enforced packing soft-schema artifact against its declared schema.

Two profiles are in use and they need different handling:

- `frontmatter-md` (case and contributor records). The softschema CLI validates
  these directly: `uvx softschema==0.8.0 validate n-011.md`.
- `pure-yaml` (frontier datasets, defects, results, and witness interchange
  files). Since softschema 0.8.0 the CLI validates these directly too (0.6.x
  rejected any file without frontmatter, which is why this script exists in
  its current shape).

This script remains the in-gate enforcement for both profiles because the gate
must run hermetically with no network access, and because declaring
`status: enforced` on a file nothing loads would be a claim-integrity defect of
exactly the kind this project keeps finding in its sources. Run the CLI
separately for an independent check of either profile.
"""

from __future__ import annotations

import collections
import functools
import json
import pathlib
import re
import sys
from collections.abc import Mapping
from typing import Any

import yaml
from jsonschema_rs import Draft202012Validator

from devtools.check_basic_bounds import check_case_basic_bounds
from devtools.verifier_registry import problems as verifier_problems
from sqpack.assurance import (
    check_case_semantics,
    check_evidence_semantics,
    conditional_problems,
    formal_run_elsewhere,
    shared_receipt_problems,
)
from sqpack.contributor_occurrences import OccurrenceError, load_occurrences
from sqpack.contributors import ContributorError, load_contributor, load_contributors
from sqpack.known_best import KNOWN_BEST_CORPUS, sorted_case_paths
from sqpack.yamlio import load_yaml, safe_load

FRONTIER = pathlib.Path(__file__).resolve().parent.parent / "frontier"
# The repository root. recorded_in paths, and the documents that cite defect ids, are
# repository-relative because the reader-facing tree now sits above packing/.
REPO = FRONTIER.parent.parent
WITNESSES = FRONTIER.parent / "witnesses"
#: The strategy documents, which declare `status: enforced` and so belong to this corpus.
#: Until 2026-09-14 nothing loaded them, so `enforced` was a claim (#125 F17).
STRATEGIES = FRONTIER.parent / "strategies"
RESOURCE_USAGE = FRONTIER.parent / "campaign" / "resource-usage"
SESSION_CLOSE_REPORT = RESOURCE_USAGE.parent / "session-close-report.yaml"
#: How far an intake pass read each watched repository past its packets.
INTAKE_WATCH = RESOURCE_USAGE.parent / "intake-watch.yaml"
DOCUMENT_MAP = FRONTIER.parent.parent / "docs" / "project" / "document-map.yaml"
SITE_CHANGELOG = FRONTIER.parent / "site-changelog.yaml"
COMPOSITE_FIGURE = FRONTIER.parent / "atlas" / "known-best" / "composite-figure.json"
BOUND_CITATIONS = FRONTIER.parent / "atlas" / "known-best" / "bound-citations.json"
#: Categorized print credits for atlas posters (`devtools.poster_credits`).
POSTER_CREDITS = FRONTIER.parent / "atlas" / "known-best" / "poster-credits.yaml"
#: The citation fields behind `BOUND_CITATIONS`, kept beside the archive index they mirror.
BIBLIOGRAPHY = FRONTIER.parent / "resources" / "bibliography.yaml"
TRANSLATION_ESCAPE_SCREEN = (
    FRONTIER.parent / "atlas" / "known-best" / "translation-escape-screen.json"
)
KNOWN_BEST_MANIFEST = FRONTIER.parent / "atlas" / "known-best" / "manifest.json"
CHUNK_PARTITION_ATLAS = FRONTIER.parent / "atlas" / "known-best" / "chunk-partitions.json"
CONTACT_ASSEMBLY_GRAMMAR = (
    FRONTIER.parent / "atlas" / "known-best" / "contact-assembly-grammar.yaml"
)
CONTACT_ENUMERATION_PRICING = (
    FRONTIER.parent / "atlas" / "known-best" / "contact-enumeration-pricing.json"
)
CONTACT_FULL_CELL_CONTROL = (
    FRONTIER.parent / "atlas" / "known-best" / "contact-full-cell-control.json"
)
CONTACT_OVERLAY_GALLERY = FRONTIER.parent / "atlas" / "known-best" / "contact-overlays.json"
CHUNK_EVIDENCE_PROFILE = (
    FRONTIER.parent / "atlas" / "known-best" / "chunk-evidence-profile.json"
)
PROSPECTIVE_SOURCE_AVAILABILITY = (
    FRONTIER.parent / "atlas" / "prospective" / "source-availability-101-324.json"
)
PROSPECTIVE_ATLAS_SEED = FRONTIER.parent / "atlas" / "prospective" / "manifest.json"
CONTACT_SCAFFOLD_ATLAS = (
    FRONTIER.parent / "atlas" / "enumerated" / "contact-scaffolds-size5.json"
)
CONTACT_STRUCTURES = FRONTIER.parent / "atlas" / "known-best" / "contact-structures.json"
#: The regularized drawing layer's index: which generator drew each count, and each drawn
#: view's regularization in the register's terms (think-k35c, 12 October 2026).
REGULARIZED_INDEX = FRONTIER.parent / "atlas" / "known-best" / "regularized" / "index.json"
DEFAULT_DRAWINGS = FRONTIER.parent / "atlas" / "known-best" / "default-drawings.json"
#: Each count's flip regularization, the pose its default picture is drawn in (policy
#: section 13).
FLIP_REGULARIZATION = FRONTIER.parent / "atlas" / "known-best" / "flip-regularization.json"
#: Each exact side fact the record stands behind, derived and decided by
#: `devtools.exact_side_register` (think-vgsw, 25 October 2026).
EXACT_SIDE_REGISTER = FRONTIER / "exact-side-register.json"
#: Hosted-data manifests (OR-18): one per release that holds bulk data outside Git.
HOSTED = FRONTIER.parent / "hosted"
#: The person records and their reviewed credit joins (`sqpack.contributors.PEOPLE_DIR`).
CONTRIBUTORS = FRONTIER.parent / "contributors" / "people"
CONTRIBUTOR_OCCURRENCES = FRONTIER.parent / "contributors" / "occurrences.yaml"


def load_schema(name: str) -> dict:
    return load_yaml((FRONTIER / name).read_text(encoding="utf-8"))


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """A JSON object, refusing a repeated key as `load_yaml` refuses one in YAML."""
    found: dict[str, object] = {}
    for key, value in pairs:
        if key in found:
            raise ValueError(f"duplicate key {key!r}")
        found[key] = value
    return found


def payload_and_meta(path: pathlib.Path) -> tuple[dict, dict]:
    """Return (payload, softschema metadata) for either profile.

    A `.json` dataset is read as JSON: YAML 1.1 reads a JSON number written without a
    point in its mantissa, such as `1e-15`, as a string."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        doc = load_yaml(text.split("---\n")[1])
    elif path.suffix == ".json":
        doc = json.loads(text, object_pairs_hook=_unique_keys)
    else:
        doc = load_yaml(text)
    meta = doc.get("softschema")
    if meta is None:
        raise ValueError("no softschema metadata block")
    env = meta.get("envelope")
    if env:
        return doc[env], meta
    # pure-yaml with no envelope: the whole root minus the metadata block
    return {k: v for k, v in doc.items() if k != "softschema"}, meta


@functools.cache
def _validator(schema_path: pathlib.Path) -> Draft202012Validator:
    """One compiled validator per schema, not per document.

    329 artifacts declare 23 distinct schemas, so building a validator at each call site
    re-read and re-compiled every schema fourteen times over (D-370).

    The validator is `jsonschema_rs`, not `jsonschema`: same drafts, same schemas, and
    two orders of magnitude faster over this corpus -- 7.1-7.8s against 55-88ms across
    339 artifacts, a ratio between 83x and 137x depending on container load, reproducible
    through `benchmarks/bench_schema_validation.py` (D-370).
    `tests/test_schema_validator_equivalence.py` is what makes that swap checkable rather
    than trusted -- it fails if the two disagree on any artifact or on any generated
    mutation of one.

    The two are equivalent in *verdict and location*, which is what this project reads.
    They are not equivalent in message text: `jsonschema` quotes with `'` and
    `jsonschema_rs` with `"`, so `'a' is a required property` becomes
    `"a" is a required property`. Nothing here parses that text, and the equivalence
    test normalises quoting rather than pretending the strings match.
    """
    return Draft202012Validator(load_yaml(schema_path.read_text(encoding="utf-8")))


def check(path: pathlib.Path) -> list[str]:
    occurrence_manifest = path.resolve() == CONTRIBUTOR_OCCURRENCES.resolve()
    if occurrence_manifest or (
        path.parent.resolve() == CONTRIBUTORS.resolve() and path.suffix == ".md"
    ):
        try:
            if occurrence_manifest:
                load_occurrences(path, repo=REPO)
            else:
                load_contributor(path, repo=REPO)
        except (ContributorError, OccurrenceError, OSError, yaml.YAMLError) as error:
            return [str(error)]
        return []
    errs: list[str] = []
    try:
        payload, meta = payload_and_meta(path)
    except (ValueError, yaml.YAMLError) as error:
        return [f"invalid or ambiguous YAML: {error}"]
    errs.extend(
        f"softschema.{key} missing"
        for key in ("contract", "schema", "status")
        if not meta.get(key)
    )
    if errs:
        return errs
    if meta["status"] != "enforced":
        errs.append(f"status is {meta['status']!r}, expected 'enforced'")
    # A soft-schema document's `schema` is relative to the document, so resolve it
    # that way rather than against one fixed directory -- otherwise no artifact can
    # live outside frontier/, which the defect log does.
    schema_path = (path.parent / meta["schema"]).resolve()
    if not schema_path.exists():
        return [*errs, f"declared schema not found: {meta['schema']}"]
    v = _validator(schema_path)
    for e in sorted(v.iter_errors(payload), key=lambda e: list(e.instance_path)):
        loc = "/".join(str(x) for x in e.instance_path) or "<root>"
        errs.append(f"{loc}: {e.message}")
    if not errs and path.resolve() == POSTER_CREDITS.resolve():
        from devtools import poster_credits  # noqa: PLC0415

        try:
            poster_credits.load_poster_credits(path, repo=REPO)
        except (poster_credits.PosterCreditsError, OSError, yaml.YAMLError) as error:
            errs.append(str(error))
    return errs


def source_build_file_problems(record: dict, repo: pathlib.Path = REPO) -> list[str]:
    """A credited formal build run elsewhere must expose the receipts and statement audit
    it cites."""
    paths = {"build_receipt": record.get("build_receipt")}
    if not paths["build_receipt"]:
        return []
    if formal_run_elsewhere(record):
        proof = record.get("proof") or {}
        paths.update(
            {
                "axioms_receipt": record.get("axioms_receipt"),
                "proof.source": proof.get("source"),
                "proof.audit_record": proof.get("audit_record"),
            }
        )
    problems: list[str] = []
    for field, value in paths.items():
        path = pathlib.PurePosixPath(str(value or ""))
        resolved = (repo / path).resolve()
        if (
            path.is_absolute()
            or ".." in path.parts
            or not resolved.is_relative_to(repo.resolve())
            or not resolved.is_file()
        ):
            problems.append(f"{record['id']}: {field} must name a retained repository file")
    return problems


def cross_checks() -> list[str]:
    """Invariants a JSON Schema cannot express."""
    errs = []
    try:
        load_contributors(CONTRIBUTORS, repo=REPO)
    except (ContributorError, OSError) as error:
        errs.append(f"contributors: {error}")
    for kind in ("search", "proof"):
        d = safe_load((FRONTIER / f"{kind}-strategies.yaml").read_text(encoding="utf-8"))
        ss = d["strategies"]
        if d["count"] != len(ss):
            errs.append(f"{kind}-strategies: count {d['count']} != {len(ss)} entries")
        if [s["id"] for s in ss] != list(range(1, len(ss) + 1)):
            errs.append(f"{kind}-strategies: ids are not 1..{len(ss)}")
        # `outcome` is the machine-readable verdict; `note` is the prose the tables
        # actually render. Nothing compared them, so a strategy could be tagged
        # `produced_records` while its rendered cell says "No" -- the same silent
        # disagreement between a value and its display twin as defect D-022.
        # The two catalogues name this field differently: search records an `outcome`,
        # proof a `status`. Only the search side has a yes/no prose twin to compare.
        if kind == "search":
            for entry in ss:
                says_yes = entry["note"].lstrip().lower().startswith("yes")
                if says_yes != (entry["outcome"] == "produced_records"):
                    errs.append(
                        f"{kind}-strategies: entry {entry['id']} has outcome "
                        f"{entry['outcome']!r} but its note reads {entry['note'][:30]!r}"
                    )
        unknown = {s["family"] for s in ss} - set(d["families"])
        if unknown:
            errs.append(f"{kind}-strategies: families not declared: {sorted(unknown)}")
    a = safe_load((FRONTIER / "asymptotic-waste-bounds.yaml").read_text(encoding="utf-8"))
    errs.extend(
        f"asymptotic: reconstructed {side} bound {b['source_key']} carries no note"
        for side in ("lower_bounds", "deficiency_upper_bounds")
        for b in a.get(side, [])
        if b["confidence"] == "reconstructed" and not b.get("note")
    )
    errs.extend(asymptotic_register_checks(a))
    evidence_document = safe_load((FRONTIER / "evidence.yaml").read_text(encoding="utf-8"))
    evidence_records = evidence_document["evidence"]
    evidence_ids = [record["id"] for record in evidence_records]
    duplicate_evidence = {item for item in evidence_ids if evidence_ids.count(item) > 1}
    if duplicate_evidence:
        errs.append(f"evidence: duplicate ids: {sorted(duplicate_evidence)}")
    evidence_by_id = {record["id"]: record for record in evidence_records}
    for record in evidence_records:
        errs.extend(check_evidence_semantics(record))
        errs.extend(source_build_file_problems(record))
    # A conditional theorem's hypotheses name the runs that discharge them, and each of
    # those is a passing replay that covers the theorem's cases.
    errs.extend(f"evidence: {error}" for error in conditional_problems(evidence_by_id))
    errs.extend(f"evidence: {error}" for error in shared_receipt_problems(evidence_by_id))
    # Which programs verified each entry, and whose: every id resolves in the verifier
    # registry, and the registry's own paths and records resolve (epistemics.md,
    # Confirmation).
    errs.extend(verifier_problems(evidence_records))

    case_numbers: list[int] = []
    for case in sorted_case_paths(FRONTIER.glob("n-*.md")):
        doc = safe_load(case.read_text(encoding="utf-8").split("---\n")[1])
        packing = doc["packing"]
        case_numbers.append(packing["n"])
        errs.extend(
            f"{case.name}: {error}" for error in check_case_semantics(packing, evidence_by_id)
        )
        errs.extend(f"{case.name}: {error}" for error in check_case_basic_bounds(packing))
    if case_numbers != list(KNOWN_BEST_CORPUS.numbers):
        errs.append(
            f"frontier cases are not exactly {KNOWN_BEST_CORPUS.label} in filename order"
        )

    sa = safe_load((FRONTIER / "source-availability.yaml").read_text(encoding="utf-8"))
    keys = [s["key"] for s in sa["recovered"]] + [s["key"] for s in sa["unretrieved"]]
    dupes = {k for k in keys if keys.count(k) > 1}
    if dupes:
        errs.append(f"source-availability: key in both lists or duplicated: {sorted(dupes)}")
    return errs


def _rung_int(label: object) -> int | None:
    if (
        isinstance(label, str)
        and len(label) >= 2
        and label[0] in {"V", "C"}
        and label[1:].isdigit()
    ):
        return int(label[1:])
    return None


def derive_row_rungs(
    row: Mapping[str, Any],
    results_by_id: Mapping[str, Mapping[str, Any]],
) -> dict[str, int] | None:
    """Derive conservative V/C/S rungs from a row's load-bearing ``result_ids``.

    Rule (E8): ``V = min(V)``, ``C = min(C)``, and ``S = max(S)`` across the registered
    results named in ``row["result_ids"]``. Returns ``None`` when the row names no
    load-bearing registered results (or when any referenced id is missing)."""
    result_ids = row.get("result_ids") or []
    if not result_ids:
        return None
    v_vals: list[int] = []
    c_vals: list[int] = []
    s_vals: list[int] = []
    for rid in result_ids:
        record = results_by_id.get(str(rid))
        if record is None:
            return None
        v_num = _rung_int(record.get("verification"))
        c_num = _rung_int(record.get("confirmation"))
        if v_num is None or c_num is None:
            return None
        v_vals.append(v_num)
        c_vals.append(c_num)
        sig = record.get("significance")
        score = sig.get("score") if isinstance(sig, Mapping) else sig
        if isinstance(score, int):
            s_vals.append(score)
    out: dict[str, int] = {"V": min(v_vals), "C": min(c_vals)}
    if s_vals:
        out["S"] = max(s_vals)
    return out


def asymptotic_register_checks(
    asymptotic_doc: Mapping[str, Any] | None = None,
    *,
    general_doc: Mapping[str, Any] | None = None,
    questions_doc: Mapping[str, Any] | None = None,
) -> list[str]:
    """Cross-file invariants for asymptotic, general-theorem, and open-question registers."""
    errs: list[str] = []
    asym = (
        safe_load((FRONTIER / "asymptotic-waste-bounds.yaml").read_text(encoding="utf-8"))
        if asymptotic_doc is None
        else asymptotic_doc
    )
    gen = (
        safe_load((FRONTIER / "general-theorems.yaml").read_text(encoding="utf-8"))
        if general_doc is None
        else general_doc
    )
    questions = (
        safe_load((FRONTIER / "open-questions.yaml").read_text(encoding="utf-8"))
        if questions_doc is None
        else questions_doc
    )
    if not isinstance(asym, Mapping):
        return ["asymptotic-waste-bounds: root document must be a mapping"]
    if not isinstance(gen, Mapping):
        return ["general-theorems: root document must be a mapping"]
    if not isinstance(questions, Mapping):
        return ["open-questions: root document must be a mapping"]

    results_doc = safe_load((FRONTIER / "results.yaml").read_text(encoding="utf-8"))
    results_by_id = {row["id"]: row for row in results_doc["results"]}
    known_results = set(results_by_id)
    known_people = {path.stem for path in CONTRIBUTORS.glob("*.md")}
    case_rigidity: dict[int, str | None] = {}
    for case in sorted_case_paths(FRONTIER.glob("n-*.md")):
        doc = safe_load(case.read_text(encoding="utf-8").split("---\n")[1])
        packing = doc["packing"]
        rig = packing.get("rigidity")
        case_rigidity[int(packing["n"])] = (
            str(rig["property"]) if isinstance(rig, Mapping) and rig.get("property") else None
        )
    repo_root = REPO.resolve()

    asym_ids: list[str] = []
    asym_canonical_ids: set[str] = set()
    asym_aliases: list[tuple[str, str, Mapping[str, Any]]] = []
    asym_rows: list[tuple[str, Mapping[str, Any]]] = []
    seen_deficits: list[int] = []
    for section in (
        "upper_bounds",
        "lower_bounds",
        "deficiency_upper_bounds",
        "above_integer_bounds",
        "fixed_deficit_families",
        "pending_intake",
        "related_results",
    ):
        for idx, row in enumerate(asym.get(section) or []):
            if not isinstance(row, Mapping):
                errs.append(f"asymptotic.{section}[{idx}]: entry must be a mapping")
                continue
            row_id = row.get("id")
            where = f"asymptotic.{section}:{row_id or f'index-{idx}'}"
            if not isinstance(row_id, str) or not row_id:
                errs.append(f"{where}: missing required id")
            else:
                asym_ids.append(row_id)
                if not row.get("canonical_id"):
                    asym_canonical_ids.add(row_id)
                else:
                    asym_aliases.append((where, str(row["canonical_id"]), row))
            asym_rows.append((where, row))
            if section == "upper_bounds":
                if "constant" in row:
                    errs.append(f"{where}: must not carry a constant key")
                if (row.get("status") == "erroneous") != (row.get("standing") == "erroneous"):
                    errs.append(f"{where}: status/standing erroneous mismatch")
            if section == "fixed_deficit_families" and isinstance(row.get("deficit"), int):
                seen_deficits.append(row["deficit"])

    dupe_deficits = sorted(
        d for d, cnt in collections.Counter(seen_deficits).items() if cnt > 1
    )
    if dupe_deficits:
        errs.append(f"asymptotic.fixed_deficit_families: duplicate deficits: {dupe_deficits}")

    for where, target_id, row in asym_aliases:
        if target_id not in asym_canonical_ids:
            errs.append(f"{where}: canonical_id {target_id!r} must name a canonical A-NNN row")
        if row.get("contributors"):
            errs.append(
                f"{where}: aliased row with canonical_id {target_id!r} "
                "must not carry contributors"
            )

    theme_keys = [
        str(theme["key"])
        for theme in (gen.get("themes") or [])
        if isinstance(theme, Mapping) and "key" in theme
    ]
    dupe_themes = sorted(k for k, cnt in collections.Counter(theme_keys).items() if cnt > 1)
    if dupe_themes:
        errs.append(f"general-theorems.themes: duplicate keys: {dupe_themes}")
    declared_themes = set(theme_keys)

    gen_ids: list[str] = []
    gen_rows: list[tuple[str, Mapping[str, Any]]] = []
    for idx, row in enumerate(gen.get("theorems") or []):
        if not isinstance(row, Mapping):
            errs.append(f"general-theorems.theorems[{idx}]: entry must be a mapping")
            continue
        rid = row.get("id")
        where = f"general-theorems:{rid or f'index-{idx}'}"
        if not isinstance(rid, str) or not rid:
            errs.append(f"{where}: missing required id")
        else:
            gen_ids.append(rid)
        theme = row.get("theme")
        if theme not in declared_themes:
            errs.append(f"{where}: undeclared theme {theme!r}")
        gen_rows.append((where, row))
    for idx, row in enumerate(gen.get("errata") or []):
        if not isinstance(row, Mapping):
            errs.append(f"general-theorems.errata[{idx}]: entry must be a mapping")
            continue
        rid = row.get("id")
        where = f"general-theorems.errata:{rid or f'index-{idx}'}"
        if not isinstance(rid, str) or not rid:
            errs.append(f"{where}: missing required id")
        else:
            gen_ids.append(rid)
        gen_rows.append((where, row))

    q_ids: list[str] = []
    q_rows: list[tuple[str, Mapping[str, Any]]] = []
    for idx, row in enumerate(questions.get("questions") or []):
        if not isinstance(row, Mapping):
            errs.append(f"open-questions.questions[{idx}]: entry must be a mapping")
            continue
        qid = row.get("id")
        where = f"open-questions:{qid or f'index-{idx}'}"
        if not isinstance(qid, str) or not qid:
            errs.append(f"{where}: missing required id")
        else:
            q_ids.append(qid)
        q_rows.append((where, row))

    for label, id_list in (
        ("asymptotic-waste-bounds", asym_ids),
        ("general-theorems", gen_ids),
        ("open-questions", q_ids),
    ):
        dupes = sorted(item for item, cnt in collections.Counter(id_list).items() if cnt > 1)
        if dupes:
            errs.append(f"{label}: duplicate ids: {dupes}")

    # open-questions.related_ids may only link canonical A-NNN anchors, G/E-NNN, or T-NNN.
    known_related_ids = asym_canonical_ids | set(gen_ids) | known_results

    for where, row in asym_rows + gen_rows + q_rows:
        if "rungs" in row:
            errs.append(f"{where}: hand-typed rungs are forbidden; derive V/C from result_ids")
        result_ids = list(row.get("result_ids") or [])
        alt_result_ids = list(row.get("alternate_result_ids") or [])
        errs.extend(
            f"{where}: unknown result_id {rid}"
            for rid in result_ids
            if rid not in known_results
        )
        errs.extend(
            f"{where}: unknown alternate_result_id {rid}"
            for rid in alt_result_ids
            if rid not in known_results
        )
        overlap = sorted(set(result_ids) & set(alt_result_ids))
        if overlap:
            errs.append(f"{where}: result_ids and alternate_result_ids overlap: {overlap}")
        is_alias = bool(row.get("canonical_id"))
        is_non_evidence_section = where.startswith(
            ("asymptotic.pending_intake:", "general-theorems.errata:", "open-questions:")
        )
        if not is_alias and not is_non_evidence_section:
            has_results = bool(result_ids)
            has_ev_class = bool(row.get("evidence_class"))
            if has_results and has_ev_class:
                errs.append(
                    f"{where}: rows with result_ids derive V/C rungs "
                    "and must not set evidence_class"
                )
            if not has_results and not has_ev_class:
                errs.append(
                    f"{where}: rows without result_ids must declare a non-rung evidence_class"
                )
        if (
            where.startswith("asymptotic.fixed_deficit_families:")
            and row.get("standing") == "verified"
        ):
            derived = derive_row_rungs(row, results_by_id)
            c_vals = [
                c_num
                for rid in result_ids
                if rid in results_by_id
                and (c_num := _rung_int(results_by_id[rid].get("confirmation"))) is not None
            ]
            if (
                not result_ids
                or derived is None
                or derived["V"] < 3
                or not c_vals
                or max(c_vals) < 1
            ):
                errs.append(
                    f"{where}: standing 'verified' requires load-bearing result_ids "
                    "with derived V >= 3 and at least one result at C >= 1"
                )
        if where.startswith("general-theorems:") and not where.startswith(
            "general-theorems.errata:"
        ):
            if row.get("status") == "verified":
                derived = derive_row_rungs(row, results_by_id)
                if not result_ids or derived is None or derived["V"] < 3 or derived["C"] < 1:
                    errs.append(
                        f"{where}: status 'verified' requires load-bearing result_ids "
                        "with derived V >= 3 and C >= 1"
                    )
            for claim in row.get("rigidity_claims") or []:
                if not isinstance(claim, Mapping):
                    continue
                n_val = claim.get("n")
                prop = claim.get("property")
                if not isinstance(n_val, int) or n_val not in case_rigidity:
                    errs.append(f"{where}: rigidity_claims references unknown case n={n_val!r}")
                elif case_rigidity[n_val] != prop:
                    errs.append(
                        f"{where}: rigidity_claims n={n_val} states {prop!r}, "
                        f"but n-{n_val:03d}.md records {case_rigidity[n_val]!r}"
                    )
        contributors = list(row.get("contributors") or [])
        errs.extend(
            f"{where}: unknown contributor {slug!r}"
            for slug in contributors
            if slug not in known_people
        )
        roles = row.get("contributor_roles") or {}
        if isinstance(roles, Mapping):
            unknown_role_slugs = sorted(set(roles) - set(contributors))
            if unknown_role_slugs:
                errs.append(
                    f"{where}: contributor_roles names slugs not in contributors: "
                    f"{unknown_role_slugs}"
                )
        row_results = {
            *(row.get("result_ids") or []),
            *(row.get("alternate_result_ids") or []),
        }
        for slug, credit in (row.get("contributor_credits") or {}).items():
            if slug not in contributors:
                errs.append(f"{where}: contributor_credits names {slug!r}, not a contributor")
            if credit.get("result_id") in (row.get("result_ids") or []):
                # The row rests on these, so its standing is already their authors' credit.
                errs.append(
                    f"{where}: contributor_credits for {slug!r} cites "
                    f"{credit.get('result_id')}, one of the row's load-bearing result_ids"
                )
            if credit.get("result_id") not in row_results:
                errs.append(
                    f"{where}: contributor_credits for {slug!r} cites "
                    f"{credit.get('result_id')}, not one of the row's results"
                )
        review_paths: list[str] = []
        if row.get("review_artifact"):
            review_paths.append(str(row["review_artifact"]))
        review_paths.extend(str(p) for p in (row.get("review_artifacts") or []))
        review_paths.extend(str(p) for p in (row.get("repo_refs") or []))
        for rel in review_paths:
            rel_path = pathlib.PurePosixPath(rel)
            if rel_path.is_absolute() or ".." in rel_path.parts or "\\" in rel:
                errs.append(f"{where}: path must be repository-relative without '..': {rel}")
                continue
            target = (repo_root / rel).resolve()
            if not target.is_relative_to(repo_root) or not target.is_file():
                errs.append(f"{where}: path does not exist: {rel}")
        errs.extend(
            f"{where}: unknown or non-canonical related_id {ref}"
            for ref in (row.get("related_ids") or [])
            if ref not in known_related_ids
        )
    return errs


def defect_checks() -> list[str]:
    """Whole-set invariants for the defect log that a JSON Schema cannot express."""
    errs = []
    path = FRONTIER.parent / "defects.yaml"
    if not path.exists():
        return ["defects.yaml is missing"]
    d = safe_load(path.read_text(encoding="utf-8"))
    ds = d["defects"]
    if d["count"] != len(ds):
        errs.append(f"defects: count {d['count']} != {len(ds)} entries")
    ids = [x["id"] for x in ds]
    if ids != [f"D-{i:03d}" for i in range(1, len(ids) + 1)]:
        errs.append("defects: ids are not contiguous from D-001")
    known = set(ids)
    for x in ds:
        # An open defect that nobody is tracking is a note, not a defect.
        if x["status"] in ("outstanding", "contained") and not x.get("bead"):
            errs.append(f"{x['id']}: {x['status']} without a bead")
        # A fixed label cannot coexist with an explicit statement that no fix exists.
        # D-145 arose when a broad edit changed D-039's status but not its evidence.
        fix = str(x.get("fix", "")).lstrip().lower()
        if x["status"] == "fixed" and fix.startswith("none yet"):
            errs.append(f"{x['id']}: fixed while fix still says none yet")
        # The two classes where the direction of the error decides how bad it is.
        if x["class"] in ("soundness", "validity") and not x.get("direction"):
            errs.append(f"{x['id']}: {x['class']} without a direction")
        if x.get("recurrence_of") and x["recurrence_of"] not in known:
            errs.append(f"{x['id']}: recurrence_of unknown {x['recurrence_of']}")
        target = REPO / x["recorded_in"]
        if not target.exists():
            errs.append(f"{x['id']}: recorded_in does not exist: {x['recorded_in']}")

    # Every defect id cited anywhere in the directory must exist in the log. D-024 was
    # cited in a schema comment and a commit message before its record was ever written,
    # and only the contiguity check noticed -- a reference to a defect nobody can look up
    # is the same dangling pointer the campaign's reserved-id rule exists to prevent.
    root = REPO
    # controls.yaml is a file of deliberate corruptions -- it cites a defect that does
    # not exist precisely to prove the recurrence check fires on one.
    # The PR 78 adversarial review is an imported record whose D-4xx ids from D-441 on
    # are PR 80's own defect log, numbered independently of this one and colliding with
    # it on nine ids. Its addendum says so, and every finding it raises is dispositioned
    # in review-2026-09-04-pr80-stacked-hardening.md. Resolving those ids here would mean
    # either renumbering a dated record nobody may edit or pointing them at unrelated
    # local defects, so the file is exempt rather than rewritten. It is the only import
    # of a foreign log in the corpus; a second one needs its own reason, not this line.
    skip = {
        "defects.yaml",
        "defects.md",
        "controls.yaml",
        "review-2026-09-04-pr78-s11-adversarial.md",
    }
    for path in sorted(root.rglob("*.yaml")) + sorted(root.rglob("*.md")):
        if path.name in skip or "resources" in path.parts or ".venv" in path.parts:
            continue
        # Dot-directories hold vendored agent skills and tooling caches, not our prose.
        parts = path.relative_to(root).parts
        if any(part.startswith(".") or part == "node_modules" for part in parts):
            continue
        cited = set(re.findall(r"\bD-[0-9]{3}\b", path.read_text(encoding="utf-8")))
        errs.extend(
            f"{path.relative_to(root)}: cites {missing}, not in defects.yaml"
            for missing in sorted(cited - known)
        )
    return errs


def corpus_paths() -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    """Every enforced artifact, as (frontmatter-md, pure-yaml).

    Extracted from `main` so the equivalence test and the benchmark validate the same
    corpus this step does. A second enumeration would drift, and the first thing it
    would stop covering is whatever was added last.
    """
    md = sorted_case_paths(FRONTIER.glob("n-*.md")) + sorted(CONTRIBUTORS.glob("*.md"))
    datasets = sorted(p for p in FRONTIER.glob("*.yaml") if not p.name.endswith(".schema.yaml"))
    datasets.append(CONTRIBUTOR_OCCURRENCES)
    datasets += [FRONTIER.parent / "defects.yaml"]
    datasets += sorted(
        path for path in WITNESSES.rglob("*.yaml") if not path.name.endswith(".schema.yaml")
    )
    datasets.append(DOCUMENT_MAP)
    datasets.append(SITE_CHANGELOG)
    datasets.append(KNOWN_BEST_MANIFEST)
    datasets.append(COMPOSITE_FIGURE)
    datasets.append(BOUND_CITATIONS)
    datasets.append(POSTER_CREDITS)
    datasets.append(BIBLIOGRAPHY)
    datasets.append(TRANSLATION_ESCAPE_SCREEN)
    datasets.append(CHUNK_PARTITION_ATLAS)
    datasets.append(CONTACT_ASSEMBLY_GRAMMAR)
    datasets.append(CONTACT_ENUMERATION_PRICING)
    datasets.append(CONTACT_FULL_CELL_CONTROL)
    datasets.append(CONTACT_OVERLAY_GALLERY)
    datasets.append(CHUNK_EVIDENCE_PROFILE)
    datasets.append(PROSPECTIVE_SOURCE_AVAILABILITY)
    datasets.append(PROSPECTIVE_ATLAS_SEED)
    datasets.append(CONTACT_SCAFFOLD_ATLAS)
    datasets.append(CONTACT_STRUCTURES)
    datasets.append(REGULARIZED_INDEX)
    datasets.append(DEFAULT_DRAWINGS)
    datasets.append(FLIP_REGULARIZATION)
    datasets.append(EXACT_SIDE_REGISTER)
    # One record per harness session log. The logs themselves are not retained, so
    # these are the durable artifact rather than a pointer to one and are enforced like
    # any other dataset.
    datasets += sorted(RESOURCE_USAGE.glob("*.yaml"))
    # The join between what a session did and what it cost. Enforced like any dataset,
    # because a report that silently dropped an unmeasured session would total a fraction
    # of the campaign and read as all of it.
    datasets.append(SESSION_CLOSE_REPORT)
    datasets.append(INTAKE_WATCH)
    datasets += sorted(
        path for path in STRATEGIES.glob("*.yaml") if not path.name.endswith(".schema.yaml")
    )
    datasets += sorted(
        path for path in HOSTED.glob("*.yaml") if not path.name.endswith(".schema.yaml")
    )
    return md, datasets


def main() -> int:
    md, datasets = corpus_paths()
    if not md or not datasets:
        print("frontier/ artifacts not found", file=sys.stderr)
        return 2
    failures = 0
    for p in md + datasets:
        errs = check(p)
        if errs:
            failures += 1
            print(f"FAIL {p.name}", file=sys.stderr)
            for e in errs[:6]:
                print(f"     {e}", file=sys.stderr)
    for e in cross_checks() + defect_checks():
        failures += 1
        print(f"FAIL cross-check: {e}", file=sys.stderr)
    from devtools import render_changelog  # noqa: PLC0415

    try:
        render_changelog.load(SITE_CHANGELOG)
    except ValueError as error:
        failures += 1
        print(f"FAIL site changelog semantics: {error}", file=sys.stderr)
    if failures:
        return 1
    print(
        f"  {len(md)} frontmatter-md artifacts + {len(datasets)} pure-yaml datasets "
        f"validate against their declared schemas"
    )
    declared = {payload_and_meta(path)[1]["schema"] for path in md + datasets}
    print(f"  schemas in use: {sorted(declared)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
