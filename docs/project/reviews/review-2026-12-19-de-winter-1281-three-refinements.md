# Joost de Winter’s Three Public-Layout Refinements at 805, 911, and 980 (#1281): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1281](https://github.com/jlevy/squares/issues/1281) (attachment
`three-refinements.2.zip`, uploaded by Joost de Winter, `@JoostdeWinter`, URL
`https://github.com/user-attachments/files/36552446/three-refinements.2.zip`). It
provides three `Witness/v2` exact rational packings for `n = 805, 911, 980` described as
light refinements of public Kaggle layouts, with no credit requested by the submitter.

| Archive / nested file | Bytes | SHA-256 |
| --- | ---: | --- |
| `three-refinements.2.zip` (archive; matches claimed digest) | 109,090 | `afacc03b2d90239d2ec65b76843f517e72605d28088318d18247893219e698c0` |
| `three-refinements/witnesses/n0805.yaml` (`Witness/v2`, `center-basis`) | 155,634 | `ea5ec1dde106c095f9ca6d83733d38ad5e8205d005e6e71f99ff0c3a714d88ad` |
| `three-refinements/witnesses/n0911.yaml` (`Witness/v2`, `center-basis`) | 177,492 | `6fb8d12e3aaad23886f311cd7eab2d030e31e9328b99c390eeb264af3d59bff3` |
| `three-refinements/witnesses/n0980.yaml` (`Witness/v2`, `center-basis`) | 293,600 | `cfc8a9a9f20e600d041eb80831ab9d13475443a95d88e06d993c81dfd9b7bf41` |
| `three-refinements/README.md` | 492 | `f0a29026154c5ef11027b7562311f7e0b36dd063d4f25e6919275bd04d4674bc` |
| `three-refinements/check.py` (author’s verifier, not relied on) | 1,621 | `fba641070782ee3e2b93bc71c064997bc21893c96b7a01180c6c3eaffe06e21a` |

**No `LICENSE` file is present inside `three-refinements.2.zip` (F2).** Zero bytes from
the archive are copied into Git.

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

**Verdict: `V3/C3` for all three witnesses inside `three-refinements.2.zip` (`n = 805`,
`911`, and `980`). Two blocking custody/licensing notes apply before redistribution:**

1. **Missing attachment `SquareMath-1281-805-911.zip` (F1).** Your 2026-12-18 comment on
   `#1281` mentions attaching `SquareMath-1281-805-911.zip` (claiming
   $s(805) \le 28.829039919205$ and $s(911) \le 30.661173443856$), but only
   `three-refinements.2.zip` was attached, and `SquareMath-1281-805-911.zip` is neither
   attached separately nor nested inside `three-refinements.2.zip`. Those tighter
   claimed values are therefore unverified here (`V0`); only the three witnesses
   actually shipped in `three-refinements.2.zip` are certified below.
2. **No `LICENSE` file in `three-refinements.2.zip` (F2).** The archive contains no
   licence file, and upstream licence clearance for the public Kaggle layouts credited
   through `goodpjw2008`’s Union and Register dataset must be noted before public
   redistribution in the corpus partition.

Two independent exact rational routes decided all three witnesses
(`sqpack.witness.exact_verify` in GMP rationals and a clean-room GMP separating-axis
verifier), agreeing identically on each side, wall clearance, and least pair gap.

| $n$ | Witness id | Exact certified side $S_n$ (fraction and decimal) | 12-place ceiling | Standing side on `main` (`areebbb`) | Exact margin (standing less new) | Verdict |
| ---: | --- | --- | --- | --- | --- | --- |
| 805 | `W-n805-astra-extended` | `288291784044391444807777/10^22` (`28.8291784044391444807777`) | `28.829178404440` | `57671888708687809/2000000000000000` (`28.8359443543439045`) | `67659499047600192223/10^22` (`0.006765949904760019…`) | **`V3/C3`** |
| 911 | `W-n911-astra-extended` | `153306006909166183793177/5000000000000000000000` (`30.6612013818332367586354`) | `30.661201381834` | `76675976292139761/2500000000000000` (`30.6703905168559044`) | `45945675113338206823/5000000000000000000000` (`0.009189135022667641…`) | **`V3/C3`** |
| 980 | `W-n980-astra-20261216` | `3177053496703928776183/10^20` (`31.77053496703928776183`) | `31.770534967040` | `317705370939381383/10^16` (`31.7705370939381383`) | `212689885053817/10^20` (`0.00000212689885053817`) | **`V3/C3`** |

## Claims by Status

| Claim on issue #1281 | Status | Result |
| --- | --- | --- |
| `three-refinements.2.zip` SHA-256 matches claimed digest | decided | true (`afacc03b2d90239d2ec65b76843f517e72605d28088318d18247893219e698c0`) |
| `n0805.yaml`, `n0911.yaml`, and `n0980.yaml` are valid unit-square packings at sides $S_{805}$, $S_{911}$, $S_{980}$ | decided | true on both exact routes with exact rational agreement |
| All three strictly improve `main`’s standing corpus bounds | decided | true: margins are `0.006766` (`805`), `0.009189` (`911`), and `2.127e-6` (`980`) |
| Tighter sides `28.829039919205` (`n = 805`) and `30.661173443856` (`n = 911`) in `SquareMath-1281-805-911.zip` | unverified (`V0`) | attachment missing from `#1281` and not nested inside `three-refinements.2.zip` (F1) |
| Each refines a public Kaggle layout by at most $1.8 \times 10^{-5}$; all layout credit belongs to the original authors in `goodpjw2008`’s Union and Register dataset | read only | recorded as stated; Kaggle dataset was not fetched |
| `n = 980` ties Kaggle team Cats and boxes within $7 \times 10^{-10}$ | read only | no Kaggle leaderboard was fetched |

## Exact Verification

### Route 1: This Repository’s Verifier (`sqpack.witness.exact_verify`)

All three files loaded unchanged via `sqpack.witness.load_yaml`, passed schema
validation against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and passed `exact_verify(..., rational_backend="gmp")` over all unordered pairs with no
tolerance and no spatial filter.
All three packings are strictly separated from the container walls and from every other
square.

| $n$ | Loader | Pairs tested | Touching pairs | Container contacts | Least wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 805 | accepted | 323,610 | 0 | 0 | $4.000 \times 10^{-22}$ (`1/2500000000000000000000`) | $6.185 \times 10^{-22}$ | 14.95 |
| 911 | accepted | 414,505 | 0 | 0 | $3.627 \times 10^{-22}$ | $5.237 \times 10^{-22}$ | 23.13 |
| 980 | accepted | 479,710 | 0 | 0 | $2.283 \times 10^{-17}$ | $3.859 \times 10^{-17}$ | 47.82 |

### Route 2: Clean-Room GMP Verifier (`clean_room_exact_rational_sat_mpq`)

Independent exact rational verification of unit edge lengths, orthogonality,
$[0, S_n]^2$ containment, exact squared-distance pruning ($d^2 > 2$), and four-axis
separating-axis tests on all remaining near pairs:

| $n$ | Total pairs | Near pairs checked | Distance-pruned ($d^2 > 2$) | Agreement with Route 1 (side, wall, gap) | Seconds |
| ---: | ---: | ---: | ---: | --- | ---: |
| 805 | 323,610 | 26,454 | 297,156 | exact | 1.07 |
| 911 | 414,505 | 30,049 | 384,456 | exact | 1.06 |
| 980 | 479,710 | 32,788 | 446,922 | exact | 2.32 |

## Controls

Five subject tamper controls were run on each of the three witnesses (15/15 total), and
all 15 were rejected by both Route 1 and Route 2:

| Control | Perturbation | `n = 805` | `n = 911` | `n = 980` |
| --- | --- | --- | --- | --- |
| `side_shrunk_past_wall_1e-30` | container side shrunk by $10^{-30}$ past tightest wall | both refuse | both refuse | both refuse |
| `pair_pushed_past_contact_1e-30` | tightest pair pushed together by gap plus $10^{-30}$ | both refuse | both refuse | both refuse |
| `duplicate_square` | square 1 replaced by square 0 | both refuse | both refuse | both refuse |
| `non_unit_shape_1e-30` | square 0 basis perturbed by $10^{-30}$ | both refuse | both refuse | both refuse |
| `near_wall_breach_1e-30` | nearest-wall square pushed $10^{-30}$ outside container | both refuse | both refuse | both refuse |

## Findings, Provenance, and Open Questions

- **F1 (custody gap — missing attachment):** `SquareMath-1281-805-911.zip`, mentioned in
  Joost de Winter’s 2026-12-18 comment on `#1281` for tighter claimed bounds
  `28.829039919205` (`n = 805`) and `30.661173443856` (`n = 911`), was not attached to
  the issue and is not present inside `three-refinements.2.zip`. If the author uploads
  it, a follow-up pass can verify those two files.
- **F2 (missing licence):** `three-refinements.2.zip` contains no `LICENSE` file.
  No bytes of the archive are committed in Git.
  `three-refinements/README.md` and `#1281` state “Light refinements, no credit
  requested” (GPT-6.3 Astra did the refinement) and direct all layout credit to the
  original Kaggle authors listed per count in `goodpjw2008`’s Union and Register
  dataset.
- **F3 (strict interior slack):** All three packings have strictly positive wall
  clearances ($3.6 \times 10^{-22}$ to $2.3 \times 10^{-17}$) and strictly positive pair
  gaps ($5.2 \times 10^{-22}$ to $3.9 \times 10^{-17}$). The bounds proved are $S_n$.
- **Open questions for the owner:** (1) Licence acceptability for redistributing
  refinements of public Kaggle layouts from an archive with no `LICENSE`; (2) exact
  per-count credit strings from `goodpjw2008`’s Union and Register dataset; (3) whether
  to wait for `SquareMath-1281-805-911.zip` at `n = 805, 911` before publishing the next
  `corpus/n-325-1024/witnesses/v1` partition update.

## What Was Not Checked and Relation to the Import

- `three-refinements/check.py` was not run; no Kaggle dataset or leaderboard was
  fetched; `devtools.contraction_margin` and `devtools.measure_identity` were not run
  (at `n = 980`, the margin `2.127e-6` is still several orders of magnitude above
  typical `n > 324` rounding slack, and `devtools.contraction_margin` should be run if
  `n = 980` is later selected for registration).
- This review modifies no registry, `results.yaml`, `result-requests.yaml`, or published
  partition. Registration into the `n = 325..1024` corpus partition is queued in bead
  `think-31o1`, subject to the licence and credit resolution above.

## Pass 2 Addendum (2026-12-19 UTC)

On 2026-12-19T17:10:28Z, Joost de Winter (`@JoostdeWinter`) posted follow-up comment
[`issuecomment-7871217841`](https://github.com/jlevy/squares/issues/1281#issuecomment-7871217841)
uploading the missing tightened archive and verbatim Kaggle attribution notes, and
explicitly confirming **MIT licence** on both `three-refinements.2.zip` and
`SquareMath-1281-805-911-980.zip` — **closing findings F1 and F2**. Zero third-party
bytes from either archive are committed in Git under OR-18.

| Pass 2 attachment / nested witness | Bytes | SHA-256 |
| --- | ---: | --- |
| `SquareMath-1281-805-911-980.zip` (MIT confirmed) | 159,473 | `9ccb8a6a3e2376dd7867760496ffe681797daea66d3568126135a498e056d92c` |
| `SquareMath-1281-credits.txt` (verbatim `goodpjw2008` `per_n.csv` attribution) | 2,262 | `26c12abbc2d50fc1649c7d2161d51d29bcb7e90235b1cd45f9062ca00497c3c1` |
| `witnesses/n805-basis.yaml` (`W-n805-refinement-20261218`) | 179,147 | `51cffaf322529de451b592167c49a7b68766fc80202a609f44dbcce531350b0f` |
| `witnesses/n911-basis.yaml` (`W-n911-refinement-20261218`) | 179,689 | `5fc35c6f3bbd11b10805b05b0b63968bfc79e5bae2d0b91785b69013a5a0e8eb` |
| `witnesses/n980-basis.yaml` (`W-n980-refinement-20261218`) | 202,380 | `9cc796d5a75841a7113353f5b227c4435dcaa9fc6e79297747b7d09475e07a3c` |

### Dual-Route Exact GMP Verification and Selection for `think-31o1`

All three pass-2 witnesses were verified independently on **Route 1**
(`sqpack.witness.exact_verify` in exact GMP rationals over all unordered pairs,
`field = Q`) and **Route 2** (independent basis-to-corners exact GMP separating-axis
verifier), agreeing identically on exact side, exact wall clearance, and exact minimum
pair gap:

| $n$ | Pass-2 witness id | Exact certified side $S_n$ (fraction) | Pass-2 12-place ceiling | Pass-1 12-place ceiling | Pairs tested | Least wall clearance | Least pair gap | Verdict & selection for `think-31o1` |
| ---: | --- | --- | --- | --- | ---: | ---: | ---: | --- |
| 805 | `W-n805-refinement-20261218` | `57658079838408744282107/2000000000000000000000` | `28.829039919205` | `28.829178404440` | 323,610 | $1.033 \times 10^{-33}$ | $8.644 \times 10^{-18}$ | **`V3/C3` — pass-2 selected** (tighter by `1.385e-4` over pass-1; `0.006904` over `main`) |
| 911 | `W-n911-refinement-20261218` | `37428190239081255207/1220703125000000000` | `30.661173443856` | `30.661201381834` | 414,505 | `0` (exact boundary contact) | $8.368 \times 10^{-18}$ | **`V3/C3` — pass-2 selected** (tighter by `2.794e-5` over pass-1; `0.009217` over `main`) |
| 980 | `W-n980-refinement-20261218` | `12708213986939631038943/400000000000000000000` | `31.770534967350` | `31.770534967040` | 479,710 | `0` (exact boundary contact) | $9.107 \times 10^{-18}$ | **`V3/C3` valid; pass-1 stays selected** (`W-n980-astra-20261216` is tighter by `3.098e-10`) |

- **Exact pass-2 rational clearances (R1 = R2):**
  - `n = 805`: wall clearance
    `1033024596490000033202133648406143/1000000000000000000000000000000001033024596490000000000000000000000`,
    pair gap
    `53247183559432817495135356646243776361436112386439293203623765328585439504148069/6159786539898478929240472300339008689693380728182982469763959868373804037095337066650390625000000`.
  - `n = 911`: wall clearance `0`, pair gap
    `2084435503226877033196849944533296545910648468069274544079661469880832347/249088022041938799991425960376257384013988577788250621303067170170948181762695312500000000`.
  - `n = 980`: wall clearance `0`, pair gap
    `8676540884562516951211711020824548024573/952785769010774544840158051018825136773834228515625000000`.
- **Disposition:** Findings F1 and F2 are resolved.
  All three counts are cleared for corpus partition publication in `think-31o1`: pass-2
  witnesses for `n = 805` (`28.829039919205`) and `n = 911` (`30.661173443856`), and
  pass-1 witness `W-n980-astra-20261216` (`31.770534967040`) for `n = 980`, which
  remains strictly tighter than pass-2 by `123915934211/400000000000000000000`
  (`3.098e-10`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
