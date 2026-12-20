---
type: is
id: is-01ma03paz6vek8nnbwg6sjk22k
title: "Import Poojan Vachharajani: Lean 4 proof of s(k^2 - 6) = k for every k >= 11, pj-mathematician/square-packing-proofs 55900d3 (v1.1.0), folder k2minus6; overlap with issue 1290 and T-421, credit, how it is recorded, evidence class and retention for the owner (#1306)"
kind: task
status: closed
priority: 2
version: 4
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
review: null
created_at: 2026-12-16T19:01:31.238Z
updated_at: 2026-12-20T21:18:15.498Z
closed_at: 2026-12-20T21:18:15.498Z
close_reason: "Imported and registered as T-428 (V0/C1) in PR #1340; deferred Lean replay (~1,700 CPU-h) tracked in think-gyoy."
resolution: null
duplicate_of: null
---
Import bead for jlevy/squares issue 1306 (pj-mathematician, Poojan Vachharajani, opened 2026-12-16T18:40:03Z; two comments when read, through 18:57:59Z), entered in packing/campaign/result-requests.yaml with triage pending by lane-t1306 (think-oqfm) on branch claude/intake-1306-triage-t1306. Stage 4 blind review: think-tivd (lane-r1306).

Claim as the issue states it: for every integer k >= 11, s(k^2 - 6) = k, as the Lean theorem `SqPack.isOptimal_sq_sub_six_from_eleven : 11 <= k -> IsOptimal (k^2 - 6) k`. The issue counts seven previously open cases in the n <= 324 corpus (k = 11, 12, 13, 15, 16, 17, 18: n = 115, 138, 163, 219, 250, 283, 318), names n = 190 (k = 14) as already T-421, and lists 21 cases up to 1000 (115 ... 955). Upper bound: the k by k grid less six squares. Lower bound: weighted-area (measure cover) arguments.

Source as named: pj-mathematician/square-packing-proofs, folder k2minus6/, release v1.1.0, pinned commit 55900d3b29caf27c2defa5cdec1f3649547b29ac, Zenodo DOI 10.5281/zenodo.25303260, Apache-2.0. Read with `git log`, `git show` and `git ls-tree` from a clone made without a checkout; nothing retained, nothing built, checked or run; the Zenodo record was not opened.

Measured on the Git objects, nothing else checked:
- 55900d3 exists (authored and committed 2026-12-16T18:22:27Z, one commit past the e04c283 read); the annotated tag v1.1.0 names it.
- The commit changes 133,894 files (55,995,459 insertions, 18 deletions). Folder k2minus6 holds 133,891 files of 6,283,309,168 bytes, of which 133,861 files (6,267,594,610 bytes) are under k2minus6/lean/SqPack, the Lake project (the issue writes k2minus6/lean/). The whole tree at the commit is 205,740 files of 8,094,798,618 bytes (s190/ holds 71,844 and the root five).
- k2minus6/lean/SqPack/SqPack/R38CanonicalEleven.lean line 6 states `theorem isOptimal_sq_sub_six_from_eleven {size : N} (lower : 11 <= size) : SqPack.IsOptimal (size ^ 2 - 6) (size : R)` as the README quotes it. lean-toolchain names leanprover/lean4:v4.36.0. receipts/print_axioms.txt line 118 gives [propext, Classical.choice, Quot.sound] for the theorem. LICENSE at the root is Apache 2.0.
- Two commits follow the pin: bb7c1b4 (README badge DOI changed from 10.5281/zenodo.25241145 to 10.5281/zenodo.25303260) and 5d7e89c (18:55:30Z; k2minus6/README.md and AUDIT.md only: a related-results paragraph naming the k^2-3, k^2-4, k^2-5 reports and issue 1290; "No Lean file changed"). The pin is by commit and stands.

Stated by the source, not checked: no sorry, native_decide, admit or own axiom in "the 133,858 source files"; every finite check closed by `decide +kernel`; structure k >= 15 one periodic family theorem (R36Large), 13 and 14 single-cell boards (the 190 tree and a 163 variant), 11 and 12 boards of their own (T2/), joined in R38CanonicalEleven; `isOptimal_sq_sub_six_of_four_cells` gives every k >= 7 assuming IsOptimal 43 7, 58 8, 75 9, 94 10, which are not proved; R39ReleaseCells derives the 21 instances k = 11..31 as named corollaries. receipts/RESULT.txt: "JOINT CHECK PASS ... 138 standard-only reports", with SHA-256 3e868306f676fa13089dd0bffa8a1d084725126a9a0ad53bae6a162cbd129f9a of v11release.tar.gz (an archive not in the tree). receipts/ASTRA_REVIEW_R41.md is the source's own second-model review.

Build cost, two statements that differ: the issue says "~11 CPU-hours for the final Lean verification run". The README at the pin says the tree has 133,858 modules, "the 190 tree alone took 10.7 hours on one 192-core, 768 GB machine", that it was built "as 83 separately verified parts on such machines" and joined on one machine with 500 GB of disk, and that a single-machine `lake build` "needs several hundred GB of disk and days of CPU time". receipts/stages.txt records only the join (46 s and 225 s). The entry for issue 1261 prices the 190 replay at about 2,000 CPU-hours (think-6ojx). Against the owner's cap of 40 CPU-hours per item a full kernel replay here is not priced by this triage.

Overlap, as facts:
- Issue 1290 (JoostdeWinter, opened 2026-12-16T11:11:41Z, 7 h 28 min before this issue) reports s(k^2 - 6) = k for 10 <= k <= 31 by computer-assisted charge proofs, in the record as key exact-values-k2-minus-6-k10-to-k31, triage pending, queued on think-0dwa, reviewed on main (docs/project/reviews/review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md). The two claims coincide at k = 11..31 (20 counts apart from 190); 1290 alone has k = 10 (n = 94); 1306 alone has k >= 32. Neither is registered.
- T-421 (s(190) = 14, same author, issue 1261, V3/C3) is the k = 14 instance; the README calls its tree the base of the 13 and 14 boards.
- The issue cites T-064, T-081 and T-298 as the smaller-deficit families and credits two vendored Apache-2.0 libraries (H. Karakus, square-packing; chelokot, square-packing-archive).
- Comments: JoostdeWinter 18:51:15Z points at issue 1290 and its standalone s(94) proof and says 1290 builds "on your earlier s(190) construction"; the author 18:57:59Z says he noticed 1290 after filing and has updated the issue body to reflect it. The body was read after its last edit (issue updated 18:57:41Z); the earlier text was not seen.

Open for the owner, not decided:
1. Priority and credit between issues 1290 and 1306 at k = 11..31: who is recorded as finder of the 20 overlapping exact values, in which order, and whether they are one family entry or several. 1290 was filed first; 1306's source commit is 18:22:27Z; 1290 states it builds on T-421's weights. Nothing is decided here.
2. How the result is recorded: one family theorem for all k >= 11, per-count entries in the n <= 324 corpus (seven counts), or evidence on entries made from 1290; and what becomes of T-421.
3. Evidence class: a Lean kernel proof stated as built by the author in 83 parts, not replayed here; whether a replay is funded, and at what size, given the build-cost statements above.
4. Retention: the folder is 6.28 GB in 133,891 files; what, if anything, is retained beyond a pin by commit, tag and DOI (the 1261 packet copied no Lean source into Git). Licence Apache-2.0 as stated and as the LICENSE file reads.
5. AI statement: Anthropic Claude Fable 5.2 (prover and lead) and OpenAI GPT-6.2 Astra (reviewer and second prover), directed by the author, as issue and README say. A reviewer here on the same model family shares it with the prover.
6. Case-page effect at 115, 138, 163, 219, 250, 283, 318 and the dated rows beyond 324.

Not done by the triage: nothing retained, built, replayed, verified or registered.

blocked_on: none

## Notes

16 December 2026 (lane-rec1216o, think-y2h4): the stage 4 review of issue 1306 is on main at docs/project/reviews/review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md (think-tivd; no defect found, certificates not replayed, nothing registered); result-requests.yaml links it from the entry. Owner questions unchanged.
