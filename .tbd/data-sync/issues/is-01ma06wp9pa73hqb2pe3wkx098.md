---
type: is
id: is-01ma06wp9pa73hqb2pe3wkx098
title: "Import Hakan Karakuş: s(75) = 9 by a side-nine certificate, s(k^2 - 6) = k for every k >= 9 and a uniform rectangle bound for a, b >= 14, computer-assisted with Lean deductions (Hakkush-07/square-packing a0a6adb, six-deletions); overlap with issues 1290 and 1306, credit and evidence class for the owner (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T19:57:25.174Z
updated_at: 2026-12-16T19:57:25.174Z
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
