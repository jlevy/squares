# Evan Daniel’s Certificates at 155, 206, 271, 292, 306 and 308 at d9f827b1

This packet retains the twelve certificate files (six primary KKT certificates and six
same-side regularized display views), `LICENSE`, and `CREDITS.md` from Evan Daniel’s
[evand/square-packing](https://github.com/evand/square-packing/tree/d9f827b14804c6d5a673d00d898c116389ceb789/search/packer/candidates)
at commit `d9f827b14804c6d5a673d00d898c116389ceb789` (committed 2026-12-13T20:18:53Z).
Issue [#1243](https://github.com/jlevy/squares/issues/1243) reports all six bounds.

## What the Source Claims

Each certificate gives `n` unit squares as rational centres `(x, y)` and rational
half-angle tangents $t = \tan(\theta/2)$ inside $[0, S]^2$. Issue #1243 prints each bound
rounded up at 12 decimal places and makes no global optimality claim.

| n | Certificate | Exact side (header) | #1243 prints | Source notes |
| ---: | --- | --- | --- | --- |
| 155 | `s155_1213.cert` | `6475720304915926873673931375941/(5*10^29)` | 12.951440609832 | exact KKT point; new arrangement; regularized view at same side |
| 206 | `s206_1213.cert` | `743006671349788200303106355779/(5*10^28)` | 14.860133426996 | exact KKT point; new arrangement (search start: Francisco Couzo); regularized view at same side |
| 271 | `s271_1213.cert` | `16947786891163543611171899281043/10^30` | 16.947786891164 | exact KKT point; from-scratch uneven-arm pinwheel; regularized view at same side |
| 292 | `s292_1213.cert` | `17589053943331050005706866253627/10^30` | 17.589053943332 | exact KKT point; new arrangement (search start: Joost de Winter / Mishapolk); regularized view at same side |
| 306 | `s306_1213.cert` | `1796289796064818884026321684209/10^29` | 17.962897960649 | exact KKT point; new arrangement (search start: Francisco Couzo); regularized view at same side |
| 308 | `s308_1213.cert` | `4498353973334001125671937149741/(2.5*10^29)` | 17.993415893337 | exact KKT point; from-scratch uneven-arm pinwheel; regularized view at same side |

The author discloses that the search, checks, and issue were prepared with Claude (Claude
Code) under Evan Daniel’s direction (commit trailer `Co-Authored-By: Claude Fable 5.2`)
and that KKT / local-optimality diagnostics are 80-digit numerical evidence rather than
interval proofs. Those statements are the author’s; no source program ran here.

## Retained Here

`devtools.acquire_source` wrote this packet from
[acquisition/declaration.json](acquisition/declaration.json), binding every retained file
to its Git blob at `d9f827b14804c6d5a673d00d898c116389ceb789`:

- **Retained under [source/](source/):** 14 files (492,423 bytes): `LICENSE` (MIT,
  Copyright (c) 2026 Evan Daniel), `CREDITS.md`, the six primary certificates
  `search/packer/candidates/s{155,206,271,292,306,308}_1213.cert`, and the six same-side
  `*_1213_regularized.cert` display views.
- **Pinned by digest only:** `search/exact/verify_cert.py` and `search/exact/verify_cert2.py`
  (6,502 bytes), byte-identical to the copies retained in
  [evand-n183-subgrid-2026-10-19](../evand-n183-subgrid-2026-10-19/README.md) and never
  executed here.
- **Manifest and record:**
  [acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) and
  [acquisition/sources.json](acquisition/sources.json).

## Against the Record

[acquisition/claims.json](acquisition/claims.json) records the frozen comparison
(`devtools.upper_bound_reports evand-issue1243-2026-12-13 check-claims`). All six primary
certificates round up at 12 places to the sides printed on #1243 and strictly improve the
standing verified and reported upper bounds on `main` (`T-197`, `T-174`, `T-352`,
`T-323`, `T-174`, `T-354`).

## Independent Verification and Controls

1. **Maintained exact replay:** `devtools.upper_bound_reports evand-issue1243-2026-12-13
   certify` decided all six primary certificates on both maintained exact routes
   (`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent`) with
   duplicate-square and outside-container negative controls in
   [receipts/exact-certification.json.xz](receipts/exact-certification.json.xz).
2. **Sharp controls:** `devtools.upper_bound_reports evand-issue1243-2026-12-13
   sharp-controls` exercised wall-contact, tightest-pair-contact, and near-wall controls
   at contact and $10^{-30}$ past contact on both routes in
   `receipts/sharp-controls-n*.json`.
3. **Blind Stage 4 review (`V3/C3`, `S3`):** The independent clean-room mathematical
   review
   [review-2026-12-14-evand-1243-six-upper-bounds.md](../../../../docs/project/reviews/review-2026-12-14-evand-1243-six-upper-bounds.md)
   (receipts and programs in
   [evand-1243-review-2026-12-14](../evand-1243-review-2026-12-14/README.md)) accepted all
   twelve certificates via a clean-room standard-library checker (exact SAT and exact
   Sutherland–Hodgman clipping across all 206,064 unordered pairs) plus 22 synthetic
   self-tests and 120 subject controls, and confirmed identity, lineage, credit, and
   Option D contraction margins across all six counts.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
