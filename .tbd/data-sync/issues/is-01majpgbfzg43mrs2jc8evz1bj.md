---
type: is
id: is-01majpgbfzg43mrs2jc8evz1bj
title: suite-c runs at the edge of its 900 s limit and fails by timing on record-only PRs (six failures on 23 Dec)
kind: bug
status: in_progress
priority: 2
version: 4
delegate: lane-ci9wlv
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-24T00:16:37.885Z
updated_at: 2026-12-24T13:11:05.574Z
started_at: 2026-12-24T11:29:10.279Z
---
Hosted `suite-c` (fast behavioral tests, shard C) runs at the edge of its 900 s command limit and fails by timing on record-only branches. Measured job wall on intake PR heads, 23 Dec 2026 (UTC start): e92cc735 978 s pass; d0135a12 686 s pass; aed7b4b2 892 s pass; 8a2a88bb 975 s FAIL (one test over the 45 s ceiling: tests/test_render_poster_n1024.py::test_site_posters_three_card_wiring_and_default_invariance 51.35 s; shard 895.2 s); 3d950eb9 765 s pass; b3b1f4d4 982 s FAIL (shard timed out at 901.1 s); 2e83856a 598 s pass. Earlier the same day: PR 1389 head 911ace71 and PR 1394 head dd493521 timed out at 900 s, PR 1374 failed a 45 s per-test ceiling at 50.18 s. Shards a, b, d ran 465 to 828 s on the same heads. Every failure was on a branch changing only YAML records; each passed on the next real commit; none was re-run. OR-17 (a wall ceiling per gate) and OR-14 apply: shard C needs rebalancing or the ceiling needs headroom. No code changed by the intake session.

## Notes

Diagnosis by lane-ci9wlv, 24 Dec 2026 (PR 1433 carries the one code change; hosted result appended below when read).

CAUSE. suite-c does not time out because a pull request changes records. It times out when its job lands on a slow hosted runner, because shard C is the heaviest of the four shards and its tail is one file, tests/test_site_head.py, that one xdist worker must run alone (--dist=loadfile).

1. Selection is the same on every pull request. devtools.suite_files assigns a file to a shard from its path and the cost record alone; all five runs read ran the same 250 files (5,928 tests on PR 1420's merge commits, 5,930 on the two review heads, main having gained two tests). PR 1420 changes three YAML files (result-requests.yaml +512 lines of 55,025, intake-watch.yaml, one release record), none a test.

2. Runners come in speed classes. Sum of per-test wall, from the validation-timings artifacts' reachable-progress files (seconds; shard a / b / d / c):
   - PR 1423 ec5c06fb (run 51571982658): 1773 / 1712 / 1537 / 2030; c passed, command 548 s
   - PR 1419 29cf9e8c (run 51558014272): 2600 / 1949 / 1672 / 2529; c passed, command 682 s
   - PR 1420 45633070 (run 51563241041): 2617 / 2495 / 1990 / 3164; c timed out at 901 s
   - PR 1420 1373eaf9 (run 51566978722): 1777 / 1698 / 1688 / 3221; c timed out
   - PR 1420 3be17000 (run 51572550634): 1749 / 2477 / 1702 / 3208; c timed out
   Shard a is 1.47 times slower on two of five runs and shard b 1.45 times on two of five, with the same tests and on PR 1420's own heads both fast and slow. On PR 1420 shards a, b, d drew a fast runner six times of nine and shard c a slow one three times of three. The slow shard-c runs are slow in every file, unrelated ones included (test_sqverify_fast_census 158 s against 90 s; collection 27.2 s against 18.5 s), which a records change cannot do.

3. Shard C is the heaviest and is cut on a stale cost. On the fast runner it is 2030 test-seconds against 1537 to 1773 for the others. tests/test_site_head.py took 355.5 s there (447 s on the middle runner, over 600 s on the slow ones: 105 + 24 + 313 + 11 + 149 s still running at the limit) against 236.506 s in devtools/suite-file-costs.json, last recorded 13 Dec. On the slow runs the other three workers finished at 850 to 861 s of 900, so the shard is at the edge there with or without this file.

4. The file's time is three site renders, done once each per process (tests/site_renders.py already keeps them): the result pages (setup 154 s fast, 293 s slow), the 324 case records (88 s fast) and the site's pages (70 s fast). No test repeats a render. The cost is in the renderer and grows with the register: 476 result pages now, 61 when site_renders.py's docstring priced them at eight seconds. devtools.site_render_costs on main 466a11a5d3, this container, load 1.6: result pages 143.6 s, case records 92.8 s, index.html 25.6 s, all 310.7 s (259 s on 9 Dec). cProfile of the result pages: chain_section 42% (each page renders every result on its cases: 17,046 steps for 476 pages), of which held -> results_carrying is half; three HTMLParser passes over each 164 KB page 30%; repo_links path_kind/resolve 11%.

5. Local A/B of the records branch was not clean: tests/test_site_head.py alone, one worker, took 397 s on main at load 1.2 and 594 s with PR 1420's three files overlaid while other lanes took the load to 12 (user CPU 387 s against 436 s). Not evidence either way; items 1 and 2 are.

CHANGE (PR 1433, draft, head 66561b82). render_recent_results.Records keeps held's answer per case. Same script back to back at load 3.3: result pages 175.0 s CPU before, 126.9 s after, one SHA-256 over all 476 pages, 324 of 324 kept answers equal to a fresh computation; four papers byte-identical (compare_paper_renders). It is a mitigation of roughly 50 s on a fast runner and more on a slow one, not the cure.

OWNER'S OPTIONS (not taken).
(b) Rebalance: re-record suite-file-costs.json from a complete hosted cohort (devtools.suite_files record), which would move weight off shard C since test_site_head.py is recorded 120 s low; or split test_site_head.py so its three renders can run on different workers, or name SQPACK_SITE_RENDERS for the shard steps as the browser step does. A fifth shard is the larger version.
(c) Raise the 900 s command limit. On the slowest class the site_head worker needed about 950 to 1000 s (estimated: it was cut off in its last render), so the limit would have to be near 1100 s to hold with margin, which is what OR-17 and OR-14 weigh against.
(a, further) The renderer has more of the same: packets() asks path_kind twice per artifact for each of 17,046 steps, and a chain step is rendered once per page it appears on. Those touch the partial-checkout tests' seams, so they were left.

Measuring scripts are scratch, not retained: progress_summary.py and shard_totals.py (read reachable-progress JSONL), profile_results.py, render_and_check.py under the lane's scratch directory. A retained reader of the timing artifacts would be worth a bead of its own.

HOSTED RESULT on PR 1433 head 66561b82 (run 51587717563; 59 check runs: 31 success, 28 skipped, none failed, none re-run). suite-c drew a slow runner again (collection 28.4 s, test_negative_controls 194 s, test-wall sum 3384 s, the slowest of the six runs read) and passed with the command at 899.7 s of 900: job 12:53:25 to 13:09:59, 994 s. The result-pages setup was 237.5 s against 287.0, 295.8 and 293.2 s on PR 1420's three slow runs, so the memo is worth about 55 s there, and tests/test_site_head.py ran whole in 584 s. Without it this run would have ended near 955 s. A margin of 0.3 s is not a fix: the shard still needs option (b) or (c). Shards a, b, d on the same head: 487, 533 and 626 s.
