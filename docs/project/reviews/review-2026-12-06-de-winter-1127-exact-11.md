# De Winter’s Exact Sides for Eleven Existing Packings and n = 261 Local Optimality (#1127 Part 1): Stage 4 Mathematical Review

**Date:** 2026-12-06. **Subjects:** Part 1 of GitHub issue
[#1127](https://github.com/jlevy/squares/issues/1127) (bead `think-rtz9`): Joost de
Winter’s archive `attachments/exact-sides-11.zip` (five inner ZIPs covering eleven
existing designs at $n \in \{55, 71, 83, 84, 86, 206, 227, 234, 235, 236, 261\}$ and a
finite-neighborhood local-optimality proof for Ryan Xu’s 261-square layout), pinned at
[JoostdeWinter/square-packing@f077f877](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments).
Part 2 ($n = 264$) is reviewed separately in
[`review-2026-12-06-de-winter-1127-n264.md`](review-2026-12-06-de-winter-1127-n264.md).

**Reviewed at:** `main` commit `a04e660ea7`; upstream pin
`f077f8770257bf3c6e0a313f656aefa1449df6e9`.

**Reviewer:** Gemini (AI review), strong tier at medium reasoning, Wave 2 Lane F
(`r1127-exact11-1206`), separately prompted.
The reviewer read the pinned archive’s READMEs, licences, and raw mathematical data
files as data, wrote and executed clean-room exact and outward-rounded interval checkers
before running any maintained repository verifier, and did not read or execute any
producer verification script or `local-optimality/independent-review.md`. All review
programs and receipts are kept in
[`packing/resources/web/de-winter-1127-exact11-review-2026-12-06/`](../../../packing/resources/web/de-winter-1127-exact11-review-2026-12-06/README.md).
This review is not a human oversight record.

## Summary for the Author

**Verdict: accepted with minor findings (F3, F4, F5) and scope notes.** No mathematical
defect blocks the core claims.

- **Exact quadratic realizations (`234` and `261`) — accepted.** Clean-room exact
  $\mathbb{Q}(\sqrt{7})$ and $\mathbb{Q}(\sqrt{337})$ checks confirm all unit squares,
  all wall inequalities, and all unordered pairs with zero tolerance and no distance
  filter, with all sharp negative controls rejected:
  - `n = 234` (`n234.json`): exact side
    $(29 + \sqrt{7})/2 = 15.82287565553229529525\ldots$ (198 upright, 36 tilted; 59 wall
    contacts; 735 pair contacts; closes `main` T-101’s exact $1.582288 \times 10^{-19}$
    rational gap).
  - `n = 261` (`n261.minpoly.json`, `n261-exact.yaml`, and `n261-rational.yaml`): exact
    side $(15 + \sqrt{337})/2 = 16.67877987534290964925\ldots$ (156 upright, 105 tilted;
    60 wall contacts; 685 pair contacts; $1.656894 \times 10^{-16}$ below `main` T-174;
    `n261-rational.yaml` sits $1.5084 \times 10^{-45}$ above the quadratic side).
- **`n = 261` local-optimality proof — accepted.** This is an explicit
  finite-neighborhood geometric lower-bound proof using four 26-square diagonal-chord
  and corner-bank obstructions (not an infinitesimal KKT dual-multiplier proof).
  Because each obstruction leaves the remaining 235 tiles (including all flat/rattler
  squares) unconstrained or even deleted, rattlers cannot defeat it.
  Our independent 200-bit outward-rounded interval audit confirms all four elementary
  radii (`1/70`, `1/200`, `1/40`, `1/25`), all four sharpened radii (`1/60`, `1/136`,
  `1/32`, `1/20`), the 261-tile anchor-pair census (`25` pairs, `13` axis-matching, `4`
  crossing), and all union and two-tile hitting-set claims (72 tiles across paths 0, 2,
  3; 92 tiles across all four; 144 and 12 hitting sets).
  It proves local optimality of $S_0 = (15 + \sqrt{337})/2$ for Xu’s layout, not global
  optimality.
- **Exact number-field realizations (`206`, `235`) and degree-110 side polynomial
  (`236`) — accepted.** At `206` (degree 56, irreducible mod 29) and `235` (degree 83,
  irreducible mod 113, matching `n-235.md`’s Ellsworth–Cantrell polynomial), clean-room
  exact $\mathbb{Q}[t]/(f)$ arithmetic verifies every unit norm, every non-contact
  separation, and exact zero mod $f$ for every contact wall and contact pair, plus sharp
  negative controls. At `236`, both degree-110 minimal polynomials are proved irreducible
  mod 11 and `angle-field-map.json` satisfies all three multivariate contact equations
  identically modulo $f_{110}$.
- **Multivariate Krawczyk systems (`55, 71, 84, 86, 206, 227, 236`) and `83` — accepted
  within stated scope.** Clean-room 700-bit outward-rounded Krawczyk checks confirm
  unique nonsingular roots for all eight multivariate systems (with shifted-box negative
  controls rejected), strict side reduction below `main`, zero interval overlaps, and
  independent curvature $d^2 S / dt_6^2 = 0.33918660925\ldots > 0$ at `55`. Both
  `n = 86` archives isolate overlapping side intervals to >140 decimal places.
  At `83`, Chang’s degree-672 polynomial matches every invariant and endpoint sign of
  `main`’s Kingbird receipt and changes sign on the narrower $10^{-102}$ interval.
- **Minor findings (F3, F4, F5).**
  1. **`n234-witness.yaml` fails `Witness/v2` verification on three schema defects
     (F3):** it omits `witness.schema.yaml`, omits the required `certificate:` block,
     and encodes `minimal_polynomial: ['-7', '0', '1']` in ascending order rather than
     `Witness/v2`’s descending order `['1', '0', '-7']` (which makes
     `sqpack.witness.exact_verify` fail with
     `FieldPreconditionError: isolating interval must contain exactly one real root;
     found 0`). `n234.json` is mathematically valid, and fixing those three metadata
     items makes `sqpack.witness.exact_verify` pass with 735 touching pairs.
  2. **`n86.cert` is worse than `main`’s standing house (F4):** `n86.cert` is a valid
     rational packing, but its side exceeds `main`’s `n-086.md` verified bound by
     $9.8205 \times 10^{-82}$ (`within_margin = True`). Only the isolated algebraic side
     in `n86/system.json` and `attained/86/coordinates.json` lies below `main` (by
     $7.8963 \times 10^{-95}$).
  3. **`n083.yaml` omits `witness.schema.yaml` in place (F5):** it passes
     `sqpack.witness.exact_verify` cleanly once `witness.schema.yaml` is supplied beside
     it.
- **Coordination with `#1135` and `#1128`.** Issue `#1135` (Evan Daniel, Dec 5, accepted
  in [`review-2026-12-06-evand-1135-eight.md`](review-2026-12-06-evand-1135-eight.md))
  found strictly better *different* layouts at `234` ($15.804555$,
  $1.832 \times 10^{-2}$ below $(29+\sqrt{7})/2$) and `261` ($16.671025$,
  $7.755 \times 10^{-3}$ below $(15+\sqrt{337})/2$). Both `#1127` quadratic certificates
  and the `261` local-optimality proof remain mathematically valid for the historical
  Ellsworth (`234`) and Xu (`261`) layouts, but adoption must not overwrite `#1135`’s
  superior upper bounds.
  At `83, 84, 86`, issue `#1128` supplies explicit irreducible side polynomials (degrees
  672, 640, 258) and should be coordinated with this lane to avoid duplicate register
  entries.
- **Custody, OR-18, and significance.** SHA-256 matches `SHA256SUMS`; licences are MIT
  throughout (Joost de Winter root `LICENSE` plus Evan Daniel MIT notices inside
  `extra_exact_sides_84_86_227_235.zip`). Because `exact-sides-11.zip` is 5.21 MiB
  compressed (`235/n235.minpoly.json.gz` is 3.49 MiB compressed / 10.56 MiB
  uncompressed), OR-18 requires keeping the bulk archives in external custody rather
  than Git. Significance is **S2**.

## Count-by-Count Audit Summary

All eleven counts realize existing registered designs; no new layout is claimed.

| n | Inner archive | Certificate type | Exact / algebraic side | Degree | Below `main` verified | House margin (Option D) | Clean-room verdict |
| ---: | --- | --- | --- | ---: | --- | --- | --- |
| 55 | `extra_…_236.zip` | 6-var Lagrange Krawczyk + curvature + `.cert` | $7.94577100750391297896\ldots$ | unknown | $7.9458 \times 10^{-20}$ | $7.9458 \times 10^{-20}$ (`1.0000×`) | accept (Krawczyk + curvature + `.cert`) |
| 71 | `extra_…_236.zip` | 5-var Krawczyk + `.cert` | $8.94407155757031550657\ldots$ | unknown | $1.9430 \times 10^{-36}$ | T-155 regularized | accept (Krawczyk + `.cert`) |
| 83 | `n83.zip` | Chang deg-672 poly + mechanism + `.cert`/`.yaml` | $9.63475764863108202926\ldots$ | 672 | $9.6348 \times 10^{-20}$ | $9.6348 \times 10^{-20}$ (`1.0000×`) | accept (poly + `.cert`; F5 on `.yaml`; see `#1128`) |
| 84 | `extra_…_235.zip` | 4-var Krawczyk (`attained/84`) | $9.69793479901492130707\ldots$ | 640 (`#1128`) | $7.7424 \times 10^{-95}$ | $0$ (touches) | accept (Krawczyk; see `#1128`) |
| 86 | both `extra_…` zips | 3-var Krawczyk (both zips, overlap >140 digits) + `.cert` | $9.82053540749674220987\ldots$ | 258 (`#1128`) | alg: $7.8963 \times 10^{-95}$; `.cert`: $-9.82 \times 10^{-82}$ | $0$ (touches) | accept alg; F4 on `.cert` (above `main`); see `#1128` |
| 206 | `extra_…_236.zip` | exact $\mathbb{Q}[t]/(f_{56})$ + 3-var Krawczyk + `.cert` | $14.86015866339190323669\ldots$ | 56 (irred) | $1.1582 \times 10^{-64}$ | $0$ (touches) | accept (exact field + Krawczyk + `.cert`) |
| 227 | `extra_…_235.zip` | 3-var Krawczyk (`attained/227`) | $15.56362565232514908464\ldots$ | unknown | $1.5564 \times 10^{-19}$ | $1.5564 \times 10^{-19}$ | accept (Krawczyk) |
| 234 | `n234.zip` | exact $\mathbb{Q}(\sqrt{7})$ JSON + Witness/v2 YAML | $(29 + \sqrt{7})/2 = 15.822875655532\ldots$ | 2 (irred) | $1.5823 \times 10^{-19}$ (above `#1135` by $1.832 \times 10^{-2}$) | $1.5823 \times 10^{-19}$ | accept JSON; F3 on YAML; superseded by `#1135` |
| 235 | `extra_…_235.zip` | exact $\mathbb{Q}[t]/(f_{83})$ (`n235.minpoly.json.gz`) | $15.82660563342856806957\ldots$ | 83 (irred) | $3.1659 \times 10^{-35}$ | T-155 regularized | accept (exact field, 60 wall / 744 pair contacts) |
| 236 | `extra_…_236.zip` | deg-110 poly + `angle-field-map` + 3-var Krawczyk + `.cert` | $15.86193439060735861709\ldots$ | 110 (irred) | $1.5862 \times 10^{-19}$ | $1.5862 \times 10^{-19}$ (`1.0000×`) | accept (poly + map + Krawczyk + `.cert`) |
| 261 | `n261.zip` | exact $\mathbb{Q}(\sqrt{337})$ + rational YAML + local opt proof | $(15 + \sqrt{337})/2 = 16.678779875343\ldots$ | 2 (irred) | $1.6569 \times 10^{-16}$ (above `#1135` by $7.755 \times 10^{-3}$) | $7.1866 \times 10^{-88}$ (`2.31 \times 10^{71}\times`) | accept exact, rational, and local opt; superseded by `#1135` |

## Archive Custody, Sizes (OR-18), and Licences

`attachments/exact-sides-11.zip` extracted from `JoostdeWinter/square-packing` commit
`f077f8770257bf3c6e0a313f656aefa1449df6e9` has size **5,461,747 bytes** (5.21 MiB) and
SHA-256 `2ecae2c34c431be85d6be76af4b7ee2352baab41282390d276ee9319fe0f42ad`, matching
`attachments/SHA256SUMS` byte for byte.
It contains `README.md` (776 bytes) and five inner ZIPs (full member inventory in
`out/archive-inventory.json`):

| Inner ZIP | Counts | Compressed (B) | Uncompressed (B) | Files | SHA-256 (prefix) | Largest member (uncompressed) |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `n234.zip` | 234 | 7,305 | 73,979 | 6 | `5f359c9ee503b679…` | `n234.json` (44 KB) |
| `n261.zip` | 261 | 456,627 | 781,956 | 45 | `0de92fa9741e73a7…` | `261-chain.png` (251 KB), `n261-rational.yaml` (154 KB) |
| `n83.zip` | 83 | 189,935 | 291,624 | 21 | `e97b02d5e2515a19…` | `chang-coefficients.json.gz` (160 KB gz / 339 KB raw) |
| `extra_exact_sides_55_71_86_206_236.zip` | 55, 71, 86, 206, 236 | 1,065,943 | 2,730,917 | 50 | `a9998199438a697b…` | `n206/field-coordinates.json.gz` (657 KB gz / 2.45 MB raw) |
| `extra_exact_sides_84_86_227_235.zip` | 84, 86, 227, 235 | 3,740,790 | 4,422,088 | 39 | `9056eab7b3f3ac9f…` | `235/n235.minpoly.json.gz` (3.49 MB gz / 10.56 MB raw) |

- **OR-18 bulk-data check (F6).** The outer archive is 5.21 MiB compressed (8.30 MiB
  uncompressed across inner ZIPs; over 21 MiB when `.gz` members are expanded), driven
  by `235/n235.minpoly.json.gz` (3.49 MB compressed / 10.56 MB uncompressed) and
  `n206/field-coordinates.json.gz` (657 KB compressed / 2.45 MB uncompressed).
  Under OR-18, neither `exact-sides-11.zip` nor those multi-megabyte coordinate blobs
  should be committed to Git; pin the upstream commit and SHA-256 in external custody
  and commit only compact witnesses and receipts.
- **Licences and internal digests.** Root `LICENSE` at `f077f877` is the MIT License
  (“Copyright (c) 2026 Joost de Winter”). Inside `extra_exact_sides_84_86_227_235.zip`,
  both `attained/sources/Daniel_LICENSE` and `verification/Daniel_MIT.txt` are the MIT
  License (“Copyright (c) 2026 Evan Daniel”, SHA-256 `c51886c0…`). No CC BY-SA, GPL, or
  other copyleft licence appears anywhere in the archive.
  All 24 digests in `attained/SHA256SUMS` pass `shasum -a 256 -c`.

## Exact Quadratic Realizations at 234 and 261

`cleanroom_quadratic.py` (Python standard library `fractions.Fraction` +
`decimal.Decimal`
+ `yaml.SafeLoader`, zero tolerance, no distance filter) independently verified every
  square, wall, and unordered pair in exact $\mathbb{Q}(\sqrt{7})$ and
  $\mathbb{Q}(\sqrt{337})$ arithmetic, cross-checking every separating-axis margin
  against exact cyclic four-corner projection intervals
  (`out/cleanroom-quadratic-receipt.json`):

- **Self-tests.** Six synthetic unit-square and irrational-sign self-tests in
  $\mathbb{Q}(\sqrt{7})$ and $\mathbb{Q}(\sqrt{337})$ (exact contact accepted,
  $10^{-30}$ overlap rejected, exact sign of $18 - \sqrt{337} < 0 < 19 - \sqrt{337}$)
  all passed.
- **`n = 234` (`n234.json` and `n234-witness.yaml`).**
  - Exact side $S = (29 + \sqrt{7})/2 = 15.822875655532295295250807876820\ldots$
    satisfies $4 S^2 - 116 S + 834 = 0$, lies $1.58228756555 \times 10^{-19}$ below
    `main`’s standing T-101/T-155 rational bound, and lies $0.0183206780505$ above
    `#1135`’s new layout (`s234_1204.cert`).
  - All 234 squares (198 upright, 36 tilted at
    $(\cos\theta, \sin\theta) = ((1+\sqrt{7})/4,
    (\sqrt{7}-1)/4)$) satisfy exact unit-square norms and orthogonality.
  - All 936 wall inequalities hold (59 exact contacts, 0 violations); all 27,261
    unordered pairs are separated (26,510 by exact coordinate axes, 751 by square-edge
    axes; 735 exact pair contacts, 0 overlaps, 0 corner-projection disagreements).
  - All five sharp/gross negative controls on the decoded exact geometry were rejected:
    side shrunk by $10^{-30}$ (30 wall violations), duplicate square (1 overlap),
    contact pair `(0, 1)` pushed $10^{-30}$ past contact (1 overlap), reversed rotation
    sense (48 overlaps), and square 0 shifted $10^{-30}$ past the left wall (1 wall
    violation).
  - `n234-witness.yaml` matches `n234.json` coordinate-for-coordinate (0 mismatches),
    but fails `sqpack.witness` on three `Witness/v2` schema/convention defects (**F3**,
    verified in `out/maintained-comparisons-receipt.json`):
    1. `softschema.schema: witness.schema.yaml` is declared, but `n234.zip` does not
       ship `witness.schema.yaml`.
    2. `claim.coordinate_provenance: verified` omits the required `certificate:` record
       (`WitnessError: verified claims require a replayable certificate record`).
    3. `scalar.minimal_polynomial: ['-7', '0', '1']` is written in **ascending** power
       order, whereas `Witness/v2` (`sqpack.witness`) requires **descending** power
       order (as `n261-exact.yaml` uses with `['1', '0', '-337']`). Adding a
       `certificate:` block while keeping `['-7', '0', '1']` fails with
       `FieldPreconditionError:
       isolating interval must contain exactly one real root; found 0` (since
       $-7x^2 + 1$ has no root in $[2, 3]$). Reversing it to `['1', '0', '-7']` makes
       `sqpack.witness.exact_verify` accept cleanly with 735 touching pairs.
- **`n = 261` (`n261.minpoly.json`, `n261-exact.yaml`, and `n261-rational.yaml`).**
  - Field polynomial $t^2 - 337$ isolates $\sqrt{337}$ in `field.t_interval`
    ($t_{\text{lo}}^2 < 337 < t_{\text{hi}}^2$); exact side
    $S = (15 + \sqrt{337})/2 = 16.678779875342909649245859759354\ldots$ satisfies
    $S^2 - 15 S - 28 = 0$, lies strictly inside `S.interval` and above the negative root
    $(15 - \sqrt{337})/2$, lies $1.65689369190 \times 10^{-16}$ below `main`’s T-174
    rational bound, and lies $0.00775466253469$ above `#1135`’s `s261_1204.cert`.
  - All 261 squares (156 upright with $u = 0$, 105 tilted with
    $u = (13 - \sqrt{337})/14$, all `m = 0`) have $1 + u^2 > 0$ and exact unit-square
    geometry.
  - All 1,044 wall inequalities hold (60 exact contacts, 0 violations); all 33,930 pairs
    are separated (33,200 by exact coordinate axes, 730 by square-edge axes; 685 exact
    pair contacts, 0 overlaps, 0 corner disagreements).
  - All five sharp/gross negative controls were rejected: side shrunk by $10^{-30}$ (31
    wall violations), duplicate square (1 overlap), contact pair `(0, 1)` pushed
    $10^{-30}$ past contact (1 overlap), reversed rotation sense (114 overlaps), and
    square 0 shifted $10^{-30}$ past the left wall (1 wall violation).
  - `witness-v2/n261-exact.yaml` matches `n261.minpoly.json` coordinate-for-coordinate
    (0 mismatches) and passes `sqpack.witness.exact_verify` in place (685 touching
    pairs, `normalized_minimal_polynomial: ['1', '0', '-337']`).
  - `witness-v2/n261-rational.yaml` passes both clean-room exact rational verification
    (29 wall contacts, 0 overlaps, 0 touching pairs, exact minimum pair gap matching
    `sqpack.witness.exact_verify` byte for byte) and `sqpack.witness.exact_verify` in
    place; its side exceeds $(15 + \sqrt{337})/2$ by $1.50840007993 \times 10^{-45}$.

## Adversarial Audit of the n = 261 Local-Optimality Proof

**Proof structure (not a KKT certificate).** The proof in `n261/local-optimality/` does
not rely on infinitesimal KKT multipliers, second-order reduced Hessians, or rigidity of
all 261 squares. Instead, it constructs **four 26-square geometric obstructions** (each
consisting of two upright integer corner banks of total dimensions $X_1 + X_2 = 8$,
$Y_1 + Y_2 = 7$, plus 13 tilted squares straddling the straight diagonal segment $AB$
between the two anchor corners $A, B$). For any competing feasible packing in an
axis-aligned square container of side $S$ (superposing container centres; any common
rigid rotation of the container and packing is removed first), if those 26 labelled
squares stay within $\varepsilon$ in each centred coordinate and $\varepsilon$ radians
in orientation:

1. **Diagonal chords.** Each interpolated point $P_k = A + \frac{k + 1/2}{13}(B - A)$
   lies strictly inside tilted square $Q_k$, and the line $AB$ enters and exits $Q_k$
   through its two opposite longitudinal faces perpendicular to $f_k$. Since $A$ and $B$
   belong to disjoint anchor squares, neither lies in $\operatorname{int}(Q_k)$, so the
   13 disjoint open chords of lengths $1/(e \cdot f_k) \ge 1$ lie inside $(A, B)$,
   giving $\|B - A\| \ge 13$.
2. **Corner-bank probes and anchor-corner identities.** Straight horizontal probes cross
   all $X_i$ row tiles through opposite vertical faces in order (anchor last), giving
   exit coordinate $H_x \ge w + X_i$ where $w = (S_0 - S)/2$; vertical probes likewise
   give $H_y \ge w + Y_i$. The exact anchor-face identities $C_x - H_x = -t(C_y - y)$
   and $C_y - H_y = t(C_x - x)$ ($t = \tan\alpha$) select the favourable probe pair for
   each sign of $\alpha$ so that $a C_x + b C_y \ge a(w + X_i) + b(w + Y_i)$ whenever
   $a/b$ lies in the verified probe ratio band.
3. **Cauchy–Schwarz contradiction.** Summing the lower-left and $180^\circ$-rotated
   upper-right anchor projections eliminates $w$ via $S_0 - 2w = S$ and yields
   $13 \le \|B - A\| \le a(S - 8) + b(S - 7) \le 13 - (a + b)(S_0 - S)$ (because
   $(S_0 - 8)^2 + (S_0 - 7)^2 = 169$ and $a, b > 0$, $a^2 + b^2 = 1$). Hence $S < S_0$
   is impossible.

**Audit of potential loopholes (including rattlers and rigid motions).**

- **Flat/rattler squares and the other 235 tiles.** Each obstruction uses only 26
  labelled tiles and places *no restriction whatsoever* on the remaining 235 tiles—they
  may move arbitrarily, rotate arbitrarily, or be deleted.
  Rattler motions therefore cannot defeat the lower bound $S \ge S_0$. The theorem
  proves **local optimality of the enclosing side $S_0$** (weak local minimum of $S$ on
  explicit finite pose balls), not isolated rigidity of all 261 squares.
- **Container alignment and translations.** Removing a rigid rotation of the container
  and packing aligns the axes without changing $S$. Superposing container centres fixes
  the coordinate frame for measuring the $\ell_\infty$ pose displacement $\varepsilon$;
  any uniform translation of tiles inside the container still counts in each tile’s
  centred displacement (and even an off-centre smaller box
  $[w_L, S_0 - w_R] \times [w_B, S_0 -
  w_T]$ with $w_L + w_R = w_B + w_T = S_0 - S$ preserves the summed bank inequality).
- **Independent interval proof of every claimed radius (`cleanroom_local_opt_261.py`).**
  Without reading any producer verification script or `independent-review.md`, we proved
  all nominal anchor corners, bank orders, longitudinal projections $k + 1/2$, and exact
  transverse margins in $\mathbb{Q}(\sqrt{337})$, then certified every bank-probe,
  anchor-projection, and 13-chord condition using 200-bit outward-rounded `mpmath.iv`
  intervals. On the diagonal chord, the transverse face coordinate simplifies exactly to
  $$\max(\lvert \eta(s_+) \rvert, \lvert \eta(s_-) \rvert) = \frac{\lvert (A - c_{k,0}) \cdot J(B - A) \rvert + \varepsilon(v_x + v_y) + \tfrac{1}{2} \lvert (B - A) \cdot g_k \rvert}{(B - A) \cdot f_k},$$
  which for fixed angles $(\alpha_1, \alpha_2, \alpha_k)$ is a maximum of four ratios of
  multilinear functions of $(dx_1, dy_1, dx_2, dy_2) \in [-\varepsilon, \varepsilon]^4$
  (since $dA \cdot J dA = 0$) with strictly positive denominator, hence attains its
  exact maximum at one of the 16 vertices $\{-\varepsilon, +\varepsilon\}^4$. Combining
  this exact vertex reduction with adaptive angle bisection certified **all four
  elementary radii and all four sharpened radii**
  (`out/cleanroom-local-opt-261-receipt.json`):

| Path (anchors) | Bank dims | Exact min transverse margin | Elementary radius (max face trans) | Sharpened radius (max face trans) | Radius `0.2` control |
| --- | --- | ---: | --- | --- | --- |
| Path 0 (`21 → 34`) | `(4,4)+(4,3)` | $57/26 - 3\sqrt{337}/26 \approx 0.07413$ | `1/70` pass (`0.49060 < 0.5`) | `1/60` pass (`0.49964 < 0.5`) | rejected |
| Path 1 (`24 → 38`) | `(3,5)+(5,2)` | $-7/2 + 5\sqrt{337}/26 \approx 0.03030$ | `1/200` pass (`0.49149 < 0.5`) | `1/136` pass (`0.49996 < 0.5`) | rejected |
| Path 2 (`26 → 43`) | `(2,6)+(6,1)` | $-487/91 + 354\sqrt{337}/1183 \approx 0.14165$ | `1/40` pass (`0.46330 < 0.5`) | `1/32` pass (`0.48989 < 0.5`) | rejected |
| Path 3 (`36 → 29`) | `(6,3)+(2,4)` | $-7/13 + 7\sqrt{337}/169 \approx 0.22191$ | `1/25` pass (`0.45974 < 0.5`) | `1/20` pass (`0.49574 < 0.5`) | rejected |

- **Anchor census and hitting-set combinatorics.** Our independent search over all 261
  tiles and all four corner symmetries reproduced the exact counts in
  `all-anchor-pairs.json`: `25` integer-corner pairs with
  $X_1 + X_2 = 8, Y_1 + Y_2 = 7$, `13` axis-matching, and `4` crossing all 13 tilted
  tiles. Combinatorics matched every stated claim: union of paths `{0, 1, 2}` = 72 tiles,
  union of `{0, 2, 3}` = 72 tiles with pairwise intersections `[19, 45]`, `[16, 32]`,
  `[14, 47]` and empty triple intersection (so any strictly smaller packing changes at
  least two of those 72 tiles by more than `1/60` and at least one of Path 3’s 26 tiles
  by more than `1/20`), union of all four = 92 tiles, 144 two-tile hitting sets of
  `{0, 1, 2}`, and exactly the 12 listed two-tile hitting sets of all four paths at
  common radius `1/136`.

## Audit of the Other Nine Counts (55, 71, 83, 84, 86, 206, 227, 235, 236)

### Rational Enclosures and Option D Analysis

`cleanroom_rational_enclosures.py` verified all six `.cert` files (`n55`, `n71`,
`local83`, `n86`, `n206`, `n236`) and `n083.yaml` in exact `gmpy2.mpq` rational
arithmetic (zero tolerance, no distance filter, cross-checked by corner projections, all
sharp controls passing in `out/cleanroom-rational-enclosures-receipt.json`), and
`maintained_comparisons.py` measured `devtools.contraction_margin` (`--no-routes`) and
`devtools.measure_identity` against `main`’s standing houses
(`out/maintained-comparisons-receipt.json`):

- Every `.cert` file is a valid exact rational packing with minimum wall clearance
  $5 \times 10^{-83}$ and minimum pair gap $10^{-82}$ (uniform $1 + 10^{-82}$ dilation
  of the isolated algebraic side).
  `n083.yaml` matches `local83.cert` identically (0 mismatches) and passes
  `sqpack.witness.exact_verify` once `witness.schema.yaml` is present (**F5**).
- **`n86.cert` does not beat `main` (F4).** `n86.cert` lies $9.8205 \times 10^{-82}$
  *above* `main`’s standing PingYou rational certificate (`n-086.md`, whose contraction
  margin is 0 with touching pair `[13, 70]`). Because `n86.cert` uses a $10^{-82}$
  dilation while PingYou’s certificate is already within $7.90 \times 10^{-95}$ of the
  exact root, `n86.cert` must not replace `n-086.md`’s rational bound; only the
  algebraic realization in `n86/system.json` / `attained/86/coordinates.json` (and
  `#1128`) lowers it.
- **Option D and pose identity.** At `55`, `83`, and `236`, `main`’s standing houses
  have $10^{-20}$ dilation margins ($7.95 \times 10^{-20}$, $9.63 \times 10^{-20}$,
  $1.59 \times 10^{-19}$), and the `.cert` gains equal those margins
  (`gain_over_margin =
  1.0000`, `within_margin = False` solely from 30-digit rounding residue).
  At `206` (house margin 0), `n206.cert` lowers `main` by $1.1582 \times 10^{-64}$.
  Pose-by-pose identity confirms the same existing designs across all compared counts
  (`one_to_one =
  True`; max moves $\le 10^{-15}$ at `55, 83, 206, 236`, $4.95 \times 10^{-4}$ at `86`,
  and $0.280$ with max turn $1.47 \times 10^{-4\,\circ}$ at `261` from unconstrained
  rattlers). Thus the rational `.cert` files are precision closures of existing designs;
  the substantive mathematical content of `#1127` Part 1 is the **exact algebraic
  endpoint realizations**.

### Multivariate Krawczyk Systems (`55, 71, 84, 86, 206, 227, 236`)

`cleanroom_krawczyk_systems.py` ran independent 700-bit outward-rounded interval
Krawczyk root isolation on all eight multivariate contact systems (five in
`extra_exact_sides_55_71_86_206_236.zip` and three in `attained/` of
`extra_exact_sides_84_86_227_235.zip`; `out/cleanroom-krawczyk-receipt.json`):

- Every one of the eight systems satisfied both Krawczyk criteria
  ($\|I - C J(B)\|_\infty < 1$ and $\|C F(t_0)\|_\infty + \|I - C J(B)\|_\infty r < r$),
  proving existence and uniqueness of a nonsingular real algebraic root inside the
  declared box (radii $10^{-88}$ to $10^{-160}$). Displacing $t_0$ by $10 r$ caused
  Krawczyk rejection on all eight negative controls.
- Every isolated side interval $S(B)$ lies strictly below `main`’s standing verified
  rational bound (gains from $7.7424 \times 10^{-95}$ at `84` and
  $7.8963 \times 10^{-95}$ at `86` up to $1.5862 \times 10^{-19}$ at `236`).
- **Cross-archive agreement at `n = 86`.** The two independent `n = 86` certificates
  (`n86/system.json` at radius $10^{-160}$ and `attained/86/coordinates.json` at radius
  $10^{-145}$) isolate overlapping side intervals matching to >140 decimal digits and
  agree on exact non-contact and contact counts (317 strictly positive walls, 27
  contacts; 3,478 strictly positive pairs, 177 contacts).
- **`n = 55` stationary system and local curvature.** Forming the 6-variable Lagrange
  system (five contact polynomials plus the $6 \times 6$ stationarity determinant
  $\det[\nabla F_1, \dots, \nabla F_5; D \nabla N - N \nabla D] = 0$) with exact
  division-free $3 \times 3$ Laplace expansion passed Krawczyk at radius $10^{-92}$.
  Independent 700-bit interval implicit differentiation proved the $5 \times 5$ Jacobian
  invertible (Neumann norm $< 2.02 \times 10^{-89}$), $dS/dt_6 \ni 0$ (width
  $2.13 \times 10^{-88}$), and strictly positive curvature
  $$d^2 S / dt_6^2 = 0.33918660925182920464459097024010319 \dots > 0,$$ confirming a
  strict local minimum along the 1D contact family.
- **Exact-contact scope note (F7).** Across all eight multivariate systems, all unit
  norms contain 1, zero walls and zero pairs are strictly negative, all non-contact
  walls and pairs are rigorously separated with interval lower bound $> 0$, and every
  straddling contact wall/pair has interval endpoint within $10^{-85}$ to $10^{-143}$ of
  zero. For `206` and `235` (and quadratic `234`, `261`), we additionally proved every
  straddling contact **identically zero** in exact number-field arithmetic; for the
  purely multivariate systems (`55, 71, 84, 86, 227` and `236`’s coordinates), exact
  ideal membership of straddling contacts was not re-proved in our clean-room
  multivariate pass (the archive’s own scripts perform symbolic/ideal checks, which we
  kept unread to preserve clean-room independence).

### Exact Univariate Polynomials and Number Fields (`83, 206, 235, 236`)

`cleanroom_number_fields.py` independently verified the univariate side polynomials and
number-field witnesses (`out/cleanroom-number-fields-receipt.json`):

- **`n = 83` (Chang’s degree-672 polynomial).** `chang-coefficients.json.gz` matches
  every invariant of `main`’s `kingbird-n083-root-polynomial.json` (673 nonzero
  primitive coefficients, leading sign $+1$, 94 leading digits, 724 height digits, 710
  constant digits, exact endpoint signs $[+1, -1]$ on `main`’s 99-place isolating
  interval) and exhibits exact sign change $[+1, -1]$ on the narrower $10^{-102}$
  interval nested inside `main`’s interval.
  Because `n83.zip` builds its 83 poses inside producer Python scripts
  (`mechanism.py`/`poses83.py`) rather than a declarative coordinate table, our
  clean-room acceptance at `83` covers the polynomial sign change and the standalone
  exact rational certificate `local83.cert` / `n083.yaml`; full irreducible number-field
  realization of `83` is covered by `#1128`.
- **`n = 206` (degree 56).** Both `angle_minpoly_ascending` and `coefficients_ascending`
  (degree 56, primitive) are proved irreducible over $\mathbb{Q}$ via reduction modulo
  $p = 29$; unique root isolation in `root_interval` is proved by exact sign change and
  nonzero derivative interval; $(12 t^2 - 4 t + 14)/(t^2 + 1)$ equals
  `side_coefficients` identically mod $f_{56}$ and annihilates the degree-56 side
  polynomial identically mod $f_{56}$. Full exact $\mathbb{Q}[t]/(f_{56})$ geometry
  replay of `field-coordinates.json.gz` verified all 206 exact unit norms mod $f_{56}$,
  all 824 walls (786 strictly positive, 38 proved identically zero mod $f_{56}$, 0
  violations), and all 21,115 pairs (20,771 strictly positive, 344 proved identically
  zero mod $f_{56}$, 0 overlaps), with both sharp controls (side shrunk $10^{-30}$,
  duplicate square) rejected.
- **`n = 236` (degree 110).** Both degree-110 minimal polynomials are proved irreducible
  over $\mathbb{Q}$ modulo $p = 11$; unique root isolation around $t_0$ is proved; the
  side rational function annihilates the degree-110 side polynomial identically mod
  $f_{110}$; and `angle-field-map.json` satisfies all three multivariate contact
  equations of `n236/system.json` identically $\equiv 0 \pmod{f_{110}}$.
- **`n = 235` (degree 83, Ellsworth–Cantrell).** Both `field.f` and `S.poly` (degree 83,
  matching `n-235.md`’s catalogued minimal polynomial) are proved irreducible over
  $\mathbb{Q}$ modulo $p = 113$; exact root isolation and refined $10^{-110}$ bracket
  verify `S.in_K` inside `S.interval` and $3.1659 \times 10^{-35}$ below `main`’s
  standing bound, satisfying both `S.poly` and $(12 a^2 - 30 a - 16)/(a^2 - 2 a - 1)$
  identically mod $f_{83}$. Full exact $\mathbb{Q}[t]/(f_{83})$ geometry over all $235$
  squares ($4$ distinct orientations, `m_nonzero = 0`), $940$ wall checks ($880$
  strictly positive, $60$ identically zero mod $f_{83}$, $0$ violations), and $27{,}495$
  pairs ($26{,}751$ strictly positive, $744$ identically zero mod $f_{83}$, $0$
  overlaps) passes with both sharp negative controls rejected (`side_shrunk_1e-30` and
  duplicate square).

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F1 | note | `n234.json`, `n261.minpoly.json`, `n261-exact.yaml`, `n261-rational.yaml` | exact quadratic packings at $(29+\sqrt{7})/2$ and $(15+\sqrt{337})/2$ and rational ceiling ($+1.508 \times 10^{-45}$) verified with zero tolerance and 10 sharp negative controls |
| F2 | note | `n261/local-optimality/` | geometric finite-neighborhood local-optimality proof for Xu’s 261-square layout independently certified at both elementary (`1/70, 1/200, 1/40, 1/25`) and sharpened (`1/60, 1/136, 1/32, 1/20`) radii; immune to arbitrary motions/deletion of the other 235 tiles (including all rattlers) |
| F3 | minor (author) | `n234/n234-witness.yaml` | fails `sqpack.witness.load_witness` / `exact_verify` on three `Witness/v2` defects: omits `witness.schema.yaml`, omits required `certificate:` record, and uses ascending `minimal_polynomial: ['-7', '0', '1']` instead of descending `['1', '0', '-7']`; coordinates match `n234.json` and pass `exact_verify` once repaired |
| F4 | minor (author; records) | `extra_…_236.zip`: `n86/n86.cert` | valid exact rational packing, but its side is $9.8205 \times 10^{-82}$ *above* `main`’s standing PingYou `n-086.md` verified bound; only the isolated algebraic side lies below `main` (by $7.8963 \times 10^{-95}$) |
| F5 | minor (author) | `n83/n083_exact_limit/n083.yaml` | valid rational witness matching `local83.cert`, but omits `witness.schema.yaml` declared by `softschema.schema`; passes `sqpack.witness.exact_verify` when the schema file is supplied |
| F6 | note (records) | `exact-sides-11.zip` (OR-18) | outer archive is 5.21 MiB compressed and `235/n235.minpoly.json.gz` is 3.49 MiB compressed / 10.56 MiB uncompressed; keep bulk source archives in external custody per OR-18 |
| F7 | note (scope) | multivariate systems (`55, 71, 84, 86, 227, 236`) and `n83` mechanism | clean-room 700-bit Krawczyk checks proved root existence/uniqueness, strict side gains, `n = 55` curvature $> 0$, and strict interval separation of all non-contact walls/pairs (straddling contacts enclosed to $\le 10^{-85}$–$10^{-143}$); exact zero contacts were proved mod $f$ for `234, 261, 206, 235` |
| F8 | note (coordination) | `#1135` (`234, 261`) and `#1128` (`83, 84, 86`) | `#1135` surpasses both `234` and `261` with different layouts (do not overwrite `#1135`’s bounds; retain `#1127` as exact algebraic realizations and `261` local optimality of the historical layouts); coordinate `83, 84, 86` with `#1128`’s irreducible degree-672/640/258 certificates |
| F9 | note | custody and licences | `exact-sides-11.zip` SHA-256 matches `SHA256SUMS`; all 24 `attained/SHA256SUMS` pass; licences are MIT throughout (Joost de Winter + Evan Daniel) |

## What the Checkers Share and Trust Boundary

- **System family.** Issue `#1127` credits OpenAI tooling under Joost de Winter’s
  direction. This review was written by a Gemini agent—a distinct AI system family—using
  clean-room scripts written from the mathematical definitions and raw data formats
  without reading or running any producer verifier script or
  `local-optimality/independent-review.md`.
- **Computational trust boundary.** CPython 3.14.7 (`packing/.venv/bin/python3`),
  `fractions.Fraction`, `decimal.Decimal`, `gmpy2 2.3.1`, `mpmath 1.3.0` (`mpmath.iv`
  outward-rounded interval arithmetic), `sympy 1.14.0` (`gf_irreducible_p`), PyYAML
  6.0.3, and the maintained `sqpack` / `devtools` modules used in
  `maintained_comparisons.py`. This is an exact and rigorous-interval computational
  review, not a proof-assistant formalization or human oversight record.

## Significance

**S2 confirmed.** Issue `#1127` Part 1 explicitly claims no new packing layouts; its
contributions are exact algebraic endpoint realizations closing prior rational dilation
gaps across eleven existing designs, explicit irreducible side polynomials (degrees 2,
2, 56, 83, 110), and a clean, independently certified finite-neighborhood
local-optimality theorem for Ryan Xu’s 261-square layout (plus strict 1D contact-family
curvature at 55). It is not S3 because no new layout improves a standing frontier bound
beyond prior dilation padding, and at `234` and `261` Evan Daniel’s `#1135` layouts
already surpass both algebraic sides by $10^{-2}$–$10^{-3}$.

## Questions for the Author

1. At `n = 234`, can `n234/n234-witness.yaml` be updated to reverse `minimal_polynomial`
   to descending order (`['1', '0', '-7']`, matching `n261-exact.yaml` and
   `Witness/v2`), add the `certificate:` block, and bundle `witness.schema.yaml` (and
   likewise include `witness.schema.yaml` beside `n083.yaml`)?
2. At `n = 86`, since `n86.cert` is a $10^{-82}$ dilation sitting $9.82 \times 10^{-82}$
   above `main`’s PingYou house (`n-086.md`), should adoption rely exclusively on the
   exact algebraic certificate (coordinated with `#1128`’s degree-258 realization) and
   omit `n86.cert` as an upper-bound update?

## What I Ran

All runs used CPython 3.14.7 (`packing/.venv/bin/python3 -B`) on macOS with `TMPDIR` on
external storage. Scripts and receipts live in
[`packing/resources/web/de-winter-1127-exact11-review-2026-12-06/`](../../../packing/resources/web/de-winter-1127-exact11-review-2026-12-06/README.md).

| Program | Receipt | Outcome | Wall time |
| --- | --- | --- | ---: |
| `cleanroom_quadratic.py` | `out/cleanroom-quadratic-receipt.json` | 6/6 self-tests; `n = 234` and `n = 261` exact $\mathbb{Q}(\sqrt{7})$ / $\mathbb{Q}(\sqrt{337})$ accepted (0 corner disagreements); `n261-rational.yaml` accepted; 10/10 sharp controls rejected | 39.7 s |
| `cleanroom_local_opt_261.py` | `out/cleanroom-local-opt-261-receipt.json` | all 4 paths exact nominal geometry; 4/4 elementary (`1/70, 1/200, 1/40, 1/25`) and 4/4 sharpened (`1/60, 1/136, 1/32, 1/20`) radii certified; 4/4 radius-`0.2` controls rejected; anchor census (`25, 13, 4`) and hitting-set combinatorics (`72, 92, 144, 12`) verified | 9.9 s |
| `cleanroom_rational_enclosures.py` | `out/cleanroom-rational-enclosures-receipt.json` | 6/6 `.cert` files and `n083.yaml` exact `gmpy2.mpq` valid; all sharp controls pass; `n86.cert` confirmed $9.82 \times 10^{-82}$ above `main` | 2.2 s |
| `cleanroom_krawczyk_systems.py` | `out/cleanroom-krawczyk-receipt.json` | 8/8 multivariate Krawczyk systems isolated (700-bit outward-rounded `mpmath.iv`); 8/8 shifted-box controls rejected; all 8 strictly below `main`; `n = 55` curvature $d^2S/dt_6^2 > 0$; both `n = 86` archives overlap >140 digits | 8.6 s |
| `cleanroom_number_fields.py` | `out/cleanroom-number-fields-receipt.json` | `n = 83` Chang deg-672 poly matches `main` receipt + sign change; `n = 206` (deg 56, irred mod 29: 38 wall / 344 pair contacts) and `n = 235` (deg 83, irred mod 113: 60 wall / 744 pair contacts) exact field geometry + sharp controls; `n = 236` (deg 110, irred mod 11) + `angle-field-map` zero mod $f_{110}$ | 454.8 s |
| `maintained_comparisons.py` | `out/maintained-comparisons-receipt.json` | `sqpack.witness.exact_verify` on all 4 `Witness/v2` YAMLs (confirming F3 on `n234-witness.yaml` and F5 on `n083.yaml`), 9 `contraction_margin` runs, 6 `measure_identity` runs | 209.2 s |

## Verdict

**Accepted with minor findings (F3, F4, F5) and scope/coordination notes (F6–F8).**
Mapped to the project’s epistemic ladders, this review supports **V3/C3** (independent
clean-room verification by a distinct AI system family) for the exact quadratic
realizations at `234` and `261`, the finite-neighborhood local-optimality theorem for
Xu’s `261` layout, the exact degree-56 (`206`) and degree-83 (`235`) number-field
realizations, the degree-110 side polynomial and field map at `236`, the six `.cert`
rational enclosures, and the Krawczyk root isolation and `n = 55` curvature claims, at
significance **S2**.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
