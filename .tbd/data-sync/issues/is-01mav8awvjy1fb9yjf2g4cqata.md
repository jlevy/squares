---
type: is
id: is-01mav8awvjy1fb9yjf2g4cqata
title: "Q-022 states strictness for every non-square n, which s(32) = 6 = 2 s(8) refutes: restore Daniel's s(n) not in Z hypothesis"
kind: bug
status: closed
priority: 2
version: 4
delegate: lane-aa-1227
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-27T08:02:08.882Z
updated_at: 2026-12-27T16:57:39.164Z
closed_at: 2026-12-27T16:57:39.163Z
close_reason: "Fixed in jlevy/squares#1471 (merged 16:57Z 27 December 2026 as 0405d388ba): Q-022 again assumes s(n) not in Z, as Daniel's TilingsNeverOptimal does; G-008's last sentence and TUTORIAL-ADVANCED.md corrected; D-524 recorded; #1470's ask marked done. Reviewed as D, E, F and G there."
resolution: null
duplicate_of: null
---
Found in the triage of jlevy/squares#1470 (lane-z-1227, think-sb7j), confirmed by coord-1225. packing/frontier/open-questions.yaml Q-022's statement, table_bound, popover_prose and current_state say s(q^2 n) < q s(n) for every non-square n and every q >= 2. The record's own T-051 (s(32) = 6) and T-084 (s(8) = 3) refute that at n = 8, q = 2. Daniel's statement, retained as Conjectures.TilingsNeverOptimal (packing/resources/web/evand-fang-ryu-lean-2026-10-18/square-packing/lean/Sqpack/Conjectures.lean:170-174), has the hypothesis NonIntegral n (s(n) not in Z), and Q-022's original statement at c237a2c433 (19 December) had it. c548995874 (25 December, addressing review E of PR 1335's register work) correctly made the eventual part unconditional for non-square n with q >= ceil(1/(s(n) - sqrt n)) (G-008), but also widened the conjecture's own hypothesis to non-square n. Fix: restore s(n) not in Z for the small-q question; keep G-008's unconditional eventual strictness for non-square n. #1470's queued ask (keep the nonintegral-optimum hypothesis) is answered by the fix.

## Notes

2026-12-27 (lane-aa-1227): fixed on branch lane-aa-1227, local only, tip 6c4713995a. 964ec08aee: Q-022's title, statement, table_bound, popover_prose and current_state assume s(n) not in Z again; G-008's unconditional strictness for non-square n and q >= K(n) kept; current state names s(32) = 6 = 2 s(8) (T-051, T-084), below K(8) = 6; G-008's note and TUTORIAL-ADVANCED.md corrected the same way; test_math_correctness_review_invariants pins the hypothesis. 0330a51711: D-524 (record, soundness, flattering, review) and defects.md; #1470's ask done, bead think-ihnq, with a dated note. 9cbef19649: no-public-change record for the survey (compare_paper_renders against 738ae7d8c2: four papers byte-identical). 6c4713995a: DATA_REVISION re-pinned to 964ec08a. Checks: packing-validate --records passed; check_requests offline and check_bead_tree passed; release impact and pin clean. --fast: every step passed or was re-run to pass except three test failures, none in this branch's files: two process-group reaping tests (test_fixed_core_packet, test_fixed_core_packet_calibration) and test_results_register::test_a_sources_credit_and_lineage_agree, which fails on lane Z's bibliography key [Zhang issue 1470 2026-12-27] (281ea2ffd6: lineage builds-on-project, credit without Levy). No site-changelog entry: one needs a PR number.
