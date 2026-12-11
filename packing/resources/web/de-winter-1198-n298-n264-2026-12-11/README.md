# Joost de Winter’s s(298) and s(264) Certificates of Issue 1198, at `62fed1f`

This packet retains the exact rational certificates and corner witnesses for $n = 298$
and $n = 264$ from
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7)
at commit `62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7` (committed 2026-12-11T06:20:26Z,
“Name the model in the n = 298 and n = 264 write-ups”, following
`76994f4b9e71ee84abaccd52a877f3a1e31a5c7a` at 06:19:13Z, “Add packings for n = 298 and
n = 264”), reported in
[jlevy/squares#1198](https://github.com/jlevy/squares/issues/1198) (filed
2026-12-11T06:22:44Z by GitHub account `JoostdeWinter641`, credit name Joost de Winter;
import bead `think-79k7`, registered as **T-390**).

## What the Source Claims

- **$n = 298$.** `n298/n298_exact.json` states 298 unit squares as centre and unit edge
  direction rows of exact rationals, with exact rational side
  $88884401946526105835859311191476457534534332630668167275071790170965979526105835859311191476457534534332630668167275071706286564033 / (5 \times 10^{129})$,
  terminating at 130 decimal places as `17.776880389305221167171862238295...`, whose
  12-place ceiling is `17.776880389306` and 16-place ceiling is `17.7768803893052212`.
  `n298/n298_witness.yaml` states the exact same 298-square packing as a corner
  `Witness/v2` of rationals.
- **$n = 264$.** `n264/n264_exact.json` states 264 unit squares as centre and unit edge
  direction rows of exact rationals, with exact rational side
  $41925721319287932840597853897229423100629330284234605631086979943174782287932840597853897229423100629330284234605631086940517453463 / (25 \times 10^{128})$,
  terminating at 130 decimal places as `16.770288527715173136239141558891...`, whose
  12-place ceiling is `16.770288527716` and 16-place ceiling is `16.7702885277151732`.
  `n264/n264_witness.yaml` states the exact same 264-square packing as a corner
  `Witness/v2` of rationals.
- **Construction and lineage.** Both folder READMEs describe constructions descending
  from T-333 ($n = 299$, itself built from diagonal slices of public Kaggle packings in
  Asterios Panoras’s compilation by prvsiyan, areebbb, jazivxt and alexchilton) by
  mirroring one half across a diagonal, followed by local search, linear-program
  refinement and 340-digit contact-equation solves. No formal proof of local or global
  optimality or rigidity is claimed.
- **Checkers and AI assistance.** Both folders include `verify_exact.py` and
  `check_area.py` and report `packing-witness verify --rational-backend gmp` returning
  `VERIFIED`. Issue #1198 and both READMEs disclose that the search, optimization,
  high-precision solution, rational certificates, repository files, checks and figures
  were produced with Claude Opus 5.5 (Anthropic) under Joost de Winter’s direction.
  Those statements are the author’s; no source program ran in writing this packet.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. The scope is the root `LICENSE` (MIT, 1,072 bytes, retained under
`source/LICENSE`) and the `n298/` and `n264/` folders. The two JSON certificates and two
YAML corner witnesses are stored as deterministic gzip under OR-18; the folder READMEs,
`REGISTRATION.md` and `SHA256SUMS` are retained plain. Both folders’ `verify_exact.py`
and `check_area.py` are byte-identical to the copies retained by
[de-winter-s90-64d5ee7-2026-11-15](../de-winter-s90-64d5ee7-2026-11-15/README.md) and
are pinned against those copies without execution; the raster figures and 250-digit
numerical solution files are pinned by digest only.

## Against the Record

[acquisition/claims.json](acquisition/claims.json) is the frozen comparison
(`devtools.upper_bound_reports check-claims`, read from `main` `8324d45ad` on 11 December
2026). `center-direction-json` reads each certificate and `witness-corners-opposite`
verifies exact equality with its corner witness twin.

| n | Side (16-place ceiling) | Standing house compared with | Relation |
| ---: | --- | --- | --- |
| 298 | `17.7768803893052212` | T-101 (`[Kingbird]`, `17.77817459305203`) | below by $1.294204 \times 10^{-3}$ |
| 264 | `16.7702885277151732` | T-355 (Kodaj / JoeGun / Özden / de Winter, `16.7721683022601861`) | below by $1.879775 \times 10^{-3}$ |

## Exact Replay and Controls

- `devtools.upper_bound_reports certify` decided both certificates and their
  duplicate-square and outside-container controls on both maintained exact routes:
  6 jobs, 473,814 pair decisions, 144.52 route CPU seconds
  ([receipts/exact-certification.json.xz](receipts/exact-certification.json.xz)). Both
  positives passed at exact wall clearance `0` and least pair gaps just below $10^{-60}$,
  and all four gross controls were refused on both routes. `check --replay` admitted both
  certificates and all 6 jobs.
- `devtools.upper_bound_reports sharp-controls` decided every sharp control at exact
  contact and $10^{-30}$ past it on both routes for both counts (`all_as_expected: true`,
  [receipts/sharp-controls-n264.json](receipts/sharp-controls-n264.json),
  [receipts/sharp-controls-n298.json](receipts/sharp-controls-n298.json)).
- `packing-witness verify --rational-backend gmp` returned `VERIFIED` on both corner
  witnesses (44,253 pairs at $n = 298$, 34,716 pairs at $n = 264$).

## Stage 4 Review, Identity and Option D

The accepted blind Stage 4 review (PR #1200, lane `r1198`,
[review-2026-12-11-de-winter-1198-n298-n264-upper.md](../../../../docs/project/reviews/review-2026-12-11-de-winter-1198-n298-n264-upper.md),
packet [de-winter-1198-review-2026-12-11](../de-winter-1198-review-2026-12-11/README.md))
independently decided all four data files with a frozen clean-room standard-library
checker by both separating edge normals and exact Sutherland–Hodgman clipping, passing
62/62 self-tests and 90 controls per count with zero unexpected outcomes and zero
blocking/major/minor findings (8 notes F1–F8). Its maintained `devtools.measure_identity`
and `devtools.contraction_margin` receipts confirm both packings are new arrangements
against the register at 298 and 264 and lie far outside the standing houses’ contraction
margins (`within_margin: false`: $7.3 \times 10^{15}\times$ T-101’s margin at 298,
$1.1 \times 10^{54}\times$ T-355’s margin at 264; own margins $1.678 \times 10^{-59}$ and
$1.577 \times 10^{-59}$).

## Compressed Files

| Stored file | Origin | Git blob of stored file | SHA-256 of decompressed source |
| --- | --- | --- | --- |
| `source/n264/n264_exact.json.gz` | upstream | `917f2ca0de06523c5af8b7c5247312f32b54e9be` | `aa5e53fd6aead7c101b395070dcd41c4683f13f2a82806290bb2a8189fb79db8` |
| `source/n264/n264_witness.yaml.gz` | upstream | `eef633deaae478198c443f93e0b124ae1598c44c` | `cdd0f1b330fcc8ca8cf69f9de23849be0792e25bbe8ff3650b55f52fc085aa78` |
| `source/n298/n298_exact.json.gz` | upstream | `0f2e24db65a917992feb454f2e490a09912853ec` | `f8702cee57fc9ada7a8d2e2fd0d711dd85ffe5c2896639de992ed7bd6370d39f` |
| `source/n298/n298_witness.yaml.gz` | upstream | `a7802c737a27866a84558ba997ee0e9c57b0759f` | `7b17528e7659474d32466357091ea56bce87c943570c58884518e76893ef53d1` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
