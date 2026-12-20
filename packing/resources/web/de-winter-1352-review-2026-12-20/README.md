# Stage 4 Review Packet: Joost de Winter’s Eight-Deletion Shrinkage Family $k - s(k^2 - 8) < 0.95/k$ ($k \ge 10$) and Five Raised Lower Bounds (#1352)

First-party review receipts for
[jlevy/squares#1352](https://github.com/jlevy/squares/issues/1352)
(Joost de Winter), pinning `eight_deletions_dec20/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f3e1105391d6889626bdf975f6d111bbdcd1a269/eight_deletions_dec20)
at commit `f3e1105391d6889626bdf975f6d111bbdcd1a269` (Git tree
`498d1d1dcac6bb8ab25b738f248a2d81a6c823b4`, 91 subtree files plus root MIT `LICENSE`,
`89/89` `SHA256SUMS` digests verified), together with its pinned `#1331` / `T-443` base
reference (`pj-mathematician/square-packing-proofs@e544dcb0c1961ddb24a6e4e19b081b34cacaec2d`,
`4/4` byte-identical to retained `T-443` custody digests).
Zero third-party source or witness bytes are retained in Git under OR-18.

- **Stage 4 review:** [review-2026-12-20-de-winter-1352-k2-minus-8-family.md](../../../../docs/project/reviews/review-2026-12-20-de-winter-1352-k2-minus-8-family.md)
- **Register entry:** `T-458` (`kind: lower-bound`, `V3/C2`, `S4`, crediting Joost de Winter after Poojan Vachharajani, MIT licence): establishes the uniform eight-deletion shrinkage family $k - s(k^2 - 8) < 0.95/k$ for every integer $k \ge 10$ (forcing empty area $> 6.1$ for all $k \ge 10$, $> 49/8$ for $k \ge 29$, and $> 25/4$ for $k \ge 31$), the uniform contraction range $s(k^2 - d) > k - (d - \sigma)/(2(k - 14))$ for all $k \ge 32$ and $8 \le d \le 7 + \lfloor(k - 14)/6\rfloor$ (specializing to $s(k^2 - 8) > k - 0.875/k$ and $s(k^2 - 9) > k - 1.75/k$), and five raised strict beyond-horizon lower bounds at `833, 891, 892, 952, 953` (`2896767/100000`, `598771/20000`, `749247/25000`, `773561/25000`, `3097177/100000`). Full local UBSan replay of the side-23 `FAMILY66P` reference cover (`298.15 s` wall / `11.10 CPU-min`, `0` UBSan findings, 100% SHA-256 parity with `T-443`), fast contraction and literal replay (`3.22 s`), clean-room exact `Fraction` audits (0 upper-bound contradictions, independence from `#1351` confirmed across `10 <= k <= 29`), line-by-line first-principles mathematical audit of Sections 2–8 (`proof-audited`, one non-blocking prose slip F1), and `8/8` negative-mutant rejections.
- **Receipts (`out/`):** `SUMMARY.json`, `custody.json`, `cleanroom_audit.json`, `replay_receipts.json`, `mutants_receipt.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
