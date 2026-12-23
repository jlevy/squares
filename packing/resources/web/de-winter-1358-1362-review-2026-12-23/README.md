# Stage 4 Review Packet: Public Kaggle Upper Bounds at 46 Counts in Issues #1358 and #1362

First-party Stage 4 exact verification receipts for pointer issues
[jlevy/squares#1358](https://github.com/jlevy/squares/issues/1358)
(`Squares-1358.zip`, 255,299 bytes, SHA-256
`63dad161bfaf4b9c09c38951c1af7056aa863c1bd3446346f1560cd187370218`, 3 counts:
`934, 982, 993`, `23/23` `SHA256SUMS` verified) and
[jlevy/squares#1362](https://github.com/jlevy/squares/issues/1362)
(`Squares-43.1.zip`, 3,072,812 bytes, SHA-256
`b015227c6d9c19e180219beadac7bd3466141762b951e0018bdda63e514be92d`, 43 counts in
`327..987`, `155/155` `SHA256SUMS` verified), filed by Joost de Winter from the public
`goodpjw2008` Union Register (CC BY 4.0).
Zero third-party source or witness bytes are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-23-de-winter-1358-1362-kaggle-46-upper-bounds.md](../../../../docs/project/reviews/review-2026-12-23-de-winter-1358-1362-kaggle-46-upper-bounds.md)
- **Outcome:** All `46/46` packings (`13,100,020` unordered pairs total) pass both Route 1 (`sqpack.witness.exact_verify`, GMP) and Route 2 (`r1318_exact.py`, stdlib `Fraction` on both `Witness/v2` and integer JSON encodings) with exact rational agreement, `0` Method A/B disagreements, `0` neighbour monotonicity inversions across `325..1024`, `13/13` self-tests, and `30/30` controls (`K0, K1, K2, K4, K5` across 6 representative counts). All 46 strictly beat the standing `corpus/n-325-1024/witnesses/v1` witnesses (`42` net-new tightest after cross-checking `#1269`–`#1332` and `#1359`–`#1372`; `4` counts `762, 801, 861, 912` superseded by `#1367`/`#1369`). Queued for beyond-324 corpus batch adoption under `think-31o1`.
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `replay_receipts.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
