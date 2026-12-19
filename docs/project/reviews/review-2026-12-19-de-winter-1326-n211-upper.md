# Joost de Winter’s Upper Bound at 211 (#1326): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1326](https://github.com/jlevy/squares/issues/1326) (asymmetric pinwheel packing of
211 unit squares, by Joost de Winter, `@JoostdeWinter`). It reports a packing of 211
unit squares in a square of side `14.9932696843936748` (16-place ceiling), backed by
folder `n211/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/d5f316a44efd4cda2cb4bc5ca0c287c1457686ee/n211)
at commit `d5f316a44efd4cda2cb4bc5ca0c287c1457686ee`.

| File under `n211/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `n211-basis.yaml` (`Witness/v2`, `center-basis`) | 120,361 | `b2ce1c390c9093cf6eea27f6818f2799627b3cce81c2c2c0d25af2038b11312d` |
| `n211-corners.yaml` (`Witness/v2`, `corners`) | 439,175 | `d75a17ee1592dc3549d199fcb955135715c607d9218fc76c8b54858ae0be9ea3` |
| `n211.pin` (integer half-angle certificate, $D = 10^{70}$) | 37,089 | `9893e1fd2ccad3a0f1ad7393412805fb07e184b596283fbe778ae8e6ee4f2462` |
| `check.py` (author’s integer verifier, not relied on) | 2,269 | `ae03a8c1b7ba9f4f210f2c294d3ad19ddba25b412d0b80e7b8b7248f8ad31e0b` |
| `vertices.py` (author’s vertex verifier, not relied on) | 2,029 | `a3fc040aeb43b0b640eeaa59905241bf6e9d63ca5d6a3f68bb27351196fa70eb` |
| `SHA256SUMS` | 1,056 | `6334ee068d50a70c0f705e1413fb089d8b7c22f71e5224d1900289b55a5e1aa8` |

The folder’s `SHA256SUMS` lists 13 files and all 13 match (`13/13 OK`). The repository
root `LICENSE` (1,072 bytes, MIT, SHA-256
`324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`) is the same file
pinned in the [review of #1302](review-2026-12-16-de-winter-1302-n373-upper.md) and the
[review of #1318](review-2026-12-17-de-winter-1318-n544-n581-n902-upper.md).

**Reviewed at:** `main` (`packing/frontier/n-211.md`, standing witness
`W-known-best-n211`, SHA-256
`8a076bd3d02e64a57e6acf914ade9b8b615a4d78053a19efb020b2fb7861688d`).

**Reviewer:** Stage 4 verification sweep (Lane E, `ub-sweep-dec19`). Receipts and
regularization artifacts are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: `V3/C3` — the packing is valid and proves the upper bound the issue states.**
Three independent exact rational routes decided both `n211-basis.yaml` and
`n211-corners.yaml`: this repository’s `sqpack.witness.exact_verify` in GMP rationals, a
clean-room GMP separating-axis verifier written from the witness geometry alone, and
`devtools.check_rational_witness_independent`. All three agree identically on the exact
side, wall clearance (`0`), and least pair gap ($\approx 1.520 \times 10^{-69}$). All
three submitted encodings (`n211-basis.yaml`, `n211-corners.yaml`, and `n211.pin`)
describe the exact same 211 squares in file order.
Your own programs were not relied on for the verdict.

| Quantity | Value |
| --- | --- |
| Witness id | `W-n211-pinwheel-20261218` |
| Exact certified side $S$ | `149932696843936747609425548355650487441842943760472731838018799395924477/10^70` |
| Issue’s bound (16-place ceiling) | `14.9932696843936748` |
| 12-place ceiling | `14.993269684394` |
| Standing side on `main` (`T-188`) | `7496774813149710519467765230441/500000000000000000000000000000` (displayed upward as `14.9935496262994211`) |
| Exact margin (standing less new) | `2799419057462779929756253169512558157056239527268161981200604075523/10^70` (`0.000279941905746278…`) |
| Padding test (Option D) | `within_margin: false` (gain is $1.867 \times 10^{15}$ times the standing contraction margin) |
| Verdict | **`V3/C3`** (pass) |

The exact side as a terminating 70-place decimal:

```text
14.9932696843936747609425548355650487441842943760472731838018799395924477
```

## Claims by Status

*Decided* means decided in exact rational arithmetic by independent routes that share no
verifier code. *Measured* means computed by a maintained repository tool that checks
padding or regularization metrics without deciding feasibility.
*Read only* means read in the issue or README and not checked.

| Claim of issue #1326 | Status | Result |
| --- | --- | --- |
| The packing places 211 unit squares in a square of side $S$ | decided | true across all three exact routes on both `n211-basis.yaml` and `n211-corners.yaml` |
| $S \le 14.9932696843936748$ (last digit rounded up) | decided | true: `14.9932696843936748` is the exact 16-place ceiling of $S$ |
| Previous SquareMath bound is `14.993549626299421038935530460882` and decrease is about `0.000279941905746278` | decided | true: standing exact side is `14.993549626299421038935530460882` (T-188, Daniil Ostashev / Francisco Couzo) and exact margin begins `0.00027994190574627799…` |
| `n211-basis.yaml`, `n211-corners.yaml`, and `n211.pin` hold the same packing | decided | true: identical side and exact ordered square-for-square match across all 211 squares |
| The packing is not the standing one with padding removed | measured | `within_margin: false`; gain is $1.867 \times 10^{15}$ times the standing contraction margin |
| Search and construction by GPT-6.3 Astra under Joost de Winter, inspired by Evan Daniel’s `n = 157, 308` pinwheels and #1278 | read only | recorded as stated; `method/optimize.py` was not replayed |
| Beats Nevska’s 17 December Kaggle leaderboard score (`14.99354962629942103878…`) | read only | no Kaggle leaderboard was fetched |
| Optimality remains open | read only | no optimality claim is made or reviewed |

## Exact Verification

### Route 1: This Repository’s Verifier (`sqpack.witness.exact_verify`)

Both `n211-basis.yaml` and `n211-corners.yaml` loaded cleanly through
`sqpack.witness.load_yaml`, passed schema validation against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and were decided by `exact_verify(..., rational_backend="gmp")` over all 22,155
unordered pairs with no tolerance and no spatial filter.

| Witness file | Loader | Pairs tested | Touching pairs | Container contacts | Wall clearance | Least pair gap | Seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `n211-basis.yaml` | accepted | 22,155 | 0 | 108 | `0` | $1.5198 \times 10^{-69}$ | 3.13 |
| `n211-corners.yaml` | accepted | 22,155 | 0 | 108 | `0` | $1.5198 \times 10^{-69}$ | 3.19 |

### Route 2: Clean-Room Verifier and Independent Project Verifier

Two independent exact rational verifiers decided both YAML representations:

- **Clean-room GMP SAT (`clean_room_exact_rational_sat_mpq`):** checks unit edge lengths
  and orthogonality, exact corner containment in $[0, S]^2$, exact squared-distance
  pruning ($d^2 > 2$, pruning 16,428 pairs), and exact four-axis separating-axis tests
  on all 5,727 near pairs (`0.76 s` on `n211-basis.yaml`, `0.71 s` on
  `n211-corners.yaml`).
- **`devtools.check_rational_witness_independent` (GMP):** independent exhaustive check
  over all 22,155 pairs (`2.04 s` on `n211-basis.yaml`, `2.06 s` on
  `n211-corners.yaml`).

All three routes returned exact rational equality on side $S$, wall clearance `0`, and
least pair gap
(`1573208122354831642348816599589259533517057959327016998034797477978271383755661956091225359289731122811945492982672929069499227813317959497189 / 103516633167953592369664145571553140330160338721728075182348348927731120091037708771993876291773746606869752671465494318516256711856851835969000000000000000000000000000000000000000000000000000000000000000000000`).

### Companion Encoding Equality

Exact rational decoding of `n211.pin` (denominator $D = 10^{70}$, centre $(x/D, y/D)$,
basis $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$) matches both `n211-basis.yaml` and
`n211-corners.yaml` on side and on all 211 squares in exact file order.

## Controls

Five subject tamper controls were applied to each YAML file (`n211-basis.yaml` and
`n211-corners.yaml`), and all 10 of 10 were refused by both Route 1 and Route 2:

| Control | Perturbation | Route 1 | Route 2 |
| --- | --- | --- | --- |
| `side_shrunk_past_wall_1e-30` | container side shrunk by $10^{-30}$ past tightest wall | refused (`container`, 54 corner-wall violations) | refused (min clearance $-10^{-30}$) |
| `pair_pushed_past_contact_1e-30` | tightest pair pushed together by gap plus $10^{-30}$ | refused (`overlap`, squares 182 and 183) | refused (worst gap $-10^{-30}$) |
| `duplicate_square` | square 1 replaced by square 0 | refused (`overlap`, squares 0 and 1) | refused (worst gap $-1$) |
| `non_unit_shape_1e-30` | first square basis perturbed by $10^{-30}$ | refused (`shape`, non-unit edges) | refused (`shape`, basis norm $\ne 1$) |
| `near_wall_breach_1e-30` | wall-contacting square pushed $10^{-30}$ past $x = 0$ | refused (`container`, square 162) | refused (2 corner-wall violations, min clearance $-10^{-30}$) |

## Comparison With `main` and Padding (Option D)

On `main`, [`packing/frontier/n-211.md`](../../../packing/frontier/n-211.md) holds
`T-188` (`W-known-best-n211`, Daniil Ostashev / Francisco Couzo) at exact side
`7496774813149710519467765230441/500000000000000000000000000000`
(`14.993549626299421038935530460882`, displayed upward as `14.9935496262994211`).
Running `devtools.contraction_margin` on the standing witness against `n211-basis.yaml`
(`16.89 s` CPU, both routes accepting the standing witness and its contracted floor,
binding pair `(142, 189)`):

| $n$ | Standing contraction margin | Gain of the new side | Gain over margin | `within_margin` |
| ---: | ---: | ---: | ---: | --- |
| 211 | $1.499355 \times 10^{-19}$ | $2.799419 \times 10^{-4}$ | $1.867 \times 10^{15}$ (`1867082263525563.2500`) | `false` |

The new certificate is strictly outside the standing packing’s contraction margin.

## Stage 5 Regularization Readiness

Because $n = 211 \le 324$, Stage 5 house adoption requires a verified same-side
regularized drawing view under `improvement_rule.judge`. Lane E evaluated three
regularization generators against the raw `#1326` witness (`n211-basis.yaml`):

| Generator | Side relation | `light_axis` | `uneven_axis` | `classes` / `hues` | `house_total` | `stage_total` | Per-square regressions | Status |
| --- | --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Raw `#1326` (`n211-basis.yaml`) | source | 4 | 8 | 10 / 10 | 488 | 492 | — | source |
| **`regularize_grid_slack/3`** | **exact same (`0`)** | **0** | **0** | **10 / 10** | **516** | **516** | **0** | **selected (Policy Row 10)** |
| `regularize_grid_blocks/2` | exact same (`0`) | 0 | 0 | 10 / 10 | 498 | 502 | 0 | dominated by `grid_slack/3` |
| `evand-regularize` | dilated (`+1.499e-19`) | 0 | 0 | 7 / 7 | 520 | 520 | — | Row 4 dilated side (not a same-side view; `regularize_same_side` stalled > 7 min on 140-digit rational basis denominators) |

The selected same-side view `W-n211-pinwheel-20261218-regularized` (produced in
`31.59 s` by `regularize_grid_slack/3`, staged outside Git as `n-211.yaml.gz`, 35,590
bytes, gzip SHA-256 `957b6f4b4eba1d69689171a3893b5f1efa9688c21bc1138bdc8108dedb5e23fa`;
uncompressed YAML 219,564 bytes, SHA-256
`ed67fd7021d97991c3d3d2106ada602114ddb00a3b1ef3c2fede0a83a15ba143`) satisfies:

- **Exact side preservation:** $s_V = s_W = S$ exactly.
- **Arrangement identity:** one-to-one pairing under symmetry 0, 9 squares moved (max
  move `6.483662e-2`, 0 moved beyond `0.1`), 0 turns (`max_turn_deg: 0`).
- **Full exact verification and controls:** loads via `load_witness`, passes all exact
  routes with exact agreement (`wall_clearance = 0`, `pair_gap = 0`, 317 touching pairs,
  8 container contacts), and rejects 5/5 tamper controls on both routes.

## Stated Provenance, Licences, and Findings

- **Provenance and credit:** The README credits GPT-6.3 Astra (OpenAI) under the
  direction of Joost de Winter, notes that the asymmetric pinwheel pattern (86 clockwise
  tilted squares and 125 axis-aligned corner squares) builds on Evan Daniel’s
  `n = 157, 308` pinwheels and `#1278`, and retains the Squares Project CC BY 4.0 notice
  in `Squares-LICENSE.txt` for the prior witness comparison.
- **Licence:** MIT at the repository root (`LICENSE` SHA-256
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`).
- **F1 (note, slack):** The certificate contacts the container walls (108 contacts) and
  keeps all 22,155 pairs strictly separated with least gap
  $\approx 1.520 \times 10^{-69}$. The bound proved is $S$.
- **F2 (note, 140-digit basis denominators):** Because $D = 10^{70}$, exact half-angle
  basis denominators $D^2 + t^2$ reach 140 digits, causing `evand-regularize`’s exact
  `Fraction` Gaussian elimination in `regularize_same_side` to stall beyond 7 minutes;
  `regularize_grid_slack/3` produces a clean Policy Row 10 same-side view in `31.6 s`
  with zero regressions.

## What Was Not Checked and Relation to the Import

- The author’s `check.py`, `vertices.py`, and `method/optimize.py` were not run; no
  Kaggle leaderboard was fetched; no optimality claim was reviewed.
- This review modifies no frontier case, `results.yaml`, `evidence.yaml`,
  `result-requests.yaml`, or witness file.
  Stage 5 registration for `n = 211` can ingest the verified witness and staged
  `regularize_grid_slack/3` view directly.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
