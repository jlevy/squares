---
type: is
id: is-01map35pgxmy6eqq76bmak7y1z
title: "Validation: replay T-530, s(43) = 7 in Lean 4 (#1444), 269 native_decide evaluations, 361.5 CPU-hours recorded; held, no cap"
kind: task
status: open
priority: 2
version: 1
labels:
  - validation
  - intake
dependencies: []
parent_id: is-01manyjzb2wk1pme0933x7xyf0
created_at: 2026-12-25T07:55:43.516Z
updated_at: 2026-12-25T07:55:43.516Z
---
Replay of T-530, Poojan Vachharajani's s(43) = 7 in Lean 4 (jlevy/squares#1444), held: this pass has no compute cap, and the source prices the evaluations at 361.5 CPU-hours, above the owner's standing 40 CPU-hour item cap.

## Validation
- Claim: s(43) = 7, SqPack.T2.N43Join.isOptimal_43 : SqPack.IsOptimal 43 7, at pj-mathematician/square-packing-proofs f086496c8a744ba3d31d08ccfaab34cf351f7640 (tag v1.5.1), s43/; retained in packing/resources/web/vachharajani-s43-s248-s521-lean-2026-12-24/ (all of s43/ but two gzip receipts). Checker: Lean v4.36.0 kernel with Mathlib fc4f59e5, and Lean's compiler for the 269 native_decide evaluations (268 runWide, one Deep.runDeep for the case (6, 25)).
- Run: a statement audit of N43Join/Final.lean and SqPack/Basic.lean (blob 07c24328, the one the #1375 review read); a kernel build of isOptimal_43_of_evaluations (`bash tools/setup.sh`, then `lake build` in lean/SqPack, under six minutes of wall time by the source); then the 269 evaluations (`bash tools/run_all.sh`, ends `done: CHECK PASS`), or a sample of them first. Independent route without Lean's compiler: the author's two C++ programs in s43/outside/ (13 and 25 hours), which are not independent of the author, or a clean-room search.
- Cost: 361.5 CPU-hours for the evaluations by the source's s43/AUDIT.md (seven batches on 192-processor machines; the cheapest class 12 minutes, (6, 25) 16.6 hours), plus the build of the library; the kernel part is minutes.
- Budget status: held (no compute cap set for the 2026-12-25 pass; above 40 CPU-hours an item). The statement audit and the kernel build are within minutes and runnable.
- Possible subset under the cap: the statement audit, the kernel build of isOptimal_43_of_evaluations, and a declared sample of the 269 classes priced under 40 CPU-hours (the cheapest half take under 50 minutes each by the source), for the owner to approve.
- Depends on: the owner's cap or approval of a subset; a distinct-family reviewer if F9 of the #1375 review applies again (the source's AI assistance includes Claude models).
- Done when: a replay receipt with the axiom report of isOptimal_43 (propext, Classical.choice, Quot.sound and the 269 evaluation axioms) is retained, cited by a replayed-here evidence entry on T-530, and the entry's unfinished_confirmations item is removed.
- Machine note: up to 8.8 GB for one process, 192-way parallel in the source's run; not to share a machine with a gate.
