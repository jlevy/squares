"""The improvement rule is stated once, in the regularization policy, and judged by one
function.

The owner, 13 October 2026: "tie is fine on exactness or regularity as long as it is
making some improvement wrt our regularity or heuristic goals", codified in the policy's
section 11. The selection's rule and the default pictures' check read the statement from
the policy, and its goal lines are parsed and compared both ways with the goals and
directions the code judges, so neither can drift from the other without the check
failing (review A2 of #591).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from devtools import improvement_rule as rule
from devtools import regularize_select as select

POLICY = rule.POLICY.read_text(encoding="utf-8")


def _marked() -> str:
    return POLICY[POLICY.index(rule.BEGIN) + len(rule.BEGIN) : POLICY.index(rule.END)]


def _policy(tmp_path: Path, marked: str) -> Path:
    policy = tmp_path / "policy.md"
    policy.write_text(f"intro\n\n{rule.BEGIN}{marked}{rule.END}\n", encoding="utf-8")
    return policy


def test_the_policy_states_the_rule_once_and_its_goals_are_the_code_s() -> None:
    words = rule.statement()
    assert words.startswith("A view improves on a drawing")
    assert rule.problems() == []
    stated, unread = rule.stated_goals()
    assert unread == []
    assert stated == {rule.GOAL_NAMES[key]: rule.DIRECTIONS[key] for key in rule.GOALS}
    assert set(rule.GOAL_NAMES) == set(rule.DIRECTIONS) == set(rule.GOALS)
    assert {key for key in rule.MEASURES if rule.DIRECTIONS[key] == rule.FEWER} == set(
        rule.FEWER_IS_BETTER
    )


def test_the_selection_prints_the_policy_statement() -> None:
    printed = select.rule()
    assert rule.statement() in printed
    assert rule.SECTION in printed
    assert select.MEASURES == rule.MEASURES
    assert select.compare is rule.compare


@pytest.mark.parametrize(
    ("edit", "problem"),
    [
        # The reviewer's four edits (review A2 of #591), on the goal list.
        (
            lambda text: text.replace(
                "- exactness:", "- symmetry: more is better\n- exactness:"
            ),
            "names the goal 'symmetry', which the code does not judge",
        ),
        (
            lambda text: text.replace("- hues: fewer is better", "- hues: more is better"),
            "states 'hues' as 'more is better'; the code judges 'fewer is better'",
        ),
        (
            lambda text: text.replace(
                "- house total of full shared sides: more is better\n", ""
            ),
            "does not name the goal 'house total of full shared sides'",
        ),
        (
            lambda text: text.replace(
                "- exact side: smaller is better", "- exact side: larger is better"
            ),
            "states 'exact side' as 'larger is better'; the code judges 'smaller is better'",
        ),
        (
            lambda text: text.replace("- hues: fewer is better", "- hues, fewer being better"),
            "has a goal line that does not parse",
        ),
    ],
)
def test_a_goal_the_code_does_not_judge_as_stated_fails(
    tmp_path: Path, edit: Callable[[str], str], problem: str
) -> None:
    edited = edit(_marked())
    assert edited != _marked()
    found = rule.problems(_policy(tmp_path, edited))
    assert any(problem in line for line in found), found


def test_a_direction_the_code_changes_fails_against_the_unchanged_policy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The coupling runs the other way too: the code's directions come from what it
    judges (`FEWER_IS_BETTER`), so changing them alone fails against the policy."""
    monkeypatch.setitem(rule.DIRECTIONS, "hues", rule.MORE)
    assert rule.problems() == [
        (
            f"the improvement rule in {rule.POLICY_DOCUMENT} states 'hues' as "
            "'fewer is better'; the code judges 'more is better'"
        )
    ]


@pytest.mark.parametrize(
    "text",
    [
        "no markers at all\n",
        f"{rule.END}\nthe rule\n{rule.BEGIN}\n",
        f"{rule.BEGIN}\none\n{rule.END}\n{rule.BEGIN}\ntwo\n{rule.END}\n",
        f"{rule.BEGIN}\n\n{rule.END}\n",
    ],
)
def test_a_statement_not_marked_once_is_refused(tmp_path: Path, text: str) -> None:
    policy = tmp_path / "policy.md"
    policy.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="improvement rule"):
        rule.statement(policy)
    assert len(rule.problems(policy)) == 1


@pytest.mark.parametrize(
    ("gains", "worse", "flags", "reason"),
    [
        (["light_axis"], [], {}, ""),
        # Ties on the other goals are fine.
        (["house_total"], [], {"exact_gain": False}, ""),
        # Exactness is a goal: a numerically checked witness replaced, every measure tied.
        ([], [], {"exact_gain": True}, ""),
        # So is the side.
        ([], [], {"smaller": True}, ""),
        # A tie on every goal is no improvement.
        ([], [], {}, "no gain"),
        # Worse on any goal is no improvement, whatever it gains.
        (["light_axis"], ["hues"], {"exact_gain": True}, "worse on hues"),
        (["light_axis"], [], {"larger": True}, "worse on side"),
    ],
)
def test_worse_on_none_and_better_on_one(
    gains: list[str], worse: list[str], flags: dict[str, bool], reason: str
) -> None:
    """An empty reason is an improvement; any other names why it is not one."""
    judged = rule.judge(
        gains,
        worse,
        smaller=flags.get("smaller", False),
        larger=flags.get("larger", False),
        exact_gain=flags.get("exact_gain", False),
    )
    assert judged.improves is (not reason)
    assert judged.reason == reason


def test_only_the_rule_s_measures_are_judged() -> None:
    with pytest.raises(ValueError, match="not measures"):
        rule.judge(["symmetry"], [], smaller=False, larger=False, exact_gain=False)


def test_straightening_near_axis_squares_is_not_penalized_as_light_or_uneven_regression() -> (
    None
):
    """Straightening `k` near-axis squares moves them from `near_axis` into `axis`, where
    they can add at most `k` to `light_axis` or `uneven_axis` without increasing combined
    irregularity (`measure + near_axis`). Genuine regressions beyond `k` still fail."""
    # n = 293 scenario: 2 near-axis squares straightened, light +2, uneven +2, hues -4.
    drawing = {
        "light_axis": 9,
        "uneven_axis": 24,
        "near_axis": 2,
        "classes": 13,
        "hues": 13,
        "house_total": 700,
        "stage_total": 750,
    }
    straightened = {
        **drawing,
        "light_axis": 11,
        "uneven_axis": 26,
        "near_axis": 0,
        "classes": 9,
        "hues": 9,
    }
    gains, worse = rule.compare(straightened, drawing)
    assert worse == []
    assert "near_axis" in gains
    assert "hues" in gains
    assert rule.judge(gains, worse, smaller=False, larger=False, exact_gain=False).improves

    # n = 307 scenario: 2 near-axis squares straightened, light +1, uneven -2, house +30.
    view_307 = {
        **drawing,
        "light_axis": 10,
        "uneven_axis": 22,
        "near_axis": 0,
        "house_total": 730,
    }
    gains, worse = rule.compare(view_307, drawing)
    assert worse == []
    assert {"uneven_axis", "near_axis", "house_total"} <= set(gains)

    # Genuine regression past the straightened count (+3 > 2) is still rejected.
    regressed = {**straightened, "light_axis": 12}
    gains, worse = rule.compare(regressed, drawing)
    assert worse == ["light_axis"]
    assert not rule.judge(gains, worse, smaller=False, larger=False, exact_gain=False).improves


@pytest.mark.parametrize(
    ("regression", "expected"),
    [
        ({"rule": "house", "square": 1, "id": "1", "before": 4, "after": 3}, True),
        ({"rule": "house", "square": 2, "id": "2", "before": 3, "after": 2}, True),
        ({"rule": "house", "square": 3, "id": "3", "before": 4, "after": 2}, False),
        ({"rule": "house", "square": 4, "id": "4", "before": 4, "after": 1}, False),
        ({"rule": "house", "square": 5, "id": "5", "before": 4, "after": 0}, False),
        ({"rule": "house", "square": 6, "id": "6", "before": 3, "after": 1}, False),
        ({"rule": "house", "square": 7, "id": "7", "before": 2, "after": 1}, False),
        ({"rule": "house", "square": 8, "id": "8", "before": 1, "after": 0}, False),
        ({"rule": "stage", "square": 9, "id": "9", "before": 4, "after": 3}, True),
        ({"rule": "stage", "square": 10, "id": "10", "before": 3, "after": 2}, True),
        ({"rule": "stage", "square": 11, "id": "11", "before": 3, "after": 1}, True),
        ({"rule": "stage", "square": 12, "id": "12", "before": 4, "after": 2}, False),
        ({"rule": "stage", "square": 13, "id": "13", "before": 4, "after": 1}, False),
        ({"rule": "stage", "square": 14, "id": "14", "before": 4, "after": 0}, False),
    ],
)
def test_is_seam_relocation_drop(regression: dict[str, object], *, expected: bool) -> None:
    """2026-12-15 Policy Row 7 seam-relocation predicate per-square rules."""
    assert rule.is_seam_relocation_drop(regression) is expected


def test_row7_seam_relocation_admission_and_rejections() -> None:
    """Row 7 auto-admits qualifying seam trades iff judgement improves with worse=[] and
    non-increasing light_axis; rejects 4->2, 3->1, delta_light_axis > 0, and ties."""
    before = {
        "light_axis": 8,
        "uneven_axis": 60,
        "near_axis": 0,
        "classes": 5,
        "hues": 5,
        "house_total": 2008,
        "stage_total": 2012,
    }
    after = {
        "light_axis": 6,
        "uneven_axis": 14,
        "near_axis": 0,
        "classes": 5,
        "hues": 5,
        "house_total": 2064,
        "stage_total": 2066,
    }
    gains, worse = rule.compare(after, before)
    imp = rule.judge(gains, worse, smaller=False, larger=False, exact_gain=False)
    assert imp.improves
    assert not imp.worse

    admitted_regs = [
        {"rule": "house", "square": 10, "id": "10", "before": 4, "after": 3},
        {"rule": "house", "square": 11, "id": "11", "before": 3, "after": 2},
        {"rule": "stage", "square": 12, "id": "12", "before": 4, "after": 3},
        {"rule": "stage", "square": 13, "id": "13", "before": 3, "after": 2},
    ]
    assert rule.disallowed_row7_regressions([], before, after, imp) == []
    assert rule.seam_relocation_admitted([], before, after, imp) is True
    assert rule.disallowed_row7_regressions(admitted_regs, before, after, imp) == []
    assert rule.seam_relocation_admitted(admitted_regs, before, after, imp) is True

    # Mixed list: only 4->2 and house 3->1 are disallowed.
    bad_4_to_2 = {"rule": "house", "square": 20, "id": "20", "before": 4, "after": 2}
    bad_3_to_1 = {"rule": "house", "square": 21, "id": "21", "before": 3, "after": 1}
    bad_stage_4_to_2 = {"rule": "stage", "square": 22, "id": "22", "before": 4, "after": 2}
    mixed = [*admitted_regs, bad_4_to_2, bad_3_to_1, bad_stage_4_to_2]
    disallowed = rule.disallowed_row7_regressions(mixed, before, after, imp)
    assert disallowed == [bad_4_to_2, bad_3_to_1, bad_stage_4_to_2]
    assert rule.seam_relocation_admitted(mixed, before, after, imp) is False

    # Delta light_axis > 0 blocks ALL seam relocations, even if near_axis absorbed light_axis.
    before_near = {**before, "near_axis": 2, "light_axis": 8}
    after_more_light = {**after, "near_axis": 0, "light_axis": 9}
    g_nl, w_nl = rule.compare(after_more_light, before_near)
    imp_nl = rule.judge(g_nl, w_nl, smaller=False, larger=False, exact_gain=False)
    assert imp_nl.improves
    assert not imp_nl.worse
    assert (
        rule.disallowed_row7_regressions(admitted_regs, before_near, after_more_light, imp_nl)
        == admitted_regs
    )
    assert (
        rule.seam_relocation_admitted(admitted_regs, before_near, after_more_light, imp_nl)
        is False
    )

    # Non-improving tie or worse goal blocks ALL drops.
    tie_imp = rule.judge([], [], smaller=False, larger=False, exact_gain=False)
    assert (
        rule.disallowed_row7_regressions(admitted_regs, before, before, tie_imp)
        == admitted_regs
    )
    assert rule.seam_relocation_admitted(admitted_regs, before, before, tie_imp) is False
    worse_imp = rule.judge(
        ["house_total"], ["stage_total"], smaller=False, larger=False, exact_gain=False
    )
    assert (
        rule.disallowed_row7_regressions(admitted_regs, before, after, worse_imp)
        == admitted_regs
    )
