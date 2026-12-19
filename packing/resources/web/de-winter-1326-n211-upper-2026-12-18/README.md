# Joost de Winter’s 211-Square Asymmetric Pinwheel Certificate (#1326)

This packet retains `LICENSE`, `n211/README.md`, `n211/SHA256SUMS`, and the exact
rational Witness/v2 center-basis certificate `n211/n211-basis.yaml` from Joost de
Winter’s
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/d5f316a44efd4cda2cb4bc5ca0c287c1457686ee/n211)
at commit `d5f316a44efd4cda2cb4bc5ca0c287c1457686ee` (committed 2026-12-18T08:43:47Z).
Issue [#1326](https://github.com/jlevy/squares/issues/1326) reports the bound.

## What the Source Claims

`n211/n211-basis.yaml` states 211 unit squares as rational centres `(x, y)` and rational
half-angle tangents $t = \tan(\theta/2)$ inside $[0, S]^2$ with exact side
$149932696843936747609425548355650487441842943760472731838018799395924477 / 10^{70}$
(16-place ceiling `14.9932696843936748`, 12-place ceiling `14.993269684394`), $2.799419
\times 10^{-4}$ below the standing `T-188` packing.

Issue #1326 discloses that GPT-6.3 Astra did the work under Joost de Winter’s direction,
inspired by Evan Daniel’s $n = 157$ and $n = 308$ pinwheels and issue #1278, and claims
feasibility only (no optimality claim). Those statements are the author’s; no source
program ran here.

## Retained Here

`devtools.acquire_source` wrote this packet from
[acquisition/declaration.json](acquisition/declaration.json), binding every retained and
pinned-only file to its Git blob at `d5f316a44efd4cda2cb4bc5ca0c287c1457686ee`:

- **Retained under [source/](source/):** 4 files (127,727 bytes): `LICENSE` (MIT,
  Copyright (c) 2026 Joost de Winter), `n211/README.md`, `n211/SHA256SUMS`, and
  `n211/n211-basis.yaml`.
- **Pinned by digest only:** 11 files (`n211/n211-corners.yaml`, `n211/n211.pin`,
  `n211/n211.png`, `n211/check.py`, `n211/vertices.py`, `n211/method/*`,
  `n211/n211-basis.json`, `n211/scores-2026-12-17.json`, `n211/Squares-LICENSE.txt`),
  never executed here.
- **Manifest and record:**
  [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) and
  [acquisition/sources.json](acquisition/sources.json).

## Against the Record

[acquisition/claims.json](acquisition/claims.json) records the frozen comparison
(`devtools.upper_bound_reports de-winter-1326-n211-upper-2026-12-18 check-claims`). The
certificate rounds up at 12 places to `14.993269684394` and strictly improves `T-188`.

## Independent Verification and Controls

1. **Maintained exact replay:** `devtools.upper_bound_reports
   de-winter-1326-n211-upper-2026-12-18 certify` decided the certificate on both
   maintained exact routes (`sqpack.witness.exact_verify` and
   `devtools.check_rational_witness_independent`) with duplicate-square and
   outside-container negative controls in
   [receipts/exact-certification.json.xz](receipts/exact-certification.json.xz).
2. **Sharp controls:** `devtools.upper_bound_reports
   de-winter-1326-n211-upper-2026-12-18 sharp-controls` exercised wall-contact,
   tightest-pair-contact, and near-wall controls at contact and $10^{-30}$ past contact
   on both routes in [receipts/sharp-controls.json](receipts/sharp-controls.json).
3. **Stage 4 review (`V3/C3`, `S3`):** The independent mathematical review
   [review-2026-12-19-de-winter-1326-n211-upper.md](../../../../docs/project/reviews/review-2026-12-19-de-winter-1326-n211-upper.md)
   verified exact feasibility across all 22,155 pairs (0 overlaps, 0 wall violations),
   confirmed exact ordered square-for-square agreement across `n211-basis.yaml`,
   `n211-corners.yaml`, and `n211.pin`, confirmed a new arrangement relative to `T-188`,
   and accepted the bound.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
