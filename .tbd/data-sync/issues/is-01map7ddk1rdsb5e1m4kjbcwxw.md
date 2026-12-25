---
type: is
id: is-01map7ddk1rdsb5e1m4kjbcwxw
title: "Validation: replay the five-ninths waste bound W(L) >= c_delta L^(5/9) in Lean 4.35.0 (#1143), about 5 minutes recorded; held, no cap"
kind: task
status: open
priority: 2
version: 1
labels:
  - validation
  - intake
dependencies: []
parent_id: is-01manxmttnaxjg8ep9zygxpgd5
created_at: 2026-12-25T09:09:50.817Z
updated_at: 2026-12-25T09:09:50.817Z
---
Replay of the five-ninths waste lower bound that jlevy/squares#1143 tracks (Huilong Bian, ArabesE, Lean 4.35.0), held: the 2026-12-25 pass sets no compute cap, and the record prices the local build at minutes on a host with Lean 4.35.0, which this session's host does not have.

## Validation
- Claim: W(L) >= c_delta L^(5/9) for every fixed 0 < delta <= 1/2 and every L >= L_delta with delta <= {L} <= 1 - delta (SquarePacking.unrestricted_five_ninths, SquarePacking.least_waste_lower_bound, SquarePacking.half_integer_divergence), at ArabesE/unit-square-packing-palomar 67a53665dd04ffe0e9756e151dd235ce71fefb92 (Palomar-registered commit b92c5a59, PALOMAR-2026-11-29-000043 v1), retained whole in packing/resources/web/arabese-five-ninths-lean-2026-11-29/. Recorded in packing/frontier/asymptotic-waste-bounds.yaml at V3/C1, S3, and not in results.yaml, since it settles no count n <= 324 (think-kqi1). Checker: the Lean 4.35.0 kernel (compiler eb6cafb7) with Mathlib 56a00585.
- Run: in source/ of the packet, or a fresh checkout at the pin, install Lean 4.35.0 with elan, fetch Mathlib's cache at 56a00585, run `lake build`, then `#print axioms` on the three public theorems (source/scripts/axioms.sh), and compare the report with source/evidence/axioms.log ([propext, Classical.choice, Quot.sound] only). Optionally, Comparator against Challenge.lean as step 3 of source/VERIFICATION.md describes.
- Cost: about 2 to 5 minutes for the build and the axiom check, by the stage 4 review (docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md, Replay Feasibility: 71 Lean files, 7,504 lines, 1 to 6 s a file in evidence/clean-build.log); #1143's entry in packing/campaign/result-requests.yaml and the row's note say about 5 minutes. Fetching the toolchain and the Mathlib cache is not priced.
- Budget status: held in the 2026-12-25 pass, which sets no compute cap and whose record lanes run nothing. Priced at minutes, it is runnable without a cap by result-import.md (The Compute Cap and the Validation Backlog) on a host with Lean 4.35.0 and network for the cache; this session's host has no lean, lake or elan.
- Possible subset under the cap: none needed; the whole replay is minutes.
- Depends on: a Lean-equipped host with network for elan and the Mathlib cache.
- Done when: a replay receipt (the build log and the axiom report of the three theorems, matching evidence/axioms.log) is retained in the packet and cited by the row in asymptotic-waste-bounds.yaml, the row is raised from C1 to C3, and #1143's entry is updated for its follow-up.
- Machine note: small and short; it can share a machine with a gate, apart from the Mathlib download.
