---
type: is
id: is-01m9kw2v0sesgada6w8eememxm
title: "Import Hakan Karakuş: W(k - delta) >= c k^(3/8) uniformly for 0 < delta <= 1/2, rectangle forms and s(k^2 - m)^2 - (k^2 - m) >= min(m, c k^(3/8)), in Lean (79e7a2e; owner decides import or read) (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-12T00:57:39.096Z
updated_at: 2026-12-12T00:57:39.096Z
---
Found by lane t1212a on the watch read of 2026-12-12 (sweep log of that day). NOT imported, NOT reviewed, nothing run: this bead only gives the item an owner. No issue reports it.

Source: Hakkush-07/square-packing commit 79e7a2e63ea3f1fe8b24fc24c57b6f45ee679ef1 ("s_3(19)=3 and more", 2026-12-12T00:14:54Z), the head. Licence: Apache-2.0 code (LICENSE), CC BY 4.0 papers and docs (LICENSE-CC-BY-4.0). Author Hakan Karakus; the README says ChatGPT assisted with the argument and Codex with the Lean.

New planar statements the commit adds, stated in Lean (SquarePacking.WastedSpace namespace, each listed in verification/Axioms.lean), none in a manuscript:
1. minimumWaste_below_integer_three_eighths (WastedSpace/BelowInteger.lean line 132): one absolute c > 0 with W(k - delta) >= c k^(3/8) for all sufficiently large integers k, uniformly over 0 < delta <= 1/2. The record holds only the limit delta -> 0: c*(k) = Omega(k^(3/8)) and W(k^-) = c*(k) + 1 (issue 1117, packet karakus-asymptotic-lean-2026-11-29 at 258736fc).
2. minimumRectWaste_below_integer_three_eighths (line 109) and minimumRectWaste_below_integer_aspect_ratio (line 155): rectangle forms, W(a, b) >= c m^(3/8) for width a in [k - 1/2, k) and height b >= m, m large, and W(a, b) >= c b / a for integer b and a >= 1.
3. minimumSide_area_excess_below_square (line 198): for large k and 0 <= m <= k, s(k^2 - m)^2 - (k^2 - m) >= min(m, c k^(3/8)). This is a statement about s(n) for prescribed counts, with an ineffective constant and unnamed threshold.
4. WastedSpace/AboveInteger.lean: integral_extraSquareTest, integral_abs_extraSquareTest_tile (error at most 24 eps per tile) and minimumSide_extra_of_many_additions: s(k^2 + m) - k >= (1/3) m^(3/8) k^(-5/8) for k^(3/5) <= m <= k, which docs/wasted-space.md says is by area alone; the small-m case is called a draft, not formalized.
5. Supporting: new Transport/RealSectionDefect.lean; Deficiency/ChordCounting.lean and Deficiency/CompressionNecessity.lean generalized to real sides (height_le_chordWeight_of_width, chordWeight_defect_of_mem, sum_chordWeight_le_of_sections), the earlier public theorems kept as corollaries with their statements. Both files are in the packet's closure at 258736fc (acquisition/upstream-subtree.sha256, receipts/lean-closure.json); that pin is by commit and stands. docs/wasted-space.md gains two sections; README gains one planar table row.

Also, from 2e57a73 (2026-12-11T21:24:23Z): vendor/evand/ holds fourteen Lean modules its README says are Evan Daniel's Sqpack at 412e53061de276471314532b26aeb777939f2f20 (MIT), edited for module headers, and SquarePacking/CubePacking/Asymptotics/Staircase.lean proves cStar_isBigO_two_fifths, c*(k) = O(k^(2/5)) in Karakus's model from Daniel's packs_ryu_thm12 (constant 23, k >= 8,000,000). The record holds that upper bound as reported from Daniel's formalization (evand-fang-ryu-lean-2026-10-18); this is a bridge to a second packing model, not a new bound. The byte identity of the vendored copies was not checked.

Owner questions: is item 1 to 3 a new asymptotic row (or an extension of the 3/8 row) to import by stages 2 to 4, with a packet at 79e7a2e; does item 4 belong in the record at all; and does this fold into think-nxp7, which holds the 7390ca3 proof revision of the 3/5 rows.

File pins at 79e7a2e (path, git blob, SHA-256):
- SquarePacking/WastedSpace/BelowInteger.lean 9b2d0682640b185c04ae7f9683554d6fb78ac1bc c59bc88c2a2a3a85efc0edd5ceea709c6a97d19c37fae272ec9b3df3f8fff3fc
- SquarePacking/WastedSpace/AboveInteger.lean cb8061b54689e3dece260e946ddee792691e0ebe 13d2d10b11204a0a163f8926ad062c4e6014242442b0458b280f74a74c43a856
- SquarePacking/Transport/RealSectionDefect.lean 61e37328a23d63c543783c10d2c1901b18a86641 a851011244c6ae17709cecaa5ad6fe1ddc5a06ee7268fe71f0e4201c3c12d952
- SquarePacking/Deficiency/ChordCounting.lean 3fd1cb04c4520f2ca73880af3ac71da8460c45a3 15acf3ade02930312393d10c7c1661786c7b7e6faa95841d9f2bbba1bb63502d
- SquarePacking/Deficiency/CompressionNecessity.lean 897a3ba7b07b9144d04a27a60a42831be8699eff 3c619720c94ce89ff43e23cbbd49ea57293ad60286196fdcf3d0ae9861cadbdb
- docs/wasted-space.md 0e8dd611f3cf6b58c735efaafefbd25cbcb24a15 df35190b08db73e233787e2b400ca741a9a71668ba7d0a8c9b4bbf0db1f444d1
- SquarePacking/CubePacking/Asymptotics/Staircase.lean aff7bc0b9fe2153b6a59614ef0d1a25dc18c6128 451e1c298fb443f74363fb81d210bbafca0029f212d5a246d9c5df5bd0a977b0
