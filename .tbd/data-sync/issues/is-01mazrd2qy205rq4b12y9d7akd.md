---
type: is
id: is-01mazrd2qy205rq4b12y9d7akd
title: "Import David R. MacIver: Lean 4 upper-bound proofs and exact witnesses tightening verified_upper_bound at 27 counts (#1487)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-ao-1229
labels:
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T01:59:55.390Z
updated_at: 2026-12-29T02:25:34.058Z
started_at: 2026-12-29T02:00:13.838Z
---
DRMacIver's kernel-checked Lean 4 SquareFeasible proofs and Witness/v2 files that remove rounding padding from the verified ceilings at 27 counts; no new packings.

Issue: https://github.com/jlevy/squares/issues/1487, opened 28 December 2026 (UTC; #1494 on 29 December). Stage 1 owed (packing/campaign/result-import.md, Stage 1: Triage): pin the source, list every claim, map each to the register, price the validation, and draft the acknowledgement; then stages 2 and 3 where the validation fits the pass cap (no CPU-hour replay) and needs no owner decision.

## Notes

2026-12-29 02:25Z, lane-ao-1229 (pass of 29 December 2026, think-sy2r): stage 1 triage done, read-only except the scratch measurements below. Disposition: held for the owner (decisions O1 to O3 below); nothing retained, registered or adopted. Lean build: think-d306 (claimed by lane-ao-1229).

## Pin
- DRMacIver/square-packing-upper-bounds at 4add6d4e60047b15b34e3f9ad703fd23d1597bd2 (tree bf72095f04757aec9d531641b0c255219bdc727f), committed 2026-12-28T13:12:58Z by David R. MacIver, "Add Lean 4 proofs and Witness/v2 files for 27 tightened upper bounds". It is the repository's only commit and its head by git ls-remote at 02:23Z on 29 December. 69 files, 3.0 MB: 27 Lean case files (1.8 MB, largest N235.lean 282 KB), 6 library files, 27 witnesses/n-NNN.yaml (2 KB to 235 KB), scripts/verify_witnesses.py, README.md, ATTRIBUTIONS.md, LICENSE (MIT). Under OR-18 it fits a packet in Git.
- Issue #1487 opened 2026-12-28T13:28:26Z, no comments and no labels when read (02:05Z); the body matches the saved copy byte for byte.
- Licence: MIT for SquarePacking/, SquarePacking.lean and scripts/ (LICENSE, MacIver). ATTRIBUTIONS.md states the witness coordinates CC BY 4.0, derived from jlevy/squares@ac303ae4 (packing/witnesses/known-best/n-NNN.yaml) and the Kingbird catalogue. The author submitted it, so the presumption applies; the Kingbird-derived reuse question is the owner's open think-8h80 (#921).
- AI disclosure, the issue's words: "Almost exclusively done by AI, including much of the above write up of results ... have not personally verified these results." No model is named in the issue, README or ATTRIBUTIONS; the commit has no co-author trailer.

## Claims (the release makes no others; README's table is the issue's)
s(n) <= W at 27 counts, each W below the verified ceiling V at ac303ae4af and none below the reported lane. Lean: 54 theorems, feasible : SquareFeasible n W and beats_verified_upper : W < V. Witness/v2: one center-basis file per count. A Python verifier (stdlib, not run here) reports 27/27.
- E4, exact rational at the reported rational exact form: 50 (53/7), 171 (95/7), 198 (102/7), 230 (643/41). V - W = 1.43e-36, 1.36e-19, 1.46e-19, 1.57e-19.
- E13, exact Q(sqrt 2) at the reported closed form: 104, 125, 149, 174, 201, 231, 296 (k + sqrt2/2), 170 and 257 (k + 5 sqrt2/2), 150, 203, 233, 265 (k + 11 sqrt2/2). V - W = 1.07e-19 to 1.77e-19, and 7.23e-15 at 150, where V is T-101's certificate rounded up at 14 places; that certificate's own side is W + 1.28e-19.
- R3, rational above an irrational reported closed form: 53 and 151 ((13/2 or 23/2) + sqrt7/2), 107 (10 - sqrt2/2 + sqrt(1+sqrt2)). W exceeds the closed form by 9.0e-44, 4.9e-36 and 1.4e-34; V - W = 4.51e-36, 1.28e-19, 1.08e-19.
- P7, rational where the reported lane is a 14-place cut print only: 28, 39, 41, 55, 71, 205, 235 (stated degrees 6, 5, 42, none, none, 40, 83). W lies 2.2e-15 to 9.3e-15 above the print, within one unit of its last place; V - W = 4.4e-37 to 1.48e-19.

## Map to the register (who holds what)
- Verified lanes: T-155's exact regularized views (E-regularized-bounds-2026-10-12-exact-decision, cases/regularized_bounds/views/) at 26 counts; T-101's Evan Daniel certificate (E-evand-exact-ceilings-2026-10-05-*) rounded up at 150. Reported lanes: the Kingbird catalogue, finders as the case records credit (Schadt, Ellsworth, Cantrell, Hajba; none named at 104, 125, 149, 174, 198, 201, 231, 233, 265, 296). The issue asks no discovery credit, only the exact reconstructions and the Lean formalization.
- No other open report states an upper bound at these counts, by a scan of the open entries of result-requests.yaml at ac303ae4af. In this pass #1489 (another lane) claims s(41) = L*, its upper bound "the known packing" at the degree-42 side; #1487's 41 side is above L* and #1487 came first (13:28Z on 28 December).
- The record already names this gap: the mathematics blockers at the E4 and E13 counts say "Closing the gap needs an exact certificate of the packing at that side", and T-101's and T-155's next_rung say the verified bound reaches an irrational report only through an exact algebraic certificate, and at 50, 171, 198, 230 through an exact rational one.
- By the maintained rules, read without the ledger tool. The start is the reported lane's exact_form where it is rational, else its print within one unit (devtools.intake_ledger docstring). E4 ties the start exactly: not recorded, an exact tie between holders, listed for the owner. E13 and R3 are undecided against the print; decided exactly against the closed form (record_relations), E13 ties it and R3 lies above it: not recorded. P7 is undecided against the print, and the house rule's standing key reason records it once validated exactly below V. Option D (think-b0w5), from devtools.contraction_margin of each house (receipts below): 107 and 205 are within the house's margin, so restatements (gain/margin 1 - 6.2e-16 and 1 - 3.1e-14), and every other count beats its house shrunk to first contact. At 41, 50, 53, 71, 235 the house's margin is 0; at the T-155 dilations the gain is 1 + 3e-16 to 1 + 9e-16 of the margin; the 13 contracted sides exceed W by 5.8e-35 to 1.05e-34. On those readings only 28, 39, 41, 55, 71, 235 would be recorded (S1, as T-155 and T-195 are), and the 17 exact counts would leave their gap open.
- Precedent both ways: T-101 and T-155 registered verified-ceiling-only moves as results; T-193 registered exact closed forms below the earlier reports and left out 51, where both lanes already held the form; T-260 registered sub-padding re-certifications as restatements after option D, with no house move; T-236 and T-536 registered Lean formalizations, as formalization / proves_kind upper-bound.

## Validation done here (scratch, about 20 CPU-minutes, nothing committed)
- Schema. All 27 files fail the project's Witness/v2 schema as delivered: claim.credit is an extra key; claim.coordinate_provenance "derived-exact" and claim.method "exact-rational" or "exact-quadratic-field" are outside the enums; claim.limitations is missing; square_size is the integer 1, not '1'; and in the 13 Q(sqrt 2) files minimal_polynomial [1, 0, -2] and isolating_interval [1, 2] are integers, not strings. Every coordinate and side is a quoted string. An adapter (scratch adapt_claim.py) replaced only the claim block and stringified those three scalars; the geometry is unchanged.
- Route 1, packing-witness verify (sqpack.witness.exact_verify), Fraction: 27/27 verification_passed, every pair (378 to 43,660), least wall clearance and least pair gap 0 at every count (tight packings). Field certificate at the 13: x^2 - 2 irreducible (mod 3), one root in (1, 2) by Sturm.
- Route 2. For the 14 rationals, devtools.check_rational_witness_independent through devtools.evand_arrangement_reports.run_case, reading each file with upper_bound_reports' witness-center-basis adapter: positive accepted by both routes; duplicate-square and outside-container refused by both; the sharp controls side-lowered-past-wall-contact and tightest-pair-closed-past-contact accepted at exact contact and refused at 1e-30 past it, by both routes; 199 CPU-s. For the 13 Q(sqrt 2), devtools.check_algebraic_witness_independent: VERIFIED at all 13 (5 s), and route 1 refuses side - 1e-30, a duplicated square and a square moved outside at all 13 (435 s).
- Sides: the Lean feasible sides equal the witness sides at all 27, and every beats_verified_upper right-hand side equals the case record's verified exact_form at ac303ae4af (text comparison, scratch compare_sides.py). W < V at all 27, decided exactly.
- Printed values: at the record's 14 places, W's ceiling equals the printed verified value at all 27, so no printed verified number changes.
- Scratch: /tmp/claude-0/s/284238112650/scratchpad/pass-1229/ao-work/ (verify2/, two-routes.jsonl, q2-controls.jsonl, route2-q2/, measure/contraction-nNNN.json, compare-sides.json, scripts/). Stage 2 reruns them from the packet in about 15 CPU-minutes, and its receipts are the ones that count.

## Lean (read, not built; think-d306 prices it)
- leanprover/lean4:v4.37.1, Mathlib 58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf (18 December 2026, "chore: bump toolchain to v4.37.1", by a blobless fetch), with lake-manifest pins for plausible, LeanSearchClient, importGraph, proofwidgets, aesop, Qq and batteries; warningAsError is on.
- Statement: Geometry.lean defines SquareFeasible n L as 0 <= L and a list of n sets, each region (convex hull) of square o u = [o, o+u, o+u+turn u, o+turn u] with u.u = 1, each inside Icc 0 L x Icc 0 L, pairwise Apart (disjoint interiors). That is the record's problem: closed unit squares, any rotation, contact allowed. It is not bridged to Sq26.Packs or another library.
- Checker: Check.lean, Pose.lean, BoxTree.lean, Sqrt2.lean give Bool tests with soundness theorems (Sound for Z and for Quad2 = a + b sqrt2 by integer squaring); treeRational and treeSqrt2 take a BoxTree of poses (bottom corner and edge vector over a common denominator, u, v >= 0) and `by decide +kernel`. Box bounds at scale 10^6 and 4-bit separating-axis selectors are hints the kernel checks; cross has fuel 64 and fails closed.
- grep over every .lean file at the pin: no native_decide, sorry, axiom, implemented_by, extern, unsafe or opaque. Verify.lean prints the axioms of all 54; the source reports [propext, Classical.choice, Quot.sound] only, which a build here has not seen.
- Cost: under 0.5 CPU-hours with the Mathlib cache (the source: about 1 minute wall on Apple Silicon; T-536's build of 27 December: 90 s, with 85 s for leanchecker), 8 to 10 GB of disk, network to github.com and the Mathlib cache.

## What would change on the site, if the owner takes the 17 exact counts in
- The verified upper bound's exact form (case front matter and STATUS.md's verified-upper column, render_research_tables) becomes 53/7, 95/7, 102/7, 643/41 and the closed forms (20+sqrt(2))/2 and so on, as exact_sides.form writes degree two. The printed 14-place values do not change. STATUS.md drops "formal upper trails report" at those counts, adopt_houses drops the trailing mathematics blocker (_trailing_blocker), and the case prose gains a dated paragraph.
- The house moves at every adopted count: select_houses and adopt_houses write both upper lanes and witnesses/known-best/n-NNN.yaml. A Q(sqrt 2) house needs a derived number-field fact and receipt (upper_bound_houses.FIELD_COUNTS, as T-574 at 295 has). exact_side_register --update adds 13 degree-2 house entries. Each re-housed count owes its regularization runs in the same pull request (house rule), which drawings default_drawings and regularized_drawings then write. stamp_landed dates the counts in landings.yaml, which the home page's Recently Added and the Changelog read. The register entry, the results page, the contributor census and render_announcement name MacIver. With P7 alone, only the exact_form text and the evidence change, at 6 counts.

## Owner decisions (held; nothing decided here)
- O1. E4 and E13 tie the catalogue's exact side. Is closing the verified gap that the case blockers and T-101/T-155's next_rung name a key reason to record them (ledger exceptions) and adopt them as houses? Or do they stay restatements of the catalogue's reports, unrecorded, under option D read through the catalogue's padding-free constructions? Or does a validated certificate at the reported exact side move the verified lane as an evidence update with no new result, which the house rule ("A restatement is no smaller packing ... no house adopts it") does not allow today?
- O2. R3 (53, 107, 151) and the restatement at 205: leave them in the packet, as the rules read, or name a key reason?
- O3. Register the P7 counts the rules record (28, 39, 41, 55, 71, 235, S1) now, apart from the rest of the release, or as one entry with whatever O1 adds? And credit: MacIver for the exact certificates and the Lean formalization after each packing's finder, as T-193's regularizations items do, as the issue asks.
- Related, not decided here: think-8h80 (reuse terms for Kingbird-derived witnesses) and the CC BY 4.0 statement in ATTRIBUTIONS.md.

## Next, once the owner answers
Stage 2 (packet maciver-upper-bound-proofs-2026-12-28 by devtools.acquire_source, whole tree, scripts/verify_witnesses.py pinned only; bibliography key; contributor_census --reconcile with an identity file for MacIver, whose census span would otherwise fail the hosted shards). An upper_bound_reports declaration needs an adapter row reading past the claim block: witness-center-basis refuses the files as delivered, and the Q(sqrt 2) files need a field reader (W7 slice; T-574's alg facts show the pattern). Then stage 3 with T-NNN taken last, the stage 4 review lane, think-d306's build, and adoption with regularization.
