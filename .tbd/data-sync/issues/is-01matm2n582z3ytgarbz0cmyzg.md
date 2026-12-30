---
type: is
id: is-01matm2n582z3ytgarbz0cmyzg
title: "Import FFMeat: s(29) = the side of Schadt and Ellsworth's packing, 5.9338334626759 < s(29) < 5.9338334626779, Lean 4 with 1,184 native_decide evaluations (FFMeat/packing-29-unit-squares 73578bc, tag v1.0, 853 MB of release certificates); kind, rung, relation to T-246 and #816, credit and replay (about 215 processor hours) for the owner (#1463)"
kind: task
status: in_progress
priority: 2
version: 5
delegate: coord-1225
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-27T02:08:07.336Z
updated_at: 2026-12-30T02:49:23.395Z
started_at: 2026-12-27T02:08:15.019Z
---
Triage (stage 1) of jlevy/squares#1463 (FFMeat, account id 46135782, opened 12:02:03Z on 26 December 2026), entered in packing/campaign/result-requests.yaml with triage pending by lane-s-1227 (under think-sy2r) on 27 December 2026. Nothing retained, built or run; no Lean project was built.

Claim: s(29) = s, the side of the known packing (Thomas Schadt 2025, improved by David Ellsworth, exact certificate by PingYou Ltd, #622) given by its exact contact equations, with 5.9338334626759 < s < 5.9338334626779, as the Lean 4 theorems squares_in_squares_29 (lean/full/Answer.lean, over Mathlib alone: 29 unit squares fit in the square of side L exactly if s ≤ L) and Sq29.least_side (lean/full/Fin/Least29.lean: s is the side of a pose satisfying the packing's equations). The README prints s = 5.93383346267692918968946061635201913843..., which agrees in every printed place with T-246's σ; the issue says the connection with T-246's degree-7213 polynomial is neither used nor proved. Uniqueness is not claimed.

Pin: FFMeat/packing-29-unit-squares at 73578bccf90aaee3b79cbd8427e9f5647119f8a5, tag v1.0 (lightweight), the repository's only commit (11:58:56Z on 26 December 2026, "Version 1.0", no co-author trailer), the head by `git ls-remote` at 02:00:34Z on 27 December. 1,429 files, 4,783,600 bytes; MIT (LICENSE, "Copyright (c) 2026 FFMeat"). The certificates are release assets of v1.0, not in Git: nine archives of 853,378,583 bytes in all (sizes read by HEAD requests, nothing downloaded), digests in results/release.sha256; also modules.tar.zst (1,431,062,799 bytes) and final-theorem-export.txt.zst (631,526,435 bytes), not needed for a check.

As the source states it: Lean 4.36.0 (leanprover/lean4:v4.36.0), Mathlib fc4f59e5; no sorry, no declared axiom; the theorem depends on propext, Classical.choice, Quot.sound and 1,184 native_decide evaluations, 1,180 of them large, so the Lean compiler is trusted for the finite part. All 1,180 run twice, the second from the public folder on three new Colab machines, about 214 + 13 processor hours, the 1,398 compiled modules agreeing but for the package name and source paths; `check.py full` never run on one machine end to end; leanchecker on the first run's modules; nanoda on the final theorem with 47,344 declarations, both taking the evaluations as axioms. `check.py quick` 6 to 9 minutes with 8 processors.

Checked here, from a bare clone, running nothing of the source: all 1,428 lines of results/files.sha256 hold against the blobs at the pin, which list every file but itself; a word search of the 1,404 Lean files finds no sorry, admit or axiom declaration; native_decide in 1,184 files (313 under lean/full/Ord, 589 under Split, 278 under Whole and four others); `unsafe` only in results/compare.lean, a comparison program outside the proof.

Register at 29: verified upper bound T-195's exact rational side (V3/C3, PingYou Ltd, #622; printed 5.9338334626769292), with T-155 and T-009; reported lower bound 5.89 (T-468, V0/C1, Yubin Kim, #1373); verified lower bound 5849/1000 (T-461, V3/C3, de Winter, #1363); T-246 (exact-side, V0/C0, Evan Daniel's degree-7213 minimal polynomial of the record side), tracked by #816 (open, think-10m1) and #545; T-523, T-525, T-507, T-509, T-511 the upper-bound history. The owner's open question on #816 (whether s(29) <= S* is registered and T-246 re-kinded, and funding the identities, about 23 CPU-h) is not decided by this claim, which by the issue neither uses nor proves the polynomial. If confirmed: both lower lanes at 29 rise to s and the case moves from open to proved; by monotonicity the verified lower bound at 30 (21011063/3564000 = 5.895359988776) would rise to s.

Open for the owner, not decided (stages 2 and 3 not taken): (1) kind: an optimality entry, and how it stands beside T-246 and #816's questions; (2) rung of a Lean proof resting on 1,184 compiled evaluations whose second run was divided among three machines (compare the open question on #1114's two-machine producer build); (3) credit: FFMeat after Schadt, Ellsworth and PingYou Ltd, as the issue asks, with the lineage it names (Stromquist, Friedman, Bentz, Göbel, Michael Lingzhi Li, wlo2, Strydom, de Winter, Gold14526, Yubin Kim) and its statement that AI systems produced the argument, code, checks and text under FFMeat's direction; (4) replay cost: the 1,180 large evaluations at about 215 processor hours by the source, above the owner's 40 CPU-hour item cap, needing the 853 MB of release certificates (OR-18: pinned by digest, not hosted); `quick` at 6 to 9 minutes with 8 processors and Mathlib from its cache; `sample --hours H` priced by the source. Retention: 4.8 MB of tree.

## Notes

lane-s-1227, 2026-12-27 (intake pass of 27 December 2026, epic think-sy2r; worktree from main 8df48af792): entered #1463 in packing/campaign/result-requests.yaml with triage pending on the local branch lane-s-1227, commit 9231124745, with its no-public-change record; added the labels named in the entry's notes; posted no comment. Stages 2 and 3 not taken: the slice is triage; the owner's questions are in this bead's description and the entry's notes. packing-validate --records passed on the lane's tree (exit 0); check_requests and check_bead_tree pass offline.

Draft acknowledgement for jlevy/squares#1463, rendered on 2026-12-27 by `check_requests --draft 1463` from the lane-s-1227 worktree (8df48af792 plus this lane's commits). NOT POSTED: post it only after the pull request that carries the entry merges, re-rendered from main (stage 7), and record it under the entry's replies.

--- draft begins ---
Where this request stands in the record on `main`.

Thank you. This is being triaged; the claims are not yet mapped.

**Not registered.**

- s(29) is the side s of the known packing of 29 unit squares, given by its exact contact equations, with 5.9338334626759 < s < 5.9338334626779, for arbitrary real rotations and translations with disjoint interiors and contact allowed: stated over Mathlib alone as the Lean 4 theorem squares_in_squares_29, that there is such an s for which 29 unit squares fit in the square of side L exactly when s ≤ L, and as Sq29.least_side, that s is the side of the known packing: Triage is pending. The source is not retained and nothing has been built or run here. The kind and rung of a Lean proof resting on 1,184 compiled evaluations, how it stands beside the record's open questions at 29 on the exact side's polynomial (T-246, #816), its replay (the 1,180 large evaluations, at about 215 processor hours by the source, with the 853 MB of release certificates) and the credit are the owner's (think-cptn).

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md).

This issue stays open while anything above is queued, and a reply follows each change in the record.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-30 (coord-1225 from lane-bm-1230's draft, think-sy2r): #1463 was closed on 28 December with T-552, s(29) as the side of the known packing, registered as reported at V0/C0 under owner decision A3 (think-752p), its statement audit and full local Lean replay left on this bead. What holds it is the owner: the replay of the 1,180 large evaluations, about 215 processor hours with the 853 MB of release certificates, is above the 40 CPU-hour item cap in a pass with no compute cap set, and how T-552 stands beside T-246 is the owner's open question on #816 (think-10m1).
blocked_on: owner
