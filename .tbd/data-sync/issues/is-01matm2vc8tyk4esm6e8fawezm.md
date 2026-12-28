---
type: is
id: is-01matm2vc8tyk4esm6e8fawezm
title: "Import Marc Leonard Overbeck (Kleddamag): s(19) = 3 + 4√2/3, Lean 4 without native_decide (Kleddamag/nineteen-squares-lean 0903f2f), beside T-194 and T-436; kind, rung, credit and replay (about 870 CPU-seconds) for the owner (#1465)"
kind: task
status: closed
priority: 2
version: 6
delegate: coord-1225
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
review: null
created_at: 2026-12-27T02:08:13.704Z
updated_at: 2026-12-28T04:22:59.335Z
started_at: 2026-12-27T02:08:15.378Z
closed_at: 2026-12-28T04:22:59.335Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
---
Triage (stage 1) of jlevy/squares#1465 (Kleddamag, Marc Leonard Overbeck, account id 134142271, opened 17:11:17Z on 26 December 2026), entered in packing/campaign/result-requests.yaml with triage pending by lane-s-1227 (under think-sy2r) on 27 December 2026. Nothing retained, built or run; no Lean project was built.

Claim: s(19) = 3 + 4√2/3, Robert Wainwright's 1979 packing optimal for independently rotated closed unit squares with disjoint interiors, contact allowed and the optimum attained, as the Lean 4 theorem `goal : Goal`, Goal := IsLeast {S | Packs 19 S} (3 + 4 * √2 / 3) (Nineteen/Statement.lean, 27 lines over Mathlib), with Own.goal_iff (Nineteen/OwnStatement.lean) giving the same for squares as isometric images of boxes. Asked: an additional Lean formalization, no priority claim for the optimum.

Pin as asked: Kleddamag/nineteen-squares-lean at 0903f2fdf2b1464f74a7b4130f057431fe030f11, the repository's only commit (18:15:32Z on 23 December 2026, with a Co-Authored-By trailer naming Claude Opus 5.6), the head by `git ls-remote` at 02:00:34Z on 27 December; 202 files, 15,848,664 bytes; MIT except Strydom's adapted coordinate table (Apache-2.0), per LICENSES.md.

As the source states it: Lean 4.36.0 (leanprover/lean4:v4.36.0), Mathlib fc4f59e5; Nineteen.lean's #guard_msgs fixes the axioms of goal and Own.goal_iff at propext, Classical.choice and Quot.sound; certificate checks in exact integer arithmetic with Checker/Sound.lean, no native_decide; about 700,000 certificate steps in 131 certificates of 16 MB; build about 870 CPU-seconds on an M4 Pro (5 minutes with four processes, up to 4.8 GB a process); leanchecker on 23 December; nanoda (34,472 declarations) and con-leche (32,923) accepted an export of goal from an earlier, unpublished version, the repository having one commit; no classification of optimizers, no prose proof, no human review.

Checked here, from a bare clone, running nothing of the source: all 201 lines of files.txt hold (SHA-256 and size) against the blobs at the pin, every file but files.txt itself listed, 62 Lean files and 131 under data/; a word search of the 62 Lean files finds no sorry, admit, axiom declaration, native_decide, implemented_by, extern or unsafe.

Register at 19: T-436 (optimality, V3/C3, Migael Strydom, #1329) confirms s(19) = 3 + 4√2/3; T-194 (optimality, V0/C1, Oscar Fitzharding's Lean proof with 4,320 native_decide facts, #640) is the first report; T-473 the exact upper bound (Wainwright, Q(√2)); T-445, T-372 and earlier lower bounds. #523's n = 19 climb (E. Summins, a compute request queued on think-j891, waiting on think-x4v4 and think-kok7, and on the owner's answer to #521 to #527) concerns the window below the record side and is not changed by this claim. The case is proved on both lanes, so the claim moves no bound.

Open for the owner, not decided (stages 2 and 3 not taken): (1) kind: the runbook's table gives a second certificate checked by a proof assistant a formalization entry, beside T-194 and T-436; (2) rung; (3) credit: Overbeck after Wainwright, with Fitzharding's and Strydom's proofs before it, Strydom's coordinate table and two contact chains, DrTorkal's method, and the issue's statement that AI agents wrote the proof, programs and text; (4) replay cost: about 870 CPU-seconds of project build by the source plus leanchecker, with Mathlib from its cache (about 11 GB of disk): minutes, a candidate for a stage 4 replay in a pass; a second kernel on this pin is not done by the source. Retention is about 15.8 MB.

## Notes

lane-s-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r; worktree from main 8df48af792): entered #1465 in packing/campaign/result-requests.yaml with triage pending on the local branch lane-s-1227, commit 9db6af796e, with its no-public-change record; added the labels named in the entry's notes; posted no comment. Stages 2 and 3 not taken: the slice is triage; the owner's questions are in this bead's description and the entry's notes. The replay is priced at minutes (about 870 CPU-seconds), a candidate for a stage 4 replay in a pass. packing-validate --records passed on the lane's tree (exit 0); check_requests and check_bead_tree pass offline.

Draft acknowledgement for jlevy/squares#1465, rendered on 2026-12-27 by `check_requests --draft 1465` from the lane-s-1227 worktree (8df48af792 plus this lane's commits). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(19) = 3 + 4√2/3: the least side admitting nineteen independently rotated closed unit squares with disjoint interiors, contact allowed and the optimum attained, stated as the Lean 4 theorem `goal` (Nineteen/Statement.lean), with its finite certificates checked in Lean's kernel and no native_decide, and Own.goal_iff giving the same for squares defined as isometric images of boxes: Triage is pending. The source is not retained and nothing has been built or run here. The record holds the value as T-436 (Strydom) and Fitzharding's earlier Lean proof as T-194; the kind of this second Lean proof beside them, its rung, its replay (about 870 CPU-seconds of build by the source) and the credit are the owner's (think-qvw8).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-27 04:22Z (coord-1225, review A2 of pull request 1469): the kind is no longer left open. The runbook's table (packing/campaign/result-import.md, the row for a second certificate of a value the record holds) gives a proof-assistant-checked one a formalization entry, as T-154 is at 17 beside T-153; the entry's notes already said so, and its not_registered now says it too. Still the owner's, not decided: the rung, the credit, and whether the build (about 870 CPU-seconds) and retention go ahead (owner item 31 of pull request 1469).

2026-12-27 05:40Z (coord-1225, review C3 of pull request 1469): the 04:22Z note overstated it. The kind follows the runbook's table and the issue's own ask, a formalization entry as T-154 is at 17, but epistemics.md (Result Kinds) adds that where a second proof checked by a proof assistant is also shorter, cleaner or more elementary, either kind fits and the owner chooses at registration. This source's point is a short proof without native_decide, so simplification in its place stays the owner's, with the rung, the credit, and the build and retention (owner item 31; e1ded181d2).
