# Exact Value $s(521) = 23$ (Issue #1405): Stage 4 Replay Addendum

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1405](https://github.com/jlevy/squares/issues/1405) (Tessera, after asa.jp, Vachharajani `T-443`, Karakuş, and chelokot; AI assistance disclosed in supplement `regional/REPORT.md`: OpenAI ChatGPT Dot and subagents; MIT licence on new code/certificates/receipts, CC BY 4.0 on new text, upstream asa.jp MIT licence retained). **Prior review:** [`docs/project/reviews/review-2026-12-24-tessera-1405-s521-exact.md`](review-2026-12-24-tessera-1405-s521-exact.md). **Beads:** `think-quz9`, `think-85jv`, `think-dx1y`, `think-752p`.

**Verdict: accepted (`V3/C2`, `S5`).** Both GitHub attachment archives that were unreachable during the 2026-12-24 review (`Tessera_s521_exact_certificate.zip` and `Tessera_s521_verification_supplement.zip`) were fetched locally on macOS, passed 100% SHA-256 verification, and the full 12-column exact integer C replay of unmodified audited `verify_exact.c` on `side23-cover.txt` reproduced every upstream count bit-for-bit with zero open boxes and all six negative controls working as expected.

## Attachment Retrieval & Custody

- `Tessera_s521_exact_certificate.zip` (SHA-256 `d9797bfc24da89c9d21a5bc0925799c1518a99069d3eb10e00bc2ef4468709ac`, 25/25 `SHA256SUMS` OK):
  - `Tessera_s521/verify_exact.c`: SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc` — byte-identical to `asa20261224/squares-k2-minus-8@c3938276` `exact/verify_exact.c` audited in the 2026-12-24 review.
  - `Tessera_s521/upstream/PROOF.md`: SHA-256 `c0e3e8a9b899156304c89a30f67b346a5ebc033f0ba761d0763f32ab08ffc6c1` — exact match to pinned upstream `PROOF.md`.
  - `Tessera_s521/side23-cover.txt`: SHA-256 `7a2683e38540df7c468ca7922ec7ecceb2befd6b904173a56857e16438ceff2b` — `FINITE 23 12 4294967296`, diagonally symmetric $138 \times 138$ quarter cells and $11 \times 138$ rail rows, exact total mass `40277894071985 / 77309411328 = 520.996000100147057... < 521` (`K^2 - mass = 4950276164216 / 618475290624 = 8.003999899852917...`, so $c = 8$).
- `Tessera_s521_verification_supplement.zip` (SHA-256 `a0acebd647007a670d4f64d47251219c0789405cf7eba77a031d60d54fcbcbdd`, all sub-manifests OK): carries unmodified `verify_finite_b.c` (floating-point double check, non-load-bearing), a second distinct pointwise cover `side23-second-cover.txt` (`f37dc5e4...`), and a regional compensated-deficit analysis (closing the AI-disclosure question Q5 of the 2026-12-24 review).

## Complete Local Replay & Clean-Room Checks

1. **Clean-room exact upright check (Python):** Scanned all 81,796 one-sided limits on the $1/12$ lattice: 0 violations, minimum $\mu(Q) - 1 = 18554226 / 618475290624 \approx 3.000 \times 10^{-5}$ at corner `(0, 0)`.
2. **Full 12-column exact C replay (`columns 0..11`):** Compiled unmodified `verify_exact.c` on macOS arm64 with Apple `/usr/bin/clang -O3 -std=gnu11 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error` and executed every column `0..11` (`NJ = (23 + 1)/2 = 12`; verified in `verify_exact.c` that the outer column loop carries zero mutable inter-column state). Total wall time: `312.0 s` across 4 parallel column processes (retained in [`packing/resources/web/tessera-1405-review-2026-12-24/replay-2026-12-27/verify-exact-columns-0-11.log`](../../../packing/resources/web/tessera-1405-review-2026-12-24/replay-2026-12-27/verify-exact-columns-0-11.log)):
   - Total bounds evaluated: **`457,914,638`** (exact match to archived receipt)
   - Accepted boxes: **`197,590,909`** (exact match)
   - Special boxes: **`245,714`** (exact match)
   - Open boxes: **`0`** on every column `0..11`
   - Minimum accepted bound: **`12,071`** ticks of $1/(144 \cdot 2^{44})$ (exact match)
   - Zero sanitizer traps on arm64 Apple Clang (independent architecture and compiler from upstream x86-64 GCC).
3. **Planted negative controls (`negative-controls.log`):**
   - `asymmetric`: `rc=1`, `REJECTED: diagonal symmetry`
   - `negative`: `rc=1`, `REJECTED: entry missing, negative or too large`
   - `too-large-gt-2p35`: `rc=1`, `REJECTED: entry missing, negative or too large`
   - `zero-corner-col0`: `rc=1`, `open boxes` on column 0 (`bound -66049634459832`)
   - `mass-ge-529`: `rc=1`, `REJECTED: total mass is not below K^2`
   - `mass-over-521-c7`: yields $c = 7$ (`K^2 - mass = 7.948444...`), refusing any $s(521) = 23$ claim.

## Epistemic Rung

`V3/C2`, `S5` — matching the exact rung and trust boundary of `#1416` (`s(476) = 22`) and `T-464`, because `verify_exact.c` rests on the 2026-12-24 hand audit (with its documented M2 second-order remainder differential blind spot and single-family Claude audit) and no replayed Lean formalization of `s(521) = 23` has run here yet (`#1444` retains a Lean formalization awaiting replay).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
