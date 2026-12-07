# Evan Daniel’s Eight Certificates of #1135: Stage 4 Mathematical Review

**Date:** 2026-12-06. **Subjects:** the eight primary certificates and eight regularized
display views published in
[evand/square-packing@e4fa0bc3](https://github.com/evand/square-packing/tree/e4fa0bc3cf12b7a3212a53608415cac8f541c0d8/search/packer/candidates)
under `search/packer/candidates/`: `s209_1204.cert`, `s229_1204.cert`, `s234_1204.cert`,
`s240_1204.cert`, `s261_1204.cert`, `s271_1204.cert`, `s273_1204.cert`, and
`s308_1204.cert`, together with `sNNN_1204_regularized.cert` at each count.
They are reported on GitHub issue [#1135](https://github.com/jlevy/squares/issues/1135)
(bead `think-kfx0`).

**Reviewed at:** `main` commit `da68599e60`; upstream pin
`e4fa0bc3cf12b7a3212a53608415cac8f541c0d8`.

**Reviewer:** Gemini (AI review), strong tier at medium reasoning, the stage 4
mathematical review lane (`r1135-1206`), separately prompted.
It read the extracted upstream files and the repository’s standing records as data,
wrote and ran a clean-room exact rational verifier importing only Python’s standard
library before opening any verifier code of this repository, and then ran this
repository’s maintained exact routes and measurement tools.
All programs and receipts are kept in
[`packing/resources/web/evand-1135-review-2026-12-06/`](../../../packing/resources/web/evand-1135-review-2026-12-06/README.md).
This review is not a human oversight record.

## Summary for the Author

**Verdict: accepted at all eight counts, with one minor finding at 308 and notes.** No
finding is blocking or major.
Every one of the sixteen certificate files proves $s(n) \le S$ at its exact header side
$S$, and all eight primary bounds strictly beat the standing verified and reported upper
bounds on `main`.

| n | Certificate | Exact side (header) | Rounded up at 12 | Least wall clearance | Least pair gap | Below the house on `main` | Verdict |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 209 | `s209_1204.cert` | $3735330610314825174168345231607/(2.5 \cdot 10^{29})$ | 14.941322441260 | $5 \times 10^{-21}$ | $9.999999999999987 \times 10^{-21}$ | T-174 by $4.90079 \times 10^{-3}$ | accept |
| 229 | `s229_1204.cert` | $15649818082209987009755870458561/10^{30}$ | 15.649818082210 | $5 \times 10^{-21}$ | $9.999999999999992 \times 10^{-21}$ | T-225 by $3.43432 \times 10^{-4}$ | accept |
| 234 | `s234_1204.cert` | $1580455497748178104131245456063/10^{29}$ | 15.804554977482 | $5 \times 10^{-21}$ | $9.999999999999990 \times 10^{-21}$ | T-101/T-155 by $1.83207 \times 10^{-2}$ | accept |
| 240 | `s240_1204.cert` | $3991148396884170024037178446587/(2.5 \cdot 10^{29})$ | 15.964593587537 | $5 \times 10^{-21}$ | $9.999999999999992 \times 10^{-21}$ | T-174 by $5.09175 \times 10^{-3}$ | accept |
| 261 | `s261_1204.cert` | $16671025212808222243424797933341/10^{30}$ | 16.671025212809 | $5 \times 10^{-21}$ | $9.999999999999990 \times 10^{-21}$ | T-174 by $7.75466 \times 10^{-3}$ | accept |
| 271 | `s271_1204.cert` | $16948940028371125146630101077623/10^{30}$ | 16.948940028372 | $5 \times 10^{-21}$ | $9.999999999999987 \times 10^{-21}$ | T-219 by $7.70534 \times 10^{-6}$ | accept |
| 273 | `s273_1204.cert` | $679124774537204479195882034159/(4 \cdot 10^{28})$ | 16.978119363431 | $5 \times 10^{-21}$ | $9.999999999999990 \times 10^{-21}$ | T-174 by $5.80660 \times 10^{-3}$ | accept |
| 308 | `s308_1204.cert` | $17995554047368946461081105844977/10^{30}$ | 17.995554047369 | $5 \times 10^{-21}$ | $9.999999999999992 \times 10^{-21}$ | T-221 by $1.59507 \times 10^{-3}$ | accept with minor finding |

- **Clean-room decision.** A clean-room exact rational checker (`cleanroom_verify.py`,
  Python standard library only) decided all sixteen files, every unit norm, every wall,
  and all 517,408 unordered pairs with no distance filter and no tolerance, using both
  separating axes (Method A) and exact Sutherland–Hodgman convex clipping (Method B) in
  `fractions.Fraction`. Both methods agree on every pair and every wall.
  Every square lies strictly inside $[0, S]^2$ (least wall clearance exactly
  $1/(2 \cdot 10^{20})$) and every pair is strictly separated (least gap near
  $10^{-20}$).
- **Maintained routes and sharp controls.** Both maintained exact routes of this
  repository (`sqpack.witness.exact_verify` and
  `devtools.check_rational_witness_independent`) accept all sixteen files, and all sharp
  and gross negative controls (112 clean-room controls and 112 maintained sharp and
  gross controls across both routes, including $10^{-30}$ past wall and pair contact and
  reversed rotation sense) match their declared outcomes.
- **Regularized views.** All eight regularized certificates pass every check at the
  exact rational side of their primary certificate.
  At 308, `s308_1204_regularized.cert` has the exact same coordinates and orientations
  as `s308_1204.cert`, differing only in its comment line, matching your note that the
  packing is rigid.
- **Real gains and Option D.** None of the eight is an Option D restatement.
  At 271, `devtools.contraction_margin` (with both maintained routes accepting) gives
  T-219 a contraction margin of $1.694895 \times 10^{-19}$; the new bound lowers it by
  $7.705343 \times 10^{-6}$, which is $4.55 \times 10^{13}$ times T-219’s entire slack.
- **Conjecture refutation at 234.** Exact integer arithmetic proves
  $(2 S_{234} - 29)^2 < 7$, refuting `n-234.md`’s catalogued `conjectured_optimum`
  $(29 + \sqrt{7})/2 \approx 15.822875655532295$ by $1.832068 \times 10^{-2}$.
- **Non-KKT disclosure at 261.** Your disclosure that `s261_1204.cert` is not a KKT
  point and not claimed to be a local minimum does not affect the bound.
  Exact separating-axis arithmetic confirms the disclosed open contact between squares 1
  and 185 (0-based 0 and 184) has gap $1.171138300466459 \times 10^{-6}$.
- **Minor finding at 308 (F3).** Issue #1135 prints `17.997149121275` as “register
  before it” at 308 (the 12-place ceiling of the binary64 store copy `17.99714912127468`
  in `s308_1204_prior.json`). On `main` (`da68599e`), T-221’s registered bound is
  $17.997149121270908735\ldots$, whose 12-place ceiling is `17.997149121271`
  ($3.77 \times 10^{-12}$ lower).
  The claimed new bound and rounded improvement (`1.60·10⁻³`) are unaffected.
- **Custody, credit, and significance.** All sixteen SHA-256 digests match issue #1135,
  and `LICENSE` at `e4fa0bc3` is MIT (`Copyright (c) 2026 Evan Daniel`). Pose-by-pose
  identity confirms seven completely new arrangements and, at 271, a further arrangement
  of the SQUISH/Couzo/Daniel lineage (keeping Couzo and Chaoweeraprasit in 271’s start
  credit, and crediting Daniel alone at the other seven counts).
  Significance **S3** is confirmed.

## Scope

**Read.**

- Issue #1135 body and comments (last updated 2026-12-05T21:11:28Z, including Joost de
  Winter’s comment reporting an independent replay of all eight certificates).
- Extracted source tree from `evand/square-packing` commit
  `e4fa0bc3cf12b7a3212a53608415cac8f541c0d8`: `LICENSE`, the sixteen `s*_1204*.cert`
  files, and as supporting data `s*_1204.exact.txt`, `s261_1204.json`,
  `s308_1204_prior.json`, and `s308_1204_vs_prior.json`.
- On `main` (`da68599e60`): case files
  `packing/frontier/n-{209,229,234,240,261,271,273,308}.md`, standing house witnesses
  `packing/witnesses/known-best/n-*.yaml` (and T-101’s exact certificate `n-234.cert`
  for 234), and `RESULTS.md` entries for T-174, T-219, T-221, T-225, T-161, and T-151.
- Reference reviews `docs/project/reviews/review-2026-11-05-evand-914-seven.md` and
  `docs/project/reviews/review-2026-12-02-yim-n264.md` for project review structure and
  epistemic conventions.

**Run.** Three review programs in
`packing/resources/web/evand-1135-review-2026-12-06/programs/`: `cleanroom_verify.py`
(standard library only, written and run before opening any maintained verifier source),
`maintained_verify.py`, and `compare_houses.py`, plus a direct invocation of
`devtools.contraction_margin` with full routes on 271 vs T-219.

**Seen before clean-room checks ran.** The review brief (`think-kfx0`), issue #1135’s
body, the case files on `main`, and the first ten lines of `s209_1204.cert` to confirm
the header format.

**Not read or run.** None of Evan Daniel’s verifier or solver code (`verify_cert.py`,
`verify_cert2.py`, `exactsolve.py`, or `search/regularize`) was read or executed.

**Not reviewed.** Local-optimality, KKT multiplier, reduced-Hessian, MILP, and rattler
claims in the issue’s “Local optimality” section; those remain the author’s 80-digit
numerical evidence.

## The Claims and What They Need

Each claim is the finite upper bound $s(n) \le S$, asserting that $n$ closed unit
squares, freely rotated, lie inside $[0, S]^2$ with pairwise disjoint interiors, where
$S$ is the exact rational side in the certificate header.

**Format.** After `#` comment lines, a header `n S` is followed by $n$ rows `x y t`,
each token an exact rational (`p` or `p/q` with $q > 0$). With
$u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$ and $v = (-u_y, u_x)$, square $i$ is
$Q_i = \{(x_i, y_i) + \alpha u_i + \beta v_i : \lvert\alpha\rvert, \lvert\beta\rvert \le 1/2\}$.

Six hypotheses establish each bound:

1. **Strict reading.** Pure ASCII, LF line endings, final newline, header `n S` with $n$
   matching the count and $S > 0$, and exactly $n$ three-token rational rows.
2. **Custody.** Each file’s SHA-256 matches the digest published in issue #1135.
3. **Unit squares.** $u_x^2 + u_y^2 = 1$, $v_x^2 + v_y^2 = 1$, $u \cdot v = 0$, and the
   exact shoelace area of the four corners $c_i \pm u_i/2 \pm v_i/2$ equals 1.
4. **Container containment.** Every corner lies in $[0, S]^2$, agreeing identically with
   the half-extent inequalities
   $x_i \pm (\lvert u_x\rvert + \lvert u_y\rvert)/2 \in [0, S]$ and
   $y_i \pm (\lvert u_x\rvert + \lvert u_y\rvert)/2 \in [0, S]$.
5. **Disjoint interiors.** Every unordered pair $(i, j)$ has disjoint interiors, decided
   with no distance filter and no tolerance by Method A (exact separating-axis margin
   $m_{ij} = \max_{a \in \{u_i, v_i, u_j, v_j\}} (\lvert a \cdot (c_j - c_i)\rvert - 1/2 - (\lvert a \cdot u_o\rvert + \lvert a \cdot v_o\rvert)/2) \ge 0$
   in `fractions.Fraction`) and cross-checked by Method B (exact-Fraction AABB
   separation plus Sutherland–Hodgman convex clipping and shoelace area $= 0$).
6. **Rotation sense.** Negating every $t_i \mapsto -t_i$ renders every certificate
   infeasible, confirming that the stated counterclockwise sense is essential.

## The Certificates Decided

`cleanroom_verify.py` ran 18 analytical self-tests first (edge-to-edge and
corner-to-corner contacts, a 3-4-5 rotated square with $t = 1/2$ at contact and
$10^{-30}$ past, duplicate squares, and 10 malformed parser inputs including non-ASCII,
CRLF, missing final LF, decimals, zero denominators, and leading `+`); all 18 passed.

All sixteen certificates (4,050 squares and 517,408 unordered pairs in total) passed
every check with zero wall violations, zero wall contacts, zero pair overlaps, zero
touching pairs, and zero disagreements between Method A and Method B:

| File | SHA-256 (prefix) | Pairs | AABB pairs clipped | Least wall clearance (sq, line, wall) | Least pair gap (squares, lines) | Reversed sense overlaps |
| --- | --- | ---: | ---: | --- | --- | ---: |
| `s209_1204.cert` | `580180f5…` | 21,736 | 260 | $5 \times 10^{-21}$ (91, L93, left) | $9.999999999999987 \times 10^{-21}$ (12, 60; L14, L62) | refused: 136 |
| `s209_1204_regularized.cert` | `a5553c91…` | 21,736 | 252 | $5 \times 10^{-21}$ (91, L93, left) | $9.999999999999987 \times 10^{-21}$ (1, 176; L3, L178) | refused: 132 |
| `s229_1204.cert` | `04d7f86a…` | 26,106 | 178 | $5 \times 10^{-21}$ (30, L32, left) | $9.999999999999992 \times 10^{-21}$ (138, 142; L140, L144) | refused: 85 |
| `s229_1204_regularized.cert` | `5ab786a9…` | 26,106 | 174 | $5 \times 10^{-21}$ (201, L203, left) | $9.999999999999990 \times 10^{-21}$ (33, 36; L35, L38) | refused: 75 |
| `s234_1204.cert` | `707fec4a…` | 27,261 | 281 | $5 \times 10^{-21}$ (102, L104, left) | $9.999999999999990 \times 10^{-21}$ (34, 35; L36, L37) | refused: 110 |
| `s234_1204_regularized.cert` | `8f9c2e2a…` | 27,261 | 273 | $5 \times 10^{-21}$ (100, L102, left) | $9.999999999999990 \times 10^{-21}$ (40, 46; L42, L48) | refused: 116 |
| `s240_1204.cert` | `c842b715…` | 28,680 | 232 | $5 \times 10^{-21}$ (1, L3, left) | $9.999999999999992 \times 10^{-21}$ (176, 177; L178, L179) | refused: 112 |
| `s240_1204_regularized.cert` | `7b8d6dff…` | 28,680 | 208 | $5 \times 10^{-21}$ (1, L3, left) | $9.999999999999996 \times 10^{-21}$ (120, 121; L122, L123) | refused: 108 |
| `s261_1204.cert` | `dc478d0d…` | 33,930 | 197 | $5 \times 10^{-21}$ (14, L16, left) | $9.999999999999990 \times 10^{-21}$ (99, 100; L101, L102) | refused: 87 |
| `s261_1204_regularized.cert` | `71ffd10c…` | 33,930 | 190 | $5 \times 10^{-21}$ (14, L16, left) | $9.999999999999987 \times 10^{-21}$ (197, 201; L199, L203) | refused: 85 |
| `s271_1204.cert` | `44ce4c6c…` | 36,585 | 195 | $5 \times 10^{-21}$ (1, L3, bottom) | $9.999999999999987 \times 10^{-21}$ (11, 12; L13, L14) | refused: 82 |
| `s271_1204_regularized.cert` | `851ee9d6…` | 36,585 | 188 | $5 \times 10^{-21}$ (241, L243, left) | $9.999999999999990 \times 10^{-21}$ (223, 227; L225, L229) | refused: 76 |
| `s273_1204.cert` | `533d987c…` | 37,128 | 319 | $5 \times 10^{-21}$ (139, L141, left) | $9.999999999999990 \times 10^{-21}$ (87, 91; L89, L93) | refused: 168 |
| `s273_1204_regularized.cert` | `eeb51849…` | 37,128 | 316 | $5 \times 10^{-21}$ (243, L245, left) | $9.999999999999992 \times 10^{-21}$ (38, 41; L40, L43) | refused: 172 |
| `s308_1204.cert` | `0cf03bf5…` | 47,278 | 308 | $5 \times 10^{-21}$ (105, L107, left) | $9.999999999999992 \times 10^{-21}$ (5, 10; L7, L12) | refused: 140 |
| `s308_1204_regularized.cert` | `aaa68a04…` | 47,278 | 308 | $5 \times 10^{-21}$ (105, L107, left) | $9.999999999999992 \times 10^{-21}$ (5, 10; L7, L12) | refused: 140 |

Full exact fractions for every least wall clearance and least pair gap are recorded in
`out/cleanroom-receipt.json`. Every file’s least wall clearance is exactly
$1 / (2 \cdot 10^{20}) = 5 \times 10^{-21}$, the exact half-unit padding of a
$1 + 10^{-20}$ dilation.

## Sharp Controls and Maintained Routes

**Clean-room controls.** For each of the sixteen files, `cleanroom_verify.py` ran seven
controls (112 control checks in all), every one matching its pre-declared outcome:

- **C1 (side lowered to exact max corner extent, and $10^{-30}$ below it):** accepted at
  exact contact (20 to 34 wall contacts per file); refused $10^{-30}$ past it with the
  exact same number of wall violations.
- **C2 (tightest pair closed $10^{-30}$ past contact along its separating axis):**
  refused on every file with SAT margin $-10^{-30}$ and strictly positive clipped
  intersection area.
- **C3 (least-clearance square moved $10^{-30}$ past its tightest wall):** refused on
  every file.
- **G1 (last square replaced by copy of square 1):** refused on every file with SAT
  margin exactly $-1$ and clipped intersection area exactly $1$.
- **G2 (square 1 moved to $x = -1$):** refused on every file.
- **G3 (all tangents negated, $t_i \mapsto -t_i$):** refused on every file, with 75 to
  172 overlapping pairs and zero disagreements between Method A and Method B.

**Maintained project routes (`sqpack`).** `maintained_verify.py` decided all sixteen
certificates through both of this repository’s maintained exact routes
(`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent`, GMP
exact rational backend) and ran seven maintained sharp and gross controls per file
through `devtools.upper_bound_sharp_controls` (`side-lowered-past-wall-contact`,
`tightest-pair-closed-past-contact`, and `squares-moved-past-near-wall-contact`, each at
contact and $10^{-30}$ past contact, plus `duplicate-square`).

All sixteen certificates passed both maintained routes (`32/32` positive decisions), and
all `112/112` maintained sharp and gross controls (`224/224` route decisions) matched
their declared expectations in `out/maintained-receipt.json`. Every file’s exact least
wall clearance and exact least pair gap agree as exact fractions across clean-room
Method A, `exact_verify`, and `independent` (`32/32` route pairs, zero mismatches).

## The Sides, Prints, Points, and Views

`compare_houses.py` checked the exact arithmetic of the headers, 12-place ceilings,
80-digit `.exact.txt` points, and regularized views:

- **Header sides and 12-place ceilings.** Every $S'$ decimal printed in issue #1135’s
  certificates table equals the header fraction exactly to all 30 places (29 places at
  234, whose denominator is $10^{29}$). Every 12-place ceiling matches issue #1135’s
  claims table.
- **Dilation from `.exact.txt`.** Each primary certificate’s side $S$ equals
  $(1 + 10^{-20}) S^*$ rounded up at 30 places, where $S^*$ is the side in
  `sNNN_1204.exact.txt`: $S - (1 + 10^{-20}) S^*$ lies between $2.82 \times 10^{-31}$
  (at 271) and $9.58 \times 10^{-31}$ (at 229).
- **Regularized views.** At every count, `sNNN_1204_regularized.cert` states the exact
  same rational header side as `sNNN_1204.cert` and pairs one to one with it under
  `devtools.measure_identity`, with zero squares turned beyond $1^\circ$ (largest
  rattler/flat-motion move $0.0169$ at 240 up to $0.4682$ at 261). At 308, the primary
  and regularized certificates have identical coordinates and orientations under the
  identity symmetry (`largest_move = 0`, `largest_turn_degrees = 0`), differing only in
  their 59-byte comment line (`48,192` vs `48,251` bytes), matching the issue’s note
  that 308 is rigid.
- **Minor finding at 308 (F3).** Issue #1135’s claims table lists `17.997149121275` as
  “register before it” for 308. On `main` (`da68599e`), `n-308.md` (T-221) holds
  $3599429824254181747030632150463 / (2 \cdot 10^{29}) = 17.997149121270908735\ldots$,
  whose 12-place ceiling is `17.997149121271` ($3.77 \times 10^{-12}$ lower).
  The figure `17.997149121275` comes from the binary64 store entry
  `"s": 17.99714912127468` in `s308_1204_prior.json` (`s308_1204_vs_prior.json` carries
  the correct T-221 side).
  At the other seven counts, “register before it” matches `main`’s 12-place ceiling
  exactly.
- **Non-KKT disclosure at 261 (F4).** Issue #1135 discloses that `s261_1204.cert` is not
  a KKT point and not shown to be a local minimum because one solver contact is open by
  $1.2 \times 10^{-6}$ (`s261_1204.json` records
  `released_pairs: [[0, 184, 1.171138300466449e-06, ...]]`). Exact separating-axis
  evaluation on `s261_1204.cert` confirms that squares 1 and 185 (0-based 0 and 184)
  have exact gap $1.171138300466459 \times 10^{-6}$. Because a finite packing
  certificate proves $s(261) \le S$ without requiring local optimality, the upper bound
  stands cleanly; the register entry should record that no KKT or local-minimum claim is
  made.

## Against the Standing Houses

Every certificate strictly lowers both the verified upper bound and the reported upper
bound on `main` (`da68599e60`), and none falls inside its predecessor’s contraction
margin under Option D (`devtools.contraction_margin`):

| n | Standing house on `main` | House 12-place ceiling | Exact gain over verified | House contraction margin | Gain / margin | Option D restatement |
| ---: | --- | --- | --- | --- | --- | --- |
| 209 | T-174 | 14.946223226447 | $4.900785 \times 10^{-3}$ | 0 (pair 194, 198 touches) | $\infty$ | no |
| 229 | T-225 | 15.650161513877 | $3.434317 \times 10^{-4}$ | $1.565016 \times 10^{-19}$ | $2.19 \times 10^{15}$ | no |
| 234 | T-101/T-155 | 15.822875655533 | $1.832068 \times 10^{-2}$ | $1.582288 \times 10^{-19}$ | $1.16 \times 10^{17}$ | no |
| 240 | T-174 | 15.969685337531 | $5.091750 \times 10^{-3}$ | 0 (pair 233, 234 touches) | $\infty$ | no |
| 261 | T-174 | 16.678779875343 | $7.754663 \times 10^{-3}$ | $7.186570 \times 10^{-88}$ | $1.08 \times 10^{85}$ | no |
| 271 | T-219 | 16.948947733714 | $7.705343 \times 10^{-6}$ | $1.694895 \times 10^{-19}$ | $4.55 \times 10^{13}$ | no |
| 273 | T-174 | 16.983925962651 | $5.806599 \times 10^{-3}$ | 0 (pair 251, 255 touches) | $\infty$ | no |
| 308 | T-221 | 17.997149121271 | $1.595074 \times 10^{-3}$ | $1.799715 \times 10^{-19}$ | $8.86 \times 10^{15}$ | no |

**Option D at 271 (`contraction-n271-T219-vs-1135.json`).** Running
`devtools.contraction_margin` with both maintained routes enabled on `T-219`
(`packet:evand-n271-2026-10-17`) against `s271_1204.cert` confirms that T-219 contracts
by $1 - \lambda^* = 10^{-20}$ (binding pair 200 and 206) for a contraction margin of
$1.694895 \times 10^{-19}$, with both `exact_verify` and `independent` accepting the
contracted packing. The gain $7.705343 \times 10^{-6}$ exceeds T-219’s entire slack by a
factor of $45{,}462{,}070{,}291{,}431.1$, ruling out any Option D restatement.

**Refutation of `n-234.md`’s conjectured optimum (F5).** On `main`,
`packing/frontier/n-234.md` records `conjectured_optimum: '15.82287565553229'` with
exact algebraic form $(29 + \sqrt{7})/2 = 15.822875655532295295250807876820\ldots$
(David Ellsworth, 2024). For $S_{234} = 1580455497748178104131245456063 / 10^{29}$,
exact rational arithmetic establishes $2 S_{234} - 29 > 0$ and
$7 - (2 S_{234} - 29)^2 > 0$, proving $S_{234} < (29 + \sqrt{7})/2$ with gap
$0.01832067805051425394\ldots$ ($\approx 1.832 \times 10^{-2}$). The import lane should
clear `conjectured_optimum` and the existing `mathematics` blocker in `n-234.md` on
adoption.

## Identity, Lineage, and Credit

`devtools.measure_identity` measured every primary certificate against the standing
house on `main` (for 234, against T-101’s exact certificate `n-234.cert`, since
`witnesses/known-best/n-234.yaml` is Kingbird’s decimal witness):

| n | House | Nearest centres 1-to-1 | Best sym | Beyond 0.1 | Beyond 0.01 | Largest move | Turned $> 1^\circ$ (centred) | Shared tilt angles ($\le 10^{-4\,\circ}$) | Classification |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 209 | T-174 | no | 5 | 136 | 160 | 1.0389 | 126 | 0 | new arrangement |
| 229 | T-225 | no | 2 | 87 | 114 | 0.8681 | 74 | 0 | new arrangement |
| 234 | T-101 | no | 1 | 111 | 227 | 1.1123 | 113 | 0 | new arrangement |
| 240 | T-174 | no | 2 | 152 | 166 | 1.1114 | 130 | 0 | new arrangement |
| 261 | T-174 | no | 5 | 130 | 197 | 1.1019 | 122 | 0 | new arrangement |
| 271 | T-219 | yes | 2 | 5 | 43 | 0.2757 | 34 | 3 | further arrangement (distinct local minimum) |
| 273 | T-174 | no | 2 | 178 | 197 | 1.0352 | 169 | 0 | new arrangement |
| 308 | T-221 | no | 1 | 190 | 209 | 1.1208 | 178 | 0 | new arrangement |

**Seven new arrangements.** At 209, 229, 234, 240, 261, 273, and 308, no symmetry of the
box pairs nearest centres one to one with the standing house; 87 to 190 squares move
beyond 0.1, 74 to 178 turn beyond $1^\circ$, and zero tilt angles are shared within
$10^{-4}$ degrees. All seven are new arrangements.

**271 and its Couzo/SQUISH lineage (F6).** At 271, `s271_1204.cert` pairs one to one
with T-219 under symmetry 2 (half turn), moving 5 squares beyond 0.1 (max 0.2757, RMS
0.0307) and turning 34 squares beyond $1^\circ$ (max $40.41^\circ$). Measured against
the earlier ancestors in `n-271.md`, it also pairs one to one with Francisco Couzo’s
T-161 (`#561`, 2 squares beyond 0.1, max 0.2762, RMS 0.0243, 34 turned beyond $1^\circ$)
and Nate Chaoweeraprasit’s SQUISH packing T-151 (`#500`, 2 squares beyond 0.1, max
0.2774, RMS 0.0231, 29 turned beyond $1^\circ$). Issue #1135 reports 7 squares beyond
0.1 and max 0.369 on regularized load-bearing squares; both measures place 271 past this
project’s 0.1 refinement threshold as a **further arrangement** (distinct local minimum)
continuing that lineage.

**Credit recommendation (F7).**

- At **209, 229, 234, 240, 261, 273, and 308**, the source reports no public packing as
  a start or ancestor: credit **Evan Daniel** (`Daniel`).
- At **271**, issue #1135 asks to keep Francisco Couzo’s `#561` (`T-161`) as start
  credit. Because `n-271.md` and `T-219` record that `#561` itself continued Nate
  Chaoweeraprasit’s `#500` SQUISH packing (`T-151`), by `attribution.md`’s chain rule
  the credit at 271 should name both antecedents (`Daniel after Couzo, Chaoweeraprasit`,
  or `Daniel after Couzo, Chaoweeraprasit, Levy` matching T-219).
- Avoid assigning a single union bibliography key carrying Couzo/Chaoweeraprasit to the
  other seven counts (the #914 F13 pattern).

## What the Checkers Share

- **Clean-room checker (`cleanroom_verify.py`).** Shares no code with
  `evand/square-packing`, `sqpack`, or `devtools`. Imports only Python’s standard
  library (`fractions.Fraction`). Method A and Method B share only the ASCII parser and
  square-basis builder; their non-overlap checks (exact SAT vs exact Sutherland–Hodgman
  convex clipping) are separate.
- **Maintained routes (`sqpack` + `independent`).** Read the certificates via
  `devtools.evand_exact_certificates` (whose line filter and corner expression share
  provenance with the producer’s format) and decide them with GMP exact rationals
  (`gmpy2`).
- **System family.** Issue #1135 states that the search, checks, and issue were done
  with Claude (Claude Code) under Evan Daniel’s direction.
  This review was written by a Gemini agent, a distinct system family from the
  producer’s.
- **Shared premises.** All checkers share the definition of a unit-square packing in
  $[0, S]^2$ and the half-angle tangent convention $t = \tan(\theta/2)$ with the
  counterclockwise sense (verified necessary by the reversed-sense control G3).

## Custody and Licence

- **Upstream pin.** `evand/square-packing` commit
  `e4fa0bc3cf12b7a3212a53608415cac8f541c0d8`.
- **Digests.** All sixteen SHA-256 digests computed by `cleanroom_verify.py` match the
  hex digests printed in issue #1135 byte for byte.
- **Licence.** `LICENSE` at the pin (1,068 bytes, SHA-256
  `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578`) is the MIT
  License, “Copyright (c) 2026 Evan Daniel”, permitting verbatim retention and
  redistribution.
- **Public priority context.** Issue #1135 notes that Kaggle’s per-puzzle leaderboard
  (side-only, no public coordinates) lists similar sides around $10^{-11}$ above these
  at 209, 229, 234, 240, 261, and 273, and lower unverified sides at 271 and 308. As
  public, verifiable packings, all eight beat every standing entry on `main`.

## Significance

**S3 confirmed** for this set of eight upper bounds.

- At **209, 229, 234, 240, 261, 273, and 308**, each certificate establishes the
  smallest verified side on record by a new arrangement that no symmetry pairs one to
  one with the standing house, with gains from $3.43 \times 10^{-4}$ to
  $1.83 \times 10^{-2}$. At **234**, the bound also refutes a catalogued conjectured
  optimum. That places all seven squarely in the register’s S3 family (matching T-230,
  T-248, T-257, and #914).
- At **271**, the certificate establishes a new record via a distinct local minimum
  ($7.71 \times 10^{-6}$ below T-219, $4.55 \times 10^{13}\times$ T-219’s slack, 5
  squares beyond 0.1 and 34 turned beyond $1^\circ$). T-219 itself—also a 1-to-1 further
  arrangement in the same Couzo/SQUISH family—stands at **S3**, so confirming **S3**
  across the eight-count batch is consistent with `n-271`’s precedent.
  Note for calibration (F8): if registered as a standalone single-count entry, 271’s
  1-to-1 pairing and $7.71 \times 10^{-6}$ gain sit near the S2/S3 boundary alongside
  single further arrangements such as T-264 ($6.48 \times 10^{-6}$, S2).
- **Not S4.** No new general theorem or published search method is claimed (issue #1135
  notes the population search details remain unpublished for now).

## Findings

| Id | Severity | Where | Finding |
| --- | --- | --- | --- |
| F1 | note | all sixteen `.cert` files | exact valid packings at their header sides by clean-room Method A, Method B, and both maintained `sqpack` routes; all 16 SHA-256 digests match issue #1135 |
| F2 | note | sharp and gross controls | 112 clean-room controls (including $10^{-30}$ past wall/pair contact and reversed sense) and 112 maintained sharp/gross controls across both routes match pre-declared verdicts |
| F3 | minor (author) | issue #1135 claims table, `n = 308` row | “register before it” prints `17.997149121275` (from binary64 `s308_1204_prior.json`: `17.99714912127468`); `main`’s T-221 exact bound rounds up at 12 places to `17.997149121271` ($3.77 \times 10^{-12}$ lower) |
| F4 | note (author; records) | `s261_1204.cert` and issue #1135 | valid exact rational bound; non-KKT disclosure verified (squares 1 and 185 open by $1.171138 \times 10^{-6}$); record no local-optimality claim |
| F5 | note (records) | `packing/frontier/n-234.md` | exact integer proof that $S_{234} < (29 + \sqrt{7})/2$ by $1.832 \times 10^{-2}$; refutes `conjectured_optimum` and clears the existing `mathematics` blocker |
| F6 | note (records) | `s271_1204.cert` vs T-219, T-161, T-151 | distinct local minimum far below T-219’s contraction margin ($4.55 \times 10^{13}\times$ slack, not Option D); pairs 1-to-1 with T-219 (5 squares $> 0.1$, 34 turned $> 1^\circ$) and with Couzo’s T-161 / SQUISH T-151 |
| F7 | note (records) | credit and bibliography entries | keep per-lineage credits: `Daniel` at the seven new arrangements, and `Daniel after Couzo, Chaoweeraprasit` (matching T-219’s chain) at 271 |
| F8 | note (records) | significance at 271 | S3 confirmed for the batch and matching T-219; note S2/S3 boundary calibration if 271 is scored standalone |
| F9 | note | regularized views | all eight views match their primary certificate’s exact side; at 308, the view is coordinate- and orientation-identical to the primary certificate |
| F10 | note | custody and licence | MIT `LICENSE` verified at `e4fa0bc3`; all sixteen file digests match issue #1135 |

## Questions for the Author

1. At 308, was `17.997149121275` in the claims table taken from the binary64 store entry
   in `s308_1204_prior.json` (`17.99714912127468`) rather than T-221’s exact certificate
   side (`17.997149121270908735…`, 12-place ceiling `17.997149121271`, which
   `s308_1204_vs_prior.json` uses)?
2. At 271, since T-219 and `n-271.md` trace Couzo’s `#561` start back to Nate
   Chaoweeraprasit’s SQUISH `#500` packing (`T-151`), are you comfortable keeping both
   Couzo and Chaoweeraprasit in the start-credit chain at 271 (matching T-219)?

## What I Ran

All runs used CPython 3.14.7 (`packing/.venv/bin/python3`) on macOS. Scripts and
receipts are stored in
[`packing/resources/web/evand-1135-review-2026-12-06/`](../../../packing/resources/web/evand-1135-review-2026-12-06/README.md).

| Program | Receipt | Outcome | Wall time |
| --- | --- | --- | ---: |
| `cleanroom_verify.py` (`python3 -I -B`, 4 workers) | `out/cleanroom-receipt.json` | 18/18 self-tests, MIT licence, 16/16 digests, 16/16 exact packings (Method A and Method B agree on all 517,408 pairs), 112/112 sharp and gross controls | 348.3 s |
| `maintained_verify.py` (4 workers, GMP exact backend) | `out/maintained-receipt.json` | 16/16 certificates accepted by both `exact_verify` and `independent` (exact wall and pair margins match clean-room fractions 32/32), 112/112 maintained sharp and gross controls (224/224 route verdicts) as expected | 868.4 s |
| `devtools.contraction_margin` (`n = 271`, T-219 vs `s271_1204.cert`, full routes) | `out/contraction-n271-T219-vs-1135.json` | margin $1.694895 \times 10^{-19}$, gain $7.705343 \times 10^{-6}$, `gain_over_margin` $4.55 \times 10^{13}$, `within_margin` false, both routes accept | 37.9 CPU-s |
| `compare_houses.py` (`devtools.measure_identity` + `devtools.contraction_margin` across all 8 counts) | `out/house-comparison.json`, `out/subreceipts/*.json` | all 8 strictly beat `main`, 0 Option D restatements, 234 conjecture refuted exactly, 261 open contact measured, 308 rigidity and prior-side discrepancy verified | 570.0 s |

## Verdict

**Accepted at all eight counts (at 308 with minor finding F3).** Each primary
certificate and each regularized display view establishes $s(n) \le S$ at its exact
header rational side by independent clean-room exact rational arithmetic (separating
axes and convex polygon clipping) and by both maintained exact routes of this
repository, with all sharp and gross negative controls passing.

Mapped to the project’s epistemic ladders, this review supports **V3/C3** (confirmed,
independently re-implemented, clean room, by a distinct AI system family from the
producer’s) and **S3** across the eight bounds once the import lane registers the
packets and review evidence.
V4/C4 would require a second accepted adversarial review and a human oversight record.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
