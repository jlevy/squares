# Joost de Winter’s Exact Values $s(k^2 - 7) = k$ for $19 \le k \le 33$ and 25 Raised Lower Bounds (#1330): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1330](https://github.com/jlevy/squares/issues/1330) (“Exact values s(k² − 7) = k for
19 ≤ k ≤ 33, and raised lower bounds for 25 more counts”, filed 2026-12-19T09:46:23Z by
Joost de Winter, `@JoostdeWinter`; three comments when read: `@pj-mathematician` at
09:54:47Z noting overlap with [#1331](https://github.com/jlevy/squares/issues/1331),
`@JoostdeWinter` at 09:58:56Z acknowledging #1331 and pinning push time 09:19:45Z /
commit `8a1b4c4`, and `@Hakkush-07` at 13:58:34Z noting complementary $11 \le k \le 14$
in #1333).

| Pinned object | Identity |
| --- | --- |
| Repository | [JoostdeWinter/square-packing@8a1b4c47b2d8](https://github.com/JoostdeWinter/square-packing/tree/8a1b4c47b2d8bd736dc5dadb55a1b1f123b43673/lower_bounds_dec19), commit `8a1b4c47b2d8bd736dc5dadb55a1b1f123b43673`, root tree `54f11d53e154908b447abc5e491387e9303b0d1a`, authored 2026-12-19T09:19:45Z |
| Licence | MIT (`LICENSE` SHA-256 `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`; `checkers/replay.cpp` adapted from Hakan Karakuş under Apache-2.0, licence retained in `checkers/LICENSE-Apache-2.0.txt`) |
| Folder `lower_bounds_dec19/` | Git tree `c774379a319d5af8d1f62cdbaa215ee6c3a3b103`, 37 tracked files (`SHA256SUMS` covers all 36 other files: 36/36 OK; internal manifests of all 3 inner ZIP archives 100% OK) |
| Key file digests | `check40.py` SHA-256 `09456d2a9c4781e86d93c1cdf57f3f75a457884f4e5d0e01bc2ad5d32151d89c`; `Lower-bounds.csv` SHA-256 `6ba8f9ba109c14efa20f08a496c46c7042bd39e4c27813cae7ffa4b355fd9eac`; `accounting.py`, `expected.json`, `checkers/{line,repeat,replay}.cpp`, and the three inner ZIPs (`Turbo-packing-extended.zip`, `SquareMath-Integer-Proofs.zip`, `SquareMath-24h-Handoff.zip`) pinned in the lane custody log |

**Reviewed at:** `main` commit `d20bb6ff6ac50465e5254005d04acd56bcd63550`.

**Reviewer:** Gemini / Antigravity, run as blind Stage 4 review Lane G. The issue and
`README.md` state “GPT-6.3 Astra did the work”, while the commit carries
`Co-Authored-By: Claude Opus 5.5` (repeating the disclosure-mismatch pattern recorded as
F6 in the
[review of #1290](review-2026-12-16-de-winter-1290-k2-minus-6-and-lower-bounds.md); see
F2 below). This reviewer belongs to a distinct model family from both.
No registry or witness file in `squares` was modified; receipts, custody digests, and
harnesses are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: `V3/C3` across all 40 claims (15 exact values $s(k^2 - 7) = k$ for
$19 \le k \le 33$ and 25 raised lower bounds).
No mathematical or soundness defect was found in any verifier or certificate.**

- **Full 40/40 local replay passed with 0 failures.** All 40 strongest certificates were
  compiled from source with Apple Clang 21.0.0 (`-std=c++17 -O3 -UNDEBUG -march=native`)
  and replayed offline across all 306 partitions (`1413.80 s` wall on 6 cores,
  `3168.11 s` / `52.80` CPU-min total).
  Every certificate returned `PASS` with `failures 0`, exact root counts matching
  `expected.json` (40/40), exact maximum depths matching `expected.json` (40/40), and
  exact verified integer budgets (`cost`, `threshold`, `margin > 0`).
- **Complete source audit and accounting cross-check.** `check40.py`, `accounting.py`,
  `checkers/{line,repeat,replay}.cpp`, the archived selector verifier
  (`square-proofs/verify.py`, `src/cover.cpp`), and the archived area verifier
  (`Handoff/base/area.py`,
  `base/src/{cover.cpp,batch.hpp,geometry.hpp,spatial.hpp,translations.hpp}`) were read
  in full. `check40.py --compare` confirmed all 36 grid budgets agree identically with
  the archived routines and both area input streams (`n = 38, 43`) match byte-for-byte.
- **40,000 accumulation tests and 5/5 negative mutants passed under UBSan.** Both
  `tests/check_primary.cpp` and `tests/check_second.cpp` passed 20,000/20,000 synthetic
  128-bit parity checks under `-Wall -Wextra -fsanitize=undefined`. All 5 negative and
  mutant controls (95% scaled weights on `line.cpp`, `repeat.cpp`, and `replay.cpp`;
  102% raised threshold on `line.cpp`; single-entry broken symmetry on `line.cpp`) were
  strictly rejected with non-zero exit codes.
- **Non-blocking portability finding (F1).** Unmodified `check40.py --run all` aborts on
  macOS (`libc++`) with `AssertionError` on `n = 1082` (`23,813,209` vs `23,813,179`
  visits, +30 visits out of 23.8M), even though the C++ verifier itself prints `PASS`
  with `failures 0`. We traced this directly to non-stable `std::sort(..., a.l < b.l)`
  in `line.cpp:519` and `repeat.cpp:521` lacking a tie-breaker on `a.r` (unlike
  `replay.cpp:319`), which changes only greedy tie-breaking order in `Sums::lower()`
  across `libc++` vs `libstdc++` without affecting mathematical soundness.

## Claims by Status

| Claim class | Counts | Status | Result |
| --- | --- | --- | --- |
| **A. Exact values $s(k^2 - 7) = k$ ($19 \le k \le 33$)** | 15 counts (`354, 393, 434, 477, 522, 569, 618, 669, 722, 777, 834, 893, 954, 1017, 1082`) | **`V3/C3`** (replayed locally from audited producer code) | All 15 pass (`line.cpp`), 0 failures, exact roots and depths, strict integer margin $> 0$; independently cross-confirmed by [#1331](review-2026-12-19-vachharajani-1331-k2-minus-7-family.md) (`k2minus7-cells/` for $19 \le k \le 21$, `k2minus7-family/` replayed to `V3/C3` for $22 \le k \le 33$) |
| **B1. Raised lower bounds at $n \le 324$** | 11 counts (`30, 38, 43, 58, 137, 162, 189, 217, 248, 281, 316`) | **`V3/C3`** (replayed locally from audited producer code) | All 11 pass (2 area strict: `38, 43`; 2 selector non-strict: `30, 58`; 6 repeating-grid non-strict: `137, 162, 217, 248, 281, 316`; 1 shortened-grid non-strict: `189`); all 11 are open on `main`, strictly beat `main`’s verified LB, and lie strictly below `main`’s verified UB |
| **B2. Raised lower bounds at $n > 324$** | 14 counts (`352, 353, 391, 392, 432, 433, 476, 521, 568, 617, 668, 721, 776, 833`) | **`V3/C3`** (replayed locally from audited producer code) | All 14 pass (6 repeating-grid and 8 shortened-grid), 0 failures, exact roots and depths |
| **C. Accounting and manifest integrity** | 36 package files and 3 inner ZIPs | verified locally | `check40.py --compare` passes 100%; all 36 grid budgets and both area inputs match archived reference routines byte-for-byte |

## Mathematical and Implementation Audit

All four verifier families invoked by `check40.py --run all` were read line by line:

1. **Line-charge method and dilation (`line.cpp`, `repeat.cpp`, `replay.cpp`).** A
   packing of $n$ open unit squares in $[0, L')^2$ with $L' < L$ dilates by $L/L' > 1$
   into $[0, L]^2$, yielding $n$ pairwise disjoint *closed* unit squares in $[0, L]^2$.
   Therefore any nonnegative measure $\mu$ on $[0, L]^2$ with $\mu([0, L]^2) < nT$ and
   $\mu(Q) \ge T$ for every closed unit square $Q \subseteq [0, L]^2$ proves
   $s(n) \ge L$ (non-strict, which combines with the trivial $k \times k$ grid minus 7
   tiles to give $s(k^2 - 7) = k$ when $L = k$).
2. **Exact integer arithmetic and outward rounding.**
   - Grid costs in `accounting.py:23`, `line.cpp:531`, and `repeat.cpp:533` round every
     cell cost *upward* (`cdiv(w * unit * dx, G)`) before multiplying by reflection
     symmetry, ensuring `cost` is a true upper bound on total line mass.
     Exact reflection symmetry in both axes is enforced by assertion
     (`line.cpp:533–534`, `repeat.cpp:535–536`), justifying folding centres into
     $[1/2, L/2]^2$ and tilt $t = \tan\theta \in [0, 1]$ (`D = 2^24`).
   - Row factorization (`add()`, `prepare()`) decomposes each row into overlapping
     nonnegative constant segments and asserts exact recovery of `unit * base[i][j]` for
     every cell.
   - Chord endpoint lower bounds (`right()`) use `static_assert((-1LL >> 24) == -1)` for
     exact floor division by $2^{24}$, exact integer square root (`sqroot` corrected by
     while-loops), and outward-rounded quadratic curvature loss `loss[0..1]` (`>> 50`
     with `+ (1<<50) - 1`). Reversed chords are retained as signed `Atom`/`Small` terms;
     dropping any nonnegative subset or keeping a subset with all 8 vertices summed via
     `__int128_t` (or overflow-guarded 64-bit `ShortList` that widens to `__int128_t`
     whenever any lane reaches `2^62`) is strictly sound.
   - The `reach()` cache (`entries[4096]`) checks all four key fields
     `(t0, t1, y.q - h, y.z)` on every hit; because `right(p, y, h, i)` and
     `right(p, neg(y), -h, i)` depend on `(y.q, h)` solely through `y.q - h`, caching is
     exact.
3. **Directional selectors (`n = 30, 58`, `square-proofs/src/cover.cpp`).** Extends the
   line-charge verifier with 12-direction piecewise-linear selectors ($D_4$ orbit cost
   $8w$), exact 128-bit rail checks (`Rail::pass`), and the same outward-rounded line
   budget ($nT - C = 20$ at $n = 30$ and $nT - C = 4$ at $n = 58$).
4. **Strict area bounds (`n = 38, 43`, `Handoff/base/src/cover.cpp` and headers).** Uses
   a strictly open area density measure (sum of orbit-symmetrized rectangles lifted to
   exact common integer denominators in `accounting.py:64–112`, inner cells rounded
   inward and densities rounded down to $2^{-32}$, outer cells rounded outward) over 84
   ternary angle trees covering $\tan(\theta/2) \in [0, \sqrt{2} - 1]$
   (`static_assert(567*567 >= 2*400*400)`). Because the measure is purely 2D Lebesgue
   area (no line atoms), touching squares share zero mass without dilation, yielding
   *strict* inequalities $s(38) > 6.580066127955$ and $s(43) > 6.943630445770$.

## Findings

- **F1 (Non-soundness portability bug in `line.cpp:519`, `repeat.cpp:521`, and
  `check40.py:448`).** Running unmodified
  `check40.py --run all --jobs 6 --fresh --cxx clang++` on macOS ARM64 (`Apple Clang
  21.0.0`, `libc++`) failed with
  `AssertionError: (1082, [258048, 23813209, 35], [258048, 23813179, 35])` even though
  every partition of `n = 1082` returned `PASS` with `failures 0`. Re-running `n = 1082`
  with `--original` (the archived `repair33/direct/src/line.cpp`) reproduced the exact
  same `23,813,209` count.
  Diagnostic testing on part 0 of 64 of `n = 1082` proved the cause: `prepare()` calls
  non-stable `std::sort` with comparator `a.l < b.l` without breaking ties on `a.r`
  (unlike `replay.cpp:319`, which uses `a.l != b.l ? a.l < b.l : a.r < b.r`). Changing
  only the tie-breaker on part 0/64 gave `639,200` nodes (`a.r < b.r`) vs `639,210`
  nodes (`a.r > b.r` and default `libc++` `std::sort`), both `PASS` with `failures 0`.
  Across all 40 counts in our full replay, `5/40` (`30, 38, 43, 58, 137`) matched
  `expected.json` visits identically and `35/40` differed by between `-42` and `+46`
  visits (always even, $< 0.0005\%$ relative delta), with **40/40 exact roots, 40/40
  exact max depths, and 0 failures**. Recommended fix: add `: a.r < b.r` to the
  `std::sort` comparators in `line.cpp` and `repeat.cpp`.
- **F2 (AI disclosure mismatch, minor, repeating #1290 F6).** Issue #1330 and
  `README.md` credit “GPT-6.3 Astra”, whereas commit `8a1b4c47b2d8` carries
  `Co-Authored-By: Claude Opus 5.5`. Recorded for attribution hygiene.
- **F3 (Compiler warning, minor).** `checkers/replay.cpp:169` emits one
  `-Wunused-parameter` warning on `void finish(Cost &total)` when compiled without
  `__AVX512F__`.

## Comparison of the 11 `n <= 324` Lower Bounds Against Standing `main`

Every one of the 11 counts with $n \le 324$ is currently `status: open` on `main`
(`d20bb6ff6a`), strictly improves `main`’s verified lower bound (from
`[de Winter 220 lower bounds 2026-12-14]`), and lies strictly below `main`’s verified
upper bound:

| $n$ | #1330 Claim | Decimal (12-digit floor) | Standing `main` LB | Gain over `main` | Standing `main` UB | Method | Local Replay |
| ---: | :--- | ---: | ---: | ---: | ---: | :--- | :--- |
| 30 | $\ge 21011063/3564000$ | 5.895359988776 | 5.89525 | +0.000110 | 6 | selectors | PASS (12,943 roots, 3,228,808 visits, exact) |
| 38 | $> 6.580066127955$ | 6.580066127955 | 6.5800012 | +0.000065 | $6 + \frac{1}{2}\sqrt{2}$ | area | PASS (84 angular roots, exact) |
| 43 | $> 6.943630445770$ | 6.943630445770 | 6.942903 | +0.000727 | 7 | area | PASS (84 angular roots, exact) |
| 58 | $\ge 7.98035$ | 7.98035 | 7.951825 | +0.028525 | 8 | selectors | PASS (11,767 roots, 7,829,366 visits, exact) |
| 137 | $\ge 2993/250$ | 11.972 | 11.924446 | +0.047554 | 12 | repeat | PASS (35,287 roots, 4,104,326 visits, exact) |
| 162 | $\ge 25961/2000$ | 12.9805 | 12.933693 | +0.046807 | 13 | repeat | PASS (42,588 roots, 9,993,808 visits, $+6$) |
| 189 | $\ge 13993/1000$ | 13.993 | 13.932695 | +0.060305 | 14 | line | PASS (68,607 roots, 9,415,862 visits, $-20$) |
| 217 | $\ge 374/25$ | 14.96 | 14.903691 | +0.056309 | 15 | repeat | PASS (77,175 roots, 6,565,440 visits, $+10$) |
| 248 | $\ge 31929/2000$ | 15.9645 | 15.909745 | +0.054755 | 16 | repeat | PASS (65,863 roots, 5,576,699 visits, $+16$) |
| 281 | $\ge 1697/100$ | 16.97 | 16.915082 | +0.054918 | 17 | repeat | PASS (54,208 roots, 15,174,518 visits, $+4$) |
| 316 | $\ge 8987/500$ | 17.974 | 17.919821 | +0.054179 | 18 | repeat | PASS (60,543 roots, 19,484,426 visits, $-10$) |

## Full Local Replay Summary (All 40 Certificates)

Executed offline on Apple M1 Pro (10-core arm64, 32 GiB RAM, macOS 26.5.2, Apple Clang
21.0.0 `-std=c++17 -O3 -UNDEBUG -march=native`, 6 parallel workers, 8 partitions per
line/selector count):

- **15 exact values ($19 \le k \le 33$):** `354` (`19`, 56,700 roots), `393` (`20`,
  63,175), `434` (`21`, 70,000), `477` (`22`, 77,175), `522` (`23`, 84,700), `569`
  (`24`, 92,575), `618` (`25`, 100,800), `669` (`26`, 109,375), `722` (`27`, 118,300),
  `777` (`28`, 127,575), `834` (`29`, 137,200), `893` (`30`, 211,932), `954` (`31`,
  226,800), `1017` (`32`, 242,172), `1082` (`33`, 258,048) — **15/15 PASS, 0 failures**.
- **14 lower bounds at $n > 324$:** `352` ($\ge 4733/250$), `353` ($\ge 18971/1000$),
  `391` ($\ge 2492/125$), `392` ($\ge 799/40$), `432` ($\ge 20939/1000$), `433`
  ($\ge 10487/500$), `476` ($\ge 21957/1000$), `521` ($\ge 229589/10000$), `568`
  ($\ge 119803/5000$), `617` ($\ge 124811/5000$), `668` ($\ge 259637/10000$), `721`
  ($\ge 5393/200$), `776` ($\ge 279663/10000$), `833` ($\ge 144837/5000$) — **14/14
  PASS, 0 failures**.
- **Total timing (`replay_all40_1330.py`):** `1413.80 s` wall (`23m34s`), `3147.30 s`
  user plus `20.81 s` sys = `3168.11 s` CPU (`52.80` CPU-min).
- **Mutant controls (`mutants_1330.py`, all compiled with `-fsanitize=undefined`):**
  1. `line.cpp` on `n = 354` with weights scaled by `95/100` → rejected (`rc = 1`,
     `UNDECIDED 0 0 0`);
  2. `line.cpp` on `n = 354` with threshold raised by `102/100` → rejected (`rc = 1`,
     `UNDECIDED 0 0 0`);
  3. `repeat.cpp` on `n = 137` with weights scaled by `95/100` → rejected (`rc = 1`,
     `UNDECIDED 0 0 0`);
  4. `replay.cpp` (second checker) on `n = 354` with weights scaled by `95/100` →
     rejected (`rc = 1`, `undecided 5 5 0`);
  5. `line.cpp` on `n = 354` with single asymmetric entry `+1` → rejected (`rc = -6`,
     symmetry assertion abort).
- **Unit tests:** `tests/check_primary.cpp` (`20,000/20,000` PASS under UBSan) and
  `tests/check_second.cpp` (`20,000/20,000` PASS under UBSan).

## Cross-Confirmation With Issue #1331 and What Was Not Checked

- **Cross-confirmation:** All 15 exact values $19 \le k \le 33$ coincide with
  [issue #1331](review-2026-12-19-vachharajani-1331-k2-minus-7-family.md)
  (`k2minus7-cells/` Lean 4 proofs for $k = 19, 20, 21$ and `k2minus7-family/` periodic
  measure and Lean transfer for all $k \ge 22$, whose `FAMILY66P` side-23 certificate
  was independently replayed in full here).
  On $22 \le k \le 33$, both packages independently achieve `V3/C3` via completely
  different certificates and verifiers; on $19 \le k \le 21$, #1330 supplies the full
  local `V3/C3` replay beside #1331’s un-replayed Lean 4 formalizations.
- **Not replayed here:** The optional second-checker pass (`check40.py --run second`, 17
  counts) and the 14 alternative weight certificates inside
  `SquareMath-Integer-Proofs.zip` were not replayed in full (though `replay.cpp` was
  audited line by line, unit-tested under UBSan on 20,000 cases, and verified on mutant
  control 4).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
