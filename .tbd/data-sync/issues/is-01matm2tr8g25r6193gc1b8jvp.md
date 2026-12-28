---
type: is
id: is-01matm2tr8g25r6193gc1b8jvp
title: "Import Marc Leonard Overbeck (Kleddamag): s(17) = Bidwell's side and every optimal packing characterized, Lean 4 without native_decide (Kleddamag/seventeen-squares-lean a10c84f); held with the n = 17 intake (think-x4v4) (#1464)"
kind: task
status: closed
priority: 3
version: 6
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-27T02:08:13.064Z
updated_at: 2026-12-28T04:22:58.957Z
closed_at: 2026-12-28T04:22:58.957Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Entry of jlevy/squares#1464 (Kleddamag, Marc Leonard Overbeck, account id 134142271, opened 17:11:10Z on 26 December 2026), entered in packing/campaign/result-requests.yaml with triage pending by lane-s-1227 (under think-sy2r) on 27 December 2026, and held: n = 17 is under the owner's intake hold of 13 October 2026 (think-x4v4, paused). Nothing imported, retained, built, checked or validated; it resumes only when the owner lifts the hold.

Claims, as the issue states them: (1) `goal` (Seventeen/Statement.lean): the least feasible side for 17 independently rotated closed unit squares with disjoint interiors, contact allowed, is Bidwell's 1998 side, about 4.67553009360455, given by two equations and isolating intervals for the half-angle tangents; (2) `allBest` (Seventeen/AllBest.lean): every packing at that side, in both directions, up to the eight symmetries of the box and relabelling: thirteen squares fixed, three slide and one translates and rotates, the feasible combinations given by Choice.Ok. Asked: an additional Lean formalization, no priority claim for the optimum. Stated: Lean 4.36.0, Mathlib fc4f59e5; axiom lists of goal and allBest guarded against propext, Classical.choice and Quot.sound; certificate checks in exact integer arithmetic with a soundness proof, no native_decide; project build about 780 CPU-seconds on an M4 Pro; leanchecker on 23 December; nanoda accepted allBest and, on the first public revision, goal; no human review; the homeomorphism to a closed six-ball of T-418 is outside it.

Pin as asked: Kleddamag/seventeen-squares-lean at a10c84f6794ab8b398bc09aa08c7849a20bdb4a2, the head by `git ls-remote` at 02:00:34Z on 27 December; two commits, 36c8e2b (06:11:53Z on 23 December 2026) and a10c84f (10:15:08Z), each with a Co-Authored-By trailer naming Claude Opus 5.6; 149 files, 8,771,490 bytes; lean-toolchain v4.36.0; files.txt lists 53 Lean files and 86 data files (names counted, digests not checked). Read only to pin.

Register at 17, which the hold does not change: T-417 (optimality, V3/C3, DrTorkal, #1253), T-418 (uniqueness: the closed six-ball, V3/C3), T-419, T-420; T-154 (formalization, V3/C1, Fitzharding, #565); T-153 (optimality, V0/C1, Overbeck's October candidate, #557); T-065 (exact upper bound). The case is proved on both lanes.

For the owner when the hold lifts, not decided: whether the hold covers this report, as it covers the n = 17 reports since 13 October; kind (a formalization beside T-417 and T-418, and whether allBest is recorded against T-418); rung; credit (Overbeck after Bidwell, with DrTorkal's method and Fitzharding's definitions, and the issue's statement that AI agents wrote the proof, programs and text); replay cost (about 780 CPU-seconds of project build by the source, with Mathlib from its cache).

blocked_on: think-x4v4

## Notes

lane-s-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r; worktree from main 8df48af792): entered #1464 in packing/campaign/result-requests.yaml with triage pending on the local branch lane-s-1227, commit 9db6af796e, with its no-public-change record; added the labels named in the entry's notes; posted no comment. Held with the n = 17 intake (think-x4v4): the source was pinned and nothing else was read, checked or validated; this bead is paused with the hold. The entry's block, blocked:standing-hold, names a GitHub label to add after the merge. packing-validate --records passed on the lane's tree (exit 0); check_requests and check_bead_tree pass offline.

Draft acknowledgement for jlevy/squares#1464, rendered on 2026-12-27 by `check_requests --draft 1464` from the lane-s-1227 worktree (8df48af792 plus this lane's commits). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- The least side of a square holding 17 independently rotated closed unit squares with disjoint interiors, contact allowed, is John Bidwell's 1998 side, about 4.67553009360455, given by two equations and isolating intervals for the half-angle tangents, stated as the Lean 4 theorem `goal` (Seventeen/Statement.lean): Held: the record's intake at n = 17 is suspended by the owner's standing hold of 13 October 2026 (think-x4v4), so nothing is retained, built, checked or registered here until the owner lifts it. When it resumes, the kind, beside T-417 and the earlier Lean proof T-154, the rung, the replay (about 780 CPU-seconds of build by the source) and the credit are the owner's (think-pprr).
- Every packing of 17 unit squares at that side, in both directions and up to the eight symmetries of the box and relabelling: thirteen squares fixed, three that slide and one that translates and rotates, with the inequalities of Choice.Ok giving exactly the feasible combinations, stated as the Lean 4 theorem `allBest` (Seventeen/AllBest.lean): Held with the n = 17 intake (think-x4v4), as above. When it resumes, how it is recorded beside T-418, whose closed six-ball it formalizes without the homeomorphism, is the owner's (think-pprr).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-27 (Wave 6 / think-752p, owner decision A4): Narrow exception granted (think-v5er) to build and review Kleddamag/seventeen-squares-lean (a10c84f, goal and allBest) without reopening #557 or lifting think-x4v4 for other n = 17 issues. Unpaused for Wave 6 Lean build + statement audit.
