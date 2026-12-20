---
type: is
id: is-01ma06wp9pa73hqb2pe3wkx098
title: "Import Hakan Karakuş: s(75) = 9 by a side-nine certificate, a uniform rectangle bound for a, b >= 14 and s(k^2 - 6) = k for every k >= 9, computer-assisted with Lean deductions (Hakkush-07/square-packing a0a6adb, six-deletions); overlap with issues 1290 and 1306, credit, evidence class and what is recorded for the owner (#1309)"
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
created_at: 2026-12-16T19:57:25.174Z
updated_at: 2026-12-20T21:18:13.761Z
closed_at: 2026-12-20T21:18:13.761Z
close_reason: "Completed in PR #1340: registered as T-424 (V3/C3), deployed live, issue #1309 closed."
resolution: null
duplicate_of: null
---
Found by lane w1216k on the watch read of 2026-12-16 (sweep of 19:52Z, think-2aii). NOT imported, NOT reviewed, nothing retained, nothing checked, nothing built, nothing run: this bead only gives the item an owner. No issue reports this source. Two issues report the same family from other sources: jlevy/squares#1290 (de Winter, 10 <= k <= 31, import think-0dwa) and jlevy/squares#1306 (Vachharajani, Lean, every k >= 11, import think-uf7y, review think-tivd).

Source: Hakkush-07/square-packing, two commits past the 8be3389 read. e1c773328bba41d0efe31e37e517f079456c557d ("s(k^2-6)=k", 2026-12-16T18:55:55Z, 55 files) and a0a6adbc963ba07b7c18cc302a6dae1e37911ae8 ("s(75)=9, so s(k^2-6)=k for k>=9", 2026-12-16T19:41:41Z, 25 files), the head at the read. Author Hakan Karakus. Licence by the README: Apache-2.0 code, CC BY 4.0 papers and original Markdown; verification/external/six-deletions/upstream/ holds 21 files the source says are unchanged copies from JoostdeWinter/square-packing at 9547af04, lower_bounds_dec16 (MIT, LICENSE-de-Winter.txt) and Vachharajani's FundedData.lean from pj-mathematician/square-packing-proofs at 3a9d064, s190 (Apache-2.0), with upstream.sha256. The copies were not compared with their origins here.

The claims as the source states them (papers/six-deletions-from-a-square-grid, tex and pdf, abstract and Theorem 1, marked "Computer-assisted"; results/square-packing.md; verification/external/six-deletions/README.md):
1. s(75) = 9 (k = 9), from a new side-nine certificate: line masses (nine/lines.txt) and 6,513 directional selector seeds (nine/selectors.txt), two C++ checkers (nine/cover.cpp, adapted from de Winter's side-ten checker, and nine/cross.cpp) at thresholds 997950000 and 997500000 against cost 74804053508. Neither issue claims this value. The record at n = 75 is open: verified upper bound 9 (the grid), verified lower bound 1790813/200000 = 8.954065 (T-403); #1290 reports s(75) >= 8.987, not registered.
2. s(k^2 - 6) = k for every integer k >= 9: side nine from 1, sides 10 to 13 from de Winter's certificates (vendored), k >= 14 from 3.
3. For integers a, b >= 14 a covering measure on [0,a] x [0,b] of mass exactly ab - 6.258339660, so a rectangle of width below a and height below b holds at most ab - 7 unit squares. A rectangle statement; the square case is k >= 14.
4. Outside unit squares in a square: s_3(k^3 - 7) = k for k >= 9 by the source's six-face transfer (s_3(722) = 9), and for 5 <= k <= 8 by its weighted-plane check.
5. A negative statement: keeping the prescribed corner weights cannot settle sides 6 to 9 (obstruction.py, Obstruction.lean); sides 6 to 8 are left open.
The e1c7733 commit stated 2 for k >= 10 only; a0a6adb adds side nine.

Evidential status as the source puts it: computer-assisted, partly Lean. Lean theorems (names read from SquarePacking/Finite/SixDeletions.lean, not built): packingNumber_rectangle_six_deletions and minimumSide_six_deletions_of_fourteen take a hypothesis Uniform; minimumSide_75 takes nine.Certified or nineCross.Certified; minimumSide_six_deletions takes Uniform and FiniteChecks. verification/Axioms.lean lists propext, Classical.choice and Quot.sound for them. The README says the hypotheses are supplied by external Python and C++ checks and the paper: the line-array interpretation, the reduction to finitely many directions and the coverage of all positions and tilts are outside Lean. So the Lean part is conditional on external computation, unlike the claim of #1306, which reports a Lean proof for k >= 11.

Attribution in the source: Vachharajani (#1261) for s(190) = 14 and the periodic-wall idea, de Winter (#1290) for sides 10 to 31 and the finite certificates; its own contribution is the uniform rectangle measure, the removal of 0.000000582 per wall period, and side nine. It does not cite #1306 (opened the same day).

File pins at a0a6adb (path, git blob, SHA-256):
- SquarePacking/Finite/SixDeletions.lean 717f90d637b1c2f9bf9708079cd8240f69a1560b 36724295f786d5c2b8740b77bccab934aa0f40a4938b6fe3aa104020ec2031c1
- papers/six-deletions-from-a-square-grid.tex df4a29df9bfe68d8820c9fb4548308f1b48ba629 da5aacc5fbf44fcd850527780e4c8faf4fa67bae16767425d04c28567b0e4771
- papers/six-deletions-from-a-square-grid.pdf 53dd1f98e6055777793f2fd91992fd045d57a589 b68ca85dc88569ef7a7015f485da356ded1efe31dbeaca56328e3cedc636fe05
- verification/external/six-deletions/README.md 6e6a0220d3fc2f4820731ba8f9d2acca075a96ec 9e7bd66c5716af6990c5214027019617d579632062235519860be9135adb7254
- verification/external/six-deletions/nine/lines.txt 9b3579f22c57c6949c5d8ee2cd7bb2ae416b5467 e36a32f0d7073e4f0a4a4e0b25c04652a3b3d005400d68b341f0e0496dac05f2
- verification/external/six-deletions/nine/selectors.txt b5a2bb57b504ee7baf476f70c87b3d2497a5c911 a0e6c8a447b726916f2d9832ab6d635bcb50530afea6d19efc6e5d63dd6577ff
- results/square-packing.md 9da347159630857280467ca242cd2d7b9a11d5f9 d6d75394f9df6e360ed4693cd96c2984de44ea327dbc70044d8012ff8a268a6d

Owner questions (none decided here): credit and priority among the three sources for the family, and for k = 9 and k = 10 which only some of them claim; whether s(75) = 9 is imported by stages 2 to 4 with a packet at a0a6adb and a stage 4 review, and whether an issue is opened or the repository stands as the report; evidence class for a Lean deduction whose hypotheses rest on external checkers; whether the rectangle bound and the cube statements are recorded anywhere; retention of the vendored de Winter and Vachharajani files.

blocked_on: none

## Notes

2026-12-16 (lane-t1309, think-00q5): the source now has an issue. jlevy/squares issue 1309 (Hakkush-07, opened 2026-12-16T20:10:09Z, "s(75) = 9 and s(k² − 6) = k for every k ≥ 9") reports this source and asks to pin a0a6adbc963ba07b7c18cc302a6dae1e37911ae8, the commit this bead already pins. It is entered in packing/campaign/result-requests.yaml with triage pending and three result keys queued on this bead (exact-value-n75-side-nine-certificate, rectangle-bound-ab-minus-7-sides-from-14, exact-values-k2-minus-6-all-k-from-9); this bead is the entry's import and answer bead, and think-2shi (lane r1309) is the stage 4 blind review. The issue carries `intake`. So the description's "No issue reports this source" and the owner question "whether an issue is opened or the repository stands as the report" are overtaken: the issue is the report. The issue asks for the exact value at 75 and the rectangle bound to be reviewed in particular, and does not ask for the cube statements. It asks credit as "Hakan Karakuş, building on work by Poojan Vachharajani and Joost de Winter" and says ChatGPT and Codex assisted. One comment (Joost de Winter, 20:47:35Z, issuecomment-7785294762) says a GPT 6.3 Astra replay of both side-nine checkers at a0a6adb, four workers, no sanitizer, passed with the reported box counts 10,847,758 and 14,129,306 and both margins; no log attached, not a check of ours. The author also commented on issues 1290 (20:15:40Z) and 1306 (20:16:29Z), and Vachharajani answered on 1306 (20:30:00Z) that he will look into formalizing k >= 9 with credit to Karakuş and de Winter. Still open for the owner, none decided: credit and priority among issues 1290, 1306 and 1309 (family, k = 9, k = 10); evidence class of s(75) = 9 (Lean deduction over externally checked hypotheses) and what a third party's reported replay counts for; whether the rectangle bound and the cube statements are recorded; how the family is recorded beside the other two; retention of the vendored files; the AI statement. Nothing imported, retained, built, checked or run.

16 December 2026 (lane-rec1216o, think-y2h4): the stage 4 review of issue 1309 is on main at docs/project/reviews/review-2026-12-16-karakus-1309-s75-and-rectangle-bound.md (think-2shi; no defect found, nothing registered); result-requests.yaml links it from the entry. Owner questions unchanged.
