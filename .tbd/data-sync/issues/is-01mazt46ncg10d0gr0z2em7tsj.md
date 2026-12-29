---
type: is
id: is-01mazt46ncg10d0gr0z2em7tsj
title: "Validate #1491-#1494: build and replay Karakuş's Lean library at Hakkush-07/square-packing 67b915fc4a47 (2,218 Lean files; about 4 to 6 CPU-hours, estimated; held above the lane cap; T-584, T-585, and A-032, A-047, A-048 pending intake)"
kind: task
status: in_progress
priority: 2
version: 6
delegate: lane-aq-1229
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:30:01.644Z
updated_at: 2026-12-29T08:27:44.811Z
started_at: 2026-12-29T02:30:12.469Z
---
Validation item for jlevy/squares#1491, #1492, #1493 and #1494 (T-612 to T-615): build Hakan Karakuş's Lean library at Hakkush-07/square-packing 67b915fc4a47e7d2af7c763e2f30c10cb22c62d8 and replay it. Opened by lane-aq-1229 (29 December 2026 intake pass, think-sy2r). Held: above the lane's one-CPU-hour cap, and a source's Lean project is never built as delivered in an intake pass.

## Validation
- Claim: the Lean 4.36.0 theorems the four issues link (SquarePacking/WastedSpace.lean, WastedSpace/Row.lean, NonintegerOptima/{Optimal,Exceptions,Comparison}.lean, GridThreshold.lean, OrientationThreshold.lean, Finite/UniformGap.lean, Transition.lean, Finite/Simple.lean and Simple/Comparison.lean among them) check, depend only on propext, Classical.choice and Quot.sound (verification/Axioms.lean), and state what the issues and T-612 to T-615 say (verification/Signatures.lean).
- Run: in a clean container, `lake exe cache get` (Mathlib v4.36.0 by lake-manifest.json), then the targets each issue names (#1491: SquarePacking.WastedSpace.Row and the WastedSpace root; #1492: SquarePacking.WastedSpace.NonintegerOptima, CompressionAngles, FixedOrientations.Improvement; #1493: SquarePacking.WastedSpace.OrientationThreshold, SquarePacking.Finite.UniformGap, SquarePacking.WastedSpace.Transition; #1494: SquarePacking.Finite.Simple), then `lake build`, `lake env lean verification/Axioms.lean`, `lake env lean verification/Signatures.lean` and `lake env bash verification/replay.sh --jobs 2`; retain build_receipt, axioms_receipt and the replay log; a statement audit beside it is the review beads' (think-5u5y, think-9mpy, think-hd1g, think-t61q).
- Cost: 4 to 6 CPU-hours, an estimate. Basis: the #1117 review built 94 modules of this library in 8 min 58 s wall on 2 CPUs (6 min 47 s of build CPU, about 15 CPU-minutes with the cache fetch); the library now holds 2,218 Lean files under SquarePacking/ (2,904 files in the tree), so a full build scales to about 2.5 to 3 CPU-hours, and replay.sh re-checks every module in a fresh process, about as much again. The producer's GitHub Actions run 52400983798 was not readable from this session (HTTP 403), so its timing is not used.
- Budget status: held, above the lane cap of one CPU-hour; runnable by the owner or a later pass with a compute budget.
- Possible subset under the cap: the #1493 targets alone (OrientationThreshold, UniformGap, Transition and their imports), or the #1494 target SquarePacking.Finite.Simple, each probably under one CPU-hour with the Mathlib cache; unmeasured.
- Depends on: nothing; the review beads may run beside it.
- Done when: the receipts are retained under the packet packing/resources/web/karakus-1491-1494-2026-12-28/ (or a review packet), and T-612 to T-615 cite them.
- Machine note: elan with leanprover/lean4:v4.36.0, network to the Mathlib cache, about 6 GB of disk; 2 or more cores.

## Notes

Correction, lane-aq-1229, 2026-12-29 (after the first records run). The ids above are superseded. check_source_coverage refuses a recent source a register entry cites without a finite coverage entry, and results.yaml, evidence.yaml and source-coverage.yaml hold finite scopes only (think-kqi1's two-register contract: A-rows hold theorem-wide statements, T-rows their finite projections). So the three asymptotic theorems are not registered: #1491 is pending intake A-047, #1492 is A-048, #1493 is A-032 (whose status note names the new revision); their evidence entries are withdrawn and result-requests.yaml marks each result not_registered, queued on its item bead (think-63jp, think-xmo2, think-6jqc). #1494's two finite results are registered as T-612 (general bound B(n), scoped to the 962 nonsquares 37..1023, formerly drafted as T-615) and T-613 (229 lower bounds, formerly T-616), V0/C0, evidence E-karakus-1494-simple-bound-report and E-karakus-1494-229-lower-report. Owner decision added: whether modern asymptotic theorems such as these get results.yaml entries at all (it needs think-kqi1's universal-scope design and a coverage representation for asymptotic sources). Lane head 21b4341dc4 plus the disposition commit; T-614, T-615 and T-616 are unused.

2026-12-29 (coord-1225, integration of PR 1495, merged to main as dcbc2b22db): the ids above are the lanes'. On main, T-612 (general bound B(n), drafted as T-615) is T-584, and T-613 (the 229 lower bounds, drafted as T-616) is T-585; T-612 to T-616 are not on main. #1491, #1492 and #1493 are not registered: their theorems are pending intake as A-047, A-048 and A-032. Every reply and record cites the main ids.
