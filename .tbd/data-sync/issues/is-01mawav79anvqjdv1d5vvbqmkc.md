---
type: is
id: is-01mawav79anvqjdv1d5vvbqmkc
title: "Owner decision: an exception to the October hold, so #1464's two Lean theorems can be reviewed"
kind: task
status: closed
priority: 2
version: 6
delegate: lane-ag-1227
labels:
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-27T18:05:15.433Z
updated_at: 2026-12-28T04:22:55.761Z
started_at: 2026-12-27T18:05:17.619Z
closed_at: 2026-12-28T04:22:55.761Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Kleddamag asks on jlevy/squares#1464 (issuecomment-8115559694, 08:10:07Z, 27 December 2026) for an exception to the October hold so the two Lean theorems of seventeen-squares-lean (a10c84f) can be reviewed, separately from #557's computation, as an additional formalization beside the existing results. The decision is the owner's.

## Notes

lane-ag-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r, coord-1225; worktree lane-ag-1227 at 155fb71192, the head of pull request 1475): the facts for the owner's decision. Nothing is decided here, and nothing was posted.

The ask. Kleddamag (Marc Leonard Overbeck, the name the record credits for T-153) on jlevy/squares#1464, https://github.com/jlevy/squares/issues/1464#issuecomment-8115559694, created 08:10:07Z on 27 December 2026 and not edited (updated_at the same), read by REST as data. It is the issue's second comment, after the project's acknowledgement of 07:03:05Z. Its words: "Would you be open to making an exception to the October hold for #1464 so the two Lean theorems can be reviewed?"; "I understand how much work it would take to rerun my October computation (#557). This submission can be checked entirely separately. It follows DrTorkal's approach, and the reported build time for the project files was about 10 minutes on an M4 Pro with cached Mathlib" (its link is the README's State section at a10c84f6794ab8b398bc09aa08c7849a20bdb4a2); "I'd especially value a review of `allBest`. It formalizes both directions of the characterization in T-418, so you can check exactly which arrangements of the four movable squares are possible. The six-ball homeomorphism is outside its scope."; "I'm happy for this to be considered as an additional formalization alongside the existing results. No need to reopen #557 for this." It names no new revision: the pin stays Kleddamag/seventeen-squares-lean a10c84f.

The hold, as the record states it. think-x4v4 (paused), the owner's decision of 13 October 2026: the n = 17 intake is "suspended pending Overbeck's proof that s(17) = L (#557; registered as T-153 by #560, credited by #571), which likely subsumes new s(17) research. Resumes only if the owner lifts the suspension, for example if T-153's replays and reviews find a gap or the candidate is withdrawn." #1464's entry carries `blocked: standing-hold`, "Under the n = 17 intake hold the owner set on 13 October 2026, pending Overbeck's proof that s(17) = L (T-153); it resumes only when the owner lifts it (think-x4v4)", and its two results are queued on think-pprr with blocked_on think-x4v4. The hold covers the n = 17 intake, not #557 alone: #358, #367, #375, #400, #405, #413, #494, #495, #523 and #557 wait on it by #1464's entry. The record states no exception to it.

Facts that bear on it, from the record at 155fb71192 and GitHub, read today:
- T-153 (Overbeck's October candidate, #557) reads V0/C1; its ten trees (about 21 CPU-h) and capture recomputation (about 1,273 CPU-h) are unrun (think-lqtu). The audits of 17 November (think-uz0m) and 25 December (think-x8t4) put whether to keep the hold, lift it for T-153's ten trees, or lift it to the owner; the record holds no answer.
- n = 17 is proved on both lanes on main by another route: T-417 (optimality) and T-418 (the optimal packings form a closed six-ball modulo D_4 x S_17), both V3/C3, with T-419 and T-420, from DrTorkal's #1253, registered and landed on 15 December 2026; #1253's entry does not mention the hold. T-154 is Fitzharding's earlier Lean formalization (V3/C1, #565).
- #1464 asks for the two theorems as an additional formalization beside T-417 and T-418, with no priority claim. The comment's figure, "about 10 minutes" on an M4 Pro with cached Mathlib, is the README's (not read here); the issue body and the entry give about 780 CPU-seconds of project build by the source. allBest characterizes every packing at Bidwell's side; T-418's homeomorphism to the closed six-ball is outside it, as the comment and the entry say.
- #557 is open on GitHub (state open, no comment by REST today), so "reopen" is the author's word for reopening its review, not its state.

What the owner decides (this bead): whether #1464 is excepted from the hold; if it is, think-pprr's open questions follow (the kind beside T-417 and T-154, how allBest stands beside T-418, the rung, the credit, the replay), and the two results' blocked_on think-x4v4 and the entry's block are rewritten. If it is not, the entry stays held with the n = 17 intake. The ask is recorded as a queued ask on this bead in #1464's entry (source the comment), and read_through moves to 08:10:07Z.

Reply: none is due by `check_requests` (replies_due returns nothing for an entry with triage pending once a reply is posted, and the comment's day equals the last reply's, 27 December). Stage 7 of result-import.md counts reading a comment into the record as touching the issue, so a follow-up stating the ask and that it is with the owner is owed after the merge of the pull request that carries this entry, unless the owner answers first.

2026-12-27 (Wave 6 / think-752p, owner decision A4): OWNER GRANTED NARROW EXCEPTION. Kleddamag's request on jlevy/squares#1464 (issuecomment-8115559694) is granted: review and build Kleddamag/seventeen-squares-lean (a10c84f, goal and allBest, ~10m Lean 4 without native_decide) as an additional formalization beside existing results without reopening #557 or lifting the general n = 17 standing hold (think-x4v4).
