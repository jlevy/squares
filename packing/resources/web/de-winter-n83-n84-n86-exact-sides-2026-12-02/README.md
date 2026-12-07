# Joost de Winter’s Exact Minimal Side Polynomials for $n = 83, 84, 86$ at fb13a16

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/fb13a169352a830966c6f1909442771c7cd75d14)
at `fb13a169352a830966c6f1909442771c7cd75d14` (committed 2026-12-02T20:12:42Z, “Add the
exact polynomials for 83, 84 and 86”), which issue
[#1128](https://github.com/jlevy/squares/issues/1128) names.
It was retrieved on 6 December 2026 at 21:13 UTC.

## What the Source Claims

- Exact irreducible minimal side polynomials over $\mathbb{Q}$, global real-root indices,
  full symmetric Galois groups $S_d$, and side-field coordinate reconstructions for three
  already-registered packings:
  - $n = 83$ (`T-101`/`T-155`): degree 672 (Allen Chang’s polynomial), 27th of 52 real
    roots, about $9.63475764863108202926$, Galois group $S_{672}$.
  - $n = 84$ (`T-174`): degree 640, 5th of 18 real roots, about
    $9.69793479901492130707$, Galois group $S_{640}$.
  - $n = 86$ (`T-174`): degree 258, 4th of 20 real roots, about
    $9.82053540749674220987$, Galois group $S_{258}$.
- Shows none of the three sides can be written with radicals. No new layout or global
  optimality is claimed.

The record registers them as the exact-side entries [T-359, T-360, and
T-361](../../../frontier/RESULTS.md) (`V3`/`C1`, `S3`).

## Credit and AI Assistance

Design credits stay as registered: $n = 83$ to Károly Hajba, David W. Cantrell, Allen
Chang, and David Ellsworth (Chang for the polynomial); $n = 84$ and $n = 86$ to Ryan Xu,
refined by Francisco Couzo and PingYou Ltd; contact work builds on Evan Daniel’s tools.
Issue #1128 discloses GPT-6.2 Astra (OpenAI) assistance (upstream commit trailer names
Claude Opus 5.5; review F-4).

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained). Note that
`attachments/exact-83-84-86.zip` (pinned only, not extracted into Git) bundles
third-party `n83/original.svg` (David Ellsworth’s Kingbird drawing, SHA-256
`8f3274fa8ddd2c348eda4dc50e4c298438cc95afbd8d94b70bf693e53bb5020c`), which is not covered
by MIT and is not copied into Git (review F-3).

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Three files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 3,200 bytes total) are retained under [source/](source/), and
`attachments/exact-83-84-86.zip` (2,714,275 bytes, SHA-256
`dc1e456c7e1ecb9e970c24752a7a6e0c443c6f42f922c35680b05c313bb20d19`) is pinned by commit
and digest only under `OR-18`.

## Review and Replay

The blind stage 4 review of 6 December 2026,
[review-2026-12-06-de-winter-1128-1129-exact-polys.md](../../../../docs/project/reviews/review-2026-12-06-de-winter-1128-1129-exact-polys.md),
independently and deterministically verified every packing geometry at its Krawczyk zero,
every active contact, and every polynomial’s primitivity, exact global real-root count and
index, irreducibility over $\mathbb{Q}$, and full symmetric Galois group $S_d$ on disjoint
fresh primes (`> 2003`), plus negative controls. The upstream multivariate elimination
resultants linking the contact systems to $P_{83}, P_{84}, P_{86}$ (and the 503-prime
discriminant identity for $n = 83$) were audited and sampled on fresh primes rather than
replayed deterministically without `python-flint` (F-1), so `T-359`–`T-361` stand at
`V3`/`C1` until the ~10 CPU-minute FLINT elimination replay runs. Clean-room programs and
receipts are kept in
[de-winter-1128-1129-review-2026-12-06](../de-winter-1128-1129-review-2026-12-06/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
