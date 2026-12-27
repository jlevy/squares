# Exact $\mathbb{Q}(\sqrt{2})$ Upper Bound at $n = 295$ (Issue #1449): Stage 4 Verification

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1449](https://github.com/jlevy/squares/issues/1449) (Joost de Winter, filed under `JoostdeWinter641` merged with `Joost de Winter` per owner decision A2, `JoostdeWinter/square-packing` commit `4d6eee8452be668e85e58aa1da9be3ebe4be094e`, `n295_dec25/`, MIT licence; AI assistance disclosed: Claude Opus 5.6 under the direction of Joost de Winter). **Beads:** `think-9g32`, `think-752p`.

**Verdict: accepted (`V3/C3`, `S3`).** The exact $\mathbb{Q}(\sqrt{2})$ packing establishes

$$s(295) \le \frac{17 + 13\sqrt{2}}{2} = 17.692388155425117817210976707363\dots$$

(12-place ceiling `17.692388155426`, 16-place outward display `17.6923881554251179`), beating the standing house best packing `T-370` (`17.6980429293570371`) by **`0.0056547739319192...`** across 139 axis-parallel and 156 $45^\circ$-tilted unit squares with coordinates in $\frac{1}{4}\mathbb{Z}[\sqrt{2}]$.

## Custody and Priority Note

All 8 files in `n295_dec25/SHA256SUMS` matched their pinned SHA-256 digests. Square-by-square comparison confirmed zero mismatches across all 295 squares between `n295_exact.json` and `n295.yaml` (`Witness/v2`, `scalar.kind: algebraic-number-field`, `minimal_polynomial: [1, 0, -2]`, `isolating_interval: [1, 2]`, `representation: center-basis`).

The source notes that unverified Kaggle per-puzzle leaderboard scores reached `17.692388155425` earlier without public coordinates and claims no priority or optimality. Per owner decision A2 (`think-752p`, 2026-12-27), unverified leaderboard scores without public coordinates do not block registration and are noted in prose.

## Independent Audit & Three-Route Exact Verification

1. **Author's exact $\mathbb{Q}(\sqrt{2})$ checker (`n295_dec25/verify.py`, 37 lines):** Audited line by line. Uses `fractions.Fraction` throughout with exact sign testing (`a^2 - 2b^2` for opposite signs), exact containment checks in $[0, L]^2$, and exact Separating Axis Theorem checks across all $\binom{295}{2} = 43,365$ unordered pairs (`0/0`, `45/45`, and `0/45` cases). Ran cleanly: `VERIFIED: 295 unit squares in a square of side 17/2 + 13/2*sqrt(2) = 17.69238815542512` (`43,365` pairs, `918` touching).
2. **Route 1 (`packing-witness verify`, `sqpack.witness`):** Verified unmodified geometry in `n295.yaml` (after normalizing `claim.coordinate_provenance` from `verified` to `reported` because upstream `n295.yaml` omits a `certificate:` record): `VERIFIED`, `method: exact-algebraic`, `pairs tested: 43365`, exact side `17.6923881554251178172109767073630375107028671899`.
3. **Route 2 (`devtools.check_algebraic_witness_independent`):** Independent algebraic verifier passed (`VERIFIED: 295 squares, 1206 pairs decided exactly, 42159 separated by the sweep`, `minimum pair gap: 0.000000e+00`, retained in [`packing/resources/web/de-winter-1449-n295-review-2026-12-27/independent-algebraic-verify.log`](../../../packing/resources/web/de-winter-1449-n295-review-2026-12-27/independent-algebraic-verify.log)).
4. **Planted negative controls on both routes** (retained in [`packing/resources/web/upper-bounds-1443-1474-review-2026-12-27/route2-r1318-exact-and-1449-controls.log`](../../../packing/resources/web/upper-bounds-1443-1474-review-2026-12-27/route2-r1318-exact-and-1449-controls.log)):
   - `shrink-side` (`side: [8499/1000, 13/2]`): refused by both `packing-witness verify` (`rc=1`) and `check_algebraic_witness_independent` (`rc=1`).
   - `nudge-overlap` (shift square 1 center by `+1/1000`): refused by both routes (`rc=1`).
   - `bad-basis-norm` (distort basis vector of square 1): refused by both routes (`rc=1`).

## Epistemic Rung

`V3/C3`, `S3`, independently confirmed on two exact algebraic routes (`sqpack.witness` and `devtools.check_algebraic_witness_independent`) plus the source's exact $\mathbb{Q}(\sqrt{2})$ checker, with 3/3 planted controls refused by both maintained routes.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
