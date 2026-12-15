# Joost de Winter’s Exact Minimal Side Polynomials for $n = 71, 273, 304, 308$ at 6c6d0e4d

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/6c6d0e4d48a3622b5ea145673d4ff31032bf1574)
at `6c6d0e4d48a3622b5ea145673d4ff31032bf1574` (committed 2026-12-14T07:53:34Z, “Add exact
polynomials for 71, 273, 304 and 308”), which issue
[#1248](https://github.com/jlevy/squares/issues/1248) names.

## What the Source Claims

- Exact primitive irreducible minimal side polynomials over $\mathbb{Q}$, full symmetric
  Galois groups $S_d$, claimed global real-root ordinals, and zero-tolerance
  contact-system packings for four packings:
  - $n = 71$ (Thomas Schadt / `#1127`): degree 13,708 (height 28,550 bits / 8,595 digits
    in $T - 6$; 42,011 ordinary), claimed 101st of 148 real roots, about
    `8.944071557570315506565203868717…`, Galois group $S_{13708}$.
  - $n = 273$ (`T-353` / `#1135`): degree 8,544 (height 33,889 bits / 10,202 digits),
    claimed 25th of 102 real roots, about `16.978119363430111979727269660340…`, Galois
    group $S_{8544}$.
  - $n = 304$ (`T-369` / `T-273` / `#1223`): degree 26,910 (height 110,598 ordinary bits,
    shipped as a compact formula without an expanded integer `.bin`), claimed 220th of 262
    real roots, about `17.920944093340242061018812711569…`, Galois group $S_{26910}$.
  - $n = 308$ (historical `T-354` / `#1135`, **not** `T-409` / `#1243`): degree 11,576
    (height 47,731 bits / 14,369 digits), claimed 286th of 436 real roots, about
    `17.995554047368946460901150304503…`, Galois group $S_{11576}$.
- Shows none of the four sides can be written with radicals. No new layout, unrestricted
  local minimality, or global optimality is claimed.

The record registers them as the exact-side entries
[T-413, T-414, T-415, and T-416](../../../frontier/RESULTS.md) (all `V3/C1`, `S3`), with
`T-416` explicitly tracking the superseded configuration `T-354` rather than the new house
`T-409`.

## Credit and AI Assistance

Layout credits stay as registered (Thomas Schadt at $n = 71$; Evan Daniel at $n = 273$,
$304$, and historical `T-354` at $n = 308$); exact minimal side polynomials and Galois
certificates are credited to Joost de Winter. Issue #1248 discloses GPT 6.3 Astra (OpenAI)
assistance.

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained; all four inner `LICENSE`
files are also MIT with no non-MIT third-party files bundled).

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Three files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 5,979 bytes total) are retained under [source/](source/), and the
two bulk archives (124,032,058 bytes total) are pinned by commit and digest only under
`OR-18`:

- `attachments/Squaremath-Polynomials-71-273-304.zip` (67,631,812 bytes, SHA-256
  `99e2e65e91b8892ab5900430f2fc1a103782cc7c0c9f6ebcbdd532556b9d645e`)
- `attachments/Squaremath-Polynomials-308.zip` (56,400,246 bytes, SHA-256
  `4c5246960944feb52ee2695db70e524270403c9045cb172b615f94aab1aef46e`)

## Review and Replay

The blind Stage 4 review of 14 December 2026,
[review-2026-12-14-de-winter-1248-exact-polys.md](../../../../docs/project/reviews/review-2026-12-14-de-winter-1248-exact-polys.md)
(clean-room programs and frozen receipts in
[de-winter-1247-1248-review-2026-12-14](../de-winter-1247-1248-review-2026-12-14/README.md)),
independently and deterministically decided every stored polynomial’s primitivity,
irreducibility, fresh-prime $S_d$ Galois group, high-precision root isolation, Krawczyk
contact zero, zero-tolerance geometry, and $D_4$ pose match against the standing houses
(plus $n = 304$’s mod-`469762049` Rabin irreducibility, `38/5` residue, and 7-variable
$X$-bridge), with 12/12 negative controls rejected. Full replay of the upstream
multi-modular C++/GMP elimination bridges and global real-root counts on Linux x86-64
with GCC, GMP, and AVX2 (~1–1.5 CPU-h across all counts) is tracked under bead
`think-ni66`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
