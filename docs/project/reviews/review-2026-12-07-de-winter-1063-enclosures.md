# Review of the Thirteen Supplementary Rational Enclosures in Issue 1063

**Verdict: Accepted (`V3/C3`) for finite feasibility at all 13 counts.** All 13 retained
rational enclosures supplied by Joost de Winter in
[jlevy/squares#1063](https://github.com/jlevy/squares/issues/1063) (`n = 105, 127, 130,
156, 180, 182, 260, 270, 272, 299, 304, 307, 308`) pass a clean-room exact `Fraction`
verification covering all 2,900 unit squares, 46,400 vertex-wall inequalities, 358,214
unordered square pairs, 78 per-count sharp and gross controls, and 4 synthetic boundary
controls.
Each enclosure proves a valid finite upper bound `s(n) <= S` strictly below its
submitted input and strictly below the prior registered house contracted to first
contact, while leaving every count’s 12-place upward decimal ceiling unchanged and
preserving all standing construction credits.
No local or global optimality is claimed.

Reviewer: Stage 4 blind clean-room review lane (`think-3iqa`, 7 December 2026). The
retained
[review packet](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/supplements/review/README.md)
holds the pre-execution frozen verifier
([`frozen/verify.py.txt`](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/supplements/review/frozen/verify.py.txt),
`sha256` `03b1a0ad461889b072b831b654ae4835e3024911ec93d4985fda17d65710a63b`, frozen at
`2026-12-07T08:25:50Z`), the portable copy (`tools/verify.py.txt`), the predeclared
[control specification](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/supplements/review/controls.md),
and the full mathematical receipt
([`results/independent-feasibility.json`](../../../packing/resources/web/de-winter-1060-1063-2026-11-21/supplements/review/results/independent-feasibility.json)).
The verifier ran under Python 3.14.7 with `-I -B` (standard library only, zero imports
from `sqpack`, `devtools`, or any producer script) and finished all 13 counts and 82
controls in 137.24 wall seconds.

## Exact Argument and Coverage

Each retained `supplements/<n>/candidate.json.gz` records the exact rational side `S`
and `n` rows `(cx, cy, t)` where `(cx, cy)` is a square’s rational center and `t` is its
rational half-angle tangent.
Setting `d = 1 + t^2`, `c = (1 - t^2)/d`, and `s = 2t/d`, the vectors `u = (c, s)` and
`v = (-s, c)` satisfy `|u|^2 = |v|^2 = c^2 + s^2 = 1` and `u . v = 0` identically in
exact rational arithmetic.
The four vertices `center +- u/2 +-
v/2` therefore form an exact unit square without trigonometric approximation.

1. **Containment (`16n` inequalities).** Every vertex `(vx, vy)` satisfies
   `0 <= vx <= S` and `0 <= vy <= S` in exact `Fraction` arithmetic.
   Convexity of the unit square then proves containment of the entire closed square in
   `[0, S] x [0, S]`. Every enclosure achieves exact minimum wall clearance `0`.
2. **Interior disjointness (`n(n-1)/2` unordered pairs).** Pairs whose axis-aligned
   bounding boxes are strictly separated (`max_x[i] < min_x[j]` or symmetric) already
   have an exact coordinate separating axis.
   Every remaining pair (including any pair whose bounding boxes touch) is projected
   onto all four exact unit edge normals `u_i, v_i, u_j, v_j` and tested for
   `max gap >= 0`. By the separating-axis theorem for convex polygons, `max gap >= 0` is
   both necessary and sufficient for disjoint interiors.
3. **Source integrity and ceiling preservation.** Every retained `candidate.json.gz` and
   `input.json.gz` matches its pinned byte count and SHA-256 in `acquisition.json`, each
   candidate’s `input_sha256` matches its retained input, `0 < S < original_side`, and
   exact upward rounding to 12 decimal places agrees with the submitted input at all 13
   counts.

| Count | Prior house | 12-place ceiling | 16-place ceiling | Delta beyond prior first contact | Pairs (AABB / SAT) | Touching pair | Wall eq. | Controls | Wall (s) |
| --- | --- | --- | --- | ---: | --- | --- | ---: | --- | ---: |
| 105 | `T-229` | `10.789303783743` | `10.7893037837429754` | `1.204e-34` | 5,460 (5,351 / 109) | `(47, 73)` | 62 | 6/6 | 0.53 |
| 127 | `T-330` / `T-341` | `11.800793726615` | `11.8007937266149623` | `8.239e-19` (`1.257e-34` vs `T-341`) | 8,001 (7,798 / 203) | `(43, 49)` | 8 | 6/6 | 7.05 |
| 130 | `T-259` | `11.902430645983` | `11.9024306459820158` | `3.171e-14` | 8,385 (8,298 / 87) | `(36, 102)` | 72 | 6/6 | 0.78 |
| 156 | `T-315` | `12.977053087495` | `12.9770530874946163` | `4.158e-32` | 12,090 (11,931 / 159) | `(77, 130)` | 28 | 6/6 | 2.95 |
| 180 | `T-316` | `13.915618502788` | `13.9156185027873162` | `1.860e-23` | 16,110 (15,990 / 120) | `(2, 105)` | 80 | 6/6 | 0.77 |
| 182 | `T-243` | `13.970916436215` | `13.9709164362146788` | `1.242e-34` | 16,471 (16,286 / 185) | `(177, 178)` | 35 | 6/6 | 2.44 |
| 260 | `T-318` | `16.633520939840` | `16.6335209398397507` | `1.010e-14` | 33,670 (33,314 / 356) | `(91, 112)` | 3 | 6/6 | 13.27 |
| 270 | `T-332` | `16.927314216352` | `16.9273142163517014` | `4.724e-18` | 36,315 (35,680 / 635) | `(220, 230)` | 12 | 6/6 | 70.58 |
| 272 | `T-322` | `16.965501175831` | `16.9655011758302151` | `3.879e-17` | 36,856 (36,605 / 251) | `(205, 209)` | 47 | 6/6 | 2.53 |
| 299 | `T-333` | `17.793636991744` | `17.7936369917430406` | `5.094e-69` | 44,551 (44,232 / 319) | `(261, 263)` | 104 | 6/6 | 6.66 |
| 304 | `T-273` | `17.920944093341` | `17.9209440933402421` | `2.004e-34` | 46,056 (45,728 / 328) | `(248, 251)` | 3 | 6/6 | 10.92 |
| 307 | `T-326` | `17.979230960384` | `17.9792309603838833` | `1.338e-15` | 46,971 (46,664 / 307) | `(173, 185)` | 102 | 6/6 | 5.99 |
| 308 | `T-221` | `17.997149121271` | `17.9971491212709088` | `1.960e-34` | 47,278 (46,539 / 739) | `(169, 170)` | 10 | 6/6 | 12.75 |

## Sharp Controls

All 4 predeclared synthetic unit controls (`eps = 10^-80`, axis-aligned and 3-4-5
rotated) and all 78 per-count controls (`eps = 10^-30`, six controls per count) passed:

- `side_shrink_past_wall_contact`: shrinking `S` by `10^-30` was refused as `container`
  with exact clearance `-10^-30` at all 13 counts.
- `square_push_past_wall_contact`: pushing the binding wall-contact square outward by
  `10^-30` was refused as `container` with exact clearance `-10^-30` at all 13 counts.
- `tightest_pair_closed_past_contact`: shifting the first square of the touching pair
  inward along its exact unit separating normal by `10^-30` was refused as `overlap`
  with exact post-shift pair gap `-10^-30` at all 13 counts.
- `square_enlarged_past_pair_contact`: growing a touching square’s half-edge by `10^-30`
  was refused with both `shape` and `overlap` at all 13 counts.
- `duplicate_square` and `outside_container`: both gross controls were refused at all 13
  counts (`min_sat_gap = -1` and `container`, respectively).

In addition to the clean-room verifier, the maintained exact GMP routes (`exact_verify`
and `independent`, via `gmpy2 2.3.1` in `devtools.de_winter_1063_source`) independently
accepted all 13 original certificates and refused both standard gross controls at every
count, complementing the previously retained 11-control maintained receipt at `n = 105`
(`supplements/105/sharp-controls.json`).

## Option D Comparison, Exact Finding at `n = 127`, and Credit

1. **Option D (`think-b0w5`).** All 13 enclosures lie strictly below the prior house
   witness contracted to first contact (`receipts/1063-first-contact-comparison.json`),
   so each is a new finite rational upper bound rather than a restatement of padding.
2. **Exact rational correction at `n = 127`.** An earlier audit note based on binary64
   rounding stated that `T-341` (23 November 2026) beat issue 1063 at `n = 127`. Exact
   rational arithmetic shows the opposite:
   - `T-341` side: `11.800793726614962238623103308879`
   - Issue 1063 side: `11.800793726614962238505095371612...`
   - Exact difference: issue 1063 is `1.1800793726692046e-19` **smaller** than `T-341`,
     and `1.2566915597727016e-34` strictly below `T-341` contracted to first contact
     (squares 8 and 9). In the current adoption pass, `n = 127` is staged in
     `select_houses.PENDING_ADOPTION` (keeping `T-341` in place pending disposition
     alongside the December wave) and `n = 308` is staged in
     `select_houses.PENDING_ADOPTION` because `#1135` (`T-354`, December wave) lowers
     `n = 308` by `1.6e-3`.
3. **Attribution and pose identity.** The retained pose comparison
   (`receipts/1063-prior-house-pose-identity.json.gz`) confirms bijective nearest-center
   correspondence with the prior house at all 13 counts, with largest center move
   `0.04834` (at `n = 130`) and no turn above one degree.
   Standing construction credits (`found_by` and `improved_by`) remain unchanged at
   every adopted count; Joost de Winter is credited for the exact rational enclosures.

## Trust Boundary and Disposition

There are no blocking mathematical findings.
The clean-room verifier shares only the separating-axis theorem and Python’s standard
`fractions.Fraction` with the maintained routes, and shares no source code with
`sqpack`, `devtools`, or the producer.
Together with the maintained exact GMP replays and sharp controls, this supports
registration as `T-369` at `V3/C3` (significance `S1`, because every 12-place displayed
ceiling is unchanged) and house adoption at the 11 counts
`105, 130, 156, 180, 182, 260, 270, 272,
299, 304, 307` with mandatory regularization.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
