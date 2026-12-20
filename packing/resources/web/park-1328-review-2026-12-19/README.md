# Review Packet: David Park and Joost de Winter’s `s(30) < 6` Necessary Boundary Condition (`#1328`, `T-453`)

**Date:** 2026-12-19 UTC. **Review document:**
[`docs/project/reviews/review-2026-12-19-park-1328-s30-13-centers.md`](../../../../docs/project/reviews/review-2026-12-19-park-1328-s30-13-centers.md).
**Registered result:** `T-453` (`case-exclusion`, `V3/C3`, `S2`, `n = 30`).

## Custody and Licence Boundary (OR-18)

- **Issue:** [jlevy/squares#1328](https://github.com/jlevy/squares/issues/1328), filed
  2026-12-18T23:35:09Z by `davidpark7500-code` (David Park), crediting Joost de Winter
  for independently checking the exclusions and supplying the reconstructed archive; both
  efforts disclose ChatGPT/Codex assistance.
- **Pinned source:**
  [davidpark7500-code/frontier-square-packing@2dea559cbaa7](https://github.com/davidpark7500-code/frontier-square-packing/blob/2dea559cbaa76d16ba3336eeaac6ba12b91429b7/s30/13-centers/Boundary-check.zip),
  commit `2dea559cbaa76d16ba3336eeaac6ba12b91429b7`, root tree
  `778507ffbeb491960460a81db68d2843e881e2e2`.
- **Archive:** `s30/13-centers/Boundary-check.zip`, 414,868 bytes, Git blob
  `e960a9c2565e0483ce333bb16d86a3246a7f2bfc`, SHA-256
  `e0fa272d83d1dd25c5c4410e825ca2b09dad152afe97a9f8fbc91f5e0c5f0b67`; internal
  `SHA256SUMS` matches 10/10 files.
- **Licence:** repository root `LICENSE` is MIT (SHA-256
  `c66076021da9de5a77c8281521394b3c9f2ccbee644da7c711b012ff2dc6a842`, `Copyright (c) 2026
  David Park`; see Finding F2 on internal private-review headers and co-author
  attribution). Under OR-18, zero third-party source or archive bytes are retained in Git.

## Retained First-Party Receipts

| File | Contents |
| --- | --- |
| `out/SUMMARY.json` | Full Stage 4 verdict (`V3/C3`), 26,680/26,680 local replay counts, timing (`1,549.21 s` combined CPU), clean-room totals, UBSan results, 8/8 mutants, findings F1–F3 |
| `out/custody.json` | Pinned commit, tree, blob, archive, and member SHA-256 digests |
| `out/cleanroom-audit.json` | Independent 50-digit `Decimal` audit of all 5,137,712 `ff` entries (4,911,385 tight Decimal checks, 0 inward violations) and 100,000 continuous Minkowski contacts (0 failures) |
| `out/cleanroom-spotcheck.json` | Pure-Python orbit check (2,025/2,025 disk-exclusion orbits, 0 disagreements) and angular branch-and-bound closure of 15 Exclusion A masks (Pattern P left open) |
| `out/mutants-only.json` | 8/8 negative and mutant controls (`M1`–`M5d`) |
| `out/replay-non-k4.json` | Unmodified `boxes.cpp` replay of all 831 non-`K=4` cases (831/831 exact node-for-node match, `4,741,433` nodes, `428.14 s` wall on 3 cores) |
| `programs/issue-1328.json` | Archived issue #1328 JSON metadata |
| `programs/issue-1328-comments.json` | Archived issue #1328 comments (empty at read time) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
