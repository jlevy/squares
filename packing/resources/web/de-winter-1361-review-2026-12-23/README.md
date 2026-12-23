# Stage 4 Review Packet: Exact Algebraic Geometry Replay for T-121, T-122 and T-123 ($n = 106, 152, 177$) and Quadratic-Form Audit (#1361)

First-party review receipts for
[jlevy/squares#1361](https://github.com/jlevy/squares/issues/1361)
(pointer and replay package `SquareMath-419-Replay.zip`, 2,870,240 bytes, SHA-256
`f19e300238b33ed26c33ec48239b155fb9612125fd11b77ad0cbc82ee7cbfe65`, `82/82` `SHA256SUMS`
entries verified, pinning Evan Daniel’s MIT-licensed `evand/square-packing` blobs at
`f58a01774a73` and `6bbae379d23b` with `47/47` Git blob parity).
All packing and exact algebraic form credits remain with Francisco Couzo and Evan Daniel
([#419](https://github.com/jlevy/squares/issues/419)); Joost de Winter is credited for
the replay pointer and third-route check.
Zero third-party source or witness bytes are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-23-de-winter-1361-t121-t123-exact-replay.md](../../../../docs/project/reviews/review-2026-12-23-de-winter-1361-t121-t123-exact-replay.md)
- **Register promotions:** `T-121` ($n = 106$, degree 32), `T-122` ($n = 152$, degree 40), and `T-123` ($n = 177$, degree 32) promoted from `V0/C0` to **`V3/C3`** (`S2`), confirmed across three independent exact algebraic routes (`verify_exact.py`, `devtools.check_algebraic_witness_independent`, and audited `fast.py`) plus SymPy irreducibility/isolation, `T-098` pose-lineage checks ($\le 2.05 \times 10^{-14}$), 15 archive controls, and 37 independent reviewer mutant executions (`M1`–`M6`). Secondary audit of 41 quadratic forms from `#419` confirms `41/41` valid (`27` tighter than standing rational ceilings on `main`, tracked under `think-ot5c` / `#811`).
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `replay_receipts.json`, `mutants_receipt.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
