# Joost de Winter’s Exact Minimal Side Polynomials for $n = 206, 240, 292$ at 284c9ff0

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/284c9ff0e939c6b0ef180048f1b8eb0e6d02d604)
at `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604` (committed 2026-12-14T07:43:28Z, “Add lower
bounds for 220 counts and exact polynomials for 206, 240 and 292”), which issue
[#1247](https://github.com/jlevy/squares/issues/1247) names.

## What the Source Claims

- Exact primitive irreducible minimal side polynomials over $\mathbb{Q}$, global real-root
  ordinals, full symmetric Galois groups $S_d$, and zero-tolerance contact-system
  packings for three Evan Daniel arrangements:
  - $n = 206$ (`T-405` / `#1243`): degree 508 (height 2,099 bits / 632 digits), 15th of
    28 real roots, about `14.860133426995764005913525781309…`, Galois group $S_{508}$.
  - $n = 240$ (`T-350` / `#1135`): degree 1,566 (height 5,876 bits / 1,769 digits), 35th
    of 64 real roots, about `15.964593587536680095989067850472…`, Galois group $S_{1566}$.
  - $n = 292$ (`T-407` / `#1243`): degree 59 (height 274 bits / 83 digits), 4th of 7 real
    roots, about `17.589053943331050005530975714193…`, Galois group $S_{59}$.
- Shows none of the three sides can be written with radicals. No new layout, unrestricted
  local minimality, or global optimality is claimed.

The record registers them as the exact-side entries
[T-410 (`V3/C2`), T-411 (`V3/C1`), and T-412 (`V3/C2`)](../../../frontier/RESULTS.md)
(all `S3`).

## Credit and AI Assistance

Layout credits stay with Evan Daniel (`T-405`, `T-350`, `T-407`, with search-start notes
as registered); exact minimal side polynomials and Galois certificates are credited to
Joost de Winter. Issue #1247 discloses GPT 6.3 Astra (OpenAI) assistance.

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained; inner `n206-292/LICENSE`
and `n240/LICENSE` are also MIT with no non-MIT third-party files bundled).

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Three files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 5,979 bytes total) are retained under [source/](source/), and
`attachments/Squaremath-Polynomials-206-240-292.zip` (1,428,131 bytes, SHA-256
`c35ae45d64ea780258a22a03061e5f78973c4e0a0ebd52961aba0e257c301e2a`) is pinned by commit
and digest only under `OR-18`.

## Review and Replay

The blind Stage 4 review of 14 December 2026,
[review-2026-12-14-de-winter-1247-exact-polys.md](../../../../docs/project/reviews/review-2026-12-14-de-winter-1247-exact-polys.md)
(clean-room programs and frozen receipts in
[de-winter-1247-1248-review-2026-12-14](../de-winter-1247-1248-review-2026-12-14/README.md)),
independently and deterministically decided every polynomial’s primitivity,
irreducibility, full symmetric Galois group $S_d$ on fresh disjoint primes, unique simple
root isolation, global real-root count and ordinal, Krawczyk contact zero (including the
41×41 stationary system at $n = 206$), zero-tolerance geometry, and the exact
$\mathbb{Z}[S]$ quadratic side bridge at $n = 240$, plus 12/12 negative controls.
Post-freeze replay of `n206-292/verify.py` reproduced the full elimination bridges for
$n = 206$ (`T-410`) and $n = 292$ (`T-412`) at `V3/C2`; at $n = 240$ (`T-411`), replay of
`n240/norm.cpp` (~70 CPU-s under Linux GCC) is tracked under bead `think-ni66`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
