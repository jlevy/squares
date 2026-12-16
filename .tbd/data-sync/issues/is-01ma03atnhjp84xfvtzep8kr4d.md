---
type: is
id: is-01ma03atnhjp84xfvtzep8kr4d
title: "Blind stage-4 review of issue 1306 (Vachharajani: Lean, s(k^2-6) = k for all k >= 11, pin 55900d3b)"
kind: task
status: closed
priority: 2
version: 4
delegate: lane-r1306
labels:
  - intake
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-16T18:55:14.097Z
updated_at: 2026-12-16T22:32:08.585Z
started_at: 2026-12-16T18:55:15.205Z
closed_at: 2026-12-16T22:32:08.584Z
close_reason: PR 1311 merged; review on main, nothing registered
resolution: null
duplicate_of: null
---

## Notes

lane-r1306, 2026-12-16 UTC. Blind stage 4 review of issue 1306 delivered as DRAFT PR 1311
(branch claude/review-1306-k2m6-lean, head 473a6ba04a). Bead left open for the coordinator.

Deliverables: docs/project/reviews/review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md;
packet packing/resources/web/vachharajani-1306-review-2026-12-16/ (no file of the source);
one row each in docs/project/document-map.yaml and SYNOPSIS.md. No registry, witness,
result-requests or intake-watch row touched; nothing registered.

Freezes: plan 9a8d45ec15; clean-room programs 2b8a4553c2; findings 4560cb9f4c; replay
addendum 67655ae9fb. Reviews of 1261 and 1290 read only after the findings freeze.

Verdict by item.
- Pin: holds. Commit 55900d3b exists, tag v1.1.0 resolves to it, all 133,861 lines of the
  author's SHA256SUMS match the Git blobs. Zenodo not read (zenodo.org refused, 403).
- Statement: this project's s(k^2 - 6) = k, decided in Lean against a reference written
  blind (Lean kernel and nanoda). Limit: the top module was not compiled here.
- Trust base: kernel only by reading; two word searches over all files clean; plain
  lakefile; 9,421,692 `decide +kernel` in the closure of 133,568 modules. The frozen
  module-by-module audit covered 353 modules; its closure-wide run was stopped at 35 min,
  undecided.
- Architecture: not an induction. k = 11, 12 own boards; 13, 14 by a corner fact and a
  seam or border; every k >= 15 by one periodic weight with a constant margin.
- Replay: partial. In two kernels here: statement bridge, upper bound for every k,
  counting step, the family's budget identity, and a conditional theorem for every
  k >= 11 from the four cells and one family hypothesis. 346 modules built (314 of the
  closure, 2,209 kernel decisions); 225 of 250 reduction modules. Not replayed: the
  periodic transfer (25 modules; three stopped by a 7 GiB memory guard) and every
  certificate apart from five sampled modules. Full build estimated at the order of
  1,700 CPU-hours on this machine.
- Register: no contradiction at any count from k^2 - 6 to k^2, k = 11 to 18.

Findings: none blocking. F1 major and open (certificates not replayed; the author's
record is a join of 83 bundles). F2, F3 minor, of the issue text (cost; exit codes).
F4 to F9 and A1, A2 notes.

Cost: about 3.2 CPU-hours of the lane's own computation (Lean 2.4), against the cap of 40.

Open for the owner, decided nowhere:
1. Credit and priority against issue 1290, and issue 1309 which main now records.
2. Evidence class of a Lean proof not replayed here.
3. Whether to pay for more: full build, one part, clean-room finite checks, or the
   author's bundles and logs.
4. How an infinite family is recorded.
5. What becomes of T-421's unfinished confirmation.
6. The sixteen counts that move by monotonicity.
7. Whether a reviewer of another system family is wanted.
8. Licence and retention (Apache-2.0, 6.27 GB).
9. The Zenodo record, unread.
