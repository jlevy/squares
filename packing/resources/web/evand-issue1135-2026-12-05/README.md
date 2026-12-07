# Evan Daniel’s Certificates at 209, 229, 234, 240, 261, 271, 273 and 308 at e4fa0bc3

This packet retains the sixteen certificate files (eight primary certificates and eight
same-side regularized display views), `LICENSE`, and `CREDITS.md` from Evan Daniel’s
[evand/square-packing](https://github.com/evand/square-packing/tree/e4fa0bc3cf12b7a3212a53608415cac8f541c0d8/search/packer/candidates)
at commit `e4fa0bc3cf12b7a3212a53608415cac8f541c0d8` (committed 2026-12-05T09:54:36Z for
`229` and `261`, preceded by `7691b76e957deea400793ef52687fabf1642464b` at
2026-12-05T09:14:13Z for `209`, `234`, `240`, `271`, `273`, and `308`).
Issue [#1135](https://github.com/jlevy/squares/issues/1135) reports all eight bounds.

## What the Source Claims

Each certificate gives `n` unit squares as rational centres `(x, y)` and rational
half-angle tangents $t = \tan(\theta/2)$ inside $[0, S]^2$. Issue #1135 prints each bound
rounded up at 12 decimal places and makes no global optimality claim.

| n | Certificate | Exact side (header) | #1135 prints | Source notes |
| ---: | --- | --- | --- | --- |
| 209 | `s209_1204.cert` | `3735330610314825174168345231607/(2.5*10^29)` | 14.941322441260 | exact KKT point; new arrangement; regularized view at same side |
| 229 | `s229_1204.cert` | `15649818082209987009755870458561/10^30` | 15.649818082210 | exact KKT point; new arrangement; regularized view at same side |
| 234 | `s234_1204.cert` | `1580455497748178104131245456063/10^29` | 15.804554977482 | exact KKT point; new arrangement; refutes `(29+sqrt(7))/2` |
| 240 | `s240_1204.cert` | `3991148396884170024037178446587/(2.5*10^29)` | 15.964593587537 | exact KKT point; new arrangement; regularized view at same side |
| 261 | `s261_1204.cert` | `16671025212808222243424797933341/10^30` | 16.671025212809 | valid packing; disclosed non-KKT (pair 1–185 open by `1.17e-6`); no local-min claim |
| 271 | `s271_1204.cert` | `16948940028371125146630101077623/10^30` | 16.948940028372 | exact KKT point; further arrangement continuing Couzo `#561` / SQUISH `#500` |
| 273 | `s273_1204.cert` | `679124774537204479195882034159/(4*10^28)` | 16.978119363431 | exact KKT point; new arrangement; regularized view at same side |
| 308 | `s308_1204.cert` | `17995554047368946461081105844977/10^30` | 17.995554047369 | exact KKT point; rigid; regularized view identical to primary |

The author discloses that the search, checks, and issue were prepared with Claude under
Evan Daniel’s direction and that KKT / local-optimality diagnostics are 80-digit
numerical evidence rather than interval proofs. On 5 December 2026 Joost de Winter
commented on #1135 confirming an independent replay of all eight certificates. Those
statements are the authors’; no source program ran here.

## Retained Here

`devtools.acquire_source` wrote this packet from
[acquisition/declaration.json](acquisition/declaration.json), binding every retained file
to its Git blob at `e4fa0bc3cf12b7a3212a53608415cac8f541c0d8`:

- **Retained under [source/](source/):** 18 files (655,276 bytes): `LICENSE` (MIT,
  Copyright (c) 2026 Evan Daniel), `CREDITS.md`, the eight primary certificates
  `search/packer/candidates/s{209,229,234,240,261,271,273,308}_1204.cert`, and the eight
  same-side `*_1204_regularized.cert` display views.
- **Pinned by digest only:** `search/exact/verify_cert.py` and `search/exact/verify_cert2.py`
  (6,502 bytes), byte-identical to the copies retained in
  [evand-n183-subgrid-2026-10-19](../evand-n183-subgrid-2026-10-19/README.md) and never
  executed here.
- **Manifest and record:** [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256)
  and [acquisition/sources.json](acquisition/sources.json).

## Against the Record

[acquisition/claims.json](acquisition/claims.json) records the frozen comparison
(`devtools.upper_bound_reports evand-issue1135-2026-12-05 check-claims`, read at `main`
`2f1dfb8e65` on 7 December 2026). All eight primary certificates round up at 12 places to
the sides printed on #1135 and strictly improve the standing verified and reported upper
bounds on `main` (at 234, exact integer arithmetic also proves $S_{234} < (29 + \sqrt{7})/2$,
refuting the catalogued conjectured optimum).

## Independent Verification and Controls

1. **Maintained exact replay:** `devtools.upper_bound_reports evand-issue1135-2026-12-05 certify`
   decided all eight primary certificates on both maintained exact routes
   (`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent`) with
   duplicate-square and outside-container negative controls in
   [receipts/exact-certification.json.xz](receipts/exact-certification.json.xz).
2. **Sharp controls:** `devtools.upper_bound_reports evand-issue1135-2026-12-05 sharp-controls`
   exercised wall-contact, tightest-pair-contact, and near-wall controls at contact and
   $10^{-30}$ past contact on both routes in `receipts/sharp-controls-n*.json`.
3. **Blind Stage 4 review (`V3/C3`, `S3`):** The independent clean-room mathematical
   review [review-2026-12-06-evand-1135-eight.md](../../../../docs/project/reviews/review-2026-12-06-evand-1135-eight.md)
   (receipts and programs in
   [evand-1135-review-2026-12-06](../evand-1135-review-2026-12-06/README.md)) accepted all
   sixteen certificates via a clean-room standard-library checker (exact SAT and exact
   Sutherland–Hodgman clipping across all 517,408 unordered pairs) plus 112 clean-room
   and 112 maintained controls, and confirmed identity, lineage, credit, and Option D
   contraction margins across all eight counts.
4. **Identity and Option D measurements:** [measure/](measure/) retains the
   `devtools.measure_identity` and `devtools.contraction_margin` receipts for all eight
   counts against their prior houses (and for `n = 271`, also against T-161 and T-151).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
