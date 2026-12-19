# Joost de Winter’s Five Upper-Bound Certificates at 127, 232, 271, 306 and 308 (#1277)

This packet retains the five active MIT-licensed Witness/v2 center-basis certificates
(`n127.yaml`, `n232.yaml`, `n271.yaml`, `n306.yaml`, `n308.yaml`), `LICENSE`,
`under325_dec16/README.md`, `under325_dec16/SHA256SUMS`, and
`under325_dec16/credits/SOURCES.md` from Joost de Winter’s
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/15f6f778e136d1398b9eceb394fc1aceb8857836/under325_dec16)
at commit `15f6f778e136d1398b9eceb394fc1aceb8857836` (committed 2026-12-16T07:09:22Z).
Issue [#1277](https://github.com/jlevy/squares/issues/1277) reports the batch.

The sixth file in that commit, `under325_dec16/witnesses/n304.yaml` (and its donor
excerpt), is intentionally excluded from this packet: the author withdrew `n = 304` on
2026-12-16 (`2026-12-16T08:04:11Z`) and deleted it in commit `3304698149e9` after finding
that its donor patch came from a CC BY-SA 4.0 repository incompatible with MIT adoption.

## What the Source Claims

Each retained certificate states `n` unit squares as rational centres `(x, y)` and
rational half-angle tangents $t = \tan(\theta/2)$ inside $[0, S]^2$. Issue #1277 prints
each bound rounded up at 12 decimal places and makes no global optimality claim.

| n | Certificate | 12-place ceiling | Delta vs prior | Source notes |
| ---: | --- | ---: | ---: | --- |
| 127 | `under325_dec16/witnesses/n127.yaml` | 11.798204264379 | -2.589462e-3 below T-341 | new band arrangement (`de Winter`) |
| 232 | `under325_dec16/witnesses/n232.yaml` | 15.758852775263 | -6.788483e-4 below T-340 | new arrangement (`de Winter`) |
| 271 | `under325_dec16/witnesses/n271.yaml` | 16.945502780446 | -2.284111e-3 below T-406 | new arrangement (`de Winter`) |
| 306 | `under325_dec16/witnesses/n306.yaml` | 17.962897893543 | -6.710609e-8 below T-408 | refinement of Evan Daniel’s T-408 (`de Winter after Daniel`, `within_margin: false`) |
| 308 | `under325_dec16/witnesses/n308.yaml` | 17.993248956824 | -1.669365e-4 below T-409 | further arrangement of Evan Daniel’s T-409 (`de Winter after Daniel`) |

Issue #1277 discloses that GPT-6.3 Astra did the work under Joost de Winter’s direction.
Those statements are the author’s; no source program ran here.

## Retained Here

`devtools.acquire_source` wrote this packet from
[acquisition/declaration.json](acquisition/declaration.json), binding every retained file
to its Git blob at `15f6f778e136d1398b9eceb394fc1aceb8857836`:

- **Retained under [source/](source/):** 9 files (1,051,442 bytes): `LICENSE` (MIT,
  Copyright (c) 2026 Joost de Winter), `under325_dec16/README.md`,
  `under325_dec16/SHA256SUMS`, `under325_dec16/credits/SOURCES.md`, and the five active
  Witness/v2 center-basis certificates `under325_dec16/witnesses/n{127,232,271,306,308}.yaml`.
- **Manifest and record:**
  [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) and
  [acquisition/sources.json](acquisition/sources.json).

## Against the Record

[acquisition/claims.json](acquisition/claims.json) records the frozen comparison
(`devtools.upper_bound_reports de-winter-1277-five-upper-bounds-2026-12-16 check-claims`).
All five retained certificates round up at 12 places to the sides printed on #1277 and
strictly improve the standing verified upper bounds (`T-341`, `T-340`, `T-406`, `T-408`,
`T-409`).

## Independent Verification and Controls

1. **Maintained exact replay:** `devtools.upper_bound_reports
   de-winter-1277-five-upper-bounds-2026-12-16 certify` decided all five certificates on
   both maintained exact routes (`sqpack.witness.exact_verify` and
   `devtools.check_rational_witness_independent`) with duplicate-square and
   outside-container negative controls in
   [receipts/exact-certification.json.xz](receipts/exact-certification.json.xz).
2. **Sharp controls:** `devtools.upper_bound_reports
   de-winter-1277-five-upper-bounds-2026-12-16 sharp-controls` exercised wall-contact,
   tightest-pair-contact, and near-wall controls at contact and $10^{-30}$ past contact
   on both routes in `receipts/sharp-controls-n*.json`.
3. **Blind Stage 4 review (`V3/C3`):** The independent clean-room mathematical review
   [review-2026-12-16-de-winter-1277-six-upper-bounds.md](../../../../docs/project/reviews/review-2026-12-16-de-winter-1277-six-upper-bounds.md)
   (receipts and programs in
   [de-winter-1277-review-2026-12-16](../de-winter-1277-review-2026-12-16/README.md))
   independently decided every square, wall, and pair in exact `fractions.Fraction`
   arithmetic by both separating edge normals and exact polygon clipping (0
   disagreements), plus 8 synthetic self-tests and 42 subject controls across the batch,
   and confirmed identity, lineage, credit, and contraction margins.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
