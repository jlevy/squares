"""The result requests record joins each issue to the register; the tool says what each is owed.

`devtools.check_requests` derives each reported result's state, whether a reply is due
and whether the issue can be closed from `campaign/result-requests.yaml` and the
register, and stores none of it. These hold the live record to its schema and ids, each
derivation to a synthetic register, the draft to its footer and its refusal off `main`,
and the GitHub comparison to a recorded fetch.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Mapping
from types import SimpleNamespace
from typing import Any

import pytest
import yaml

from devtools import check_requests
from devtools.check_requests import (
    CONFIRMED,
    DEFECT,
    FOOTER,
    OPEN,
    QUEUED,
    REFUTED,
    Register,
)

Record = dict[str, Any]
URL = "https://github.com/owner/repo/issues/7#issuecomment-{}"
#: A label as GitHub's REST API returns it on an issue.
INTAKE = {"id": 1, "name": "intake", "color": "0e8a16"}


def result_entry(
    rid: str, verification: str, confirmation: str, *evidence: str, **more: Any
) -> Record:
    return {
        "id": rid,
        "verification": verification,
        "confirmation": confirmation,
        "evidence": list(evidence),
        "next_rung": f"{rid}'s next rung (think-abcd).",
        **more,
    }


REGISTER = Register(
    results={
        "T-001": result_entry("T-001", "V3", "C3", "E-replay"),
        "T-002": result_entry("T-002", "V0", "C1", "E-report"),
        "T-003": result_entry("T-003", "V3", "C1", "E-defect"),
        "T-004": result_entry(
            "T-004",
            "V3",
            "C3",
            "E-replay",
            reviews=[{"path": "docs/r.md", "date": "2026-10-01", "verdict": "refuted"}],
        ),
        "T-005": result_entry(
            "T-005",
            "V0",
            "C0",
            "E-report",
            activity={
                "state": "in-analysis",
                "what": "a replay",
                "since": "2026-10-01",
                "link": "think-abcd",
            },
        ),
    },
    evidence={
        "E-report": {
            "origin": "external",
            "assurance": "reported",
            "replay_status": "not-attempted",
        },
        "E-replay": {
            "origin": "replayed-here",
            "performed_by": "repository",
            "assurance": "verified",
            "replay_status": "passed",
            "relationship_to_generator": "same-implementation",
            "verifiers": ["V-zmx2"],
        },
        "E-defect": {
            "origin": "external",
            "assurance": "verified",
            "external_review": {"state": "defect-found", "date": "2026-10-01"},
        },
    },
    verifiers={"V-zmx2": "zmx2", "V-sqpack": "sqpack.fractional"},
)


def issue(**over: Any) -> Record:
    base: Record = {
        "number": 7,
        "title": "A request",
        "author": "someone",
        "opened": "2026-10-01",
        "state": "open",
        "kind": "result-report",
        "triage": "done",
        "summary": "It reports a bound.",
        "read_through": "2026-10-01T00:00:00Z",
        "results": [{"key": "bound", "claim": "s(9) >= 3", "register": ["T-001"]}],
        "beads": ["think-abcd"],
        "answer_bead": "think-efgh",
        "replies": [],
        "close_when": "T-001 is confirmed.",
    }
    base.update(over)
    return base


def record(*issues: Record) -> Record:
    return {
        "softschema": {
            "contract": "packing.squares:ResultRequests/v1",
            "schema": "schemas/result-requests.schema.yaml",
            "status": "enforced",
        },
        "repository": "owner/repo",
        "owner": "owner",
        "last_reviewed": "2026-10-02",
        "issues": list(issues) or [issue()],
    }


def reply(number: int, date: str = "2026-10-02", **over: Any) -> Record:
    return {
        "url": URL.format(number),
        "date": date,
        "by": "owner",
        "kind": "import",
        "reported": [],
        **over,
    }


def test_the_live_record_holds_its_schema_and_every_id_it_names_exists(
    capsys: pytest.CaptureFixture[str],
) -> None:
    live = check_requests.load_record()
    assert check_requests.problems(live, check_requests.load_register()) == []
    assert check_requests.main([]) == 0
    assert "every id resolves" in capsys.readouterr().out


def test_a_value_an_unquoted_hash_cuts_short_is_refused(
    tmp_path: Any, capsys: pytest.CaptureFixture[str]
) -> None:
    """#684's summary once read only up to ``#``: YAML took the rest for a comment."""
    live = check_requests.RECORD.read_text(encoding="utf-8")
    assert check_requests.comment_cut_scalars(live) == []
    sample = (
        "issues: # a comment after a key is not a value's\n"
        "- summary: the 18 October ledger after #678 records it\n"
        "  quoted: 'a #1'\n"
    )
    assert check_requests.comment_cut_scalars(sample) == [
        (
            "line 2: 'the 18 October ledger after' is cut short by '#678 records it'; "
            "quote the whole value"
        )
    ]
    cut = tmp_path / "result-requests.yaml"
    cut.write_text(sample, encoding="utf-8")
    assert check_requests.main(["--record", str(cut)]) == 1
    assert "cut short by '#678 records it'" in capsys.readouterr().err


def test_the_live_record_has_one_entry_an_issue_and_names_its_answer_bead() -> None:
    live = check_requests.load_record()
    numbers = [entry["number"] for entry in live["issues"]]
    assert len(numbers) == len(set(numbers))
    assert {170, 227, 238, 247, 256, 279, 280, 281, 282, 294, 295, 296, 308} <= set(numbers)
    assert all(entry["answer_bead"].startswith("think-") for entry in live["issues"])


@pytest.mark.parametrize(
    ("mutate", "expected"),
    [
        (
            lambda r: r["issues"][0]["results"][0].update(register=["T-999"]),
            "T-999 is not in results.yaml",
        ),
        (
            lambda r: r["issues"][0]["results"][0].update(evidence=["E-none"]),
            "E-none is not in evidence.yaml",
        ),
        (
            lambda r: r["issues"][0]["replies"].append(
                reply(1) | {"url": "https://github.com/owner/repo/issues/8#issuecomment-1"}
            ),
            "is not a comment on this issue",
        ),
        (
            lambda r: r["issues"][0]["replies"].append(
                reply(1, reported=[{"result": "bound", "id": "T-002"}])
            ),
            "record a renumbered id as `as`",
        ),
        (
            lambda r: r["issues"][0]["replies"].append(
                reply(1, reported=[{"result": "other"}])
            ),
            "unknown result 'other'",
        ),
        (
            lambda r: r["issues"][0]["replies"].extend(
                [reply(1, "2026-10-03"), reply(2, "2026-10-02")]
            ),
            "dated before the one above it",
        ),
        (
            lambda r: r["issues"][0]["replies"].append(reply(1, corrects=[URL.format(9)])),
            "which is not an earlier reply here",
        ),
        (
            lambda r: r["issues"].append(copy.deepcopy(r["issues"][0])),
            "issue #7 is recorded twice",
        ),
        (lambda r: r["issues"][0].update(state="closed"), "closed"),
        (lambda r: r["issues"][0].update(answer_bead="other-1234"), "answer_bead"),
        (
            lambda r: r["issues"][0].update(intake=True),
            'issues/0: {"required":["intake"]} is not allowed',
        ),
        (
            lambda r: r["issues"][0].update(kind="other", intake=False),
            "issues/0/intake: true was expected",
        ),
        # A queued result or ask is work the answer bead does not own (think-du1e).
        (
            lambda r: r["issues"][0]["results"].append(
                {"key": "later", "claim": "c", "not_registered": "later", "queued": True}
            ),
            'issues/0/results/1: "bead" is a required property',
        ),
        (
            lambda r: r["issues"][0].update(asks=[{"what": "a fix", "state": "queued"}]),
            'issues/0/asks/0: "bead" is a required property',
        ),
    ],
)
def test_the_check_refuses_an_unknown_id_a_misplaced_reply_and_a_broken_schema(
    mutate: Any, expected: str
) -> None:
    broken = record(issue())
    mutate(broken)
    found = check_requests.problems(broken, REGISTER)
    assert any(expected in problem for problem in found), found


def test_a_result_is_confirmed_at_v3_c3_and_open_below_it() -> None:
    confirmed = check_requests.result_state(
        {"key": "a", "claim": "c", "register": ["T-001"]}, REGISTER
    )
    assert (confirmed.state, confirmed.settled) == (CONFIRMED, True)
    reviewed = check_requests.result_state(
        {"key": "a", "claim": "c", "register": ["T-002"]}, REGISTER
    )
    assert (reviewed.state, reviewed.settled) == (OPEN, False)
    both = check_requests.result_state(
        {"key": "a", "claim": "c", "register": ["T-001", "T-002"]}, REGISTER
    )
    assert both.state == OPEN


def test_a_defect_or_refutation_decides_a_result_and_settles_only_a_refutation() -> None:
    defect = check_requests.result_state(
        {"key": "a", "claim": "c", "register": ["T-003"]}, REGISTER
    )
    assert (defect.state, defect.settled) == (DEFECT, False)
    refuted = check_requests.result_state(
        {"key": "a", "claim": "c", "register": ["T-004"]}, REGISTER
    )
    assert (refuted.state, refuted.settled) == (REFUTED, True)


def test_a_reported_defect_is_settled_when_the_record_holds_it() -> None:
    held = {"key": "a", "claim": "c", "evidence": ["E-defect"], "defect": True}
    assert check_requests.result_state(held, REGISTER).settled
    unheld = {"key": "a", "claim": "c", "register": ["T-002"], "defect": True}
    assert not check_requests.result_state(unheld, REGISTER).settled


def test_a_report_entry_beside_a_confirmed_register_entry_does_not_hold_it_open() -> None:
    beside = {"key": "a", "claim": "c", "register": ["T-001"], "evidence": ["E-report"]}
    assert check_requests.result_state(beside, REGISTER).state == CONFIRMED
    evidence_only = {"key": "a", "claim": "c", "evidence": ["E-replay"]}
    assert check_requests.result_state(evidence_only, REGISTER).state == CONFIRMED


def test_a_passing_sample_is_never_called_confirmed() -> None:
    sample = {
        **REGISTER.evidence["E-replay"],
        "independence": {
            "coverage": {"extent": "sample", "unit": "region records", "checked": 2, "of": 136}
        },
    }
    register = Register(
        results=REGISTER.results,
        evidence={**REGISTER.evidence, "E-sample": sample},
        verifiers=REGISTER.verifiers,
    )
    entry = check_requests.entry_state("E-sample", register)
    assert entry.state == OPEN
    assert entry.why == "a sample, 2 of 136 region records, replayed here"
    words = check_requests._plain(entry, None, register)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert "confirmed here" not in words
    assert "confirms nothing beyond them" in words
    only = {"key": "a", "claim": "c", "evidence": ["E-sample"]}
    assert check_requests.result_state(only, register).state != CONFIRMED
    assert check_requests.entry_state("E-replay", register).state == CONFIRMED


def test_a_draft_names_what_a_sample_beside_its_register_entry_checked() -> None:
    sample = {
        **REGISTER.evidence["E-replay"],
        "independence": {
            "coverage": {"extent": "sample", "unit": "region records", "checked": 2, "of": 136}
        },
    }
    reviewed = {**sample, "external_review": {"state": "informally-verified"}}
    malformed = {**REGISTER.evidence["E-replay"], "independence": {"coverage": "some"}}
    register = Register(
        results=REGISTER.results,
        evidence={
            **REGISTER.evidence,
            "E-sample": sample,
            "E-read": reviewed,
            "E-odd": malformed,
        },
        verifiers=REGISTER.verifiers,
    )
    beside = issue(
        results=[
            {
                "key": "bound",
                "claim": "s(9) >= 3",
                "register": ["T-002"],
                "evidence": ["E-sample"],
            }
        ]
    )
    text = check_requests.draft(beside, register, "owner/repo")
    assert "E-sample" in text
    assert "a sample, 2 of 136 region records, replayed here" in text
    assert "confirmed here" not in text
    read = check_requests.entry_state("E-read", register)
    assert (read.state, read.status) == (OPEN, "reviewed")
    odd = check_requests.entry_state("E-odd", register)
    assert (odd.state, odd.why) == (OPEN, "a sample replayed here")


def test_a_result_not_registered_is_settled_unless_it_is_queued() -> None:
    queued = {"key": "a", "claim": "c", "not_registered": "later", "queued": True}
    assert (
        check_requests.result_state(queued, REGISTER).state,
        check_requests.result_state(queued, REGISTER).settled,
    ) == (QUEUED, False)
    declined = {"key": "a", "claim": "c", "not_registered": "below the bound", "queued": False}
    assert check_requests.result_state(declined, REGISTER).settled


def due(entry: Record) -> list[str]:
    return list(check_requests.issue_state(entry, REGISTER).replies_due)


def test_an_issue_with_no_reply_is_owed_an_acknowledgement_and_the_import() -> None:
    reasons = due(issue())
    assert reasons[0].startswith("an acknowledgement")
    assert any(
        "T-001 at V3/C3" in reason and "no reply has said so" in reason for reason in reasons
    )


def test_a_pending_triage_is_owed_only_the_acknowledgement() -> None:
    assert due(issue(triage="pending", results=[])) == [
        "an acknowledgement, once triage has mapped the claims"
    ]


def test_a_reply_that_states_the_current_state_leaves_nothing_due() -> None:
    said = [
        {
            "result": "bound",
            "id": "T-001",
            "verification": "V3",
            "confirmation": "C3",
            "status": "confirmed",
        }
    ]
    assert due(issue(replies=[reply(1, reported=said)])) == []


def test_a_moved_rung_a_renumbered_id_and_an_unnamed_entry_are_each_due() -> None:
    said = [
        {
            "result": "bound",
            "id": "T-001",
            "as": "T-058",
            "verification": "V4",
            "confirmation": "C4",
        }
    ]
    reasons = due(issue(replies=[reply(1, reported=said)]))
    assert any("named T-001 as T-058" in reason for reason in reasons)
    assert any("stated T-001 at V4/C4; it is now V3/C3" in reason for reason in reasons)
    acknowledged = due(issue(replies=[reply(1, reported=[{"result": "bound"}])]))
    assert acknowledged == ["bound: T-001 at V3/C3: confirmed, and no reply has named it"]


def test_each_entry_is_held_to_the_last_reply_that_named_it() -> None:
    """The rule `campaign/result-import.md` states: an entry is due when it has moved
    since the last reply that spoke of it, not since the last reply that spoke of its
    result. On 12 October the final comments on eleven issues named each register entry
    and its rungs but not the two evidence ids that day's confirmations had named at the
    status they still hold, and read result by result each id made a reply due on a
    closed issue. An entry no reply has named, as #238's evidence was after its final
    reply of 3 October, is still due, and so is one that moved after it was named."""
    mapped = {
        "key": "bound",
        "claim": "s(9) >= 3",
        "register": ["T-001"],
        "evidence": ["E-report", "E-replay"],
    }
    register_entry = {
        "result": "bound",
        "id": "T-001",
        "verification": "V3",
        "confirmation": "C3",
        "status": "confirmed",
    }

    def confirmation(replay_status: str) -> Record:
        return reply(
            1,
            "2026-10-02",
            kind="confirmation",
            reported=[
                register_entry,
                {"result": "bound", "id": "E-report", "status": "recorded"},
                {"result": "bound", "id": "E-replay", "status": replay_status},
            ],
        )

    final = reply(2, "2026-10-03", kind="final", reported=[register_entry])
    acknowledged = reply(3, "2026-10-04", kind="other", reported=[{"result": "bound"}])
    held = issue(results=[mapped], replies=[confirmation("confirmed"), final])
    assert due(held) == []
    assert due(issue(results=[mapped], replies=[*held["replies"], acknowledged])) == []
    assert (
        check_requests.corrections(held, check_requests.issue_state(held, REGISTER).results)
        == []
    )

    moved = issue(results=[mapped], replies=[confirmation("reviewed"), final])
    assert due(moved) == [
        "bound: the reply of 2026-10-02 stated E-replay at reviewed; it is now confirmed"
    ]
    text = check_requests.draft(moved, REGISTER, "owner/repo")
    assert (
        "- The reply of 2026-10-02 gave E-replay as reviewed; it now reads confirmed." in text
    )

    never = issue(results=[mapped], replies=[final])
    # A report entry beside its register entry is stated by the register entry's word
    # (`_shown`, think-3lgp), so only the unmentioned confirming replay stays due.
    assert due(never) == [
        "bound: E-replay (verified, replayed-here): confirmed, and no reply has named it",
    ]

    # Regression for think-3lgp (#1194, #1198): once a reply names the register entry
    # and confirming replay (everything `--draft` emits), an open reported evidence entry
    # beside the register entry does not keep a reply perpetually due.
    draft_covered = issue(
        results=[mapped],
        replies=[
            reply(
                2,
                "2026-10-03",
                kind="final",
                reported=[
                    register_entry,
                    {"result": "bound", "id": "E-replay", "status": "confirmed"},
                ],
            )
        ],
    )
    assert due(draft_covered) == []
    # Without a register entry, an open reported evidence entry is still shown and due.
    evidence_only = {"key": "bound", "claim": "s(9) >= 3", "evidence": ["E-report"]}
    unregistered = issue(
        results=[evidence_only],
        replies=[
            reply(1, "2026-10-02", kind="acknowledgement", reported=[{"result": "bound"}])
        ],
    )
    assert due(unregistered) == [
        "bound: E-report (reported, external): open, and no reply has named it",
    ]

    # The last naming holds, not the first: an entry named at an older state and later
    # at its current one is not due.
    early = {**register_entry, "verification": "V2", "confirmation": "C2", "status": "recorded"}
    renamed = issue(
        replies=[
            reply(1, "2026-10-02", reported=[early]),
            reply(2, "2026-10-03", reported=[register_entry]),
            reply(3, "2026-10-04", reported=[{"result": "bound"}]),
        ]
    )
    assert due(renamed) == [], "the last naming holds, not the first"

    # An entry is held under its result: naming it under another result that maps the
    # same id does not settle it here.
    both = [
        {"key": "bound", "claim": "s(9) >= 3", "register": ["T-001"]},
        {"key": "other", "claim": "s(9) <= 3", "register": ["T-001"]},
    ]
    elsewhere = issue(
        results=both,
        replies=[
            reply(1, reported=[{**register_entry, "result": "other"}]),
            reply(2, "2026-10-03", reported=[{"result": "bound"}]),
        ],
    )
    assert due(elsewhere) == ["bound: T-001 at V3/C3: confirmed, and no reply has named it"]

    # A bare naming states nothing to compare, so nothing later overtakes it, and a later
    # mention of the result does not re-raise it (#541 tracks requiring the fields).
    bare = issue(
        replies=[
            reply(1, "2026-10-02", reported=[{"result": "bound", "id": "T-001"}]),
            reply(2, "2026-10-03", reported=[{"result": "bound"}]),
        ]
    )
    assert due(bare) == []


def test_each_field_is_held_to_the_last_reply_that_stated_it() -> None:
    """A reply that names an entry and states no rung or status leaves the earlier
    statement standing. On 12 October the follow-ups on #438, #488 and #489 named T-127,
    T-140 and T-141 in passing, after the final replies had stated each at V3/C3. Held to
    the last naming, a later move of any of them raised no reply (#558's review, A2)."""
    full = {
        "result": "bound",
        "id": "T-001",
        "verification": "V3",
        "confirmation": "C3",
        "status": "confirmed",
    }
    bare = {"result": "bound", "id": "T-001"}
    named = issue(
        replies=[
            reply(1, "2026-10-02", kind="final", reported=[full]),
            reply(2, "2026-10-03", kind="follow-up", reported=[bare]),
        ]
    )
    assert due(named) == [], "nothing has moved"

    at_c4 = Register(
        results={**REGISTER.results, "T-001": result_entry("T-001", "V3", "C4", "E-replay")},
        evidence=REGISTER.evidence,
        verifiers=REGISTER.verifiers,
    )
    state = check_requests.issue_state(named, at_c4)
    assert list(state.replies_due) == [
        (
            "bound: the reply of 2026-10-02 stated T-001 at V3/C3, confirmed; "
            "it is now V3/C4, confirmed"
        )
    ]
    assert check_requests.corrections(named, state.results) == [
        "The reply of 2026-10-02 gave T-001 as V3/C3, confirmed; it now reads V3/C4, confirmed."
    ]

    # Field by field: a later reply that states only the status takes over the status,
    # and the rungs are still held to the reply that stated them.
    restated = issue(
        replies=[
            *named["replies"],
            reply(3, "2026-10-04", reported=[{**bare, "status": "confirmed"}]),
        ]
    )
    assert list(check_requests.issue_state(restated, at_c4).replies_due) == [
        "bound: the reply of 2026-10-02 stated T-001 at V3/C3; it is now V3/C4"
    ]

    # A later reply that states the moved rungs settles them.
    caught_up = issue(
        replies=[
            *named["replies"],
            reply(3, "2026-10-04", reported=[{**full, "confirmation": "C4"}]),
        ]
    )
    assert list(check_requests.issue_state(caught_up, at_c4).replies_due) == []


#: The register with T-001 moved to V3/C4, which reads confirmed.
AT_C4 = Register(
    results={**REGISTER.results, "T-001": result_entry("T-001", "V3", "C4", "E-replay")},
    evidence=REGISTER.evidence,
    verifiers=REGISTER.verifiers,
)


#: A full statement of an entry below its current rungs.
V2_C2_RECORDED = {"verification": "V2", "confirmation": "C2", "status": "recorded"}


def _named(**fields: str) -> Record:
    """A reply's item naming T-001 under `bound`, with the fields it states."""
    return {"result": "bound", "id": "T-001", **fields}


def test_each_reply_whose_statement_has_moved_is_its_own_reason_oldest_first() -> None:
    """Two replies' statements have moved: a full statement at V2/C2, recorded, and a later
    reply that restated only the status, as reviewed. Each is its own reason, in the
    record's order, in `replies_due` and in the draft's corrections alike: neither is
    dropped, and the older comes first (#597's review, A2)."""
    moved = issue(
        replies=[
            reply(1, "2026-10-02", reported=[_named(**V2_C2_RECORDED)]),
            reply(2, "2026-10-04", reported=[_named(status="reviewed")]),
        ]
    )
    state = check_requests.issue_state(moved, AT_C4)
    assert list(state.replies_due) == [
        "bound: the reply of 2026-10-02 stated T-001 at V2/C2; it is now V3/C4",
        "bound: the reply of 2026-10-04 stated T-001 at reviewed; it is now confirmed",
    ]
    assert check_requests.corrections(moved, state.results) == [
        "The reply of 2026-10-02 gave T-001 as V2/C2; it now reads V3/C4.",
        "The reply of 2026-10-04 gave T-001 as reviewed; it now reads confirmed.",
    ]


def test_two_replies_of_one_day_are_each_quoted_for_what_it_stated() -> None:
    """The review's reproduction: a confirmation of 2 October states V3/C3, confirmed, and
    the final reply that day restates only the status, as reviewed. Grouped by date, the
    two were quoted as one reply that stated "V3/C3, reviewed", which neither said, and
    "the reply of 2026-10-02" could be either. Each is now quoted for its own statement and
    named by its kind; two replies of one day and one kind are named by their address
    (#597's review, A1)."""
    full = _named(verification="V3", confirmation="C3", status="confirmed")
    same_day = issue(
        replies=[
            reply(1, "2026-10-02", kind="confirmation", reported=[full]),
            reply(2, "2026-10-02", kind="final", reported=[_named(status="reviewed")]),
        ]
    )
    state = check_requests.issue_state(same_day, AT_C4)
    assert list(state.replies_due) == [
        "bound: the confirmation reply of 2026-10-02 stated T-001 at V3/C3; it is now V3/C4",
        "bound: the final reply of 2026-10-02 stated T-001 at reviewed; it is now confirmed",
    ]
    assert check_requests.corrections(same_day, state.results) == [
        "The confirmation reply of 2026-10-02 gave T-001 as V3/C3; it now reads V3/C4.",
        "The final reply of 2026-10-02 gave T-001 as reviewed; it now reads confirmed.",
    ]
    assert not any("V3/C3, reviewed" in reason for reason in state.replies_due)

    twins = issue(
        replies=[
            reply(1, "2026-10-02", kind="final", reported=[full]),
            reply(2, "2026-10-02", kind="final", reported=[_named(status="reviewed")]),
        ]
    )
    assert list(check_requests.issue_state(twins, AT_C4).replies_due) == [
        (
            f"bound: the reply of 2026-10-02 ({URL.format(1)}) stated T-001 at V3/C3; "
            "it is now V3/C4"
        ),
        (
            f"bound: the reply of 2026-10-02 ({URL.format(2)}) stated T-001 at reviewed; "
            "it is now confirmed"
        ),
    ]


def test_an_outdated_statement_is_due_until_a_later_reply_corrects_it() -> None:
    said = [{"result": "bound", "id": "T-001", "verification": "V3", "confirmation": "C3"}]
    first = reply(1, "2026-10-01", reported=said, outdated=["a link into a branch"])
    assert due(issue(replies=[first])) == [
        "a follow-up: the reply of 2026-10-01 said a link into a branch"
    ]
    unrelated = reply(2, "2026-10-02")
    assert len(due(issue(replies=[first, unrelated]))) == 1
    fixed = reply(2, "2026-10-02", corrects=[URL.format(1)])
    assert due(issue(replies=[first, fixed])) == []


def test_closeable_needs_every_result_settled_triage_done_and_no_ask_queued() -> None:
    assert check_requests.issue_state(issue(), REGISTER).closeable
    asked = issue(asks=[{"what": "change the text", "state": "queued"}])
    state = check_requests.issue_state(asked, REGISTER)
    assert not state.closeable
    assert state.blockers == ("asked: change the text",)
    assert not check_requests.issue_state(issue(triage="pending"), REGISTER).closeable
    open_result = issue(results=[{"key": "b", "claim": "c", "register": ["T-002"]}])
    assert check_requests.issue_state(open_result, REGISTER).blockers == (
        "b is open, and no bead is named for what remains of its validation",
    )


def question(state: str = "awaiting", **over: Any) -> Record:
    return {
        "question": "Who made the submission behind the certificate?",
        "changes": "credit",
        "asked": URL.format(1),
        "state": state,
        **over,
    }


def asking(*questions: Record, **over: Any) -> Record:
    """A settled issue whose reply of 2 October asked the author `questions`."""
    return issue(replies=[reply(1)], awaiting_author=list(questions), **over)


def test_a_question_whose_answer_would_change_the_record_holds_the_issue_open() -> None:
    """The owner's instruction of 23 October 2026: a settled issue closes, and only a
    question to the author whose answer would change the record keeps it open."""
    assert check_requests.issue_state(asking(), REGISTER).closeable
    state = check_requests.issue_state(asking(question()), REGISTER)
    assert not state.closeable
    assert state.blockers == (
        "awaiting the author (credit): Who made the submission behind the certificate?",
    )
    answered = question("answered", answer=URL.format(2))
    withdrawn = question("withdrawn", note="The source's manifest settles it.")
    assert check_requests.issue_state(asking(answered, withdrawn), REGISTER).closeable
    assert check_requests.awaited(asking(answered, question(changes="lineage"))) == [
        question(changes="lineage")
    ]


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        (asking(question(asked=URL.format(9))), "which is not a reply recorded here"),
        (
            asking(
                question(
                    "answered", answer="https://github.com/owner/repo/issues/8#issuecomment-3"
                )
            ),
            "is not a comment on this issue",
        ),
        (
            asking(question(), state="closed", closed="2026-10-03"),
            "closed while a question awaits the author",
        ),
        (asking(question("answered")), '"answer" is a required property'),
        (asking(question("withdrawn")), '"note" is a required property'),
        (asking(question(changes="wording")), "awaiting_author/0/changes"),
    ],
)
def test_a_question_must_be_asked_in_a_recorded_reply_and_answered_on_its_issue(
    entry: Record, expected: str
) -> None:
    assert check_requests.problems(record(asking()), REGISTER) == []
    found = check_requests.problems(record(entry), REGISTER)
    assert any(expected in problem for problem in found), found


def test_an_awaited_question_is_marked_in_the_gate_the_report_and_the_draft() -> None:
    entry = asking(question(), question(changes="file", question="Which commit?"))
    (line,) = check_requests.summary_lines(record(entry), REGISTER)
    assert line.endswith("awaiting the author")
    assert "closeable" not in line
    section = "\n".join(check_requests.report(record(entry), REGISTER, None))
    assert "Questions to the author:" in section
    assert "- awaiting, the answer could falsify the record's file: Which commit?" in section
    assert "Closeable: no; awaiting the author (credit): Who made" in section
    text = check_requests.draft(entry, REGISTER, "owner/repo")
    assert "**Waiting on your answer.**" in text
    assert (
        f"- Which commit? ([asked]({URL.format(1)})) The answer would change which file "
        "or commit the record names." in text
    )
    assert "stays open while anything above is queued or waits on your answer" in text
    assert "closed with this comment" not in text
    settled = check_requests.draft(asking(question("withdrawn", note="n")), REGISTER, "o/r")
    assert "Waiting on your answer" not in settled
    assert "closed with this comment" in settled


HOLD = {
    "by": "owner",
    "basis": "recorded-reservation",
    "since": "2026-10-23",
    "beads": ["think-abcd"],
    "note": "Reserved for the owner (think-abcd).",
}
#: The block a held issue carries: the owner's word lifts both (`HELD_BLOCKS`).
REPLY = {"type": "owner-reply", "reason": "Held for the owner (think-abcd)."}


def _without(mapping: Record, key: str) -> Record:
    return {name: value for name, value in mapping.items() if name != key}


def test_an_issue_held_for_the_owner_is_never_closeable_and_is_marked_so() -> None:
    """Review A1 of #747: the reservation of #570 for the owner lived only in beads, and
    the closing step listed #570 for closing. A hold in the record blocks it; review B1
    has it say whether the owner's confirmation is still awaited."""
    entry = asking(held=HOLD)
    assert check_requests.issue_state(asking(), REGISTER).closeable
    state = check_requests.issue_state(entry, REGISTER)
    assert not state.closeable
    pending = "held for the owner since 2026-10-23, pending the owner's confirmation"
    assert state.blockers == (pending,)
    (line,) = check_requests.summary_lines(record(entry), REGISTER)
    assert line.endswith("held for the owner")
    assert "closeable" not in line
    section = "\n".join(check_requests.report(record(entry), REGISTER, None))
    assert (
        "Held for the owner since 2026-10-23, pending the owner's confirmation: post "
        "nothing and close nothing until the owner lifts the hold. Reserved for the owner "
        "(think-abcd)." in section
    )
    assert f"Closeable: no; {pending}." in section
    instructed = asking(held={**HOLD, "basis": "owner-instruction"})
    assert check_requests.issue_state(instructed, REGISTER).blockers == (
        "held for the owner since 2026-10-23",
    )


@pytest.mark.parametrize(
    ("hold", "expected"),
    [
        ({**HOLD, "by": "author"}, "held/by"),
        (_without(HOLD, "note"), '"note" is a required'),
        (_without(HOLD, "beads"), '"beads" is a required'),
        ({**HOLD, "beads": []}, "held/beads"),
        ({**HOLD, "basis": "the coordinator's guess"}, "held/basis"),
        ({**HOLD, "until": "2026-11-01"}, "Additional properties"),
    ],
)
def test_a_hold_is_for_the_owner_with_its_basis_date_beads_and_note(
    hold: Record, expected: str
) -> None:
    assert check_requests.problems(record(asking(held=HOLD, blocked=REPLY)), REGISTER) == []
    found = check_requests.problems(record(asking(held=hold, blocked=REPLY)), REGISTER)
    assert any(expected in problem for problem in found), found


#: A block as the record states one (`blocked`), by the owner's ruling it waits on.
DECISION = {
    "type": "owner-decision",
    "reason": "Whether the owner's ruling reaches these counts (think-abcd).",
}


@pytest.mark.parametrize("kind", check_requests.BLOCK_TYPES)
def test_an_open_issue_that_carries_a_block_is_never_closeable(kind: str) -> None:
    """think-u4bm: on 31 October `--report` listed #846 closeable while its entry carried
    `blocked: owner-decision` and its close_when waited on the owner's answer; a lane kept
    it open by hand. A block of any type says someone other than the pass must act before
    the issue moves, so it holds the issue open, and every output says so."""
    entry = asking(blocked={**DECISION, "type": kind})
    assert check_requests.problems(record(entry), REGISTER) == []
    assert check_requests.issue_state(asking(), REGISTER).closeable
    state = check_requests.issue_state(entry, REGISTER)
    assert not state.closeable
    blocker = f"blocked:{kind}: Whether the owner's ruling reaches these counts (think-abcd)"
    assert state.blockers == (blocker,)
    (line,) = check_requests.summary_lines(record(entry), REGISTER)
    assert line.endswith(f"blocked:{kind}")
    assert "closeable" not in line
    section = "\n".join(check_requests.report(record(entry), REGISTER, None))
    assert "| #7 | open | 1 of 1 | yes | no |" in section
    assert f"Closeable: no; {blocker}." in section
    text = check_requests.draft(entry, REGISTER, "owner/repo")
    assert "closed with this comment" not in text
    assert "This issue stays open while anything above is queued" in text


def test_a_close_condition_naming_an_owner_decision_holds_an_unblocked_issue_open() -> None:
    """think-u4bm: `close_when` is descriptive, but where it waits on the owner's decision
    or answer and no `blocked` records that, the report cannot tell a met decision from an
    unmet one, so the issue does not read closeable until the record says which: the
    block while the decision stands, or a close_when reworded once it is met. A decision
    in the past tense, or the owner posting a state, waits on nothing."""
    waiting = (
        "The reply on main says so, and the owner has answered think-abcd's question.",
        "The packet is on main, and the owner has decided on a sample or a full rebuild.",
        (
            "Both reports are on main, and the replay is either run or priced with an "
            "owner decision."
        ),
        "The owner's call: the open beads are closed or moved.",
        # Review A6 of #869: the passive forms the record also uses.
        "T-153 is on main, and the remaining replays are done or dispositioned by the owner.",
        "T-081 is confirmed, or its standing is settled by the owner.",
        "The reply is posted once the kind is decided by the owner.",
    )
    for text in waiting:
        state = check_requests.issue_state(asking(close_when=text), REGISTER)
        assert not state.closeable, text
        (blocker,) = state.blockers
        assert blocker.startswith(
            "held by close_when, which waits on an owner decision no `blocked` records ("
        ), text
        assert blocker.endswith(
            "): record `blocked: owner-decision` while it stands, or reword close_when "
            "once it is met"
        )
    blocked = check_requests.issue_state(
        asking(close_when=waiting[0], blocked=DECISION), REGISTER
    )
    assert blocked.blockers == (
        "blocked:owner-decision: Whether the owner's ruling reaches these counts (think-abcd)",
    )
    for text in (
        "The owner answered on 23 October that counts above 1024 are tracked.",
        (
            "The import and its disposition are on main and the owner has posted the "
            "resulting state."
        ),
        "T-001 is confirmed.",
    ):
        assert check_requests.issue_state(asking(close_when=text), REGISTER).closeable, text


def test_no_open_issue_in_the_live_record_reads_closeable_while_blocked() -> None:
    """An invariant over whatever blocks the record carries, so lifting one edits the
    record and fails no test."""
    register = check_requests.load_register()
    for issue in check_requests.load_record()["issues"]:
        if issue["state"] == "open" and issue.get("blocked"):
            assert not check_requests.issue_state(issue, register).closeable, issue["number"]


def test_a_closed_issue_cannot_carry_a_hold() -> None:
    closed = asking(held=HOLD, state="closed", closed="2026-10-24")
    found = check_requests.problems(record(closed), REGISTER)
    assert "#7: closed while held for the owner; remove the hold" in found


def test_the_draft_refuses_an_issue_held_for_the_owner(
    tmp_path: Any, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "requests.yaml"
    path.write_text(yaml.safe_dump(record(asking(held=HOLD, blocked=REPLY))), encoding="utf-8")
    monkeypatch.setattr(check_requests, "head_on_main", lambda: True)
    assert check_requests.main(["--record", str(path), "--draft", "7"]) == 2
    err = capsys.readouterr().err
    assert "refusing to draft: #7 is held for the owner since 2026-10-23" in err
    assert "Reserved for the owner (think-abcd)." in err
    path.write_text(yaml.safe_dump(record(asking())), encoding="utf-8")
    assert check_requests.main(["--record", str(path), "--draft", "7"]) == 0


def test_every_hold_in_the_live_record_is_on_an_open_issue_that_cannot_close() -> None:
    """Review B6 of #747: an invariant over whatever holds the record carries, so the
    owner lifting one edits the record and fails no test. Each names its beads and says
    in its note that no instruction in the owner's words is recorded unless one is."""
    register = check_requests.load_register()
    for issue in check_requests.load_record()["issues"]:
        hold = check_requests.held(issue)
        if hold is None:
            continue
        number = issue["number"]
        assert issue["state"] == "open", number
        assert not check_requests.issue_state(issue, register).closeable, number
        assert hold["beads"], number
        assert all(bead in str(hold["note"]) for bead in hold["beads"]), number
        if hold["basis"] == "recorded-reservation":
            assert "No instruction in the owner's own words is" in str(hold["note"]), number


@pytest.mark.parametrize(
    ("relation", "expected"),
    [
        (
            {"relationship_to_generator": "same-implementation", "verifiers": ["V-zmx2"]},
            "reproduced here with the author's own checker (zmx2)",
        ),
        (
            {
                "relationship_to_generator": "independent-implementation",
                "verifiers": ["V-sqpack", "V-zmx2"],
            },
            "re-verified here by an independent implementation (sqpack.fractional, zmx2)",
        ),
        (
            {"relationship_to_generator": "same-implementation"},
            "reproduced here with the author's own checker",
        ),
        (
            {
                "relationship_to_generator": "independent-implementation",
                "verifiers": ["V-gone"],
            },
            "re-verified here by an independent implementation",
        ),
        (
            {
                "relationship_to_generator": "same-implementation",
                "origin": "independently-external",
            },
            "reproduced by a third party with the author's own checker",
        ),
        (
            {"relationship_to_generator": "shared-components", "verifiers": ["V-sqpack"]},
            (
                "re-verified here using a checker that shares components with the generator "
                "(sqpack.fractional)"
            ),
        ),
        (
            {
                "relationship_to_generator": "shared-components",
                "origin": "independently-external",
            },
            (
                "re-verified by a third party using a checker that shares components "
                "with the generator"
            ),
        ),
        ({"relationship_to_generator": "unknown-historical"}, ""),
        ({}, ""),
    ],
)
def test_a_confirmation_says_whose_code_reproduced_it(
    relation: Mapping[str, Any], expected: str
) -> None:
    entry = {"origin": "replayed-here", **relation}
    assert check_requests.verifier_phrase(entry, REGISTER.verifiers) == expected


def test_verifier_names_come_from_the_verifiers_file_and_nothing_without_it(
    tmp_path: Any,
) -> None:
    assert check_requests.load_verifiers(tmp_path / "absent.yaml") == {}
    listed = tmp_path / "listed.yaml"
    listed.write_text(
        "verifiers:\n  - id: V-a\n    name: zmx2\n  - id: V-b\n", encoding="utf-8"
    )
    assert check_requests.load_verifiers(listed) == {"V-a": "zmx2", "V-b": "V-b"}
    mapped = tmp_path / "mapped.yaml"
    mapped.write_text("V-c:\n  program: zm_mixed.py\n", encoding="utf-8")
    assert check_requests.load_verifiers(mapped) == {"V-c": "zm_mixed.py"}


def test_an_exact_value_is_described_by_its_lower_half_and_not_by_the_grid() -> None:
    grid = {
        "claim": "upper-bound",
        "origin": "replayed-here",
        "performed_by": "repository",
        "replay_status": "passed",
        "relationship_to_generator": "independent-implementation",
    }
    lower = {**REGISTER.evidence["E-replay"], "claim": "lower-bound"}
    exact = Register(
        results={
            "T-001": result_entry("T-001", "V3", "C3", "E-lower", "E-grid", kind="optimality")
        },
        evidence={"E-lower": lower, "E-grid": grid},
        verifiers=REGISTER.verifiers,
    )
    assert check_requests.entry_state("T-001", exact).how == (
        "reproduced here with the author's own checker (zmx2)"
    )


def test_a_confirmation_without_the_relation_says_it_is_not_yet_recorded() -> None:
    bare = Register(
        results={"T-001": result_entry("T-001", "V3", "C3", "E-bare")},
        evidence={
            "E-bare": {
                "origin": "replayed-here",
                "performed_by": "repository",
                "replay_status": "passed",
            }
        },
    )
    assert (
        check_requests.entry_state("T-001", bare).how
        == "how it was re-verified is not yet recorded"
    )
    assert "not yet recorded" in check_requests.draft(issue(), bare, "owner/repo")


def test_shared_components_are_disclosed_in_a_confirmed_reply() -> None:
    shared = Register(
        results=REGISTER.results,
        evidence={
            **REGISTER.evidence,
            "E-replay": {
                **REGISTER.evidence["E-replay"],
                "relationship_to_generator": "shared-components",
            },
        },
        verifiers=REGISTER.verifiers,
    )
    text = check_requests.draft(issue(), shared, "owner/repo")
    assert (
        "re-verified here using a checker that shares components with the generator (zmx2)"
        in text
    )
    assert "not yet recorded" not in text
    assert "by an independent implementation" not in text


def test_the_draft_states_each_result_links_main_and_ends_in_the_footer() -> None:
    entry = issue(
        results=[
            {"key": "bound", "claim": "s(9) >= 3", "register": ["T-001"]},
            {"key": "open", "claim": "s(10) >= 3", "register": ["T-005"]},
            {
                "key": "later",
                "claim": "s(11) >= 3",
                "not_registered": "Queued for import.",
                "queued": True,
            },
        ]
    )
    text = check_requests.draft(entry, REGISTER, "owner/repo")
    assert text.endswith(FOOTER)
    assert (
        "T-001, confirmed at V3/C3: reproduced here with the author's own checker (zmx2)."
        in text
    )
    assert "registered as reported" in text
    assert "Under way here since 2026-10-01: a replay" in text
    assert "T-005: T-005's next rung." in text, "bead ids are this project's and are left out"
    assert "https://github.com/owner/repo/blob/main/packing/frontier/RESULTS.md" in text
    assert "stays open" in text
    closing = check_requests.draft(issue(), REGISTER, "owner/repo")
    assert "closed with this comment" in closing


def test_a_recorded_result_is_told_what_was_run_on_it_here_and_not_only_its_rung() -> None:
    """A complete replay can be retained beside a report entry while it waits for review,
    as T-128's, T-130's and T-131's were at `C0`, and the draft told their authors that
    nothing had been read or replayed here. The words follow the evidence: a cited
    replay that passed, or receipts retained with the entry."""
    packet = "packing/resources/web/a-packet"
    register = Register(
        results={
            "T-001": result_entry("T-001", "V0", "C0", "E-report"),
            "T-002": result_entry(
                "T-002",
                "V0",
                "C0",
                "E-report",
                artifacts=[
                    f"{packet}/README.md",
                    f"{packet}/receipts/exact-certification.json.xz",
                    f"{packet}/receipts/custody.json",
                ],
            ),
            "T-003": result_entry("T-003", "V0", "C0", "E-report", "E-passed"),
        },
        evidence={
            **REGISTER.evidence,
            "E-passed": {
                "origin": "replayed-here",
                "performed_by": "repository",
                "assurance": "verified",
                "replay_status": "passed",
            },
        },
    )

    def drafted(rid: str) -> str:
        results = [{"key": "a", "claim": "s(9) >= 3", "register": [rid]}]
        return check_requests.draft(issue(results=results), register, "owner/repo")

    untouched = drafted("T-001")
    assert (
        "T-001, registered as reported: nothing has been read or replayed here yet (V0/C0)."
    ) in untouched
    retained = drafted("T-002")
    assert "nothing has been read or replayed" not in retained
    assert (
        f"T-002, registered as reported (V0/C0); receipts of what has been run on it here are "
        f"retained in `{packet}/receipts/`, none of it yet counted toward confirmation."
    ) in retained
    passed = drafted("T-003")
    assert "nothing has been read or replayed" not in passed
    assert (
        "T-003, registered as reported (V0/C0); the replay of E-passed has passed, none of it "
        "yet counted toward confirmation."
    ) in passed


def test_a_claim_that_ends_in_a_full_stop_takes_its_colon_without_it() -> None:
    entry = issue(
        results=[
            {"key": "bound", "claim": "s(9) >= 3.", "register": ["T-001"]},
            {
                "key": "flaw",
                "claim": "A defect in it.",
                "evidence": ["E-defect"],
                "defect": True,
            },
            {
                "key": "later",
                "claim": "s(11) >= 3.",
                "not_registered": "Below the bound.",
                "queued": False,
            },
            {"key": "decimal", "claim": "s(12) > 3.875...", "register": ["T-001"]},
        ]
    )
    text = check_requests.draft(entry, REGISTER, "owner/repo")
    assert not re.search(r"(?<!\.)\.:", text)
    assert "- s(9) >= 3:\n" in text
    assert "- A defect in it: the record holds this defect." in text
    assert "- s(11) >= 3: Below the bound." in text
    assert "- s(12) > 3.875...:\n" in text, "an ellipsis is part of the claim"


def test_an_entry_two_results_map_to_is_queued_once() -> None:
    """Issue 375's two status reports both map to T-129, and its draft queued T-129 twice."""
    entry = issue(
        results=[
            {"key": "a", "claim": "s(10) >= 3", "register": ["T-002"]},
            {"key": "b", "claim": "s(11) >= 3", "register": ["T-002", "T-005"]},
        ]
    )
    text = check_requests.draft(entry, REGISTER, "owner/repo")
    assert text.count("  - T-002, ") == 2, "each result still names the entries it maps to"
    queued = text.split("**What is still queued, and how it will be completed.**")[1]
    assert [line for line in queued.splitlines() if line.startswith("- ")] == [
        "- T-002: T-002's next rung.",
        "- T-005: T-005's next rung.",
    ]


def test_no_live_draft_says_nothing_ran_beside_a_receipt_doubles_a_colon_or_a_queued_line() -> (
    None
):
    live = check_requests.load_record()
    register = check_requests.load_register()
    for entry in live["issues"]:
        text = check_requests.draft(entry, register, str(live["repository"]))
        number = entry["number"]
        assert not re.search(r"(?<!\.)\.:", text), number
        queued = [line for line in text.splitlines() if line.startswith("- T-")]
        assert len(queued) == len(set(queued)), number
        for line in text.splitlines():
            if "nothing has been read or replayed here" in line:
                rid = line.split(",", 1)[0].removeprefix("  - ")
                artifacts = register.results[rid].get("artifacts") or ()
                assert not any("/receipts/" in path for path in artifacts), (number, rid)


def test_the_draft_corrects_what_earlier_replies_said() -> None:
    said = [
        {
            "result": "bound",
            "id": "T-001",
            "as": "T-058",
            "verification": "V4",
            "confirmation": "C4",
        }
    ]
    earlier = reply(1, reported=said, outdated=["a link into a branch; it is on main"])
    text = check_requests.draft(issue(replies=[earlier]), REGISTER, "owner/repo")
    assert "**Corrections to earlier replies.**" in text
    assert "- The reply of 2026-10-02 said a link into a branch; it is on main." in text
    assert "- The reply of 2026-10-02 named this result T-058; it is T-001." in text
    assert "- The reply of 2026-10-02 gave T-001 as V4/C4; it now reads V3/C3." in text


def test_the_draft_refuses_off_main(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    live = check_requests.load_record()
    number = str(live["issues"][0]["number"])
    monkeypatch.setattr(check_requests, "head_on_main", lambda: False)
    assert check_requests.main(["--draft", number]) == 2
    assert "refusing to draft" in capsys.readouterr().err
    monkeypatch.setattr(check_requests, "head_on_main", lambda: True)
    assert check_requests.main(["--draft", number]) == 0
    assert capsys.readouterr().out.rstrip().endswith(FOOTER)
    assert check_requests.main(["--draft", "1"]) == 2


def comment(
    number: int, login: str, created: str, body: str = "thanks", updated: str | None = None
) -> Record:
    return {
        "html_url": URL.format(number),
        "user": {"login": login},
        "created_at": created,
        "updated_at": updated or created,
        "body": body,
    }


def test_the_github_comparison_lists_missing_replies_unread_comments_and_unknown_issues() -> (
    None
):
    recorded = record(
        issue(replies=[reply(1, "2026-10-01")], read_through="2026-10-01T12:00:00Z")
    )
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [INTAKE]},
            {"number": 8, "state": "open", "title": "Another"},
            {"number": 9, "state": "open", "title": "A pull request", "pull_request": {}},
        ],
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(1, "owner", "2026-10-01T10:00:00Z"),
            comment(2, "owner", "2026-10-02T10:00:00Z"),
            comment(3, "agent", "2026-10-02T11:00:00Z", f"text\n\n{FOOTER}\n"),
            comment(4, "someone", "2026-10-02T12:00:00Z", f"the author's own\n\n{FOOTER}"),
            comment(5, "someone", "2026-09-30T12:00:00Z"),
        ],
    }
    differences = check_requests.compare_github(recorded, live.__getitem__)
    assert differences == [
        "#8 is not in the record: Another",
        f"#7: reply missing from the record: {URL.format(2)} (owner, 2026-10-02)",
        f"#7: reply missing from the record: {URL.format(3)} (agent, 2026-10-02)",
        f"#7: unread comment {URL.format(4)} (someone, 2026-10-02T12:00:00Z)",
    ]


def test_the_github_comparison_holds_a_recorded_pull_request_as_an_issue() -> None:
    """PR #574 reports results, so the record holds it as it holds an issue: its replies,
    which GitHub addresses under `/pull/`, are the recorded `/issues/` addresses, and its
    other comments are read against `read_through`. A pull request the record does not
    hold is not a request and is not listed."""
    issued = "https://github.com/owner/repo/issues/9#issuecomment-{}"
    pull = "https://github.com/owner/repo/pull/9#issuecomment-{}"
    recorded = record(
        issue(
            number=9,
            replies=[reply(1, "2026-10-01", url=issued.format(1))],
            read_through="2026-10-01T12:00:00Z",
        )
    )
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {
                "number": 9,
                "state": "open",
                "title": "A pull request",
                "pull_request": {},
                "labels": [INTAKE],
            },
            {"number": 10, "state": "open", "title": "Another", "pull_request": {}},
        ],
        "repos/owner/repo/issues/9/comments?per_page=100": [
            {**comment(1, "owner", "2026-10-01T10:00:00Z"), "html_url": pull.format(1)},
            {**comment(2, "someone", "2026-10-02T12:00:00Z"), "html_url": pull.format(2)},
        ],
    }
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        f"#9: unread comment {issued.format(2)} (someone, 2026-10-02T12:00:00Z)",
    ]


@pytest.mark.parametrize("kind", ["defect-report", "correction", "other"])
def test_the_github_comparison_lists_every_issue_reported_for_intake_without_the_label(
    kind: str,
) -> None:
    """An issue that reports a new item for intake carries `intake` on GitHub, open or
    closed, whatever else it carries: every result report, and an entry of any other
    kind marked `intake: true`, as #295, #308, #358 and #367 are. An entry of another
    kind without the mark needs no label, so neither the kind alone nor the mark alone
    decides it. The label and an edited comment on the same issue are listed apart, each
    with its own step in the sweep."""
    recorded = record(
        issue(number=7),
        issue(number=8, state="closed", closed="2026-10-03"),
        issue(number=9, state="closed", closed="2026-10-03"),
        issue(number=10, kind=kind),
        issue(number=11, kind=kind, intake=True),
        issue(number=12, kind=kind, intake=True),
    )
    n17 = {"id": 2, "name": "n-17", "color": "5319e7"}
    live: dict[str, Any] = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [n17]},
            {"number": 8, "state": "closed", "title": "Closed", "labels": []},
            {"number": 9, "state": "closed", "title": "Labelled", "labels": [n17, INTAKE]},
            {"number": 10, "state": "open", "title": "Unmarked", "labels": []},
            {"number": 11, "state": "open", "title": "Marked", "labels": [n17]},
            {"number": 12, "state": "open", "title": "Marked, labelled", "labels": [INTAKE]},
        ],
        **{
            f"repos/owner/repo/issues/{n}/comments?per_page=100": [] for n in (8, 9, 10, 11, 12)
        },
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(1, "someone", "2026-09-30T12:00:00Z", updated="2026-10-02T09:00:00Z"),
        ],
    }
    assert check_requests.problems(recorded, REGISTER) == []
    edited = "(someone, 2026-09-30T12:00:00Z, edited 2026-10-02T09:00:00Z)"
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        "#7 reports an item for intake without the `intake` label",
        f"#7: unread comment {URL.format(1)} {edited}",
        "#8 reports an item for intake without the `intake` label",
        "#11 reports an item for intake without the `intake` label",
    ]


def test_a_comment_read_and_then_edited_after_read_through_is_listed_as_unread() -> None:
    """Hosono's #485 review was read at its creation, then edited to link a new mode.

    `read_through` holds a creation time, so an edit to a comment it already covers
    arrived unseen: the f30cc2c link reached the record on 12 October only because the
    comment was read again by hand. An edit at or before `read_through`, an edit to a
    reply, and an edit to a comment already listed as unread add nothing.
    """
    recorded = record(
        issue(replies=[reply(1, "2026-10-01")], read_through="2026-10-01T12:00:00Z")
    )
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [INTAKE]},
        ],
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(1, "owner", "2026-10-01T10:00:00Z", updated="2026-10-03T08:00:00Z"),
            comment(2, "someone", "2026-09-30T12:00:00Z", updated="2026-10-01T11:00:00Z"),
            comment(3, "reviewer", "2026-10-01T12:00:00Z", updated="2026-10-02T09:00:00Z"),
            comment(4, "someone", "2026-10-02T12:00:00Z", updated="2026-10-02T13:00:00Z"),
        ],
    }
    edited = "(reviewer, 2026-10-01T12:00:00Z, edited 2026-10-02T09:00:00Z)"
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        f"#7: unread comment {URL.format(3)} {edited}",
        f"#7: unread comment {URL.format(4)} (someone, 2026-10-02T12:00:00Z)",
    ]


def test_the_backlog_lists_every_entry_below_v3_or_c3_with_its_beads_and_issues() -> None:
    lines = check_requests.backlog(
        record(issue(results=[{"key": "a", "claim": "c", "register": ["T-002"]}])), REGISTER
    )
    rows = [line for line in lines if line.startswith("| T-")]
    assert [row.split(" | ")[0] for row in rows] == ["| T-002", "| T-003", "| T-005"]
    assert "think-abcd" in rows[0]
    assert "#7" in rows[0]
    assert "in analysis since 2026-10-01" in rows[2]


def test_the_backlog_prices_each_unfinished_confirmation_and_totals_the_known_hours() -> None:
    """Each entry's unfinished confirmations are listed with their rung and cost, their
    beads join the entry's, and one line sums the CPU-hours the record knows: the central
    estimates, the upper ends where given, and how many carry no price."""
    priced = {
        "what": "a complete census",
        "rung": "C3",
        "link": "think-wxyz",
        "estimated_cost": {"cpu_hours": 4.3, "basis": "a sample", "priced": "2026-10-10"},
    }
    ranged = {
        "what": "a complete replay",
        "rung": "C3",
        "estimated_cost": {
            "cpu_hours": 11.24,
            "cpu_hours_high": 23,
            "basis": "a sample, and the author's own run",
            "priced": "2026-10-10",
        },
    }
    unpriced = {"what": "a read of the proof", "rung": "C1"}
    results = dict(REGISTER.results)
    results["T-002"] = {**results["T-002"], "unfinished_confirmations": [priced]}
    results["T-005"] = {**results["T-005"], "unfinished_confirmations": [ranged, unpriced]}
    register = Register(results=results, evidence=REGISTER.evidence)
    lines = check_requests.backlog(record(issue()), register)
    rows = {line.split(" | ")[0][2:]: line for line in lines if line.startswith("| T-")}
    assert (
        "| C3: about 4.3 CPU-hours (priced 2026-10-10) | think-abcd, think-wxyz |"
        in (rows["T-002"])
    )
    assert (
        "| C3: about 11.24 CPU-hours, up to about 23 (priced 2026-10-10); C1: not priced |"
        in rows["T-005"]
    )
    assert "|  | think-abcd |" in rows["T-003"]
    assert (
        "Unfinished confirmations listed: 3; the 2 with a price come to about 15.5 "
        "CPU-hours, up to about 27.3, and 1 has none."
    ) in lines
    assert check_requests.priced_line([]) == (
        "No entry above names an unfinished confirmation."
    )
    assert check_requests.priced_line([unpriced]) == (
        "Unfinished confirmations listed: 1, none with a price."
    )
    assert check_requests.priced_line([priced]) == (
        "Unfinished confirmations listed: 1; the 1 with a price comes to about 4.3 CPU-hours."
    )


def test_pending_reviews_name_each_result_its_issue_and_whether_the_issue_is_current() -> None:
    """A result below V3 or C3, or with a comparison the record index leaves unassessed,
    has a pending review; it is tracked where an issue maps it and owes it no reply, and a
    comparison no reply field states keeps it untracked until it is settled."""
    said = [
        {
            "result": "bound",
            "id": "T-001",
            "verification": "V3",
            "confirmation": "C3",
            "status": "confirmed",
        }
    ]
    answered = issue(replies=[reply(1, reported=said)])
    unanswered = issue(
        number=8, results=[{"key": "lower", "claim": "c", "register": ["T-002"]}]
    )
    unresolved = {
        "T-001": (
            "Unordered verified lower bound priority at n=101: T-001, T-009",
            "Unordered verified lower bound priority at n=102: T-001, T-009",
        )
    }
    rows = {
        row.id: row
        for row in check_requests.pending_rows(
            record(answered, unanswered), REGISTER, unresolved
        )
    }
    assert sorted(rows) == ["T-001", "T-002", "T-003", "T-005"]
    assert rows["T-001"].issues[0].due == ()
    assert not rows["T-001"].tracked()
    assert check_requests.comparison_lines("T-001", unresolved["T-001"]) == [
        "unordered verified lower priority with T-009 at n = 101 to 102"
    ]
    assert rows["T-002"].issues[0].number == 8
    assert rows["T-002"].issues[0].due
    assert not rows["T-003"].issues
    assert rows["T-005"].beads == ("think-abcd",)
    lines = check_requests.pending(record(answered, unanswered), REGISTER, unresolved)
    assert "| T-003 | S0 |" in "\n".join(lines)
    assert lines[-1] == (
        "4 results with a pending review; 2 with no tracking issue, 0 of them at S4 or "
        "above; 2 whose tracking issue does not state its present state (T-001, T-002)."
    )


def test_held_and_closed_trackers_are_listed_apart_from_the_stale() -> None:
    """Review A6 on #770: no pass posts on an issue held for the owner, so a result such an
    issue owes a reply is listed as held, not among the stale the pass answers; and a
    result tracked only on a closed issue is marked so rather than shown plainly current."""
    said = [
        {
            "result": "bound",
            "id": "T-005",
            "verification": "V0",
            "confirmation": "C0",
            "status": "recorded",
        }
    ]
    held = issue(held=HOLD, results=[{"key": "lower", "claim": "c", "register": ["T-002"]}])
    closed = issue(
        number=8,
        state="closed",
        results=[{"key": "bound", "claim": "c", "register": ["T-005"]}],
        replies=[reply(1, reported=said)],
    )
    rows = {
        row.id: row for row in check_requests.pending_rows(record(held, closed), REGISTER, {})
    }
    assert rows["T-002"].held()
    assert not rows["T-002"].tracked()
    assert not rows["T-002"].closed_only()
    assert rows["T-005"].tracked()
    assert rows["T-005"].closed_only()
    assert not rows["T-005"].held()
    lines = check_requests.pending(record(held, closed), REGISTER, {})
    cells = {line.split(" | ")[0][2:]: line for line in lines if line.startswith("| T-")}
    assert cells["T-002"].endswith(
        "| #7 (open, held for the owner since 2026-10-23, pending the owner's confirmation) "
        "| held for the owner: an acknowledgement: nothing has been posted on this issue "
        "(and 1 more) |"
    )
    assert cells["T-005"].endswith("| #8 (closed) | yes, on a closed issue |")
    assert lines[-1] == (
        "3 results with a pending review; 1 with no tracking issue, 0 of them at S4 or "
        "above; 0 whose tracking issue does not state its present state; 1 held for the "
        "owner, whose issues no pass posts on (T-002); 1 tracked only on a closed issue "
        "(T-005)."
    )
    unheld = issue(results=[{"key": "lower", "claim": "c", "register": ["T-002"]}])
    assert not {
        row.id: row for row in check_requests.pending_rows(record(unheld), REGISTER, {})
    }["T-002"].held()


def test_the_live_backlog_and_report_render() -> None:
    live = check_requests.load_record()
    register = check_requests.load_register()
    backlog = "\n".join(check_requests.backlog(live, register))
    below = [
        rid
        for rid, entry in register.results.items()
        if int(entry["verification"][1]) < 3 or int(entry["confirmation"][1]) < 3
    ]
    assert all(f"| {rid} |" in backlog for rid in below)
    report = check_requests.report(live, register, None)
    assert report[0] == "# Result Requests"
    pending = check_requests.pending(live, register, {})
    assert all(f"| {rid} |" in "\n".join(pending) for rid in below)
    assert sum(line.startswith("## #") for line in report) == len(live["issues"])


class _Pages:
    """A listing served page by page, as GitHub serves `?per_page=N&page=K`."""

    def __init__(self, items: list[int], size: int) -> None:
        self.items, self.size, self.asked = items, size, []

    def __call__(self, path: str) -> Any:
        self.asked.append(path)
        page = int(path.rpartition("&page=")[2])
        return self.items[(page - 1) * self.size : page * self.size]


def test_a_listing_is_read_page_by_page_until_a_short_or_empty_page() -> None:
    """A short final page ends the read, and so does the empty page after a full one."""
    short = _Pages(list(range(250)), 100)
    assert check_requests.gh_fetch("repos/a/b/issues?per_page=100", short) == list(range(250))
    assert [path.rpartition("=")[2] for path in short.asked] == ["1", "2", "3"]
    full = _Pages(list(range(200)), 100)
    assert check_requests.gh_fetch("repos/a/b/issues?state=all&per_page=100", full) == list(
        range(200)
    )
    assert full.asked[-1] == "repos/a/b/issues?state=all&per_page=100&page=3"


def test_a_response_that_is_not_a_listing_is_returned_on_the_first_page_and_refused_later() -> (
    None
):
    """An object on page 1 is the answer (an error, or a path that is not a listing);
    an object after it would drop the pages already read, so it is refused."""
    error = {"message": "Not Found"}
    assert check_requests.gh_fetch("repos/a/b/issues?per_page=2", lambda _: error) == error
    pages = iter([[1, 2], {"message": "rate limited"}])
    with pytest.raises(ValueError, match="page 2"):
        check_requests.gh_fetch("repos/a/b/issues?per_page=2", lambda _: next(pages))


@pytest.mark.parametrize("size", ["0", "101", "250"])
def test_a_page_size_github_does_not_serve_is_refused(size: str) -> None:
    """GitHub serves at most 100 a page, so `per_page=250` came back 100 long, read as a
    short page, and stopped after the first; `per_page=0` would never end."""

    def never(_: str) -> Any:
        pytest.fail("a refused page size made a request")

    with pytest.raises(ValueError, match="per_page"):
        check_requests.gh_fetch(f"repos/a/b/issues?per_page={size}", never)


def _live_with(*entries: Record) -> Register:
    live = check_requests.load_register()
    return Register(
        live.results, {**live.evidence, **{e["id"]: e for e in entries}}, live.verifiers
    )


def test_an_open_implication_is_not_called_confirmed() -> None:
    """E-k2m4-evand-bentz4-lean-build is a replay here of a Lean implication whose
    ValidTilt9 premise nothing here has decided; T-081 cites it at V0/C1."""
    register = check_requests.load_register()
    entry = check_requests.entry_state("E-k2m4-evand-bentz4-lean-build", register)
    assert entry.state == OPEN, entry
    assert entry.why == "an implication whose premise ValidTilt9 is not confirmed here"
    words = check_requests._plain(entry, None, register)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert words == (
        "recorded as evidence (verified, replayed-here): an implication whose premise "
        "ValidTilt9 is not confirmed here, so it confirms the implication and not its "
        "conclusion"
    )
    assert "decides those" not in words
    assert (
        check_requests.confirmation_phrase(["E-k2m4-evand-bentz4-lean-build"], register)
        == "how it was re-verified is not yet recorded"
    )


def test_a_producer_run_is_not_called_confirmed_whatever_its_origin_says() -> None:
    producer = {
        "id": "E-producer-relabelled",
        "claim": "exact-value",
        "scope": {"n_values": [17]},
        "assurance": "verified",
        "method": "exact-algebraic",
        "origin": "replayed-here",
        "performed_by": "source-author",
        "relationship_to_generator": "same-implementation",
        "certificate": "certificate.json",
        "replay": "python -m check certificate.json",
        "replay_status": "passed",
    }
    register = _live_with(producer)
    assert check_requests.entry_state(producer["id"], register).state == OPEN
    assert (
        check_requests.confirmation_phrase([producer["id"]], register)
        == "how it was re-verified is not yet recorded"
    )
    ours = {**producer, "id": "E-ours", "performed_by": "repository"}
    register = _live_with(ours)
    assert check_requests.entry_state(ours["id"], register).state == CONFIRMED


def test_a_confirmed_conditional_entry_says_how_it_was_re_verified() -> None:
    """Review E5: T-064's Valid7 Lean build is confirmed with its premise discharged in
    the register, and its phrase must be read in that same register, not only among the
    one id named."""
    register = check_requests.load_register()
    entry = check_requests.entry_state("E-k2m3-evand-bentz-lean-build", register)
    assert entry.state == CONFIRMED, entry
    assert entry.how.startswith("reproduced here with the author's own checker"), entry
    assert "not yet recorded" not in check_requests._plain(entry, None, register)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]


@pytest.mark.parametrize(
    ("origin", "actor"),
    [("external", "source-author"), ("independently-external", "independent-external")],
)
def test_a_run_not_made_here_is_not_worded_as_work_done_here(origin: str, actor: str) -> None:
    """Review E6: a C0 result citing a passing run drafted "the replay of ... has
    passed" as work done here, whoever ran it."""
    run = {
        "id": "E-run",
        "claim": "upper-bound",
        "scope": {"n_values": [17]},
        "assurance": "verified",
        "method": "exact-algebraic",
        "origin": origin,
        "performed_by": actor,
        "relationship_to_generator": "same-implementation",
        "certificate": "c.json",
        "replay": "python -m check c.json",
        "replay_status": "passed",
    }
    record = result_entry("T-900", "V3", "C0", "E-run", kind="upper-bound")
    register = Register(results={"T-900": record}, evidence={"E-run": run})
    state = check_requests.entry_state("T-900", register)
    words = check_requests._plain(state, record, register)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert "has passed" not in words, words
    ours = {**run, "origin": "replayed-here", "performed_by": "repository"}
    register = Register(results={"T-900": record}, evidence={"E-run": ours})
    state = check_requests.entry_state("T-900", register)
    words = check_requests._plain(state, record, register)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
    assert "the replay of E-run has passed" in words, words


# -- Rule P1 of 26 October 2026: an issue closes once answered ----------------------------

OWNED = {"key": "b", "claim": "s(9) >= 2", "register": ["T-002"], "validation": ["think-wxyz"]}


def test_an_open_result_whose_validation_names_its_beads_does_not_hold_the_issue_open() -> None:
    """The owner's direction of 26 October 2026: an issue closes once answered, and a
    result below V3/C3 holds it open only until beads own what remains of it."""
    state = check_requests.issue_state(issue(results=[OWNED]), REGISTER)
    assert state.closeable, state.blockers
    assert not state.results[0].settled
    assert check_requests.remaining_owners(state.results) == ["think-wxyz"]


def test_a_review_track_closes_only_when_its_result_is_confirmed_or_refuted() -> None:
    """#772 to #786 track a pending review and have no author to answer: P3, which would
    replace them, waits on the owner, so P1 does not close them."""
    track = issue(results=[OWNED], review_track=True)
    state = check_requests.issue_state(track, REGISTER)
    assert state.blockers == ("b is open, and the review this issue tracks is not done",)
    assert check_requests.issue_state(issue(review_track=True), REGISTER).closeable


def test_an_import_still_queued_holds_the_issue_open_whatever_else_is_owned() -> None:
    queued = {
        "key": "later",
        "claim": "c",
        "not_registered": "Queued for the next packet.",
        "queued": True,
        "bead": "think-wxyz",
    }
    state = check_requests.issue_state(issue(results=[OWNED, queued]), REGISTER)
    assert state.blockers == ("later is queued",)


def test_the_closing_draft_names_the_beads_and_says_closing_confirms_nothing_open() -> None:
    """The closing reply states each id at its rungs, names the beads that own what
    remains, and says the close confirms nothing still open (epistemics.md: never
    overstate a rung; an answer is kept true)."""
    text = check_requests.draft(issue(results=[OWNED]), REGISTER, "owner/repo")
    assert "  - T-002, reviewed: its argument has been read here" in text
    assert "no replay here has passed yet (V0/C1)." in text
    assert "**What remains, and which beads own it.**" in text
    assert "- T-002: T-002's next rung. Owned by `think-wxyz`." in text
    assert (
        "Nothing you asked for is queued, so this issue is closed with this comment. "
        "Closing it confirms nothing above that is still open: each entry stands at the "
        "rungs given, what remains of its validation is owned by `think-wxyz`, and a "
        "follow-up will be posted on this issue whenever an id, a rung, a status or a "
        "position above changes." in text
    )
    still = check_requests.draft(issue(results=[{**OWNED, "validation": []}]), REGISTER, "o/r")
    assert "**What is still queued, and how it will be completed.**" in still
    assert "think-wxyz" not in still


def test_an_evidence_only_result_is_listed_with_its_owner_in_the_closing_draft() -> None:
    """#428's v1.2 obligations map to report entries alone, which have no next rung."""
    evidence_only = {
        "key": "v12",
        "claim": "c",
        "evidence": ["E-report"],
        "validation": ["think-wxyz"],
    }
    # #446's four report-only counts share one report entry, which is listed once.
    twice = [evidence_only, {**evidence_only, "key": "v13"}]
    text = check_requests.draft(issue(results=twice), REGISTER, "owner/repo")
    line = "- E-report: recorded as evidence, not yet confirmed here. Owned by `think-wxyz`."
    assert text.count(line) == 1, text


def test_a_closed_issue_owes_a_reply_until_one_names_each_owning_bead() -> None:
    closed = {"state": "closed", "closed": "2026-10-26", "results": [OWNED]}
    named = {"result": "b", "id": "T-002", "verification": "V0", "confirmation": "C1"}
    first = reply(1, reported=[{**named, "status": "reviewed"}])
    assert due(issue(**closed, replies=[first])) == [
        "b: no reply has named think-wxyz, which owns what remains of its validation"
    ]
    final = reply(2, "2026-10-26", kind="final", reported=[], beads=["think-wxyz"])
    assert due(issue(**closed, replies=[first, final])) == []


def test_the_report_names_the_owners_and_holds_an_import_not_yet_on_main() -> None:
    entry = issue(results=[OWNED])
    section = "\n".join(check_requests.report(record(entry), REGISTER, {"T-002"}))
    assert "What remains of the validation is owned by: b: think-wxyz." in section
    assert "Closeable: yes, with a final comment." in section
    assert "Close when (descriptive; the rule decides): T-001 is confirmed." in section
    early = "\n".join(check_requests.report(record(entry), REGISTER, set()))
    assert "Closeable: no; T-002 is not on main yet." in early
    assert "| #7 | open | 0 of 1 | yes | no |" in early


def test_validation_names_beads_and_a_result_not_registered_takes_none() -> None:
    assert check_requests.problems(record(issue(results=[OWNED])), REGISTER) == []
    unregistered = {"key": "x", "claim": "c", "not_registered": "n", "queued": False}
    bad = [{**unregistered, "validation": ["think-wxyz"]}, {**OWNED, "validation": ["wxyz"]}]
    found = check_requests.problems(record(issue(results=bad)), REGISTER)
    assert any("results/0" in problem for problem in found), found
    assert any("results/1/validation/0" in problem for problem in found), found


# -- Rule P2: an ask is the author's ----------------------------------------------------


def test_a_queued_ask_on_an_open_issue_says_where_the_author_asked_it() -> None:
    queued = {"what": "Credit the arrangement.", "state": "queued", "bead": "think-wxyz"}
    found = check_requests.problems(record(issue(asks=[queued])), REGISTER)
    assert any('"source" is a required property' in problem for problem in found), found
    for source in ("body", URL.format(3)):
        asked = issue(asks=[{**queued, "source": source}])
        assert check_requests.problems(record(asked), REGISTER) == []
    closed = issue(asks=[queued], state="closed", closed="2026-10-03")
    assert check_requests.problems(record(closed), REGISTER) == []
    elsewhere = issue(asks=[{**queued, "source": URL.replace("/7#", "/8#").format(3)}])
    found = check_requests.problems(record(elsewhere), REGISTER)
    assert any("not this issue" in problem for problem in found), found


def test_the_projects_validation_restated_as_an_ask_is_refused() -> None:
    """#428's v1.2 replay and #446's four census asks were the project's own validation
    filed as the author's asks, and held both issues open (the review of 26 October)."""
    restated = {"what": "Replay it.", "state": "queued", "bead": "think-wxyz", "source": "body"}
    found = check_requests.problems(record(issue(results=[OWNED], asks=[restated])), REGISTER)
    assert found == [
        (
            "#7: the queued ask 'Replay it.' is work think-wxyz owns as b's validation; asks "
            "record what the author asked, so remove it or mark it done"
        )
    ]


def test_the_github_comparison_holds_an_asks_source_to_the_authors_own_comment() -> None:
    asks = [
        {"what": "a", "state": "queued", "bead": "think-wxyz", "source": URL.format(5)},
        {"what": "b", "state": "queued", "bead": "think-wxyz", "source": URL.format(6)},
        {"what": "c", "state": "queued", "bead": "think-wxyz", "source": URL.format(9)},
        {"what": "d", "state": "done", "source": "body"},
    ]
    recorded = record(issue(asks=asks, read_through="2026-10-03T00:00:00Z"))
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [INTAKE]},
        ],
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(5, "someone", "2026-10-02T10:00:00Z", "please credit it"),
            comment(6, "agent", "2026-10-02T11:00:00Z", f"we will\n\n{FOOTER}"),
        ],
    }
    differences = check_requests.compare_github(recorded, live.__getitem__)
    assert differences == [
        f"#7: reply missing from the record: {URL.format(6)} (agent, 2026-10-02)",
        (
            f"#7: the ask 'b' cites {URL.format(6)}, which is not the author's own comment "
            "(agent, a reply)"
        ),
        f"#7: the ask 'c' cites {URL.format(9)}, not on the issue",
    ]


def test_the_live_record_files_no_validation_as_an_ask_and_sources_every_queued_ask() -> None:
    """The migration of 26 October holds: on every open issue, each queued ask says where
    its author asked it, and none is work a result's validation bead owns."""
    for entry in check_requests.load_record()["issues"]:
        owners = {
            bead
            for result in entry.get("results", ())
            for bead in result.get("validation") or ()
        }
        for ask in entry.get("asks", ()):
            if entry["state"] == "open" and ask["state"] == "queued":
                assert ask.get("source"), (entry["number"], ask["what"])
                assert ask["bead"] not in owners, (entry["number"], ask["what"])


# -- #540: adoption, supersession and comments read since the last reply ------------------


def test_a_position_a_reply_stated_is_due_again_when_an_adoption_or_supersession_moves_it() -> (
    None
):
    """#540: a reply drafted from now on states each entry's position, so a case adopting
    the result, or a later result superseding it, is a reply due as a moved rung is."""
    said = {"result": "bound", "id": "T-001", "position": "pending adoption"}
    entry = issue(replies=[reply(1, reported=[said])])
    adopted = Register(REGISTER.results, REGISTER.evidence, positions={"T-001": "current"})
    states = [check_requests.result_state(r, adopted) for r in entry["results"]]
    assert check_requests.replies_due(entry, states) == [
        "bound: the reply of 2026-10-02 stated T-001 at pending adoption; it is now current"
    ]
    same = Register(
        REGISTER.results, REGISTER.evidence, positions={"T-001": "pending adoption"}
    )
    states = [check_requests.result_state(r, same) for r in entry["results"]]
    assert check_requests.replies_due(entry, states) == []
    # Without positions loaded, as in the gate's summary, nothing is compared.
    assert due(entry) == []


def test_the_draft_states_the_position_a_reply_records() -> None:
    placed = Register(
        REGISTER.results, REGISTER.evidence, REGISTER.verifiers, {"T-001": "superseded"}
    )
    text = check_requests.draft(issue(), placed, "owner/repo")
    assert "On the frontier it is superseded by a later result." in text
    assert "On the frontier" not in check_requests.draft(issue(), REGISTER, "owner/repo")


def test_a_comment_read_into_the_record_after_the_last_reply_is_due_a_follow_up() -> None:
    """#540: #238, #256, #366 and #522 each had an author's comment read into the record
    (`read_through`) with no reply since; a comment read the day of the reply is taken
    as answered by it, since reply dates are days."""
    current = [_named(verification="V3", confirmation="C3", status="confirmed")]
    later = issue(
        replies=[reply(1, "2026-10-02", reported=current)], read_through="2026-10-05T09:00:00Z"
    )
    assert due(later) == [
        (
            "a follow-up: a comment of 2026-10-05 was read into the record after the last "
            "reply (2026-10-02)"
        )
    ]
    same_day = issue(
        replies=[reply(1, "2026-10-05", reported=current)], read_through="2026-10-05T09:00:00Z"
    )
    assert due(same_day) == []


def test_frontier_positions_name_each_standing_in_a_replys_words(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from devtools import render_recent_results as recent  # noqa: PLC0415

    standings = {
        "T-1": recent.HOLDS,
        "T-2": recent.HOLDS_REPORTED,
        "T-3": recent.PENDING_ADOPTION,
        "T-4": recent.SECOND_CERTIFICATE_REPORTED,
        "T-5": recent.SUPERSEDED,
        "T-6": recent.NO_STANDING,
        "T-7": recent.NO_STANDING,
    }
    marks = {"T-5": recent.SUPERSEDED, "T-7": recent.SUPERSEDED_IN_PART}

    records = SimpleNamespace(results={ident: {"id": ident} for ident in standings})

    def supersessions(record: Mapping[str, str], _held: str, _records: object) -> list[Any]:
        ident = record["id"]
        return [recent.Supersession(marks[ident], ())] if ident in marks else []

    monkeypatch.setattr(recent, "load_records", lambda: records)
    monkeypatch.setattr(recent, "standing", lambda record, _: standings[record["id"]])
    monkeypatch.setattr(recent, "supersessions", supersessions)
    positions = check_requests.frontier_positions()
    assert positions == {
        "T-1": "current",
        "T-2": "current",
        "T-3": "pending adoption",
        "T-4": "second certificate",
        "T-5": "superseded",
        "T-7": "superseded in part",
    }
    assert set(check_requests.POSITION_WORDS) == set(positions.values())


# -- #541: a recorded reply's text names what the record says it stated ------------------


def test_the_github_comparison_fails_a_reply_whose_text_lacks_an_id_it_is_recorded_with() -> (
    None
):
    """#541, from review A5 of #519: the record could claim a reply stated an id it never
    did. A renumbered entry is held to the id the reply used (`as`), and an id is matched
    whole, so T-001 is not found in T-0011."""
    stated = [
        {"result": "bound", "id": "T-001", "verification": "V3"},
        {"result": "bound", "id": "E-replay", "status": "confirmed"},
    ]
    renamed = [{"result": "bound", "id": "T-001", "as": "T-009"}]
    mapped = {"key": "bound", "claim": "c", "register": ["T-001"], "evidence": ["E-replay"]}
    recorded = record(
        issue(
            results=[mapped],
            replies=[
                reply(1, "2026-10-01", reported=stated),
                reply(2, "2026-10-02", reported=renamed, beads=["think-wxyz"]),
            ],
            read_through="2026-10-02T12:00:00Z",
        )
    )
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [INTAKE]},
        ],
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(1, "owner", "2026-10-01T10:00:00Z", "T-0011 at V3/C3; `E-replay-2` passed"),
            comment(2, "owner", "2026-10-02T10:00:00Z", "T-009, now owned by `think-wxyz`."),
        ],
    }
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        (
            f"#7: reply {URL.format(1)} is recorded as stating T-001, E-replay, which its text "
            "does not name"
        )
    ]


# -- The block taxonomy of 26 October 2026 ------------------------------------------------


def test_the_github_comparison_holds_the_live_blocked_labels_to_the_record() -> None:
    blocked = {"type": "owner-decision", "reason": "The owner rules on the credit."}
    recorded = record(
        issue(number=7, blocked=blocked),
        issue(number=8),
        issue(number=9, blocked=blocked),
    )
    label = {"id": 3, "name": "blocked:owner-decision", "color": "b60205"}
    compute = {"id": 4, "name": "blocked:compute", "color": "fbca04"}
    live: dict[str, Any] = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "a", "labels": [INTAKE]},
            {"number": 8, "state": "open", "title": "b", "labels": [INTAKE, compute]},
            {"number": 9, "state": "open", "title": "c", "labels": [INTAKE, label]},
        ],
        **{f"repos/owner/repo/issues/{n}/comments?per_page=100": [] for n in (7, 8, 9)},
    }
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        "#7 lacks the `blocked:owner-decision` label its `blocked` names",
        "#8 carries `blocked:compute`, which its record does not name",
    ]


HELD_ONLY = "#7: held for the owner, so `blocked` must name owner-decision or owner-reply"


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        (
            issue(
                blocked={"type": "author", "reason": "r"}, state="closed", closed="2026-10-03"
            ),
            "#7: closed while blocked; remove `blocked`",
        ),
        (asking(held=HOLD), HELD_ONLY),
        (asking(held=HOLD, blocked={"type": "compute", "reason": "r"}), HELD_ONLY),
        (issue(blocked={"type": "waiting", "reason": "r"}), "blocked/type"),
        (issue(blocked={"type": "author"}), '"reason" is a required property'),
    ],
)
def test_a_block_is_typed_lifted_by_the_close_and_matches_a_hold(
    entry: Record, expected: str
) -> None:
    found = check_requests.problems(record(entry), REGISTER)
    assert any(expected in problem for problem in found), found


def test_the_live_record_blocks_each_issue_the_review_of_26_october_lists() -> None:
    """Section B of the intake review of 26 October 2026 lists 37 open issues as blocked,
    and #535 and #537 joined them on the owner's decision after #829's imports the same
    day; #666, #715 and #719 joined them on 31 October, held by the owner's open D3 to D5
    above 1024 (think-f2io), and #846 the same day as an owner decision (think-ikku). #779
    left them on 4 November, closed when #889 landed T-179's replay (think-u0av). #921
    joined them on 7 November as an owner decision on reuse terms (think-8h80), and #939
    and #946 on 11 November, held for the owner's RV-3 (think-ruu2; think-2h88). #1008
    joined them on 17 November, waiting on the README its author says names T-057's
    sources (think-a88h), and #529, #537, #574 and #783 left them the same day, on the
    owner's decisions of that day (think-x30l, think-l7j0, think-0mup). #776 and #777 left
    them on 17 November too, when T-142's and T-143's censuses, controls and review were
    recorded (think-i85v); both closed on 18 November with their final replies. #1012
    joined them on 18 November, waiting on the exact files its author says are attached
    (think-wvr8), and #1008 left them the same day, when its author published the README
    revision (43e15330) that names T-057's sources, which think-a88h records. #939 and #946
    left them on 18 November too, when the owner's option D of 17 November settled the
    question each waited on (think-b0w5; think-8yyy); it settled #846's as well, whose block
    moved on 20 November to the owner's open question whether option D reaches T-259 at 130
    (think-7k8p). #1012 left them on 20 November, when
    its author attached the exact file at 109 and withdrew the pointer at 270 (think-tei5),
    leaving the import queued on think-wvr8. #1464 joined them on 27 December, its Lean
    report at n = 17 held with the n = 17 intake (think-pprr, blocked on think-x4v4), and
    left later on 27 December under the owner's narrow exception A4 (think-v5er, think-752p)
    without reopening #557 or lifting think-x4v4 for other n = 17 issues. #1278 joined
    them on 29 December, waiting on the owner's decisions before the joint upload its
    author asked about on 28 December (think-31o1, think-8f45), and #1487 joined them the
    same day, its 27 tightened verified ceilings held for the owner's rulings on exact
    restatements, report order and credit (think-r6gt). #1488 joined them on 29 December
    too, its version 330 packing at 818 and the Donutlol720 pointer held for the owner's
    rulings on A2's reach and credit and on the pointer (think-pu2m, think-m4ot; review A
    of PR 1504, A1). #1281 and #1302 joined them on 29 December, once registered as T-597
    and T-598 under A2: #1281 held for the owner's rulings on the kind of each of its three
    results, the per-count credit strings, the licence and retention of the Kaggle-derived
    layouts, report order, and whether the 17 public-layout pointers of 16 December ride
    with #1279's import (think-6502; review G of PR 1504, G1; review H, H3), and #1302 for the
    owner's rulings on its credit line, the starting dataset's licence and retention, its
    kind and report order at 373 (think-505i). #1278's block names the same four for its
    eight counts (think-8f45). Each carries its type, and the label taxonomy names every
    type the record uses."""
    by_type: dict[str, set[int]] = {}
    for entry in check_requests.load_record()["issues"]:
        if entry.get("blocked"):
            assert entry["state"] == "open", entry["number"]
            by_type.setdefault(entry["blocked"]["type"], set()).add(entry["number"])
    assert {kind: len(numbers) for kind, numbers in by_type.items()} == {
        "owner-decision": 25,
        "owner-reply": 2,
        "standing-hold": 9,
        "author": 1,
        "compute": 4,
    }
    assert set(by_type) <= set(check_requests.BLOCK_TYPES)


def test_a_run_of_ids_names_each_and_a_report_entry_beside_its_register_entry_is_worded() -> (
    None
):
    """Replies write runs (`T-120` to `T-123` joined by an en dash on #419, `T-102 to
    T-111` on #366), and a draft states a report entry beside its register entry by the
    register entry's word (`_shown`), so neither is a reply that failed to name what it
    stated."""
    mapped = {"key": "bound", "claim": "c", "register": ["T-002"], "evidence": ["E-report"]}
    said = [
        {"result": "bound", "id": "T-002", "verification": "V0", "confirmation": "C1"},
        {"result": "bound", "id": "E-report", "status": "recorded"},
    ]
    recorded = record(
        issue(
            results=[mapped],
            replies=[reply(1, "2026-10-01", reported=said)],
            read_through="2026-10-01T12:00:00Z",
        )
    )
    live = {
        "repos/owner/repo/issues?state=all&per_page=100": [
            {"number": 7, "state": "open", "title": "A request", "labels": [INTAKE]},
        ],
        "repos/owner/repo/issues/7/comments?per_page=100": [
            comment(1, "owner", "2026-10-01T10:00:00Z", "T-001\N{EN DASH}T-003 are registered"),
        ],
    }
    assert check_requests.compare_github(recorded, live.__getitem__, REGISTER) == []
    assert check_requests.compare_github(recorded, live.__getitem__) == [
        (
            f"#7: reply {URL.format(1)} is recorded as stating E-report, which its text does "
            "not name"
        )
    ]
    assert check_requests.worded(recorded["issues"][0], REGISTER) == {"E-report"}
