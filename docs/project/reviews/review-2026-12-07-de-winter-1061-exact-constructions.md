# De Winter’s Exact Algebraic Realizations for Eleven Constructions and Three Side Identities (#1061): Stage 4 Mathematical Review

**Date:** 2026-12-07. **Subject:** GitHub issue
[#1061](https://github.com/jlevy/squares/issues/1061) (bead `think-l9fk`): Joost de
Winter’s archive `algebraic-12.zip` (SHA-256
`3511b3144994bb32a52364c9728a807a7b0a8adec36345955173203c9845cc8b`), supplying exact
number-field realizations for eleven existing constructions at
$n \in \{109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295\}$ (plus $n = 259$
retained solely as a dependency) and three exact identities between construction sides:
$L_{199} = L_{172} + 1$, $L_{268} = L_{129} + 5$, and $L_{292} = L_{259} + 1$.

**Reviewed at:** `main` commit `2e24d0d3bd`; retained source packet
[`packing/resources/web/de-winter-1060-1063-2026-11-21/`](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/README.md).

**Reviewer:** Gemini (AI review), blind stage 4 review lane (`import-1061`,
`think-l9fk`). The reviewer read only the retained `.minpoly.json.gz` mathematical data
files and `acquisition.json`, wrote and executed a clean-room exact number-field
verifier with zero imports from `sqpack` or `devtools` (and without reading any producer
verification script), and then ran a separate comparison script against `main`’s
standing houses and `#1037`’s retained `n295.cert.gz`. All review programs and receipts
are kept in
[`packing/resources/web/de-winter-1061-review-2026-12-07/`](../../../packing/resources/web/de-winter-1061-review-2026-12-07/README.md).
This review is not a human oversight record.

## Summary for the Author

**Verdict: accepted with scope and coordination notes (F1–F6).** No mathematical defect
blocks any of the eleven exact realizations or any of the three side identities.

- **All ten low-degree realizations (`129, 172, 175, 199, 237, 262, 268, 269, 292, 295`,
  degrees 5–12) plus dependency-only `259` — accepted.** Clean-room exact
  $\mathbb{Q}[t]/(f)$ verification confirms primitive irreducibility over $\mathbb{Q}$
  via modular prime certificates for every field polynomial `field.f` and side minimal
  polynomial `S.poly`, unique real root isolation on both `t_interval` and `S.interval`,
  exact composition `S.poly(S.in_K) == 0 mod f`, exact unit norms
  $\cos^2\theta + \sin^2\theta \equiv 1 \pmod{f}$ for every orientation, all $4n$ wall
  inequalities, and all $\binom{n}{2}$ unordered pairs with zero tolerance and no
  distance filter, proving every wall contact and every pair contact identically zero
  modulo $f$. All 55 whole-configuration negative controls on these eleven counts (five
  per count on the full $n$-square layouts, replacing the earlier two-square slice
  controls) were rejected.
- **Degree-44 `n = 109` exact realization — accepted (previously open geometry now fully
  decided).** Reading `n109.minpoly.json.gz` (3,928,389 B compressed / 10,381,491 B
  uncompressed) directly bypasses the maintained reader’s 8,000,000-byte ceiling.
  Both degree-44 polynomials `field.f` and `S.poly` are primitive and proved irreducible
  over $\mathbb{Q}$ modulo $p = 743$. Exact rational endpoint evaluation plus a
  first-order centered-Taylor derivative enclosure resolves the naive-Horner interval
  cancellation that made the November check on the advertised `S.interval` inconclusive,
  proving a unique real root in both `t_interval` and `S.interval` and exact identity
  `S.poly(S.in_K) == 0 mod f_44`. Full zero-tolerance $\mathbb{Q}[t]/(f_{44})$ geometry
  confirms all 109 unit squares (`11` distinct orientations, `m = 0`), all 436 wall
  inequalities (`401` strictly positive, `35` identically zero mod $f_{44}$, `0`
  violations), and all 5,886 unordered pairs (`5,595` separated by coordinate axes, `64`
  by square-edge axes, `227` identically zero mod $f_{44}$, `0` overlaps), with all five
  whole-configuration negative controls rejected, in 20.48 s.
- **Three exact construction-side identities — accepted.** Shifted primitive minimal
  polynomials match coefficient for coefficient, and each shifted refined root interval
  lies strictly inside the larger count’s unique-root isolating bracket and overlaps its
  refined root (with wrong-shift and $10^{-30}$ perturbation controls rejected):
  - $L_{199} = L_{172} + 1$ (degree 5, irreducible mod 17; identical field polynomial).
  - $L_{268} = L_{129} + 5$ (degree 7, irreducible mod 3; distinct isomorphic field
    generators, identical shifted side minimal polynomial).
  - $L_{292} = L_{259} + 1$ (degree 5, irreducible mod 3; distinct isomorphic field
    generators, identical shifted side minimal polynomial; `259` kept dependency-only).
    As stated by the author, these are exact identities between the sides of the named
    constructions, not claims about global optima $s(n)$.
- **Pose identity, credit preservation, and `#1037` coordination at `n = 295`.** Optimal
  $D_4$ nearest-center correspondence is bijective (`one_to_one = true`) against
  `main`’s standing registered house for every count except `n = 295`, where `main`
  still holds Mishapolk’s `#1009` layout (`17.698115018700`) pending `#1037`. Comparing
  `n295.minpoly.json.gz` against `#1037`’s retained GeiserX rational certificate
  (`geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz`) proves a bijective
  match within $4.28 \times 10^{-14}$ (max turn $5.68 \times 10^{-14\,\circ}$) and
  resolves `think-l9fk`’s open gain question: the exact degree-12 algebraic side lies
  strictly below `#1037`’s rational certificate by **$1.769804293 \times 10^{-67}$** (no
  12-place display change).
  All standing layout credits stay unchanged, with `295` ordered after `#1037` (18
  November → 21 November) and credited to Sergio Fernández Rubio (GeiserX) for the
  layout and Joost de Winter (with Evan Daniel’s tools) for the exact degree-12
  realization.
- **Custody, OR-18, and significance.** All twelve retained `.minpoly.json.gz` files
  match `acquisition.json` SHA-256 digests byte for byte; no bulk source files are added
  by this review. Significance is **S2** (exact algebraic endpoint characterizations and
  construction-side identities for eleven existing layouts; no new layout or optimality
  claim, and no standing rational house is replaced).

## Count-by-Count Audit Summary

All eleven requested counts (plus dependency-only `259`) realize existing designs; no
new packing layout is claimed.

| n | Deg | Irred $p$ | Exact algebraic side | Walls (`strict` + `mod f`) | Pairs (`coord` + `edge` + `mod f`) | Below `main` house | $D_4$ pose match | Controls |
| ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| 109 | 44 | 743 | `10.949289580943353642…` | `401 + 35` | `5595 + 64 + 227` | $2.0257 \times 10^{-12}$ | 1:1 (`2.56e-2`, Samanyu-dev) | 5/5 |
| 129 | 7 | 3 | `11.870013850404464344…` | `484 + 32` | `7900 + 44 + 312` | $1.1870 \times 10^{-39}$ | 1:1 (`5.30e-4`, Ostashev et al.) | 5/5 |
| 172 | 5 | 17 | `13.614689853283580575…` | `649 + 39` | `14322 + 56 + 328` | $1.5615 \times 10^{-319}$ | 1:1 (`1.42e-8`, Daniel et al.) | 5/5 |
| 175 | 9 | 7 | `13.764050051543175143…` | `661 + 39` | `14838 + 98 + 289` | $1.3764 \times 10^{-19}$ | 1:1 (`8.24e-2`, Daniel) | 5/5 |
| 199 | 5 | 17 | `14.614689853283580575…` | `753 + 43` | `19251 + 56 + 394` | $1.3615 \times 10^{-99}$ | 1:1 (`2.10e-4`, Daniel et al.) | 5/5 |
| 237 | 6 | 23 | `15.893805580569138097…` | `926 + 22` | `27634 + 140 + 192` | $3.4361 \times 10^{-12}$ | 1:1 (`1.44e-4`, Özden) | 5/5 |
| 259* | 5 | 3 | `16.590016439229989562…` | `1012 + 24` | `32995 + 191 + 225` | $3.1517 \times 10^{-62}$ | 1:1 (`4.71e-5`, GeiserX/de Winter) | 5/5 |
| 262 | 7 | 19 | `16.698115018699394428…` | `1007 + 41` | `33692 + 145 + 354` | $3.3402 \times 10^{-27}$ | 1:1 (`3.26e-14`, de Winter/Mishapolk) | 5/5 |
| 268 | 7 | 3 | `16.870013850404464344…` | `1021 + 51` | `35013 + 72 + 693` | $2.1927 \times 10^{-53}$ | 1:1 (`1.41e-4`, de Winter) | 5/5 |
| 269 | 7 | 47 | `16.889730073592273933…` | `1026 + 50` | `35264 + 59 + 723` | $3.3628 \times 10^{-12}$ | 1:1 (`4.98e-2`, Özden) | 5/5 |
| 292 | 5 | 3 | `17.590016439229989562…` | `1149 + 19` | `42012 + 305 + 169` | $1.0266 \times 10^{-13}$ | 1:1 (`2.56e-4`, de Winter/Mishapolk) | 5/5 |
| 295 | 12 | 47 | `17.698042929357037046…` | `1161 + 19` | `42884 + 322 + 159` | $1.7698 \times 10^{-67}$ vs `#1037` | 1:1 (`4.28e-14`, GeiserX `#1037`) | 5/5 |

\* `n = 259` is verified as a dependency for the identity $L_{292} = L_{259} + 1$ and is
excluded from `T-371`’s scope per `#1061` and `think-l9fk`.

## Mathematical Methodology and Verification Details

### Exact Number-Field Algebra and Root Isolation

`cleanroom_exact_1061.py` parses each retained `.minpoly.json.gz` directly from its
gzipped bytes (verifying SHA-256 against `acquisition.json` first) and works over the
field $K = \mathbb{Q}[t]/(f(t))$ represented as common-denominator integer polynomials
$(\sum_{k=0}^{d-1} c_k t^k) / D$ with $c_k, D \in \mathbb{Z}$, $D > 0$, and
$\gcd(D, c_0, \dots, c_{d-1}) = 1$:

1. **Synthetic self-tests.** Nine exact tests in $\mathbb{Q}(\sqrt{2})$ pass before any
   submission file is touched: irreducibility of $t^2 - 2$ and rejection of reducible
   $t^2 - 1$, root isolation on $[1, 2]$ and rejection on $[2, 3]$, exact Weierstrass
   $\pi/4$ orientation at $u = \sqrt{2} - 1$, exact two-square corner contact accepted
   (4 exact wall contacts, 1 exact pair contact), $10^{-30}$ overlap rejected, and exact
   shifted-polynomial identity vs wrong-shift rejection.
2. **Primitivity and irreducibility over $\mathbb{Q}$.** Every `field.f` and `S.poly`
   across all twelve files is verified primitive ($\gcd = 1$) and irreducible modulo a
   prime $p$ not dividing its leading coefficient
   (`sympy.polys.galoistools.gf_irreducible_p`), certifying irreducibility over
   $\mathbb{Q}$ by Gauss’s lemma (`p = 743` for degree-44 `n = 109`; `p` in
   $\{3, 7, 17, 19, 23, 47\}$ for the eleven degree 5–12 files).
3. **Unique real root isolation and refinement.** Exact pure-integer Horner evaluation
   confirms strict opposite signs at the rational endpoints of `field.t_interval` and
   `S.interval`. Outward-rounded 1,200-bit `mpmath.iv` derivative evaluation proves
   strict constant sign of $f'(t)$ on `field.t_interval` and $P_S'(S)$ on `S.interval`.
   For degree-44 `n = 109`, naive interval Horner on the coarse `S.interval` (width
   $2 \times 10^{-30}$) suffered severe cancellation (`[-1.53e34, +1.53e34]`), which
   explains why the earlier November derivative check was inconclusive; first-order
   centered Taylor enclosure $P_S'(x) \in P_S'(m) + P_S''([a, b])[-h, h]$ resolves it
   cleanly (`centered-taylor-1`, proving $P_S' > 0$ on the entire advertised interval).
   Exact rational bisection then refines every `t_interval` and `S.interval` to width
   $< 2^{-420} < 3.7 \times 10^{-127}$.
4. **Exact side-polynomial identity.** Exact Horner evaluation in $\mathbb{Q}[t]/(f)$
   proves `S.poly(S.in_K) == 0 mod f` for all twelve counts, and 600-bit outward-rounded
   evaluation confirms `S.in_K(t_refined)` lies strictly inside `S.interval` and
   overlaps the refined root of `S.poly`.

### Full Zero-Tolerance Geometry and Whole-Configuration Controls

For each square $i$ with half-angle tangent $u_i \in K$ and quarter-turn $m_i$ (`m = 0`
for every square in all twelve files), `cleanroom_exact_1061.py` verifies
$1 + u_i^2 > 0$ in outward-rounded intervals, computes the exact multiplicative inverse
$(1 + u_i^2)^{-1} \in K$ (checking $(1 + u_i^2)(1 + u_i^2)^{-1} \equiv 1 \pmod{f}$),
forms $\cos\theta_i = (1 - u_i^2)/(1 + u_i^2)$ and $\sin\theta_i = 2u_i/(1 + u_i^2)$,
and checks $\cos^2\theta_i + \sin^2\theta_i \equiv 1 \pmod{f}$ explicitly for every
distinct orientation.

- **Walls ($4n$ inequalities).** All four corners of every square are enclosed in
  500-bit outward-rounded `mpmath.iv`. Every non-contact wall is proved strictly
  positive; every straddling corner margin is computed exactly in $\mathbb{Q}[t]/(f)$
  and proved **identically zero modulo $f$**. Zero wall violations occur across all
  twelve files.
- **Unordered pairs (all $\binom{n}{2}$ pairs, no distance filter).** Every pair
  $(i, j)$ with $0 \le i < j < n$ is tested unconditionally.
  Pairs with disjoint outward-rounded coordinate bounding boxes are rigorously separated
  along $(1, 0)$ or $(0, 1)$; remaining pairs are tested along all four square-edge axes
  $\{e_{i,1}, e_{i,2}, e_{j,1}, e_{j,2}\}$ via outward-rounded 4-corner projections
  escalated from 90-bit to 500-bit `mpmath.iv`. For every straddling contact pair, all
  16 exact corner-projection differences in $\mathbb{Q}[t]/(f)$ along the separating
  axis are checked, proving every contact **identically zero modulo $f$** and every
  other corner difference strictly positive.
  Zero overlaps occur across all twelve files.
- **Sixty whole-configuration negative controls (5 per count × 12 counts).** Earlier
  maintained replays in November tested only two-square slices.
  Here, every negative control mutates the **complete $n$-square exact configuration**
  and passes it through the same exact verifier:
  1. `side_shrunk_1e-30`: $S \mapsto S - 10^{-30}$ (12/12 rejected on wall violation).
  2. `duplicate_square`: square 1 replaced by square 0 (12/12 rejected on overlap
     `(0, 1)`).
  3. `outside_wall_1e-30`: an exact wall-contact square shifted $10^{-30}$ past its wall
     (12/12 rejected on wall violation).
  4. `contact_pair_overlap_1e-30`: an exact contacting pair `(i, j)` with square `j`
     shifted $10^{-30}$ toward square `i` (12/12 rejected on pair overlap).
  5. `reversed_tilt_sense`: $\sin\theta \mapsto -\sin\theta$ for all tilted squares
     (12/12 rejected on overlap or wall violation).

### Exact Construction-Side Identities

`verify_relations` in `cleanroom_exact_1061.py` verifies all three claimed identities
(`out/cleanroom-relations-receipt.json`):

| Identity | Degree | Shifted $P_{S_1}(X - \Delta) = P_{S_2}(X)$ | Shifted refined root inside unique $S_2$ bracket | Same `field.f` | Controls (`\Delta+1`, `+1e-30`) |
| --- | ---: | --- | --- | --- | --- |
| $L_{199} = L_{172} + 1$ | 5 | exact match | yes (overlaps refined $S_{199}$) | yes | 2/2 rejected |
| $L_{268} = L_{129} + 5$ | 7 | exact match | yes (overlaps refined $S_{268}$) | no (isomorphic) | 2/2 rejected |
| $L_{292} = L_{259} + 1$ | 5 | exact match | yes (overlaps refined $S_{292}$) | no (isomorphic) | 2/2 rejected |

Because $P_{S_2}$ is irreducible over $\mathbb{Q}$ and has a unique real root in
`S2.interval`, equality of the primitive shifted polynomial
$P_{S_1}(X - \Delta) = P_{S_2}(X)$ together with containment of
$[S_{1,\text{lo}} + \Delta, S_{1,\text{hi}} + \Delta]$ inside `S2.interval` proves
$L_{n_2} = L_{n_1} + \Delta$ as an exact identity of algebraic numbers.
Notice that $n = 129$ and $n = 268$ (and likewise $n = 259$ and $n = 292$) use distinct
primitive elements of the same degree-7 (resp.
degree-5) number field, so the side polynomials match after translation even though the
stored generator polynomials `field.f` differ.

### Standing-House Comparisons and `n = 295` / `#1037` Coordination

`compare_standing_houses.py` (`out/standing-comparison-receipt.json`) refines every side
root until strictly separated from `main`’s standing rational bound (requiring 1,000-bit
refinement at `n = 172`, where de Winter’s standing rational house from 10 November sits
only $1.5615 \times 10^{-319}$ above the exact degree-5 root) and computes optimal $D_4$
pose correspondences:

- At `109, 129, 172, 175, 199, 237, 262, 268, 269, 292` (and dependency `259`), the
  exact algebraic side lies strictly below `main`’s standing rational house (by
  $1.56 \times 10^{-319}$ at `172` up to $3.44 \times 10^{-12}$ at `237`), and the $D_4$
  nearest-center map is bijective (`one_to_one = true`) across all $n$ squares.
  Larger moves up to $0.082$ (`175`), $0.050$ (`269`), and $0.026$ (`109`) reflect
  unconstrained rattler/free-square drift or precision relaxation within the same
  contact topology.
- At `n = 295`, `n295.minpoly.json.gz` does not match `main`’s Mishapolk layout (which
  precedes `#1037` on `main`), and instead matches `#1037`’s retained GeiserX rational
  certificate (`geiserx-exact-1037-2026-11-22/source/rational/n295.cert.gz`) bijectively
  within $4.28 \times 10^{-14}$ (non-free max move $3.22 \times 10^{-14}$, max turn
  $5.68 \times 10^{-14\,\circ}$), with exact degree-12 side
  $1.769804293 \times 10^{-67}$ strictly below `#1037`’s rational certificate.

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F1 | note | `algebraic/n109/n109.minpoly.json.gz` | Full degree-44 exact $\mathbb{Q}[t]/(f_{44})$ geometry (109 squares, 436 walls, 5,886 pairs, 35 wall and 227 pair exact mod-$f_{44}$ contacts, 5/5 whole-config controls) verified in 20.48 s; centered-Taylor derivative enclosure resolves the earlier naive-Horner interval cancellation on `S.interval`. |
| F2 | note | all 10 low-degree counts (`129..295`) | Full exact $\mathbb{Q}[t]/(f)$ geometry, modular prime irreducibility certificates (`p` in $\{3, 7, 17, 19, 23, 47\}$), exact mod-$f$ zero contacts, and 50/50 whole-configuration negative controls verified (closing the two-square slice control gap from November triage). |
| F3 | note | `L199 = L172 + 1`, `L268 = L129 + 5`, `L292 = L259 + 1` | All three construction-side identities proved by exact shifted primitive minimal polynomial equality and unique-root isolating bracket containment; identities concern named constructions, not optimal $s(n)$. |
| F4 | note (scope) | `algebraic/n259/n259.minpoly.json.gz` | Verified in full as the dependency of $L_{292} = L_{259} + 1$; excluded from `T-371`’s scope per `#1061` and `think-l9fk` (`#1040`/`#1047` own `259` intake). |
| F5 | note (coordination) | `algebraic/n295/n295.minpoly.json.gz` vs `#1037` | Matches GeiserX’s `#1037` layout bijectively within $4.28 \times 10^{-14}$ and lies $1.7698 \times 10^{-67}$ strictly below `#1037`’s retained `n295.cert.gz`, settling `think-l9fk`’s open gain question; ordered after `#1037` (18 Nov → 21 Nov) preserving GeiserX credit. |
| F6 | note (records) | standing houses and custody | All 12 retained `.minpoly.json.gz` files match `acquisition.json` SHA-256 digests; `T-371` registers as `kind: exact-side` (`V3/C3`, `S2`) without replacing any standing rational house (`packing/witnesses/known-best/n-*.yaml`). |

## What the Checkers Share and Trust Boundary

- **System family.** Issue `#1061` submits algebraic constructions computed by Joost de
  Winter using Evan Daniel’s contact solver and number-field reconstruction tooling.
  This review was written by a Gemini agent using a clean-room Python verifier with zero
  imports from `sqpack`, `devtools`, or any producer script.
- **Computational trust boundary.** CPython 3.14.7 (`packing/.venv/bin/python3`),
  `gmpy2 2.3.1`, `mpmath 1.3.0` (`mpmath.iv` outward-rounded interval arithmetic),
  `sympy 1.14.0` (`gf_irreducible_p` and `Poly.gcdex` with explicit clean-room
  post-verification `a * a^-1 == 1 mod f`), and PyYAML 6.0.3 (in
  `compare_standing_houses.py` only).
  This is an exact computational verification, not a proof-assistant formalization or
  human oversight record.

## Significance

**S2 confirmed.** Issue `#1061` claims no new packing layouts and no optimality proofs;
it supplies exact irreducible number-field realizations (degrees 5–12 and degree 44 at
`n = 109`) closing prior rational precision gaps across eleven existing designs,
together with three exact algebraic identities linking construction sides
($L_{199} = L_{172} + 1$, $L_{268} = L_{129} + 5$, $L_{292} = L_{259} + 1$).

## What I Ran

All runs used CPython 3.14.7 (`packing/.venv/bin/python3 -B`) on macOS with `TMPDIR` on
external storage. Programs and receipts live in
[`packing/resources/web/de-winter-1061-review-2026-12-07/`](../../../packing/resources/web/de-winter-1061-review-2026-12-07/README.md).

| Program | Receipt(s) | Outcome | Wall time |
| --- | --- | --- | ---: |
| `cleanroom_exact_1061.py` | `out/cleanroom-exact-1061-receipt.json`, `out/cleanroom-relations-receipt.json` | 9/9 self-tests; all 12 SHA-256 digests match; all 24 minimal polynomials proved primitive and irreducible mod $p$; all 12 full exact $\mathbb{Q}[t]/(f)$ geometries accepted (including degree-44 `n = 109`: 35 wall / 227 pair exact mod-$f_{44}$ contacts); 60/60 whole-config controls rejected; 3/3 construction-side identities proved with 6/6 shift controls rejected | 30.9 s |
| `compare_standing_houses.py` | `out/standing-comparison-receipt.json` | All 12 exact algebraic sides strictly below standing houses (`1.56e-319` at `172` to `3.44e-12` at `237`; `2.0257e-12` at `109`); 11/11 `main` bijective $D_4$ pose matches (and `n = 295` bijective within `4.28e-14` of `#1037` GeiserX `n295.cert.gz`, `1.7698e-67` strictly below `#1037`) | 7.6 s |

## Verdict

**Accepted (V3/C3, S2) with scope and coordination notes (F1–F6).** Every exact
algebraic realization across all eleven requested counts
(`109, 129, 172, 175, 199, 237, 262, 268, 269, 292, 295`, including the previously
undecided degree-44 `n = 109` full geometry) and dependency-only `259`, together with
all three construction-side identities (`L199 = L172 + 1`, `L268 = L129 + 5`,
`L292 = L259 + 1`), is independently verified in exact $\mathbb{Q}[t]/(f)$ arithmetic
with zero tolerance, no distance filter, and 60/60 whole-configuration negative controls
refused.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
