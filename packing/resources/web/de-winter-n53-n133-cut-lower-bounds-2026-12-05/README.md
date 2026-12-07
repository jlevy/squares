# Joost de Winter’s Eight Cut-and-Insert Lower Bounds (n = 53–133, 5 December 2026)

This packet pins, from one commit of Joost de Winter’s watched repository
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/8f472738aecd880d0e93445145a970d343331477),
the eight strict rational lower bounds on $s(n)$ at $n \in \{53, 55, 56, 57, 58, 93, 132,
133\}$ submitted in [jlevy/squares#1134](https://github.com/jlevy/squares/issues/1134)
(bead `think-qat9`, registered as **`T-362`** at `V3/C3`, `S4`).

Each bound applies a symmetric cut-and-insert empty-strip reduction to a $D_4$-symmetric
nonnegative rectangle-density certificate of total mass strictly below $n$, leaving open
zero-density strips and checking every folded unit square that crosses a strip with an
exact integer octagon-Gram branch-and-bound kernel (`gram.cpp`, `kernel.py`). None of the
eight certificates depends on Hosono’s unverified closed-form measure (`T-180`).

## Source and Pin

| Field | Value |
| --- | --- |
| Repository | <https://github.com/JoostdeWinter/square-packing> |
| Pin | `8f472738aecd880d0e93445145a970d343331477` (committed `2026-12-05T10:00:23Z`) |
| Issue | [jlevy/squares#1134](https://github.com/jlevy/squares/issues/1134) |
| Scope | `LICENSE`, `attachments/README.md`, `attachments/SHA256SUMS`, and three attachment ZIPs |
| Licence | MIT License, copyright 2026 Joost de Winter ([`source/LICENSE`](source/LICENSE)) |

Under
[`OR-18`](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob),
the three attachment ZIP archives (`1,103,910` bytes total) are pinned by size and
SHA-256 in [`acquisition/sources.json`](acquisition/sources.json) and
[`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) and are kept
external rather than committed to Git:

| Archive | Bytes | SHA-256 | Counts covered |
| --- | ---: | --- | --- |
| `attachments/n58-registration.zip` | 99,968 | `8dcb5658097047322945db59e24ec24c90f6f886b8096f1749fef7bd74cbaae1` | 58 |
| `attachments/cut-lower-bounds.zip` | 370,847 | `6f65cee4c7f7835b06074eae91a326193ff6641b8dc285e03f10a251aa62595a` | 53, 55, 56 |
| `attachments/SquareMath-57-93-132-133-standalone.zip` | 633,095 | `543b3335f09885a29c144a6b765df09bd6523203d0f23cc10578b808b66ce0de` | 57, 93, 132, 133 |

Retained under `source/`: the root MIT `LICENSE`, `attachments/README.md`, and
`attachments/SHA256SUMS` (`3,766` bytes total). None of the three ZIPs carries an inner
licence file.

## Claimed and Verified Bounds

All eight strict rational bounds improve on both the verified and reported lower lanes of
their case records (at `n = 132` and `n = 133`, lifting both past Karakuş’s verified strip
bound and unverified `T-180` with zero `T-180` dependency):

| `n` | Strict bound | Decimal | Prior verified house | Gain | Cut stages | Replay CPU (s) |
| ---: | --- | ---: | --- | ---: | ---: | ---: |
| 53 | `s(53) > 76379974997/10000000000` | 7.6379974997 | `3051/400` (`7.6275`, `T-091`) | +0.0104974997 | 2 | 577.9 |
| 55 | `s(55) > 7746685803/1000000000` | 7.746685803 | `966/125` (`7.728`, `T-082`) | +0.018685803 | 1 | 796.4 |
| 56 | `s(56) > 78210490767/10000000000` | 7.8210490767 | `3121/400` (`7.8025`, `T-090`) | +0.0185490767 | 1 | 1,198.8 |
| 57 | `s(57) > 78873343113/10000000000` | 7.8873343113 | `3149/400` (`7.8725`, `T-090`) | +0.0148343113 | 2 | 918.4 |
| 58 | `s(58) > 7951759/1000000` | 7.951759 | `1587/200` (`7.935`, `T-091`) | +0.016759 | 1 | 1,382.1 |
| 93 | `s(93) > 49468504101/5000000000` | 9.8937008202 | `247/25` (`9.88`, `T-090`) | +0.0137008202 | 1 | 287.0 |
| 132 | `s(132) > 116518905809/10000000000` | 11.6518905809 | `11.5113577727` (Karakuş; `11.6` reported `T-180`) | +0.1405328082 | 1 | 472.4 |
| 133 | `s(133) > 116841231317/10000000000` | 11.6841231317 | `11.5566721937` (Karakuş; `11.6380876641` reported `T-180`) | +0.1274591235 | 1 | 501.1 |

## Complete Replay Here and Stage 4 Review

- **Complete replay (`receipts/replay-summary.json`).** On 7 December 2026 (`00:52:43Z` to
  `02:41:08Z`), lane `replay-1134-1207` unpacked the three SHA-256-verified ZIP archives
  from commit `8f472738` and ran the producer’s unmodified verification suites across all
  eight counts on Apple M1 Pro (Apple clang 21.0.0 `-O3 -std=c++17`, CPython 3.14.7, 4
  workers): **8/8 counts PASS** in **6,134.151 CPU-s (1.7039 CPU-h)** (`6,440.8 s` wall).
  All **4/4 `n = 58` negative controls** at infeasible sides `7.953` and `7.96` (both
  screen-and-search and exact-verifier modes) were **refused** (`219.1 CPU-s`). Because
  the complete replay executes the producer’s audited kernel (`gram.cpp` and `kernel.py`,
  byte-identical across all three ZIPs), full confirmation is *reproduced with the
  producer’s code*.
- **Blind Stage 4 review.** The separately prompted mathematical and clean-room review
  [`review-2026-12-06-de-winter-1134-eight-lower.md`](../../../../docs/project/reviews/review-2026-12-06-de-winter-1134-eight-lower.md)
  (programs and receipts in
  [`de-winter-1134-review-2026-12-06/`](../de-winter-1134-review-2026-12-06/README.md))
  re-derived the cut-and-insert reduction and two-stage composition from first principles,
  audited every line and bit-width margin of `gram.cpp` and `kernel.py`, recomputed all
  exact-rational premises across all eight counts (8/8 PASS, 0 `T-180` dependencies), ran
  an independent clean-room 4-corner affine Brunn–Minkowski decider (`clean_decider.cpp`)
  across a 40-interval stratified sample spanning all eight counts and both stages of
  `n = 53` and `n = 57` (40/40 PASS, 40/40 exact `Fraction` midpoint cross-checks), and
  confirmed 6/6 negative controls refused. No finding is blocking or major (minor F1 on
  issue wording omitting `n = 53`’s two-stage cut; minor F2 on pre-multiply and in-loop
  overflow guards in `gram.cpp`; notes F3–F7).

## Credit and AI Assistance

The record credits **de Winter after Hosono, Tokoharu, Levy** (bibliography key
`[de Winter cut lower bounds 2026-12-05]`): counts 53, 55, and 56 build directly on
Hiroaki Hosono’s October 2026 `V3/C3` mixed rectangle measures (`T-091`, `T-082`,
`T-090`), and the method extends the rectangle-density lineage after Tokoharu and this
project’s lower-bound infrastructure. Issue #1134 discloses that GPT-6.2 Astra and OpenAI
Codex assisted with search, certificates, and the checker, and Claude (Anthropic) assisted
with the second-machine replay, under Joost de Winter’s direction.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
