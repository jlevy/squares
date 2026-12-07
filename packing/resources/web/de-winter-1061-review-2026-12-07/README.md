# Clean-Room Stage 4 Review Packet: De Winter’s Exact Constructions and Three Identities (#1061)

This directory holds the clean-room verification programs and compact JSON receipts
supporting
[`docs/project/reviews/review-2026-12-07-de-winter-1061-exact-constructions.md`](../../../../docs/project/reviews/review-2026-12-07-de-winter-1061-exact-constructions.md)
for GitHub issue [#1061](https://github.com/jlevy/squares/issues/1061) (bead
`think-l9fk`, result `T-371`).

The twelve retained `.minpoly.json.gz` source files live in
[`../de-winter-1060-1063-2026-11-21/algebraic/`](../de-winter-1060-1063-2026-11-21/README.md)
(from `algebraic-12.zip`, SHA-256
`3511b3144994bb32a52364c9728a807a7b0a8adec36345955173203c9845cc8b`). No original source
blobs are duplicated here.

## Programs

- [`programs/cleanroom_exact_1061.py`](programs/cleanroom_exact_1061.py) — independent
  clean-room verifier (zero imports from `sqpack` or `devtools`; uses only Python
  stdlib, `gmpy2`, `mpmath.iv`, and `sympy.polys.galoistools.gf_irreducible_p`). Reads
  all twelve `.minpoly.json.gz` files directly (including the 10.38 MB uncompressed
  degree-44 `n = 109` file), verifies SHA-256 digests, runs nine synthetic self-tests in
  $\mathbb{Q}(\sqrt{2})$, proves irreducibility over $\mathbb{Q}$ via modular prime
  certificates for all 24 minimal polynomials (`field.f` and `S.poly`), isolates and
  refines all real roots via exact rational bisection and outward-rounded derivative
  enclosures (including centered-Taylor enclosure for degree-44 `n = 109`), proves
  `S.poly(S.in_K) == 0` mod `field.f`, verifies every unit norm, every wall inequality,
  and every unordered pair with zero tolerance and no distance filter (proving every
  wall and pair contact identically zero mod `field.f`), runs five whole-configuration
  negative controls on every full $n$-square configuration (60/60 refused), and proves
  all three exact algebraic construction-side identities (`L199 = L172 + 1`,
  `L268 = L129 + 5`, `L292 = L259 + 1`) with shift-mutation controls.
- [`programs/compare_standing_houses.py`](programs/compare_standing_houses.py) — exact
  side comparison and optimal $D_4$ pose-by-pose correspondence against `main`’s standing
  registered witnesses for all twelve counts and against `#1037`’s retained GeiserX
  rational certificate (`geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz`) at
  `n = 295`.

## Receipts

- [`out/cleanroom-exact-1061-receipt.json`](out/cleanroom-exact-1061-receipt.json) —
  per-count algebraic, geometric, and whole-configuration negative-control verdicts for
  all twelve files (`109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295` plus
  dependency-only `259`).
- [`out/cleanroom-relations-receipt.json`](out/cleanroom-relations-receipt.json) — exact
  shifted-polynomial equality, unique-root bracket containment, and control verdicts for
  the three construction-side identities.
- [`out/standing-comparison-receipt.json`](out/standing-comparison-receipt.json) — exact
  side differences, 12-place ceiling checks, and $D_4$ pose-identity metrics against
  `main`’s standing houses and `#1037`’s `n295.cert.gz`.

## Replay

From the repository root, using the project’s Python 3.14 interpreter:

```bash
packing/.venv/bin/python3 -B packing/resources/web/de-winter-1061-review-2026-12-07/programs/cleanroom_exact_1061.py
packing/.venv/bin/python3 -B packing/resources/web/de-winter-1061-review-2026-12-07/programs/compare_standing_houses.py
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
