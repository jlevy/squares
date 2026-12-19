---
type: is
id: is-01m9ykyxwmmrjknnjge106xg9e
title: "Import Hakan Karakuş: s(k^2+1) - k of exact order k^(-2/5), s(k^2+m) - k of order k^(-2/5) + m/k for 1 <= m <= k, and the exact grid plateau, in Lean (Hakkush-07/square-packing 8be3389; reported in a comment on #1245) (no issue)"
kind: task
status: open
priority: 2
version: 3
labels:
  - result-import
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
created_at: 2026-12-16T05:07:21.108Z
updated_at: 2026-12-16T05:20:10.845Z
---
Found by lane w1216a on the watch read of 2026-12-16 (sweep of 04:55Z, think-lg43). NOT imported, NOT reviewed, nothing checked, nothing run: this bead only gives the item an owner. No issue of its own reports it; the author announced it in comment 1 on jlevy/squares#1245 (issuecomment-7715648048, 2026-12-14T22:13:26Z), and that issue's entry in result-requests.yaml says it needs its own intake and stage 4 review. think-kpvh (asymptotics plan, phase 1) lists it for triage.

Source: Hakkush-07/square-packing commit 8be3389834b697961dcee53a315d702d27011423 ("s(k^2+m)-k bound improvement", committed 2026-12-14T21:22:42Z), the head on 2026-12-16; 60 files. Author Hakan Karakus. Licence: Apache-2.0 code (LICENSE), CC BY 4.0 papers and docs (LICENSE-CC-BY-4.0); vendor/evand/above-int/ is Evan Daniel's lean-above-int at dcf08a68 under MIT.

The claim as the source states it (papers/one-more-square-above-a-grid, a "working manuscript", abstract; results/square-packing.md; docs/wasted-space.md):
1. Any packing of more than k^2 unit squares in a square of side k + eps leaves at least c eps^(-3/2) area uncovered, for sufficiently small eps > 0, the constant uniform in the packing and in k.
2. s(k^2 + 1) - k is of exact order k^(-2/5), and uniformly for 1 <= m <= k, s(k^2 + m) - k is of exact order k^(-2/5) + m/k.
3. The grid stays optimal for 0 <= eps < c k^(-2/5), and there W(k + eps) = 2 k eps + eps^2.
The source says the lower bounds and the plateau are unconditional Lean theorems, and that the matching upper bound uses the waste constructions of Bui (arXiv:2508.04603v2) or McClenagan (arXiv:2602.01484), W(x) <= B x^(3/5), with only the deduction from that estimate in Lean.

Lean statements (SquarePacking/WastedSpace/GridThreshold.lean, namespace as in the file; names read from the file, not built): exists_gridWasteObstruction, minimumSide_extra_lower (a (k^(-2/5) + m/k) <= minimumSide (k^2 + m) - k for all 1 <= m <= k, one constant), minimumSide_one_more_two_fifths, grid_plateau_two_fifths (packingNumber (k+t) (k+t) = k^2 and minimumWaste (k+t) = 2kt + t^2 for 0 <= t < a k^(-2/5)), minimumSide_extra_upper_of_waste (conditional on the waste upper estimate). Twenty-four new modules under SquarePacking/WastedSpace/GridThreshold/. It builds on Daniel's signed tile estimate and slit stability (jlevy/squares#1245, recorded in asymptotic-waste-bounds.yaml as [Daniel above-integer Lean 2026-12-14], k^(-1/2)); the record has no k^(-2/5) lower bound just above an integer.

File pins at 8be3389 (path, git blob, SHA-256):
- SquarePacking/WastedSpace/GridThreshold.lean 3b74fc911bbe7a2de489f6972356dce234f36846 601973867cfecd7bf1503367f5e463a45761e90be9d83bf6257ff53bfc62276d
- papers/one-more-square-above-a-grid.tex 4ad52850580210e805a8d4b720898164e586d1b4 1b0f10b2c08af869e15c9df5d8efc467690dff2b8e2e070c8b7489aa2d35e30f
- papers/one-more-square-above-a-grid.pdf c384c82fcb734729423938d0fb82a915b2131708 e24e77477cd91740d611712a2403e784557032dc7d7d7449c7a1a5aa7d46c7d6
- docs/wasted-space.md 1b2f5dbb0dcd0ca731d58871b51108440ec69d80 8fd75d3c641fecaddc213d0b545bc61a274aca185187b35d7ffaa0f08570498f
- results/square-packing.md 37b2a5295509c536a9e9b9895ff02e2068774b47 4cab94378ac4035a03bc24af47e4148a708fbbb9c1d7b1b87bdc7a47d5e4f00b

Owner questions: is this a new row of asymptotic-waste-bounds.yaml imported by stages 2 to 4 with a packet at 8be3389, or part of think-kpvh's triage; does an issue get opened or the #1245 comment stand as the report; and how the row relates to think-s786 (79e7a2e) and think-nxp7 (7390ca3).

blocked_on: none
