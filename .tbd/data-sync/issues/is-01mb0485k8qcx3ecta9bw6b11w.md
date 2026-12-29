---
type: is
id: is-01mb0485k8qcx3ecta9bw6b11w
title: Shard C of the quick lane sits at its 900 s subprocess cap on hosted runners
kind: bug
status: open
priority: 1
version: 3
labels:
  - ci
dependencies: []
created_at: 2026-12-29T05:26:57.384Z
updated_at: 2026-12-29T06:03:10.194Z
---
Hosted readings of the pull request's 'fast behavioral tests, shard C' (suite-c): 880.11 s passed on PR 1484's head 88b703433f; 901.01 s timed out on PR 1495's e12c71eba4; 742 s (3 real failures) on 06e0a3d6dc; 901.01 s timed out on b617b517bf. The other shards on the same runs took 442 to 752 s. The recorded partition (devtools/suite-file-costs.json, 866 files, recorded from 'list4') predicts 1278 to 1503 s per shard and 190 s for shard C's wall, so the record no longer describes what C holds. Per-file durations show that runner speed decides the outcome. test_site_head's whole-site setup took 266 s on 1484's head and 223 s on 06e0a3d6dc, and every listed duration moved by the same factor; normalised that way, PR 1495's ten new result pages add about 4% to the shard. Any PR that grows the site will tip it. Proposed fix: re-record the partition from a complete hosted cohort (devtools.suite_files record over the four shards' --test-file-costs reports from one run) so that shard C's site-build files spread across shards, and measure the wall before and after. Raising the 900 s cap is the other lever, but it is a gate decision (OR-17). Related: think-g4n9 (the PR wall) and think-mvyk (the re-record tool).

## Notes

2026-12-29 (PR 1495, review C, C6): the partition is re-recorded from run 52240721171 (PR 1484 head, all four shards green) with devtools.suite_files record --target-ceilings 131,154,154,131. The record now names 930 files, and 1.6% to 4% of each shard is unrecorded (was about 10%). Projected from observed per-file seconds, the heaviest shard falls from 3,053 to 2,509 test-seconds on that run and from 2,643 to 2,375 on the run of 06e0a3d6dc, which is about 720 s on the runner where shard C took 880 s. Keep open until hosted runs confirm the wall.

2026-12-29 first hosted run on the re-recorded partition (PR 1495 head a5b70ec893): suite-a 687.55 s, suite-b 817.98 s, suite-c 632.83 s, suite-d 511.59 s, all green. Shard C dropped from timeouts (and 742 s on its one finish) to 633 s; shard B is now the heaviest, 82 s under the 900 s cap on this runner draw. Keep open for more readings: a slower draw could bring B near the cap, and B and C carry the larger planning capacity (154 against 131).
