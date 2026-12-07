# Joost de Winter’s Exact Degree-734 Side Polynomial for $n = 157$ (`T-293`) at 443a5d2

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/443a5d2d090001780cb0eba149bb86e2515856a8)
at `443a5d2d090001780cb0eba149bb86e2515856a8` (committed 2026-12-02T21:27:27Z, “Add the
exact side polynomial for 157”), which issue
[#1129](https://github.com/jlevy/squares/issues/1129) names.
It was retrieved on 6 December 2026 at 21:13 UTC.

## What the Source Claims

- The exact algebraic side of the registered 157-square packing `T-293` (about
  $12.99330261134322364134$, $1.3493302611 \times 10^{-59}$ below `T-293`’s rational
  house side) is the 27th of 44 real roots of a primitive irreducible degree-734 integer
  polynomial $P_{157}(W)$ (height 780 digits) with full symmetric Galois group $S_{734}$,
  showing the side cannot be written with radicals.
- All 157 unit squares and their contact system reconstruct exactly in the side field
  $\mathbb{Q}(W)$, satisfying all five contact equations in $\mathbb{Z}[W]/(P_{157})$,
  all 54 coordinate-circuit pivots, all 628 wall inequalities, and all 12,246 pair
  inequalities. No new layout or global optimality is claimed.

The record registers it as the exact-side entry [T-357](../../../frontier/RESULTS.md)
(`V3`/`C3`, `S3`).

## Credit and AI Assistance

Packing credit for `T-293` stays Joost de Winter after Samanyu-dev; contact tooling builds
on Evan Daniel’s `square-packing` tools. Issue #1129 discloses GPT-6.2 Astra (OpenAI)
assistance; the upstream commit trailer names Claude Fable 5.2 (Anthropic) (review F-4).

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained). Third-party notices
bundled inside the archive credit Evan Daniel (MIT) and the Squares Project.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Three files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 3,319 bytes total) are retained under [source/](source/), and
`attachments/exact-157-degree-734.zip` (4,779,552 bytes, SHA-256
`6d7dd304b79fb2291593f54092c66427bed67bcabba92a898a0243a00e5f1f51`) is pinned by commit
and digest only under `OR-18`.

## Review and Replay

The blind stage 4 review of 6 December 2026,
[review-2026-12-06-de-winter-1128-1129-exact-polys.md](../../../../docs/project/reviews/review-2026-12-06-de-winter-1128-1129-exact-polys.md),
independently and deterministically verified every load-bearing step in clean-room Python
(`gmpy2`, `mpmath.iv`, `numpy`, `sympy`, zero Monte Carlo steps): archive SHA-256
provenance, primitivity, global real-root count (44) and index (27), irreducibility over
$\mathbb{Q}$, $G = S_{734}$ on disjoint fresh primes (`2011, 2017, 2027, 2081`), all five
exact $\mathbb{Z}[W]$ divisibilities $Q_k P_{157} = H_k$ up to degree 13,194, Krawczyk
uniqueness, all 54 coordinate-circuit pivots, all 628 wall inequalities, and all 12,246
pair inequalities, with negative controls refused. Those clean-room programs and receipts
are kept in [de-winter-1128-1129-review-2026-12-06](../de-winter-1128-1129-review-2026-12-06/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
