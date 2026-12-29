---
type: is
id: is-01mazt45kxne1fa6d38dxqv2gx
title: "Stage 4 review of #1494 (Karakuş): s(n) >= min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)} for every n >= 36, dominating T-180, and 229 lower bounds from n = 315 to 1014 by tapered interpolation of de Winter's covers (67b915fc4a47; T-584, T-585)"
kind: task
status: in_progress
priority: 2
version: 7
delegate: coord-1225
labels:
  - intake
  - review
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:30:00.573Z
updated_at: 2026-12-29T08:28:01.477Z
started_at: 2026-12-29T08:27:22.662Z
---
Stage 4 mathematical review owed for jlevy/squares#1494 (Hakan Karakuş, Hakkush-07/square-packing at 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8), registered by lane-aq-1229 (29 December 2026 intake pass, think-sy2r) at V0/C0 as T-615 (the general bound) and T-616 (the 229 counts).

Claim: for every n >= 36, s(n) >= B(n) = min{k + 1, sqrt(n + 5), 4 + sqrt((k - 4)^2 + m)}, k = floor(sqrt n), m = n - k^2, equivalently W(k + r) >= min{5, 8r} for k >= 6, with B(n) >= Hosono's T-180 at every nonsquare n >= 49 (equality exactly when (k + 1)^2 - n is 1, 2 or 3); and 229 individual lower bounds from n = 315 to n = 1014, from de Winter's 62 periodic covers of #1461 (T-550) extended by whole periods with tapered interpolation (228 of them) or density reduction (n = 924).

Read: papers/a-simple-lower-bound-for-square-packing.tex (three pages) and its inputs, which are themselves unregistered or reported: papers/five-units-above-the-area-bound.tex (W > 5 for k >= 610 and the finite tests below it), papers/a-growing-area-correction-for-square-packing.tex (the perimeter estimate, row 0: L <= 8 + 411 r + 205 r^2), papers/tapered-interpolation.tex, the grid theorem for 6 <= k <= 9 (SquarePacking/Finite/Grid.lean), T-454 and earlier for 10 <= k <= 20, s(K^2 - 6) = K, and de Winter's 21.1936 cover (T-550, V0/C0). Audit SquarePacking/Finite/Simple.lean line 100 (conditional on explicit inputs) and Simple/Comparison.lean line 29. A clean-room recomputation of the 423-pair finite step and of the 229 values is priced on its own validation bead.

Already done here (lane-aq-1229, own code under packing/campaign/issue-intake/2026-12-29-karakus-1494-1446/review/): B(n) evaluated exactly for 36..1024 against the register; it is >= the T-180 floor at all 950 nonsquares 49..1024 (875 strict, 75 ties at gaps 1, 2, 3), and all 229 proposed values exceed every lower bound the register holds at their counts.

Done when: a review record gives a verdict on the proof and its inputs, and T-615's and T-616's rungs follow it.

## Notes

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n), drafted as T-615) is T-584, and T-613 (the 229 lower bounds, drafted as T-616) is T-585; T-612 to T-616 are not on main. #1491, #1492 and #1493 are not registered: their theorems are pending intake as A-047, A-048 and A-032. Every reply and record cites the main ids.
