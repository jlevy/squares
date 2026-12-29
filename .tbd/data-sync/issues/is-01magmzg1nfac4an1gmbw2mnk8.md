---
type: is
id: is-01magmzg1nfac4an1gmbw2mnk8
title: "Import FFMeat: s(28) = (7 + 6t - t^2)/(1 + 2t - t^2) = 5.82444461667405..., exact minimum and uniqueness of Ellsworth's packing, Lean 4 with 27 native evaluations (FFMeat/packing-28-unit-squares d0f8606) (#1357)"
kind: task
status: in_progress
priority: 2
version: 8
delegate: coord-1225
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-23T05:11:28.053Z
updated_at: 2026-12-29T18:31:42.002Z
started_at: 2026-12-27T02:11:49.521Z
---
Entered in packing/campaign/result-requests.yaml with triage pending by lane-t1223 (think-1h4i) on 23 December 2026; nothing retained, checked or registered. Owner questions are in the entry's notes. Review lane: think-9s5t.

## Notes

2026-12-25 lane-l-1225b (think-yema, the second slice of the intake pass of 25 December 2026, epic think-sy2r; read against main f259be8078): FFMeat's comment of 15:34:09Z on #1357 (issuecomment-8070015533) answers the licence half of finding F4: an MIT LICENSE added in FFMeat/packing-28-unit-squares c3952fcc407c0e0e6264f6d68cc0f77548622fc9, which the comment says covers all of FFMeat's files there, those at the pin d0f86062 included, with no proof file changed; it also accepts F3 and leaves lean/check.py as reviewed. Checked from a clone made without a checkout: the pin is on c3952fcc's first-parent chain, and from the pin to c3952fcc only LICENSE and the four documentation files of 701037a differ. Recorded on lane-l-1225b's branch in the #1357 entry (read_through moves to the comment), T-465's claim, composition, unfinished_confirmations, next_rung and notes, the two evidence entries, the source-coverage and bibliography entries, n-028.md, the archive index, the review packet's README and an intake-watch read at c3952fcc. No rung moves and nothing of the source is retained. check_requests --report reads "Reply due: no" for #1357 after the change, so no follow-up is drafted. What this bead still owns of T-465: the other half of F4 (no tag), whether to retain the now-licensed source, the owner's disposition on compiled decide +native evaluations, and the C3 text that still says 18 of 27 evaluations are unrun, which the 24 December note in the #1357 entry records as superseded by the addendum of #1409.

2026-12-27 lane-s-1227 (intake pass of 27 December 2026, epic think-sy2r; worktree from main 8df48af792; claimed with tbd start --as lane-s-1227): FFMeat's comment of 10:24:48Z on 26 December on #1357 (issuecomment-8090726845) answers the four questions for the author of the stage 4 review (tag v1.0 = d0f86062 and MIT at c3952fcc; v1.1 at 88a67e21 removes the memory limits, Global.AllMasks needing 4.9 GB on Linux; lean/candidates.py published; proof/stress.json rows zero-based in contactHints order), reports a second full build of v1.1 on Linux (27 evaluations true, same 30 axioms, 44,869.34 s by results/lean-full.txt; both C++ programs reproduce the ledgers), and points out that our follow-up of 25 December (issuecomment-8074991262) still lists the remaining 18 evaluations as queued although the review's addendum of 24 December (#1409) reports them replayed. Read from a bare clone, running nothing: 88a67e21 is one commit past c3952fcc, tags v1.0 and v1.1 are d0f86062 and 88a67e21, no .lean file differs from the pin, proof/ and solver/ are the same trees. Recorded on branch lane-s-1227, commit c5afda21bb: the #1357 entry gains the result review-answers-v1-1-2026-12-26 queued on this bead, read_through moves to the comment, the follow-up of 25 December is marked outdated for that statement, and a dated note; intake-watch.yaml gains the read of FFMeat/packing-28-unit-squares through 88a67e21 naming this bead. No rung, bound or credit moves; nothing retained.

2026-12-27 lane-s-1227, the coordinator's second item (think-sy2r): T-465's text on the replay of the 18 corrected on branch lane-s-1227, commit ed4ef79bb2, a new commit after c5afda21bb (which the coordinator merged into claude/determined-rubin-yjfy2a). From the review's addendum of 24 December (#1409, commits 5c52a4c2ee and b7cdd5b525): the 18 evaluations the review left unrun were replayed and all 18 returned true, at a measured 14.97 CPU-hours (53,906 CPU-seconds); the nine of the first replay were run again and returned true, each compiled module byte-identical to the first replay's, so all 27 were computed within one run (18.28 CPU-hours); Sq28.Results, Sq28.Solution and the root file were built, and Lean's axiom report for Sq28.squares_in_squares_28 names the same 30 names, in the same order, as the producer's. T-465's claim, composition, unfinished_confirmations (now one item, linked to this bead, unpriced) and next_rung say so, and that V3/C3 would need the owner's disposition on compiled decide +native evaluations, with whether a second route is wanted first, and an evidence entry for that replay; V4/C4 a second adversarial review and a human oversight record, as before. A dated T-465 notes paragraph records the change; both evidence entries, n-028.md, the source-coverage and bibliography notes and the #1357 entry carry dated text; RESULTS.md regenerated; record packing/release-records/no-public-change/2026-12-27-lane-s-1227-t465-replay-text.yaml, its measurement left to the coordinator. No rung, status, significance, credit, reviews entry or significance.rationale moved.

OWNER QUESTION, not decided here: whether T-465's rung moves now that all 27 evaluations have returned true on the reviewing machine. It stands at V0/C1, and the rendered follow-up still describes V0/C1 in the tool's standard words, "no replay here has passed yet". Still this bead's: an evidence entry for the addendum's replay; whether the author's second build and answers become an evidence update; retention of the now-licensed source; the owner's disposition on compiled evaluations. Not corrected here and still in T-465's claim and reviews scope and both evidence entries: "scanned all 121 Lean files for 0 escape tokens", where the review's word search reports "In the 122 Lean files it finds one hit: the English word 'initialize' in a comment of StaticSound.lean" (the 24 December note in the #1357 entry records the same).

Owed after the merge: a follow-up on #1357 (check_requests reads 'reply due'), naming issuecomment-8074991262 in corrects. The draft below no longer lists the 18 as queued: 'What is still queued' now renders T-465's corrected next_rung. Post it only once main carries ed4ef79bb2, re-rendered there.

Draft follow-up for jlevy/squares#1357, rendered on 2026-12-27 by `check_requests --draft 1357` from a detached sparse view of main 8df48af792 with lane-s-1227's diff through ed4ef79bb2 applied uncommitted, since the tool refuses to draft while HEAD is not contained in origin/main. NOT POSTED.

--- draft begins ---
Where this request stands in the record on `main`.

**Corrections to earlier replies.**

- The reply of 2026-12-25 said that replaying the remaining 18 of the 27 decide +native evaluations was still queued for T-465; the addendum of 24 December 2026 to the stage 4 review (#1409) reports all 18 replayed, each returning true, as the author's comment of 26 December points out.

**What is registered.**

- s(28) = (7 + 6t - t^2)/(1 + 2t - t^2) = 5.8244446166740592969586..., with t the unique real root in (0.27, 0.28) of t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1 = 0: David Ellsworth's packing of 28 unit squares is optimal, for arbitrary real rotations and translations with contact of boundaries allowed, stated as the Lean 4 theorem Sq28.squares_in_squares_28:
  - T-465, reviewed: its argument has been read here and no blocking defect found, and no replay here has passed yet (V0/C1). On the frontier it is current: a bound of its case records, verified or reported, rests on it now.
- The minimizer at 28 is unique up to board symmetry and relabeling, sixteen tiles parallel to the board and twelve at inclination 2 arctan t, with a quantitative stability bound through side 5.82445:
  - T-465, reviewed: its argument has been read here and no blocking defect found, and no replay here has passed yet (V0/C1). On the frontier it is current: a bound of its case records, verified or reported, rests on it now.

**Not registered.**

- The author's comment of 26 December 2026 answers the four questions of the stage 4 review: tag v1.0 marks the reviewed revision d0f86062 and the MIT licence was added in c3952fcc; version 1.1 (88a67e21, tag v1.1) removes the memory limits from the Lean check, Global.AllMasks having needed 4.9 GB on Linux; lean/candidates.py, now in the repository, writes ContactData.lean and DualData.lean from the contact rows in stress.py and the multipliers in proof/stress.json; and the row numbers in proof/stress.json start at 0 and follow the order of contactHints. It states that the Lean proof files are those of the reviewed revision, that the full check of version 1.1 passed on Linux with all 27 evaluations returning true and the same 30 axioms, and that both C++ programs reproduced the published ledgers: No new bound or value: answers to the review's questions and a second complete build by the author, both about T-465, whose stage 4 review on main read the proof and, with its addendum of 24 December, replayed all 27 evaluations, each returning true. Read here from the repository, running nothing: tag v1.0 is d0f86062, tag v1.1 is 88a67e21, and no Lean file differs between them. Whether the second build and the answers become an evidence update on T-465 is think-94pq's.

**What is still queued, and how it will be completed.**

- T-465: The review’s addendum of 24 December 2026 (#1409, think-f2nh) replayed the remaining 18/27 decide +native evaluations, all 18 returning true, at a measured 14.97 CPU-hours; with the nine of the first replay run again, all 27 were computed within one run (18.28 CPU-hours) and returned true, and Lean’s axiom report for Sq28.squares_in_squares_28 names the same 30 names, in the same order, as the producer’s. V3/C3 would need the owner’s disposition on compiled decide +native evaluations, which Lean’s kernel does not check and which enter the theorem as axioms, with whether a second route is wanted first, and an evidence entry for that replay; a second adversarial review and a human oversight record would reach V4/C4.

**On `main`.** [`packing/frontier/RESULTS.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/RESULTS.md), [`docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md`](https://github.com/jlevy/squares/blob/main/docs/project/reviews/review-2026-12-23-ffmeat-1357-s28-exact-lean.md), [`packing/frontier/n-028.md`](https://github.com/jlevy/squares/blob/main/packing/frontier/n-028.md).

The issue stays closed; this brings what the record says up to date.

---
_Generated by [Claude Code](https://claude.ai/code)_
--- draft ends ---

2026-12-27 04:20Z (coord-1225, review A1 of pull request 1469): the #1357 follow-up, rendered from main, lists T-465 with the tool's REVIEWED gloss, "no replay here has passed yet (V0/C1)", while the same reply says all 27 evaluations returned true here. The gloss is the rung's standard wording (check_requests._plain_state) and is accurate for the rung, but it reads as a false statement of fact here, since whether those compiled evaluations count as a replay is the owner's question (owner item 25 of pull request 1469). Chosen: post the follow-up with that line edited by hand, saying that T-465's rung stays V0/C1 until the owner decides whether its compiled evaluations count toward a replayed rung, with a visible "edited before posting" note naming this review; no code change in this pass. The recorded reply notes the edit.

2026-12-27 (Wave 6 / think-752p, owner decision A3): Promote fully replayed decide +native Lean 4 proof T-465 (#1357, all 27/27 evals replayed in PR #1409) from V0/C1 to V3/C2, disclosing Lean compiler trust in composition.

2026-12-29 (coord-1225, from lane AZ, lane-az-1229, not yet on main):

2026-12-29 lane-az-1229 (think-eihn): FFMeat's comment of 29 December (14:39:41Z,
issuecomment-8189079377) reports version 1.2. It was read here by `git ls-remote` at
17:44:53Z and from a blobless clone, with nothing built and no program of the source run.

- Pin: tag v1.2, a lightweight tag on a7455e430393cc564d8d11afdd629f1585c0f0f7 (12:39:35Z
  on 29 December 2026, "Add a kernel proof and clean rebuild record for the 28-square
  minimum"). Its parent is v1.1 (88a67e21).
- Diff from v1.1: 21 files added under kernel/; README.md and SHA256SUMS modified. lean/,
  proof/, solver/, audit/ and results/ are unchanged.
- The 15-line statement of Sq28.squares_in_squares_28 in kernel/CoreGoal159.lean (a
  reading copy of a release source) has the same text as v1.1's lean/Sq28/Solution.lean,
  apart from `public` and `by`.
- Inputs: 27 kernel28-*.tar.zst release assets, 10,443,929,558 bytes by the README, each
  with a SHA-256 in kernel/SHA256SUMS. kernel/MODULES.tsv lists 9,786 modules. The release
  metadata was not read, since this session has no GitHub API access to that repository,
  and no asset was fetched.
- As the source reports it (kernel/VERIFICATION.md, evidence.txt), not checked: a clean
  build on 29 December on Linux x86-64 with Lean 4.36.0 (611c117b) and Mathlib fc4f59e5.
  It took six workers 20 h 50 min 53 s; user plus system time was 117.70 CPU-hours
  (405,446.03 s and 18,258.84 s); the peak process used 32,404,788 KiB (30.9 GiB). The
  README asks for about 100 GB free. All 178,504 axiom reports use at most the three
  standard axioms, and the strict-threshold control is rejected. The earlier incremental
  work took 226.46 core-hours. "No independent replay of v1.2 is claimed."
- The source's credit text: "AI tools developed the kernel proofs, implemented and tested
  the checker, and prepared this account under the direction of FFMeat."

What the record states. T-465 (V3/C2) composition: "Lean's kernel does not check compiled
decide +native evaluations and imports them as 27 _native.decide.ax_1_1 axioms ... the
confirmation rung is held at C2 rather than C3 until either kernel-checked reduction or
an independent re-implementation covers the 27 computational branches." Its
unfinished_confirmations (C3, this bead) and next_rung say the same. Its notes record the
30-name axiom report of the 24 December replay. All of this describes v1.1 and stays
true. A dated note now says v1.2 reports otherwise, unreplayed.

What would change at which rung if v1.2 replays. A complete replay of the 9,786 modules
and two clients, with leanchecker, from the pinned inputs, would remove compiler trust
from the minimum (optimality) half of T-465. That is the kernel-checked reduction
T-465's next_rung names, so that half could reach C3 at V3. The uniqueness and stability
half still rests on v1.1's 27 evaluations and would stay at C2. T-465 holds both halves
in one entry, so a replay forces a choice between splitting it and registering v1.2 as a
formalization beside it (the shape of T-537 beside T-417). Either way, n = 28 would move
to proved on the verified lane only by the owner's disposition.

**Questions for the owner.**

1. Is the v1.2 replay ordered? It is a Lean build of 9,786 modules that the source times
   at 117.70 CPU-hours, with a 30.9 GiB process and about 100 GB of disk, which is above
   the 40 CPU-hour item cap. Where would it run?
2. If it replays, does T-465 split (the minimum at C3, uniqueness and stability at C2), or
   is v1.2 a new formalization entry?
3. Retention: nothing was retained for v1.0 or v1.1 (MIT since c3952fcc), and nothing is
   retained now. Is that still the rule if v1.2 is replayed?

A new bead for the replay could carry item 1 if the owner orders it.
