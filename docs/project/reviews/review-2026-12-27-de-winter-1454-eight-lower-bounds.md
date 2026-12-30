# Eight Lower Bounds at $n = 52, 53, 54, 56, 73, 88, 89$ and $90$ (Issue #1454): Stage 4 Verification

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1454](https://github.com/jlevy/squares/issues/1454) (Joost de Winter, `JoostdeWinter/square-packing` commit `5ccd72bb7602c8c6f165a20cb2f28867c75a58fb`, `lower_bounds_dec22_lines/`, MIT licence), retained whole in [`packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/`](../../../packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/README.md). **Beads:** `think-md5c`, `think-0u6g`, `think-752p`.

**Verdict: accepted (`V3/C3`, `S3`).** Every one of the eight weak lower bounds $s(n) \ge N/G$ ($G = 10^9$) is mathematically sound and independently replayed on both `src/check.cpp` and `src/cross.cpp`, including under Apple Clang with `-fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`, with all negative controls refused.

## Summary of Checked Claims

All 24 entries in `SHA256SUMS` match the retained files. Independent clean-room Python checks verified symmetry, strict monotonicity, integer ceiling-budget margins $0 < C < nT$, and exact piecewise-linear maxima of the $1.415 \times 1.415$ window weight across all eight witnesses.

| $n$ | Claimed $s(n) \ge$ | Prior verified LB (`main`) | Threshold $T$ ($10^{-9}$) | Exact mass $C_{\text{true}}$ | Ceiling margin $nT - C$ | Exact max $1.415^2$ weight | `check` + `cross` + UBSan |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 52 | `7.59788518` | `7.58754859` | `999799040` | `51.989534029` | 48 | `3.818e18` | pass |
| 53 | `7.67599426` | `7.6519366` | `999782794` | `52.988478092` | 10 | `3.869e18` | pass |
| 54 | `7.73856132` | `7.71552654` | `999414325` | `53.968363077` | 10 | `4.025e18` | pass |
| 56 | `7.8612148` | `7.84593232` | `999718191` | `55.984208023` | 52 | `3.929e18` | pass |
| 73 | `8.89284678` | `8.88943193` | `999033028` | `72.929393063` | 44 | `4.204e18` | pass |
| 88 | `9.72604364` | `9.71029967` | `999816890` | `87.983870577` | 56 | `4.141e18` | pass |
| 89 | `9.7775365` | `9.75631387` | `999817129` | `88.983709493` | 65 | `3.936e18` | pass |
| 90 | `9.82545282` | `9.80944804` | `999826579` | `89.984377201` | 62 | `3.999e18` | pass |

## Mathematical & Code Audit

All steps of `PROOF.md` (§1–3), `verify.py`, `src/check.cpp` (299 lines), and `src/cross.cpp` (122 lines) were independently re-derived line by line:

1. **Dilation and weak-bound reduction (§1–2):** Scaling any packing in $[0, l]^2$ ($l < L$) by $L/l > 1$ yields $n$ pairwise-disjoint closed unit squares inside $(0, L)^2$. Line crossings have 1D measure zero; ceiling rounding of segment masses is conservative.
2. **Symmetry and reverse Fatou (§3):** Mirroring and diagonal reflection reduce all placements to $[0, L/2]^2 \times [0, \pi/4]$ ($t = \tan\theta \in [0, 1]$). Since $L/2 > 2 > 1/\sqrt{2}$, the feasible domain is the closure of its interior and reverse Fatou handles $t = 0$ and box boundaries.
3. **Wall bound, chord cuts, and trilinear interpolation:** Concavity of $R(t) = (1+t)/(2\sqrt{1+t^2})$, curvature bounds on Cut 1 ($f_1'' \le 1/2 + 2\beta$), midpoint/right-end tangent and secant minorants on Cut 2, directed integer rounding in `check.cpp` and `cross.cpp`, `blocks()` decomposition, wall clamping, and `part()` hierarchical line reuse were verified sound. Floating-point code in `check.cpp` drives split heuristics only and cannot cause a false pass.
4. **Relationship between `check.cpp` and `cross.cpp`:** Both share the §3 mathematical estimates ($D = 2^{24}$), while keeping arithmetic and data structures separate (`check.cpp`: 64-bit SIMD `V8`, `S = 30` split-multiply, hierarchical `keep`/`part()` reuse; `cross.cpp`: `__int128_t` scalar arithmetic, load-time rectangle decomposition asserting exact reconstruction, zero reuse, zero FP heuristics).

### Non-Blocking Audit Findings

- **F1 (non-blocking for these 8 witnesses; closed by UBSan replay):** `src/check.cpp:264` guards `2 * run < 2^63 - 1`, whereas `part()` (`check.cpp:213`) forms `(l + r) >> 1` in signed `int64_t` without pre-shifting. Although `2 * run` exceeds $2^{62}$ on all eight witnesses, exact piecewise-linear maximization proves the true weight in any $1.415 \times 1.415$ window is at most `4.204e18` $< 2^{62} \approx 4.612 \times 10^{18}$, so `l + r` cannot overflow on any of these eight witnesses. In addition, `cross.cpp` uses `__int128_t` without `part()`, and both binaries ran cleanly under `-fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`.
- **F2 (minor):** `verify.py` omits `-fsanitize=signed-integer-overflow,shift`, and `tests/damage.py` runs only `check.cpp`. Both gaps were closed in the replay below.

## Local Replays and Controls

Executed on macOS arm64 (Apple Clang, CPython 3.14.7) with retained receipts in [`packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/review-2026-12-27/`](../../../packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/review-2026-12-27/verify-cross.log):

- `verify.py --cross --jobs 8 --cxx clang++`: `check` passed all 8 counts in 25 s wall; `cross` passed all 8 counts in 218.44 s wall (1,118.00 s CPU = 0.31 CPU-h) (`verify-cross.log`).
- `tests/damage.py --cxx clang++`: all 4 mutated damage controls refused (`ALL REFUSED`, `damage.log`).
- UBSan replay (`clang++ -O3 -std=c++17 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`): `check.cpp` passed all 8 witnesses with zero traps; both `check.cpp` and `cross.cpp` refused threshold-raised (`t_high`, abort) and lightened-line (`light_line`, `UNDECIDED`) controls (`ubsan-and-controls.log`).

## Epistemic Rung

`V3/C3`, `S3`, confirmed by reproduction with the producer's independently audited code (`relationship_to_generator: same-implementation`, two distinct integer implementations + UBSan + clean-room witness budget/max-weight audit).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
