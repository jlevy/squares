---
type: is
id: is-01mb2cha8jsxm1rj092cszastg
title: "Stage 7 records for PR 1504 (6bccd857cf): the 17 replies and six closes of 30 December, #1489's read through 8203080573, K1 (T-594's corner wording), and the watch reads of jlevy/squares, FFMeat/packing-28-unit-squares and Mira-Cult/math"
kind: task
status: in_progress
priority: 2
version: 5
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-30T02:30:14.546Z
updated_at: 2026-12-30T03:40:46.450Z
started_at: 2026-12-30T02:30:19.988Z
---

## Notes

2026-12-30 (coord-1225, from lane-bj-1230's proposal; the work is on draft PR 1507, head 7bd814c602, not merged):

2026-12-30, lane-bj-1230, on branch lane-bj-1230 over 6bccd857cf (not pushed). Four commits:

- c26a87f358 stage 7(think-4en0): the replies of 30 December recorded in
  packing/campaign/result-requests.yaml for #405, #1269, #1270, #1271, #1278, #1281, #1302,
  #1332, #1357, #1358, #1362, #1440, #1485, #1486, #1496 and #1498. Each records the comment's
  id, date, kind, the ids and rungs it states and the beads it names, and moves read_through to
  the comment. #1269, #1270, #1271, #1332, #1358 and #1362 move to closed on 2026-12-30.
  #1278, #1281 and #1302 stay open on their owner-decision blocks; the three live issues carry
  `blocked:owner-decision`. Where a reply calls a T-593 to T-601 entry superseded, its item
  records no position, because check_requests reads every one of those entries as current.
  No reply asks the author anything, so no awaiting_author entry is added.
  `check_requests --report` shows the six closed and no reply due on any of the sixteen. A
  comparison of the sixteen entries with the live issues (`compare_github`) shows 0
  differences. #1488 and #1489 are left to lane BL.
- 06fe38b505 results (K1 of review K): the parenthetical in T-594's claim and in its
  bibliography note now reads "(the 22-square corner, its pattern from the kit's 493-square
  layout, rebuilt by the author with rational centres and rotations)". This matches
  n636/SOURCES.md at 56662d39, whose digest matches the review packet's custody.json.
  RESULTS.md is regenerated, and the records tier names no other stale view.
- 353ce2852a intake-watch: three reads added. main is read through 6bccd857cf (#1504) with
  nothing to import. FFMeat/packing-28-unit-squares is read through a7455e4 (v1.2) under
  think-94pq; #1357's entry already maps that commit. Mira-Cult/math is read through 740df9c
  under think-x05n; it touches logic only and no squares-in-squares record. Item 3b: the
  JoostdeWinter/square-packing reads through 801599e, 4a6ea01 and 4d6eee8 are removed under
  the c6da0fc7 precedent, because the 8323c89 read covers them.
- 0078a22971 release: a no-public-change record for result-requests.yaml and results.yaml.
  All four papers are byte-identical against origin/main.

Not done here: DATA_REVISION is not re-pinned; no push or PR.

2026-12-30 (coord-1225), from review B of PR 1507 (suggestion, pre-existing, not changed by the PR): T-594's lineage. K1's parenthetical says what n636/SOURCES.md at 56662d39 says, that the corner pattern is from the 493-square layout of Chilton's kit v193, rebuilt with rational centres and rotations. The same SOURCES.md table cell also says "SquareMath credits the underlying construction to Frits Göbel", and T-594's construction credits do not name him. attribution.md keeps every supported link of a chain through an intermediate author. Whether T-594's credits add Göbel is an owner credit decision; nothing is changed until it is made.
blocked_on: owner
