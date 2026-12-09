# Joost de Winter’s Exact Degree-480 Minimal Side Polynomial for $n = 227$ at ea30ecbc

This packet pins
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/ea30ecbcba55d850a79e73ada272201b958922dc)
at `ea30ecbcba55d850a79e73ada272201b958922dc` (committed 2026-12-08T20:20:11Z, “Add
exact side certificates for 146, 227 and 293”), which Joost de Winter’s follow-up
comment
[#7530091215](https://github.com/jlevy/squares/issues/1127#issuecomment-7530091215) on
closed issue [#1127](https://github.com/jlevy/squares/issues/1127) names.
It was retrieved on 9 December 2026 at 01:35 UTC.

## What the Source Claims

- Exact irreducible univariate minimal side polynomial over $\mathbb{Q}$, global
  real-root ordinal, full symmetric Galois group $S_{480}$, coordinate-field equality
  $\mathbb{Q}(x^*, y^*, z^*) = \mathbb{Q}(W^*)$, and zero-tolerance geometry for the
  standing open-case 227-square packing `T-225` (`W-known-best-n227`):
  - Primitive irreducible degree-480 integer minimal polynomial $P_{227}(W)$ (height 616
    digits), with the attained algebraic side $W^* \approx
    15.563625652325149084636807467177986214563930598561062461166309874\ldots$ certified
    as the 33rd of 50 real roots in $(249/16, 997/64)$.
  - Galois group $\operatorname{Gal}(P_{227}/\mathbb{Q}) = S_{480}$ (non-solvable; side
    not expressible by radicals).
  - All 227 square centers and rotation vectors lie in $\mathbb{Q}(W^*)$ (including the
    two rational free rattler squares), satisfying all 908 wall inequalities (57 exact
    contacts) and all 25,651 unordered pair inequalities (673 exact contacts) at zero
    tolerance.
  - Endpoint gap below `T-225`’s rational house side is $1.5563625652401378544 \times
    10^{-19}$ ($1.4334983720485373843 \times 10^{-34}$ after uniform rational
    contraction to first contact at witness IDs `(170, 181)`).
- Resolves the univariate degree left explicitly open by `T-363` (issue #1127 Part 1).
  Claims neither a new packing layout nor global optimality, and leaves `T-225` as the
  standing rational house at $n = 227$.

The record registers this as the exact-side entry [T-378](../../../frontier/RESULTS.md)
(`V3`/`C3`, `S3`).

## Credit and AI Assistance

Layout and numerical endpoint credits stay as registered for `T-225`: Joost de Winter
(original arrangement, #668 / `T-196`), refined by Francisco Couzo (#672 / `T-227`), and
regularized by Evan Daniel (`T-225`). Joost de Winter is credited for the exact
degree-480 minimal polynomial, global real-root ordinal, $S_{480}$ Galois proof, and
coordinate-field equality.
Comment #7530091215 and the archive `README.md` credit OpenAI Codex for the univariate
projection and verification under Joost de Winter’s direction (upstream commit
`ea30ecbc` carries `Co-Authored-By: Claude Opus 5.5`; review F-2).

## Licence

MIT, copyright (c) 2026 Joost de Winter (root `LICENSE` retained).
The pinned archive preserves `Evan-Daniel-MIT.txt` (MIT, copyright (c) 2026 Evan Daniel)
beside the source geometry files; the ZIP does not bundle an inner copy of de Winter’s
own root `LICENSE` (review F-4).

## Retained Here

Three small root metadata files (`LICENSE`, `attachments/README.md`,
`attachments/SHA256SUMS`, 3,766 bytes total) are retained under [source/](source/), and
the upstream archive is pinned by commit and SHA-256 only under `OR-18` (193,286 bytes
compressed / 541,183 bytes unpacked across 21 files):

- `attachments/exact-227-polynomial.zip`: 193,286 bytes, SHA-256
  `cb1b45685b2be1baaa7646089b7857b5d639ee928acacb8cc532577135145100`

Provenance note (review F-1): commit `ea30ecbc` did not append
`exact-227-polynomial.zip` to repository-level `attachments/SHA256SUMS` or
`attachments/README.md`; all 21 inner files pass the archive’s internal `SHA256SUMS`
byte for byte, and decompressed `source-rational-pose.yaml.gz` matches
`packing/witnesses/known-best/n-227.yaml` on `main` byte for byte (`d4d26167…`).

## Review and Replay

The blind Stage 4 review of 8 December 2026,
[review-2026-12-08-de-winter-1127-n227-exact-poly.md](../../../../docs/project/reviews/review-2026-12-08-de-winter-1127-n227-exact-poly.md),
independently and deterministically verified every load-bearing step clean-room with
zero `python-flint`, zero producer code, and zero Monte Carlo steps (796.1 s clean-room
+ 0.64 s post-freeze `T-225` comparison, 12/12 sharp negative controls rejected).
  Frozen clean-room programs and JSON receipts are kept in
  [de-winter-1127-n227-review-2026-12-08](../de-winter-1127-n227-review-2026-12-08/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
