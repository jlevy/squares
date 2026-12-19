# Joost de Winter’s Upper Bounds at 678 and 731 (#1332): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1332](https://github.com/jlevy/squares/issues/1332) (exact upper bounds for 678 and
731 unit squares, by Joost de Winter, `@JoostdeWinter`). It reports two packings —
$s(678) \le 26.523859950518$ and $s(731) \le 27.523850947699$ — backed by folder
`n678_n731/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/d0c696d31dfbc6cf2961de4282b0e471ceb8e809/n678_n731)
at commit `d0c696d31dfbc6cf2961de4282b0e471ceb8e809`.

| File under `n678_n731/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `n678.yaml` (`Witness/v2`, `center-basis`) | 225,111 | `35a2de42801333bd2bb267a0c889b60914b7450aa3d03177c85e05f8c5806964` |
| `n678.cert` (rational half-angle certificate) | 66,132 | `d28e707a5c89893ab9569f87010d540b06ce5db8f01b2df3e044091c4d00dabe` |
| `n731.yaml` (`Witness/v2`, `center-basis`) | 228,100 | `4a76a71fc55e63adcfbe8e7f1fbe64330fb509bd2475ba961efa7a91a47d79aa` |
| `n731.cert` (rational half-angle certificate) | 67,758 | `c5c78f13f21586ed3d2f9359ee132e546aea8df1c25a741f02c1a4ba2f736e24` |
| `check.py` (author’s integer verifier, not relied on) | 2,243 | `f369e071a3dc819234d53ecbceb08991004b938dd6997d671a6ba1f7ea813ba7` |
| `crosscheck.py` (author’s cross-check, not relied on) | 2,646 | `c23c30be017f0a547516ac70e9308b14d0d746ababe7236bf07860564b26da55` |
| `SHA256SUMS` | 1,068 | `a6d9f87f6579ad5409f23ebd7e17bf6b765fa555672f9451b8afdc09a19cfe5c` |

The folder’s `SHA256SUMS` lists 14 files and all 14 match (`14/14 OK`). The repository
root `LICENSE` (1,072 bytes, MIT, SHA-256
`324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`) matches the file
pinned in earlier reviews of this repository.

**Reviewed at:** `main` and published witness partition `corpus/n-325-1024/witnesses/v1`
pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`, 749,613 bytes).

**Reviewer:** Stage 4 verification sweep (Lane E, `ub-sweep-dec19`). Receipts are
retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: `V3/C3` — both packings are valid, strictly improve the standing sides on
`main`, and prove the exact upper bounds the issue states.** Two independent exact
rational routes decided both `Witness/v2` files (`sqpack.witness.exact_verify` in GMP
rationals and a clean-room GMP separating-axis verifier written from the witness
geometry alone).
They agree identically on the side, wall clearance (`0`), and least pair
gap (`0`) at both counts.
Each `.cert` file matches its companion `.yaml` witness square for square in exact file
order. Your own scripts were not relied on for the verdict.

| $n$ | Witness id | Exact certified side $S_n$ (fraction and exact decimal) | 12-place ceiling | Standing side on `main` (`areebbb`) | Exact margin (standing less new) | Verdict |
| ---: | --- | --- | --- | --- | --- | --- |
| 678 | `W-678-two-patches-20261219` | `13261929975259/500000000000` (`26.523859950518`) | `26.523859950518` | `2122009356472797/80000000000000` (`26.5251169559099625`) | `100560431357/80000000000000` (`0.0012570053919625`) | **`V3/C3`** |
| 731 | `W-731-two-patches-20261219` | `27523850947699/1000000000000` (`27.523850947699`) | `27.523850947699` | `275251169560141979/10000000000000000` (`27.5251169560141979`) | `12660083151979/10000000000000000` (`0.0012660083151979`) | **`V3/C3`** |

Both certified sides are exact 12-place terminating decimals, so the exact sides and
their 12-place ceilings coincide.

## Claims by Status

| Claim of issue #1332 | Status | Result |
| --- | --- | --- |
| `n678.yaml` packs 678 unit squares in side `13261929975259/500000000000` (`26.523859950518`) | decided | true on both exact routes with exact agreement |
| `n731.yaml` packs 731 unit squares in side `27523850947699/1000000000000` (`27.523850947699`) | decided | true on both exact routes with exact agreement |
| Both packings strictly beat `main`’s standing corpus bounds | decided | true: margins are `0.0012570053919625` (`n = 678`) and `0.0012660083151979` (`n = 731`) |
| `n678.cert` and `n731.cert` hold the same packings as `n678.yaml` and `n731.yaml` | decided | true: exact ordered square-for-square match on all 678 and 731 squares |
| Clears the request in issue `#1279` at `n = 731` by `0.001249052301` | decided (arithmetic) | `27.5251 - 27.523850947699 = 0.001249052301` |
| Derived from `goodpjw2008`’s Kaggle union `n = 731` seed crediting JoeGun (`jonathan1506`), Malyshev Danil, and Alessandro Daldossi | read only | recorded as stated; Kaggle dataset was not fetched |
| Effective ties ($\Delta < 1.1 \times 10^{-10}$) with Kaggle team Cats and boxes, with no priority claim | read only | recorded as stated; Kaggle leaderboard was not fetched |
| No optimality claim | read only | none made or reviewed |

## Exact Verification

### Route 1: This Repository’s Verifier (`sqpack.witness.exact_verify`)

Both `Witness/v2` files loaded unchanged via `sqpack.witness.load_yaml`, passed schema
validation against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and passed `exact_verify(..., rational_backend="gmp")` over all unordered pairs with no
tolerance and no spatial filter.

| $n$ | Loader | Pairs tested | Touching pairs | Container contacts | Wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 678 | accepted | 229,503 | 328 | 60 | `0` | `0` | 13.85 |
| 731 | accepted | 266,815 | 446 | 64 | `0` | `0` | 13.95 |

### Route 2: Clean-Room GMP Verifier (`clean_room_exact_rational_sat_mpq`)

Independent exact rational verification of unit edge lengths, orthogonality,
$[0, S_n]^2$ containment, exact squared-distance pruning ($d^2 > 2$), and four-axis
separating-axis tests on all remaining near pairs:

| $n$ | Total pairs | Near pairs checked | Distance-pruned ($d^2 > 2$) | Wall clearance | Least pair gap | Agreement with Route 1 | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 678 | 229,503 | 21,580 | 207,923 | `0` | `0` | exact | 1.19 |
| 731 | 266,815 | 23,459 | 243,356 | `0` | `0` | exact | 1.05 |

### Companion `.cert` Equality

Reconstructing every square from `n678.cert` and `n731.cert` (exact rational centres and
half-angle tangents $t$, basis $((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$) matches
`n678.yaml` and `n731.yaml` on side and on every square in exact file order.

## Controls

Five subject tamper controls were run per count (10/10 total), and all 10 were rejected
by both Route 1 and Route 2:

| Control | Perturbation | `n = 678` (R1 / R2) | `n = 731` (R1 / R2) |
| --- | --- | --- | --- |
| `side_shrunk_past_wall_1e-30` | container side shrunk by $10^{-30}$ | refused / refused | refused / refused |
| `pair_pushed_past_contact_1e-30` | tightest pair pushed past contact by $10^{-30}$ | refused / refused | refused / refused |
| `duplicate_square` | square 1 replaced by square 0 | refused / refused | refused / refused |
| `non_unit_shape_1e-30` | square 0 basis perturbed by $10^{-30}$ | refused / refused | refused / refused |
| `near_wall_breach_1e-30` | wall-contacting square pushed $10^{-30}$ past wall | refused / refused | refused / refused |

## Stated Provenance, Licences, and Open Questions

- **Provenance and credit:** Both packings start from the public `n = 731` layout in
  `goodpjw2008`’s Kaggle Union Register (which credits JoeGun / `jonathan1506`, Malyshev
  Danil, and Alessandro Daldossi), modified by moving three columns and seeding a second
  rotated tilted cluster across the oblique band (`n = 678` removes an upper 22-square
  row and one upright column block).
  The README attributes the work to GPT-6.3 Astra under Joost de Winter and notes
  effective numerical ties with Cats and boxes ($\Delta < 1.1 \times 10^{-10}$, no
  priority claimed).
- **Licence:** MIT at the repository root (`LICENSE` SHA-256
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`); no separate
  licence copy for the upstream Kaggle seed is bundled in `n678_n731/`.
- **Open questions for the owner:** (1) Credit phrasing combining Joost de Winter with
  the upstream Kaggle seed authors; (2) licence clearance for the upstream Kaggle seed;
  (3) whether and how to note the numerical ties with Cats and boxes.

## What Was Not Checked and Relation to the Import

- The author’s `check.py`, `crosscheck.py`, and `draw.py` were not run; no Kaggle
  dataset or leaderboard was fetched; `devtools.contraction_margin` and
  `devtools.measure_identity` were not run on these two `n > 324` witnesses (margins
  above standing sides are $> 1.25 \times 10^{-3}$).
- This review modifies no registry, `results.yaml`, `result-requests.yaml`, or published
  partition. Registration into the `n = 325..1024` corpus partition is queued in bead
  `think-31o1`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
