# Joost de Winter’s Certificate at 264 (#1127 Part 2, `f077f87`)

This packet retains `attachments/n264-rational.zip` (together with
`attachments/README.md` and `attachments/SHA256SUMS`) from
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/f077f8770257bf3c6e0a313f656aefa1449df6e9/attachments)
at commit `f077f8770257bf3c6e0a313f656aefa1449df6e9` (committed
2026-12-02T19:17:56Z, printed 20:17:56+01:00), reported in
[jlevy/squares#1127](https://github.com/jlevy/squares/issues/1127) Part 2 (filed
2026-12-02T19:27:19Z, superseding duplicate #1126 filed five minutes earlier).
Part 1 of #1127 (`attachments/exact-sides-11.zip`) is tracked separately under
`think-rtz9`.

| File | Git blob | SHA-256 | Bytes |
| --- | --- | --- | ---: |
| `attachments/n264-rational.zip` | `22364d8b54354ac46a03a3f625c80816567a9555` | `90e447c766008c37a563c2a6ff91ec13b0ac238a8fefb7ff8667addbc76bea6a` | 93,030 |
| `attachments/SHA256SUMS` | `8e7832a70edac48a58cc295f9ea501a710c803bd` | `c66c13727ea038c87796c09707c8cc11fdff57cfec86e7e9b3c9ead4817fd2bd` | 1,213 |
| `attachments/README.md` | `0b0546e827a728eecdaa3adfeac49f9b11361fbf` | `e23262f3f818cffe26b0b899d9fe7be79af6c0628ec4277c640e642574604a82` | 808 |
| `LICENSE` (pinned `identical_to` `de-winter-upper-bounds-227-229-260-2026-10-17`) | `17e795f2a70c232c04633f4d7318191f7c198abe` | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` | 1,072 |

Line 10 of `attachments/SHA256SUMS` matches `attachments/n264-rational.zip` byte for
byte. Inside the archive, `n264.cert` (87,646 bytes, SHA-256
`69a5d9e1fd9ecdb8411304635b65117e41edfed4a336aa1f673538d0025ce45e`) and `n264.yaml`
(139,183 bytes, SHA-256
`bc835328d77233763c25f402995323986d83f6b1dd980a5e1fed9e4f428dbb36`) declare the exact
same 264 unit squares and exact rational side.

## What the Source Claims

- **The side.** Both `n264.cert` (Evan Daniel’s half-angle rational format) and
  `n264.yaml` (`Witness/v2` `center-basis` format) declare exact rational side
  $S = 83860841511300930363919790351832592188547902717167023535503201798017 / (5 \times 10^{66})$,
  terminating at 67 decimal places as
  `16.7721683022601860727839580703665184377095805434334047071006403596034`, whose
  12-place ceiling is `16.772168302261` and 16-place ceiling is
  `16.7721683022601861`.
- **Lineage and public decimal comparator.** The archive’s `README.md` and
  `comparison.json` trace the starting decimal coordinates
  (`16.7721683022602671792313216914`, about $8.11 \times 10^{-14}$ above this
  certificate and already at the 12-place ceiling `16.772168302261`) to
  `prvsiyan/squares-verified-best-of-1105` v51 via `goodpjw2008`’s Hopper Records and
  `jazivxt`’s *Boxed In Sub*, note SquareMath T-343 (Doğa Özden after Tomáš Kodaj and
  JoeGun), and report a reduction of $2.78036032347944 \times 10^{-9}$ below T-343
  ($2.7759685672 \times 10^{-9}$ below T-343 uniformly contracted to first contact).
  Smaller uncertified numerical Kaggle scores are noted.
- **Method, checkers and assistance.** Centres and angles were refined with successive
  linear programs and Evan Daniel’s `exactsolve.py` (`--dps 85 --eps 1e-58`) on 28
  November 2026; issue #1127 discloses OpenAI GPT-6.2 Astra assistance. The archive
  encloses Evan Daniel’s two standalone checkers (`verify_cert.py` and
  `verify_cert2.py`), `replay.py`, `first_contact.py` and `squaremath-verification.json`
  (a `packing-witness verify` GMP run). No global optimality or rigidity claim is made.

Those statements are the author’s; no source program inside the archive ran here.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); all four files in scope
are bound to their Git blobs at `f077f87`. `attachments/n264-rational.zip`,
`attachments/README.md` and `attachments/SHA256SUMS` are retained under
[source/](source/) as the source wrote them (95,051 bytes total); the root `LICENSE` is
pinned `identical_to` the byte-identical MIT `LICENSE` retained by
`de-winter-upper-bounds-227-229-260-2026-10-17`.
[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) is the
manifest and [acquisition/sources.json](acquisition/sources.json) the record.

## Against the Record

[acquisition/claims.json](acquisition/claims.json) is the frozen comparison
(`devtools.upper_bound_reports check-claims`, read from `main` `2f1dfb8e6` on 7 December
2026). The certificate is read directly from `source/attachments/n264-rational.zip` via
the `zip-member` adapter (`n264.cert` through `evand-cert`), with `n264.yaml` verified
geometrically identical through `same_packing` (`witness-center-basis`).

| n | Side, rounded up | Standing side it is compared with | Relation |
| ---: | --- | --- | --- |
| 264 | 16.772168302261 | T-346, the house: Tomáš Kodaj’s packing as JoeGun, Doğa Özden and Kaelan Yim refined it, 16.772168305036 | below by 2.775338e-09, across the print |

At 16 places the two sides round up to `16.7721683022601861` and `16.7721683050355246`
(and T-343 rounds up to `16.7721683050405464`, `2.780360e-09` above this certificate).

## Pose by Pose

`devtools.measure_identity` measured the certificate against T-346, T-343 and T-308
([measure/identity.json](measure/identity.json)). A measurement for credit; it decides
nothing about the bound.

- **Against T-343.** Nearest centres pair the squares one to one under the identity
  (`symmetry: 0`). Largest centre displacement is $8.773855 \times 10^{-3}$ (RMS
  $6.73379 \times 10^{-4}$): 229 squares move beyond $10^{-9}$, 93 beyond $10^{-6}$,
  9 beyond $10^{-3}$ and 0 beyond $10^{-2}$. Both centres and angles are re-optimized:
  19 squares turn beyond $10^{-6}$ radians (largest turn $0.6938^\circ$, zero beyond
  $1^\circ$, zero tilt reversals), and all 186 upright squares snap to exact $t = 0$.
- **Against T-346.** One to one under the identity (`symmetry: 0`), largest
  displacement $0.249918$ (reflecting the 64 loose squares T-346 translated) and the
  same largest turn $0.6938^\circ$ (19 turned beyond $10^{-6}$ radians).
- **Against T-308.** One to one under the identity (`symmetry: 0`), largest
  displacement $0.552671$ and turns up to $28.49^\circ$.

## Option D

`devtools.contraction_margin` measured uniform contraction to first contact on both
maintained routes for T-343 against this certificate
([measure/contraction-n264-t343.json](measure/contraction-n264-t343.json)), T-346
against this certificate
([measure/contraction-n264-t346.json](measure/contraction-n264-t346.json)), and this
certificate alone
([measure/contraction-n264-own.json](measure/contraction-n264-own.json)).

| Quantity | Value |
| --- | --- |
| T-343’s contraction margin | $4.391756 \times 10^{-12}$ ($\lambda^* = 1 - 2.784497 \times 10^{-13}$, pair 1 and 6) |
| Gain over T-343 | $2.780360 \times 10^{-9}$ ($633.0862 \times$ margin; `within_margin: false`) |
| T-346’s contraction margin | $0$ ($\lambda^* = 1$, pair 1 and 6) |
| Gain over T-346 | $2.775338 \times 10^{-9}$ (`within_margin: false`) |
| Own contraction margin | $1.677217 \times 10^{-57}$ ($\lambda^* = 1 - 1.000000 \times 10^{-58}$, pair 65 and 66) |

Under the owner’s option D of 17 November 2026 (`think-b0w5`), this certificate is
decisively a new result (not a restatement).

## Exact Replay

`devtools.upper_bound_reports certify` decided the certificate and its duplicate-square
and outside-container controls on both maintained routes, each job in its own child
process: 3 jobs, 208,296 pair decisions, 54.79 route CPU seconds, the longest job 349.60
seconds of wall time on a loaded host
([receipts/exact-certification.json.xz](receipts/exact-certification.json.xz)). The
positive passed with least wall clearance $5 \times 10^{-59}$
($1 / (2 \times 10^{58})$) and least pair margin $1.00000000000 \times 10^{-58}$, and
both controls were refused on both routes. `check --replay` admitted the receipt again
(`1 certificates and 3 jobs admitted`).

`devtools.upper_bound_reports sharp-controls` took the certificate to exact contact and
$10^{-30}$ past it ([receipts/sharp-controls.json](receipts/sharp-controls.json), 11
controls). Every control was decided as expected on both routes (`all_as_expected: true`).

The first route (`sqpack`’s rational witness verifier) reproduces the
`packing-witness verify` GMP run recorded in the archive’s
`squaremath-verification.json`. The two maintained routes share certificate parsing,
half-angle conversion, exact rational arithmetic and separating axes; independence comes
from the stage 4 review’s clean-room checker.

## Stage 4 Review

The [stage 4 review of 6 December 2026](../../../../docs/project/reviews/review-2026-12-06-de-winter-1127-n264.md)
(lane `r1127-n264-1206`, `think-g2jf`) was performed by a Gemini agent (distinct model
family from OpenAI GPT-6.2 Astra) in a separate blind lane and merged before this import
began. Its programs and receipts live in
[its own packet](../de-winter-n264-1127-review-2026-12-06/README.md). It accepts the
bound: `clean_verify_n264.py` (Python standard library only, written before reading any
source script or project verifier) checked all 264 unit norms, all 1,056 wall
inequalities and all 34,716 pairs in exact `fractions.Fraction` arithmetic by both
separating axes (no distance filter) and exact Sutherland–Hodgman convex polygon
clipping, confirmed `n264.yaml` identical to `n264.cert`, and passed all 12 synthetic
self-tests and all 10 certificate controls. None of its seven findings is blocking,
major or minor; F7 notes that the modified packing data inside `n264-rational.zip` carry
**CC BY-SA 4.0** rather than the root repository’s MIT licence.

It is mapped under `reviews` on [T-355](../../../frontier/RESULTS.md) and as the
`external_review` of `E-de-winter-1127-n264-review-exact-feasibility`, and its checker
is `V-r1127-n264-review-check` in [`verifiers.yaml`](../../../frontier/verifiers.yaml).

## Adoption at 264

T-355 is the smallest validated side at 264, so the house rule adopted it there on 7
December 2026, superseding T-346, with all four strong-generator regularization runs
completed on the new witness in the same change (`regularize_grid_slack` at 0.5°, 1°
and 5° and `regularize_evand`). `regularize_select` chose
`grid-slack-adopt-2026-12-07-n264-grid-5`, which improved on all six goals of the
improvement rule (light squares 13 → 6, uneven 42 → 28, near-axis 3 → 0, angle classes
29 → 24, house full shared sides 656 → 715, stage 719 → 743), leaving 0 counts pending
or owed regularization. T-343 and T-346 keep their certificates and replays as history.

## What Is Not Established

A finite construction certifies an upper bound and nothing more.
No optimality, rigidity or local-minimum statement is made by the source or replayed
here, and there is no human oversight record.

## Credit and Licence

The bibliography key is **[de Winter s264 upper bound 2026-12-02]**, credited
`de Winter after Kodaj, JoeGun, Ozden, jazivxt, Daniel` (`short_credit`:
`de Winter after Kodaj et al.`). The packing stays with Tomáš Kodaj, as JoeGun and
Doğa Özden refined it (T-343), with the public starting coordinates traced through
`prvsiyan/squares-verified-best-of-1105` v51 and `goodpjw2008` to `jazivxt`’s
*Boxed In Sub*, and Joost de Winter is credited with the further refinement and exact
rational certificate (using Evan Daniel’s `exactsolve.py`, with OpenAI GPT-6.2 Astra
assistance disclosed).

**Licence (F7).** Per `n264-rational.zip/README.md` and its enclosed
`CC-BY-SA-4.0.txt`, the modified packing data (`n264.cert`, `n264.yaml`, `packing.svg`)
are licensed **CC BY-SA 4.0** (following `prvsiyan/squares-verified-best-of-1105` v51,
which notes Apache 2.0 on `goodpjw2008`’s earlier notebook page). Inside the zip, Evan
Daniel’s standalone checkers carry MIT (`Evan-Daniel-LICENSE.txt`) and
`witness.schema.yaml` carries The Squares Project’s licence (`SquareMath-LICENSE.txt`).
The repository root `LICENSE` at `JoostdeWinter/square-packing@f077f87` is MIT.

## Commands

From `packing/`, with the project interpreter (`uv run --frozen --all-extras --group dev
python -m …`):

```bash
devtools.acquire_source de-winter-s264-upper-bound-2026-12-02 --check
devtools.upper_bound_reports de-winter-s264-upper-bound-2026-12-02 check-claims
devtools.upper_bound_reports de-winter-s264-upper-bound-2026-12-02 check --replay
devtools.upper_bound_reports de-winter-s264-upper-bound-2026-12-02 sharp-controls --check
devtools.measure_identity --n 264 \
    "deWinter-f077f87=packet:de-winter-s264-upper-bound-2026-12-02" \
    "T-346=packet:yim-s264-upper-bound-2026-12-01" \
    "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
    "T-308=packet:joegun-upper-bounds-2026-11-16"
devtools.contraction_margin --n 264 "T-343=packet:ozden-s264-upper-bound-2026-11-23" \
    --against "deWinter-f077f87=packet:de-winter-s264-upper-bound-2026-12-02"
devtools.contraction_margin --n 264 "T-346=packet:yim-s264-upper-bound-2026-12-01" \
    --against "deWinter-f077f87=packet:de-winter-s264-upper-bound-2026-12-02"
devtools.contraction_margin --n 264 \
    "deWinter-f077f87=packet:de-winter-s264-upper-bound-2026-12-02"
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
