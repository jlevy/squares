# Clean-Room Review Packet: Joost de Winter’s Exact Sides for $n = 146$ and $n = 293$ (#1163)

This packet retains the frozen clean-room verification programs (Python 3.14 scripts
stored as `.py.txt` to preserve exact Stage 4 SHA-256 digests unchanged alongside the
two C++17 source files) and unified JSON receipt supporting the 8 December 2026 blind
Stage 4 mathematical review
([`review-2026-12-08-de-winter-1163-n146-n293.md`](../../../../docs/project/reviews/review-2026-12-08-de-winter-1163-n146-n293.md))
of GitHub issue [#1163](https://github.com/jlevy/squares/issues/1163) ($n = 146$,
`T-187`; $n = 293$, `T-271`), registered as `T-376` and `T-377` (`exact-side`, `V3/C3`,
`S3`).

## Pinned Upstream Inputs (Not Committed Under OR-18)

Both upstream ZIP archives total 10.81 MiB compressed (~13.1 MB unpacked) and are pinned
by commit and SHA-256 in
[de-winter-n146-n293-exact-sides-2026-12-08](../de-winter-n146-n293-exact-sides-2026-12-08/README.md)
rather than committed into Git under `OR-18`:

| Archive | Upstream commit (`JoostdeWinter/square-packing`) | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `attachments/exact-146.zip` | `ea30ecbcba55d850a79e73ada272201b958922dc` | 6,049,573 | `99ceb1fd81f842cd3e59fe9c3c8f4bc2c3ec13350c40a354c98da32b10051878` |
| `attachments/exact-293.zip` | `ea30ecbcba55d850a79e73ada272201b958922dc` | 5,282,187 | `dab6c8098e630c8d0d0387a6ac6d34b0ef419028a62ec92d19f80e5d35122d07` |

## Programs and Unified Receipt

All five clean-room verification legs (Parts 1–5) were designed, written, compiled, and
executed to exit code 0 before reading any producer verification script, log, or
registered frontier case file, with zero `python-flint` and zero Monte Carlo steps.
Total wall time was 1,619.26 s (peak Python RSS 1,231.22 MB), with **22/22 sharp
negative controls rejected** and 4/4 self-tests passing.

| Leg | Frozen clean-room program(s) | Scope decided | Wall time |
| --- | --- | --- | --- |
| Part 1 | [`programs/verify_1163_polys_galois_norm.py.txt`](programs/verify_1163_polys_galois_norm.py.txt), [`programs/ddf_fp_cleanroom.cpp`](programs/ddf_fp_cleanroom.cpp) | Primitivity, exact deterministic angle-to-side norms ($2 \times 2$ and $4 \times 4$), irreducibility and $S_{2128}/S_{2717}$ Galois proofs over author and disjoint fresh primes (`> 1009`), 1,050-bit Möbius–Descartes root isolation, global real-root counts (`56` for $n = 146$, angle root #23, side root #35; `4` on $(3/16, 3/8)$ for $n = 293$), 4/4 self-tests, 6/6 controls | 700.9 s |
| Part 2 | [`programs/verify_1163_geometry_field_obstructions.py.txt`](programs/verify_1163_geometry_field_obstructions.py.txt) | 240-dps Krawczyk uniqueness, exact reverse-topological ring proofs for all `system.json` polynomials (`29/29` and `76/76`), zero-tolerance wall and pair geometry (`584` walls / `10,585` pairs; `1,172` walls / `42,778` pairs, 0 failures), coordinate fields $\mathbb{Q}(W)$ and $\mathbb{Q}(S)$, infeasibility of all 3 non-physical real conjugates at $n = 293$, global $n = 146$ 35-tile/24-contact obstruction and $n = 293$ disjoint 20-tile fold curvature plus pointwise competing-axis blocking and positive dual stresses, 6/6 controls | 90.7 s |
| Part 3 | [`programs/run_1163_resultant_bridge.py.txt`](programs/run_1163_resultant_bridge.py.txt), [`programs/verify_1163_resultant_bridge.cpp`](programs/verify_1163_resultant_bridge.cpp) | Deterministic multi-modular NTT resultants over 408 fresh 61-bit primes ($n = 146$, deg 23,976, 13,369,344 evaluations, 0 mismatches) and 292 fresh 61-bit primes ($n = 293$, deg 12,432, exact CRT cofactor $C_{293}$ of deg 9,715 certified nonzero on $b^*$), 10/10 controls | 723.0 s |
| Part 4 | [`programs/verify_1163_angular_to_bivariate.py.txt`](programs/verify_1163_angular_to_bivariate.py.txt) | Exact multivariate angular eliminations over $\mathbb{Z}[a, b, t_3]$ and $\mathbb{Z}[a, b]$ from $(f_0, f_1, f_2)$ and $(F, G, H)$ to `bivariate.json` | 99.5 s |
| Part 5 | [`programs/verify_1163_293_global_bisection.py.txt`](programs/verify_1163_293_global_bisection.py.txt) | Exact boundary monotonicity on $[0, 3/16]$ and $[21488763/67108864, 1]$ plus sound outward-rounded IEEE-754 2D centered mean-value bisection on $[0, 1] \times [3/16, 21488763/67108864]$ (1,311 boxes visited, 0 unresolved) | 4.8 s |
| Post-freeze | [`programs/compare_1163_standing_houses.py.txt`](programs/compare_1163_standing_houses.py.txt) | Exact $r_{\text{house}} - \alpha$ gaps and $D_4 = \text{id}$ pose bijections against `W-known-best-n146` (`T-187`) and `W-known-best-n293` (`T-271`) | 0.3 s |

Unified JSON receipt (all six legs joined, 44,766 bytes, SHA-256
`9655bf9a88a498b72a25941cc4e3565218b1de371e50b73c76f470ccc0027fbd`):
[`out/cleanroom-1163-receipt.json`](out/cleanroom-1163-receipt.json).

## Replay

Extract the two pinned archives from `JoostdeWinter/square-packing@ea30ecbc`, copy each
`programs/*.py.txt` to `.py`, compile `ddf_fp_cleanroom.cpp` and
`verify_1163_resultant_bridge.cpp` with `clang++ -O3 -std=c++17`, and run the Python
scripts under Python 3.14.7 (`packing/.venv/bin/python3`) with `gmpy2`, `mpmath`,
`numpy`, `sympy`, and `scipy` installed (adjusting the archive/output paths at the top
of each script if replaying outside the review scratch directory).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
