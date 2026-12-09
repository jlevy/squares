---
type: is
id: is-01m9cjtf6pgph8psae6jyb7k69
title: "Import Joost de Winter: exact side polynomials and Galois groups for Evan Daniel's layouts at n = 146 (deg 2128) and n = 293 (deg 2717) (#1163)"
kind: task
status: in_progress
priority: 2
version: 4
delegate: r1163
labels:
  - result-import
dependencies: []
hold: null
hold_until: null
created_at: 2026-12-09T05:01:06.646Z
updated_at: 2026-12-09T08:11:23.579Z
started_at: 2026-12-09T05:01:15.529Z
---

## Notes

2026-12-09, lane r1163 (blind stage 4 review of issue 1163). Left open on the coordinator's instruction.

No pull request was opened from this lane: draft PR 1170 (branch claude/intake-2026-12-08-1163-n146-n293, bead think-t610) already carries a stage 4 review and T-376/T-377. This lane's work is on branch claude/intake-2026-12-09-review-1163 at f9308b7e77 (plan, checkers, receipts, frozen findings, review document; unmerged).

Frozen findings: packing/resources/web/de-winter-1163-review-2026-12-09/frozen/findings.txt, sha256 09f3a88a01f232d7f6b8a2dc1b9c703e0fcf5e6eda5de6a2c61f292e4c68c572, commit 04f09f60f3, pushed before PR 1170 was read.

Decided clean room at 146, 293 and 227: primitive polynomial, isolated root at the stated digits, irreducible, Galois group S_d (own primes from 10007); Q(side) = Q(angle) by an exact bridge; every wall and pair of the 146 and 293 layouts at 1e-110 with symbolic matching of touching items. Sampled and replayed: the restricted lower bounds.

For whoever continues:
- At 293 the 18 contact equalities alone do not give the bound; it needs the supporting-sign hypothesis (tangents in [0, 1]). T-377's wording in PR 1170 does not name it.
- Option D: finite.cert in exact-293.zip is 1.841374550e-34 below T-271 contracted to first contact (devtools.contraction_margin, within_margin false). PR 1170 does not mention it. Owner question.
- The 227 polynomial (exact-227-polynomial.zip, bead think-gcrm) is decided here for root, irreducibility and S_480, and is not in PR 1170.
- Control K1 of this lane was mis-specified and not refused; recorded as F-1 with an owner question.
