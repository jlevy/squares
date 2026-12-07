# Joost de Winter’s Exact Sides for Eleven Existing Packings and n = 261 Local Optimality at f077f87

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9)
at `f077f8770257bf3c6e0a313f656aefa1449df6e9` (committed 2026-12-02T19:17:56Z, “Add exact
sides for eleven packings and the 264 refinement”), which Part 1 of issue
[#1127](https://github.com/jlevy/squares/issues/1127) names.
It was retrieved on 6 December 2026 at 21:13 UTC.

## What the Source Claims

- Exact algebraic-side realizations for eleven existing registered packings
  ($n \in \{55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261\}$): exact quadratic closed
  forms $(29 + \sqrt{7})/2$ at $n = 234$ and $(15 + \sqrt{337})/2$ at $n = 261$, full
  number-field witnesses at $n = 206$ (degree 56) and $n = 235$ (degree 83,
  Ellsworth–Cantrell), degree-110 side polynomial and angle-field map at $n = 236$,
  Chang’s degree-672 root at $n = 83$, and multivariate Krawczyk root isolations plus
  rational enclosures across all eleven designs, with strict positive 1D contact-family
  curvature $d^2 S / dt_6^2 > 0$ at $n = 55$. No new packing layout or global optimality
  is claimed.
- An explicit finite-neighborhood geometric local-optimality proof for Ryan Xu’s
  261-square layout at side $S_0 = (15 + \sqrt{337})/2$ via four 26-square diagonal-chord
  and corner-bank straight-probe obstructions, certified at both elementary
  (`1/70`, `1/200`, `1/40`, `1/25`) and sharpened (`1/60`, `1/136`, `1/32`, `1/20`) pose
  radii with the remaining 235 tiles (including all rattlers) unconstrained.

The record registers these claims as the exact-side entry
[T-363](../../../frontier/RESULTS.md) (`V3`/`C3`, `S2`) and the restricted-optimality
entry [T-364](../../../frontier/RESULTS.md) (`V3`/`C3`, `S2`).
No standing house or upper bound is replaced: Evan Daniel’s issue #1135 surpasses both
$n = 234$ and $n = 261$ with strictly smaller layouts, `n86/n86.cert` sits above `main`’s
standing PingYou rational house (only the isolated algebraic root lies below it), and
issue #1128 separately characterizes the explicit degree-672, degree-640, and degree-258
minimal polynomials at $n = 83, 84, 86$.

## Credit and AI Assistance

No new packing layout is claimed; existing design credits stay as registered on their
case pages (including David Ellsworth at $n = 234$ and Ryan Xu, refined by Robert Barnett
and PingYou Ltd, at $n = 261$). Third-party notices inside
`extra_exact_sides_84_86_227_235.zip` credit Evan Daniel’s tools. Issue #1127 discloses
GPT-6.2 Astra (OpenAI) assistance (the upstream commit trailer also names Claude Opus
5.5).

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained). Third-party notices
inside `extra_exact_sides_84_86_227_235.zip` (`attained/sources/Daniel_LICENSE` and
`verification/Daniel_MIT.txt`) are MIT, copyright (c) 2026 Evan Daniel.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Three files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 3,093 bytes total) are retained under [source/](source/), and
`attachments/exact-sides-11.zip` (5,461,747 bytes, SHA-256
`2ecae2c34c431be85d6be76af4b7ee2352baab41282390d276ee9319fe0f42ad`) is pinned by commit
and digest only under `OR-18` (its five inner ZIPs expand to 8.30 MiB and over 21 MiB
with `.gz` members such as `235/n235.minpoly.json.gz` and
`n206/field-coordinates.json.gz`).

## Review and Replay

The blind stage 4 review of 6 December 2026,
[review-2026-12-06-de-winter-1127-exact-11.md](../../../../docs/project/reviews/review-2026-12-06-de-winter-1127-exact-11.md),
independently verified every load-bearing claim in clean-room Python (without reading
producer verification scripts or `local-optimality/independent-review.md`): exact
$\mathbb{Q}(\sqrt{7})$ and $\mathbb{Q}(\sqrt{337})$ geometry at $n = 234$ and $n = 261$,
outward-rounded 200-bit `mpmath.iv` proofs for all four elementary and sharpened radii
and anchor/hitting-set combinatorics of the $n = 261$ local-optimality proof, exact
$\mathbb{Q}[t]/(f)$ geometry at $n = 206$ (deg 56) and $n = 235$ (deg 83), degree-110
irreducibility and angle-field map at $n = 236$, Chang’s degree-672 polynomial match and
sign change at $n = 83$, 700-bit outward-rounded Krawczyk root isolation across all eight
multivariate systems (plus $n = 55$ curvature $d^2 S / dt_6^2 > 0$), and exact
`gmpy2.mpq` verification of all six `.cert` enclosures, with sharp negative controls
refused throughout. Those clean-room programs and JSON receipts are kept in
[de-winter-1127-exact11-review-2026-12-06](../de-winter-1127-exact11-review-2026-12-06/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
