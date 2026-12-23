# Upper Bounds at 603, 654, 707, 762 and 819 in Issue #1390: Stage 4 Verification

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1390](https://github.com/jlevy/squares/issues/1390) (“s(n) upper bounds at five counts
from Astra arrangements: registration request”), filed by the GitHub account `cubres` at
2026-12-23T13:57:28Z, with no comment when read at 14:25Z. The project’s acknowledgement
of 15:04:32Z came after the receipts were frozen; it reports nothing and the source’s
head had not moved. The issue reports five packings of unit squares, one per count, each
below this repository’s standing verified side, and gives the credit line “Packings:
prvsiyan (Kaggle). Arrangements found with GPT-6.3 Astra.
Starting packings: jazivxt (Apache 2.0).”

**Source:**
[cubres/unit-square-certificates](https://github.com/cubres/unit-square-certificates/tree/2142d6b4a4af13b909e199b91038d0f0ec356d8f)
at commit `2142d6b4a4af13b909e199b91038d0f0ec356d8f` (2026-12-23T13:57:22Z, six seconds
before the issue), the head of `main` when read.
The issue links the branch, not a commit; the pin is this lane’s. The five certificates
are in `batches/2026-12-23-astra/`. The commit’s parent is
`d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`, the commit of the same reporter’s issue
[#1369](https://github.com/jlevy/squares/issues/1369), which
[this morning’s review](review-2026-12-23-upper-bounds-1359-to-1372.md) decided; the 54
files of that commit are unchanged here apart from `README.md` and `SHA256SUMS`.

All 74 extracted files (6,195,489 bytes) are pinned by byte length and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/cubres-1390-review-2026-12-23/out/custody.json),
and the root `SHA256SUMS` matches all 73 files it lists.
The digests of each witness and each integer certificate are under
[Pins](#pins-of-the-witnesses).

**Reviewed at:** `main` at `11fee112f7`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`).

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 verification lane `lane-r1390` (bead `think-2st4`). The issue says the
arrangements were found with GPT-6.3 Astra, and the source’s commit carries a
`Co-Authored-By: Claude Code` trailer (finding F14), so this reviewer shares a system
family with part of the subject’s tooling.
The lane froze its plan and controls (`cd4f77f96d`) before fetching any object of the
source, then its subjects and comparison copy (`cc9ac0250d`) before opening any program
of the source, and it opened none.
Programs, digests and receipts are in
[`packing/resources/web/cubres-1390-review-2026-12-23/`](../../../packing/resources/web/cubres-1390-review-2026-12-23/README.md).
The method, the tools and the shape of this report are those of
[this morning’s review of #1359 to #1372](review-2026-12-23-upper-bounds-1359-to-1372.md),
which checked the same reporter’s fifteen earlier certificates.
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Authors

**Verdict: all five packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every count: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals on the `Witness/v2` file,
and the clean-room `Fraction` verifier of the #1318 packet on the integer certificate
and again on the `Witness/v2` file.
They agree exactly on the side, the least wall clearance and the least pair gap at every
count, and each 12-place figure of the issue is the exact ceiling of the certified side.

| $n$ | Exact certified side $S_n$ | Issue’s side is its 12-place ceiling | Route 1 | Route 2 | Standing verified side on `main` | Exact gain | Option D: `within_margin` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 603 | `24.981007542937360810242429` | yes | pass | pass | `24.9814770891627265` | `0.000469546225365689757571` | `false` |
| 654 | `25.986122340959481036293255` | yes | pass | pass | `25.9874919333182726` | `0.001369592358791563706745` | `false` |
| 707 | `26.991645109443620498268501` | yes | pass | pass | `26.9951251454323376` | `0.003480035988717101731499` | `false` |
| 762 | `27.995594884204880514744218` | yes | pass | pass | `28` | `0.004405115795119485255782` | `false` |
| 819 | `28.999827218611368806477912` | yes | pass | pass | `29` | `0.000172781388631193522088` | `false` |

Every side and every gain in the table is an exact terminating decimal.
“Option D” is the owner’s rule `think-b0w5`: `false` means the new side is below the
standing packing shrunk to first contact, so the count is not a restatement of the
standing certificate.

Things for the authors to know:

- **Your witness files load here as submitted (F3).** All five pass this repository’s
  loader and schema unchanged.
- **Your two encodings hold the same packing** at every count, square for square and in
  the same corner order (F2).
- **Your table checks out (F4).** Each “Verified bound” is the standing side rounded up
  at 14 places, each “Below it by” is the exact gain rounded at 10 places, and 1,269,517
  is the number of pairs Route 1 tested.
- **Your 762 certificate improves your #1369 certificate** by
  `0.000496862803677973817724`, and beats that packing shrunk to first contact (F8).
- **Your 707 side is below #1278’s** latest side at that count by $1.63 \times 10^{-3}$
  (F9). “Accepted” is the wording of the project’s reply on #1278; no register entry
  holds that bound yet, and the standing verified side at 707 is still the partition’s.
- **The logs you ship of this repository’s verifier agree with Route 1 here** on the
  side, the pair count, the least wall clearance and the least pair gap (F18).
- **Your programs were neither read nor run.** `check.py` and `check_batch.py` and the
  integer log beside them are not checked.
- **No Kaggle data was fetched.** The notebook version, the starting packings and the
  shorter public sides you list are as you state them.

Eighteen findings, all notes; none blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by both routes, which share
no code. *Measured* means computed by a maintained repository tool that decides padding
or identity and nothing about validity.
*Not checked* means read in the issue or the source and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| Each file is a packing of $n$ unit squares in a square of side $S_n$, at five counts | verified here | true on both routes at all five, with 0 disagreements between the two pair predicates of Route 2 |
| Each side “rounded up to 12 decimal places” | verified here | true: each is the exact 12-place ceiling of $S_n$ |
| Each side is below the verified bound, by the difference stated | verified here | true against the standing witness of each count; the stated differences are the exact gains rounded at 10 places |
| “The 762 certificate improves our earlier #1369 certificate” | verified here | true: the new side is `0.000496862803677973817724` below the side this morning’s review decided |
| “At 707 it is also below the accepted bound in #1278” | verified here as to the number | true of the side; “accepted” is the reply’s word, not the record’s state (F9) |
| Both checkers passed, “checking 1,269,517 pairs” | verified here as to the count | 1,269,517 pairs is what Route 1 tested; the authors’ runs are not checked |
| None is the standing packing with its padding removed | measured | `within_margin: false` at all five counts |
| Relation of each packing to the standing arrangement, and at 762 and 707 to the earlier pending certificates | measured | under [Comparison With the Record on `main`](#comparison-with-the-record-on-main); kind is not decided here |
| “These arrangements appeared in version 236 of prvsiyan’s public notebook” | not checked | no notebook was fetched |
| Starting packings by jazivxt, under Apache 2.0 | not checked | recorded as stated |
| A later snapshot of jazivxt’s public coordinates has shorter packings at all five counts; inversion’s Kaggle table lists shorter sides still | not checked | no Kaggle file or table was fetched (F11) |
| The repository’s integer checker passed all five | not checked | nothing of the source was run and no program was opened |
| “Arrangements found with GPT-6.3 Astra” | not checked | recorded as written (F14) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), this morning’s review with its packet, the custody and Route 1 receipts
  of the review of #1278 for count 707, the docstrings of the two measuring tools, the
  entries of `packing/campaign/result-requests.yaml` for #1278, #1279, #1281, #1362 and
  #1369, and the partition’s `manifest.json` and `_receipt.json`.
- **Then** the source was cloned with `--no-checkout` and extracted with `git archive`
  into an empty directory.
  Listings, READMEs, notices, logs and data files were read.
  The subjects file, a self-test receipt and one small program were frozen.
  The program writes the copy of #1278’s 707 witness that the measuring tools can read.
- **Then** the frozen programs decided the files and the maintained tools measured them.
  Every Python process that read a source file ran with `-I`.
- **No program of the source was opened or run**, and no attachment and no Kaggle data
  was fetched. The issue carries no attachment.
- **Deviations from the frozen plan** are listed in
  [`frozen/findings.txt`](../../../packing/resources/web/cubres-1390-review-2026-12-23/frozen/findings.txt).
  The ones that bear on a reader’s trust:
  - The driver, the bookkeeping program and the clean-room verifier are reused in place
    and unchanged, not written for this review.
    The verifier was frozen on 17 December before the review of #1318 opened its
    source’s programs, and it shares no code with `sqpack` or with the source.
  - The 707 witness of #1278 has no `claim` block, which this repository’s schema
    requires. The measuring tools read a copy with the #1278 review’s claim block added
    and nothing else changed; its SHA-256 is the one that review pinned.
  - `r1390_tables.py`, which prints this document’s tables from the receipts, was
    written after the frozen programs had run.
    It decides nothing.
- **Not done.** No registry, witness, `result-requests.yaml` or `intake-watch.yaml` was
  edited, nothing was registered and nothing was adopted.

## Pins of the Witnesses

Paths are relative to the source’s root at the pinned commit.

| $n$ | `Witness/v2` file | Bytes | SHA-256 | Integer certificate | Bytes | SHA-256 |
| ---: | --- | ---: | --- | --- | ---: | --- |
| 603 | `batches/2026-12-23-astra/witnesses/n0603.yaml` | 167,426 | `95c96b9b88f5a81e70fbb9cbdba849991b21820eb6ffd003415d6ac5ce980c7d` | `batches/2026-12-23-astra/certificates/n0603.pin` | 37,536 | `cdb1539f9243d634035eff51424e538c0d55af0f4fcdf4dbbdc417c92e3399fa` |
| 654 | `batches/2026-12-23-astra/witnesses/n0654.yaml` | 148,733 | `e1410f13014fb9dcb814a243e7f5bd60e40d78a955a2ddce5671b49a68dfca30` | `batches/2026-12-23-astra/certificates/n0654.pin` | 40,444 | `551420879d7d083c2a64db55361867fc1d323ae8c88f36065d568b701bee5541` |
| 707 | `batches/2026-12-23-astra/witnesses/n0707.yaml` | 168,618 | `fdab840dc1122cbaaf6c705cbe36a16e7bcaa3f08ddbf26e6b780d953970ca93` | `batches/2026-12-23-astra/certificates/n0707.pin` | 44,774 | `c775a862c14447267fa18c47f3f9802e6791f0a3aaacb7c35ccc9c4c33043ba1` |
| 762 | `batches/2026-12-23-astra/witnesses/n0762.yaml` | 181,739 | `5a6076e2fe37969a184db007e162a19a2f850ba51f5fd0ead6712f31209a95d7` | `batches/2026-12-23-astra/certificates/n0762.pin` | 48,289 | `785ba3a93c3b8123a230aab6dcc418951864795b41c22771321ab4487b8f3b53` |
| 819 | `batches/2026-12-23-astra/witnesses/n0819.yaml` | 195,001 | `8376dae76895c0806ee64e031b6d34d9dd4d8c12b7d85324d965fee960078e1f` | `batches/2026-12-23-astra/certificates/n0819.pin` | 51,875 | `d1b5858e5bccc336000141687b50467c085282c74d56dec6dfa238c8336e7a93` |

Licence and notice files found:

- **Root `LICENSE`:** the Apache License 2.0, 11,176 bytes, SHA-256
  `0b3d8737f539569ff18bcd2f691ba202f039de9dbb1222172d79a7aac8bad659`, the file this
  morning’s review pinned.
- **`batches/2026-12-23-astra/LICENSE-MIT`:** MIT, “Copyright (c) 2026 prvsiyan”, 1,065
  bytes, SHA-256 `c1ff8cff4b8964d647f8cb8d0428b6dd62e6224f3f2237f65812451c4ce57c50`.
- **`batches/2026-12-23-astra/NOTICE`:** 537 bytes, SHA-256
  `4197e2cac98c2dbd35af916b895ed8c0a70ff3ea285d72fc2f9e1a81e06a4fbc`. It names the
  starting packings as jazivxt’s notebook Boxed In Sub under the Apache License 2.0 and
  offers “our contributions in this batch” under MIT.

## Exact Verification

### The Number System of the Certificates

All five certificates are rational; none uses an algebraic number (F1).

- **The integer certificate** (`.pin`) has a first line `n H D` and one row `x y t` per
  square, the format of the #1318 and #1369 certificates.
  The container is $[0, H/D]^2$, a square has centre $(x/D, y/D)$, and its edge
  direction is $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$, so $t/D$ is the tangent of
  half the rotation angle.
  That direction has length exactly 1 for every integer $t$, so every square is exactly
  a unit square and nothing is scaled.
- **The denominator** $D$ is $10^{24}$ at all five counts.
- **The `Witness/v2` file** is block YAML in the `center-basis` representation, with
  rational strings.

### Route 1: This Repository’s Verifier

Each `Witness/v2` file was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The driver validates each document as if it sat beside this repository’s schema, so no
file of the source could supply one.

### Route 2: Clean-Room Verifier

[`r1318_exact.py`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py)
(SHA-256 `41bc8cff6ec1eda4b107881ce3ea68dec14ecd058e2b1b0e6208ee8ac5f55e03`) imports the
Python standard library only and decides in `int` and `fractions.Fraction`. It was run
twice per count:

- **On the integer certificate**, which it parses itself.
  Here Route 2 shares neither an input file nor a parser with Route 1.
- **On the `Witness/v2` file**, parsed with PyYAML and handed over as a mapping.

It checks the count and the ids, that every square is exactly a unit square, and that
every corner lies in $[0, S_n]^2$. Every pair is decided: by the centre distance alone
when its square is at least 8, and otherwise by the separating-axis test (Method A),
with exact polygon clipping (Method B) deciding again every pair whose bounding boxes
meet. Its 13 synthetic self-tests pass (`out/selftest.json`, byte-identical to this
morning’s receipt).

### Results of Both Routes

| $n$ | Pairs tested | Touching pairs | Corner coordinates on a wall | Least wall clearance | Least pair gap | Method A/B disagreements | Controls as expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 603 | 181,503 | 0 | 32 | 0 | $9.948 \times 10^{-14}$ | 0 | 5 of 5 |
| 654 | 213,531 | 0 | 162 | 0 | $9.948 \times 10^{-14}$ | 0 | 5 of 5 |
| 707 | 249,571 | 0 | 150 | 0 | $1.009 \times 10^{-13}$ | 0 | 5 of 5 |
| 762 | 289,941 | 0 | 116 | 0 | $9.948 \times 10^{-14}$ | 0 | 5 of 5 |
| 819 | 334,971 | 0 | 86 | 0 | $9.745 \times 10^{-14}$ | 0 | 5 of 5 |

At every count Route 2 returns the same result from both encodings, the two encodings
give the same four corners for every square in file order, and Route 2’s side, least
wall clearance and least pair gap equal Route 1’s as exact rationals
(`out/route1-sqpack-nNNNN.json`, `out/route2-cleanroom-nNNNN.json`). The five counts sum
to 1,269,517 pairs, the number the issue gives.

### Padding of the Certificates

No two squares touch in any of the five packings, and all five touch their walls (F5).
`devtools.contraction_margin --no-routes`, run on each new certificate alone, shrinks it
until its squares first touch (`out/contraction-own-nNNNN.json`):

| $n$ | Least pair gap | Uniform contraction to first contact, $1 - \lambda^*$ | Contraction margin of the side | Side at first contact |
| ---: | ---: | ---: | ---: | --- |
| 603 | $9.948 \times 10^{-14}$ | $9.948 \times 10^{-14}$ | $2.385 \times 10^{-12}$ | `24.981007542934975976458359915112`… |
| 654 | $9.948 \times 10^{-14}$ | $9.948 \times 10^{-14}$ | $2.485 \times 10^{-12}$ | `25.986122340956995689289249246769`… |
| 707 | $1.009 \times 10^{-13}$ | $1.009 \times 10^{-13}$ | $2.623 \times 10^{-12}$ | `26.991645109440997863292492280487`… |
| 762 | $9.948 \times 10^{-14}$ | $9.948 \times 10^{-14}$ | $2.677 \times 10^{-12}$ | `27.995594884202203143702912883475`… |
| 819 | $9.745 \times 10^{-14}$ | $9.633 \times 10^{-14}$ | $2.692 \times 10^{-12}$ | `28.999827218608676644463165305642`… |

So the certificates are padded by about $10^{-13}$ of each centre distance, which is
about $2.5 \times 10^{-12}$ of each side.
The batch’s README says the published rows carry a “1e-13 centre stretch” and that the
conversion added none; this measurement agrees with it.
The fifteen certificates of #1369 carried about $10^{-12}$, ten times as much.
The bound proved is $S_n$ as certified.

## Controls

Five whole documents per count, each written as a `corners` `Witness/v2` file in JSON
and decided by both routes (`out/controls-nNNNN.json`):

| Control | Perturbation | Expected | Result at five counts |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | the subject rewritten as corners, unchanged | both accept | both accept, 5 of 5 |
| `K1_tightest_pair_overlap` | planted overlap: one square of the tightest pair moved toward the other by the gap plus $10^{-30}$ | both refuse | both refuse, 5 of 5 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse | both refuse, 5 of 5 |
| `K4_duplicate_square` | planted overlap: the last square given the first square’s corners | both refuse | both refuse, 5 of 5 |
| `K5_scale_1e-9` | the witness scaled down by $10^{-9}$: every centre and the side multiplied by $1 - 10^{-9}$, each square kept an exact unit square | both refuse | both refuse, 5 of 5 |

`K0` shows that a refusal of `K1` to `K5` comes from the perturbation and not from the
rewriting. These are this morning’s five controls, unchanged.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The five standing files were fetched over HTTPS,
matched the SHA-256 the partition’s `_receipt.json` lists, and were verified here on
both routes before their sides were used (`out/standing-comparison-nNNNN.json`). No `T-`
entry of `packing/frontier/results.yaml` holds an upper bound at any of the five counts,
so the standing verified bound at each is the partition’s witness, `W-n1024-n0603` to
`W-n1024-n0819`, and has no `T-` id.
When this review ran the issue had no intake row on `main`; the triage row entered
`main` afterwards, with the owner’s questions on bead `think-157g`.

### Standing Holders, Option D and Identity

`devtools.contraction_margin --no-routes` shrank each standing witness until its squares
first touch and compared the new side with that floor, on exact sides
(`out/contraction-nNNNN.json`). The owner’s rule of 17 November 2026 (`think-b0w5`,
option D) counts a later certificate as a restatement when it does not beat that floor.
`devtools.measure_identity` compared each new packing with the standing one under the
box’s eight symmetries (`out/identity-nNNNN.json`). The identity columns are
measurements; whether a count is a new arrangement or a refinement is the owner’s to
record.

| $n$ | Holder in the manifest | Source in the manifest | Standing contraction margin | Gain | Gain over margin | `within_margin` | Pairs with the standing packing under a symmetry | Moved beyond 0.1 | Moved beyond 0.01 | Largest move |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 603 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $4.876 \times 10^{-12}$ | $4.695 \times 10^{-4}$ | $9.630 \times 10^{7}$ | `false` | yes | 71 | 233 | 0.248895 |
| 654 | avazaku | Kaggle competition notebook, 2026-12-01 | $5.116 \times 10^{-12}$ | $1.370 \times 10^{-3}$ | $2.677 \times 10^{8}$ | `false` | yes | 89 | 227 | 0.248828 |
| 707 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $1.223 \times 10^{-11}$ | $3.480 \times 10^{-3}$ | $2.846 \times 10^{8}$ | `false` | yes | 54 | 211 | 0.425335 |
| 762 | Canonical integer square grid | Integer square grid (row-major-y-up), no date | 0 | $4.405 \times 10^{-3}$ | — | `false` | no | 371 | 380 | 1.41414 |
| 819 | Canonical integer square grid | Integer square grid (row-major-y-up), no date | 0 | $1.728 \times 10^{-4}$ | — | `false` | no | 388 | 404 | 1.41421 |

- **Option D:** `within_margin` is `false` at all five counts.
  At 603, 654 and 707 the gain is about $10^{8}$ standing margins.
  At 762 and 819 the standing packing is the integer grid, whose squares touch (2,883
  and 3,105 touching pairs), so its margin is 0 and the new side is below its floor.
- **At 603, 654 and 707 the new packing pairs with the standing one** square for square
  under a symmetry of the box.
  A minority of squares moves beyond 0.1 (71, 89 and 54) and none moves beyond 0.43, so
  these keep most of the standing arrangement and change part of it.
- **At 762 and 819 nothing pairs:** the standing packing is the $28 \times 28$ or
  $29 \times 29$ grid, and the new packings tilt 258 and 272 squares by more than one
  degree.

### The Earlier Pending Certificates at 762 and 707

Two earlier certificates at these counts are named in `result-requests.yaml` and can be
read at a pinned commit.
Each was held to the SHA-256 its own review pinned and measured the same way
(`out/contraction-issue1369-n0762.json`, `out/contraction-issue1278-n0707.json`, and the
second pair of each identity receipt).

| $n$ | Earlier certificate | Its exact side | Exact gain over it | Its contraction margin | Gain over margin | `within_margin` | Pairs with it under a symmetry | Moved beyond 0.1 | Moved beyond 0.01 | Largest move |
| ---: | --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 762 | #1369, `witnesses/n0762.yaml` at `d0551b8a` | `27.996091747008558488561942` | `0.000496862803677973817724` | $2.703 \times 10^{-11}$ | $1.838 \times 10^{7}$ | `false` | yes | 4 | 101 | 0.129967 |
| 707 | #1278, `pinwheels_dec16/witnesses/n0707.yaml` at `4d837b77` | `26.993277762040176051674815647505`… | `0.001632652596555553406314647505`… | $2.699 \times 10^{-56}$ | $6.048 \times 10^{52}$ | `false` | no | 441 | 491 | 1.15882 |

- **762 against #1369.** The new certificate is below the same reporter’s certificate of
  22 December by $4.97 \times 10^{-4}$, which is $1.8 \times 10^{7}$ times that
  certificate’s contraction margin, so under option D it is not a restatement of it.
  The two packings pair square for square under a symmetry: four squares move beyond
  0.1, 101 beyond 0.01, and the largest move is 0.130. By this measure the new packing
  keeps the arrangement of #1369’s and changes little of it.
- **707 against #1278.** The new side is below the latest side of #1278 at 707 (the
  second version, of 16 December, with 12-place ceiling `26.993277762041`) by
  $1.63 \times 10^{-3}$. No symmetry pairs the two packings and 441 of 707 squares move
  beyond 0.1: the new packing is not Joost de Winter’s pinwheel.
  It pairs with the standing packing instead, as the table above shows.
- **What the issue says about 707.** “At 707 it is also below the accepted bound in
  #1278.” The number is right.
  The word “accepted” is that of the project’s reply of 17 December on #1278, which
  called its eleven bounds accepted.
  On `main` the 707 bound of #1278 is queued with triage pending, no register entry
  holds it, and the standing verified side at 707 is still the partition’s
  `26.9951251454323376`.
- **Not compared.** #1362 lists 762 among 43 public packings in an attachment that this
  repository’s record says could not be fetched; #1369 read its side at 762 as
  `27.999312454409`. That packing was not compared here.

### Neighbouring Counts

Against the manifest’s standing sides, no count below one of the five has a standing
side above the new side at that count, and no count above has one below it
(`out/neighbours.json`). Adopting these bounds would by itself move no neighbouring
count.

## Overlaps With Other Reports

Facts as read; the report-order rule is the owner’s to apply.

- **603 and 654** are among the 183 counts of the pointer
  [#1279](https://github.com/jlevy/squares/issues/1279) (16 December), whose sides are
  in an attached file that was not fetched.
  A comment of 16 December on [#1281](https://github.com/jlevy/squares/issues/1281)
  gives a public side `24.981417319506` at 603; the new side is below it by
  $4.1 \times 10^{-4}$.
- **707** is in [#1278](https://github.com/jlevy/squares/issues/1278) (16 December) at
  `26.993277762041`, above the new side.
- **762** is in the pointer [#1362](https://github.com/jlevy/squares/issues/1362) (21
  December) and in #1369 (22 December, `27.996091747009`), both above the new side.
- **819** is in no entry of `result-requests.yaml`.
- **Smaller sides without coordinates are on the site at 762 and 819.** The manifest
  carries the Kaggle scores `27.995547022329074` and `28.99974838857453` (Cats and
  boxes, 29 November) as claim-only notes.
  Both are below the new certified sides, so at these two counts the certificates
  improve the verified bound only.
- **Shorter public coordinates, as the issue states them.** A later snapshot of
  jazivxt’s public notebook has sides of about `24.980970606389`, `25.986122340628`,
  `26.991598959019`, `27.995584727704` and `28.999819039506`. As stated these are below
  the certified sides by $3.7 \times 10^{-5}$, $3.3 \times 10^{-10}$,
  $4.6 \times 10^{-5}$, $1.0 \times 10^{-5}$ and $8.2 \times 10^{-6}$. The batch’s
  README adds that the latest build of prvsiyan’s notebook replaced these five packings
  with shorter ones, and that inversion’s Kaggle table lists shorter sides still without
  coordinates. None of this was fetched, and the source offers no certificate of a
  shorter packing. The issue claims no record.
- **Nothing on `main` already improves any of the five counts**: each standing side is
  the partition’s.

## Stated Credit, Parents and Licences

Facts as read in the issue, the batch’s `README.md`, `NOTICE` and `LICENSE-MIT`, and the
root `README.md`. None was checked against a source packing, and none is a decision
about credit.

- **The credit line.** “Packings: prvsiyan (Kaggle).
  Arrangements found with GPT-6.3 Astra.
  Starting packings: jazivxt (Apache 2.0).” It is the same in the issue, the batch’s
  README and the root README.
- **The account.** The issue was filed by `cubres`. The batch’s MIT licence is in the
  name of prvsiyan, and its README calls prvsiyan’s Kaggle notebook “our notebook”.
  Neither identity was checked; this is owner question 2 of this morning’s review, still
  open.
- **Where the coordinates come from.** The README says they were published in version
  236 of that notebook, in a `submission.csv` with SHA-256
  `74c12c45794332e0f4955d4e93b9cd8199aeecd8c45717c8598c772afadb60bf`. The conversion
  read the numbers as binary64, reduced angles modulo a quarter turn, rounded centres
  and $\tan(\theta/2)$ to denominator $10^{24}$, translated the centres and rounded the
  side outward.
- **Parents.** All five start from jazivxt’s notebook Boxed In Sub, which the source
  states is under the Apache License 2.0. The first batch’s README says the author of a
  source notebook is not always the first finder of a layout.
  At 603, 654 and 707 the measurement above pairs each new packing with the standing
  one, whose manifest holders are malyshevdanil and avazaku.
- **Licences.** “Our contributions” in the batch are MIT; the root licence is Apache
  2.0; the NOTICE says the Apache terms of the starting packings continue to apply and
  asserts no further upstream notice.
- **The AI statement.** The issue and the READMEs say only “Arrangements found with
  GPT-6.3 Astra”. The commit that added the batch carries `Co-Authored-By: Claude Code`.
  #1369 said Claude did the search and the certificates under human direction, with part
  of the linear-programming code by GPT-6.3 Astra.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, `sqpack.verify`’s
  separating-axis test over all pairs, and `sqpack.witness`’s reading of centre and
  basis.
- **Route 2** trusts CPython’s `int` and `Fraction` and its own 670 lines, held by 13
  self-tests and here by 25 control documents.
  It shares no code with Route 1 or with the source, and on the integer certificate no
  input file.
- **What the two share:** the Python interpreter, this reviewer and, in Route 2’s second
  run, the bytes of the `Witness/v2` file and PyYAML.
- **The measurements** read byte-identical copies of the witnesses; the receipts carry
  their SHA-256. `devtools.contraction_margin` also holds each certificate to its own
  exact wall and pair checks, a third exact reading of the five new files, the five
  standing files and the two earlier certificates.
- **Confirmation wording:** each bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producers’ programs, which were not run.
  The producers’ own logs of this repository’s verifier state the same exact figures as
  Route 1 (F18).

## Findings

Eighteen notes, as frozen before this document was written.
None is blocking.

- **F1 (note, number system):** rational throughout, in the integer format of the #1318
  and #1369 certificates, with $D = 10^{24}$ at all five counts.
- **F2 (note, encodings and digests):** the integer certificate and the `Witness/v2`
  file hold the same packing at all five counts, and the root `SHA256SUMS` matches 73 of
  73 files, the 20 of the batch among them.
- **F3 (note, the witness files):** all five load as submitted and name
  `witness.schema.yaml`. Each carries `claim` with `coordinate_provenance: verified` and
  `method: exact-algebraic`, no `source` block, and a `certificate` block whose `replay`
  is a command of the source.
  `verified` is the schema’s word for coordinates this repository can re-derive; whether
  an imported copy keeps it is the import’s to set.
- **F4 (note, the issue’s figures):** each stated side is the exact 12-place ceiling,
  each “Verified bound” is the 14-place ceiling of the standing side, each “Below it by”
  is the exact gain rounded at 10 places, and the pair count is exact.
- **F5 (note, padding):** no two squares touch; the least pair gaps are
  $9.7 \times 10^{-14}$ to $1.0 \times 10^{-13}$ and each certificate’s own contraction
  margin is $2.4 \times 10^{-12}$ to $2.7 \times 10^{-12}$ of its side.
  The source says the stretch was in the published rows.
- **F6 (note, the standing witnesses):** the five partition files match the receipt’s
  digests and pass both routes.
  No `T-` entry holds any of the five counts.
- **F7 (note, option D against the standing witness):** `within_margin` is `false` at
  all five counts; the least ratio of gain to standing margin is $9.6 \times 10^{7}$, at
  603, and the two grids have margin 0.
- **F8 (note, 762 against #1369):** the new side is `0.000496862803677973817724` below
  #1369’s, $1.8 \times 10^{7}$ of its margins, so `within_margin` is `false`. A symmetry
  pairs the two packings with four squares moved beyond 0.1.
- **F9 (note, 707 against #1278):** the new side is below #1278’s latest by
  $1.63 \times 10^{-3}$, `within_margin` is `false`, and no symmetry pairs the two.
  The issue’s “accepted bound in #1278” is true of the number; “accepted” is the reply’s
  word, and on `main` that bound is queued with triage pending.
- **F10 (note, identity against the standing packing):** 603, 654 and 707 pair with the
  standing arrangement under a symmetry, with 71, 89 and 54 squares moved beyond 0.1;
  762 and 819 stand against the grid and do not pair.
- **F11 (note, shorter public coordinates):** the issue and the batch’s README say
  shorter public packings exist at all five counts, in a later snapshot of jazivxt’s
  notebook and in the latest build of prvsiyan’s own, and that a Kaggle table lists
  shorter sides still.
  None was fetched and none is certified in the source.
- **F12 (note, claim-only notes on `main`):** at 762 and 819 the manifest lists Kaggle
  scores without coordinates below the new sides, so the certificates improve the
  verified bound only there.
- **F13 (note, overlaps):** 603 and 654 are in the pointer #1279, 603 also in a comment
  on #1281, 707 in #1278, 762 in the pointer #1362 and in #1369, and 819 in no entry.
  Each is earlier, and where a side is on record it is larger.
- **F14 (note, credit and AI statements):** as written.
  The issue: “Arrangements found with GPT-6.3 Astra”.
  The source’s commit: `Co-Authored-By: Claude Code`. #1369’s statement was different.
  This review ran on Claude.
- **F15 (note, accounts and licences):** filed by `cubres`; the batch’s MIT licence
  names prvsiyan and its README says “our notebook”.
  Neither identity was checked.
  MIT for the batch’s contributions over Apache 2.0 starting packings.
- **F16 (note, controls):** 25 of 25 control documents behaved as planned on both
  routes: five unchanged rewritings accepted, 20 perturbed ones refused, among them the
  witness scaled down by $10^{-9}$ and two planted overlaps at every count.
- **F17 (note, neighbours):** adopting the bounds moves no neighbouring count.
- **F18 (note, the source’s logs):** the five logs of `packing-witness verify` that the
  batch ships state the same side, pair count, least wall clearance, least pair gap and
  witness id as Route 1 here.
  They name commit `43b63f08` of this repository, an ancestor of the `main` this review
  ran on. No program of the source was opened or run.

## Open Questions for the Owner

This review decides none of these.
The ten follow the open questions of
[this morning’s review](review-2026-12-23-upper-bounds-1359-to-1372.md#open-questions-for-the-owner)
as they apply to this issue; question 6 is wider here.

1. **Attribution at each count.** Whom the record credits: the issue asks for “prvsiyan
   (Kaggle)” with jazivxt as the author of the starting packings.
   At 603, 654 and 707 the new packings keep most of the standing arrangement, whose
   manifest holders are malyshevdanil and avazaku; the Kaggle parentage was not checked.
2. **Accounts and names.** Whether the account `cubres` is credited as “prvsiyan
   (Kaggle)”, as #1369 and this issue ask.
3. **Licence acceptability.** Whether packings adapted from a Kaggle notebook stated as
   Apache 2.0 may enter the corpus from a batch offered under MIT, and under what
   notice.
4. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above: 603, 654 and 707 keep most of the standing arrangement,
   and 762 keeps #1369’s.
5. **Report order.** How the rule of 14 October applies at 707 against #1278, at 762
   against #1369 and the pointer #1362, and at 603 and 654 against the pointer #1279. At
   762 the same reporter now has two certificates of one arrangement, a day apart;
   whether the record carries both or the later alone is open with #1369’s import.
6. **Shorter public packings.** The reporter says shorter public coordinates exist at
   all five counts and certifies none of them.
   Whether these five certificates are registered as the verified bounds meanwhile, and
   whether the record notes the shorter public sides and the Kaggle scores without
   coordinates at 762 and 819.
7. **Registration and its path.** Whether and how the five bounds enter the
   `n = 325..1024` partition.
8. **Padded certificates.** Whether certificates that keep every pair about $10^{-13}$
   apart are recorded as they are.
   Under option D a later certificate of the same packing within $2.4 \times 10^{-12}$
   to $2.7 \times 10^{-12}$ of these sides would be a restatement.
9. **The `claim` value.** Whether an imported witness keeps
   `coordinate_provenance: verified` and the `certificate` block as the authors wrote
   them (F3).
10. **The AI statement.** Which statement the record carries where the issue and the
    commit trailer differ (F14).

## What Was Not Checked

- No program of the source was opened or run: `check.py`, `check_batch.py` and the
  integer checker’s log are as the authors state them.
- No Kaggle data was fetched: no notebook, dataset, table or leaderboard.
  The notebook version, the `submission.csv` digest, the starting packings and every
  shorter public side are as stated.
- The attachments of #1279 and #1362 were not fetched, so the pointers’ packings at 603,
  654 and 762 were not compared.
- No statement about optimality was reviewed; the issue makes none.
- A commit to the source after the pinned one is not covered, nor is a comment on the
  issue after it was read.
- The comparison is with `main` at `11fee112f7` and the partition pinned there.
- Neighbour monotonicity was read from the manifest’s sides and the issue’s 12-place
  figures.
- The lower bounds of the five cases were not compared with the new sides.

## What I Ran

Everything of this lane ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`), one
process at a time. The lane used about 15 CPU-minutes, against its cap of two CPU-hours;
the longest single computation took 132 CPU-seconds.

| Program or step | Output | CPU time |
| --- | --- | ---: |
| `r1318_exact.py --selftest` | `13/13`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1390_derive.py` | the claim-carrying copy of #1278’s 707 witness, with the digest the #1278 review pinned (`out/derived-n0707-issue1278.json`) | under 1 s |
| `rub_run.py`, five counts in five processes (Route 1, Route 2 on both encodings, the standing witness on both routes, five controls) | valid on both routes with exact agreement at five counts, 25 of 25 controls as expected, `ALL_OK True` five times | 593 s |
| `rub_bookkeeping.py` | custody and neighbours (`out/custody.json`, `out/neighbours.json`) | under 1 s |
| `devtools.contraction_margin --no-routes`, twelve runs | `within_margin: false` seven times; five own margins (`out/contraction-*.json`) | 172 s |
| `devtools.measure_identity`, five runs | `out/identity-nNNNN.json` | 20 s |
| `r1390_tables.py` | `out/summary.json` and this document’s tables | under 1 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files.
An import lane can reuse the receipts, `out/summary.json` and the digests in
`out/custody.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
