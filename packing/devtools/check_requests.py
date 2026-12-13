"""Join the result reports received as GitHub issues to the register, and say what each is owed.

An author who reports a result on an issue is owed three things by the result import
process (`campaign/result-import.md`, stage 7): a reply when the result is imported, one
when it is confirmed or a defect is found, a follow-up whenever the record moves past what
a reply said, and a final comment and close once nothing they asked for is queued. The
register says how far each result is validated. Nothing said which issue asked for which
entry, or what each author had been told, so replies went unposted (issue 170 was never
answered) and stated ids went stale (issue 247 still reads T-058 for T-061).

`campaign/result-requests.yaml` is that join: one entry per issue, the register and
evidence ids each reported result maps to, the beads that track it, and every reply
posted with the state it reported. This tool derives the rest from the record and the
register together and stores none of it:

- each result's state: `confirmed` (every mapped entry at `V3` and `C3` or above),
  `refuted`, `defect recorded`, `open` while validation runs, or `queued` for import;
- **reply due**, entry by entry and field by field, when the derived state has moved past
  the last reply that stated that rung, status or position of the entry, or past the last
  reply that named it, or no reply has named it: a new id, a moved rung, a renumbered id,
  a defect, an adoption or a supersession, or a statement the record marks out of date;
  and when a comment was read into the record after the last reply (#540);
- **closeable**, once the issue is answered: triage is done, nothing is queued for
  import, every result is confirmed or refuted (a reported defect: recorded) or names
  the beads that own what remains of its validation (`validation`), nothing the author
  asked for is queued, no question put to the author awaits an answer that could falsify
  what the record asserts and that no measurement here can settle (`awaiting_author`:
  credit, lineage, or which file), the issue is not held for the owner (`held`), and it
  carries no `blocked` entry, of any type, nor a `close_when` that waits on an owner
  decision no `blocked` records (think-u4bm). A review track (`review_track`), which the
  project opened to track a pending review and which has no author to answer, closes
  only when its result is confirmed or refuted.

A closeable issue still open is owed its final comment and its close, at stage 7 after
the verified deploy. The final comment is the answer: drafted with ``--draft`` from
`main`, it states each id at its rungs, what remains and the beads that own it, and that
closing confirms nothing still open. The owner's direction of 26 October 2026 is why a
result below `V3/C3` no longer holds its issue open: "making sure that all closable
things are closed ... so we don't have a backlog of so many open issues where it's partly
imported or already imported, but the issue is left open". A follow-up still goes on the
closed issue whenever an id, rung, status or position it stated moves
(epistemics.md, Import, Integration, and Reply: an answer is kept true).

The owner's instruction of 23 October 2026 made the close the standard
step, after twelve closeable issues were found open: nothing ran the close, and lanes held
issues open for questions to the author that the record did not track and whose answers
would change nothing in it. A question is recorded under `awaiting_author`, and holds
its issue open, only when the record asserts something its answer could falsify (credit,
lineage, or which file) and no measurement here can settle it; any other question goes
in the closing comment. An issue reserved for the owner carries `held`, on the owner's
recorded instruction or on a reservation for the owner that beads record, pending the
owner's confirmation: no pass posts on it or closes it, so it is never closeable and
``--draft`` refuses it. Review A1 of #747 added the hold, when the reservation of #557,
#565, #570 and #574 lived only in beads and the closing step listed #570 for closing.

An ask (`asks`) records only what the issue's author asked of the project, with its
`source`; the project's own validation of a result is that result's `validation`, so a
queued ask under a bead a result names there is refused. An issue someone other than the
pass must unblock carries `blocked`, its type the GitHub label `blocked:<type>`
(development.md, Issue and Pull-Request Labels), which ``--github`` holds the live labels
to; while it stands the issue is not closeable. `close_when` is descriptive: the rule
above decides when an issue closes. The one thing it is read for is a clause waiting on
the owner's decision or answer (`owner_decision_named`): with no `blocked` to say whether
that decision stands, the issue does not read closeable until the record says which.
#846 read closeable on 31 October 2026 while blocked on the owner's answer, and a lane
kept it open by hand.

Modes, from ``packing/`` with the project interpreter::

    .venv/bin/python3 -m devtools.check_requests            # the gate: ids and schema
    .venv/bin/python3 -m devtools.check_requests --report   # a table per issue
    .venv/bin/python3 -m devtools.check_requests --backlog  # entries below V3 or C3
    .venv/bin/python3 -m devtools.check_requests --pending  # pending reviews and their issues
    .venv/bin/python3 -m devtools.check_requests --draft 282
    .venv/bin/python3 -m devtools.check_requests --github   # live issues, read-only

The default mode reads two files and the register and touches no clock, network or
history, so its verdict is a function of the tree. Only the ids, the schema and a value
an unquoted `` #`` cuts short (`comment_cut_scalars`) can fail it: a reply that is due is
owed after the merge, not a broken record. ``--draft`` refuses an issue held for the
owner, and refuses unless ``HEAD`` is on ``origin/main``, because a `T-NNN` is provisional until
it merges and a reply links only to `main`. ``--github`` reads the live issues through
``gh api`` and writes nothing anywhere. A position is derived from the case records, so
only ``--report``, ``--draft`` and ``--pending`` read them and compare it; the gate's
one-line summary does not.
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import subprocess
import sys
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import yaml
from jsonschema_rs import Draft202012Validator
from yaml.nodes import MappingNode, ScalarNode, SequenceNode

from devtools import result_status, verifier_registry
from sqpack.assurance import (
    HERE_ORIGINS,
    claim_support_level,
    confirming_execution,
    external_formal_build_problems,
    undischarged,
)
from sqpack.yamlio import FastSafeLoader, load_yaml, safe_load

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent
RECORD = ROOT / "campaign" / "result-requests.yaml"
SCHEMA = ROOT / "campaign" / "schemas" / "result-requests.schema.yaml"
RESULTS = ROOT / "frontier" / "results.yaml"
EVIDENCE = ROOT / "frontier" / "evidence.yaml"
#: The verifier programs evidence entries name in `verifiers`, when that file exists.
VERIFIERS = ROOT / "frontier" / "verifiers.yaml"
#: The repository-relative paths the draft and the on-main column read at `origin/main`.
RESULTS_PATH = "packing/frontier/RESULTS.md"
STATUS_PATH = "packing/frontier/STATUS.md"

#: The footer every reply an agent drafts ends with, and the one that marks a comment by
#: someone other than the owner as this project's reply.
FOOTER = "---\n_Generated by [Claude Code](https://claude.ai/code)_"
FOOTER_LINE = FOOTER.rsplit("\n", 1)[-1]

#: The issue kind this record holds a result report as, and the GitHub label on an issue
#: that reports a new item for intake: a result, a counterexample or a method
#: (`campaign/result-import.md`, stage 0). The record marks such an issue by its kind, or
#: by `intake: true` on an entry of another kind, and `--github` lists each one whose live
#: labels lack the label. The owner asked for the label on 12 October 2026, when no issue
#: carried it.
RESULT_REPORT = "result-report"
INTAKE_LABEL = "intake"

#: The rung from which a result counts as confirmed for the purpose of answering its
#: author: checkable and machine-replayed (`V3`, `C3`). Below it the result is still being
#: validated, whatever its status word says.
CONFIRMED_RANK = 3
THIRD_PARTY = "independently-external"
#: How an evidence entry whose premise is not confirmed here begins its `why`.
IMPLICATION = "an implication"
OPTIMALITY = "optimality"
UPPER_BOUND = "upper-bound"

CONFIRMED = "confirmed"
REFUTED = "refuted"
DEFECT = "defect recorded"
OPEN = "open"
QUEUED = "queued"
NOT_REGISTERED = "not registered"
#: A register entry whose report restates, at every count of its scope, a packing the
#: register already holds, under the owner's option D (think-b0w5): settled, since no rung
#: is owed on a restatement (`check_standing.restated`).
RESTATED = "restated"
#: The state of a question to the author (`awaiting_author`) whose answer has not come.
AWAITING = "awaiting"
#: What an awaited answer would change in the record, as a reply to the author says it.
CHANGES = {
    "credit": "the credit the record gives",
    "lineage": "the lineage the record states",
    "file": "which file or commit the record names",
}

#: A register entry's position on the frontier, as a reply's `reported` item states it
#: (#540): whether a case bound rests on it now, whether it is better than its case
#: records and not yet taken in, a second certificate of a value they hold, or
#: superseded, wholly or in part. `frontier_positions` derives it from the case records
#: through `render_recent_results`, whose standings these name in a reply's words.
CURRENT = "current"
PENDING_ADOPTION = "pending adoption"
SECOND_CERTIFICATE = "second certificate"
SUPERSEDED = "superseded"
SUPERSEDED_IN_PART = "superseded in part"
#: Each position in the words a draft gives an author.
POSITION_WORDS = {
    CURRENT: "current: a bound of its case records, verified or reported, rests on it now",
    PENDING_ADOPTION: (
        "pending adoption: better than its case records hold, and not yet taken into them"
    ),
    SECOND_CERTIFICATE: "a second certificate of a value its case records already hold",
    SUPERSEDED: "superseded by a later result",
    SUPERSEDED_IN_PART: "superseded in part by a later result",
}

#: What blocks an open issue that someone other than the pass must unblock, as its
#: `blocked` entry types it; each is the GitHub label `blocked:<type>` (development.md,
#: Issue and Pull-Request Labels). The owner asked for the taxonomy on 26 October 2026:
#: "If issues are definitely clearly blocked on me ... add a tag or something to indicate
#: the nature of the block".
BLOCK_TYPES = (
    "owner-decision",
    "owner-reply",
    "standing-hold",
    "author",
    "dependency",
    "compute",
)
BLOCKED_LABEL = "blocked:"
#: The block types an issue held for the owner carries: only the owner's word lifts both.
HELD_BLOCKS = frozenset({"owner-decision", "owner-reply"})
#: A clause of `close_when` that waits on the owner's decision or answer, in the forms the
#: record's entries use (`owner_decision_named`).
OWNER_DECISION = re.compile(
    r"[^.;,]*\b(?:the owner has (?:answered|decided|ruled|budgeted|declined)"
    r"|an owner decision|the owner's (?:call|decision|ruling|answer)"
    r"|the owner (?:decides|answers|rules|declines)"
    r"|(?:dispositioned|settled|decided) by the owner)\b[^.;,]*",
    re.IGNORECASE,
)

BEAD = re.compile(r"\bthink-[a-z0-9]{4}\b")
_ID_ON_MAIN = re.compile(r"\bid: (T-\d{3}|E-[A-Za-z0-9.-]+)")
_REPLY_URL = re.compile(
    r"^https://github\.com/([\w.-]+/[\w.-]+)/issues/(\d+)#issuecomment-\d+$"
)
#: Bead references in register prose, removed from what an author is told: a bead id is
#: this project's bookkeeping and means nothing on an issue.
_BEAD_PARENTHESIS = re.compile(r"\s*\((?:think-[a-z0-9]{4}(?:,\s*)?)+\)")
_BEAD_LEAD = re.compile(r"^think-[a-z0-9]{4}(?:\s+under\s+think-[a-z0-9]{4})?:\s*")

Mapped = Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class Register:
    """The register's results and evidence, each by id."""

    results: dict[str, Mapped]
    evidence: dict[str, Mapped]
    verifiers: dict[str, str] = field(default_factory=dict)
    #: Each register entry's position, where it has one (`frontier_positions`); empty
    #: unless loaded, and then no position is compared or stated.
    positions: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Entry:
    """One register or evidence entry as an author's result stands on it now."""

    id: str
    rungs: str
    state: str
    status: str
    why: str
    how: str
    position: str = ""


@dataclass(frozen=True, slots=True)
class ResultState:
    """One reported result, joined to the entries it maps to."""

    key: str
    claim: str
    entries: tuple[Entry, ...]
    state: str
    settled: bool
    reason: str
    #: The beads its `validation` names: they own what remains of its validation.
    validation: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class IssueState:
    """What an issue is owed, derived from the record and the register."""

    number: int
    results: tuple[ResultState, ...]
    replies_due: tuple[str, ...]
    closeable: bool
    blockers: tuple[str, ...]


def load_register(
    results: Path = RESULTS,
    evidence: Path = EVIDENCE,
    verifiers: Path | None = None,
    *,
    positions: bool = False,
) -> Register:
    """The register, and with `positions` each entry's position, which reads every case
    record and takes seconds, so only the modes that judge replies in full ask for it."""
    register = safe_load(results.read_text(encoding="utf-8"))
    entries = safe_load(evidence.read_text(encoding="utf-8"))
    return Register(
        results={str(item["id"]): item for item in register["results"]},
        evidence={str(item["id"]): item for item in entries["evidence"]},
        verifiers=load_verifiers(VERIFIERS if verifiers is None else verifiers),
        positions=frontier_positions() if positions else {},
    )


def frontier_positions() -> dict[str, str]:
    """Each register entry's position on the frontier, where it has one.

    `render_recent_results` derives the standing from the case records, and marks a
    bound superseded where they hold one at least as good, or a result of another kind
    where its entry declares what implies it (`superseded_by`). A method's limit or an
    audit, whose evidence claims no bound and which nothing declares, has no position.
    """
    # The case records are read only here; `render_recent_results` reads this module's
    # neighbours, so it is imported where it is used.
    from devtools import render_recent_results as recent  # noqa: PLC0415

    records = recent.load_records()
    found: dict[str, str] = {}
    for ident, record in records.results.items():
        standing = recent.standing(record, records)
        marks = {mark.mark for mark in recent.supersessions(record, standing, records)}
        if recent.SUPERSEDED in marks:
            found[ident] = SUPERSEDED
        elif recent.SUPERSEDED_IN_PART in marks:
            found[ident] = SUPERSEDED_IN_PART
        elif standing in {recent.HOLDS, recent.HOLDS_REPORTED}:
            found[ident] = CURRENT
        elif standing == recent.PENDING_ADOPTION:
            found[ident] = PENDING_ADOPTION
        elif standing in {recent.SECOND_CERTIFICATE, recent.SECOND_CERTIFICATE_REPORTED}:
            found[ident] = SECOND_CERTIFICATE
    return found


def comment_cut_scalars(text: str) -> list[str]:
    """The plain scalars of a YAML text that an unquoted `` #`` on their line cuts short.

    YAML reads ``#`` after a space as the start of a comment, so ``summary: as #684 says``
    records ``as``, silently. Five such values in this record lost their text before PR #720
    quoted them; each found here must be quoted with its full text (think-mh6b holds the
    same defect in other registers).
    """
    lines = text.splitlines()
    found: list[tuple[int, str]] = []
    stack = [yaml.compose(text, Loader=FastSafeLoader)]
    while stack:
        node = stack.pop()
        if isinstance(node, MappingNode):
            stack.extend(part for pair in node.value for part in pair)
        elif isinstance(node, SequenceNode):
            stack.extend(node.value)
        elif isinstance(node, ScalarNode) and not node.style:
            end = node.end_mark
            rest = lines[end.line][end.column :] if end.line < len(lines) else ""
            if re.match(r"\s+#", rest):
                found.append(
                    (end.line + 1, f"{node.value!r} is cut short by {rest.strip()[:40]!r}")
                )
    return [f"line {line}: {what}; quote the whole value" for line, what in sorted(found)]


def load_record(path: Path = RECORD) -> dict[str, Any]:
    return load_yaml(path.read_text(encoding="utf-8"))


def schema_errors(record: Mapped, schema: Path = SCHEMA) -> list[str]:
    """The record against its declared schema, as `validate_schemas` reports it."""
    meta = record.get("softschema") or {}
    problems = [
        f"softschema.{key} missing"
        for key in ("contract", "schema", "status")
        if not meta.get(key)
    ]
    if meta.get("status") not in (None, "enforced"):
        problems.append(f"softschema.status is {meta['status']!r}, expected 'enforced'")
    validator = Draft202012Validator(safe_load(schema.read_text(encoding="utf-8")))
    payload = {key: value for key, value in record.items() if key != "softschema"}
    for error in sorted(validator.iter_errors(payload), key=lambda e: list(e.instance_path)):
        where = "/".join(str(part) for part in error.instance_path) or "<root>"
        problems.append(f"{where}: {error.message}")
    return problems


def _rank(rung: object) -> int:
    return int(str(rung)[1])


#: How a confirming entry's checker stands to the code that produced the certificate,
#: the evidence schema's `relationship_to_generator`, in the words an author is told. The
#: other values (`not-applicable`, `unknown-historical`) say nothing an author can use,
#: and read as not yet recorded.
RELATION_PHRASES = {
    "same-implementation": "reproduced {where} with the author's own checker",
    "independent-implementation": "re-verified {where} by an independent implementation",
    "shared-components": (
        "re-verified {where} using a checker that shares components with the generator"
    ),
    "generator": "reproduced {where} by the program that produced it",
}


def load_verifiers(path: Path = VERIFIERS) -> dict[str, str]:
    """Each verifier's id and the program name a reader is told, or nothing without the file.

    Read as a list of entries under `verifiers`, or as a mapping from id to entry; an
    entry's `name`, else its `program`, else its id, is what a draft prints.
    """
    if not path.exists():
        return {}
    document = safe_load(path.read_text(encoding="utf-8")) or {}
    listed = document.get("verifiers", document) if isinstance(document, Mapping) else document
    if isinstance(listed, Mapping):
        listed = [
            {"id": key, **(value if isinstance(value, Mapping) else {})}
            for key, value in listed.items()
        ]
    names: dict[str, str] = {}
    for item in listed or ():
        if isinstance(item, Mapping) and item.get("id"):
            names[str(item["id"])] = str(item.get("name") or item.get("program") or item["id"])
    return names


def verifier_phrase(entry: Mapped, verifiers: Mapping[str, str] | None = None) -> str:
    """How a confirming evidence entry re-verified the result, or nothing if unrecorded.

    The relation is the entry's `relationship_to_generator`: the author's own checker run
    here, or an independently written one. The programs are its `verifiers`, resolved
    against `frontier/verifiers.yaml`; without the field or the file no program is named,
    rather than one guessed from the replay command.
    """
    template = RELATION_PHRASES.get(str(entry.get("relationship_to_generator")))
    if template is None:
        return ""
    where = "by a third party" if entry.get("origin") == THIRD_PARTY else "here"
    known = verifiers or {}
    names = [known[ident] for ident in entry.get("verifiers") or () if ident in known]
    named = f" ({', '.join(names)})" if names else ""
    return template.format(where=where) + named


def confirms(entry: Mapped, evidence_by_id: Mapping[str, Mapped]) -> bool:
    """Whether an entry's run confirms its claim, as `devtools.check_results` derives C:
    execution beyond the producer by the actor its origin names, admitted if it is a
    formal build run elsewhere, with every premise it takes confirmed too, among
    `evidence_by_id` (epistemics.md, Confirmation)."""
    return (
        confirming_execution(entry)
        and not external_formal_build_problems(entry)
        and bool(claim_support_level(entry, evidence_by_id, lambda _: 1, confirming=True))
    )


def confirmation_phrase(
    cited: Iterable[str],
    register: Register,
    kind: str = "",
    *,
    scope: Mapping[str, Mapped] | None = None,
) -> str:
    """How a confirmed result was re-verified, one phrase for each confirming entry.

    An exact value takes its confirmation from its lower half (epistemics.md, Scope and
    Composition), so the upper half's entry, most often the grid's, is not described: an
    author told that their lower bound was "re-verified by an independent implementation"
    because the grid was would be told something false.

    `scope` is the evidence the caller judged confirmation in, so a conditional entry's
    premises are read where its state was decided: a result's own cited entries by
    default, as `devtools.check_results` derives C, or the whole register for an
    evidence entry named on its own.
    """
    cited = list(cited)
    by_id = (
        scope
        if scope is not None
        else {ref: register.evidence[ref] for ref in cited if ref in register.evidence}
    )
    phrases: list[str] = []
    missing: list[str] = []
    for ref in cited:
        entry = register.evidence.get(ref)
        if not entry or not confirms(entry, by_id):
            continue
        if kind == OPTIMALITY and entry.get("claim") == UPPER_BOUND:
            continue
        if entry.get("replay_status") != "passed" or verifier_registry.sampled(entry):
            continue
        phrase = verifier_phrase(entry, register.verifiers)
        if phrase:
            if phrase not in phrases:
                phrases.append(phrase)
        else:
            missing.append(ref)
    if not phrases:
        return "how it was re-verified is not yet recorded"
    if missing:
        phrases.append(f"for {', '.join(missing)} not yet recorded")
    return "; ".join(phrases)


def entry_state(ident: str, register: Register) -> Entry:
    """A register entry, or an evidence entry, as it stands today."""
    if ident.startswith("T-"):
        return _register_entry(ident, register)
    return _evidence_entry(ident, register)


def _register_entry(ident: str, register: Register) -> Entry:
    record = register.results[ident]
    rungs = f"{record['verification']}/{record['confirmation']}"
    status = result_status.status(record, register.evidence)
    position = register.positions.get(ident, "")
    reviews = list(record.get("reviews") or [])
    latest = result_status.latest_review(reviews)
    if latest and latest.get("verdict") == "refuted":
        return Entry(ident, rungs, REFUTED, status, str(latest.get("path")), "", position)
    if issues := result_status.open_issues(record, register.evidence):
        return Entry(ident, rungs, DEFECT, status, "; ".join(issues), "", position)
    how = ""
    if _rank(record["confirmation"]) >= result_status.CONFIRMED_FROM:
        how = confirmation_phrase(record["evidence"], register, str(record.get("kind", "")))
    confirmed = (
        _rank(record["verification"]) >= CONFIRMED_RANK
        and _rank(record["confirmation"]) >= CONFIRMED_RANK
    )
    if not confirmed and _restated_everywhere(record):
        why = "a restatement under the owner's option D (think-b0w5) at every count"
        return Entry(ident, rungs, RESTATED, status, why, "", position)
    return Entry(ident, rungs, CONFIRMED if confirmed else OPEN, status, "", how, position)


def _restated_everywhere(record: Mapped) -> bool:
    """Whether an entry's `restatements` name every count of its scope."""
    from devtools.check_results import scope_values  # noqa: PLC0415

    restated = {int(item["n"]) for item in record.get("restatements") or ()}
    return bool(restated) and set(scope_values(dict(record["scope"]))) <= restated


def _evidence_entry(ident: str, register: Register) -> Entry:
    entry = register.evidence[ident]
    review = entry.get("external_review") or {}
    rungs = f"{entry.get('assurance')}, {entry.get('origin')}"
    if review.get("state") == result_status.DEFECT_FOUND:
        why = f"the read of {review.get('date')} found a defect"
        return Entry(ident, rungs, DEFECT, result_status.INCOMPLETE, why, "")
    if entry.get("replay_status") == result_status.FAILED_REPLAY:
        return Entry(ident, rungs, DEFECT, result_status.INCOMPLETE, "its replay failed", "")
    read = review.get("state") == "informally-verified"
    status = result_status.REVIEWED if read else result_status.RECORDED
    if (
        entry.get("replay_status") == "passed"
        and confirming_execution(entry)
        and not external_formal_build_problems(entry)
    ):
        if verifier_registry.sampled(entry):
            # A sample decides only what it ran and is never called confirmed
            # (epistemics.md, The Independence Ladder).
            return Entry(ident, rungs, OPEN, status, _sample_phrase(entry), "")
        if hypotheses := undischarged(entry, register.evidence, confirming=True):
            # An implication confirms its implication only: until each premise is
            # confirmed it does not confirm the claim (sqpack.assurance).
            premises = (
                f"premise {hypotheses[0]} is"
                if len(hypotheses) == 1
                else f"premises {' and '.join(hypotheses)} are"
            )
            why = f"{IMPLICATION} whose {premises} not confirmed here"
            return Entry(ident, rungs, OPEN, status, why, "")
        how = confirmation_phrase([ident], register, scope=register.evidence)
        return Entry(ident, rungs, CONFIRMED, result_status.CONFIRMED, "", how)
    return Entry(ident, rungs, OPEN, status, "", "")


def _sample_phrase(entry: Mapped) -> str:
    """What a sampled run checked, as a count of its units."""
    ran = "replayed here" if entry.get("origin") == "replayed-here" else "checked"
    independence = entry.get("independence")
    coverage = independence.get("coverage") if isinstance(independence, Mapping) else None
    checked = coverage.get("checked") if isinstance(coverage, Mapping) else None
    total = coverage.get("of") if isinstance(coverage, Mapping) else None
    if not isinstance(checked, int) or not isinstance(total, int):
        return f"a sample {ran}"
    unit = str(coverage.get("unit") or "units") if isinstance(coverage, Mapping) else "units"
    return f"a sample, {checked:,} of {total:,} {unit}, {ran}"


def mapped_ids(result: Mapped) -> list[str]:
    return [*result.get("register", ()), *result.get("evidence", ())]


def result_state(result: Mapped, register: Register) -> ResultState:
    """One reported result's state and whether it is settled.

    The register entries a result maps to are the result; the evidence entries are what
    was checked of it. So a result is confirmed when every register entry it maps to is
    confirmed, or, mapping to evidence alone, when one of those entries is a passing
    confirmation; a report entry beside a confirmed register entry does not hold it open.
    A defect or refutation on any mapped entry decides it, and so does a register entry
    that restates its predecessor at every count under the owner's option D (`RESTATED`),
    since no rung is owed on a restatement. A reported defect
    (`defect: true`) is settled when the record holds the defect against one of the entries
    it names. A result not registered is settled unless it is queued.

    Its `validation` beads own what remains of an unsettled result's validation; they
    let its issue close (`closeable`) and change neither its state nor whether it is
    settled.
    """
    key, claim = str(result["key"]), str(result["claim"])
    if "not_registered" in result:
        queued = bool(result["queued"])
        state = QUEUED if queued else NOT_REGISTERED
        return ResultState(key, claim, (), state, not queued, str(result["not_registered"]))
    owners = tuple(str(bead) for bead in result.get("validation") or ())
    entries = tuple(entry_state(ident, register) for ident in mapped_ids(result))
    states = {entry.state for entry in entries}
    if result.get("defect"):
        state = DEFECT if states & {DEFECT, REFUTED} else OPEN
        return ResultState(key, claim, entries, state, state == DEFECT, "", owners)
    deciding = [entry.state for entry in entries if entry.id.startswith("T-")]
    if REFUTED in states:
        state = REFUTED
    elif DEFECT in states:
        state = DEFECT
    elif (deciding and set(deciding) == {CONFIRMED}) or (not deciding and CONFIRMED in states):
        state = CONFIRMED
    elif deciding and set(deciding) == {RESTATED}:
        state = RESTATED
    else:
        state = OPEN
    settled = state in {CONFIRMED, REFUTED, RESTATED}
    return ResultState(key, claim, entries, state, settled, "", owners)


def _current(entry: Entry) -> dict[str, str]:
    """An entry's state in the fields a reply's `reported` item can state."""
    held = {"status": REFUTED if entry.state == REFUTED else entry.status}
    if entry.id.startswith("T-"):
        held["verification"], held["confirmation"] = entry.rungs.split("/")
    if entry.position:
        held["position"] = entry.position
    return held


def _stated(fields: Mapping[str, object]) -> str:
    rungs = "/".join(
        str(fields[key]) for key in ("verification", "confirmation") if key in fields
    )
    parts = (rungs, str(fields.get("status") or ""), str(fields.get("position") or ""))
    return ", ".join(part for part in parts if part)


#: The fields a reply's `reported` item can state of an entry. Each is held on its own to
#: the last reply that stated it, so a position a reply stated makes an adoption or a
#: supersession since then a reply due, as a moved rung is (#540). A position is compared
#: only where the register was loaded with positions (`load_register`).
STATED_FIELDS: tuple[str, ...] = ("verification", "confirmation", "status", "position")


def _moved(
    entry: Entry, stated: Mapping[str, tuple[int, object]]
) -> list[tuple[int, str, str]]:
    """Where what the replies stated of an entry and what holds now differ.

    Each field is compared against the last reply that stated it, as `_last_stated` finds
    it, so a later reply that names the entry without stating a field leaves the earlier
    statement of that field standing. A field no reply has stated is never overtaken, and
    a later reply that mentions the result without naming the entry does not re-raise it
    (#541 tracks requiring the fields). One item for each reply whose statement has since
    moved, in the record's order: the reply's place among the issue's replies, what that
    reply itself stated and is still the last word on, and what those fields hold now.
    Grouped by reply rather than by date, fields two replies of one day stated are never
    quoted as one statement neither made (#597's review, A1)."""
    held = _current(entry)
    by_reply: dict[int, dict[str, object]] = {}
    for key, (index, value) in stated.items():
        if key in held:
            by_reply.setdefault(index, {})[key] = value
    return [
        (index, _stated(said), _stated({key: held[key] for key in said}))
        for index, said in sorted(by_reply.items())
        if any(said[key] != held[key] for key in said)
    ]


def _mentioned(replies: Sequence[Mapped], key: str) -> bool:
    """Whether any reply spoke of a result, naming an entry or not."""
    return any(
        item.get("result") == key for reply in replies for item in reply.get("reported", ())
    )


def _naming(replies: Sequence[Mapped], key: str, ident: str) -> Iterator[tuple[int, Mapped]]:
    """Each item that names an entry under a result, with its reply's place among the
    issue's replies, last first."""
    for index in reversed(range(len(replies))):
        for item in reversed(replies[index].get("reported", ())):
            if item.get("result") == key and item.get("id") == ident:
                yield index, item


def _reply_label(replies: Sequence[Mapped], index: int) -> str:
    """A reply as a reason names it: by its date, and where the issue has another reply
    that day, by its kind too, or by its address when its kind does not tell them apart.

    On #438, #481, #488 and #489 the confirmation, the final reply and the follow-up are
    all dated 2026-10-12, and "the reply of 2026-10-12" pointed at three comments
    (#597's review, A1)."""
    reply = replies[index]
    date, kind = str(reply["date"]), str(reply["kind"])
    same_day = [other for other in replies if str(other["date"]) == date]
    if len(same_day) == 1:
        return f"the reply of {date}"
    if kind != "other" and sum(str(other["kind"]) == kind for other in same_day) == 1:
        return f"the {kind} reply of {date}"
    return f"the reply of {date} ({reply['url']})"


def _last_named(replies: Sequence[Mapped], key: str, ident: str) -> tuple[int, Mapped] | None:
    """The place of the last reply that named an entry under a result, and its item.

    A reply speaks of an entry by naming its id under the result, and one that mentions
    the result without naming the entry leaves the earlier statement standing
    (`campaign/result-import.md`, The Requests Record). The final comments of 12 October
    named each register entry and its rungs but not the two evidence ids beside it, which
    that day's confirmations had named at the status they still hold; read result by
    result, each of those ids made a reply due on eleven closed issues. The item says
    whether the reply used an id the entry no longer has; its rungs and status are read
    field by field, by `_last_stated`.
    """
    return next(_naming(replies, key, ident), None)


def _last_stated(
    replies: Sequence[Mapped], key: str, ident: str
) -> dict[str, tuple[int, object]]:
    """Each field the replies stated of an entry under a result, from the last that stated it.

    Maps each of `STATED_FIELDS` that a reply naming the entry stated to that reply's place
    among the issue's replies and the value it gave. A reply that names the entry and
    states no rung or status, as a follow-up naming an id in passing does, leaves the
    earlier statement standing: on 12 October four such follow-ups would otherwise have
    replaced the final replies' V3/C3, and a later move of T-127, T-140 or T-141 would
    have raised no reply (#558's review, A2).
    """
    stated: dict[str, tuple[int, object]] = {}
    for index, item in _naming(replies, key, ident):
        for name in STATED_FIELDS:
            if name in item:
                stated.setdefault(name, (index, item[name]))
    return stated


def _entry(entry: Entry) -> str:
    if entry.id.startswith("T-"):
        return f"{entry.id} at {entry.rungs}"
    return f"{entry.id} ({entry.rungs})"


def _describe(state: ResultState) -> str:
    named = ", ".join(_entry(entry) for entry in state.entries)
    return f"{named}: {state.state}" if named else state.state


def _uncorrected(replies: Sequence[Mapped]) -> list[tuple[str, str]]:
    """The outdated statements no later reply has said it corrects, with their dates."""
    corrected = {str(url) for reply in replies for url in reply.get("corrects", ())}
    return [
        (str(reply["date"]), str(statement))
        for reply in replies
        if str(reply["url"]) not in corrected
        for statement in reply.get("outdated", ())
    ]


def corrections(issue: Mapped, states: Sequence[ResultState]) -> list[str]:
    """What earlier replies on an issue said that the record no longer holds, for the author.

    The same facts `replies_due` reports, in the words a follow-up uses: an outdated
    statement, an id the result no longer has against the last reply that named the
    entry, and a rung or status it no longer reads against the last reply that stated
    it."""
    replies = list(issue.get("replies", ()))
    found = [
        f"The reply of {date} said {statement}." for date, statement in _uncorrected(replies)
    ]
    for state in states:
        for entry in state.entries:
            named = _last_named(replies, state.key, entry.id)
            if named is None:
                continue
            index, item = named
            if item.get("as") and item["as"] != entry.id:
                label = _reply_label(replies, index)
                found.append(
                    f"{label[0].upper()}{label[1:]} named this result {item['as']}; "
                    f"it is {entry.id}."
                )
            for said_in, said, now in _moved(entry, _last_stated(replies, state.key, entry.id)):
                label = _reply_label(replies, said_in)
                found.append(
                    f"{label[0].upper()}{label[1:]} gave {entry.id} as {said}; "
                    f"it now reads {now}."
                )
    return found


def replies_due(issue: Mapped, states: Sequence[ResultState]) -> list[str]:
    """Why a reply is due on an issue, one reason a line, or none.

    Each entry a result maps to is held to the replies that named it, field by field, as
    `campaign/result-import.md` states the rule: it is due when no reply has named it,
    when it has been renumbered since the last reply that named it, or when a rung or
    status has moved since the last reply that stated it. A later reply that speaks of the
    result without naming the entry, or names it without stating a field, owes nothing
    for it and leaves the earlier statement standing.

    Three more changes of state are due (#540): a position a reply stated that has moved,
    as an adoption on its case or a supersession moves it, read field by field as a rung
    is; a comment read into the record (`read_through`) on a later day than the last
    reply; and, on a closed issue, a bead owning what remains of a result's validation
    that no reply has named (`beads`), since the reply that closed it must say who owns
    the rest (`campaign/result-import.md`, Close an Answered Issue). Reply dates are days,
    so a comment read on the day of the last reply is taken as answered by it.
    """
    replies = list(issue.get("replies", ()))
    if issue["triage"] == "pending":
        return [] if replies else ["an acknowledgement, once triage has mapped the claims"]
    due: list[str] = []
    if not replies:
        due.append("an acknowledgement: nothing has been posted on this issue")
    else:
        last = max(str(reply["date"]) for reply in replies)
        read = str(issue.get("read_through") or "")[:10]
        if read > last:
            due.append(
                f"a follow-up: a comment of {read} was read into the record after the "
                f"last reply ({last})"
            )
    due.extend(
        f"a follow-up: the reply of {date} said {statement}"
        for date, statement in _uncorrected(replies)
    )
    if issue["state"] == "closed":
        named = {str(bead) for reply in replies for bead in reply.get("beads", ())}
        for state in states:
            unnamed = [bead for bead in state.validation if bead not in named]
            if unnamed and not state.settled:
                owns = "owns" if len(unnamed) == 1 else "own"
                due.append(
                    f"{state.key}: no reply has named {' and '.join(unnamed)}, which "
                    f"{owns} what remains of its validation"
                )
    reported = {str(result["key"]): result for result in issue.get("results", ())}
    for state in states:
        if not _mentioned(replies, state.key):
            if state.entries:
                due.append(f"{state.key}: {_describe(state)}, and no reply has said so")
            elif state.state == QUEUED:
                due.append(f"{state.key}: an acknowledgement; not yet imported")
            else:
                due.append(f"{state.key}: say why it is not registered ({state.reason})")
            continue
        shown = {entry.id for entry in _shown(state, reported.get(state.key, {}))}
        for entry in state.entries:
            named = _last_named(replies, state.key, entry.id)
            if named is None:
                if entry.id not in shown:
                    continue
                due.append(
                    f"{state.key}: {_entry(entry)}: {entry.state}, and no reply has named it"
                )
                continue
            index, item = named
            if item.get("as") and item["as"] != entry.id:
                due.append(
                    f"{state.key}: {_reply_label(replies, index)} named {entry.id} "
                    f"as {item['as']}"
                )
            for said_in, said, now in _moved(entry, _last_stated(replies, state.key, entry.id)):
                due.append(
                    f"{state.key}: {_reply_label(replies, said_in)} stated {entry.id} "
                    f"at {said}; it is now {now}"
                )
    return due


def awaited(issue: Mapped) -> list[Mapped]:
    """The questions put to the author that still await an answer: each would change the
    record, so each holds the issue open."""
    return [
        question
        for question in issue.get("awaiting_author", ())
        if question["state"] == AWAITING
    ]


def held(issue: Mapped) -> Mapped | None:
    """The issue's hold for the owner, if any: no pass posts on it or closes it."""
    hold = issue.get("held")
    return hold if isinstance(hold, Mapping) else None


def hold_text(hold: Mapped) -> str:
    """The hold as every output states it: since when, and whether the owner's
    confirmation is still awaited."""
    pending = (
        ", pending the owner's confirmation"
        if hold.get("basis") == "recorded-reservation"
        else ""
    )
    return f"held for the owner since {hold['since']}{pending}"


def _unanswered(state: ResultState, *, review_track: bool) -> str:
    """Why an unsettled result holds its issue open, or nothing where it does not.

    A result queued for import holds any issue open: its disposition is not on `main`.
    An open result, or one with a defect recorded, holds a review track open until it is
    confirmed or refuted, and any other issue until its `validation` names the beads that
    own what remains (the owner's direction of 26 October 2026, rule P1)."""
    if state.settled:
        return ""
    if state.state == QUEUED:
        return f"{state.key} is {state.state}"
    if review_track:
        return f"{state.key} is {state.state}, and the review this issue tracks is not done"
    if not state.validation:
        return (
            f"{state.key} is {state.state}, and no bead is named for what remains of its "
            "validation"
        )
    return ""


def owner_decision_named(close_when: str) -> str:
    """The clause of `close_when` that waits on the owner's decision or answer, or "".

    `close_when` is descriptive, so this reads only the forms an entry uses for a decision
    still to come: "the owner has answered", "has decided", "has ruled", "has budgeted or
    declined", "an owner decision", "the owner's call", and the passive "dispositioned,
    settled or decided by the owner" (review A6 of #869). A decision in the past tense ("the
    owner answered on 23 October") or the owner posting a state waits on nothing here."""
    match = OWNER_DECISION.search(" ".join(close_when.split()))
    return match.group(0).strip() if match else ""


def block_holds(issue: Mapped) -> str:
    """What someone other than the pass must act on before the issue can close, or "":
    its `blocked` entry, else a `close_when` clause waiting on an owner decision that no
    `blocked` records (`owner_decision_named`)."""
    block = issue.get("blocked")
    if block:
        return f"{BLOCKED_LABEL}{block['type']}: {str(block['reason']).rstrip('.')}"
    if waiting := owner_decision_named(str(issue.get("close_when", ""))):
        return (
            "held by close_when, which waits on an owner decision no `blocked` records "
            f"({waiting})"
        )
    return ""


def without_block(issue: Mapped) -> dict[str, Any]:
    """The issue as `closeable` reads it once what `block_holds` names has lifted: no
    `blocked`, and no `close_when` clause to read. The sweep asks this what a held or
    blocked issue would otherwise owe, so a stale block cannot hide an owed close
    (review A1 of #869)."""
    return {
        **{key: value for key, value in issue.items() if key != "blocked"},
        "close_when": "",
    }


def closeable(issue: Mapped, states: Sequence[ResultState]) -> tuple[bool, list[str]]:
    """Whether the issue can be closed with a final comment, and what stops it.

    An issue is closeable once it is answered (P1): what it reports is imported and
    disposed of, and the final comment reports it. A result below `V3/C3` does not hold
    it open once its `validation` names the beads that own the rest; a review track
    (`review_track`) waits for its result to be confirmed or refuted. A `blocked` entry of
    any type holds it open, since someone other than the pass must act first, and so does
    a `close_when` that waits on an owner decision no `blocked` records (think-u4bm: #846
    read closeable on 31 October while blocked on the owner's answer)."""
    blockers: list[str] = []
    hold = held(issue)
    if hold is not None:
        blockers.append(hold_text(hold))
    if holding := block_holds(issue):
        blockers.append(
            holding
            if issue.get("blocked")
            else f"{holding}: record `blocked: owner-decision` while it stands, or reword "
            "close_when once it is met"
        )
    if issue["triage"] == "pending":
        blockers.append("triage is pending")
    review_track = bool(issue.get("review_track"))
    blockers.extend(
        reason for state in states if (reason := _unanswered(state, review_track=review_track))
    )
    blockers.extend(
        f"asked: {ask['what']}" for ask in issue.get("asks", ()) if ask["state"] == "queued"
    )
    blockers.extend(
        f"awaiting the author ({question['changes']}): " + str(question["question"]).rstrip(".")
        for question in awaited(issue)
    )
    return not blockers, blockers


def remaining_owners(states: Sequence[ResultState]) -> list[str]:
    """The beads that own what remains of the unsettled results' validation, in order."""
    return list(
        dict.fromkeys(
            bead for state in states if not state.settled for bead in state.validation
        )
    )


def issue_state(issue: Mapped, register: Register) -> IssueState:
    states = tuple(result_state(result, register) for result in issue.get("results", ()))
    ready, blockers = closeable(issue, states)
    return IssueState(
        number=int(issue["number"]),
        results=states,
        replies_due=tuple(replies_due(issue, states)),
        closeable=ready,
        blockers=tuple(blockers),
    )


def _reply_problems(issue: Mapped, repository: str, ids: dict[str, set[str]]) -> list[str]:
    number = issue["number"]
    problems: list[str] = []
    previous = str(issue["opened"])
    seen: set[str] = set()
    for reply in issue.get("replies", ()):
        url = str(reply["url"])
        match = _REPLY_URL.match(url)
        if not match or match.group(1) != repository or int(match.group(2)) != number:
            problems.append(f"#{number}: reply {url} is not a comment on this issue")
        if url in seen:
            problems.append(f"#{number}: reply {url} is recorded twice")
        seen.add(url)
        if str(reply["date"]) < previous:
            problems.append(f"#{number}: reply {url} is dated before the one above it")
        previous = str(reply["date"])
        problems.extend(
            f"#{number}: reply {url} corrects {earlier}, which is not an earlier reply here"
            for earlier in reply.get("corrects", ())
            if earlier not in seen or earlier == url
        )
        for item in reply.get("reported", ()):
            key = item.get("result")
            if key not in ids:
                problems.append(f"#{number}: reply {url} reports unknown result {key!r}")
                continue
            if "id" in item and item["id"] not in ids[key]:
                maps = ", ".join(sorted(ids[key])) or "nothing"
                problems.append(
                    f"#{number}: reply {url} reports {item['id']} for {key}, which maps to "
                    f"{maps}; record a renumbered id as `as`"
                )
            if "as" in item and "id" not in item:
                problems.append(f"#{number}: reply {url} gives `as` without the id it means")
    return problems


def _question_problems(issue: Mapped, repository: str) -> list[str]:
    """Each question to the author must have been asked in a reply recorded here, and
    answered, if at all, on this issue; and no closed issue may still await one, or still
    carry the owner's hold."""
    number = issue["number"]
    recorded = {str(reply["url"]) for reply in issue.get("replies", ())}
    problems: list[str] = []
    for question in issue.get("awaiting_author", ()):
        asked = str(question["asked"])
        if asked not in recorded:
            problems.append(
                f"#{number}: the question {question['question']!r} was asked in {asked}, "
                "which is not a reply recorded here"
            )
        answer = question.get("answer")
        match = _REPLY_URL.match(str(answer)) if answer else None
        if answer and (
            not match or match.group(1) != repository or int(match.group(2)) != number
        ):
            problems.append(f"#{number}: the answer {answer} is not a comment on this issue")
        if question["state"] == AWAITING and issue["state"] == "closed":
            problems.append(
                f"#{number}: closed while a question awaits the author: {question['question']}"
            )
    if held(issue) is not None and issue["state"] == "closed":
        problems.append(f"#{number}: closed while held for the owner; remove the hold")
    return problems


def _block_problems(issue: Mapped) -> list[str]:
    """A closed issue carries no block, and an issue held for the owner is blocked on
    the owner: by a decision or by the reply the owner reserved (`HELD_BLOCKS`)."""
    number = issue["number"]
    block = issue.get("blocked")
    problems: list[str] = []
    if block and issue["state"] == "closed":
        problems.append(f"#{number}: closed while blocked; remove `blocked`")
    if held(issue) is not None and (not block or block["type"] not in HELD_BLOCKS):
        problems.append(
            f"#{number}: held for the owner, so `blocked` must name "
            f"{' or '.join(sorted(HELD_BLOCKS))}"
        )
    return problems


def _ask_problems(issue: Mapped, repository: str) -> list[str]:
    """An ask is the author's (P2): a comment it cites as its `source` is on this issue,
    and a queued ask is not work a result's `validation` bead already owns, which is the
    project's validation restated as an ask (#428's v1.2 replay, #446's census asks)."""
    number = issue["number"]
    owners = {
        str(bead): str(result["key"])
        for result in issue.get("results", ())
        for bead in result.get("validation") or ()
    }
    problems: list[str] = []
    for ask in issue.get("asks", ()):
        source = str(ask.get("source") or "")
        match = _REPLY_URL.match(source)
        if match and (match.group(1) != repository or int(match.group(2)) != number):
            problems.append(
                f"#{number}: the ask {ask['what']!r} cites {source}, not this issue"
            )
        bead = str(ask.get("bead") or "")
        if ask["state"] == "queued" and bead in owners:
            problems.append(
                f"#{number}: the queued ask {ask['what']!r} is work {bead} owns as "
                f"{owners[bead]}'s validation; asks record what the author asked, so "
                "remove it or mark it done"
            )
    return problems


def problems(record: Mapped, register: Register) -> list[str]:
    """What is wrong with the record: its schema, and every id it names.

    Every register and evidence id must exist; each reply must be a comment on its own
    issue, in date order, and speak only of the issue's results by their current ids.
    """
    found = schema_errors(record)
    if found:
        return found
    repository = str(record["repository"])
    numbers = [issue["number"] for issue in record["issues"]]
    found.extend(
        f"issue #{number} is recorded twice"
        for number in sorted({n for n in numbers if numbers.count(n) > 1})
    )
    for issue in record["issues"]:
        number = issue["number"]
        if issue.get("closed") and str(issue["closed"]) < str(issue["opened"]):
            found.append(f"#{number}: closed before it was opened")
        ids: dict[str, set[str]] = {}
        for result in issue.get("results", ()):
            key = str(result["key"])
            if key in ids:
                found.append(f"#{number}: result key {key!r} is used twice")
            ids[key] = set(mapped_ids(result))
            found.extend(
                f"#{number} {key}: {ident} is not in results.yaml"
                for ident in result.get("register", ())
                if ident not in register.results
            )
            found.extend(
                f"#{number} {key}: {ident} is not in evidence.yaml"
                for ident in result.get("evidence", ())
                if ident not in register.evidence
            )
        found.extend(_reply_problems(issue, repository, ids))
        found.extend(_question_problems(issue, repository))
        found.extend(_block_problems(issue))
        found.extend(_ask_problems(issue, repository))
    return found


def ids_on_main(paths: Sequence[str] = ("packing/frontier/results.yaml",)) -> set[str] | None:
    """The register and evidence ids `origin/main` holds, or None without that ref."""
    held: set[str] = set()
    for path in paths:
        shown = subprocess.run(
            ("git", "show", f"origin/main:{path}"),
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        if shown.returncode:
            return None
        held.update(_ID_ON_MAIN.findall(shown.stdout))
    return held


def head_on_main() -> bool:
    """Whether HEAD is contained in origin/main, which `--draft` requires."""
    probe = subprocess.run(
        ("git", "merge-base", "--is-ancestor", "HEAD", "origin/main"),
        cwd=REPO,
        capture_output=True,
        check=False,
    )
    return probe.returncode == 0


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def summary_lines(record: Mapped, register: Register) -> list[str]:
    """One line an issue: its state, how many results are settled, and what it is owed."""
    lines = []
    for issue in record["issues"]:
        state = issue_state(issue, register)
        settled = sum(result.settled for result in state.results)
        progress = (
            "awaiting triage"
            if issue["triage"] == "pending"
            else f"{settled}/{len(state.results)} settled"
        )
        marks = [
            "reply due" if state.replies_due else "",
            "closeable" if state.closeable and issue["state"] == "open" else "",
            "awaiting the author" if awaited(issue) else "",
            "held for the owner" if held(issue) is not None else "",
            f"blocked:{issue['blocked']['type']}" if issue.get("blocked") else "",
        ]
        lines.append(
            f"  #{issue['number']:<4} {issue['state']:<7}{progress:<16}"
            f"{', '.join(mark for mark in marks if mark)}"
        )
    return lines


def not_on_main(state: IssueState, on_main: set[str] | None) -> list[str]:
    """The ids an issue's results map to that `origin/main` does not hold yet, or none
    where it cannot be read: an issue is answered only once its import is on `main`."""
    if on_main is None:
        return []
    ids = (entry.id for result in state.results for entry in result.entries)
    return [ident for ident in dict.fromkeys(ids) if ident not in on_main]


def _with_main(state: IssueState, on_main: set[str] | None) -> IssueState:
    """The issue's state with an import not yet on `main` among what stops its close."""
    missing = not_on_main(state, on_main)
    if not missing or not state.closeable:
        return state
    blocker = f"{', '.join(missing)} {'is' if len(missing) == 1 else 'are'} not on main yet"
    return replace(state, closeable=False, blockers=(*state.blockers, blocker))


def report(record: Mapped, register: Register, on_main: set[str] | None) -> list[str]:
    """A Markdown table for each issue, after one summary table over them all."""
    lines = [
        "# Result Requests",
        "",
        "| issue | state | results settled | reply due | closeable |",
        "| --- | --- | --- | --- | --- |",
    ]
    derived = {
        issue["number"]: _with_main(issue_state(issue, register), on_main)
        for issue in record["issues"]
    }
    for issue in record["issues"]:
        state = derived[issue["number"]]
        settled = sum(result.settled for result in state.results)
        triage = "awaiting triage" if issue["triage"] == "pending" else ""
        ready = "yes" if state.closeable else "no"
        lines.append(
            f"| #{issue['number']} | {issue['state']} "
            f"| {triage or f'{settled} of {len(state.results)}'} "
            f"| {'yes' if state.replies_due else 'no'} "
            f"| {'closed' if issue['state'] == 'closed' else ready} |"
        )
    for issue in record["issues"]:
        state = derived[issue["number"]]
        lines.extend(_issue_section(issue, state, on_main))
    return lines


def _on_main(ident: str, on_main: set[str] | None) -> str:
    if on_main is None:
        return "?"
    return "yes" if ident in on_main else "no"


def _issue_section(issue: Mapped, state: IssueState, on_main: set[str] | None) -> list[str]:
    kind = str(issue["kind"]).replace("-", " ")
    closed = f", closed {issue['closed']}" if issue.get("closed") else ""
    lines = [
        "",
        f"## #{issue['number']} {issue['title']}",
        "",
        (
            f"{issue['author']}, opened {issue['opened']}{closed}; {issue['state']}, {kind}. "
            f"Beads: {', '.join(issue['beads']) or 'none'}; answered under "
            f"{issue['answer_bead']}."
        ),
        "",
    ]
    if issue["triage"] == "pending":
        lines += ["Triage is pending.", ""]
    if state.results:
        lines += [
            "| result | maps to | rungs | state | how confirmed | on main |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for result in state.results:
            if not result.entries:
                reason = _cell(result.reason)
                lines.append(
                    f"| {result.key} | {result.state}: {reason} | | {result.state} | | |"
                )
                continue
            for entry in result.entries:
                shown = entry.state if entry.state != OPEN else f"open, {entry.status}"
                lines.append(
                    f"| {result.key} | {entry.id} | {_cell(entry.rungs)} | {shown} "
                    f"| {_cell(entry.how or (entry.why if entry.state == OPEN else ''))} "
                    f"| {_on_main(entry.id, on_main)} |"
                )
        lines.append("")
    replies = issue.get("replies", ())
    lines.append(
        "Replies: "
        + (
            "; ".join(f"[{reply['date']} {reply['kind']}]({reply['url']})" for reply in replies)
            if replies
            else "none"
        )
        + "."
    )
    lines.append("")
    if state.replies_due:
        lines.append("Reply due:")
        lines += [f"- {reason}" for reason in state.replies_due]
    else:
        lines.append("Reply due: no.")
    lines.append("")
    questions = issue.get("awaiting_author", ())
    if questions:
        lines.append("Questions to the author:")
        lines += [
            f"- {question['state']}, the answer could falsify the record's "
            f"{question['changes']}: "
            f"{_cell(str(question['question']))} ([asked]({question['asked']}))"
            for question in questions
        ]
        lines.append("")
    hold = held(issue)
    if hold is not None:
        lines += [
            (
                f"{hold_text(hold).capitalize()}: post nothing and close nothing until the "
                f"owner lifts the hold. {_cell(str(hold['note']))}"
            ),
            "",
        ]
    block = issue.get("blocked")
    if block:
        lines += [
            f"Blocked, `{BLOCKED_LABEL}{block['type']}`: {_cell(str(block['reason']))}",
            "",
        ]
    owners = [
        f"{result.key}: {', '.join(result.validation)}"
        for result in state.results
        if result.validation and not result.settled
    ]
    if owners:
        lines += [f"What remains of the validation is owned by: {'; '.join(owners)}.", ""]
    if issue.get("review_track"):
        lines += [
            "A review track: it closes when the result it tracks is confirmed or refuted.",
            "",
        ]
    if issue["state"] == "closed":
        lines.append("Closeable: the issue is closed.")
    elif state.closeable:
        lines.append("Closeable: yes, with a final comment.")
    else:
        lines.append(f"Closeable: no; {'; '.join(state.blockers)}.")
    lines += ["", f"Close when (descriptive; the rule decides): {issue['close_when']}"]
    return lines


@dataclass(frozen=True, slots=True)
class BacklogRow:
    """One register entry below `V3` or `C3`, as the backlog lists it."""

    id: str
    rungs: str
    status: str
    activity: str
    beads: tuple[str, ...]
    issues: tuple[int, ...]
    next_rung: str
    #: Its unfinished confirmations, each as `result_status.unfinished_label` says it:
    #: `C3: about 4.3 CPU-hours (priced 2026-10-10)`.
    unfinished: tuple[str, ...] = ()


def backlog_rows(record: Mapped, register: Register) -> list[BacklogRow]:
    """Every register entry below V3 or C3: its next rung, activity, unfinished
    confirmations, beads and issues.

    The beads are those its `next_rung`, its activity's link and its unfinished
    confirmations' links name; `devtools.intake_sweep` reads the same rows, so the
    backlog has one definition."""
    serves: dict[str, list[int]] = {}
    for issue in record["issues"]:
        for result in issue.get("results", ()):
            for ident in result.get("register", ()):
                serves.setdefault(ident, [])
                if issue["number"] not in serves[ident]:
                    serves[ident].append(issue["number"])
    rows: list[BacklogRow] = []
    for entry in register.results.values():
        if (
            _rank(entry["verification"]) >= CONFIRMED_RANK
            and _rank(entry["confirmation"]) >= CONFIRMED_RANK
        ):
            continue
        ident = str(entry["id"])
        activity = entry.get("activity") or {}
        doing = result_status.activity_label(activity)
        if doing:
            doing = f"{doing} since {activity.get('since')}"
        unfinished = entry.get("unfinished_confirmations") or ()
        links = " ".join(str(item.get("link", "")) for item in unfinished)
        text = f"{entry.get('next_rung', '')} {activity.get('link', '')} {links}"
        rows.append(
            BacklogRow(
                id=ident,
                rungs=f"{entry['verification']}/{entry['confirmation']}",
                status=result_status.status(entry, register.evidence),
                activity=doing,
                beads=tuple(sorted(set(BEAD.findall(text)), key=text.index)),
                issues=tuple(serves.get(ident, ())),
                next_rung=str(entry.get("next_rung", "")).strip(),
                unfinished=tuple(result_status.unfinished_label(item) for item in unfinished),
            )
        )
    return rows


def priced_line(items: Sequence[Mapped]) -> str:
    """The known cost of `items`, unfinished confirmations, in one sentence: the central
    estimates summed, the sum of the upper ends where any is given, and how many carry no
    price (`result_status.priced_hours`)."""
    if not items:
        return "No entry above names an unfinished confirmation."
    central, high, unpriced = result_status.priced_hours(items)
    priced = len(items) - unpriced
    if not priced:
        return f"Unfinished confirmations listed: {len(items)}, none with a price."
    total = f"about {result_status.hours(central, 1)} CPU-hours"
    if high > central:
        total += f", up to about {result_status.hours(high, 1)}"
    rest = f", and {unpriced} {'has' if unpriced == 1 else 'have'} none" if unpriced else ""
    return (
        f"Unfinished confirmations listed: {len(items)}; the {priced} with a price "
        f"{'comes' if priced == 1 else 'come'} to {total}{rest}."
    )


def backlog(record: Mapped, register: Register) -> list[str]:
    """Every register entry below V3 or C3: its next rung, activity, unfinished
    confirmations and their cost, beads and issues, then the known CPU-hours of every
    unfinished confirmation listed."""
    lines = [
        "# Validation Backlog",
        "",
        "| id | rungs | status | activity | unfinished confirmations | beads | issues |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    rows = backlog_rows(record, register)
    for row in rows:
        issues = ", ".join(f"#{number}" for number in row.issues)
        lines.append(
            f"| {row.id} | {row.rungs} | {row.status} | {row.activity} "
            f"| {_cell('; '.join(row.unfinished))} | {', '.join(row.beads)} | {issues} |"
        )
    lines += [
        "",
        priced_line(
            [
                item
                for row in rows
                for item in register.results[row.id].get("unfinished_confirmations") or ()
            ]
        ),
        "",
    ]
    for row in rows:
        lines += [f"**{row.id}.** {_cell(row.next_rung)}", ""]
    return lines


#: The significance from which a result with no issue of its own gets a tracking issue
#: the project opens (the owner, 14 October 2026, recorded in T-163's notes for #603).
TRACKED_FROM = 4


@dataclass(frozen=True, slots=True)
class TrackingIssue:
    """An issue a pending review is tracked on, and whether its replies are current."""

    number: int
    state: str
    #: What a reply on it owes this result, as `replies_due` says it; empty if current.
    due: tuple[str, ...]
    #: The issue's hold for the owner, as `hold_text` says it, or empty.
    held: str = ""


_UNORDERED = re.compile(
    r"Unordered (?P<lane>\w+) (?P<direction>\w+) bound priority at n=(?P<n>\d+): (?P<peers>.+)"
)


def comparison_lines(ident: str, reasons: Sequence[str]) -> list[str]:
    """The record index's unassessed comparisons of one result, an unordered priority
    gathered over its counts: `unordered verified lower priority with T-080 at n = 101 to
    105`."""
    gathered: dict[tuple[str, str, str], list[int]] = {}
    lines: list[str] = []
    for reason in reasons:
        match = _UNORDERED.fullmatch(reason)
        if match is None:
            lines.append(reason)
            continue
        peers = ", ".join(peer for peer in match["peers"].split(", ") if peer != ident)
        gathered.setdefault((match["lane"], match["direction"], peers), []).append(
            int(match["n"])
        )
    for (lane, direction, peers), counts in sorted(gathered.items()):
        runs = ", ".join(
            f"{first}" if first == last else f"{first} to {last}"
            for first, last in _count_runs(sorted(counts))
        )
        lines.append(f"unordered {lane} {direction} priority with {peers} at n = {runs}")
    return lines


def _count_runs(values: Sequence[int]) -> list[tuple[int, int]]:
    runs: list[list[int]] = []
    for value in values:
        if runs and runs[-1][1] == value - 1:
            runs[-1][1] = value
        else:
            runs.append([value, value])
    return [(first, last) for first, last in runs]


@dataclass(frozen=True, slots=True)
class PendingRow:
    """One result whose next rung or whose currentness waits on a review, a replay or a
    comparison, with the beads that own it and the issues that track it."""

    id: str
    significance: int
    rungs: str
    pending: tuple[str, ...]
    #: The record's comparisons still unassessed (`profile_records`), which profiles show
    #: as Review pending and which no reply field states.
    comparisons: tuple[str, ...]
    beads: tuple[str, ...]
    issues: tuple[TrackingIssue, ...]

    def tracked(self) -> bool:
        """Whether some issue tracks it and states its present state: every reply it is
        owed has been posted, and no comparison is left that no reply can state."""
        return any(not issue.due for issue in self.issues) and not self.comparisons

    def held(self) -> bool:
        """Whether every issue that owes it a reply is held for the owner, where no pass
        posts: it is listed as held, not among the stale a pass answers."""
        owing = [issue for issue in self.issues if issue.due]
        return (
            bool(owing)
            and not self.tracked()
            and not self.comparisons
            and all(issue.held for issue in owing)
        )

    def closed_only(self) -> bool:
        """Whether every issue that tracks it is closed: it still counts as tracked, and
        the view says so."""
        return bool(self.issues) and all(issue.state == "closed" for issue in self.issues)


def pending_rows(
    record: Mapped, register: Register, unresolved: Mapping[str, Sequence[str]]
) -> list[PendingRow]:
    """Every result whose review is pending: below `V3` or `C3` (the backlog), with an
    unfinished confirmation or activity, or with a comparison the record index leaves
    unassessed (`unresolved`, `profile_records.load_record_index`). The issues are those
    whose reported results map to it; a reason `replies_due` gives applies to it when it
    names a result mapped to it or the issue as a whole."""
    serving: dict[str, list[tuple[Mapped, set[str]]]] = {}
    for issue in record["issues"]:
        keys: dict[str, set[str]] = {}
        for result in issue.get("results", ()):
            for ident in result.get("register", ()):
                keys.setdefault(str(ident), set()).add(str(result["key"]))
        for ident, mapped in keys.items():
            serving.setdefault(ident, []).append((issue, mapped))
    backlog = {row.id: row for row in backlog_rows(record, register)}
    named = {
        ident
        for ident, entry in register.results.items()
        if entry.get("unfinished_confirmations") or entry.get("activity")
    }
    states: dict[int, IssueState] = {}
    rows: list[PendingRow] = []
    for ident in sorted({*backlog, *unresolved, *named}):
        entry = register.results[ident]
        rungs = f"{entry['verification']}/{entry['confirmation']}"
        row = backlog.get(ident)
        pending: list[str] = []
        if row is not None:
            pending.append(f"{rungs}, {row.status}: below V3 or C3")
            pending += [f"unfinished {item}" for item in row.unfinished]
            pending += [f"under way: {row.activity}"] if row.activity else []
        else:
            pending += [
                f"unfinished {result_status.unfinished_label(item)}"
                for item in entry.get("unfinished_confirmations") or ()
            ]
        comparisons = tuple(unresolved.get(ident, ()))
        text = " ".join(
            [str(entry.get("next_rung", "")), *comparisons, *(row.beads if row else ())]
        )
        issues = []
        for issue, mapped in serving.get(ident, ()):
            number = int(issue["number"])
            if number not in states:
                states[number] = issue_state(issue, register)
            every = {str(result["key"]) for result in issue.get("results", ())}
            due = tuple(
                reason
                for reason in states[number].replies_due
                if reason.split(":", 1)[0] in mapped or reason.split(":", 1)[0] not in every
            )
            hold = held(issue)
            issues.append(
                TrackingIssue(number, str(issue["state"]), due, hold_text(hold) if hold else "")
            )
        rows.append(
            PendingRow(
                id=ident,
                significance=int((entry.get("significance") or {}).get("score", 0)),
                rungs=rungs,
                pending=tuple(pending),
                comparisons=comparisons,
                beads=tuple(sorted(set(BEAD.findall(text)), key=text.index)),
                issues=tuple(issues),
            )
        )
    return rows


def pending(
    record: Mapped, register: Register, unresolved: Mapping[str, Sequence[str]]
) -> list[str]:
    """The pending reviews as a table, then what lacks a current tracking issue, apart
    from what is held for the owner, and what is tracked only on closed issues."""
    rows = pending_rows(record, register, unresolved)
    lines = [
        "# Pending Reviews",
        "",
        "| result | S | pending | beads | tracking issue | current |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        issues = ", ".join(
            f"#{issue.number} ({issue.state}{', ' + issue.held if issue.held else ''})"
            for issue in row.issues
        )
        if not row.issues:
            current = "no issue"
        elif row.comparisons:
            current = "no: no reply states the comparison"
        elif row.tracked():
            current = "yes, on a closed issue" if row.closed_only() else "yes"
        else:
            due = [reason for issue in row.issues for reason in issue.due]
            more = f" (and {len(due) - 1} more)" if len(due) > 1 else ""
            current = f"{'held for the owner' if row.held() else 'no'}: {due[0]}{more}"
        what = [
            *row.pending,
            *(f"comparison: {line}" for line in comparison_lines(row.id, row.comparisons)),
        ]
        lines.append(
            f"| {row.id} | S{row.significance} | {_cell('; '.join(what))} "
            f"| {', '.join(row.beads)} | {issues} | {_cell(current)} |"
        )
    untracked = [row for row in rows if not row.issues]
    major = [row.id for row in untracked if row.significance >= TRACKED_FROM]
    stale = [row.id for row in rows if row.issues and not row.tracked() and not row.held()]
    held_rows = [row.id for row in rows if row.held()]
    closed = [row.id for row in rows if row.tracked() and row.closed_only()]
    lines += [
        "",
        f"{len(rows)} results with a pending review; {len(untracked)} with no tracking "
        f"issue, {len(major)} of them at S{TRACKED_FROM} or above"
        + (f" ({', '.join(major)})" if major else "")
        + f"; {len(stale)} whose tracking issue does not state its present state"
        + (f" ({', '.join(stale)})" if stale else "")
        + (
            f"; {len(held_rows)} held for the owner, whose issues no pass posts on "
            f"({', '.join(held_rows)})"
            if held_rows
            else ""
        )
        + (
            f"; {len(closed)} tracked only on a closed issue ({', '.join(closed)})"
            if closed
            else ""
        )
        + ".",
    ]
    return lines


def _for_author(text: str) -> str:
    """Register prose with this project's bead references taken out."""
    text = _BEAD_PARENTHESIS.sub("", _BEAD_LEAD.sub("", text.strip()))
    return " ".join(text.split())


def _lead(claim: str) -> str:
    """A claim as the lead of a draft's list item, before its colon: without a closing
    full stop, which would read `.:`. An ellipsis, as in issue 247's repeating decimal
    `3.875000003875...`, is part of the claim and stays."""
    claim = claim.rstrip()
    return claim[:-1] if claim.endswith(".") and not claim.endswith("...") else claim


def _run_here(record: Mapped | None, register: Register) -> str:
    """What the record holds of work done here on a register entry, in words, or nothing.

    `C0` says that nothing is counted toward confirmation, not that nothing ran: a
    complete replay can be retained beside the report entry while it waits for review,
    as T-128's, T-130's and T-131's were. So these words follow the evidence rather than
    the rung: each cited entry this repository ran whose replay passed, and the
    `receipts/` directories among the entry's artifacts, where a packet keeps the record
    of each run here. A passing status alone is not work done here: the producer's own
    run and a third party's retained run pass too (`sqpack.assurance.verified_here`).
    """
    if not record:
        return ""
    passed = [
        ref
        for ref in record.get("evidence") or ()
        if (run := register.evidence.get(ref))
        and run.get("replay_status") == "passed"
        and run.get("origin") in HERE_ORIGINS
        and confirming_execution(run)
        and not external_formal_build_problems(run)
    ]
    marker = "/receipts/"
    receipts = dict.fromkeys(
        path[: path.index(marker) + len(marker)]
        for path in map(str, record.get("artifacts") or ())
        if marker in path
    )
    parts: list[str] = []
    if passed:
        replays = "replay of {} has" if len(passed) == 1 else "replays of {} have"
        parts.append(f"the {replays.format(', '.join(passed))} passed")
    if receipts:
        where = ", ".join(f"`{path}`" for path in receipts)
        parts.append(f"receipts of what has been run on it here are retained in {where}")
    return " and ".join(parts)


def _plain_evidence(entry: Entry) -> str:
    """An open evidence entry's state: an implication, a sample, or neither."""
    if entry.why.startswith(IMPLICATION):
        return (
            f"recorded as evidence ({entry.rungs}): {entry.why}, so it confirms the "
            "implication and not its conclusion"
        )
    if entry.why:
        return (
            f"recorded as evidence ({entry.rungs}): {entry.why}, which decides those "
            "and confirms nothing beyond them"
        )
    return f"recorded as evidence ({entry.rungs}); not yet confirmed here"


def _plain(entry: Entry, record: Mapped | None, register: Register) -> str:
    """An entry's state in words an author can read without the ladder beside them, and
    its position on the frontier where it has one, which a reply records (#540)."""
    sentence = _plain_state(entry, record, register)
    if entry.position:
        sentence += f". On the frontier it is {POSITION_WORDS[entry.position]}"
    return sentence


def _plain_state(entry: Entry, record: Mapped | None, register: Register) -> str:
    """An entry's state in words an author can read without the ladder beside them."""
    if entry.state == CONFIRMED:
        where = f"at {entry.rungs}" if entry.id.startswith("T-") else "here"
        return f"confirmed {where}: {entry.how}"
    if entry.state == REFUTED:
        return f"refuted, by the review at {entry.why}"
    if entry.state == DEFECT:
        return f"a defect is recorded against it: {entry.why}"
    if entry.state == RESTATED:
        return (
            f"recorded at {entry.rungs} as {entry.why}: no new result, credited to the "
            "original finder"
        )
    if not entry.id.startswith("T-"):
        return _plain_evidence(entry)
    ran = _run_here(record, register) if entry.status == result_status.RECORDED else ""
    words = {
        result_status.RECORDED: "registered as reported"
        if ran
        else "registered as reported: nothing has been read or replayed here yet",
        result_status.REVIEWED: "reviewed: its argument has been read here and no blocking "
        "defect found, and no replay here has passed yet",
        result_status.CONFIRMED: f"replayed, short of confirmation: {entry.how}",
    }[entry.status]
    sentence = f"{words} ({entry.rungs})"
    if ran:
        sentence += f"; {ran}, none of it yet counted toward confirmation"
    activity = (record or {}).get("activity") or {}
    if activity.get("state") == result_status.IN_ANALYSIS:
        sentence += (
            f". Under way here since {activity.get('since')}: {_for_author(activity['what'])}"
        )
    return sentence


def _shown(result: ResultState, reported: Mapped) -> list[Entry]:
    """The entries a draft names for a result: every register entry, the evidence
    entries that decide something, and the samples, which say what they checked. A
    report entry beside its register entry adds only the word "recorded", which the
    register entry already says better."""
    if reported.get("defect") or not any(e.id.startswith("T-") for e in result.entries):
        return list(result.entries)
    return [e for e in result.entries if e.id.startswith("T-") or e.state != OPEN or e.why]


def _links(states: Sequence[ResultState], register: Register, base: str) -> list[str]:
    paths = [RESULTS_PATH]
    for state in states:
        for entry in state.entries:
            record = register.results.get(entry.id)
            if record is None:
                continue
            paths.extend(str(review["path"]) for review in record.get("reviews") or ())
            values = (record.get("scope") or {}).get("n_values") or []
            if 0 < len(values) <= 6:
                paths.extend(f"packing/frontier/n-{int(n):03d}.md" for n in values)
            else:
                paths.append(STATUS_PATH)
    unique = [path for index, path in enumerate(paths) if path not in paths[:index]]
    return [f"[`{path}`]({base}{path})" for path in unique if (REPO / path).exists()]


def draft(issue: Mapped, register: Register, repository: str) -> str:
    """A status comment for an issue, from the record and the register, ending in the footer."""
    state = issue_state(issue, register)
    base = f"https://github.com/{repository}/blob/main/"
    lines = ["Where this request stands in the record on `main`.", ""]
    if issue["triage"] == "pending":
        lines += ["Thank you. This is being triaged; the claims are not yet mapped.", ""]
    corrected = corrections(issue, state.results)
    if corrected:
        lines += ["**Corrections to earlier replies.**", ""]
        lines += [f"- {line}" for line in corrected]
        lines.append("")
    reported = {str(result["key"]): result for result in issue.get("results", ())}
    imported = [result for result in state.results if result.entries]
    if imported:
        lines += ["**What is registered.**", ""]
        for result in imported:
            if reported[result.key].get("defect"):
                held = (
                    "the record holds this defect"
                    if result.state == DEFECT
                    else "the record does not yet hold this defect"
                )
                lines.append(f"- {_lead(result.claim)}: {held}.")
            else:
                lines.append(f"- {_lead(result.claim)}:")
            for entry in _shown(result, reported[result.key]):
                record = register.results.get(entry.id)
                lines.append(f"  - {entry.id}, {_plain(entry, record, register)}.")
        lines.append("")
    pending = [result for result in state.results if not result.entries]
    if pending:
        lines += ["**Not registered.**", ""]
        lines += [f"- {_lead(result.claim)}: {result.reason}" for result in pending]
        lines.append("")
    queued = _still_queued(issue, state, register)
    owners = remaining_owners(state.results)
    closing = issue["state"] == "open" and state.closeable
    if queued and closing:
        # Nothing is queued for the author: each line is validation a named bead owns.
        lines += ["**What remains, and which beads own it.**", ""]
        lines += [f"- {line}" for line in queued]
        lines.append("")
    elif queued:
        lines += ["**What is still queued, and how it will be completed.**", ""]
        lines += [f"- {line}" for line in queued]
        lines.append("")
    questions = awaited(issue) if issue["state"] == "open" else []
    if questions:
        lines += ["**Waiting on your answer.**", ""]
        lines += [
            f"- {question['question']} ([asked]({question['asked']})) The answer would "
            f"change {CHANGES[str(question['changes'])]}."
            for question in questions
        ]
        lines.append("")
    links = _links(state.results, register, base)
    if links:
        lines += ["**On `main`.** " + ", ".join(links) + ".", ""]
    if issue["state"] == "closed":
        lines += ["The issue stays closed; this brings what the record says up to date.", ""]
    elif closing and owners:
        lines += [
            (
                "Nothing you asked for is queued, so this issue is closed with this comment. "
                "Closing it confirms nothing above that is still open: each entry stands at "
                f"the rungs given, what remains of its validation is owned by "
                f"{_and(f'`{bead}`' for bead in owners)}, and a follow-up will be posted on "
                "this issue whenever an id, a rung, a status or a position above changes."
            ),
            "",
        ]
    elif state.closeable:
        lines += [
            "Nothing you asked for is queued, so this issue is closed with this comment.",
            "",
        ]
    elif questions:
        lines += [
            (
                "This issue stays open while anything above is queued or waits on your "
                "answer, and a reply follows each change in the record."
            ),
            "",
        ]
    else:
        lines += [
            (
                "This issue stays open while anything above is queued, and a reply follows "
                "each change in the record."
            ),
            "",
        ]
    lines.append(FOOTER)
    return "\n".join(lines)


def _and(items: Iterable[str]) -> str:
    """Items joined as a sentence lists them: `a`, `a and b`, `a, b and c`."""
    listed = list(items)
    return ", ".join(listed[:-1]) + (" and " if len(listed) > 1 else "") + listed[-1]


def _still_queued(issue: Mapped, state: IssueState, register: Register) -> list[str]:
    """Each open register entry an unsettled result maps to, with its next rung, once
    however many results map to it, and on a closeable issue the beads that own it; then
    each ask still queued.

    A bead id is this project's bookkeeping, and `_for_author` takes it out of register
    prose; the closing reply names the owning beads anyway, as the rule of 26 October
    2026 asks, so that what remains after the close has an owner the author can cite."""
    queued: list[str] = []
    named: set[str] = set()
    closing = issue["state"] == "open" and state.closeable
    for result in state.results:
        if result.settled:
            continue
        for entry in result.entries:
            record = register.results.get(entry.id)
            if record is None or entry.state != OPEN or entry.id in named:
                continue
            named.add(entry.id)
            line = f"{entry.id}: {_for_author(str(record.get('next_rung', '')))}"
            if closing and result.validation:
                line += f" Owned by {_and(f'`{bead}`' for bead in result.validation)}."
            queued.append(line)
    if closing:
        # An open evidence entry a result maps to without a register entry (#428's v1.2
        # obligations) has no next rung; its line says who owns it.
        for result in state.results:
            if result.settled or not result.validation:
                continue
            if any(entry.id.startswith("T-") for entry in result.entries):
                continue
            ids = [entry.id for entry in result.entries if entry.state == OPEN]
            ids = [ident for ident in ids if ident not in named]
            named.update(ids)
            if ids:
                owned = _and(f"`{bead}`" for bead in result.validation)
                queued.append(
                    f"{', '.join(ids)}: recorded as evidence, not yet confirmed here. "
                    f"Owned by {owned}."
                )
    queued.extend(
        str(ask["what"]) + (f" ({ask['note']})" if ask.get("note") else "")
        for ask in issue.get("asks", ())
        if ask["state"] == "queued"
    )
    return queued


Fetch = Callable[[str], Any]


_PER_PAGE = re.compile(r"[?&]per_page=(\d+)")
#: The largest page GitHub's REST API serves; a larger `per_page` is cut to it.
GITHUB_MAX_PER_PAGE = 100


def _gh_api(path: str) -> Any:
    shown = subprocess.run(("gh", "api", path), capture_output=True, text=True, check=True)
    return json.loads(shown.stdout)


def gh_fetch(path: str, api: Fetch = _gh_api) -> Any:
    """One read-only GitHub API path, every page, through the `gh` CLI.

    A listing is read page by page, by number, until a page comes back short. `gh api
    --paginate` follows the `Link` header instead, whose next page GitHub addresses as
    `repositories/{id}/...`, and a proxy that refuses numeric-id paths, as the agent
    session's did on 2026-10-05, then fails the whole read on the second request.

    The page size must be one GitHub serves, 1 to 100: a page of 100 under `per_page=250`
    would read as the short last page, and `per_page=0` as never short. A first page that
    is not a list is the answer itself, such as an error; a later one would lose the
    pages already read, and is refused with `ValueError`.
    """
    size = _PER_PAGE.search(path)
    if size is None:
        return api(path)
    per_page = int(size.group(1))
    if not 1 <= per_page <= GITHUB_MAX_PER_PAGE:
        raise ValueError(
            f"{path}: per_page={per_page}; GitHub serves 1 to {GITHUB_MAX_PER_PAGE} a page"
        )
    items: list[Any] = []
    for page in itertools.count(1):
        batch = api(f"{path}&page={page}")
        if not isinstance(batch, list):
            if page == 1:
                return batch
            raise ValueError(f"{path}: page {page} is not a list: {str(batch)[:200]}")
        items.extend(batch)
        if len(batch) < per_page:
            break
    return items


def _is_reply(comment: Mapped, owner: str, issue_author: str) -> bool:
    login = str((comment.get("user") or {}).get("login", ""))
    if login == owner:
        return True
    ends = str(comment.get("body") or "").rstrip().endswith(FOOTER_LINE)
    return ends and login != issue_author


def label_names(item: Mapped) -> set[str]:
    """The names of a live issue's labels, which the REST API gives as objects."""
    return {str(label.get("name", "")) for label in item.get("labels") or ()}


def reports_for_intake(issue: Mapped) -> bool:
    """Whether an entry's issue reports a new item for intake, and so carries `intake`.

    A `result-report` does by its kind. An entry of another kind does when it is marked
    `intake: true`, as a defect report with a counterexample or a method report is: its
    kind says what the record owes the author, not whether the issue goes through intake.
    """
    return issue["kind"] == RESULT_REPORT or bool(issue.get("intake"))


#: A run of register ids as a reply writes it: `T-102 to T-111`, or the two ends joined
#: by an en dash, an em dash or a hyphen.
_ID_RUN = re.compile(r"(?<![\w-])T-(\d{3})\s*(?:to|\u2013|\u2014|-)\s*T-(\d{3})(?![\w-])")


def _says(text: str, token: str) -> bool:
    """Whether `text` names `token` whole, or for a register id within a run of them:
    `T-124` is not in `T-1245`, nor `E-a` in `E-a-b`, since an id's own characters may
    not continue it on either side, and `T-121` is in `T-120 to T-123`."""
    if re.search(rf"(?<![\w-]){re.escape(token)}(?![\w-])", text):
        return True
    number = re.fullmatch(r"T-(\d{3})", token)
    return bool(number) and any(
        int(first) <= int(number[1]) <= int(last) for first, last in _ID_RUN.findall(text)
    )


def worded(issue: Mapped, register: Register) -> frozenset[str]:
    """The evidence ids a draft states only through their register entry: a report entry
    beside the register entry it reports, which `_shown` leaves out of the text because
    the register entry's word says it better. A reply that states such an entry states it
    in words, so its id need not appear. An id the register lacks is held as any other."""
    found: set[str] = set()
    for result in issue.get("results", ()):
        try:
            state = result_state(result, register)
        except KeyError:
            continue
        shown = {entry.id for entry in _shown(state, result)}
        found.update(entry.id for entry in state.entries if entry.id not in shown)
    return frozenset(found)


def unstated(
    reply: Mapped, body: str, said_in_words: frozenset[str] = frozenset()
) -> list[str]:
    """The ids and beads the record says a reply stated that its posted text does not
    name (#541): each `reported` item's id, as the reply wrote it (`as` where the entry
    has since been renumbered), and each bead in `beads`. Review A5 of #519 found the
    record could claim a reply stated an id it never did, which no check read. A run of
    register ids names each id in it, and an evidence id in `said_in_words` (`worded`)
    is stated by its register entry's word."""
    tokens = [
        str(item.get("as") or item["id"])
        for item in reply.get("reported", ())
        if "id" in item and item["id"] not in said_in_words
    ]
    tokens += [str(bead) for bead in reply.get("beads", ())]
    return [token for token in dict.fromkeys(tokens) if not _says(body, token)]


def block_labels(issue: Mapped, item: Mapped) -> list[str]:
    """Where an issue's live `blocked:` labels differ from its record: an open issue's
    `blocked` names the one label it carries, and any other, or any on a closed issue, is
    not the record's. The coordinator applies the labels the record names."""
    number = issue["number"]
    block = issue.get("blocked")
    wanted = (
        {f"{BLOCKED_LABEL}{block['type']}"} if block and issue["state"] == "open" else set()
    )
    live = {name for name in label_names(item) if name.startswith(BLOCKED_LABEL)}
    return [
        *(
            f"#{number} lacks the `{name}` label its `blocked` names"
            for name in sorted(wanted - live)
        ),
        *(
            f"#{number} carries `{name}`, which its record does not name"
            for name in sorted(live - wanted)
        ),
    ]


def _ask_sources(issue: Mapped, comments: Sequence[Mapped]) -> list[str]:
    """Each ask that cites a comment as its `source` cites one the issue's author wrote,
    not a reply posted for this project (P2: an ask is the author's)."""
    number = issue["number"]
    by_url = {_issue_url(str(comment["html_url"])): comment for comment in comments}
    found: list[str] = []
    for ask in issue.get("asks", ()):
        source = str(ask.get("source") or "")
        if not source.startswith("https://"):
            continue
        comment = by_url.get(source)
        if comment is None:
            found.append(f"#{number}: the ask {ask['what']!r} cites {source}, not on the issue")
            continue
        login = str((comment.get("user") or {}).get("login", ""))
        signed = str(comment.get("body") or "").rstrip().endswith(FOOTER_LINE)
        if login != str(issue["author"]) or signed:
            found.append(
                f"#{number}: the ask {ask['what']!r} cites {source}, which is not the "
                f"author's own comment ({login}{', a reply' if signed else ''})"
            )
    return found


def _issue_url(url: str) -> str:
    """A comment's address in the form the record writes: GitHub gives a pull request's
    comments as `/pull/N#issuecomment-…`, and the record as `/issues/N#…`, which GitHub
    serves too."""
    return re.sub(r"/pull/(\d+)#issuecomment-", r"/issues/\1#issuecomment-", url)


def compare_github(
    record: Mapped, fetch: Fetch = gh_fetch, register: Register | None = None
) -> list[str]:
    """Where the live issues differ from the record: issues, states, replies, comments.

    A pull request is compared only where the record holds it, as it holds PR #574, which
    reports results; any other pull request is not a request.

    An entry that reports a new item for intake (`reports_for_intake`), open or closed, is
    listed when its live labels lack `intake` (`result-import.md`, stage 0).

    A comment that is not a reply is unread when it was created after the entry's
    `read_through`, or created on or before it and edited after it: `read_through` is a
    creation time, so an edit to a comment it covers is content the record has not read.
    Hosono's #485 review linked a new verifier mode that way on 12 October, nine hours
    after posting and after the record had read the comment.

    A recorded reply's text must name every id and bead the record says it stated
    (`unstated`, #541), but for a report entry a draft states in its register entry's
    words, which `register` decides and without it is held too (`worded`); an open
    issue's live `blocked:` labels must be the one its
    `blocked` names (`block_labels`); and an ask that cites a comment must cite one its
    author wrote (`_ask_sources`).
    """
    repository, owner = str(record["repository"]), str(record["owner"])
    differences: list[str] = []
    recorded = {issue["number"]: issue for issue in record["issues"]}
    live = [
        item
        for item in fetch(f"repos/{repository}/issues?state=all&per_page=100")
        if "pull_request" not in item or item["number"] in recorded
    ]
    differences.extend(
        f"#{item['number']} is not in the record: {item['title']}"
        for item in live
        if item["number"] not in recorded
    )
    by_number = {item["number"]: item for item in live}
    for number, issue in recorded.items():
        item = by_number.get(number)
        if item is None:
            differences.append(f"#{number} is in the record and not on {repository}")
            continue
        if item["state"] != issue["state"]:
            differences.append(f"#{number} is {item['state']} there and {issue['state']} here")
        if reports_for_intake(issue) and INTAKE_LABEL not in label_names(item):
            differences.append(
                f"#{number} reports an item for intake without the `{INTAKE_LABEL}` label"
            )
        differences.extend(block_labels(issue, item))
        comments = fetch(f"repos/{repository}/issues/{number}/comments?per_page=100")
        recorded_replies = {str(reply["url"]): reply for reply in issue.get("replies", ())}
        in_words = worded(issue, register) if register is not None else frozenset()
        urls = set(recorded_replies)
        author = str(issue["author"])
        live_replies = set()
        read_through = str(issue["read_through"])
        for comment in comments:
            url = _issue_url(str(comment["html_url"]))
            created = str(comment["created_at"])
            edited = str(comment.get("updated_at") or created)
            if _is_reply(comment, owner, author):
                live_replies.add(url)
                if url not in urls:
                    differences.append(
                        f"#{number}: reply missing from the record: {url} "
                        f"({comment['user']['login']}, {created[:10]})"
                    )
                    continue
                body = str(comment.get("body") or "")
                missing = unstated(recorded_replies[url], body, in_words)
                if missing:
                    differences.append(
                        f"#{number}: reply {url} is recorded as stating {', '.join(missing)}, "
                        "which its text does not name"
                    )
            elif created > read_through:
                differences.append(
                    f"#{number}: unread comment {url} ({comment['user']['login']}, {created})"
                )
            elif edited > read_through:
                differences.append(
                    f"#{number}: unread comment {url} ({comment['user']['login']}, "
                    f"{created}, edited {edited})"
                )
        differences.extend(
            f"#{number}: recorded reply not on the issue: {url}"
            for url in sorted(urls - live_replies)
        )
        differences.extend(_ask_sources(issue, comments))
    return differences


def _draft_mode(record: Mapped, register: Register, number: int) -> int:
    issue = next((i for i in record["issues"] if i["number"] == number), None)
    if issue is None:
        print(f"issue #{number} is not in the record", file=sys.stderr)
        return 2
    hold = held(issue)
    if hold is not None:
        print(
            f"refusing to draft: #{number} is {hold_text(hold)}, so no pass posts on it "
            "or closes it (campaign/result-import.md, Close an Answered Issue). "
            f"{hold['note']}",
            file=sys.stderr,
        )
        return 2
    if not head_on_main():
        print(
            "refusing to draft: HEAD is not contained in origin/main. A T-NNN is "
            "provisional until it merges, and a reply links only to main; fetch and "
            "draft from main.",
            file=sys.stderr,
        )
        return 2
    print(draft(issue, register, str(record["repository"])))
    return 0


def _github_mode(record: Mapped, register: Register) -> int:
    differences = compare_github(record, register=register)
    for difference in differences:
        print(difference)
    print(f"{len(differences)} difference(s) between the record and {record['repository']}")
    return 1 if differences else 0


def _gate_mode(record: Mapped, register: Register) -> int:
    issues = record["issues"]
    print(
        f"result requests: {len(issues)} issues, "
        f"{sum(issue['state'] == 'open' for issue in issues)} open; every id resolves"
    )
    print("\n".join(summary_lines(record, register)))
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n", 1)[0])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--report", action="store_true", help="a table for each issue")
    mode.add_argument("--backlog", action="store_true", help="entries below V3 or C3")
    mode.add_argument(
        "--pending", action="store_true", help="pending reviews and their tracking issues"
    )
    mode.add_argument("--draft", type=int, metavar="N", help="a status comment for issue N")
    mode.add_argument("--github", action="store_true", help="compare with the live issues")
    parser.add_argument("--record", type=Path, default=RECORD, help=argparse.SUPPRESS)
    options = parser.parse_args(argv)
    record = load_record(options.record)
    # The modes that judge or draft replies in full compare positions, which read the
    # case records; the gate, the backlog and --github need none.
    full = options.report or options.pending or options.draft is not None
    register = load_register(positions=full)
    found = comment_cut_scalars(options.record.read_text(encoding="utf-8")) or problems(
        record, register
    )
    if found:
        print(
            f"result requests: {len(found)} problem(s) in {options.record.name}",
            file=sys.stderr,
        )
        for problem in found:
            print(f"  {problem}", file=sys.stderr)
        return 1
    if options.report:
        on_main = ids_on_main(
            ("packing/frontier/results.yaml", "packing/frontier/evidence.yaml")
        )
        print("\n".join(report(record, register, on_main)))
    elif options.backlog:
        print("\n".join(backlog(record, register)))
    elif options.pending:
        # The record index reads every case record, so only this mode loads it.
        from devtools.profile_records import load_record_index  # noqa: PLC0415

        print("\n".join(pending(record, register, load_record_index().unresolved)))
    elif options.draft is not None:
        return _draft_mode(record, register, options.draft)
    elif options.github:
        return _github_mode(record, register)
    else:
        return _gate_mode(record, register)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
