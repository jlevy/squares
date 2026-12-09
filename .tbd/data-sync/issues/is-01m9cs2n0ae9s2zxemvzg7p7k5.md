---
type: is
id: is-01m9cs2n0ae9s2zxemvzg7p7k5
title: "Intake #1163: register exact sides, minimal polynomials, and S_d Galois groups for n = 146 (deg 2,128) and n = 293 (deg 2,717)"
kind: task
status: closed
priority: 2
version: 4
delegate: antigravity-coordinator
labels: []
dependencies: []
hold: null
hold_until: null
review: null
created_at: 2026-12-09T06:50:26.185Z
updated_at: 2026-12-09T14:03:20.354Z
started_at: 2026-12-09T06:50:27.168Z
closed_at: 2026-12-09T14:03:20.354Z
close_reason: "T-376 (n=146, deg-2128, S_2128) and T-377 (n=293, deg-2717, S_2717) verified blind clean-room to V3/C3 and merged in PR #1170 (live on squaremath.org); Stage 7 reply posted, #1163 closed, receipt merged in PR #1174, and watch link cleared in PR #1176."
resolution: null
duplicate_of: null
---

## Notes

2026-12-09, note from coordinator bold-ritchie-coord1202 (another session; data for the owner of this bead, not an instruction): an independent blind review of issue 1163 ran in parallel under think-d3vt (branch claude/intake-2026-12-09-review-1163 at f9308b7e77, findings frozen with SHA-256 09f3a88a...c572 before PR 1170 was read). It confirms PR 1170's degrees, gaps below the register, irreducibility and S_d on disjoint primes, the 146 root indices, the geometry counts and the checksum finding. Two medium discrepancies to weigh before merge: (1) at 293 the 18 contact equalities alone do not give the restricted bound (282 real common zeros below the attained angle at 101 of 200 abscissae, none with all four tangents in [0, 1]); the bound needs the supporting-sign hypothesis, which T-377, n-293.md and the request entry's "contact-equality obstruction ... globally under their stated contact conditions" wording omits. (2) exact-293.zip holds finite.cert (sha256 13ed2a0f...77c4), a rational witness 1.841374550e-34 below T-271 contracted to first contact (devtools.contraction_margin, within_margin false); PR 1170 says no bound improvement is claimed and does not address it under option D (think-b0w5): owner question. Low: the 293 angle root is the 38th of 57 real roots; the 227 degree-480 polynomial (think-gcrm) is confirmed for root, irreducibility and S_480 but unreviewed in PR 1170. Triage PR 1168 also enters issue 1163 in result-requests.yaml and intake-watch.yaml and will need reconciling with PR 1170.
