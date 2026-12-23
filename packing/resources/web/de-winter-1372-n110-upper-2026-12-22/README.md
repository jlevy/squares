# Joost de Winter’s 110-Square Bent-Band Packing (Issue #1372)

Exact rational `Witness/v2` center-basis certificate for $n = 110$ from
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/c2621e8b51b328610b5322ca800105b0b1b5cdc6/n110)
at commit `c2621e8b51b328610b5322ca800105b0b1b5cdc6` (22 December 2026, MIT licence),
reported in [jlevy/squares#1372](https://github.com/jlevy/squares/issues/1372) and
independently verified in the blind Stage 4
[review](../../../../docs/project/reviews/review-2026-12-23-upper-bounds-1359-to-1372.md)
([review packet](../upper-bounds-1359-1372-review-2026-12-23/README.md)).

Under [OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
no third-party source file is copied into Git: the
[acquisition record](acquisition/sources.json) pins all 12 upstream files in `LICENSE`
and `n110/` by SHA-256 (`retained_file_count: 0`, `retained_total_bytes: 0`), and this
packet retains only the first-party derived `Witness/v2` fact (`facts/n-110.yaml.gz`),
the maintained three-job [exact certification receipt](receipts/exact-certification.json.xz),
and the [sharp controls receipt](receipts/sharp-controls.json).

The certificate proves
$s(110) \le 34358019148444756419912109/3125000000000000000000000 = 10.99456612750232205437187488$
(12-place ceiling `10.994566127503`), $2.217269 \times 10^{-3}$ below standing house
`T-174` (`within_margin: false`, new bent-band arrangement of 46 tilted squares along
two walls and 64 upright squares). Issue #1372 states that Claude Opus 5.6 did the work
under Joost de Winter’s direction, seeded by removing two layers from the public
156-square packing found by Doğa Özden and improved by Mishapolk, and makes no priority
or optimality claim. No source program ran here.

## Compressed Files

| Stored file | Origin | Git blob of decompressed source | SHA-256 of decompressed source |
| --- | --- | --- | --- |
| `facts/n-110.yaml.gz` | receipt | `6eae78a0eafb49c238834f08ace3c69ce9bb6ca6` | `e7ee6c673a86a45b16019dbcf1dc5baf8944bf218981a2c7057c1ff5fe5c39c2` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
