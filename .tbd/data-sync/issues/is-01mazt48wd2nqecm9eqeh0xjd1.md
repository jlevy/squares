---
type: is
id: is-01mazt48wd2nqecm9eqeh0xjd1
title: "Import Hakan Karakuş: fixed-deletion thresholds K(d) of order d^(8/3), bounded savings for square covering measures, s^(2)(N) < sqrt N + 1/2 for N >= 1948, five units above the area bound for k >= 610 and a k^(3/8) area correction (Hakkush-07/square-packing 67b915fc4a47; owner decides import or read) (no issue)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - result-import
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-29T02:30:03.917Z
updated_at: 2026-12-29T02:30:03.917Z
---
Import bead for results in Hakan Karakuş's watched repository Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (2026-12-29T01:39:27+03:00, "wasted space leading order term and many more important findings", one commit past 5debee2, 1,488 files changed, +155,791/-2,709) that no issue reports. Found by lane-aq-1229 on the watch read of 29 December 2026 (think-sy2r). The runbook's disposition is an import bead, then a packet at the head, or a read if the owner decides there is nothing to import. Nothing here is registered; the commit's issue-reported results are #1491 to #1494 (T-612 to T-616) and the 688-square certificate of #1446.

Claims at the head that no issue reports, as the papers' abstracts and README pages state them, read and not checked:
- papers/fixed-deletion-thresholds: the threshold K(d) beyond which s(K^2 - d) = K is of order d^{8/3}, with a convergence equivalence.
- papers/bounded-savings-for-square-covering-measures: bounded savings for square covering measures.
- verification/external/goebel/half-unit/ and SquarePacking/Finite/Goebel/HalfUnit.lean: for every N >= 1948, s^{(2)}(N) < sqrt N + 1/2 (150 rational packings below 10000, in Lean from 10000; 1947 unresolved).
- papers/five-units-above-the-area-bound: W(k + r) > 5 for k >= 610, with finite tests below (layers.py); and papers/a-growing-area-correction-for-square-packing: an explicit k^{3/8} correction for more than k^2 squares below side k + 1. Both are premises of #1494's general bound and enter that review; whether they are registered on their own is the owner's.
- Revised papers: changing-the-outer-layer, smaller-squares-for-goebel (cutoff now 586, the #1446 comment), extra-squares-and-a-fixed-tilt, how-many-orientations-strict-compression, three-orientations-suffice, twelve-steps, two-orientation-near-integers; and 976 new files under SquarePacking/WastedSpace/SharpWaste.

Owed: the owner's disposition (import, or a read only). Overlaps: think-c2ve (A-045, A-046), think-kp2d (5debee2's deficiency claims), think-unl7 (A-032, now #1493).
