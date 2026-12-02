---
type: is
id: is-01m8v02n6yqq46a7mff2e7syre
title: Stage 4 blind review of issue 1117's asymptotic bounds
kind: task
status: closed
priority: 2
version: 6
delegate: r1117
labels:
  - intake
  - review
dependencies: []
parent_id: is-01m8thvyv7bhpcbrajgg1n4wbx
hold: null
hold_until: null
created_at: 2026-12-02T09:06:26.654Z
updated_at: 2026-12-02T10:46:51.294Z
started_at: 2026-12-02T09:06:33.747Z
closed_at: 2026-12-02T10:46:51.294Z
close_reason: Review merged in PR 1123
resolution: null
duplicate_of: null
---
Blind stage 4 review (lane r1117) of jlevy/squares issue 1117, Hakan Karakuş: W(k+1/2) = Omega(k^(3/5)) and c*(k) = Omega(k^(3/8)), each with a Lean declaration, source Hakkush-07/square-packing at 258736fca644fadeb8b562fccb0b3fea76d844e6. Order: plan frozen from the issue text; statement audit of the two Lean theorems and their definitions before any proof is read; build and axiom receipt; mathematical read of the two manuscripts; findings frozen; review document and packet. No registry records. Branch claude/intake-2026-12-02-review-1117. Import bead: think-rdf4.

## Notes

2 December 2026, lane r1117. Blind stage 4 review done and pushed: draft pull request 1123, branch claude/intake-2026-12-02-review-1117. Review: docs/project/reviews/review-2026-12-02-karakus-1117-asymptotic.md; packet: packing/resources/web/karakus-1117-review-2026-12-02/.

Verdict per claim. A, W(k+1/2) = Omega(k^(3/5)), SquarePacking.WastedSpace.halfInteger_three_fifths: statement faithful and stronger (every natural k); builds here; axioms propext, Classical.choice, Quot.sound only; no vacuity found. B, c*(k) = Omega(k^(3/8)), SquarePacking.Deficiency.cStar_three_eighths: statement faithful; builds here; the same three axioms; no vacuity found.

What ran. Lean 4.36.0, Mathlib fc4f59e5 from its prebuilt cache (already on the machine), lake build of 94 project modules in 8 min 58 s on two CPUs; the source's Axioms.lean and replay.sh pass (94 modules replayed); four mutation controls refused, sorry control prints sorryAx; a bridge states both claims in the review's own definition of a packing, equivalent to the source's (packs_iff). About 15 CPU-minutes, 10.7 GB of scratch at the peak.

Mathematics. Second manuscript re-derived in full; first along its main line (reduction, mixed-mode identity, parameter choice); the Fourier error terms were read for structure only.

Findings: nine notes, none blocking. F2 the constants are not effective (compactness), so Ryu's explicit bounds keep their ranges. F3 the pin proves three further public theorems, one raising Roth-Vaughan's exponent to 3/5 at every side. F4 claim A answers Chung-Graham's Challenge 3 and refutes Challenges 1 and 2 (read in the author's version, p. 12).

Held for the owner (think-rdf4): where asymptotic theorems sit in the record and at which rungs; whether the pin moves to the head (two later commits: s(k^2-1)=k and cube packing; no definition changed); who reads the first manuscript's analysis. No registry record was written, no source retained, no comment posted.

Head 353dafbd669693bff332b21d96e6b86c39b575d2. Local: packing-validate --edit (71 steps) and --records (55 steps) exit 0. Hosted CI green at the head: 16 succeeded, 41 skipped, none failed; packing-required and pages-required succeeded. The first hosted run failed on tests/test_lean_closure.py because the packet committed a closure receipt for a source it does not retain; the receipt was replaced by its totals and digest, and no test changed. Scratch (toolchain, build, clone, worktree) removed. Left open for the coordinator.
