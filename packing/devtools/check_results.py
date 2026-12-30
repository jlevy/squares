#!/usr/bin/env python3
"""Validate structural support for the results register's declared rungs.

`epistemics.md` owns the policy. This checker derives V1 and V3 through V5 from the
cited evidence of any origin and the retained reviews, derives C0 through C5 from
the evidence executed beyond the producer by the actor its origin names
(`sqpack.assurance.confirming_execution`) and the confirming-side reviews, takes
each conditional claim's weakest premise chain on each axis
(`sqpack.assurance.claim_support_level`), requires explanations for declared-only V0
and V2, and refuses unsupported promotion, unexplained understatement and a
confirmation above the verification. It also resolves evidence, repository-file and
`produced_by` references -- the campaign records a result came out of, which must
exist -- holds each entry's `scope` to the scopes of the evidence it cites
(`scope_problems`) and each case bound from a recent source, upper and lower, to an
entry that cites it and covers its count (`coverage_problems`), and each verified case
bound on a recent result by others to a mapped review (`verified_lane_review_problems`),
requires retained controls at C3 and above, holds every review in `reviews`
to a mapped, non-superseded, dated document (two adversarial AI reviews by distinct
reviewers and a human oversight record at rung 4; human formalization reviews, an
axiom receipt and an open-review pointer at rung 5), and rejects unknown result ids
in the reader tier. It holds every `headline` to one table cell that states no
number its claim does not, dates every result of this project by `established`
and every result by others by `attribution.published`, never both, and requires
each entry's `registered` date and a `significance.by` of more than one word, which a
YAML comment cut short on three entries (`significance_by_problems`). It requires
each entry's `kind`, one of `KINDS`, and cross-checks it against the relations the
headline and the claim state and the claims of the cited evidence (`kind_problems`).
It holds a `superseded_by`, the later results a result of a kind that is no bound
declares imply it in whole or in part,
to registered results dated no earlier, on a case it shares, and refuses one on a bound,
whose supersession is derived (`superseded_by_problems`). It holds a `builds_on`, which
puts `after …` in the credit of a result of this project, to the sources the
result's own evidence cites. It refuses a rung label in a `claim`, `composition`,
`next_rung` or `significance.rationale`, or in a case record, that asserts a rung no
result the clause is about holds (`devtools.rung_prose`); a statement of what a rung
needs is not such an assertion. A result's status (recorded, reviewed, confirmed, incomplete) is
derived from its rungs by `devtools.result_status` and never stored; this holds
the one hand-recorded workflow fact, an entry's `activity`, to its fields, its
link and its age, and an entry's `unfinished_confirmations`, the confirmations it names
and has not run, to rungs above its own, one listing each, a link that resolves and a
price that is positive, ordered and dated no later than the register's last review
(`unfinished_confirmations_problems`). It holds an entry's `regularizations`, the counts
at which its certificate rearranges a packing another result holds, to counts in its
scope, each once, to a registered result (`of`, and `first_certified_in` where named)
dated no later whose scope holds the count, to a regularizer among the entry's own
sources (or `project`, on a result of this project), and to measurements that are
numbers no lower than zero, one at least where the identity was decided here
(`regularizations_problems`), and its `restatements`, the counts at which the report it
records restates a registered packing under the owner's option D (think-b0w5), to the same
counts and `of`, and to a `devtools.contraction_margin` receipt that finds the
certificate within the predecessor's margin (`restatements_problems`). It ties each
formalization review to the formal
evidence it read (`formalization_of`), and with `--certificates` resolves the
`certificate` of every machine-shaped evidence entry (`certificate_path_problems`).
Human review owns evidence relevance, claim
coverage, composition, significance, novelty, whether a headline says what its
claim says, and the choice between kinds the record cannot tell apart.

Usage, from `packing/`:
    uv run --frozen --all-extras --group dev python -m devtools.check_results
    uv run --frozen --all-extras --group dev python -m devtools.check_results --certificates

The gate runs it with `--certificates`. Without the flag the certificate paths are not
resolved, because a negative-control worker prunes the packets most of them live in and
`test_unmutated_results_checker_is_green_inside_a_worker` holds the plain run green there.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from pathlib import Path, PurePosixPath
from typing import Any, cast

from devtools.build_bound_citations import RECENT_SINCE
from devtools.check_documentation import resolve_entry, resolved_documents
from devtools.result_status import (
    STATUSES,
    activity_problems,
    latest_review,
    link_problem,
    status,
)
from devtools.rung_prose import REGISTER_FIELDS, Standing, label_problems
from devtools.verifier_registry import RANK, confirming_runs, sampled, strongest
from sqpack.assurance import (
    EXTERNAL_ORIGINS,
    PROOF_METHODS,
    claim_support_level,
    conditions,
    confirming_execution,
    external_formal_build_problems,
)
from sqpack.known_best import case_number_from_path, sorted_case_paths
from sqpack.yamlio import safe_load

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
RESULTS = ROOT / "frontier" / "results.yaml"
EVIDENCE = ROOT / "frontier" / "evidence.yaml"
BIBLIOGRAPHY = ROOT / "resources" / "bibliography.yaml"
FRONTIER = ROOT / "frontier"
#: The reader documents whose result mentions must name registered results: README, the
#: synopsis, and the site's overview, results, frontier and papers prose. Each template
#: is held for the results its own prose names: the overview's Recent Results names
#: T-060, T-093, T-065 and the three new exact values in its one paragraph, the papers
#: page T-060, and the Frontier page T-015 and T-016; README is held for its own fuller
#: account of the same progress.
READER_TIER = (
    REPO / "README.md",
    ROOT / "devtools" / "templates" / "overview-article.md",
    ROOT / "devtools" / "templates" / "about-article.md",
    ROOT / "devtools" / "templates" / "atlas-article.md",
    ROOT / "devtools" / "templates" / "all-results-article.md",
    ROOT / "devtools" / "templates" / "verification-article.md",
    ROOT / "devtools" / "templates" / "frontier-article.md",
    ROOT / "devtools" / "templates" / "papers-article.md",
)
DOCUMENT_MAP = REPO / "docs" / "project" / "document-map.yaml"
CAMPAIGN = ROOT / "campaign"
# What each `produced_by` key names, for the refusal message.
PRODUCED_BY_NOUNS = {
    "hypothesis": "hypothesis",
    "agenda_cell": "agenda commitment",
    "session": "agent session",
    "experiment": "experiment round",
}

MACHINE_METHODS = {"exact-algebraic", "interval-certified"}
FORMAL_METHOD = "proof-assistant-checked"
DECLARED_ONLY_V = {"V0", "V2"}
#: How many adversarial AI reviews, by distinct reviewers, rung 4 needs on either axis.
#: Provisional: the owner's "multiple adversarial attempts" read as two
#: (plan-2026-09-30-epistemics-ladder-review, decision 11); one edit reverses it.
ADVERSARIAL_REVIEWS = 2
#: How many human formalization reviews rung 5 needs on each axis. The owner set two at
#: C5; one at V5 is provisional (the same plan, decision 15).
FORMALIZATION_REVIEWS = {"V": 1, "C": 2}
#: What a human oversight record must say it checked (epistemics.md, Review Records).
OVERSIGHT_CHECKS = frozenset({"trust-boundary", "certificate-meaning", "ai-findings"})
#: What a human formalization review must say it checked.
FORMALIZATION_CHECKS = frozenset({"statement-fidelity", "definitions", "axioms", "build"})
ACCEPTING_VERDICTS = frozenset({"accepted", "defects-resolved"})
#: Machine-shaped evidence whose `certificate` names record fields, a lemma or an
#: off-record tree in prose rather than a retained file, as RR-2 of
#: `docs/project/reviews/review-2026-10-11-recent-register-rungs.md` lists them. Every
#: other machine-shaped entry's certificate must resolve (`certificate_path_problems`).
PROSE_CERTIFICATES = frozenset(
    {
        "E-basic-grid-upper",
        "E-basic-area-lower",
        "E-n012-monotonicity-lower",
        "E-n011-h236-rung0-reduction",
    }
)
#: A review the result's own source performed counts toward V and never toward C.
SOURCE_RELATION = "source"
REVIEW_KINDS = frozenset({"adversarial", "confirming", "oversight", "formalization"})
# Whose result an entry is. A `previously-published` result is someone else's and names
# its source; a novel one is this project's and names none (epistemics.md, "Results by
# Others"). `common-knowledge` results owe no citation either way.
ATTRIBUTED_NOVELTY = "previously-published"
FIRST_PARTY_NOVELTY = {"apparently-novel", "confirmed-novel"}
#: A headline is one table cell in the README and `RESULTS.md`, so it has a width.
HEADLINE_LIMIT = 100
#: A number as a headline or claim writes it: an integer, or a decimal.
_NUMBER = re.compile(r"\d+(?:\.\d+)?")
#: What marks a decimal cut short of the one the claim writes.
TRUNCATION = "…"

#: The kinds of result the register holds, each named for what its claim concludes
#: (epistemics.md, Result Kinds), in the order the views list them. The schema's enum
#: is this tuple.
KINDS = (
    "lower-bound",
    "upper-bound",
    "optimality",
    "uniqueness",
    "simplification",
    "formalization",
    "rigidity",
    "case-exclusion",
    "restricted-optimality",
    "exact-side",
    "method-limit",
    "correction",
    "audit",
)
SIMPLIFICATION = "simplification"
#: The result kind `formalization`. A review of `kind: formalization` is another thing,
#: a human expert's review of a formal proof (`FORMALIZATION_REVIEWS`, `FORMALIZATION_CHECKS`).
FORMALIZATION_KIND = "formalization"
#: The kinds of a second proof: each proves again a result the record already holds and
#: moves no bound by itself, its claim names that result, and its headline may restate the
#: result's relation on `s(n)`. A formalization is one a proof assistant checked, by
#: evidence of its own; a simplification is one by a shorter, cleaner or more elementary
#: route, which a proof assistant may also have checked. Where a second proof is both,
#: either kind fits and the owner chooses at registration (epistemics.md, Result Kinds).
SECOND_PROOF_KINDS = frozenset({SIMPLIFICATION, FORMALIZATION_KIND})
#: The relations on `s(n)` each bound kind states, as a headline (`≥`) and a claim (`>=`)
#: write them. These three kinds are the bounds; every other kind is no bound on `s(n)`.
KIND_RELATIONS = {
    "lower-bound": frozenset({"≥", ">=", ">"}),
    "upper-bound": frozenset({"≤", "<=", "<"}),
    "optimality": frozenset({"="}),
}
BOUND_KINDS = frozenset(KIND_RELATIONS)
#: The kinds that say nothing about `s(n)`: a property of one packing, one class of
#: configurations or the packings that attain `s(n)`, which the evidence contract types
#: as `derived-structure`. An exact side is one: the exact value of one stated
#: configuration's side, where no one has decided the packing at that side (T-246).
STRUCTURE_KINDS = frozenset(
    {"uniqueness", "rigidity", "case-exclusion", "restricted-optimality", "exact-side"}
)
STRUCTURE_CLAIM = "derived-structure"
#: `s(n)` and the relation written after it. Several counts may share one relation,
#: `s(27), s(28) ≥ 28/5`. The lookbehind keeps `cos(x) =` from reading as `s(x) =`.
_COUNT = r"(?<![A-Za-z])s\([^)`]*\)"
_RELATION = r"\s*(≥|>=|≤|<=|>|<|=)"
_STATED_RELATION = re.compile(_COUNT + _RELATION)
_LEADING_RELATION = re.compile(rf"`{_COUNT}(?:,\s*{_COUNT})*{_RELATION}")
_RESULT_ID = re.compile(r"\bT-\d{3}\b")
#: How a refusal names the bound a headline opens with.
_OPENS_WITH = {
    "lower-bound": "a lower bound",
    "upper-bound": "an upper bound",
    "optimality": "an exact value",
}


def _rank(rung: str) -> int:
    return int(rung[1])


def _machine_proof_shaped(entry: dict) -> bool:
    """A certificate that replays: exact, interval or proof-assistant checked, with a replay
    command and a passing status. Rung 3's machine evidence on either axis. A run whose
    independence record states a sample is not: it decides the instances it ran and
    nothing about the others (epistemics.md, The Independence Ladder)."""
    return (
        (entry.get("method") in MACHINE_METHODS or entry.get("method") == FORMAL_METHOD)
        and bool(entry.get("certificate"))
        and bool(entry.get("replay"))
        and entry.get("replay_status") == "passed"
        and not sampled(entry)
        and not external_formal_build_problems(entry)
    )


def certificate_path_problems(evidence: Iterable[Mapping[str, Any]]) -> list[str]:
    """Each machine-shaped entry's `certificate` names a retained file or directory.

    `_machine_proof_shaped` holds the field to be a non-empty string, so a mistyped path
    would leave a V3 or C3 standing (RR-2 of
    `docs/project/reviews/review-2026-10-11-recent-register-rungs.md`). A path resolves
    from the repository root or, while the record still carries them, from `packing/`,
    and must stay inside the repository. The entries of `PROSE_CERTIFICATES` name prose;
    one that stops being machine-shaped is reported, so the list cannot outlive its reason.
    """
    problems: list[str] = []
    for entry in evidence:
        eid = str(entry.get("id"))
        shaped = _machine_proof_shaped(dict(entry))
        if eid in PROSE_CERTIFICATES:
            if not shaped:
                problems.append(
                    f"{eid}: listed among the prose certificates but not machine-shaped"
                )
            continue
        if not shaped:
            continue
        raw = str(entry["certificate"])
        pure = PurePosixPath(raw)
        inside = not pure.is_absolute() and ".." not in pure.parts
        if not inside or not any(
            (base / pure).exists() and (base / pure).resolve().is_relative_to(REPO.resolve())
            for base in (REPO, ROOT)
        ):
            problems.append(
                f"{eid}: certificate names no retained file or directory, from the "
                f"repository root or from packing/: {raw}"
            )
    return problems


def _formal(entry: dict) -> bool:
    """Rung 5's machine evidence: a formal build with its axiom receipt retained.

    The axiom receipt can disclose native compilation in the trust boundary; a formal
    build is not necessarily kernel-only computation.
    """
    return (
        entry.get("method") == FORMAL_METHOD
        and _machine_proof_shaped(entry)
        and bool(entry.get("axioms_receipt"))
    )


def _confirming_side(review: dict) -> bool:
    return review.get("relation") != SOURCE_RELATION


def _distinct_reviewers(reviews: Iterable[dict]) -> int:
    return len(
        {" ".join(str(review.get("reviewer", "")).split()).casefold() for review in reviews}
    )


def adversarially_reviewed(reviews: list[dict], *, confirming: bool = False) -> bool:
    """Rung 4's AI review: `ADVERSARIAL_REVIEWS` adversarial reviews by distinct
    reviewers, and the latest-dated review of the result accepts the claim, so every
    defect found has a disposition. On the confirming side, the source's own reviews
    do not count."""
    pool = [review for review in reviews if not confirming or _confirming_side(review)]
    adversarial = [
        review
        for review in pool
        if review.get("kind") == "adversarial" and review.get("reviewer_kind") == "ai"
    ]
    if _distinct_reviewers(adversarial) < ADVERSARIAL_REVIEWS:
        return False
    latest = latest_review(pool)
    return latest is not None and latest.get("verdict") in ACCEPTING_VERDICTS


def _human_records(reviews: Iterable[dict], kind: str, checks: frozenset[str]) -> list[dict]:
    return [
        review
        for review in reviews
        if review.get("kind") == kind
        and review.get("reviewer_kind") == "human"
        and checks <= set(review.get("checked") or [])
        and review.get("verdict") in ACCEPTING_VERDICTS
    ]


def overseen(reviews: list[dict], *, confirming: bool = False) -> bool:
    """Rung 4's human oversight: one accepting human record that checked the trust
    boundary, the certificate's meaning and the AI reviews' findings."""
    pool = [review for review in reviews if not confirming or _confirming_side(review)]
    return bool(_human_records(pool, "oversight", OVERSIGHT_CHECKS))


def formalization_reviews(
    reviews: list[dict], *, confirming: bool = False, of: Iterable[str] = ()
) -> int:
    """How many distinct human experts, none the formalization's author, reviewed the
    formal statement, definitions, axioms and build of one of the formal entries `of`
    and accepted them.

    A review counts only for the formal evidence its `formalization_of` names, so a
    result that cites two formalizations cannot pair a build of one with a review of
    the other (LR-7 of `docs/project/reviews/review-2026-10-11-lean-backed-rungs.md`).
    """
    formal = frozenset(of)
    pool = [review for review in reviews if not confirming or _confirming_side(review)]
    experts = [
        review
        for review in _human_records(pool, "formalization", FORMALIZATION_CHECKS)
        if review.get("independent_of_author") is True
        and review.get("formalization_of") in formal
    ]
    return _distinct_reviewers(experts)


def derive_confirmation(
    entries: list[dict],
    reviews: list[dict] | None = None,
    *,
    open_review: bool = False,
    record: Mapping[str, Any] | None = None,
) -> str:
    """The confirmation rung that evidence executed beyond the producer and the
    confirming-side reviews support (epistemics.md, Confirmation)."""
    entries = [entry for entry in entries if not sampled(entry)]
    return _supported_rung(
        entries, reviews, confirming=True, record=record, open_review=open_review
    )


def _supported_rung(
    entries: list[dict],
    reviews: list[dict] | None,
    *,
    confirming: bool,
    record: Mapping[str, Any] | None,
    open_review: bool = False,
) -> str:
    """Take each claim's strongest complete chain, then the whole claim's weakest part."""
    evidence_by_id = {entry["id"]: entry for entry in entries if "id" in entry}
    readers = _premise_readers(evidence_by_id)

    def atom_level(entry: Mapping[str, object]) -> int:
        # A formalization review names the entry it read; it counts beside that entry and
        # beside every premise that entry's proof rests on, which the review read with it.
        eid = str(entry.get("id"))
        named = frozenset({eid, *readers.get(eid, ())})
        if not confirming:
            return verification_level(entry, reviews, named=named)
        return _rank(
            _derive_confirmation([dict(entry)], reviews, open_review=open_review, named=named)
        )

    def supported_level(entry: dict) -> int:
        level = claim_support_level(entry, evidence_by_id, atom_level, confirming=confirming)
        # Reading a conditional claim is still a read, even when its execution chain
        # cannot establish the unconditional conclusion.
        if (
            confirming
            and entry.get("origin") in EXTERNAL_ORIGINS
            and _qualifying_read(entry.get("external_review") or {})
        ):
            level = max(level, 1)
        return level

    pools = _claim_pools(record, entries) if record is not None else [entries]
    level = min(max((supported_level(entry) for entry in pool), default=0) for pool in pools)
    return f"{'C' if confirming else 'V'}{level}"


def _premise_readers(evidence_by_id: Mapping[str, Mapping[str, Any]]) -> dict[str, set[str]]:
    """For each entry, the entries whose proof rests on it, directly or through other
    premises (`proof.conditional_on`): a formalization review of one of those read it."""
    premises = {
        eid: {ref for _hypothesis, refs in conditions(entry) for ref in refs}
        for eid, entry in evidence_by_id.items()
    }
    readers: dict[str, set[str]] = {}
    for top, direct in premises.items():
        seen: set[str] = set()
        stack = list(direct)
        while stack:
            ref = stack.pop()
            if ref in seen or ref == top:
                continue
            seen.add(ref)
            readers.setdefault(ref, set()).add(top)
            stack.extend(premises.get(ref, ()))
    return readers


def _derive_confirmation(
    entries: list[dict],
    reviews: list[dict] | None = None,
    *,
    open_review: bool = False,
    named: Iterable[str] | None = None,
) -> str:
    """The rung supported by one complete claim pool. A formalization review counts when
    it names one of `named`, by default the pool's own rebuilt formal entries."""
    reviews = list(reviews or [])
    # A formal build run elsewhere confirms only once it is admitted: without its
    # retained receipts and read it is not even a replay of unknown method (C2).
    ours = [
        entry
        for entry in entries
        if confirming_execution(entry) and not external_formal_build_problems(entry)
    ]
    rebuilt = [
        entry for entry in ours if _formal(entry) and entry.get("origin") == "replayed-here"
    ]
    if (
        rebuilt
        and open_review
        and formalization_reviews(
            reviews,
            confirming=True,
            of=(str(entry.get("id")) for entry in rebuilt) if named is None else named,
        )
        >= FORMALIZATION_REVIEWS["C"]
    ):
        return "C5"
    machine = [entry for entry in ours if _machine_proof_shaped(entry)]
    if (
        machine
        and adversarially_reviewed(reviews, confirming=True)
        and overseen(reviews, confirming=True)
    ):
        return "C4"
    if machine:
        return "C3"
    if any(
        entry.get("replay") and entry.get("replay_status") == "passed" and not sampled(entry)
        for entry in ours
    ):
        return "C2"
    if any(
        entry.get("origin") in EXTERNAL_ORIGINS
        and _qualifying_read(entry.get("external_review") or {})
        for entry in entries
    ):
        return "C1"
    return "C0"


def distinct_methods(entries: list[dict]) -> int:
    """The attribute shown beside the rung: how many distinct machine methods the
    confirming entries decide the claim by. Never a rung (epistemics.md, Confirmation)."""
    evidence_by_id = {entry["id"]: entry for entry in entries if "id" in entry}
    return len(
        {
            entry.get("method")
            for entry in entries
            if confirming_execution(entry)
            and _machine_proof_shaped(entry)
            and claim_support_level(entry, evidence_by_id, lambda _: 1, confirming=True)
        }
    )


def third_party_replayed(entries: list[dict]) -> bool:
    """The attribute shown beside the rung: a third party's own replay is retained."""
    evidence_by_id = {entry["id"]: entry for entry in entries if "id" in entry}
    return any(
        entry.get("origin") == "independently-external"
        and confirming_execution(entry)
        and _machine_proof_shaped(entry)
        and claim_support_level(entry, evidence_by_id, lambda _: 1, confirming=True)
        for entry in entries
    )


#: The claims that carry each half of an exact value.
_LOWER_CLAIMS = frozenset({"lower-bound", "exact-value"})
_UPPER_CLAIMS = frozenset({"upper-bound", "exact-value"})


def proved_kind(record: Mapping[str, Any]) -> str | None:
    """The conclusion of a result, including the kind a second proof proves again."""
    kind = record.get("kind")
    return record.get("proves_kind") if kind in SECOND_PROOF_KINDS else kind


def _claim_pools(record: Mapping[str, Any], entries: list[dict]) -> list[list[dict]]:
    """Evidence for each required conclusion at each count, never a component proof.

    Exact-value evidence covers both bound sides. A whole result takes its weakest side
    and count. A second proof requires the conclusion its `proves_kind` declares, which
    kind validation checks against its target and the relations its own claim states.
    """
    kind = proved_kind(record)
    if record.get("kind") in SECOND_PROOF_KINDS and (
        kind not in KINDS or kind in SECOND_PROOF_KINDS
    ):
        return [[]]
    if kind in BOUND_KINDS:
        claims = (
            (_LOWER_CLAIMS,)
            if kind == "lower-bound"
            else (_UPPER_CLAIMS,)
            if kind == "upper-bound"
            else (_LOWER_CLAIMS, _UPPER_CLAIMS)
        )
    elif record.get("kind") in SECOND_PROOF_KINDS:
        claims = (frozenset({STRUCTURE_CLAIM}),)
    else:
        return [entries]
    if is_asymptotic(record["scope"]):
        return [
            [
                entry
                for entry in entries
                if entry.get("claim") in side and is_asymptotic(entry.get("scope") or {})
            ]
            for side in claims
        ] or [[]]
    counts = scope_values(dict(record["scope"]))
    return [
        [
            entry
            for entry in entries
            if entry.get("claim") in side
            and n in scope_values(entry.get("scope") or {"n_values": []})
        ]
        for n in sorted(counts)
        for side in claims
    ] or [[]]


def confirmation_code(
    record: Mapping[str, Any], entries: Sequence[Mapping[str, Any]]
) -> str | None:
    """The attribute shown beside the rung: how the code of the result's confirming runs
    stands to the code its producer used, as a `relationship_to_generator` value, or
    nothing where no confirming run is recorded. Never a rung (epistemics.md,
    Confirmation).

    The runs are `confirming_runs`, executed beyond the producer with a passing replay
    and their premises confirmed, the machine-shaped
    ones where there are any. Each part of the claim takes the relation furthest from the
    producer's code among the runs that confirm it, and the result takes the part closest
    to it: an optimality result is as independent as the less independent of its halves,
    so the grid replay of an upper half never makes a lower half re-run with the source's
    own checker read as re-implemented. A bound reads its own runs. Values and second
    proofs require their declared conclusion at every count; other kinds read all runs.
    """
    runs = confirming_runs(entries)
    machine = [entry for entry in runs if _machine_proof_shaped(dict(entry))]
    pool = machine or runs
    if not pool:
        return None
    pools = _claim_pools(record, [dict(entry) for entry in pool])
    relations = [strongest(part) for part in pools]
    if any(relation is None for relation in relations):
        return None
    return min(
        (relation for relation in relations if relation is not None), key=RANK.__getitem__
    )


#: The word whose kind the prose rule asks for, as a verb or a participle; a novelty label,
#: a status in code, or a hypothesis a run bears out (``confirms H-219``) is not the word.
_CONFIRMED = re.compile(r"(?<![\w`])confirm(?:ed|s)(?![\w`-])(?!\s+H-\d)", re.IGNORECASE)
#: The phrases that say which kind of confirmation a sentence means (epistemics.md,
#: Confirmation): the producer's own code re-run, a re-implementation sharing its named
#: components, or an independent re-implementation.
CONFIRMATION_KINDS = re.compile(
    r"producer[\u2019']s (?:own )?(?:verification )?code"
    r"|independent(?:ly)?[ -]re-?implement|independent implementation"
    r"|shar(?:es|ing|ed) (?:the producer[\u2019']s )?(?:named )?components",
    re.IGNORECASE,
)
_SENTENCE_END = re.compile(r"(?<=[.;:])\s+(?=[A-Z`(\[])")


def confirmation_prose_problems(record: Mapping[str, Any]) -> list[str]:
    """Sentences of a result's `claim`, `composition` or `next_rung` that say "confirmed" or
    "confirms" without saying which kind of confirmation: the producer's code re-run, shared
    components, or an independent re-implementation. `notes` is history and exempt."""
    return [
        f"{record['id']}: {name} says confirmed without saying how: {sentence[:90]}"
        for name in ("claim", "composition", "next_rung")
        for sentence in _SENTENCE_END.split(" ".join(str(record.get(name) or "").split()))
        if _CONFIRMED.search(sentence) and not CONFIRMATION_KINDS.search(sentence)
    ]


def review_problems(
    record: dict,
    document_map: dict,
    evidence_index: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[str]:
    """What is wrong with a result's `reviews` and `open_review`, structurally: each
    review exists, is mapped as a non-superseded review, names its reviewer and date,
    covers this result when it names what it covers; a human reviewer states a
    relation; a formalization review names, in `formalization_of`, a proof-assistant-
    checked entry this result cites, and no other review names one; the open-review
    pointer's retained copy exists."""
    rid = record["id"]
    problems: list[str] = []
    for review in record.get("reviews") or []:
        problems.extend(formalization_of_problems(record, review, evidence_index))
        path = str(review.get("path", ""))
        if problem := repository_file_problem(path):
            problems.append(f"{rid}: review path {problem}: {path}")
        entry = _document_map_entry(path, document_map)
        if not (
            entry and entry.get("role") == "review" and entry.get("lifecycle") != "superseded"
        ):
            problems.append(
                f"{rid}: review is not a non-superseded review in the document map: {path}"
            )
        if review.get("kind") not in REVIEW_KINDS:
            problems.append(f"{rid}: review {path} has no kind")
        if _iso_date(review.get("date")) is None:
            problems.append(f"{rid}: review {path} is not dated")
        if review.get("reviewer_kind") == "human" and not review.get("relation"):
            problems.append(f"{rid}: human review {path} states no relation to the project")
        covers = review.get("covers")
        if covers and rid not in covers:
            problems.append(f"{rid}: review {path} covers {covers}, not this result")
    if open_review := record.get("open_review"):
        retained = str(open_review.get("retained", ""))
        pure = PurePosixPath(retained)
        if pure.is_absolute() or ".." in pure.parts or not (REPO / pure).exists():
            problems.append(
                f"{rid}: open_review.retained does not name a retained path: {retained}"
            )
    return problems


def formalization_of_problems(
    record: Mapping[str, Any],
    review: Mapping[str, Any],
    evidence_index: Mapping[str, Mapping[str, Any]] | None,
) -> list[str]:
    """A formalization review is tied to the formal evidence it read (LR-7 of
    `docs/project/reviews/review-2026-10-11-lean-backed-rungs.md`): its
    `formalization_of` is an entry the result cites whose method is proof-assistant
    checked. Without the evidence register only presence and citation are checked."""
    rid = record["id"]
    path = review.get("path")
    named = review.get("formalization_of")
    if review.get("kind") != "formalization":
        if named is not None:
            return [f"{rid}: review {path} is no formalization review but names one"]
        return []
    if not named:
        return [f"{rid}: formalization review {path} names no formalization_of"]
    if named not in (record.get("evidence") or []):
        return [f"{rid}: formalization review {path} reads {named}, which it does not cite"]
    entry = (evidence_index or {}).get(str(named))
    if evidence_index is not None and (entry is None or entry.get("method") != FORMAL_METHOD):
        return [
            (
                f"{rid}: formalization review {path} reads {named}, which is not "
                f"{FORMAL_METHOD} evidence"
            )
        ]
    return []


def _qualifying_read(review: dict) -> bool:
    return (
        review.get("state") in {"informally-verified", "defect-found"}
        and bool(review.get("date"))
        and bool(review.get("reviewed_by"))
        and bool(review.get("note"))
    )


def _document_map_entry(path: str, document_map: Mapping[str, Any]) -> Mapping[str, Any] | None:
    return resolve_entry(path, document_map)


def repository_file_problem(path: str) -> str | None:
    pure = PurePosixPath(path)
    if pure.is_absolute() or pure.as_posix() != path or ".." in pure.parts:
        return "must be a normalized repository-relative path"
    target = (REPO / pure).resolve()
    try:
        target.relative_to(REPO.resolve())
    except ValueError:
        return linked_repository_file_problem(path)
    if not target.is_file():
        return "does not name a file"
    return None


def linked_repository_file_problem(path: str) -> str | None:
    """Only separately admitted exact proof and atlas leaves may link outside."""
    from devtools import evand_arrangement_houses as evand  # noqa: PLC0415
    from devtools import gupta_house_links as gupta  # noqa: PLC0415
    from devtools import refinement_house_links as refinements  # noqa: PLC0415
    from devtools import ryxu_house_links as ryxu  # noqa: PLC0415
    from devtools import squish_second_update_confirmation as second  # noqa: PLC0415
    from devtools import squish_second_update_house_links as house  # noqa: PLC0415
    from devtools import upper_bound_houses as adopted  # noqa: PLC0415
    from devtools.squish_followup_packets import linked_certificate_problem  # noqa: PLC0415

    # Proof paths name their fixed source; atlas paths additionally require the
    # private current selection. A linked witness cannot choose its own validator.
    proofs = {
        f"packing/witnesses/squish-422-second-update-2026/n-{n:03d}-rational.yaml.gz"
        for n in second.NUMBERS
    }
    if path in proofs:
        return second.linked_certificate_problem(path, repository=REPO)
    owners = (
        (gupta, gupta.NUMBERS, gupta.reports.SOURCE_KEY),
        (ryxu, ryxu.NUMBERS, ryxu.SOURCE_KEY),
        (house, house.LINK_NUMBERS, house.confirmation.reported.SOURCE_KEY),
        (refinements, refinements.packets.COUZO.numbers, refinements.packets.COUZO.key),
        (refinements, refinements.packets.N68.numbers, refinements.packets.N68.key),
        (evand, evand.NUMBERS, evand.reports.SOURCE_KEY),
        # The houses adopted on 2026-10-11, each count under its own source's key.
        *((adopted, (m,), adopted.source_for(m).key) for m in adopted.NUMBERS),
    )
    declared = {
        f"packing/witnesses/known-best/n-{n:03d}.yaml": n
        for _owner, numbers, _key in owners
        for n in numbers
    }
    if path in declared:
        n = declared[path]
        frontier = REPO / "packing/frontier" / f"n-{n:03d}.md"
        if frontier.is_symlink() or not frontier.resolve().is_relative_to(REPO.resolve()):
            return "selected frontier escapes the private checkout"
        try:
            selected = _frontmatter(frontier)["packing"]
            selected_n = selected["n"]
            source_key = selected["reported_upper_bound"]["source_key"]
        except ValueError, KeyError, TypeError, OSError:
            return "linked house requires its complete private selected frontier"
        for owner, numbers, expected_key in owners:
            if n not in numbers:
                continue
            if selected_n == n and source_key == expected_key:
                return owner.linked_house_problem(path, repository=REPO)
        return "selected source has no admitted linked-house owner"
    return linked_certificate_problem(path, repository=REPO)


def repository_file_problems(paths: Iterable[str]) -> dict[str, str | None]:
    """Check one register invocation, sharing each packet's complete linked-proof admission."""
    from devtools import squish_followup_packets as first  # noqa: PLC0415
    from devtools.squish_second_update_packets import NUMBERS  # noqa: PLC0415

    selected = dict.fromkeys(paths)
    declared = {
        f"packing/witnesses/squish-422-second-update-2026/n-{n:03d}-rational.yaml.gz"
        for n in NUMBERS
    }
    linked = [
        path
        for path in selected
        if path in declared and not (REPO / path).resolve().is_relative_to(REPO.resolve())
    ]
    problems: dict[str, str | None] = {}
    if linked:
        from devtools import squish_second_update_confirmation as second  # noqa: PLC0415

        problems.update(second.linked_certificate_problems(linked, repository=REPO))
    first_declared = {
        f"packing/witnesses/squish-401-update-2026/n-{n:03d}-rational.yaml.gz"
        for n in first.RESULT_NUMBERS
    }
    first_linked = [
        path
        for path in selected
        if path in first_declared and not (REPO / path).resolve().is_relative_to(REPO.resolve())
    ]
    if first_linked:
        problems.update(first.linked_certificate_problems(first_linked, repository=REPO))
    problems.update(
        (path, repository_file_problem(path)) for path in selected if path not in problems
    )
    return problems


def _frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    return safe_load(text[4 : text.index("\n---", 4)]) or {}


def campaign_ids() -> dict[str, set[str]]:
    """The ids a `produced_by` entry may name, read from the campaign record.

    Hypotheses, sessions and rounds carry their id as the filename prefix, which is the
    naming rule `packing-ledger check` enforces, so the prefix is read rather than every
    frontmatter parsed. Agenda commitments live inside their agenda's frontmatter and
    are read from there.
    """

    def prefixes(paths: Iterable[Path], pattern: str) -> set[str]:
        return {match.group() for path in paths if (match := re.match(pattern, path.name))}

    cells: set[str] = set()
    for path in sorted((CAMPAIGN / "agendas").glob("agenda-*.md")):
        agenda = _frontmatter(path).get("agenda") or {}
        cells.update(item["id"] for item in agenda.get("items") or [])
    return {
        "hypothesis": prefixes((CAMPAIGN / "hypotheses").glob("H-*.md"), r"H-\d{3}"),
        "agenda_cell": cells,
        "session": prefixes(
            (CAMPAIGN / "agent-sessions").glob("session-*.md"), r"session-\d{3}"
        ),
        "experiment": prefixes(CAMPAIGN.glob("series/*/experiments/exp-*.md"), r"exp-\d{3}"),
    }


LOWER_BOUND_FIELDS = ("reported_lower_bound", "verified_lower_bound")
BOUND_FIELDS = (*LOWER_BOUND_FIELDS, "reported_upper_bound", "verified_upper_bound")


def case_packings(frontier: Path = FRONTIER) -> list[Mapping[str, Any]]:
    """Each case record's `packing` front matter, in `n` order."""
    return [
        _frontmatter(path).get("packing") or {}
        for path in sorted_case_paths(frontier.glob("n-*.md"))
    ]


def case_bound_evidence(
    frontier: Path = FRONTIER,
    fields: tuple[str, ...] = LOWER_BOUND_FIELDS,
    packings: Sequence[Mapping[str, Any]] | None = None,
) -> dict[int, set[str]]:
    """The evidence each case's bound fields cite, by `n`; the lower bounds by default.

    Both lanes, because a reported bound is a result the record acts on as surely as a
    verified one: it is registered when the source is taken in and waits on a replay.
    `packings`, from `case_packings`, spares a caller that asks for several fields
    reading every record again for each.
    """
    cited: dict[int, set[str]] = {}
    for case in case_packings(frontier) if packings is None else packings:
        ids: set[str] = set()
        for field in fields:
            ids.update((case.get(field) or {}).get("evidence") or [])
        cited[int(case["n"])] = ids
    return cited


def is_asymptotic(scope: Mapping[str, Any]) -> bool:
    """Whether a scope covers an asymptotic theorem rather than a finite set of `n`."""
    return bool(scope.get("asymptotic"))


def scope_values(scope: Mapping[str, Any]) -> set[int]:
    if is_asymptotic(scope):
        return set()
    if "n_values" in scope:
        return set(scope["n_values"])
    return set(range(scope["n_min"], scope["n_max"] + 1))


def _dated(source: Mapping[str, Any] | None) -> str | None:
    return str(source["dated"]) if source and source.get("dated") else None


def attribution_problems(record: dict, sources: dict[str, dict]) -> list[str]:
    """What is wrong with a result's `attribution`, given the bibliography."""
    rid, novelty = record["id"], record["novelty"]
    attribution = record.get("attribution")
    if novelty == ATTRIBUTED_NOVELTY and not attribution:
        return [f"{rid}: a previously-published result names its source in attribution"]
    if novelty in FIRST_PARTY_NOVELTY and attribution:
        return [f"{rid}: an {novelty} result is this project's and carries no attribution"]
    if not attribution:
        return []
    problems: list[str] = []
    recent = attribution["published"] >= RECENT_SINCE.isoformat()
    for key in attribution["source_keys"]:
        source = sources.get(key)
        if source is None:
            problems.append(f"{rid}: attribution names {key}, which bibliography.yaml lacks")
        elif recent and not source.get("lineage"):
            problems.append(
                f"{rid}: {key} has no lineage, which a result by others published since "
                f"{RECENT_SINCE.isoformat()} needs"
            )
    return problems


def builds_on_problems(
    record: dict, sources: Mapping[str, Mapping[str, Any]], cited: Sequence[Mapping[str, Any]]
) -> list[str]:
    """What is wrong with a result's `builds_on`: whose work this project's result rests on.

    The field is what puts `after …` in a result's credit, so it may say only what the
    record already holds. It belongs to a result of this project, since a result by
    others takes its whole credit line from the bibliography. Each source it names is
    one an evidence entry the result cites already names as its `source_key`, and each
    credited name is an author of one of those sources.
    """
    builds_on = record.get("builds_on")
    if not builds_on:
        return []
    rid = record["id"]
    if record.get("attribution"):
        return [
            f"{rid}: a result by others takes its credit from the bibliography, not builds_on"
        ]
    problems: list[str] = []
    evidenced = {entry.get("source_key") for entry in cited}
    authors: set[str] = set()
    for key in builds_on["source_keys"]:
        source = sources.get(key)
        if source is None:
            problems.append(f"{rid}: builds_on names {key}, which bibliography.yaml lacks")
            continue
        authors.update(source["authors"])
        if key not in evidenced:
            problems.append(
                f"{rid}: builds_on names {key}, which no evidence entry the result cites "
                "carries as its source_key"
            )
    problems.extend(
        f"{rid}: builds_on credits {name}, who is not an author of "
        f"{', '.join(builds_on['source_keys'])}"
        for name in builds_on["credit"]
        if name not in authors
    )
    return problems


def corrects_problems(
    record: dict,
    sources: Mapping[str, Mapping[str, Any]],
    records: Mapping[str, Mapping[str, Any]],
) -> list[str]:
    """What is wrong with a result's `corrects`: the published work it stands in for.

    The field names outside work, so a page can say which publication a bound corrects.
    Its source is in the bibliography, its result is the register's record of that same
    publication, and that record is not itself sound any more: a result standing in for a
    published one that still holds would be a stronger bound, not a correction.
    """
    corrects = record.get("corrects")
    if not corrects:
        return []
    rid = record["id"]
    key, target = corrects["source_key"], corrects["result"]
    problems: list[str] = []
    if key not in sources:
        problems.append(f"{rid}: corrects names {key}, which bibliography.yaml lacks")
    corrected = records.get(target)
    if corrected is None:
        return [*problems, f"{rid}: corrects names {target}, which is not a registered result"]
    if target == rid:
        problems.append(f"{rid}: a result does not correct itself")
    keys = set((corrected.get("attribution") or {}).get("source_keys") or [])
    if keys and key not in keys:
        problems.append(
            f"{rid}: corrects {target} as {key}, but {target} credits {sorted(keys)}"
        )
    if corrected.get("verification") != "V0":
        problems.append(
            f"{rid}: corrects {target}, which still stands at {corrected.get('verification')}"
        )
    return problems


def recent_evidence(entry: Mapping[str, Any], sources: Mapping[str, Mapping[str, Any]]) -> bool:
    """Whether an evidence entry carries a result the register must hold: this project's
    own new result, or another's from a source dated on or after `RECENT_SINCE`."""
    if entry.get("novelty") in FIRST_PARTY_NOVELTY:
        return True
    if entry.get("novelty") == ATTRIBUTED_NOVELTY:
        dated = _dated(sources.get(str(entry.get("source_key"))))
        return dated is not None and dated >= RECENT_SINCE.isoformat()
    return False


def headline_problems(record: dict) -> list[str]:
    """What is wrong with a result's `headline`, read against its own claim.

    The headline is what a table shows in place of the claim, so it may shorten the claim
    but not add to it: every number it writes is one the claim writes, or a decimal the
    claim writes cut short and marked with an ellipsis. Whether the words say what the
    claim says, and keep its relation, is review's.
    """
    rid = record["id"]
    headline = record.get("headline")
    if not isinstance(headline, str) or not headline.strip():
        return [f"{rid}: states no headline"]
    problems: list[str] = []
    if len(headline) > HEADLINE_LIMIT:
        problems.append(
            f"{rid}: headline is {len(headline)} characters, over the {HEADLINE_LIMIT} "
            "a table cell takes"
        )
    if headline != headline.strip() or "\n" in headline:
        problems.append(f"{rid}: headline is not one trimmed line")
    claimed = set(_NUMBER.findall(str(record.get("claim", ""))))
    for match in _NUMBER.finditer(headline):
        number = match.group()
        truncated = headline[match.end() : match.end() + 1] == TRUNCATION and any(
            "." in number and written.startswith(number) for written in claimed
        )
        if number not in claimed and not truncated:
            problems.append(f"{rid}: headline states {number}, which its claim does not")
    return problems


def kind_label(kind: str) -> str:
    """A kind as a reader sees it: `case-exclusion` is "case exclusion"."""
    return kind.replace("-", " ")


def stated_relations(text: str) -> set[str]:
    """Every relation `text` writes directly after an `s(n)`."""
    return set(_STATED_RELATION.findall(text))


def headline_kind(headline: str) -> str | None:
    """The bound a headline states where it opens with one: `` `s(17) ≥ …` `` is a
    lower bound, `` `s(29) ≤ …` `` an upper bound and `` `s(13) = 4` `` optimality.
    A headline that opens with words derives nothing."""
    match = _LEADING_RELATION.match(headline)
    if not match:
        return None
    return next(kind for kind, relations in KIND_RELATIONS.items() if match[1] in relations)


def _relation_problems(kind: str, headline: str, claim: str) -> list[str]:
    """Where the relations a headline and a claim write disagree with a declared kind."""
    label = kind_label(kind)
    opens = headline_kind(headline)
    if opens is not None and kind != opens and kind not in SECOND_PROOF_KINDS:
        return [f"kind is {label}, but its headline opens with {_OPENS_WITH[opens]}"]
    in_headline, in_claim = stated_relations(headline), stated_relations(claim)
    if kind == "optimality":
        if "=" not in in_headline | in_claim:
            return ["an optimality result states an exact value, s(n) = v"]
        return []
    if kind in BOUND_KINDS:
        relations = KIND_RELATIONS[kind]
        problems = [
            f"kind is {label}, but its headline states s(n) {relation}"
            for relation in sorted(in_headline - relations)
        ]
        if in_claim and not in_claim & relations:
            problems.append(
                f"kind is {label}, but its claim states only s(n) {', '.join(sorted(in_claim))}"
            )
        return problems
    if kind in STRUCTURE_KINDS and in_headline:
        relation = min(in_headline)
        article = "an" if label.startswith("exact") else "a"
        return [
            f"{article} {label} is no bound on s(n), but its headline states s(n) {relation}"
        ]
    return []


def _evidence_needed(kind: str, claims: set[str]) -> str | None:
    """What a kind's cited evidence must claim and does not, or nothing."""
    if kind == "optimality":
        if "exact-value" in claims or {"lower-bound", "upper-bound"} <= claims:
            return None
        return "`exact-value`, or both `lower-bound` and `upper-bound`"
    if kind in BOUND_KINDS:
        return None if claims & {kind, "exact-value"} else f"`{kind}` or `exact-value`"
    if kind in STRUCTURE_KINDS and STRUCTURE_CLAIM not in claims:
        return f"`{STRUCTURE_CLAIM}`"
    return None


def kind_problems(
    record: dict,
    cited: Iterable[Mapping[str, Any]],
    scopes: Mapping[str, set[int]],
    evidence_of: Mapping[str, Iterable[str]] | None = None,
    records: Mapping[str, Mapping[str, Any]] | None = None,
) -> list[str]:
    """What is wrong with a result's `kind`, read against its own record.

    The kind is declared, and three things the record already holds check it.

    - **The relations written.** A headline that opens with a relation on `s(n)` states
      its kind, and only a second proof of a result the record holds, a simplification or
      a formalization (`SECOND_PROOF_KINDS`), may restate one under another kind. A
      bound's headline writes no relation of another direction, its claim writes one of
      its own if it writes any, and an optimality result writes its `=`. A kind that says
      nothing about `s(n)` has a headline that writes none.
    - **The cited evidence.** It claims what the kind needs: the bound for a bound, an
      exact value or both halves for optimality, and `derived-structure` for the kinds
      that say nothing about `s(n)`. A formalization cites evidence of its own that a
      proof assistant checked (`proof_assistant_checked`), covering its conclusion on every
      claimed case. `proves_kind` declares that conclusion and matches the target's kind.
      Its own is what the results
      it proves again do not cite: a second proof may cite their evidence for the half
      it shares with them, as `T-054` and `T-055` cite the grid's, and a proof assistant's
      check of the result it proves again is no check of the second proof.
      `evidence_of` is every result's cited evidence ids. A simplification may cite such
      evidence too: where a second proof is both, the owner chooses its kind.
    - **The results the claim names.** The claim of a simplification or a formalization
      names the registered result it proves again, on a case they share. `scopes` is
      every result's cases.

    Method limit, correction and audit are told apart by review alone.
    """
    rid = record["id"]
    kind = record.get("kind")
    if kind is None:
        return [f"{rid}: states no kind"]
    if kind not in KINDS:
        return [f"{rid}: kind {kind} is not one of {', '.join(KINDS)}"]
    headline = str(record.get("headline", ""))
    claim = " ".join(str(record.get("claim", "")).split())
    cited = list(cited)
    conclusion = proved_kind(record)
    problems = _relation_problems(kind, headline, claim)
    if kind in SECOND_PROOF_KINDS:
        if conclusion not in KINDS or conclusion in SECOND_PROOF_KINDS:
            problems.append(
                "a second proof declares the non-second-proof kind it proves again "
                "in proves_kind"
            )
        else:
            problems.extend(_relation_problems(conclusion, headline, claim))
    needed = _evidence_needed(conclusion or kind, {str(entry.get("claim")) for entry in cited})
    if needed is not None:
        problems.append(f"kind is {kind_label(kind)}, and no cited evidence claims {needed}")
    if kind in SECOND_PROOF_KINDS:
        cases = scopes.get(rid, set())
        named = {other for other in _RESULT_ID.findall(claim) if other != rid}
        again_of = {other for other in named if cases & scopes.get(other, set())}
        if not again_of:
            again = (
                "formalizes or proves again" if kind == FORMALIZATION_KIND else "proves again"
            )
            problems.append(
                f"a {kind}'s claim names the registered result it {again}, on a case they share"
            )
        if records is not None and again_of:
            matching = {
                other
                for other in again_of
                if other in records and proved_kind(records[other]) == conclusion
            }
            if cases - set().union(*(scopes[other] for other in matching)):
                problems.append(
                    "proves_kind does not match a named target's conclusion "
                    "on every claimed case"
                )
        theirs = {str(ref) for other in again_of for ref in (evidence_of or {}).get(other, ())}
        own = [
            dict(entry)
            for entry in cited
            if proof_assistant_checked(entry)
            and str(entry.get("id")) not in theirs
            and not sampled(entry)
        ]
        scoped = {**record, "scope": {"n_values": sorted(cases)}}
        checked = bool(cases) and all(_claim_pools(scoped, own))
        if kind == FORMALIZATION_KIND and not checked:
            problems.append(
                "kind is formalization, and no cited evidence of its own is "
                f"`{FORMAL_METHOD}`, performed or reported"
            )
    return [f"{rid}: {problem}" for problem in problems]


def proof_assistant_checked(entry: Mapping[str, Any]) -> bool:
    """Whether an evidence entry is a proof assistant's check, performed (`method`) or
    reported by its source (`reported_method`)."""
    return FORMAL_METHOD in {entry.get("method"), entry.get("reported_method")}


def result_date(record: Mapping[str, Any]) -> str:
    """The date a result is of: its source's `attribution.published` for a result by
    others, which may be a year alone, else the day this project `established` it."""
    attribution = record.get("attribution") or {}
    return str(attribution.get("published") or record.get("established") or "")


def _earlier(date_of: str, than: str) -> bool:
    """Whether one result's date is strictly before another's, at the precision both
    give: `1979` is before `2026-09-24`, and `2026` is not before `2026-09-24`."""
    shared = min(len(date_of), len(than))
    return date_of[:shared] < than[:shared]


def superseded_by_problems(
    record: dict,
    dated: Mapping[str, str],
    scopes: Mapping[str, set[int]],
    holding: frozenset[str] = frozenset(),
    *,
    asymptotic: frozenset[str] = frozenset(),
) -> list[str]:
    """What is wrong with a result's `superseded_by`, the later results it declares
    imply it in whole or in part.

    Finite-`n` bounds derive their supersession from the case records
    (`render_recent_results.superseding`) and never declare it. Non-bound kinds and
    asymptotic-scoped bounds (`scope: {asymptotic: true}`) declare `superseded_by` when
    a later result implies them. Each named result is in the register, is not this one,
    appears once, is dated no earlier than this one (`result_date`: when its source
    published it or this project established it, not when it was registered), and shares
    a case with it (or, for asymptotic results, is also asymptotic). A result a case
    bound still rests on is not superseded as a whole, whatever implies it, since the
    tables would hide the row a case's bound cites; it may be superseded in part.
    `dated` and `scopes` are every result's date and cases, and `holding` the results a
    case bound rests on now (`holding_results`).
    """
    rid = record["id"]
    declared = record.get("superseded_by") or []
    if not declared:
        return []
    record_asymptotic = is_asymptotic(record.get("scope") or {}) or rid in asymptotic
    if record.get("kind") in BOUND_KINDS and not record_asymptotic:
        return [
            (
                f"{rid}: declares superseded_by, but its kind is "
                f"{kind_label(record['kind'])}, whose supersession is derived from the "
                "case records and never declared"
            )
        ]
    problems: list[str] = []
    seen: set[str] = set()
    for item in declared:
        other = str(item["result"])
        if other == rid:
            problems.append(f"{rid}: superseded_by names the result itself")
            continue
        if other in seen:
            problems.append(f"{rid}: superseded_by names {other} twice")
            continue
        seen.add(other)
        if other not in dated:
            problems.append(f"{rid}: superseded_by names {other}, which is not registered")
            continue
        if _earlier(dated[other], dated[rid]):
            problems.append(
                f"{rid}: superseded_by names {other}, dated {dated[other]}, before this "
                f"result's {dated[rid]}"
            )
        if record_asymptotic:
            if other not in asymptotic:
                problems.append(
                    f"{rid}: superseded_by names {other}, which is not asymptotically scoped"
                )
        elif not scopes.get(rid, set()) & scopes.get(other, set()):
            problems.append(f"{rid}: superseded_by names {other}, which shares no case with it")
        if item.get("extent") == "whole" and rid in holding:
            problems.append(
                f"{rid}: superseded_by names {other} as superseding all of it, but a case "
                "bound still rests on it"
            )
    return problems


def superseded_by_cycles(results: Iterable[Mapping[str, Any]]) -> list[str]:
    """The declared supersessions that lead back to where they start. A result is
    superseded only by one dated no earlier than itself (`superseded_by_problems`), so
    two results of one day could each declare the other, and both rows would be hidden
    for a supersession neither has. Each cycle is named once, from its first result in
    the register, and a result that names itself is `superseded_by_problems`' to say."""
    later = {
        str(record["id"]): [str(item["result"]) for item in record.get("superseded_by") or []]
        for record in results
    }
    problems: list[str] = []
    found: set[frozenset[str]] = set()
    for start in later:
        paths: list[tuple[str, ...]] = [(start,)]
        while paths:
            path = paths.pop()
            for other in later.get(path[-1], []):
                if other == start and len(path) > 1 and frozenset(path) not in found:
                    found.add(frozenset(path))
                    problems.append(
                        f"{start}: superseded_by leads back to it, "
                        f"{' to '.join((*path, start))}"
                    )
                elif other not in path:
                    paths.append((*path, other))
    return problems


def holding_results() -> frozenset[str]:
    """Every result a case bound rests on now, lower or upper, verified or reported:
    `render_recent_results.held` over every case record. Raises `ValueError` where a
    case's own lower-bound evidence is carried by no registered result, or by more than
    one (`render_recent_results.project_result`)."""
    from devtools.render_recent_results import held, load_records  # noqa: PLC0415

    records = load_records()
    holders: set[str] = set()
    for n in records.cases:
        case = held(n, records)
        holders |= case.lower_holders | case.upper_holders
    return frozenset(holders)


def established_problems(record: dict, last_reviewed: str) -> list[str]:
    """What is wrong with the date a result carries, given whose result it is.

    A result of this project is dated by `established`, the day its certificate or proof
    first passed here, which cannot precede the project's start or follow the register's
    last review. A result by others is dated by its source in `attribution.published`,
    and a second date beside that one would be a second answer to one question.
    """
    established = record.get("established")
    if record.get("attribution"):
        problem = (
            "a result by others is dated by attribution.published and carries no established"
            if established is not None
            else None
        )
    elif established is None:
        problem = "a result of this project names the day it was established"
    else:
        problem = _established_date_problem(str(established), str(last_reviewed))
    return [f"{record['id']}: {problem}"] if problem else []


def _established_date_problem(established: str, last_reviewed: str) -> str | None:
    try:
        day = date.fromisoformat(established)
    except ValueError:
        return f"established {established} is not a date"
    if day < RECENT_SINCE:
        return (
            f"established {established} is before {RECENT_SINCE.isoformat()}, "
            "when this project's work began"
        )
    if day > date.fromisoformat(last_reviewed):
        return f"established {established} is after the register's last review, {last_reviewed}"
    return None


#: The confirmation rungs an unfinished confirmation may name: a confirmation reaches one
#: of them, never `C0`.
UNFINISHED_RUNGS = ("C1", "C2", "C3", "C4", "C5")


def _cpu_hours(value: object) -> float | None:
    """A price in CPU-hours as the schema types it, a positive number, or nothing."""
    if isinstance(value, bool) or not isinstance(value, int | float) or value <= 0:
        return None
    return float(value)


def unfinished_confirmations_problems(
    record: Mapping[str, Any], last_reviewed: str
) -> list[str]:
    """What is wrong with a result's `unfinished_confirmations`, the confirmations its
    record names and has not run (epistemics.md, Status).

    Each names what it is and the confirmation rung it would reach, which lies above the
    result's own: a confirmation that has landed raised the rung and is removed. It is
    listed once, its `link` is a bead, an issue, a branch or a repository file, and a
    price, where one is recorded, is a positive number of CPU-hours whose upper end is no
    lower than its estimate, dated no later than the register's last review. The check
    reads the register's own date and never the clock, as `activity_problems` does.
    """
    items = record.get("unfinished_confirmations")
    if not items:
        return []
    rid = record["id"]
    held = str(record.get("confirmation", "C0"))
    reviewed = _iso_date(last_reviewed)
    problems: list[str] = []
    seen: dict[str, int] = {}
    for number, item in enumerate(items, start=1):
        rung = str(item.get("rung"))
        name = f"{rid}: unfinished confirmation {number} ({rung})"
        what = " ".join(str(item.get("what") or "").split())
        if not what:
            problems.append(f"{name} says what it is in `what`")
        elif (first := seen.setdefault(what.casefold(), number)) != number:
            problems.append(f"{name} repeats unfinished confirmation {first}")
        if rung not in UNFINISHED_RUNGS:
            problems.append(f"{name} names no rung among {', '.join(UNFINISHED_RUNGS)}")
        elif _rank(rung) <= _rank(held):
            problems.append(
                f"{name} is not above the result's confirmation, {held}; a confirmation "
                "that has landed is removed"
            )
        if item.get("link") and (problem := link_problem(str(item["link"]))):
            problems.append(f"{name}: link {problem}: {item['link']}")
        problems.extend(_cost_problems(name, item.get("estimated_cost"), reviewed))
    return problems


def _cost_problems(
    name: str, cost: Mapping[str, Any] | None, reviewed: date | None
) -> list[str]:
    """What is wrong with one unfinished confirmation's `estimated_cost`, if it has one."""
    if cost is None:
        return []
    problems: list[str] = []
    central = _cpu_hours(cost.get("cpu_hours"))
    if central is None:
        problems.append(f"{name}: estimated_cost.cpu_hours is not a positive number")
    if "cpu_hours_high" in cost:
        high = _cpu_hours(cost.get("cpu_hours_high"))
        if high is None:
            problems.append(f"{name}: estimated_cost.cpu_hours_high is not a positive number")
        elif central is not None and high < central:
            problems.append(
                f"{name}: estimated_cost.cpu_hours_high, {cost['cpu_hours_high']}, is below "
                f"its estimate, {cost['cpu_hours']}"
            )
    if not str(cost.get("basis") or "").strip():
        problems.append(f"{name}: estimated_cost says how it was priced in `basis`")
    priced = _iso_date(cost.get("priced"))
    if priced is None:
        problems.append(f"{name}: estimated_cost.priced is not a calendar date")
    elif reviewed is not None and priced > reviewed:
        problems.append(
            f"{name}: estimated_cost.priced {priced.isoformat()} is after the register's "
            f"last_reviewed {reviewed.isoformat()}"
        )
    return problems


#: The `by` of a regularization this project made, of a result without `attribution`.
PROJECT_REGULARIZER = "project"
#: What a regularization's `changes` and `identity` count or measure, none below zero;
#: the counts are whole numbers.
REGULARIZATION_NUMBERS = {
    "changes": ("merged_rotation_groups_deg", "straightened", "re_angled"),
    "identity": ("moved", "max_move", "max_turn_deg"),
}
REGULARIZATION_COUNTS = frozenset({"straightened", "re_angled", "moved"})
#: The measurements an identity decided here rests on; `measured` needs one at least.
IDENTITY_MEASUREMENTS = ("one_to_one", "moved", "max_move", "max_turn_deg")
#: The fields of a regularization that name an earlier registered result, with what
#: each names: the result holding the packing (`of`, required), and the one whose
#: certificate first stated the item's exact side (`first_certified_in`, optional).
REGULARIZATION_EARLIER = {
    "of": "the packing it regularizes",
    "first_certified_in": "the certificate that first stated its side",
}


def _regularization_number_problems(name: str, item: Mapping[str, Any]) -> list[str]:
    """The counts and measurements of one regularization that are no number, negative, or
    a count that is no whole number."""
    problems: list[str] = []
    for block, fields in REGULARIZATION_NUMBERS.items():
        values = item.get(block) or {}
        for field in fields:
            if field not in values:
                continue
            value = values[field]
            whole = isinstance(value, int) and not isinstance(value, bool)
            number = whole or isinstance(value, float)
            if not number or value < 0 or (field in REGULARIZATION_COUNTS and not whole):
                kind = "a whole number" if field in REGULARIZATION_COUNTS else "a number"
                problems.append(f"{name}: {block}.{field} is not {kind} of at least 0: {value}")
    return problems


def regularizations_problems(
    record: Mapping[str, Any],
    dated: Mapping[str, str],
    scopes: Mapping[str, set[int]],
) -> list[str]:
    """What is wrong with a result's `regularizations`, the counts at which its certificate
    is a regularization of a packing another registered result holds (epistemics.md,
    Results by Others).

    Each count lies in this result's scope and is listed once. The result it names as
    `of`, and as `first_certified_in` where it names one, is registered, is not this one,
    holds that count in its scope and is dated no later than this one (`result_date`, as
    `superseded_by_problems` compares them): a packing is regularized after it is
    published, and a side is first certified before it is registered again. `by` is one
    of this result's
    `attribution.source_keys`, or `project` on a result of this project, which has none.
    The counts and measurements are numbers no lower than zero, `moved` is no more
    squares than the count holds, a `measured_in` names a repository file, and an
    identity decided here (`measured`) carries at least one measurement. `dated` and
    `scopes` are every result's date and cases.
    """
    items = record.get("regularizations")
    if not items:
        return []
    rid = str(record["id"])
    keys = set((record.get("attribution") or {}).get("source_keys") or [])
    own = scopes.get(rid, set())
    problems: list[str] = []
    seen: set[int] = set()
    for item in items:
        n = item.get("n")
        name = f"{rid}: regularization at n = {n}"
        if n in seen:
            problems.append(f"{name} is listed twice")
        seen.add(n)
        if n not in own:
            problems.append(f"{name} is outside this result's scope")
        for field, role in REGULARIZATION_EARLIER.items():
            if field != "of" and item.get(field) is None:
                continue
            other = str(item.get(field))
            if other == rid:
                problems.append(f"{name} names the result itself as {role}")
            elif other not in dated:
                problems.append(f"{name} names {other}, which is not registered")
            else:
                if n not in scopes.get(other, set()):
                    problems.append(f"{name} names {other}, whose scope does not hold n = {n}")
                if _earlier(dated[rid], dated[other]):
                    problems.append(
                        f"{name} names {other}, dated {dated[other]}, after this result's "
                        f"{dated[rid]}"
                    )
        by = str(item.get("by"))
        if keys and by not in keys:
            problems.append(
                f"{name} is by {by}, which is not among this result's attribution.source_keys"
            )
        elif not keys and by != PROJECT_REGULARIZER:
            problems.append(
                f"{name} is by {by}, but a result of this project is regularized by "
                f"`{PROJECT_REGULARIZER}`"
            )
        problems.extend(_regularization_number_problems(name, item))
        identity = item.get("identity") or {}
        moved = identity.get("moved")
        if isinstance(moved, int) and isinstance(n, int) and moved > n:
            problems.append(f"{name}: identity.moved, {moved}, is more squares than n = {n}")
        if identity.get("measured_in") and (
            problem := repository_file_problem(str(identity["measured_in"]))
        ):
            problems.append(
                f"{name}: identity.measured_in {problem}: {identity['measured_in']}"
            )
        if identity.get("basis") == "measured" and not any(
            field in identity for field in IDENTITY_MEASUREMENTS
        ):
            problems.append(
                f"{name}: an identity measured here carries at least one of "
                f"{', '.join(IDENTITY_MEASUREMENTS)}"
            )
    return problems


#: The owner's decision the `restatements` apply: option D, 17 November 2026.
RESTATEMENT_RULING = "think-b0w5"
#: The receipt a restatement rests on, `devtools.contraction_margin`'s.
CONTRACTION_FORMAT = "contraction-margin-v1"


def _receipt_object(value: object, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise TypeError(f"{field} must be a JSON object")
    return cast("dict[str, Any]", value)


def restatements_problems(
    record: Mapping[str, Any],
    dated: Mapping[str, str],
    scopes: Mapping[str, set[int]],
) -> list[str]:
    """What is wrong with a result's `restatements`, the counts at which the report it
    records restates a packing another registered result holds, under the owner's option
    D (think-b0w5): its side is not below the predecessor's shrunk to first contact.

    Each count lies in this result's scope, is listed once, and is no `regularizations`
    count: a restatement takes no regularization credit. The result it names as `of` is
    registered, is not this one, holds that count in its scope and is dated no later than
    this one, as a regularization's `of` is. The ruling is `RESTATEMENT_RULING`. The
    receipt `measured_in` is a repository file in `devtools.contraction_margin`'s format at
    this count, measured against a later certificate whose side lies within the margin
    (`against.within_margin`), and `gain_over_margin` is the share it records. A receipt
    measured through a construction states the base's count in `n` and this count in
    `against.n`, which is read as this count. The receipt measures `of`'s certificate
    (its label) against this result's: the rival is labelled with this id or read from a
    packet this result cites in its `artifacts` (review A7 of #1030). An identity measured
    here carries at least one measurement.
    """
    items = record.get("restatements")
    if not items:
        return []
    rid = str(record["id"])
    own = scopes.get(rid, set())
    regularized = {item.get("n") for item in record.get("regularizations") or ()}
    problems: list[str] = []
    seen: set[int] = set()
    for item in items:
        n = item.get("n")
        name = f"{rid}: restatement at n = {n}"
        if n in seen:
            problems.append(f"{name} is listed twice")
        seen.add(n)
        if n not in own:
            problems.append(f"{name} is outside this result's scope")
        if n in regularized:
            problems.append(f"{name} is also a regularization: a restatement takes no credit")
        other = str(item.get("of"))
        if other == rid:
            problems.append(f"{name} names the result itself as the packing it restates")
        elif other not in dated:
            problems.append(f"{name} names {other}, which is not registered")
        else:
            if n not in scopes.get(other, set()):
                problems.append(f"{name} names {other}, whose scope does not hold n = {n}")
            if _earlier(dated[rid], dated[other]):
                problems.append(
                    f"{name} names {other}, dated {dated[other]}, after this result's "
                    f"{dated[rid]}"
                )
        if item.get("ruling") != RESTATEMENT_RULING:
            problems.append(f"{name} names no ruling but {RESTATEMENT_RULING}")
        where = str(item.get("measured_in"))
        if problem := repository_file_problem(where):
            problems.append(f"{name}: measured_in {problem}: {where}")
        else:
            try:
                receipt = _receipt_object(
                    json.loads((REPO / where).read_text(encoding="utf-8")), "receipt"
                )
                against = _receipt_object(receipt.get("against", {}), "against")
                certificate = _receipt_object(receipt.get("certificate", {}), "certificate")
                rival = _receipt_object(against.get("certificate", {}), "against.certificate")
            except (OSError, TypeError, ValueError) as error:
                problems.append(f"{name}: measured_in is no JSON receipt: {error}")
            else:
                compared = str(against.get("compared", ""))
                through = compared.startswith("through the construction")
                at = against.get("n") if through else receipt.get("n")
                cited = {
                    str(path).split("/")[3]
                    for path in record.get("artifacts") or ()
                    if str(path).startswith("packing/resources/web/")
                    and len(str(path).split("/")) > 4
                }
                rival_packet = rival.get("packet")
                if rival_packet is not None and not isinstance(rival_packet, str):
                    problems.append(f"{name}: the receipt's rival packet must be a string")
                    rival_packet = None
                rival_path = str(rival.get("path", ""))
                if not rival_packet and rival_path.startswith("packing/resources/web/"):
                    rival_packet = rival_path.split("/")[3]
                if receipt.get("format") == CONTRACTION_FORMAT and at == n:
                    if certificate.get("label") != other:
                        problems.append(
                            f"{name}: its receipt measures {certificate.get('label')!r}, "
                            f"not {other}"
                        )
                    if rival.get("label") != rid and rival_packet not in cited:
                        problems.append(
                            f"{name}: its receipt's rival {rival.get('label')!r} is neither "
                            f"{rid} nor read from a packet {rid} cites"
                        )
                if receipt.get("format") != CONTRACTION_FORMAT or at != n:
                    problems.append(
                        f"{name}: measured_in is no {CONTRACTION_FORMAT} receipt at n = {n}"
                    )
                elif against.get("within_margin") is not True:
                    problems.append(
                        f"{name}: its receipt measures the certificate outside the "
                        "predecessor's margin, a new result under option D"
                    )
                elif against.get("gain_over_margin") != item.get("gain_over_margin"):
                    problems.append(
                        f"{name}: gain_over_margin {item.get('gain_over_margin')} is not "
                        f"the receipt's {against.get('gain_over_margin')}"
                    )
        identity = item.get("identity") or {}
        if identity.get("measured_in") and (
            problem := repository_file_problem(str(identity["measured_in"]))
        ):
            problems.append(
                f"{name}: identity.measured_in {problem}: {identity['measured_in']}"
            )
        if identity.get("basis") == "measured" and not any(
            field in identity for field in IDENTITY_MEASUREMENTS
        ):
            problems.append(
                f"{name}: an identity measured here carries at least one of "
                f"{', '.join(IDENTITY_MEASUREMENTS)}"
            )
    return problems


def regularized_drawings_problems(
    register: Mapping[str, Any], scopes: Mapping[str, set[int]], *, drift: bool = True
) -> list[str]:
    """What is wrong with the register's `regularized_drawings`, regularizations of
    registered packings as the atlas's regularized layer draws them.

    Each item is held as a result's `regularizations` item is, less what a result alone
    has: its count listed once, its `of` registered with the count in its scope, and
    `by` identifying the project or the original author. Measurements are nonnegative
    with `moved` no more than the count. A measured identity records a measurement
    and names a repository file in `measured_in`. The layer's runs carry no register
    date, so `of` is not held to a date, and each `view` is the layer's to hold
    (`regularize_axis_components --check-atlas`). The block as a whole must be what
    `devtools.regularized_drawings` generates from the layer's index (`drift`).
    """
    from devtools.regularize_axis_components import EVAND_AUTHOR_SOURCE_KEY  # noqa: PLC0415

    drawings = register.get("regularized_drawings") or {}
    problems: list[str] = []
    seen: set[int] = set()
    for item in drawings.get("items") or []:
        n = item.get("n")
        name = f"regularized drawing at n = {n}"
        if n in seen:
            problems.append(f"{name} is listed twice")
        seen.add(n)
        other = str(item.get("of"))
        if other not in scopes:
            problems.append(f"{name} names {other}, which is not registered")
        elif n not in scopes[other]:
            problems.append(f"{name} names {other}, whose scope does not hold n = {n}")
        author_view = (
            n == 304
            and item.get("by") == EVAND_AUTHOR_SOURCE_KEY
            and item.get("side") == "same"
            and "devtools.regularize_author_view" in str(item.get("method"))
        )
        if item.get("by") != PROJECT_REGULARIZER and not author_view:
            problems.append(f"{name} is by {item.get('by')}, not `{PROJECT_REGULARIZER}`")
        problems.extend(_regularization_number_problems(name, item))
        identity = item.get("identity") or {}
        moved = identity.get("moved")
        if isinstance(moved, int) and isinstance(n, int) and moved > n:
            problems.append(f"{name}: identity.moved, {moved}, is more squares than n = {n}")
        measured_in = identity.get("measured_in")
        if measured_in and (problem := repository_file_problem(str(measured_in))):
            problems.append(f"{name}: identity.measured_in {problem}: {measured_in}")
        if identity.get("basis") == "measured" and not any(
            field in identity for field in IDENTITY_MEASUREMENTS
        ):
            problems.append(
                f"{name}: an identity measured here carries at least one of "
                f"{', '.join(IDENTITY_MEASUREMENTS)}"
            )
    listed = {row.get("n") for row in drawings.get("unregistered") or []}
    problems.extend(
        f"regularized drawing at n = {n} is both an item and unregistered"
        for n in sorted(seen & listed)
    )
    if drift:
        from devtools import regularized_drawings  # noqa: PLC0415

        problems.extend(regularized_drawings.problems())
    return problems


UPPER_BOUND_FIELDS = ("reported_upper_bound", "verified_upper_bound")


def coverage_problems(
    results: list[dict],
    evidence_index: dict[str, dict],
    sources: dict[str, dict],
    cases: dict[int, set[str]],
    bound: str = "lower",
) -> list[str]:
    """Case bounds from recent sources that no register entry covers.

    The rule the register keeps (plan-2026-09-29-third-party-results-register): every
    result of this project, and every result by others published since the project
    began that the record acts on. A case's bound, reported or verified, is the record
    acting on it; the entry that covers it must cite the same evidence and name that `n`
    in its scope. `cases` holds one side's bound evidence, which `bound` names; the
    register checks both, since the upper bounds by others T-056, T-057 and T-065 were
    once registered by convention alone (think-506q).
    """
    covered: dict[str, set[int]] = {}
    for record in results:
        for ref in record["evidence"]:
            covered.setdefault(ref, set()).update(scope_values(record["scope"]))
    problems: list[str] = []
    for n, ids in sorted(cases.items()):
        for ref in sorted(ids):
            recent = recent_evidence(evidence_index.get(ref) or {}, sources)
            if recent and n not in covered.get(ref, set()):
                problems.append(
                    f"n-{n:03d}: its {bound} bound cites {ref}, and no registered result "
                    f"citing it covers n = {n}"
                )
    return problems


#: A review document's path, wherever a recorded read names one in its prose.
_REVIEW_PATH = re.compile(r"docs/project/reviews/[A-Za-z0-9._/-]+\.md")


#: The review kinds that read a result's mathematics. An oversight record reviews the
#: AI reviews and the trust boundary, not the argument (epistemics.md, Review Records).
MATHEMATICS_REVIEW_KINDS = frozenset({"adversarial", "confirming", "formalization"})


def accepting_review(review: Mapping[str, Any]) -> bool:
    """A register review that reads the mathematics and accepts it: a kind in
    `MATHEMATICS_REVIEW_KINDS` with a verdict of `accepted` or `defects-resolved`. A
    refuted or open-defect verdict reviews the result without letting it stand."""
    return (
        review.get("kind") in MATHEMATICS_REVIEW_KINDS
        and review.get("verdict") in ACCEPTING_VERDICTS
    )


def mapped_review_reads(entry: Mapping[str, Any], document_map: Mapping[str, Any]) -> set[str]:
    """The mapped review documents an evidence entry's own record of a read names: an
    `external_review` that read the argument and found no defect (`informally-verified`,
    with its date, reviewer and note), or a `proof.audit_record`, naming by its full
    path a review the document map holds as one, not superseded."""
    texts: list[str] = []
    read = entry.get("external_review") or {}
    if read.get("state") == "informally-verified" and _qualifying_read(read):
        texts.extend((str(read.get("reviewed_by") or ""), str(read.get("note") or "")))
    if audit := (entry.get("proof") or {}).get("audit_record"):
        texts.append(str(audit))
    found: set[str] = set()
    for path in (path for text in texts for path in _REVIEW_PATH.findall(text)):
        mapped = _document_map_entry(path, dict(document_map))
        if (
            mapped
            and mapped.get("role") == "review"
            and mapped.get("lifecycle") != "superseded"
        ):
            found.add(path)
    return found


def verified_lane_review_problems(
    results: Sequence[Mapping[str, Any]],
    evidence_index: Mapping[str, Mapping[str, Any]],
    sources: Mapping[str, Mapping[str, Any]],
    document_map: Mapping[str, Any],
    lanes: Mapping[str, Mapping[int, set[str]]],
) -> list[str]:
    """Verified case bounds resting on a result by others that no mapped review covers.

    The verified lane takes a result by others only after a complete replay here and a
    review of its mathematics (frontier/README.md; epistemics.md's *Integrated*). The
    replay half is `sqpack.assurance.verified_here`, which the case-lane check applies to
    every verified bound; nothing held the review half (think-mt6e, the import review of
    2026-10-01, W7), so a published proof by others nobody here read, or a replay with no
    review, could carry a verified bound. A value is reviewed when a register entry that
    cites one of its others' evidence entries and covers the count lists a review of its
    mathematics that accepts it (`accepting_review`; held mapped by `review_problems`),
    or when one of those entries records a read that found no defect naming a mapped
    review document (`mapped_review_reads`). A verdict is read, not judged: whether the
    review read the mathematics stays the pull-request reviewer's question. `lanes` maps
    a lane's name to its verified field's evidence by count; the rule is the register's
    for results by others, a source dated from 22 August 2026 (`recent_evidence`).
    """
    holders: dict[str, list[Mapping[str, Any]]] = {}
    for record in results:
        for ref in record["evidence"]:
            holders.setdefault(ref, []).append(record)
    problems: list[str] = []
    for lane, cases in lanes.items():
        for n, ids in sorted(cases.items()):
            others = sorted(
                ref
                for ref in ids
                if (entry := evidence_index.get(ref)) is not None
                and entry.get("novelty") == ATTRIBUTED_NOVELTY
                and recent_evidence(entry, sources)
            )
            if not others:
                continue
            reviewed = any(
                mapped_review_reads(evidence_index[ref], document_map)
                or any(
                    n in scope_values(record["scope"])
                    and any(accepting_review(review) for review in record.get("reviews") or ())
                    for record in holders.get(ref, ())
                )
                for ref in others
            )
            if not reviewed:
                problems.append(
                    f"n-{n:03d}: its verified {lane} bound rests on {', '.join(others)}, a "
                    "result by others, and no register entry covering it lists a review nor "
                    "does the evidence record a read in a mapped review document"
                )
    return problems


def scope_problems(record: Mapping[str, Any], cited: Sequence[Mapping[str, Any]]) -> list[str]:
    """The counts of a result's `scope` that none of its cited evidence covers.

    Stage 3's record rule: the entry's scope is covered by the scopes of the evidence it
    cites. T-045 once claimed s(32) >= 119/20 and cited one entry whose scope was 27, 28
    and 31 (the import review of 2026-10-01, W7; think-506q).
    """
    if is_asymptotic(record["scope"]):
        if any(is_asymptotic(entry.get("scope") or {}) for entry in cited):
            return []
        return [
            f"{record['id']}: asymptotic scope is not covered by any cited asymptotic evidence"
        ]
    held: set[int] = set()
    for entry in cited:
        held |= scope_values(entry["scope"])
    missing = sorted(scope_values(record["scope"]) - held)
    if not missing:
        return []
    shown = ", ".join(map(str, missing[:12])) + (", ..." if len(missing) > 12 else "")
    return [f"{record['id']}: scope holds n = {shown}, which no evidence it cites covers"]


def _iso_date(value: object) -> date | None:
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        return None


def significance_by_problems(record: Mapping[str, Any]) -> list[str]:
    """A `significance.by` of one word, which says nothing of who scored the result.

    YAML reads `` #`` after a space as the start of a comment, so an unquoted
    `by: issue #227 intake ...` records `issue`: the scorer and the issue were lost from
    T-056, T-057 and T-061 until they were rescored (the import review of 2026-10-01,
    W9). A path alone is one word too, and it names a document rather than who scored
    the result or in which role (think-nr59).
    """
    by = str((record.get("significance") or {}).get("by") or "")
    if len(by.split()) >= 2:
        return []
    return [
        (
            f"{record['id']}: significance.by is one word, {by!r}: name who scored the "
            "result, and quote a value that holds ' #', which YAML would read as a comment"
        )
    ]


def registered_problems(record: dict, last_reviewed: str) -> list[str]:
    """What is wrong with a result's `registered` date.

    A registration is a real calendar date no later than the register's own
    `last_reviewed`, since a result cannot enter a record reviewed before it existed.
    """
    rid = record["id"]
    registered = record.get("registered")
    if registered is None:
        return [f"{rid}: registered is required"]
    if (when := _iso_date(registered)) is None:
        return [f"{rid}: registered is not a calendar date: {registered}"]
    if (reviewed := _iso_date(last_reviewed)) is not None and when > reviewed:
        return [
            (
                f"{rid}: registered {when.isoformat()} is after the register's "
                f"last_reviewed {reviewed.isoformat()}"
            )
        ]
    return []


def derive_verification(
    entries: list[dict],
    reviews: list[dict] | None = None,
    *,
    record: Mapping[str, Any] | None = None,
) -> str:
    """The verification rung the cited evidence, of any origin, and the retained
    reviews support (epistemics.md, Verification)."""
    entries = [entry for entry in entries if not sampled(entry)]
    return _supported_rung(entries, reviews, confirming=False, record=record)


def verification_level(
    entry: Mapping[str, object],
    reviews: list[dict] | None = None,
    *,
    named: Iterable[str] | None = None,
) -> int:
    """One evidence entry's own verification rank, before its premises: the atom
    `derive_verification` takes along a conditional chain (`claim_support_level`)."""
    return _rank(_derive_verification([dict(entry)], reviews, named=named))


def _derive_verification(
    entries: list[dict],
    reviews: list[dict] | None = None,
    *,
    named: Iterable[str] | None = None,
) -> str:
    """The rung supported by one complete claim pool. A formalization review counts when
    it names one of `named`, by default the pool's own formal entries."""
    reviews = list(reviews or [])
    formal = [str(entry.get("id")) for entry in entries if _formal(entry)]
    if (
        formal
        and formalization_reviews(reviews, of=formal if named is None else named)
        >= FORMALIZATION_REVIEWS["V"]
    ):
        return "V5"
    machine = any(_machine_proof_shaped(entry) for entry in entries)
    if machine and adversarially_reviewed(reviews) and overseen(reviews):
        return "V4"
    if machine:
        return "V3"
    if any(entry.get("method") in PROOF_METHODS and entry.get("proof") for entry in entries):
        return "V3"
    if any(
        str(entry.get("method", "")).startswith("numerical") and entry.get("precision")
        for entry in entries
    ):
        return "V1"
    return "V0"


def rung_label_problems(
    results: Sequence[Mapping[str, Any]],
    standings: Mapping[str, Standing],
    cases: Iterable[Path] | None = None,
) -> list[str]:
    """Rung labels the register's prose and the case records assert that no result they
    are about holds: the prose copy of a derived rung, gone stale (`devtools.rung_prose`).
    """
    problems = [
        f"{record['id']}: {field} {problem}"
        for record in results
        for field in REGISTER_FIELDS
        for problem in label_problems(record.get(field) or "", standings, own=record["id"])
    ]
    # A significance rationale is a dated judgment of the claim, and it may say what a
    # rung would need; it may not say what rung the result stands at, which goes stale as
    # the rungs move. T-064's said "V0/C1 says how far it stands" for two days after the
    # result reached V3/C3 (lane R9, 2026-10-06).
    problems.extend(
        f"{record['id']}: significance.rationale {problem}"
        for record in results
        for problem in label_problems(
            str((record.get("significance") or {}).get("rationale") or ""),
            standings,
            own=record["id"],
        )
    )
    by_n: dict[int, set[str]] = {}
    for record in results:
        for n in scope_values(record["scope"]):
            by_n.setdefault(n, set()).add(record["id"])
    for path in sorted_case_paths(FRONTIER.glob("n-*.md")) if cases is None else cases:
        scoped = by_n.get(case_number_from_path(path), set())
        problems.extend(
            f"{path.name}: {problem}"
            for problem in label_problems(
                path.read_text(encoding="utf-8"), standings, fallback=scoped
            )
        )
    return problems


def verification_relation(declared: str, derived: str) -> str:
    if declared == "V2" and _rank(derived) <= 1:
        return "supported"
    if _rank(declared) > _rank(derived):
        return "inflated"
    if _rank(declared) < _rank(derived):
        return "understated"
    return "supported"


def _document_link(relative: str) -> str:
    """Format one Markdown link using the target document's own H1 title."""
    path = REPO / relative
    match = re.search(r"^#\s+(.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
    heading = match.group(1) if match else path.name
    heading = re.sub(r"(?<=\w)'(?=\w)", "\u2019", heading)
    return f"[{heading}]({relative})"


def record_links(document_map: Mapping[str, Any]) -> tuple[str, ...]:
    """Links to dated records in the document map, each written with the record's own title.

    A document of `record` authority, such as a review stored as its reviewer wrote it,
    keeps the result ids it was written with and is never edited to follow a renumbering.
    When a provisional id is renumbered at a merge, as T-118 became T-101 on 6 October
    2026, the record's title still names the old id, so quoted links to dated records are
    left out of the reader-tier mention check; the renumbered entry's notes say which id
    the record means.
    """
    return tuple(
        _document_link(path)
        for path, entry in resolved_documents(document_map, REPO).items()
        if path.endswith(".md") and entry.get("authority") == "record"
    )


def reader_tier_text(path: Path, links: Iterable[str]) -> str:
    """A reader-tier file's text, less `record_links`; every other mention is checked."""
    text = path.read_text(encoding="utf-8")
    for link in links:
        text = text.replace(link, "")
    return text


def main(argv: Sequence[str] = ()) -> int:
    parser = argparse.ArgumentParser(description="Validate the results register's rungs.")
    parser.add_argument(
        "--certificates",
        action="store_true",
        help="also resolve every machine-shaped evidence entry's certificate path",
    )
    args = parser.parse_args(list(argv))
    problems: list[str] = []
    register = safe_load(RESULTS.read_text(encoding="utf-8"))
    document_map = safe_load(DOCUMENT_MAP.read_text(encoding="utf-8"))
    evidence_index = {
        entry["id"]: entry
        for entry in safe_load(EVIDENCE.read_text(encoding="utf-8"))["evidence"]
    }
    if args.certificates:
        problems.extend(certificate_path_problems(evidence_index.values()))
    results = register["results"]
    known_ids = campaign_ids()
    sources = {
        source["key"]: source
        for source in safe_load(BIBLIOGRAPHY.read_text(encoding="utf-8"))["sources"]
    }

    expected_ids = [f"T-{index:03d}" for index in range(1, len(results) + 1)]
    actual_ids = [record["id"] for record in results]
    if actual_ids != expected_ids:
        problems.append(f"register ids are not contiguous T-001..: {actual_ids}")
    scopes = {record["id"]: scope_values(record["scope"]) for record in results}
    asymptotic = frozenset(record["id"] for record in results if is_asymptotic(record["scope"]))
    evidence_of = {record["id"]: record["evidence"] for record in results}
    by_id = {record["id"]: record for record in results}
    dated = {record["id"]: result_date(record) for record in results}
    try:
        holding = holding_results()
    except ValueError as error:
        # A case bound that no registered result carries, or that several do, is named
        # here and the checks go on, the whole-supersession check without holders, so
        # every other problem in the register is still reported.
        holding = frozenset()
        problems.append(f"which results hold a case bound could not be read: {error}")
    problems.extend(superseded_by_cycles(results))

    standings: dict[str, Standing] = {}
    artifact_problems = repository_file_problems(
        path
        for record in results
        for field in ("artifacts", "controls")
        for path in record.get(field) or []
    )
    for record in results:
        rid = record["id"]
        scope = record["scope"]
        if "n_min" in scope and scope["n_min"] > scope["n_max"]:
            problems.append(
                f"{rid}: scope range is reversed: {scope['n_min']} > {scope['n_max']}"
            )
        cited: list[dict] = []
        for ref in record["evidence"]:
            entry = evidence_index.get(ref)
            if entry is None:
                problems.append(f"{rid}: cites unknown evidence {ref}")
                continue
            cited.append(entry)

        for field in ("artifacts", "controls"):
            problems.extend(
                f"{rid}: {field} path {problem}: {path}"
                for path in record.get(field) or []
                if (problem := artifact_problems[path])
            )

        problems.extend(scope_problems(record, cited))
        problems.extend(attribution_problems(record, sources))
        problems.extend(builds_on_problems(record, sources, cited))
        problems.extend(corrects_problems(record, sources, by_id))
        problems.extend(registered_problems(record, str(register["last_reviewed"])))
        problems.extend(significance_by_problems(record))
        problems.extend(headline_problems(record))
        problems.extend(kind_problems(record, cited, scopes, evidence_of, by_id))
        problems.extend(
            superseded_by_problems(record, dated, scopes, holding, asymptotic=asymptotic)
        )
        problems.extend(established_problems(record, register["last_reviewed"]))
        problems.extend(activity_problems(record, str(register["last_reviewed"])))
        problems.extend(
            unfinished_confirmations_problems(record, str(register["last_reviewed"]))
        )
        problems.extend(regularizations_problems(record, dated, scopes))
        problems.extend(restatements_problems(record, dated, scopes))
        problems.extend(confirmation_prose_problems(record))

        for kind, value in (record.get("produced_by") or {}).items():
            if value not in known_ids.get(kind, set()):
                problems.append(
                    f"{rid}: produced_by.{kind} names {value}, which is not a recorded "
                    f"{PRODUCED_BY_NOUNS.get(kind, kind)}"
                )

        declared_c = record["confirmation"]
        declared_v = record["verification"]
        review_faults = review_problems(record, document_map, evidence_index)
        problems.extend(review_faults)
        # A review with a structural fault earns nothing until it is fixed.
        reviews = [] if review_faults else list(record.get("reviews") or [])
        derived_c = derive_confirmation(
            cited,
            reviews,
            open_review=bool(record.get("open_review")) and not review_faults,
            record=record,
        )
        has_composition = bool(record.get("composition"))
        # A replay, rebuild or review record is also verification evidence, so C never
        # exceeds V from C2 up; a read (C1) of a recorded claim is the one exception,
        # reading being no kind of verification (epistemics.md, Scope and Composition).
        if _rank(declared_c) >= 2 and _rank(declared_c) > _rank(declared_v):
            problems.append(
                f"{rid}: confirmation {declared_c} exceeds verification {declared_v}; "
                "a confirmation is also verification evidence"
            )
        if _rank(declared_c) > _rank(derived_c):
            problems.append(
                f"{rid}: declares {declared_c} but the cited atoms support only {derived_c}"
            )
        elif _rank(declared_c) < _rank(derived_c) and not has_composition:
            problems.append(
                f"{rid}: understates {derived_c} as {declared_c} with no "
                "composition note claiming the minimum over parts"
            )

        if declared_v in DECLARED_ONLY_V and not record.get("notes"):
            problems.append(
                f"{rid}: {declared_v} is declared-only and needs a notes field saying why"
            )
        derived_v = derive_verification(cited, reviews, record=record)
        relation = verification_relation(declared_v, derived_v)
        if relation == "inflated":
            problems.append(
                f"{rid}: declares {declared_v} but the cited atoms support only {derived_v}"
            )
        elif relation == "understated" and not has_composition:
            problems.append(
                f"{rid}: understates {derived_v} as {declared_v} with no "
                "composition note claiming the minimum over parts"
            )

        if _rank(declared_c) >= 3 and not record.get("controls"):
            problems.append(f"{rid}: a {declared_c} rung names at least one control file")
        standings[rid] = Standing(declared_v, declared_c, derived_v, derived_c)

    packings = case_packings()
    problems.extend(
        coverage_problems(
            results, evidence_index, sources, case_bound_evidence(packings=packings)
        )
    )
    problems.extend(
        coverage_problems(
            results,
            evidence_index,
            sources,
            case_bound_evidence(fields=UPPER_BOUND_FIELDS, packings=packings),
            bound="upper",
        )
    )
    problems.extend(regularized_drawings_problems(register, scopes))
    problems.extend(
        verified_lane_review_problems(
            results,
            evidence_index,
            sources,
            document_map,
            {
                "lower": case_bound_evidence(
                    fields=("verified_lower_bound",), packings=packings
                ),
                "upper": case_bound_evidence(
                    fields=("verified_upper_bound",), packings=packings
                ),
            },
        )
    )
    problems.extend(rung_label_problems(results, standings))

    known = set(actual_ids)
    links = record_links(document_map)
    for path in READER_TIER:
        text = reader_tier_text(path, links)
        problems.extend(
            f"{path.name}: mentions unknown result {mention}"
            for mention in sorted(set(re.findall(r"\bT-\d{3}\b", text)))
            if mention not in known
        )

    if problems:
        print(f"{len(problems)} results-register problems:")
        for line in problems:
            print(f"  {line}")
        return 1

    held = [status(record, evidence_index) for record in results]
    print(
        f"{len(results)} registered results: every declared rung passes its "
        "structural checks, every path, source and produced_by id resolves, every "
        "headline and date holds, every kind agrees with its claim and evidence, every "
        "declared supersession names a result no earlier on a shared case, never "
        "supersedes all of a result a case bound rests on and never leads back, every "
        "unfinished confirmation lies above its result's rung, every regularization names "
        "a registered packing no later on the count it regularizes, by a source of its "
        "own, every scope is covered by its evidence, every recent case bound is covered, "
        "every verified bound on a recent result by others has a mapped review, "
        "every reader-tier mention exists"
        + (", every machine-shaped certificate resolves" if args.certificates else "")
        + "; by status, "
        + ", ".join(f"{held.count(name)} {name}" for name in STATUSES)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
