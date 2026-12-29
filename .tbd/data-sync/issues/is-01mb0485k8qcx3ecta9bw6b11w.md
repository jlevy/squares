---
type: is
id: is-01mb0485k8qcx3ecta9bw6b11w
title: Shard C of the quick lane sits at its 900 s subprocess cap on hosted runners
kind: bug
status: open
priority: 1
version: 6
labels:
  - ci
dependencies: []
created_at: 2026-12-29T05:26:57.384Z
updated_at: 2026-12-29T07:36:55.957Z
---
Hosted readings of the pull request's 'fast behavioral tests, shard C' (suite-c): 880.11 s passed on PR 1484's head 88b703433f; 901.01 s timed out on PR 1495's e12c71eba4; 742 s (3 real failures) on 06e0a3d6dc; 901.01 s timed out on b617b517bf. The other shards on the same runs took 442 to 752 s. The recorded partition (devtools/suite-file-costs.json, 866 files, recorded from 'list4') predicts 1278 to 1503 s per shard and 190 s for shard C's wall, so the record no longer describes what C holds. Per-file durations show that runner speed decides the outcome. test_site_head's whole-site setup took 266 s on 1484's head and 223 s on 06e0a3d6dc, and every listed duration moved by the same factor; normalised that way, PR 1495's ten new result pages add about 4% to the shard. Any PR that grows the site will tip it. Proposed fix: re-record the partition from a complete hosted cohort (devtools.suite_files record over the four shards' --test-file-costs reports from one run) so that shard C's site-build files spread across shards, and measure the wall before and after. Raising the 900 s cap is the other lever, but it is a gate decision (OR-17). Related: think-g4n9 (the PR wall) and think-mvyk (the re-record tool).

## Notes

2026-12-29 (PR 1495, review C, C6): the partition is re-recorded from run 52240721171 (PR 1484 head, all four shards green) with devtools.suite_files record --target-ceilings 131,154,154,131. The record now names 930 files, and 1.6% to 4% of each shard is unrecorded (was about 10%). Projected from observed per-file seconds, the heaviest shard falls from 3,053 to 2,509 test-seconds on that run and from 2,643 to 2,375 on the run of 06e0a3d6dc, which is about 720 s on the runner where shard C took 880 s. Keep open until hosted runs confirm the wall.

2026-12-29 first hosted run on the re-recorded partition (PR 1495 head a5b70ec893): suite-a 687.55 s, suite-b 817.98 s, suite-c 632.83 s, suite-d 511.59 s, all green. Shard C dropped from timeouts (and 742 s on its one finish) to 633 s; shard B is now the heaviest, 82 s under the 900 s cap on this runner draw. Keep open for more readings: a slower draw could bring B near the cap, and B and C carry the larger planning capacity (154 against 131).

Review D of PR 1495 (D3, D5, D6): (1) on a5b70ec893 shard B carried 2,834.6 test-seconds, 1.13x its recorded 2,509, which left it 83 s under the cap. The kept 131/154/154/131 planning capacities give B and C 17.6% more load than A and D, though the binding 900 s subprocess timeout is the same for all four. Equal capacities would lower the heaviest recorded share to 2,322 test-seconds. That is a gate decision, recorded here for the owner, not taken in PR 1495. (2) suite_files record refuses cohorts with different commit SHAs, so two cohorts of the same tree (e.g. run 52240721171 at PR 1484 head and the main push run 52243320189 at tree 7522af64) cannot be averaged as the docstring prefers; keying cohorts by tree would allow it (see also think-mvyk). (3) none of the 91 files in packing/devtools/suite-file-cost-admissions/ is referenced by the record any more (59 were already unreferenced on main), and nothing checks them; decide whether to retire them.

Fifth hosted run on the re-recorded partition (run 52463309184, PR 1495 head 2b7e4a5451, all green): the behavioural-shard steps took A 606 s, B 621 s, C 737 s and D 430 s against the 900 s limit, with job walls of 695, 706, 818 and 495 s. On the fourth run (a5b70ec893) B was heaviest at 818 s; on this one C is, at 737 s. The heaviest shard moves between runs by about 80 s, so one reading does not settle the capacities question above.

Sixth and seventh runs (PR 1495): on 47f0229de6 (run 52467857340) all green, but shard B took 928 s of job wall. On 7fed87a790 (run 52470440762) shard C timed out at 900 s with every finished test passing, on a runner whose median file took 1.51x as long as on 47f0 (p10 1.33). The record from PR 1484 cohort put 2,457 / 2,919 / 2,995 test-seconds on the heaviest shard over the three runs 2b7e, 47f0 and 7fed. Commit 6eb9d50506 re-records from run 52467857340 (all four green), keeping 131/154/154/131; projected heaviest shard on the two runs it was not fit to: 2,181 (2b7e) and 2,274 (7fed). Equal capacities from the same cohort would give 2,294 in sample and 2,368 on 7fed, so most of the gain is in re-recording, not the capacities. The shard holds tests/test_site_head.py::test_result_overviews_are_complete_canonical_documents at 215-345 s, a single test of a quarter of a shard; its module fixture result_pages renders every result page once per xdist worker that uses it, which is the next lever if the lane needs more headroom.
