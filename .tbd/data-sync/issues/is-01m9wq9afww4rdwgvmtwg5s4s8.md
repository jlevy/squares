---
type: is
id: is-01m9wq9afww4rdwgvmtwg5s4s8
title: "Replay #1245 (evand) Lean 4.36.0 AboveInt formalization locally for V3/C3 promotion"
kind: task
status: open
priority: 2
version: 1
labels: []
dependencies: []
created_at: 2026-12-15T11:26:58.555Z
updated_at: 2026-12-15T11:26:58.555Z
---
Locally build evand/square-packing@dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532 (lean-above-int/, MIT) on leanprover/lean4:v4.36.0 + Mathlib fc4f59e5 over Hakkush-07/square-packing@c2dc51229059d76aeb5e8c160b482a58194250c3 (Apache-2.0): run lake build AboveInt, #print axioms on all 12 exported theorems (standard axioms only), and replayFromImports; retain build_receipt and axioms_receipt under packing/resources/web/evand-1245-review-2026-12-14/out/ and promote [Daniel above-integer Lean 2026-12-14] in asymptotic-waste-bounds.yaml, result-requests.yaml, and site-changelog.yaml from V0/C1 to V3/C3 (~0.1 CPU-h with Mathlib cache). Refs #1245, PR #1251, PR #1254.
