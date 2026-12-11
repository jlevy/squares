---
type: is
id: is-01m9jt14sabcvjqhy8qnprdnpt
title: "Import MichaelLLi/packing-26-unit-squares at 249c2d99: the author's answer to the 2 December review of issue 1114 (h1 trees released, problem files, Lean build log and receipt, fact-rebuild script; no new bound)"
kind: task
status: in_progress
priority: 2
version: 4
delegate: lane-r1114b
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-11T15:02:31.977Z
updated_at: 2026-12-11T16:54:27.310Z
started_at: 2026-12-11T16:54:27.310Z
---
Found by the watch read of 11 December 2026 (lane t1211h). MichaelLLi/packing-26-unit-squares moved three commits past the 23f8aac3 read, to 249c2d997b7611b0a71c18b5749911c8e713a864 (2026-12-11T14:46:32Z). They are the author's answer to the project's stage 4 review of 2 December 2026 of issue 1114 (T-384, V0/C1). Nothing was imported, run or decided by the read; the clone was made without a checkout and read with git log and git show only.

- 3a926a98 (14:21:43Z), 557 files (549 added, 8 changed): the inputs the review asked for. 83 problem files (endgame/specs 39, trees_f2/specs 25, open_case/specs 19) with the drivers and grid scripts; records/h1_tree_certificates_SHA256SUMS.txt, digests of the 177 stored trees of agent h1, said to be assets of release h1-trees-2026-12-11 (the tag is an annotated tag on 249c2d99; the release assets were not read, the API being closed to this session); lean/verification/ (build log of Final/S26.lean with #print axioms s26, index axioms, build scripts, build-receipt.json); scripts/rebuild_lean_facts.py and lean_facts/sources/trees_L5 (445 tree-fact sources); data/lean_certificates_28107_5000.csv (the certificate each Lean fact was compiled from, 92 differing from the case table); records/f1_leaf_domains.zip with its digest table; tests/board_marks_distinct.py; and edits to README.md, REVIEW_GUIDE.md, STATUS.md, claims.yaml, docs/REPLAY.md, docs/LEAN_FACTS.md, docs/SPEC.md and docs/PROOF_OVERVIEW.md.
- fbe39f22 (14:42:36Z), 6 files: docs/RESPONSE_TRACKER_REVIEW_2026-12-02.md, answering findings F1 to F8 and questions 1 to 8 one by one (F8, one model family, stays a limitation), and tests/replay_fresh_clone_2026-12-11.json, a replay of one case each of f1, f2 and h1 from a fresh clone of 3a926a9 (34 trees, 82 leaves).
- 249c2d99 (14:46:32Z), REVIEW_GUIDE.md alone: the note on the project PC replaced by what lies outside the repository.

What it bears on. No new bound, packing or value: the four claims of issue 1114 are unchanged, and the author's document says the update "supplies inputs and records; it does not add an independent check". The record cites the repository at 62c2534d (claim-2026-11-26) and 00d2fe1a (replay-complete-2026-11-27); both commits are ancestors of the head and their trees are untouched. The one file of this repository the record pins by digest is independent_check/e1check.cpp at 62c2534d (verifiers.yaml, for the T-367 replay, through the wlo2 packet); it keeps its blob at the head, and the three commits change no program that existed before them (the changed files are eight documents and lean/verification/build-receipt.json, which 3a926a98 itself added). The living documents the review read (README.md, REVIEW_GUIDE.md, STATUS.md, claims.yaml, docs/REPLAY.md) changed at the head: counts restated as 408 certificates with a split (893 splits) and 3,102 leaves of the 631 side-case trees.

For the import (not decided here): whether the head is pinned and retained beside the two cited commits; whether the review's findings F1 to F7 are re-read against what the head now holds, and by whom; whether the h1 trees (8,494,243,939 bytes by the author) are fetched or pinned by digest; what the published costs (about 82 CPU-hours for the main board; 15.1, 14.9 and 39.1 CPU-hours for one replay of each lower board by the author's records) mean for the replay under the 40 CPU-hour cap; and whether T-384's rungs move. No comment on issue 1114 announces the update (three comments at this read, the last the import reply of 11 December 01:13:36Z), so the request entry has nothing new to read. think-ie0h (issue 1114's import, in progress under another session) and think-i6g0 (the review) own the earlier work.
