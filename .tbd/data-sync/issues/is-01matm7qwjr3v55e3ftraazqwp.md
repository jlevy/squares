---
type: is
id: is-01matm7qwjr3v55e3ftraazqwp
title: "Import Joost de Winter: 673 raised lower bounds s(n) >= L between n = 102 and n = 1000, area and line weights with 62 wall-periodic patterns, one exact checker (src/check.cpp), JoostdeWinter/square-packing d195a28 lower_bounds_dec26_walls; registration before a checker audit is the owner's (decision 20) (#1461)"
kind: task
status: in_progress
priority: 2
version: 8
delegate: coord-1225
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:10:53.970Z
updated_at: 2026-12-30T02:52:30.460Z
started_at: 2026-12-27T02:10:58.624Z
---
Triage (stage 1) of jlevy/squares#1461, entered in packing/campaign/result-requests.yaml with triage pending by lane-r-1227 (under think-sy2r, coord-1225) on 27 December 2026, commit 80625a11e6 on the local branch lane-r-1227. Joost de Winter (JoostdeWinter, id 31475448) reports s(n) >= L at 673 counts, 147 from 102 to 315 and 526 from 327 to 1000, by area and line weights, 62 of them wall-periodic patterns giving 513 bounds by whole periods, checked by one exact integer program, src/check.cpp, in the folder lower_bounds_dec26_walls of JoostdeWinter/square-packing at d195a28736859a7d4ecf3ee71029f51f2d2808e1 (MIT; the head when read; 232 files, 4,841,072 bytes; all 231 SHA256SUMS lines hold). Claude Opus 5.6 is named for the work. Nothing retained, built or run.

Mapping against main 8df48af792 (details in the entry's notes): up to 324, `devtools.lower_bound_claims` gives all 147 current, above both lanes (T-440 at 138 counts, T-457 at 8, T-441 at 1); beyond 324, all 526 are above T-180 on the published lanes, above T-454 at the 88 of its counts they share, and above #1290's best.csv row at every count. #1453's s(315) > 17.936279 (think-jpdt) and #1421's bounds at 775, 832, 891, 951 and 952 (think-pryh) are the earlier bounds the issue names there, all exceeded.

Overlap with #1434 (draft PR 1437, not touched by this lane): of #1434's 457 counts, 433 are raised here above #1290's row; the other 24 (442, 445, 485, 530, 531, 577 to 579, 626, 627, 677, 678, 730, 785, 786, 842 to 844, 901 to 903, 962 to 964) have no bound here. Of this issue's 526 counts beyond 324, 93 are outside #1434's list (88 of T-454's and #1421's five).

Owner's questions, not decided: (1) owner decision 20 (think-6vw5): whether a result resting on a coverage checker outside Lean is registered before an audit; src/check.cpp extends #1454's unaudited checker (140 lines added, 38 removed); (2) kind and scope of one entry for 673 counts, 526 beyond 324, which the earlier entries keep their claims beside; (3) what is recorded of #1290's unregistered rows at the 433 #1434 counts raised here; (4) order at 315 against #1453 and at #1421's five counts, both the same author's; (5) credit with Claude Opus 5.6 named; (6) retention (about 4.8 MB, MIT). Price: verify.py, 27 CPU-minutes by the README; cheap, not run.

## Notes

lane-r-1227, 2026-12-27: entered #1461 in packing/campaign/result-requests.yaml at triage pending on the local branch lane-r-1227 (from 8df48af792), commit 80625a11e6, with the no-public-change record packing/release-records/no-public-change/2026-12-27-lane-r-1227-triage-1461-1466-1468.yaml; added the intake label at 02:09Z; posted no comment. Stages 2 and 3 not taken; the reasons and the owner's questions are in the entry's notes and this bead's description. Overlap with #1434 (draft PR 1437, not touched): 433 of its 457 counts are raised here; see the description.

Draft acknowledgement for jlevy/squares#1461, rendered on 2026-12-27 by `check_requests --draft 1461` from main 8df48af792 with lane-r-1227's packing/campaign/result-requests.yaml at b97bc60542 copied in. NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(n) ≥ L at 673 counts, 147 from 102 to 315 and 526 from 327 to 1000, with the sides bounds.csv gives (from s(102) ≥ 10.40785 to s(1000) ≥ 31.7224), for unit squares rotated freely: on a board of side L a nonnegative weight on small cells and on horizontal and vertical segments is claimed to give every closed unit square in the board, at any position and angle, at least T, with a total below nT, so that by the scaling step of PROOF.md n unit squares fit in no smaller board. 62 of the weights repeat with period 1 along the walls, so one check on a base board is claimed to cover every board longer by whole periods; they give 513 of the bounds and are stated to apply beyond n = 1000 as well. The other 160 counts, from 102 to 411, have boards of their own. verify.py checks the digests, the patterns and the totals in exact integers and covers all positions and angles on 222 boards with src/check.cpp: Triage is pending. The folder is pinned and not retained, and no program in it has been run here. Its one checker, src/check.cpp, extends the checker of #1454, which has not been audited here, and whether a result resting on a coverage checker outside Lean is registered before that checker is audited is the owner's question (think-6vw5). The kind and scope of one entry for 673 counts, 526 of them beyond 324, the relation to the earlier bounds at the same counts, among them the unregistered rows of #1290, and the credit are the owner's too (think-rgn5).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-30 (coord-1225, think-sy2r): #1461 was closed on 28 December with T-550, the 673 lower bounds from 102 to 1000, registered as reported at V0/C0 under owner decision A3 (think-752p), which answered the registration-before-audit question this bead held with think-6vw5, its audit and replay left on this bead. Nothing holds that work: verify.py is priced by the source at 27 CPU-minutes, which a pass without a compute cap runs, src/check.cpp extends the checker of #1454, now T-534 at V3/C3, and the questions #1461's entry leaves for the owner (#1290's rows at #1434's counts, the order at 315 and at #1421's five counts, the credit) concern what is recorded beside T-550, not the replay. The audit and replay would compile and run the source's own src/check.cpp and verify.py; this session runs no source's programs without the owner's go-ahead, so the work waits on it.
blocked_on: owner
