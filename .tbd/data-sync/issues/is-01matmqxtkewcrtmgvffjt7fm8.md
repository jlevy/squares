---
type: is
id: is-01matmqxtkewcrtmgvffjt7fm8
title: "Build check of #1467's Lean statement Packings.N072.packs (s(72) at side 8999562863581/10^12, Sq26.Packs)"
kind: task
status: closed
priority: 3
version: 4
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
review: null
created_at: 2026-12-27T02:19:44.338Z
updated_at: 2026-12-28T04:22:59.705Z
closed_at: 2026-12-28T04:22:59.705Z
close_reason: "Completed in Wave 6 (PRs #1476-#1480, Stage 7 ledger PR #1482; live deploy 06f89ccb1a verified 11398/11398)"
resolution: null
duplicate_of: null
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

## Notes

2026-12-27 05:40Z (coord-1225, review C2 of pull request 1469): #1467's n72-lean-statement now reads as #1465's proof does. A proof checked by a proof assistant of a bound the record holds is a formalization entry by the runbook's table, as T-154 is at 17; whether it is registered beside T-532, at which rung once its build is checked, and its credit are the owner's, carried as owner item 27 of pull request 1469 (e1ded181d2). The build check this bead queues is unchanged and not run.
