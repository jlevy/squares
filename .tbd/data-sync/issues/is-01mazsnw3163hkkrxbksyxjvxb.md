---
type: is
id: is-01mazsnw3163hkkrxbksyxjvxb
title: "Validate: MacIver's Lean 4 SquareFeasible proofs at 27 counts (#1487), build and axiom receipts (<0.5 CPU-h)"
kind: task
status: in_progress
priority: 2
version: 2
delegate: lane-ao-1229
labels:
  - intake
  - validation
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
hold: null
hold_until: null
created_at: 2026-12-29T02:22:12.065Z
updated_at: 2026-12-29T02:22:16.243Z
started_at: 2026-12-29T02:22:16.243Z
---
Validation part of think-r6gt (David R. MacIver's #1487: Lean 4 `SquareFeasible n L` proofs and Witness/v2 files at 27 counts, removing padding from the verified ceilings). Created by lane-ao-1229 under the 29 December 2026 intake (think-sy2r). No register entry yet: the register action waits on the owner (think-r6gt's notes), and this bead holds the Lean build whatever is decided.

## Validation
- Claim: the 54 theorems `SquarePacking.Cases.NNNN.feasible : SquareFeasible n L` and `beats_verified_upper : L < V(ac303ae4af)` at n = 28, 39, 41, 50, 53, 55, 71, 104, 107, 125, 149, 150, 151, 170, 171, 174, 198, 201, 203, 205, 230, 231, 233, 235, 257, 265, 296, in DRMacIver/square-packing-upper-bounds at 4add6d4e60047b15b34e3f9ad703fd23d1597bd2 (28 December 2026, MIT; one commit). Checker: the Lean kernel of leanprover/lean4:v4.37.1 with Mathlib 58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf (18 December 2026, "chore: bump toolchain to v4.37.1", read here by a blobless fetch), `decide +kernel` over exact Z (BoxTree.lean, treeRational) and Z[sqrt 2] (Sqrt2.lean, treeSqrt2). The statement is SquarePacking.SquareFeasible in Geometry.lean (107 lines), not bridged to another library's definition.
- Run: from the packet once retained (stage 2 has not run): stage the Lake project; `lake exe cache get`; `lake build` (warningAsError is on in lakefile.toml); `lake env lean SquarePacking/Verify.lean`, accepting only `[propext, Classical.choice, Quot.sound]` for all 54; then leanchecker (lean4checker) over the SquarePacking modules, as the T-536 build did; and a probe confirming that each `feasible` side equals the Witness/v2 side (triage found all 27 equal by text) and each `beats_verified_upper` right-hand side equals the case record's verified exact form at the record's commit (all 27 equal at ac303ae4af).
- Cost: under 0.5 CPU-hours, an estimate. The source reports about 1 minute wall on Apple Silicon after the Mathlib cache (14 rational cases under 10 s, 13 Q(sqrt 2) cases about 47 s in parallel); the precedent builds of 27 December (T-536, Lean 4.36.0 with Mathlib) took 90 s wall for one case and 85 s for leanchecker. Source size: 1.8 MB of case files (largest N235.lean 282 KB, N205 163 KB, N107 132 KB, N151 123 KB), 5 library files of 2.9 to 10.8 KB. No native_decide, sorry, axiom, implemented_by, extern, unsafe or opaque appears in any .lean file (grep at the pin).
- Budget status: runnable in minutes by the runbook's rule, held out of the 29 December pass by its brief (no Lean build of a source's project in an intake pass). Needs network to github.com and the Mathlib cache host, and about 8 to 10 GB of disk for the toolchain and the cache; the lane host on 29 December had 29 GB free and 15 GB of memory.
- Possible subset: the 4 exact rational cases (N050, N171, N198, N230) alone, or the 13 Q(sqrt 2) cases alone.
- Depends on: the packet (stage 2 of think-r6gt); the owner's answer on the register action only for where the receipt is registered, not for the build itself.
- Done when: the build log, the axiom printout and the leanchecker receipt are committed in the packet's receipts/ on a branch this bead names, and registered as a replayed-here entry on whatever entry think-r6gt registers, or the owner dispositions them.
- Machine note: one lake build at a time; it can share the machine with a records-tier gate, not with a full packing-validate.

blocked_on: none
