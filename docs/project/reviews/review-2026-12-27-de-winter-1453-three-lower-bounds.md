# Three Strict Lower Bounds at $n = 281, 315$ and $316$ (Issue #1453): Stage 4 Verification

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1453](https://github.com/jlevy/squares/issues/1453) (Joost de Winter, `JoostdeWinter/square-packing` commit `4d6eee8452be668e85e58aa1da9be3ebe4be094e`, `three_lower_bounds_dec25/`, MIT licence), retained in [`packing/resources/web/de-winter-three-lower-bounds-2026-12-25/`](../../../packing/resources/web/de-winter-three-lower-bounds-2026-12-25/README.md) with the three guides pinned by digest under OR-18. **Beads:** `think-jpdt`, `think-tx37`, `think-752p`.

**Verdict: accepted (`V3/C3`, `S3`).** All three strict lower bounds $s(281) > 278171/16384$, $s(315) > 73467/4096$, and $s(316) > 147411/8192$ passed independent mathematical and C-source audit, clean-room exact mass and upright checks, full guided C replay under Apple Clang `--strict` (`-fsanitize=undefined,bounds -fsanitize-undefined-trap-on-error`), `audit` spot checks, `second_check/run.py`, and direct C-level negative controls.

## Summary of Checked Claims

All 36 retained files match `SHA256SUMS`, and the three upstream `guide.xz` files matched their pinned digests (`60ffa837...` / `4df9b182...` / `17558384...` witness hashes and all 39 `SHA256SUMS` lines OK) during local replay before cleanup under OR-18.

| $n$ | $K$, `GAP` | Claimed $s(n) >$ | Prior verified LB (`main`) | Exact mass (gap to $n$) | Open upright min excess | Guided boxes certified | Open | Replay wall (s) |
| ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 281 | 17, 42 | `278171/16384` (`16.97821044921875`) | `16.97` | `280.99979985071224` (`0.00020015`) | `+1.300e-4` (296,065 pairs) | 38,561,890 | 0 | 148.0 |
| 315 | 18, 116 | `73467/4096` (`17.936279296875`) | `17.92741787` | `314.99979989835157` (`0.00020010`) | `+1.300e-4` (334,153 pairs) | 32,497,959 | 0 | 167.6 |
| 316 | 18, 10 | `147411/8192` (`17.9945068359375`) | `17.975` | `315.99997099943101` (`0.00002900`) | `+9.697e-6` (334,153 pairs) | 139,176,550 | 0 | 556.3 |

## Independent Code & Mathematical Audit

`verifier/src/cover.h` (395 lines) and `n316/src/cover.h` (422 lines) extend the integrated crossing bound from `s476_proof/src/cover.h` and replace small-tilt paired-line bounds with independent monotonic enclosures (`chord_sum()` and `direct()`) on rational shrunk boards $[0, K\rho]^2$, $\rho = (32768 - \text{GAP})/32768$, fine mesh $q = 48$, scale $S = 2^{32}$. Every new and modified component was re-derived from first principles:

1. **Strict open-interior bound and `audit.py:upright()`:** Sound for both even ($K = 18$) and odd ($K = 17$) boards. Every fine-cell and grid-line knot is included; nonnegativity of line weights guarantees the open-square minimum is attained at a knot pair. Exact multiplicity in `load_finite()` matches `audit.py` for odd and even $K$.
2. **Odd-board tilted domain (`verifier/src/cover.h:317`):** `h = KK * (LINE / 2)` is exact because `LINE = (12*NUM) << 33` is even, and `AXIS = 12 * floor(K/2) >= 6(K - 1) > 6 K rho - 6` covers all centers in $[0, L/2]^2$.
3. **Integrated crossing bound (`STEP = NUM << 31`, `GAP <= 256`):** At most 49 crossings per coordinate per edge ($48/\rho < 48.38$), exact first-crossing correction in `direction()`, `TIME_PAD = 256`, and verified vertex speeds `aC, aS, aD`.
4. **`chord_sum()`, `direct()`, and `mulcot`:** All four endpoint enclosures and rounding signs verified; when unsaturated, `mulcot` upward rounding error is $< 0.604 < 1$ tick so `-2`/`+2` brackets are strict; saturation at `BIG = 2^61` preserves valid lower bounds and cleanly discards invalid chords.
5. **`first_order()`, `addend()`, and `SLACK = 512 << 12`:** Tile side `12*ONE` is properly preserved in `dcc`; `CLEARANCE = 17 <= PAD = 40` stays strictly in bounds up to `GAP = 256` (zero spare cells at `GAP = 256`, comfortable margin at `GAP <= 116`); `sat(...)` inside `COTREM` never saturates; re-derived total rounding error is $< 72,500$ ticks $\ll 2,097,152 = \text{SLACK}$ ($\sim 29\times$ headroom).
6. **`replay.c`:** Checks exact root count, no trailing bytes, split width $\ge 2$, `outside(&b)` on `'Q'`, positive recomputed bound on `'T'`/`'P'`, and the exact tree leaf-branch identity.

## Local Replays and Direct C Negative Controls

Executed on macOS arm64 with Apple `/usr/bin/clang --threads 1 --strict` (`-fsanitize=undefined,bounds -fsanitize-undefined-trap-on-error`) and retained in [`packing/resources/web/de-winter-three-lower-bounds-2026-12-25/review-2026-12-27/`](../../../packing/resources/web/de-winter-three-lower-bounds-2026-12-25/review-2026-12-27/s315-guided-audit-second-check.log):

- **Guided replays + `audit` spot checks:**
  - `s(315) > 73467/4096`: `PASS` (32,497,959 certified, 0 open, min 156,109 ticks, 167.6 s) + `audit` `Spot checks passed.` (`s315-guided-audit-second-check.log`).
  - `s(281) > 278171/16384`: `PASS` (38,561,890 certified, 0 open, min 70,437 ticks, 148.0 s) + `audit` `Spot checks passed.` (`c-controls-and-s281.log`).
  - `s(316) > 147411/8192`: `PASS` (139,176,550 certified, 0 open, min 5,433 ticks, 556.3 s) + `audit` spot checks (`s316-guided.log`).
- **`second_check/run.py`** (60,000 boxes, 720,000 comparisons per count, diagnostic sanity check): smallest `(true - claimed)` positive for all three counts (`+1.676e-4` at 281, `+1.264e-4` at 315, `+4.884e-5` at 316).
- **Direct C-level negative controls on `replay` (`s315`, `c-controls-and-s281.log`):**
  - `c-scaled95` (symmetric 95% scaled weights, mass $< 315$): `rc=1`, `REJECTED: invalid guide or failed enclosure | root 0: nonpositive lower bound in ticks (-126637578742607)`.
  - `c-asym` (broken diagonal symmetry): `rc=1`, `REJECTED: diagonal symmetry`.
  - `c-truncated-guide` (truncated guide stream): `rc=1`, `REJECTED: guide size`.

## Epistemic Rung

`V3/C3`, `S3` for `s(315) > 73467/4096` (the explicit claim of #1453) and likewise `V3/C3` for the companion `s(281) > 278171/16384` and `s(316) > 147411/8192` bounds in the same retained folder, confirmed by reproduction with the producer's independently audited code under fatal UBSan/bounds traps plus clean-room exact mass and upright verification.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
