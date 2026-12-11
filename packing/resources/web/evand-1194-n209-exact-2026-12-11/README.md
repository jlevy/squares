# Evan Daniel’s Exact Degree-8 Algebraic Form and Four-Fold Symmetry for T-347 ($n = 209$)

This packet pins
[evand/square-packing](https://github.com/evand/square-packing/tree/412e53061de276471314532b26aeb777939f2f20)
at `412e53061de276471314532b26aeb777939f2f20` (committed 2026-12-11T03:08:55Z, “s(209):
exact form of the four-fold symmetric regularized view”), which Evan Daniel’s issue
[#1194](https://github.com/jlevy/squares/issues/1194) names.
It was retrieved on 11 December 2026 at 10:08 UTC.

## What the Source Claims

- 209 unit squares fit in a square of exact algebraic side
  $S^* = 14.94132244125930069652396770201498663914846\ldots$, the unique root in a
  stated rational interval of width $2 \times 10^{-25}$ (and the second of four real
  roots) of the irreducible degree-8 integer minimal polynomial
  $p(x) = x^8 - 68x^7 + 1905x^6 - 28450x^5 + 243533x^4 - 1160952x^3 + 2346759x^2 +
  2406990x - 14142262$ (Galois group $S_8$).
- Every square centre lies in the degree-8 number field
  $K = \mathbb{Q}[t]/(f)$,
  $f(t) = t^8 + 2t^7 + 4t^6 + 14t^5 + 10t^4 + 4t^3 - 10t^2 - 8t - 1$
  ($t^* = -0.15725101710863185638971933\ldots$, Galois group $S_8$), with one tilted
  class of 97 squares ($u = t$, tilt $-17.873275533647834\ldots^\circ$) and 112
  axis-parallel squares ($u = 0$), centre coefficient denominators at most 16, and exact
  feasibility over all 836 wall conditions (56 touching) and 21,736 pair conditions (576
  touching).
- The configuration is invariant under the quarter turn
  $(x, y) \mapsto (S^* - y, x)$ exactly in $K$, decomposing into 52 orbits of four
  squares plus the fixed centre square (index 179).
- It is the exact algebraic realization of the regularized view of `T-347`
  (`W-known-best-n209`, issue #1135), lying $1.494132244130133609 \times 10^{-19}$ below
  `T-347`’s rational house side ($1.829758927768 \times 10^{-34}$ below `T-347`
  contracted to first contact at pair `(12, 60)`). Neither a new arrangement nor global
  optimality is claimed, and `T-347` remains the standing rational house at $n = 209$.

The record registers this as the exact-side entry [T-389](../../../frontier/RESULTS.md)
(`V3`/`C3`, `S3`).

## Credit and AI Assistance

Evan Daniel is credited as finder of `T-347` and author of the exact degree-8 algebraic
form and four-fold symmetric realization.
Issue #1194 itself names no AI assistance; `CREDITS.md` states that the repository’s
work was produced with Claude (Anthropic) under human direction, and commit
`412e53061de276471314532b26aeb777939f2f20` carries a `Co-Authored-By` trailer naming
Claude Fable 5.2 (review finding F5).

## Licence

MIT, copyright (c) 2026 Evan Daniel (`LICENSE` retained in [source/](source/)).

## Retained Here

Two upstream files are retained under [source/](source/):

- `source/LICENSE` (1,068 bytes)
- `source/search/packer/candidates/s209_1204_sym.minpoly.json.gz` (13,657 bytes
  compressed, 100,544 bytes uncompressed, SHA-256
  `18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c`)

Three further files in the declared scope are pinned by commit and SHA-256 digest only
in [acquisition/sources.json](acquisition/sources.json) and
[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256):

- `CREDITS.md` (7,501 bytes, identical to
  `packing/resources/web/evand-issue1135-2026-12-05/source/CREDITS.md`)
- `search/exact/verify_exact.py` (10,735 bytes, SHA-256
  `a0f38ca87c13c7e1b1d6ca99d69adea47df6008a645e3b4dbb79e8e0af35bab4`)
- `search/exact/verify_sym.py` (4,406 bytes, SHA-256
  `c4869f522ca803e0d9c660c21e624d7b9bdc9dc8aee323e7e98497d782007779`)

## Review and Replay

The blind Stage 4 mathematical review of 11 December 2026,
[review-2026-12-11-evand-1194-n209-exact.md](../../../../docs/project/reviews/review-2026-12-11-evand-1194-n209-exact.md),
independently decided every exact claim over $K = \mathbb{Q}[t]/(f)$ using clean-room
Python 3.14.7 standard-library programs frozen before opening any source checker (68/68
self-tests, 26/26 controls, irreducibility of $f$ and $p$ modulo 3, Galois group $S_8$,
all 836 walls and 21,736 pairs by separating axes, exact quarter-turn permutation,
rank 419/419 of the 464 contact equalities, and identity against `T-347` and both
regularized views), and separately replayed `verify_exact.py` and `verify_sym.py`.
Frozen clean-room programs, control plans, and JSON receipts are kept in
[evand-1194-review-2026-12-11](../evand-1194-review-2026-12-11/README.md).

## Compressed Files

| Stored File | Origin | Git Blob of Original | SHA-256 of Original |
| --- | --- | --- | --- |
| `source/search/packer/candidates/s209_1204_sym.minpoly.json.gz` | upstream | `6dcb53336fbfb46d33fc59ea6f7f57e8b8b0621d` | `18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
