---
type: is
id: is-01matmqxtkewcrtmgvffjt7fm8
title: "Build check of #1467's Lean statement Packings.N072.packs (s(72) at side 8999562863581/10^12, Sq26.Packs)"
kind: task
status: open
priority: 3
version: 1
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01matm188rhb8xxt3hdkydxmzv
created_at: 2026-12-27T02:19:44.338Z
updated_at: 2026-12-27T02:19:44.338Z
---
Build check of the Lean statement of #1467's bound, Packings.N072.packs (lean/N072.lean and lean/PackingCheck.lean at ender-bailey/square-packing-results@50b18cdae2e1aac9221c0ec362d213eafeb172c5, retained in packing/resources/web/bailey-1467-n72-upper-2026-12-26/source/lean/), under the import bead think-307l. Created by lane-t-1227 on 27 December 2026. The author's comment 8105166119 reports that the theorem holds at side 8999562863581/10^12 against Michael Lingzhi Li's Sq26.Packs definition (MichaelLLi/packing-26-unit-squares at eb9815785e40585624ef3a09f673246af86a99d4, subDir lean), that the trusted base is the kernel with propext, Classical.choice and Quot.sound and Sq26.Packs, with no native_decide and no sorry, and that "Nobody outside our project has reviewed the Lean files". Nothing was built here, by the brief of this pass.

## Validation
- Claim: Packings.N072.packs, that 72 unit squares fit in side 8999562863581/10^12, by the retained lean/ folder (toolchain leanprover/lean4:v4.36.0, Mathlib through lake-manifest.json).
- Run: a clean build under the retained toolchain in a fresh directory (lake exe cache get, then lake build), #print axioms on the theorem, and a check that Sq26.Packs at the pinned revision states the s(n) packing property (unit squares, interiors disjoint, inside the square of the given side); then whether the Lean statement's side, the 12-place ceiling, is the bound the record registers.
- Cost: unpriced; a Mathlib cache download of several gigabytes and a build of two files, likely under one CPU-hour. A sample run would price it.
- Budget status: gated on decision: whether the record registers the formalization as a separate result, and at which rung, is the owner's (the formalization sits at the ceiling, above the exact side the replay decides).
- Possible subset under the cap: the axioms print alone after a build.
- Depends on: network access to the Lean and Mathlib release hosts; the owner's word on how a formalization of an already-replayed bound is recorded.
- Done when: a receipt of the build and the axioms is retained in the packet and the result's entry cites it.
- Machine note: needs several gigabytes of disk for Mathlib; do not run beside a gate on a small machine.
