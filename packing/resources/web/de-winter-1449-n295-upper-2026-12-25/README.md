# Joost de Winter’s 295-Square $\mathbb{Q}(\sqrt{2})$ Packing (Issue #1449)

Exact $\mathbb{Q}(\sqrt{2})$ `Witness/v2` center-basis certificate for $n = 295$ from
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/4d6eee8452be668e85e58aa1da9be3ebe4be094e/n295_dec25)
at commit `4d6eee8452be668e85e58aa1da9be3ebe4be094e` (25 December 2026, MIT licence),
reported in [jlevy/squares#1449](https://github.com/jlevy/squares/issues/1449) and
independently verified in the blind Stage 4
[review](../../../../docs/project/reviews/review-2026-12-27-de-winter-1449-n295-exact-sqrt2.md)
([review packet](../de-winter-1449-n295-review-2026-12-27/README.md)).

Under [OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
no third-party source file is copied into Git: the
[acquisition record](acquisition/sources.json) pins all 10 upstream files in `LICENSE`
and `n295_dec25/` by SHA-256 (`retained_file_count: 0`, `retained_total_bytes: 0`), and
this packet retains only the first-party derived `Witness/v2` algebraic fact
(`facts/alg-n-295.yaml.gz`), the maintained three-job
[exact algebraic certification receipt](receipts/algebraic-route1-n295.json.xz), and
the [comparison record](acquisition/algebraic-claims.json).

The certificate proves $s(295) \le (17 + 13\sqrt{2})/2$ (minimal polynomial
$4s^2 - 68s - 49 = 0$, decimal `17.6923881554251178…`, 12-place ceiling
`17.692388155426`), $5.654774 \times 10^{-3}$ below standing house `T-370`. Issue #1449
discloses Claude Opus 5.6 assistance under Joost de Winter’s direction and makes no
priority or optimality claim. No source program ran here.

## Compressed Files

| Stored file | Origin | Git blob of decompressed source | SHA-256 of decompressed source |
| --- | --- | --- | --- |
| `facts/alg-n-295.yaml.gz` | receipt | `a732ef0f7c30925d74b81a7adbde1f008d44ff44` | `053d3fb7f6fabff3ad5e844c2c40b68e2dfb1ad79b1a3663dfd1f55daf8f4e29` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
