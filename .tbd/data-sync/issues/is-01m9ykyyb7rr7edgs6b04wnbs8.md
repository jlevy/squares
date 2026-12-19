---
type: is
id: is-01m9ykyyb7rr7edgs6b04wnbs8
title: "Evidence update for T-395 (#1228): Karakuş's c2dc512 changes eight files of the f87a048 pin and adds a Lean wall-gain theorem for the 1/(84L) gain (FineGrid); file facts only"
kind: task
status: open
priority: 2
version: 2
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T05:07:21.575Z
updated_at: 2026-12-16T05:20:11.138Z
---
Found by lane w1216a on the watch read of 2026-12-16 (sweep of 04:55Z, think-lg43). NOT imported, NOT reviewed, nothing checked, nothing run. File facts only; whether any registered evidence moves is for this bead's owner.

Source: Hakkush-07/square-packing commit c2dc51229059d76aeb5e8c160b482a58194250c3 ("refactor and some additions", committed 2026-12-13T18:21:50Z), 187 files, the parent of 8be3389. It is the commit Evan Daniel's #1245 formalization builds on. Author Hakan Karakus; Apache-2.0 code, CC BY 4.0 papers.

It changes files of the karakus-1228-half-integer-lower-2026-12-12 packet, which pins f87a04859c27c63857464c8253254f3d59316ed0 (issue 1228, T-395, validation bead think-t4at for the half-integer theorem and its gain):
- Modified: SquarePacking/Finite/Endpoints.lean, Envelope.lean, Grid.lean and TileBounds.lean; papers/how-little-can-half-a-unit-cost.tex and .pdf; verification/external/square-packing/README.md and verify.py.
- Added: SquarePacking/Finite/FineGrid.lean with FineGrid/Cells, Certificate, Periods, Shift, Table, WallProfile and Windows; SquarePacking/Finite/Clamping/Chords.lean; verification/external/square-packing/CheckFineGrid.lean.
- Unchanged: every file under verification/external/square-packing/data/ (the fifteen finite measures, field8.txt, field16.txt, the survey extract), coverage.cpp, wall.cpp and the other programs.

What the source says changed (results/square-packing.md, the paper's verification paragraph): for the gain s(k^2 + k - 5) > L + 1/(84L), k >= 16, Lean now constructs the fine measure from field16.txt and proves that a signed shift along either axis gains at most 649050539567 |t| / 32000000000 in mass, by integrating the new chords, reducing to aligned 23-cell windows and a kernel check of the table sums; the packing deduction still takes the fine field's mass budget and its corner and one-wall coverage from the external checker. The grid theorems now take GridCertificates for twelve local boards and CitedBounds for 32 survey inequalities. At f87a048 the single-shift estimate was a hypothesis of the Lean development. The registered statement of T-395 is at f87a048 and that pin is by commit, so it stands; this is a candidate evidence update for the half-integer-gain result (a wall-envelope bound moved from an external check to a Lean theorem, by the source's account).

File pins at c2dc512 are the same blobs as at the head 8be3389 for these paths (path, git blob, SHA-256):
- SquarePacking/Finite/FineGrid/Windows.lean 9e77235eac27846c71c4cffa10373753bc3067d3 d14403a812089c270d54e47eb245a2d1a024f7fe3328b14289bd9a09e4d597c0
- SquarePacking/Finite/FineGrid/Certificate.lean 712b3050b3016f77c5e010bf9f86f26d6e92a55d 48d2127e8652b9b0182fc664e18f5813d82028fed7afc5980902c9d0e14e4a04
- SquarePacking/Finite/Envelope.lean 08d9e1b67b3b04f603c01ece66df65ffb4cc31ac 8e53bcce95212cc980050f71f2b950b1dfdb259f247df7b988297fd4a447d704
- SquarePacking/Finite/Endpoints.lean e361b823a5bbd5092614f002b64a62fd225a469f 3f11129cac33b7bfdb9c60d114a830d2b09d563b69d975d59ba5c3f127e777f6
- papers/how-little-can-half-a-unit-cost.tex 22560b271816e60c855fb5fa407f3c3253e5ffb5 968a8a75fb520ec6058e8e1c128f1060065c7e83d2c7caaad39a14d8fdbdfa5a
- verification/external/square-packing/verify.py 133179631709166e858bc50bdef016be68b2dbed dc71ba7f0cb879d00148eba65c325100a155bd858086a19491df72bba47110d7

The rest of the commit is outside unit squares in a square: a proposed computer-assisted proof of s_3(16) = 3 (verification/external/sixteen/, CubePacking/Sixteen/), s_3(114) > 4.98595 and s_3(n) = 5 for 115 <= n <= 125 from square-containing sections and the planar s(21) = 5 (papers/twenty-squares-from-114-cubes), a fractional piercing bound 52/3 <= tau*_3(3) <= 18 and tau_3(3) = 20 (proposed), described in the read for the owner.

Owner question: does T-395's half-integer-gain evidence take this Lean theorem (a packet at c2dc512 or 8be3389 and a replay under think-t4at), or does the registered evidence stay at f87a048.

blocked_on: none
