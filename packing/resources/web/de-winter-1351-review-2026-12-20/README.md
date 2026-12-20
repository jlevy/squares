# Stage 4 Review Packet: Joost de Winter’s Nine Strict Lower Bounds for Counts 112–188 and 316 (#1351)

First-party review receipts for
[jlevy/squares#1351](https://github.com/jlevy/squares/issues/1351)
(Joost de Winter), pinning `eight_deletions_dec20/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f3e1105391d6889626bdf975f6d111bbdcd1a269/eight_deletions_dec20)
at commit `f3e1105391d6889626bdf975f6d111bbdcd1a269` (Git tree
`498d1d1dcac6bb8ab25b738f248a2d81a6c823b4`, 91 subtree files plus root MIT `LICENSE`,
6,898,441 bytes total, `89/89` `SHA256SUMS` digests verified).
Zero third-party source or witness bytes are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-20-de-winter-1351-nine-lower-bounds.md](../../../../docs/project/reviews/review-2026-12-20-de-winter-1351-nine-lower-bounds.md)
- **Register entry:** `T-457` (`kind: lower-bound`, `V3/C3`, `S3`, crediting Joost de Winter, MIT licence): raises nine open frontier lower bounds simultaneously (`112, 113, 135, 136, 160, 161, 187, 188` via direct rule-0 area-density certificates crossing $L^2 - n > 25/4$ at $n = 112$ and $L^2 - n > 20/3$ at $n = 188$, plus strict line-measure upgrade $s(316) > 719/40 = 17.975$ with gap $0.025$ to $18$ via weighted incompatible-cell clique cover and Karakuş’s nonintegral-board perturbation). Full local optimized (`102.20 s` wall / `381.26 s` CPU) and strict fatal UBSan (`171.78 s` wall / `648.29 s` CPU, `0` sanitizer findings) replays passed across all 8 area boards and both independent C++17 `n = 316` line verifiers (`line/main.cpp` and `line/other.cpp` + `line/other.z`), alongside clean-room exact `Fraction` audits and `8/8` UBSan negative-mutant rejections.
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `exact_audit.json`, `replay_receipts.json`, `mutants_receipt.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
