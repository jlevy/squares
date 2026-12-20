# Stage 4 Review Packet: Joost de Winter’s Strict Lower Bounds for 94 Counts Between 325 and 733 and $s(n)^2 > n + 49/8$ up to $k = 20$ (#1344)

First-party review receipts and clean-room audit/mutant harness programs for
[jlevy/squares#1344](https://github.com/jlevy/squares/issues/1344)
(Joost de Winter, `@JoostdeWinter`), pinning
[`JoostdeWinter/square-packing`](https://github.com/JoostdeWinter/square-packing/tree/370c42de4507152cd9ab2bd7be0e33b1059e0042/lower_bounds_dec19_area)
at commit `370c42de4507152cd9ab2bd7be0e33b1059e0042` (subtree Git tree
`a10a4b523eee882250e69be49a15728ab2fdc0f1`, 548 subtree files plus root `LICENSE`,
7,627,272 bytes, 547/547 `SHA256SUMS` verified, MIT licence).
Zero third-party files are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-19-de-winter-1344-n325-733-lower-bounds.md](../../../../docs/project/reviews/review-2026-12-19-de-winter-1344-n325-733-lower-bounds.md)
- **Register entry:** `T-454` (94 raised strict lower bounds across `n = 325..733`, 6 strictness upgrades of `#1330` at `352, 353, 391, 392, 432, 433`, and the unused-area corollary `s(n)^2 > n + 49/8` through `k = 20`, `V3/C3`, `S4`)
- **First-party programs (`programs/`):** `cleanroom_1344_audit.py` (exact `Fraction` audit of all 89 area densities, 89 prepaid allowances, 7 line budgets, 100 `Public-comparison.csv` rows, and 276 `intervals.csv` rows against `main`), `mutants_1344.py` (8/8 UBSan negative mutant controls), and archived issue metadata (`issue_1344.json`, `issue_1344_comments.json`).
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `cleanroom_audit_receipt.json`, `mutants_1344_receipt.json`, `replay_comparison_receipt.json`, `replay_full.log`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
