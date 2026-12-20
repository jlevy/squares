# Stage 4 Review Packet: Joost de Winter’s $s(k^2 - 7) = k$ ($19 \le k \le 33$) and 25 Lower Bounds (#1330)

First-party review receipts and replay/mutant harness programs for
[jlevy/squares#1330](https://github.com/jlevy/squares/issues/1330)
(Joost de Winter, `@JoostdeWinter`), pinning
[`JoostdeWinter/square-packing`](https://github.com/JoostdeWinter/square-packing/tree/8a1b4c47b2d8bd736dc5dadb55a1b1f123b43673/lower_bounds_dec19)
at commit `8a1b4c47b2d8bd736dc5dadb55a1b1f123b43673` (MIT licence; `checkers/replay.cpp` Apache-2.0).
Zero third-party files are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md](../../../../docs/project/reviews/review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md)
- **Register entries:** `T-441` (25 raised lower bounds across `n = 30..833`, 8 standing below 325, `V3/C3`, `S3`) and `T-442` (`s(k² − 7) = k` for `19 ≤ k ≤ 33`, `V3/C3`, `S5`)
- **First-party programs (`programs/`):** `replay_all40_1330.py` (offline 40/40 partition replay driver and accounting check) and `mutants_1330.py` (5/5 UBSan negative mutant controls).
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `replay_40_1330_receipt.json`, `frontier_comparison_1330.json`, `mutants_1330_receipt.json`, `joost_replay40_all.log`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
