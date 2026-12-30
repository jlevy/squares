---
type: is
id: is-01mb2mxhwe1n5kxr93cj9tnj4d
title: "Validate #1506 (Xingchen Li): build and replay lixc21/square-packing 4070f3c in Lean 4.36.0 (23 modules, ~13 min wall / ~0.43 CPU-h; A-051 to A-054)"
kind: task
status: open
priority: 2
version: 1
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01mb2g9vhfqm565pjy2fbqex83
created_at: 2026-12-30T04:56:44.173Z
updated_at: 2026-12-30T04:56:44.173Z
---
Lean 4.36.0 build, axiom check, independent bridge, and negative controls for jlevy/squares#1506 (Xingchen Li, lixc21/square-packing@4070f3cc76f126a5db341c4f28f7589e13ab83e0).

## Validation
- Claim: Xingchen Li's three-phase bounds for W_2(k - delta) across k >= 2, 0 < delta <= 1/2 (jlevy/squares#1506, A-051 to A-054), Lean 4.36.0 formalization at lixc21/square-packing@4070f3cc76f126a5db341c4f28f7589e13ab83e0 (SquarePacking.main_three_phase_theorem and main_three_phase_packing_theorem).
- Run: Under Lean 4.36.0 (leanprover/lean4:v4.36.0), clone lixc21/square-packing at 4070f3cc76f126a5db341c4f28f7589e13ab83e0, run lake exe cache get (Mathlib fc4f59e577feb1a4956671bc04ac18aaaf8cd842), lake build --wfail SquarePacking, #print axioms on all exported theorems (main_three_phase_theorem, main_three_phase_packing_theorem, minWastedArea_three_phase_lb, minWastedArea_three_phase_ub, phase_I_lower_bound, minWastedArea_three_eighths_lb, minWastedArea_three_fifths_lb, explicit_three_fifths_ub, minWastedArea_three_fifths_ub), plus an independent packing-definition bridge and negative controls; retain receipts.
- Cost: ~0.43 CPU-hours (~13 minutes wall, 774 s, LEAN_NUM_THREADS=2 from cached Mathlib; source report on 12-core Linux x86_64).
- Budget status: gated on decision (fits under the standing cap; waiting for an environment with Lean 4.36.0 / elan and approval to build upstream Lean code).
- Possible subset under the cap: full 23-module lake build --wfail SquarePacking fits as one run.
- Depends on: think-o8tz (Stage 4 blind mathematical review) and Lean 4.36.0 / elan availability.
- Done when: clean build exits 0, axiom check reports only [propext, Classical.choice, Quot.sound], independent bridge and mutated controls pass, and receipts are retained and mapped on A-051 to A-054.
- Machine note: Needs elan/Lean 4.36.0 and Mathlib cache; source reports 14 GB virtual memory limit per process with LEAN_NUM_THREADS=2.
