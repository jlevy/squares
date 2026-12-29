---
type: is
id: is-01mazt47r9veaw9jtg70h3fkt1
title: "Validate #1494: clean-room recomputation of the 423-pair finite step and the 229 lower bounds by whole-period extension and tapered interpolation of de Winter's 62 covers (67b915fc4a47; T-615, T-616)"
kind: task
status: in_progress
priority: 2
version: 3
delegate: lane-aq-1229
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:30:02.761Z
updated_at: 2026-12-29T02:32:51.169Z
started_at: 2026-12-29T02:30:13.164Z
---
Validation item for jlevy/squares#1494 (T-615, T-616): a clean-room recomputation of the finite steps of Hakan Karakuş's general bound and of the 229 individual lower bounds, at Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 (verification/external/interpolation/). Opened by lane-aq-1229 (29 December 2026 intake pass, think-sy2r). Held: the source's programs are not run as delivered in an intake pass, and an independent implementation of tapered interpolation is review-sized work.

## Validation
- Claim: (a) the 423 pairs (k, m) with 21 <= k < 120, 2 <= m < k/3, (k - 8)(2k - 8) < 464 m are each excluded by de Winter's 21.1936 cover extended by k - 21 periods (193 without shortening, 230 with tapered interpolation, w = A - 18, ramp rho = (w - 1.416)/2, t = 0.04), as simple.py reports; (b) the 229 proposed sides, n = 315 to 1014, each follow from one of de Winter's 62 periodic covers (59 used) by whole-period extension and tapered interpolation (228) or density reduction (n = 924), as bound.py reports; (c) layers.py's finite tests for 21 <= k < 610 in the five-unit bound.
- Run: an independent exact-rational implementation of the cover mass after whole-period extension, the density reduction and the tapered interpolation recurrence of papers/tapered-interpolation.tex, reading de Winter's 62 witnesses (retained unchanged from JoostdeWinter/square-packing d195a287 in the packet) and checked against de Winter's own cover check, with negative controls (a side raised by 1e-9 and a cover period removed must fail).
- Cost: under one CPU-hour of computation by the source's description (simple.py and bound.py are pure Python over 62 small witnesses); the cost is the implementation and its review, about a day of reviewer time, not compute.
- Budget status: held for the review lane; compute fits the cap, the clean-room implementation does not fit an intake lane.
- Possible subset under the cap: the 193 unshortened pairs of (a), which need only cover mass after extension and density reduction, and n = 924 of (b).
- Depends on: the stage 4 review of #1494 reading the tapered-interpolation method.
- Done when: a retained receipt reproduces the 423 exclusions and the 229 values exactly or names each disagreement, and T-615 and T-616 cite it.
- Machine note: CPython 3.14 with fractions; no network beyond the retained packet.
