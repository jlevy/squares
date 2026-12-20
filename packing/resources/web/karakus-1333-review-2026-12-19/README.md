# Stage 4 Review Packet: Hakan Karakuş’s $s(k^2 - 7) = k$ ($11 \le k \le 14$) and Lower Bounds (#1333)

First-party review receipts and clean-room accounting/graph verification program for
[jlevy/squares#1333](https://github.com/jlevy/squares/issues/1333)
(Hakan Karakuş, `@Hakkush-07`), pinning
[`Hakkush-07/square-packing`](https://github.com/Hakkush-07/square-packing/tree/27aca0cc4a750ae5af757594885c0ef335f905af)
at commit `27aca0cc4a750ae5af757594885c0ef335f905af` (Apache-2.0 with MIT notice for code adapted from Joost de Winter).
Zero third-party files are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md](../../../../docs/project/reviews/review-2026-12-19-karakus-1333-k2-minus-7-11-to-14.md)
- **Register entries:** `T-437` (`s(k² − 7) = k` for `11 ≤ k ≤ 14`, `V3/C3`, `S5`) and `T-438` (`n = 42, 57, 74, 93`, `V3/C3`, `S3`)
- **First-party program (`programs/`):** `cleanroom_1333.py` (clean-room budget recomputation for all 8 boards, disk coverages, and complete 96-vertex / 108-edge triangle-free compensation graph and 36-group residual verification for `n = 114`).
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `cleanroom_1333.json`, and sanitized replay logs `verify_{42,57,74,93,137,189}.log`, `verify_{114,162}_clang.log`, `verify_114_local_clang.log`, `137_direct_ubsan.log`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
