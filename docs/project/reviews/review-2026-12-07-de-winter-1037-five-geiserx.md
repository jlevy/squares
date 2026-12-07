# The Five Remaining Rational Certificates and Degree-70 297-Square Certificate in Issue #1037

**Reviewer** Antigravity (Gemini), isolated Stage 4 mathematical review lane
(`think-36ui`).\
**Date** 7 December 2026.\
**Stage 4 verdict** Accepted for finite unit-square feasibility at all five remaining
rational sides ($n = 204, 210, 264, 295, 297$), for the 200-digit rational certificate
`algebraic/n297.cert`, and for the exact degree-70 algebraic configuration
`algebraic/n297.minpoly.json.gz` over $\mathbb{Q}[t]/(f(t))$, including root isolation,
exact side polynomial identity, bivariate angular equations, and all 40 predeclared
controls.

This review completes the Stage 4 mathematical coverage of
[issue #1037](https://github.com/jlevy/squares/issues/1037), following the earlier
[202- and 263-square review](review-2026-11-22-geiserx-1037-202-263.md) (`T-344`).
Sergio Fernández Rubio (GeiserX) published the underlying packings in
`GeiserX/squares-in-squares` at commit `c00281c2fb4b42a1c7071dc4fd493347cfd5a87b` (CC BY
4.0); Joost de Winter refined and certified them with Evan Daniel’s contact solver,
substituting 66 lower squares at $n = 297$ from Asterios Panoras’s version 17
compilation (`source/rational/n297_origins.json`).

## Verification Summary

| Count | Encoding | 12-place ceiling | Unit squares | Vertex checks | Unordered pairs | Square-edge axis pairs | Sharp controls |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 204 | Rational `.cert` + `.yaml` | 14.802436041462 | 204 | 816 | 20,706 | 274 | 6 / 6 |
| 210 | Rational `.cert` + `.yaml` | 14.971210662216 | 210 | 840 | 21,945 | 204 | 6 / 6 |
| 264 | Rational `.cert` + `.yaml` | 16.772843152678 | 264 | 1,056 | 34,716 | 212 | 6 / 6 |
| 295 | Rational `.cert` + `.yaml` | 17.698042929358 | 295 | 1,180 | 43,365 | 373 | 6 / 6 |
| 297 | Rational `.cert` + `.yaml` | 17.739455512004 | 297 | 1,188 | 43,956 | 299 | 6 / 6 |
| 297 | 200-digit `algebraic/n297.cert` | 17.739455512004 | 297 | 1,188 | 43,956 | 299 | 6 / 6 |
| 297 | Degree-70 `n297.minpoly.json` | 17.739455512004 | 297 | 1,188 | 43,956 | 302 | 4 / 4 |

All five retained rational `.cert.gz` files decompress byte-for-byte identically to
their members inside the pinned attachment `GeiserX_exact.zip` (1,989,212 bytes, SHA-256
`19c069b42d6a6fbe87dd419d358e7b046eadbba20dbaadd7f519faab1152c5e9`). Across all 1,270
rational squares, rebuilding corners from the centre and half-angle tangent $t$ matches
the alternate corner YAML files in exact rational coordinates and exact side.

## Proof Obligations

### Five Rational Certificates and `algebraic/n297.cert`

Each `.cert` row states a centre $(x, y) \in \mathbb{Q}^2$ and a half-angle tangent
$u \in \mathbb{Q}$. The clean-room checker computes $c = (1 - u^2)/(1 + u^2)$ and
$s = 2u/(1 + u^2)$ in exact `Fraction` arithmetic, verifies $c^2 + s^2 = 1$, builds the
four cyclic corners $(p, q, r, s)$, and checks unit edge lengths, perpendicularity, and
opposite-edge equality.
Convexity reduces container inclusion to checking $0 \le v_x, v_y \le S$ for every
vertex. Pairwise interior disjointness over all 164,688 unordered pairs (plus 43,956
pairs for `algebraic/n297.cert`) uses exact weak projection separation on the coordinate
axes and, when those do not separate, on all four edge normals of the two squares.

All five rational certificates pass with positive wall and pair slacks:
$5 \times 10^{-69}$ wall slack and $10^{-68}$ minimum edge separation at 204, 210, 295,
and 297, and $2 \times 10^{-60}$ wall slack with $1.6136 \times 10^{-59}$ minimum edge
separation at 264. The 200-digit `algebraic/n297.cert` also passes completely and sits
$1.773946 \times 10^{-67}$ below `rational/n297.cert`.

### Degree-70 Algebraic Certificate at $n = 297$

For `source/algebraic/n297.minpoly.json.gz`, the checker establishes the field, side,
bivariate equations, and all geometric inequalities over $K = \mathbb{Q}[t]/(f(t))$
without calling any repository verifier or external computer algebra system:

1. **Root isolation.** The degree-70 integer polynomial $f(t)$ changes sign on both
   `field.t_interval` and the strictly nested interval in `n297_dominant_tilt.json`
   ($[-4.10380435271669462509135211 \times 10^{-1}, -4.10380435271669462509135210 \times 10^{-1}]$).
   Applying exact integer Möbius transformations $t = (a + bu)/(1 + u)$ yields exactly
   **1 Descartes sign variation** on both intervals, proving $t$ is a unique simple real
   root. The degree-70 side polynomial $P_S(S)$ (`n297_side_polynomial.json`) likewise
   changes sign and has exactly **1 Möbius-Descartes sign variation** on `S.interval`.
2. **Exact algebraic identities.** In $\mathbb{Q}[t]/(f(t))$, exact polynomial
   arithmetic confirms
   $$S_{\text{in }K}(t) \cdot (t^2 + 2t - 1) \equiv 7t^2 + 28t - 19 \pmod{f(t)},$$ and
   exact polynomial division confirms
   $$f(t) \mid (t^2 + 2t - 1)^{70} P_S\negthinspace\left(\frac{7t^2 + 28t - 19}{t^2 + 2t - 1}\right).$$
   Both bivariate angular equations in `n297.bivariate.json.gz` vanish identically
   modulo $f(t)$ when evaluated at $(t_1, t_2) = (t, u_2(t))$.
3. **Certified ordering.** Refining $t$ by exact integer Horner bisection to a certified
   1024-bit dyadic interval ($> 308$ decimal digits) places $S_{\text{alg}}(297)$
   strictly inside `S.interval` and strictly below both rational certificates:
   $$S_{\text{alg}}(297) < S(\text{algebraic/n297.cert}) < S(\text{rational/n297.cert}),$$
   with gaps of $1.773946 \times 10^{-189}$ and $1.773946 \times 10^{-67}$,
   respectively.
4. **Complete geometry over $K$.** The 297 squares have 22 distinct half-angle tangents
   (181 axis-aligned $u = 0$, 50 with $u = +t$, 42 with $u = -t$, 6 with the degree-70
   tilt $u = u_2(t)$, and 18 free squares with rational $u$; all rows have $m = 0$).
   Representing $(\cos\theta, \sin\theta) = ((1-u^2)/D, 2u/D)$ with $D = 1 + u^2 > 0$
   avoids polynomial inversion in $K$ while checking
   $(1-u^2)^2 + (2u)^2 \equiv D^2 \pmod{f(t)}$ for every orientation.
   Outward-rounded 1024-bit dyadic intervals certify every strict inequality, and every
   boundary contact where an interval straddles zero is proved identically zero modulo
   $f(t)$ after clearing the strictly positive denominators $D$:
   - **Wall containment (1,188 vertices, 4,752 bounds):** 4,638 strict inequalities and
     114 exact polynomial-zero wall contacts.
   - **Pairwise separation (43,956 pairs):** 43,166 strict coordinate-axis separations,
     488 exact-contact coordinate-axis separations, 98 strict square-edge separations,
     and 204 exact-contact square-edge separations.

## Comparison Against Standing Houses and Report Order

Exact first-contact comparisons (`devtools.contraction_margin --no-routes`) establish
that every one of the five certificates improves strictly beyond its predecessor’s
uniform contraction margin (satisfying option D, `think-b0w5`):

| Count | Reference house | Predecessor margin | Gain below predecessor | Gain / margin | Standing disposition |
| ---: | --- | ---: | ---: | ---: | --- |
| 204 | `T-306` ($14.8026468431066121$) | $1.546 \times 10^{-10}$ | $2.108016 \times 10^{-4}$ | $1.363 \times 10^{6}$ | Adopt as new house (`T-370`) |
| 210 | `T-317` ($14.9712146015881915$) | $2.995 \times 10^{-27}$ | $3.939373 \times 10^{-6}$ | $1.315 \times 10^{21}$ | Adopt as new house (`T-370`) |
| 264 | `T-308` (pre-18 Nov, $16.7738075980019989$) | $1.893 \times 10^{-11}$ | $9.644453 \times 10^{-4}$ | $5.095 \times 10^{7}$ | Historical superseded (`T-343` / `T-346` lower) |
| 295 | `T-324` ($17.6981150186993945$) | $2.966 \times 10^{-19}$ | $7.208934 \times 10^{-5}$ | $2.430 \times 10^{14}$ | Adopt as new house (`T-370`) |
| 297 | `T-299` ($17.7394555582889518$) | $1.824 \times 10^{-59}$ | $4.628543 \times 10^{-8}$ | $2.538 \times 10^{51}$ | Adopt as new house (`T-370`) |

At $n = 264$, issue #1037 arrived on 18 November 2026 and beat `T-308` (16 November) in
report order; Doğa Özden’s `T-343` (23 November) and Kaelan Yim’s `T-346` (1 December,
$16.7721683050355246$) later beat #1037 by $6.748 \times 10^{-4}$. Therefore `T-370`
records $n = 264$ as a historical superseded bound without displacing `T-346`.

## Findings and Clarifications

- **Note, 297-square hybrid origin.** `source/rational/n297_origins.json` records that
  66 squares in the lower portion of the 297-square packing were donated from Asterios
  Panoras’s version 17 compilation before relaxation with Evan Daniel’s solver.
  Credit preserves Sergio Fernández Rubio (GeiserX) as the primary packing source,
  Asterios Panoras’s compilation for the documented 66-square donor portion, and Joost
  de Winter for the hybrid tightening and exact certificates.
- **Note, nested tilt intervals.** `n297_dominant_tilt.json` gives a narrower isolating
  interval (width $10^{-27}$) strictly nested inside `n297.minpoly.json`’s
  `field.t_interval` (width $2 \times 10^{-25}$); both uniquely isolate the same
  degree-70 root $t$.
- **Note, house representation at 297.** Both the rational certificate
  (`source/rational/n297.cert.gz`, already replayed on both maintained exact routes in
  `receipts/native-rational.json.xz`) and the degree-70 algebraic certificate
  (`source/algebraic/n297.minpoly.json.gz`, $1.774 \times 10^{-67}$ smaller) are
  retained and verified.
  The adopted known-best house file at $n = 297$ uses the rational certificate so
  routine repository tooling, regularization, and CI checks remain fast and within
  per-blob storage ceilings, while the degree-70 realization is retained and recorded
  beside it under `T-370`.
- **Scope limits.** This review verifies finite geometric feasibility, algebraic root
  isolation, exact polynomial identities, and predecessor comparisons.
  Global optimality, local optimality, and contact-system rigidity are outside its
  scope.

## Independence and Controls

The clean-room verifier (`verify_five_and_alg297.py.txt`) was written from scratch from
the mathematical geometry and raw data schema using Python 3.14 standard library modules
(`fractions`, `gzip`, `hashlib`, `json`, `math`, `zipfile`) plus PyYAML’s
duplicate-key-rejecting safe loader.
It imports no `sqpack` or `devtools` modules and was written without reading any
producer verification script inside `GeiserX_exact/rational/verification/` or
`GeiserX_exact/algebraic/verification/`. Producer tooling used OpenAI GPT-6.2 Sol and
Anthropic Claude; this reviewer ran on Gemini (Google), so there is zero system-family
overlap with the producer.

All 40 predeclared controls behaved as specified:

- For each of the five rational certificates and `algebraic/n297.cert` (36 controls):
  exact measured maximum vertex coordinate accepted; box shrunk by $10^{-90}$ rejected
  on the binding vertex; duplicate square ($n-1$ copied from $0$) rejected on pair
  $(0, n-1)$; square $0$ shifted by $+S$ rejected on containment; exact edge-touching
  pair accepted while $10^{-90}$ inward shift rejected; and tightest edge-separated pair
  in each packing rejected when shifted inward by its exact gap plus $10^{-90}$.
- For the degree-70 algebraic configuration (4 controls): shrinking $S$ by $10^{-90}$
  rejected at square $0$ vertex $2$ ($y = S$); duplicate square $0$ rejected; shifting
  square $0$ by $+S$ rejected on containment; and shifting touching pair $(0, 1)$ inward
  by $10^{-90}$ along its contact normal rejected.

## Reproduction and Custody

Run with CPython 3.14.7 and PyYAML against the pinned external attachment
`GeiserX_exact.zip`
(`19c069b42d6a6fbe87dd419d358e7b046eadbba20dbaadd7f519faab1152c5e9`):

```bash
python -B packing/resources/web/geiserx-exact-1037-2026-11-22/review/verify_five_and_alg297.py.txt \
  /absolute/path/to/GeiserX_exact.zip \
  packing/resources/web/geiserx-exact-1037-2026-11-22
```

The run completed in 31.184 seconds wall time (15.713 seconds for the full degree-70
algebraic proof and controls) and exited zero.
[Clean-room checker](../../../packing/resources/web/geiserx-exact-1037-2026-11-22/review/verify_five_and_alg297.py.txt),
[clean-room receipt](../../../packing/resources/web/geiserx-exact-1037-2026-11-22/review/verification-five-and-alg297.json),
[source packet](../../../packing/resources/web/geiserx-exact-1037-2026-11-22/README.md).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
