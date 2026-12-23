# Upper Bounds at Fourteen Counts Between 342 and 999 in Issue #1395: Stage 4 Verification

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1395](https://github.com/jlevy/squares/issues/1395) (“Smaller certified upper bounds
for 14 counts between 342 and 999”), filed by Joost de Winter (`@JoostdeWinter`) at
2026-12-23T16:57:28Z, with one comment when read at 17:37Z: the project’s
acknowledgement of 17:01:31Z, which reports nothing.
The issue reports fourteen packings of unit squares, at 342, 371, 411, 417, 461, 462,
542, 605, 644, 761, 868, 903, 989 and 999, each below this repository’s standing
verified side. It names the packing each one starts from, most of them other people’s
public packings, and asks that those credits be kept.

**Source:**
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/8ae6f7c627e5500e59639b306dc732707f4129f7/fourteen_packings_dec23)
at commit `8ae6f7c627e5500e59639b306dc732707f4129f7` (2026-12-23T16:49:52Z, eight
minutes before the issue), the head of `main` when read.
The issue links the branch folder, not a commit; the pin is this lane’s, and it is the
commit the intake row on `main` records.
The fourteen certificates are in `fourteen_packings_dec23/`.

All 67 files of the folder, the root `LICENSE` and four comparison files of the same
commit (10,222,703 bytes in 72 files) are pinned by byte length and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/out/custody.json),
and the folder’s `SHA256SUMS` matches all 66 files it lists.
The digests of each witness and each integer certificate are under
[Pins](#pins-of-the-witnesses).

**Reviewed at:** `main` at `84f21d8a2d`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`). When the review ran
the issue had no intake row on `main`; the row entered `main` afterwards, with the
owner’s questions on bead `think-8c88`.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 verification lane `lane-r1395` (bead `think-2gxj`). The issue says GPT-6.3
Astra did the work and Claude Opus 5.6 checked the certificates and prepared the folder,
and the source’s commit carries a `Co-Authored-By: Claude Opus 5.6` trailer, so this
reviewer shares a system family with the checker of the subject (finding F17). The lane
froze its plan and controls (`9104fcd576`) before fetching any object of the source,
then its subjects and its two programs (`34e7f82b01`) before opening any program of the
source, and it opened none.
Receipts and findings were frozen (`03a6b434d4`) before this document was written.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1395-review-2026-12-23/`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/README.md).
The method, the tools and the shape of this report are those of today’s reviews of
[#1359 to #1372](review-2026-12-23-upper-bounds-1359-to-1372.md) and of
[#1390](review-2026-12-23-cubres-1390-upper-bounds-five-counts.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all fourteen packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every count: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals on the `Witness/v2` file,
and the clean-room `Fraction` verifier of the #1318 packet on the integer certificate
and again on the `Witness/v2` file.
They agree exactly on the side, the least wall clearance and the least pair gap at every
count, and each 12-place figure of the issue is the exact ceiling of the certified side.

| $n$ | Exact certified side $S_n$ | Issue’s side is its 12-place ceiling | Route 1 | Route 2 | Standing verified side on `main` | Exact gain | Option D: `within_margin` |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 342 | `18.964037704963315275607135`… | yes | pass | pass | `18.9643008650643342` | `0.000263160101018924392864`… | `false` |
| 371 | `19.773882395791872384902633`… | yes | pass | pass | `19.7763033835418866` | `0.002420987750014215097366`… | `false` |
| 411 | `20.774170851753874616640738`… | yes | pass | pass | `20.7763033835918849` | `0.002132531838010283359261`… | `false` |
| 417 | `20.893937590488914353669624`… | yes | pass | pass | `20.8971430448219891` | `0.003205454333074746330375`… | `false` |
| 461 | `21.928531958758574136068015`… | yes | pass | pass | `21.9320019595867676` | `0.003470000828193463931984`… | `false` |
| 462 | `21.945792127432441566829110`… | yes | pass | pass | `21.947972344141367` | `0.002180216708925433170889`… | `false` |
| 542 | `23.775215989680300574957248`… | yes | pass | pass | `23.7783997575350222` | `0.003183767854721625042751`… | `false` |
| 605 | `24.999659985712189994578464`… | yes | pass | pass | `25` | `0.000340014287810005421535`… | `false` |
| 644 | `25.840013067588342686225812`… | yes | pass | pass | `25.8460711871848352` | `0.006058119596492513774187`… | `false` |
| 761 | `27.989020776183494219484988`… | yes | pass | pass | `27.9903451722030389` | `0.001324396019544680515011`… | `false` |
| 868 | `29.890822455156384124861331`… | yes | pass | pass | `29.8911855988584417` | `0.000363143702057575138668`… | `false` |
| 903 | `30.531702460813750206752714`… | yes | pass | pass | `30.5331692820509663` | `0.001466821237216093247285`… | `false` |
| 989 | `31.874982822593489130328004`… | yes | pass | pass | `31.8811770850439854` | `0.006194262450496269671995`… | `false` |
| 999 | `31.992688923494038678738628`… | yes | pass | pass | `31.9950431627126191` | `0.002354239218580421261371`… | `false` |

Each certified side is an exact terminating decimal of 55 to 80 places, shown here cut
at 24; the exact rationals are in
[`out/summary.json`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/out/summary.json).
“Option D” is the owner’s rule `think-b0w5`: `false` means the new side is below the
standing packing shrunk to first contact, so the count is not a restatement of the
standing certificate.

Things for the author to know:

- **Your witness files load here as submitted (F3).** All fourteen pass this
  repository’s loader and schema unchanged.
- **Your two encodings hold the same packing** at every count, square for square and in
  the same corner order (F2).
- **Your certificates are not padded (F5).** The closest pair of squares is
  $4 \times 10^{-55}$ to $3 \times 10^{-80}$ apart, three or four units of the
  certificate’s denominator, and no pair touches.
- **Your table’s first three columns check out (F4).** Each “SquareMath value” is the
  standing side rounded up at 14 places, each “Below SquareMath by” is the exact gain
  rounded at 8 places, and 3,106,603 is the number of pairs Route 1 tested.
- **The three earlier sides you name that this repository can read are above yours
  (F8).** The new side is below #1278’s latest 999 by `0.001095163030…`, below #1369’s
  461 by `0.002030649369…` and below #1362’s 605 by `0.000177534017…`.
- **Two of your statements could not be reproduced as written; neither touches a
  bound.**
  - At 461 the “best public coordinates” difference `0.00203064` is the gain over
    #1369’s certificate cut at 8 places, not rounded as your other columns are
    (`0.00203065`). Either that figure was truncated or the public packing you compared
    is more than $4.3 \times 10^{-9}$ shorter than that certificate, which this
    repository does not hold (F9).
  - At 342 the README’s table says “nine squares moved by more than 0.05”. Against the
    record copy of prvsiyan’s packing that `credits.csv` names as the start, 20 squares
    of the certified packing lie more than 0.05 from their counterparts and 16 more than
    0.1 (F12).
- **The lineage you state shows in the packings where this repository holds the start
  (F11).** All 556 squares of your #1278 pinwheel are found in the new 605 within 0.1,
  and 369 of the 371 squares of the new 371 in the new 411.
- **The logs you ship of this repository’s verifier agree with Route 1 here** on the
  side, the pair count, the least wall clearance and the least pair gap (F18).
- **Your programs were neither read nor run.** `verify.py` and `verify_vertices.py` are
  not checked.
- **No Kaggle data was fetched.** The leaderboard scores, the team names, the versions
  of the Union Register and every public side this repository does not hold are as you
  state them.

Nineteen findings, all notes; none blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by both routes, which share
no code. *Measured* means computed by a maintained repository tool or by this lane’s
lineage program, which decide padding or resemblance and nothing about validity.
*Not checked* means read in the issue or the source and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| Each file is a packing of $n$ unit squares in a square of side $S_n$, at fourteen counts | verified here | true on both routes at all fourteen, with 0 disagreements between the two pair predicates of Route 2 |
| Each “New side (rounded up)” | verified here | true: each is the exact 12-place ceiling of $S_n$ |
| Each side is below the “SquareMath value”, by the difference stated | verified here | true against the standing witness of each count; the stated values are 14-place ceilings and the differences are the exact gains rounded at 8 places |
| “Below the best public coordinates by”, at 411, 605 and 999 | verified here as to the number | the stated difference is the exact gain over the standing side (411), over #1362’s side (605) and over #1278’s latest side (999), rounded at 8 places |
| “Below the best public coordinates by”, at the other eleven counts | not checked | `main` holds no public side that gives the stated difference; at 461 it is #1369’s only if the figure was cut and not rounded (F9) |
| “The sides are also below those in #1278 (999) … #1362 (605) and #1369 (461)” | verified here | true, by the exact gains under [Earlier Certificates](#the-earlier-certificates-at-461-605-and-999) |
| “… #1279 (417, 461, 462, 542, 644, 761, 868 and 903)” | not checked | the eight counts are in #1279’s list; its sides are in a file this repository never held |
| “Above the best Kaggle score by”, at 605 | verified here as to the number | the stated difference is the certified side less the claim-only score the manifest carries, rounded at 8 places |
| “Above the best Kaggle score by”, at the other thirteen counts; the leaderboard, its teams, “Cats and boxes had practically the same side at 417 earlier” | not checked | no leaderboard was fetched and the manifest carries no score at those counts |
| The folder holds an integer certificate and a `Witness/v2` file per count, two checkers and a log of this repository’s verifier per count | verified here as to the files | 14 of each, pinned; the fourteen logs agree with Route 1 (F18); the checkers were not opened |
| None is the standing packing with its padding removed | measured | `within_margin: false` at all fourteen counts |
| Relation of each packing to the standing arrangement and to the earlier certificates at 461 and 999 | measured | under [Comparison With the Record on `main`](#comparison-with-the-record-on-main); kind is not decided here |
| 605 starts from the 556 of #1278; 371 from the 411 of this folder | measured | consistent: 556 of 556 and 369 of 371 squares found within 0.1 (F11) |
| The other “Starts from” entries | measured in part | against the standing witness at each named count, which is the named source at 454 and 808 only (F11); the Union Register versions named were not fetched |
| The results at 342, 644 and 868 “lie close to the public packings of the same count” | measured against the standing packing | 17, 33 and 34 squares move beyond 0.1; at 644 and 868 the issue credits the near packing to another author than the standing holder, and that packing is not held here (F10) |
| The result at 605 lies close to the public packing of the same count | not checked | that packing is #1362’s, whose attachment could not be fetched (F8) |
| “nine squares moved by more than 0.05” at 342 | measured | 20 lie more than 0.05 from their counterparts in the record copy named as the start (F12) |
| Credit lines of `credits.csv`, the licences of the sources, the search description, the earliest pinwheels | not checked | recorded as stated |
| Both offline checkers pass all 3,106,603 pairs | not checked | nothing of the source was run and no program was opened; the pair count is Route 1’s |
| “GPT-6.3 Astra did the work. Claude Opus 5.6 checked the certificates and prepared the folder.” | not checked | recorded as written (F17) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue and its comment,
  `git ls-remote` of the source (refs only), today’s two reviews with their packets, the
  summary of today’s review of #1358 and #1362 and its row for 605, the receipts of the
  review of #1278 for 556 and 999 and of this morning’s review for #1369’s 461, the
  docstrings of the two measuring tools, the entries of
  `packing/campaign/result-requests.yaml` for #1278 and #1279, a search of
  `packing/frontier/results.yaml` for the fourteen counts, and the partition’s
  `manifest.json` and `_receipt.json`.
- **Then** the source was cloned with `--no-checkout` and extracted with `git archive`
  into an empty directory.
  The listing, the README, `credits.csv`, the notices, one log and the heads of the data
  files were read. The subjects file, a self-test receipt and two small programs were
  frozen: one writes the copies of #1278’s two witnesses that the measuring tools can
  read, the other is the lineage measurement the plan defines.
- **Then** the frozen programs decided the files and the maintained tools measured them.
  Every Python process that read a source file ran with `-I`.
- **No program of the source was opened or run**, and no Kaggle data was fetched.
  The issue carries no attachment.
- **Deviations from the frozen plan** are listed in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/frozen/findings.txt).
  The ones that bear on a reader’s trust:
  - The driver, the bookkeeping program and the clean-room verifier are reused in place
    and unchanged, not written for this review.
    The verifier was frozen on 17 December before the review of #1318 opened its
    source’s programs, and it shares no code with `sqpack` or with the source.
  - The attachment of #1362 answered HTTP 403 from this session.
    As the plan provides, the gain over its 605 is computed from the exact side today’s
    review of #1362 recorded, and option D and identity against it are not measured.
  - The lineage program reports two figures the plan did not name, beside the ones it
    did: the same assignment with each cost capped at 0.5, and the counts for the
    smaller packing’s tilted squares alone.
    This document tabulates the capped assignment; the uncapped one is in every receipt.
  - The plan’s second calibration, “an unrelated neighbouring count”, was fixed before
    the runs as the standing witness of the nearest other named start count.
    Several of those turned out to be related packings (F11).
  - `r1395_tables.py`, which prints this document’s tables from the receipts, was
    written after the frozen programs had started.
    It decides nothing.
- **Not done.** No registry, witness, `result-requests.yaml` or `intake-watch.yaml` was
  edited, nothing was registered and nothing was adopted.

## Pins of the Witnesses

Paths are relative to `fourteen_packings_dec23/witnesses/` and
`fourteen_packings_dec23/certificates/` at the pinned commit.

| $n$ | `Witness/v2` file | Bytes | SHA-256 | Integer certificate | Bytes | SHA-256 |
| ---: | --- | ---: | --- | --- | ---: | --- |
| 342 | `n342.yaml` | 247,431 | `14f2675691f80d10a9df6489561efd086aaaa1738717e32364cc6116cd771771` | `n342.pin` | 60,661 | `47c5826a82e0131b8c894dbb4596650edc81cc68398ee848390ccf6a63b17ef0` |
| 371 | `n371.yaml` | 137,430 | `3bec6e9afa571d81b30cfce349bbc5ffc89f5169eea96592a7d9917bef44fd26` | `n371.pin` | 62,008 | `e86aa174dfd99ae7e054477c43c8596ca8b17ca44c357250f291bd2ae648419e` |
| 411 | `n411.yaml` | 274,310 | `fe383a52809275120c4f6d59a51049001a619ff7f55d7bf31383e5974add473b` | `n411.pin` | 66,566 | `d2b3359fe3c17bece959e1822e4841ac8581fc7638c372dbd2f78f1ceb8e6b19` |
| 417 | `n417.yaml` | 207,062 | `4ce5a35fbc4a77322ab43c4b5c9a16b3843b39244237c2b1e4f3be4a30af26ac` | `n417.pin` | 99,543 | `af7b22f12671d1d79c883f3f4f33a10541c9d6ae00d096192b73e73e5e3ce0b3` |
| 461 | `n461.yaml` | 228,958 | `38af4b83392cdf0d16ddb8e71a6188e614f0a331e63b406869718faf99507d5b` | `n461.pin` | 110,239 | `82103ed89528de7543caca7716d218bfd029e8e8f0d208d4525219f4887d26df` |
| 462 | `n462.yaml` | 182,547 | `191a7713fb0e7aa4e0d081a373732bc33006d45694958a531618fba4a5d261b8` | `n462.pin` | 75,533 | `59c412d17d04a3fc827c09715458ec68d0eb0336a82edf38493280d754c77262` |
| 542 | `n542.yaml` | 343,176 | `e63a3e89f9f277d6f8d202d86e2ae16805a08b913165889a4343d0e9b8776be9` | `n542.pin` | 127,074 | `8e1f2114d83e28f98966eb2d82bbdff3f19630b496d52cb0603e67d99d143380` |
| 605 | `n605.yaml` | 388,350 | `37bc90f76341b80422911dcbb7cd4f8853ec7d242e2ccfffa6ac6ee0c581cf3b` | `n605.pin` | 107,945 | `65050d0349309d412f99a8a32606795d9dbd0801d4352ad6efacedc6cc7c557a` |
| 644 | `n644.yaml` | 435,690 | `bb76bcfe2f752a27f120d81493e3c450907a4bcb37ce275f6664476dc6b2a64a` | `n644.pin` | 151,561 | `ef3f5a0810b9a568762e9d66ce117d855f910d2d975ad826e9dd04399f04e706` |
| 761 | `n761.yaml` | 378,396 | `63c06b77c7fceabcfe102b6b5d9167baedd5b7d8192b018b3e05deda7fbdbcfa` | `n761.pin` | 124,711 | `65d4eb4981a7350bf75637bc71012efd45662003fbc4405d5459abb99eed458f` |
| 868 | `n868.yaml` | 356,546 | `d235374eeaa2bcd20c4feb2fcb8d638b2eef549cc8c70d2dc6d89bb73d095a86` | `n868.pin` | 152,861 | `968328e4933b525e08abd731e94dcadc07753b4659fec366d8ff67e04b320c9a` |
| 903 | `n903.yaml` | 451,568 | `f8460b6dbd473f88d22ec0e42baab6efc80e73fc7d3e5c7df6ecd0ec9c4bdf5a` | `n903.pin` | 219,315 | `fc21bc055d6e02cea21fc0660dea86e669dca4d12216b0859667452d1aa75ea2` |
| 989 | `n989.yaml` | 658,237 | `0f2fdb99312508f61fa01797eacab5f9e7f438b7aa4c1fd10bed85124466adde` | `n989.pin` | 175,617 | `7212cacc2d8332abc1f96c6c5b7205c5c29b4309cf8dfdc9149201dcee33ea62` |
| 999 | `n999.yaml` | 397,691 | `a75e2a349a45550e4200875a5b5717d6fdc926a615986fd7354ff65376c5e34b` | `n999.pin` | 170,316 | `139cc77c1434bb00731a80645a990dfb20099e9e64531ea18ddc17f2702ce4dc` |

Licence, credit and notice files found, with their SHA-256:

- **Root `LICENSE`:** MIT, “Copyright (c) 2026 Joost de Winter”, 1,072 bytes,
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`.
- **`credits.csv`:** 9,033 bytes,
  `9c7a9b600548b86b5471e45d7f8e00306b13f96a8680d9bee5ea8cbed6ed44d3`. One row per
  starting packing: count, listed author, the credit line of the source, the source and
  its licence.
- **`notices/NOTICE.txt`:** 1,405 bytes,
  `6669b381b835c073f46b6337aed779734d7504f7e3a2bcb15acf8ed38632e172`. It sorts the
  sources by licence: CC BY 4.0 for goodpjw2008’s Union Register (versions 189 and 265),
  for Sergio Fernández Rubio’s repository and for this project’s record copies of 342,
  454 and 808; Apache 2.0 for lightningv08’s notebook; MIT for Evan Daniel’s repository.
- **`notices/GeiserX-NOTICE.txt`:** 7,356 bytes,
  `1467edb3e517d16736748a3a72018d0a73fb47de825e5fb0b707a82a92361863`, Sergio Fernández
  Rubio’s own notice. It requires that a redistribution or derivative keep the notice and
  credit him, and it asks the same of Kaggle write-ups and of automated tools that reuse
  the material.
- **Licence texts:** `notices/Apache-2.0.txt`, `notices/CC-BY-4.0.txt`,
  `notices/Evan-Daniel-LICENSE.txt` and `notices/Squares-Project-LICENSE.txt`, pinned in
  `out/custody.json`.

## Exact Verification

### The Number System of the Certificates

All fourteen certificates are rational; none uses an algebraic number (F1).

- **The integer certificate** (`.pin`) has a first line `n H D` and one row `x y t` per
  square, the format of the #1278, #1318 and #1369 certificates, and the README states
  it. The container is $[0, H/D]^2$, a square has centre $(x/D, y/D)$, and its edge
  direction is $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$, so $t/D$ is the tangent of
  half the rotation angle.
  That direction has length exactly 1 for every integer $t$, so every square is exactly
  a unit square and nothing is scaled.
- **The denominator** $D$ is a power of ten from $10^{55}$ (462) to $10^{80}$ (417, 461,
  542, 644 and 903), given per count in the table below.
- **The `Witness/v2` file** is one line of JSON, which is YAML, in the `center-basis`
  representation with rational strings.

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
meet. Its 13 synthetic self-tests pass (`out/selftest.json`, byte-identical to the
receipt of today’s two reviews).

### Results of Both Routes

| $n$ | $D$ | Pairs tested | Touching pairs | Corner coordinates on a wall | Least wall clearance | Least pair gap | Own contraction $1 - \lambda^*$ | Own contraction margin | Method A/B disagreements | Controls as expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 342 | $10^{68}$ | 58,311 | 0 | 0 | $2.348 \times 10^{-86}$ | $3.404 \times 10^{-68}$ | $3.404 \times 10^{-68}$ | $6.115 \times 10^{-67}$ | 0 | 5 of 5 |
| 371 | $10^{66}$ | 68,635 | 0 | 86 | 0 | $3.413 \times 10^{-66}$ | $3.413 \times 10^{-66}$ | $6.407 \times 10^{-65}$ | 0 | 5 of 5 |
| 411 | $10^{62}$ | 84,255 | 0 | 0 | $4.121 \times 10^{-78}$ | $3.188 \times 10^{-62}$ | $3.188 \times 10^{-62}$ | $6.304 \times 10^{-61}$ | 0 | 5 of 5 |
| 417 | $10^{80}$ | 86,736 | 0 | 0 | $2.563 \times 10^{-81}$ | $3.404 \times 10^{-80}$ | $3.306 \times 10^{-80}$ | $6.667 \times 10^{-79}$ | 0 | 5 of 5 |
| 461 | $10^{80}$ | 106,030 | 0 | 2 | 0 | $2.973 \times 10^{-80}$ | $2.961 \times 10^{-80}$ | $6.315 \times 10^{-79}$ | 0 | 5 of 5 |
| 462 | $10^{55}$ | 106,491 | 0 | 0 | $4.736 \times 10^{-56}$ | $3.986 \times 10^{-55}$ | $3.986 \times 10^{-55}$ | $8.497 \times 10^{-54}$ | 0 | 5 of 5 |
| 542 | $10^{80}$ | 146,611 | 0 | 2 | 0 | $3.768 \times 10^{-80}$ | $3.490 \times 10^{-80}$ | $8.024 \times 10^{-79}$ | 0 | 5 of 5 |
| 605 | $10^{68}$ | 182,710 | 0 | 0 | $4.714 \times 10^{-69}$ | $3.241 \times 10^{-68}$ | $3.241 \times 10^{-68}$ | $7.879 \times 10^{-67}$ | 0 | 5 of 5 |
| 644 | $10^{80}$ | 207,046 | 0 | 0 | $1.563 \times 10^{-92}$ | $3.296 \times 10^{-80}$ | $3.296 \times 10^{-80}$ | $8.345 \times 10^{-79}$ | 0 | 5 of 5 |
| 761 | $10^{66}$ | 289,180 | 0 | 8 | 0 | $3.868 \times 10^{-66}$ | $3.868 \times 10^{-66}$ | $1.053 \times 10^{-64}$ | 0 | 5 of 5 |
| 868 | $10^{60}$ | 376,278 | 0 | 0 | $8.509 \times 10^{-61}$ | $3.365 \times 10^{-60}$ | $3.365 \times 10^{-60}$ | $9.899 \times 10^{-59}$ | 0 | 5 of 5 |
| 903 | $10^{80}$ | 407,253 | 0 | 0 | $7.298 \times 10^{-82}$ | $3.659 \times 10^{-80}$ | $3.658 \times 10^{-80}$ | $1.091 \times 10^{-78}$ | 0 | 5 of 5 |
| 989 | $10^{68}$ | 488,566 | 0 | 0 | $1.517 \times 10^{-69}$ | $2.946 \times 10^{-68}$ | $2.946 \times 10^{-68}$ | $9.207 \times 10^{-67}$ | 0 | 5 of 5 |
| 999 | $10^{60}$ | 498,501 | 0 | 0 | $2.906 \times 10^{-61}$ | $4.193 \times 10^{-60}$ | $4.170 \times 10^{-60}$ | $1.305 \times 10^{-58}$ | 0 | 5 of 5 |

At every count Route 2 returns the same result from both encodings, the two encodings
give the same four corners for every square in file order, and Route 2’s side, least
wall clearance and least pair gap equal Route 1’s as exact rationals
(`out/route1-sqpack-nNNNN.json`, `out/route2-cleanroom-nNNNN.json`). The fourteen counts
sum to 3,106,603 pairs, the number the source’s README gives.

### Padding of the Certificates

No two squares touch in any of the fourteen packings, and four of them (371, 461, 542
and 761) have corners on a wall (F5). `devtools.contraction_margin --no-routes`, run on
each new certificate alone, shrinks it until its squares first touch
(`out/contraction-own-nNNNN.json`); the two right-hand measurement columns of the table
above are its result.

The least pair gap is between 2.9 and 4.2 units of $1/D$ at every count, and the uniform
contraction to first contact takes between $8.5 \times 10^{-54}$ and
$6.3 \times 10^{-79}$ off the side.
So these certificates carry no padding beyond the rounding of the coordinates to the
denominator: the bound proved is $S_n$ as certified, and a later certificate of the same
packing could beat it under option D by re-solving, not by removing a margin.
The fifteen certificates of #1369 carried about $10^{-12}$ and the five of #1390 about
$10^{-13}$.

## Controls

Five whole documents per count, each written as a `corners` `Witness/v2` file in JSON
and decided by both routes (`out/controls-nNNNN.json`):

| Control | Perturbation | Expected | Result at fourteen counts |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | the subject rewritten as corners, unchanged | both accept | both accept, 14 of 14 |
| `K1_tightest_pair_overlap` | planted overlap: one square of the tightest pair moved toward the other by the gap plus $10^{-30}$ | both refuse | both refuse, 14 of 14 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse | both refuse, 14 of 14 |
| `K4_duplicate_square` | planted overlap: the last square given the first square’s corners | both refuse | both refuse, 14 of 14 |
| `K5_scale_1e-9` | the witness scaled down by $10^{-9}$: every centre and the side multiplied by $1 - 10^{-9}$, each square kept an exact unit square | both refuse | both refuse, 14 of 14 |

`K0` shows that a refusal of `K1` to `K5` comes from the perturbation and not from the
rewriting. These are the five controls of today’s two reviews, unchanged; 70 of 70
documents behaved as planned.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The fourteen standing files were fetched over HTTPS,
matched the SHA-256 the partition’s `_receipt.json` lists, and were verified here on
both routes before their sides were used (`out/standing-comparison-nNNNN.json`).

No entry of `packing/frontier/results.yaml` is an upper bound scoped to any of the
fourteen counts, and none of `T-460` to `T-468`, registered today, concerns one.
`T-189`, scoped to 237, states beyond-horizon sides at 342, 461 and 542 among fifteen;
they are above the partition’s sides by $4.06 \times 10^{-4}$, $4.12 \times 10^{-2}$ and
$5.00 \times 10^{-2}$. So the standing verified bound at each count is the partition’s
witness, `W-n1024-n0342` to `W-n1024-n0999`, and has no `T-` id.
Today’s review of #1358 and #1362 covers 46 counts, of which 605 is one of these
fourteen; that packing is compared below.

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
| 342 | prvsiyan | Kaggle competition notebook, 2026-11-20 | $3.663 \times 10^{-12}$ | $2.632 \times 10^{-4}$ | $7.185 \times 10^{7}$ | `false` | yes | 17 | 50 | 0.277391 |
| 371 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $9.426 \times 10^{-10}$ | $2.421 \times 10^{-3}$ | $2.569 \times 10^{6}$ | `false` | no | 125 | 167 | 1.16633 |
| 411 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $9.928 \times 10^{-10}$ | $2.133 \times 10^{-3}$ | $2.148 \times 10^{6}$ | `false` | no | 142 | 178 | 1.04355 |
| 417 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $9.989 \times 10^{-10}$ | $3.205 \times 10^{-3}$ | $3.209 \times 10^{6}$ | `false` | no | 125 | 181 | 1.11978 |
| 461 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.051 \times 10^{-9}$ | $3.470 \times 10^{-3}$ | $3.302 \times 10^{6}$ | `false` | no | 132 | 224 | 1.1276 |
| 462 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $4.252 \times 10^{-12}$ | $2.180 \times 10^{-3}$ | $5.127 \times 10^{8}$ | `false` | no | 86 | 159 | 0.958032 |
| 542 | avazaku | Kaggle competition notebook, 2026-12-01 | $4.613 \times 10^{-12}$ | $3.184 \times 10^{-3}$ | $6.902 \times 10^{8}$ | `false` | no | 168 | 215 | 1.01074 |
| 605 | Canonical integer square grid | Integer square grid (row-major-y-up), no date | 0 | $3.400 \times 10^{-4}$ | — | `false` | no | 349 | 368 | 1.41397 |
| 644 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.244 \times 10^{-9}$ | $6.058 \times 10^{-3}$ | $4.872 \times 10^{6}$ | `false` | no | 33 | 248 | 0.939926 |
| 761 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $5.938 \times 10^{-10}$ | $1.324 \times 10^{-3}$ | $2.230 \times 10^{6}$ | `false` | no | 145 | 291 | 1.12287 |
| 868 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $7.717 \times 10^{-12}$ | $3.631 \times 10^{-4}$ | $4.706 \times 10^{7}$ | `false` | yes | 34 | 262 | 0.494936 |
| 903 | malyshevdanil | Kaggle competition notebook, 2026-11-24 | $6.062 \times 10^{-12}$ | $1.467 \times 10^{-3}$ | $2.420 \times 10^{8}$ | `false` | no | 338 | 615 | 0.642213 |
| 989 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.362 \times 10^{-11}$ | $6.194 \times 10^{-3}$ | $9.737 \times 10^{7}$ | `false` | no | 292 | 450 | 1.15765 |
| 999 | malyshevdanil | Kaggle competition notebook, 2026-11-24 | $6.453 \times 10^{-12}$ | $2.354 \times 10^{-3}$ | $3.648 \times 10^{8}$ | `false` | no | 367 | 429 | 1.3212 |

- **Option D:** `within_margin` is `false` at all fourteen counts.
  The least ratio of gain to standing margin is $2.1 \times 10^{6}$, at 411. At 605 the
  standing packing is the $25 \times 25$ grid with 20 cells empty, whose squares touch
  (2,273 touching pairs), so its margin is 0 and the new side is below its floor.
- **At 342 and 868 the new packing pairs with the standing one** square for square under
  a symmetry of the box, with 17 and 34 squares moved beyond 0.1 and none beyond 0.5. At
  644 nearest centres do not pair the squares one to one, but only 33 squares move
  beyond 0.1. By this measure these three keep most of the standing arrangement.
  The issue says as much of 342, 644 and 868. It credits the near packings to prvsiyan,
  jazivxt and JoeGun; the manifest’s holders are prvsiyan, Sergio Fernández Rubio and
  malyshevdanil (F10).
- **At the other eleven counts nothing pairs** and between 86 and 367 squares move
  beyond 0.1.

### The Earlier Certificates at 461, 605 and 999

Three earlier certificates at these counts are named in the issue and can be read or are
on record. Two were held to the SHA-256 their own reviews pinned and measured the same
way (`out/contraction-issue1369-n0461.json`, `out/contraction-issue1278-n0999.json`, and
the second pair of each identity receipt).

| $n$ | Earlier certificate | Its exact side | Exact gain over it | Its contraction margin | Gain over margin | `within_margin` | Pairs with it under a symmetry | Moved beyond 0.1 | Moved beyond 0.01 | Largest move |
| ---: | --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 461 | #1369, 22 December | `21.930562608128060020362682` | `0.002030649369485884294666`… | $2.095 \times 10^{-11}$ | $9.694 \times 10^{7}$ | `false` | no | 168 | 263 | 1.16742 |
| 999 | #1278, latest | `31.993784086524129770752438`… | `0.001095163030091092013810`… | $3.199 \times 10^{-56}$ | $3.423 \times 10^{52}$ | `false` | no | 581 | 647 | 1.19547 |

- **461 against #1369.** The new side is below the certificate of 22 December (the
  account `cubres`, stated as starting from jazivxt’s notebook) by
  $2.03 \times 10^{-3}$, which is $9.7 \times 10^{7}$ times that certificate’s
  contraction margin. No symmetry pairs the two packings and 168 squares move beyond 0.1.
- **999 against #1278.** The new side is below the author’s own latest 999 certificate
  in #1278, from the folder `pinwheels_dec16`, by $1.10 \times 10^{-3}$. No symmetry
  pairs the two and 581 of 999 squares move beyond 0.1: the new 999 is not that packing.
- **605 against #1362.** The side today’s review of #1358 and #1362 recorded for the
  public 605 that #1362 points to is `24.999837519729405784601646`. The new side is
  below it by `0.000177534017215790023181…`. That packing is in an attachment of #1362
  that answered HTTP 403 from this session, so option D and identity against it are
  **not measured**. The issue says the new 605 lies close to it, and also that it
  carries the author’s 556-square pinwheel over to 605; the second statement is measured
  below.
- **Not compared.** #1279 lists 417, 461, 462, 542, 644, 761, 868 and 903 among its 183
  counts. Its sides are in a file this repository never held.

### Neighbouring Counts

Against the manifest’s standing sides, no count below one of the fourteen has a standing
side above the new side at that count, and no count above has one below it
(`out/neighbours.json`). The new sides at 461 and 462 are in order.
Adopting these bounds would by itself move no neighbouring count.

## Lineage Across Counts

The issue’s “Starts from” column names, for thirteen counts, a packing of another count:
chains of squares from wall to wall were added or removed and everything was optimized
again.
The maintained identity tool compares two packings of one count, so the lane froze
one measurement for this before reading the source and ran it with
[`r1395_parent.py`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/programs/r1395_parent.py)
(`out/parent-*.json`). It is binary64 and decides nothing.

**The measurement.** $A$ is the packing of fewer squares ($m$ squares, side $a$) and $B$
the one of more ($n$ squares, side $b$), with
$k = \max(1, \operatorname{round}(b - a))$. Under each symmetry of $B$’s box, each
square of $A$ may be shifted by $j (b - a)/k$ along each axis, $j$ from 0 to $k$, which
is what $k$ wall-to-wall chains in each direction do to the blocks between them.
An optimal assignment pairs every square of $A$ with a distinct square of $B$. The table
gives how many of the $m$ pairs lie within 0.1, and how many of $A$’s tilted squares
(more than one degree from the axes) are paired within 0.1 with a square whose
orientation agrees within five degrees.
The second count is the telling one: an upright square matches any upright block.

**Two calibrations.** “Grid” is the same measurement with $A$ replaced by the first $m$
cells of the integer grid, which no tilted square can match.
“Other count” is the measurement against the standing witness of the nearest other count
that the column names.

### Starts This Repository Pins, or the Source Holds

| New packing | Start, as the issue names it | What was measured | $m$ | $n$ | $b - a$ | Pairs within 0.1 | Tilted, within 0.1 and 5 degrees | Grid: pairs within 0.1 |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 605 | “my 556 in #1278” | `pinwheels_dec16/witnesses/n0556.yaml`, at the SHA-256 the #1278 review pinned | 556 | 605 | 1.0077 | 556 of 556 | 211 of 212 | 389 |
| 371 | “my 411 in this table” | this issue’s 411 | 371 | 411 | 1.0003 | 369 of 371 | 100 of 102 | 219 |
| 342 | “342, prvsiyan” | the standing 342, the record copy `credits.csv` names | 342 | 342 | 0.0003 | 326 of 342 | 103 of 109 | — |

- **605 from 556.** Every square of the #1278 pinwheel has a counterpart in the new 605
  within 0.1, 544 of them within one degree, under a half turn.
  The standing 556 on `main`, which is malyshevdanil’s, gives 285 of 556 and 3 of 156
  tilted. So the new 605 contains the author’s 556 as he says.
- **371 from 411.** 369 of the 371 squares are found in the new 411, consistent with
  “two chains of squares removed”.
- **342.** Same count: 326 of 342 squares lie within 0.1 of their counterparts and 322
  within 0.05.

### Standing Witnesses at the Counts the Column Names

The source names goodpjw2008’s Union Register (versions 189 and 265) or lightningv08’s
notebook for most starts; this repository holds neither.
What it holds at each named count is the partition’s standing witness, which
`credits.csv` and the NOTICE name as the source at 454 and 808 (and 342). Elsewhere the
standing file is another author’s packing of that count, and whether it is the
arrangement the author started from is what the measurement shows, not something the
record states.

| New packing | Named start | Author the issue names | Holder in the manifest | $k$ | Pairs within 0.1 | Tilted, within 0.1 and 5 degrees | Grid: pairs within 0.1 | Other count: pairs; tilted |
| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: | --- |
| 411 | 454 | Sergio Fernández Rubio (GeiserX) | the same | 1 | 404 of 411 | 98 of 114 | 252 | 419: 286 of 411; 22 of 114 |
| 411 | 453 | lightningv08 | areebbb | 1 | 352 of 411 | 64 of 114 | 241 |  |
| 411 | 542 | samanyu1808 | avazaku | 3 | 398 of 411 | 107 of 114 | 309 |  |
| 417 | 377 | windnict | Sergio Fernández Rubio (GeiserX) | 1 | 307 of 377 | 60 of 126 | 209 | 419: 267 of 417; 32 of 178 |
| 461 | 419 | jazivxt | Sergio Fernández Rubio (GeiserX) | 1 | 342 of 419 | 78 of 144 | 265 | 453: 285 of 453; 9 of 143 |
| 462 | 419 | jazivxt | Sergio Fernández Rubio (GeiserX) | 1 | 352 of 419 | 75 of 144 | 269 | 453: 293 of 453; 5 of 143 |
| 542 | 495 | JoeGun (jonathan1506) | areebbb | 1 | 333 of 495 | 0 of 136 | 303 | 454: 416 of 454; 90 of 123 |
| 644 | 697 | Sargis Khachatryan (avazaku) | Sergio Fernández Rubio (GeiserX) | 1 | 617 of 644 | 192 of 218 | 400 | 706: 432 of 644; 3 of 218 |
| 761 | 706 | jazivxt | Sergio Fernández Rubio (GeiserX) | 1 | 669 of 706 | 185 of 227 | 528 | 697: 470 of 697; 3 of 206 |
| 868 | 810 | goodpjw2008 (Ross Wade’s hopper) | malyshevdanil | 1 | 783 of 810 | 311 of 325 | 453 | 808: 719 of 808; 208 of 283 |
| 903 | 627 | samanyu1808 | avazaku | 5 | 624 of 627 | 279 of 283 | 326 | 697: 412 of 697; 5 of 206 |
| 989 | 808 | areebbb | the same | 3 | 789 of 808 | 273 of 283 | 606 | 810: 676 of 810; 173 of 325 |
| 989 | 866 | goodpjw2008 (Ross Wade’s hopper) | malyshevdanil | 2 | 684 of 866 | 118 of 303 | 606 |  |
| 989 | 755 | lightningv08 | avazaku | 4 | 743 of 755 | 242 of 268 | 664 |  |
| 999 | 877 | goodpjw2008 (Ross Wade’s hopper) | integer grid | 2 | 707 of 877 | 0 of 0 | 707 | 866: 631 of 866; 35 of 303 |

In the rows for 411 and 644 the new packing is the smaller one, so the counts are of its
own squares found in the standing packing; in the others they are of the standing
packing’s squares found in the new one.

- **The standing packing at the named count is mostly present** at 644 (697), 761 (706),
  868 (810), 903 (627), 989 (808 and 755) and 411 (454 and 542): between 81% and 99% of
  the tilted squares are found with their orientation.
  At six of these eight the manifest’s holder is not the author the issue names; the two
  packings of that count are then one arrangement published by two people, or one
  refines the other. This repository cannot tell which.
  For lightningv08’s 453 and 755, `credits.csv` itself says that identical coordinates
  were also published by other accounts, among them areebbb and avazaku, the manifest’s
  holders at those two counts.
- **Between 39% and 56% of the tilted squares are found** at 417 (377), 461 and 462
  (419), 411 (453) and 989 (866).
- **Nothing tilted is present** at 542: the standing 495 is not the arrangement the new
  542 was built from. The standing 454 fits it better (90 of 123).
- **999 is not measured.** The standing 877 is the integer grid; the public 877 the
  issue names is in #1362’s attachment.
- **The “other count” calibration is low where the packings are unrelated** (0 to 35
  tilted squares at ten counts, 371 and 605 among them) and high at 542, 868 and 989,
  where the other count’s standing packing belongs to the same family.
  So the measurement tells a related packing from an unrelated one; it does not tell two
  related starts apart, and at 411 and 989 it cannot apportion the “parts” the issue
  names.

## The Issue’s Other Columns

- **“SquareMath value”.** At all fourteen counts it is the standing side rounded up at
  14 places (25 exactly at 605).
- **“Below SquareMath by”.** At all fourteen it is the exact gain rounded to the nearest
  at 8 places.
- **“Below the best public coordinates by”.** Checkable at three counts and consistent
  at each: at 411 it equals the gain over the standing side, at 605 the gain over
  #1362’s side and at 999 the gain over #1278’s latest side, each rounded at 8 places.
  At 461 the gain over #1369’s certificate is `0.002030649369…`, which rounds to
  `0.00203065`; the stated `0.00203064` is that gain cut at 8 places.
  The other columns round to the nearest, so either this figure was truncated or the
  packing compared is more than $4.3 \times 10^{-9}$ shorter than that certificate and
  is not held here. At the other ten counts the column implies a public packing below the
  standing side by between $8.2 \times 10^{-7}$ (868) and $5.9 \times 10^{-3}$ (644),
  which this repository does not hold.
  Seven of those are counts of the pointer #1279.
- **“Above the best Kaggle score by”.** Checkable at 605 only, where the manifest
  carries the claim-only score `24.99912593654495` (Cats and boxes, 29 October): the
  certified side is above it by `0.000534049167…`, the stated `0.00053405`. At the other
  thirteen counts the manifest carries no score and no leaderboard was fetched.
  As stated, the scores are below the certified sides by between $4.1 \times 10^{-5}$
  (644) and $6.8 \times 10^{-3}$ (371).
- **417.** The README says Cats and boxes had `20.893937587987` on Kaggle earlier.
  As stated that is $2.5 \times 10^{-9}$ below the certified side.
  Not checked.

## Overlaps With Other Reports

Facts as read; the report-order rule is the owner’s to apply.

- **999** is in [#1278](https://github.com/jlevy/squares/issues/1278) (16 December, the
  same author), whose latest side `31.993784086525` at 12 places is above the new one.
- **605** is in the pointer [#1362](https://github.com/jlevy/squares/issues/1362) (21
  December, the same author), at `24.999837519730`, above the new one.
- **461** is in [#1369](https://github.com/jlevy/squares/issues/1369) (22 December,
  `cubres`), at `21.930562608129`, above the new one, and in #1279.
- **417, 462, 542, 644, 761, 868 and 903** are among the 183 counts of the pointer
  [#1279](https://github.com/jlevy/squares/issues/1279) (16 December, the same author),
  whose sides are not on record.
- **342, 371, 411 and 989** are in no other entry of `result-requests.yaml`.
- **A smaller side without coordinates is on the site at 605**: the manifest’s
  claim-only Kaggle score, below the new certified side.
  The issue says Kaggle teams hold shorter sides at all fourteen counts, with no public
  coordinates, and claims neither priority nor optimality.
- **Nothing on `main` already improves any of the fourteen counts**: each standing side
  is the partition’s.

## Stated Credit, Parents and Licences

Facts as read in the issue, the folder’s `README.md`, `credits.csv` and
`notices/NOTICE.txt`. None was checked against a source packing beyond the measurements
above, and none is a decision about credit.

- **What the author asks.** “The folder gives the full credit line of every source.
  Please keep these credits.”
  The README adds that the names in its table are the authors listed first for each
  starting packing, that most were improved by several people, and that “a shorter side
  here does not change who made the starting packings”.
- **The credit lines.** `credits.csv` gives, per start, the chain of contributors the
  Union Register records (for example at 377: JoeGun, windnict, cosmorin, jazivxt) or
  the line of this project’s record copy (342, 454, 808). For lightningv08’s 453 and 755
  it adds that identical coordinates were also published by eleven other accounts.
- **Sources found afterwards.** For 411 and 989 the search log is incomplete; their
  parts were identified later by matching squares and their order in the files.
- **605.** The issue calls it a pinwheel, “a design that others published first”, names
  the 109-square packings of Guilherme Dias da Fonseca and Samanyu-dev (November 2026)
  and Evan Daniel’s pinwheels, and says “My own part was the idea to carry the design
  over from 556 to 605.” It also says the result lies close to the public 605 credited
  to goodpjw2008, which is the packing of #1362.
- **Licences.** The repository is MIT. The NOTICE lists CC BY 4.0, Apache 2.0 and MIT
  sources, and Sergio Fernández Rubio’s notice sets conditions on derivatives of his
  packings; 411 and 371 are stated to use his 454.
- **The AI statement.** The issue: “GPT-6.3 Astra did the work.
  Claude Opus 5.6 checked the certificates and prepared the folder.”
  The README adds “under the direction of Joost de Winter”.
  The commit carries `Co-Authored-By: Claude Opus 5.6`.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, `sqpack.verify`’s
  separating-axis test over all pairs, and `sqpack.witness`’s reading of centre and
  basis.
- **Route 2** trusts CPython’s `int` and `Fraction` and its own 670 lines, held by 13
  self-tests and here by 70 control documents.
  It shares no code with Route 1 or with the source, and on the integer certificate no
  input file.
- **What the two share:** the Python interpreter, this reviewer and, in Route 2’s second
  run, the bytes of the `Witness/v2` file and PyYAML.
- **The measurements** read byte-identical copies of the witnesses; the receipts carry
  their SHA-256. `devtools.contraction_margin` also holds each certificate to its own
  exact wall and pair checks, a third exact reading of the fourteen new files, the
  fourteen standing files and the two earlier certificates.
- **The lineage program** is new, binary64 and unreviewed.
  It has no test suite: what checks it is its two calibrations and the two starts the
  author states of his own packings, which it finds whole.
  Nothing in the verdict rests on it.
- **Confirmation wording:** each bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producer’s programs, which were not run.
  The producer’s own logs of this repository’s verifier state the same exact figures as
  Route 1 (F18).

## Findings

Nineteen notes, as frozen before this document was written.
None is blocking.

- **F1 (note, number system):** rational throughout, in the integer format of the #1278,
  #1318 and #1369 certificates, with $D$ a power of ten from $10^{55}$ to $10^{80}$.
- **F2 (note, encodings and digests):** the integer certificate and the `Witness/v2`
  file hold the same packing at all fourteen counts, and the folder’s `SHA256SUMS`
  matches 66 of 66 files.
- **F3 (note, the witness files):** all fourteen load as submitted and name
  `witness.schema.yaml`. Each carries `claim` with `coordinate_provenance: verified` and
  `method: exact-algebraic`, no `source` block, and a `certificate` block whose `replay`
  is a command of the source.
  `verified` is the schema’s word for coordinates this repository can re-derive; whether
  an imported copy keeps it is the import’s to set.
- **F4 (note, the issue’s figures):** each stated side is the exact 12-place ceiling,
  each “SquareMath value” is the 14-place ceiling of the standing side, each “Below
  SquareMath by” is the exact gain rounded at 8 places, and the README’s pair count is
  exact.
- **F5 (note, no padding):** no two squares touch; the least pair gaps are
  $4.0 \times 10^{-55}$ to $3.0 \times 10^{-80}$, about three to four units of $1/D$,
  and each certificate’s own contraction margin is $8.5 \times 10^{-54}$ to
  $6.3 \times 10^{-79}$.
- **F6 (note, the standing witnesses):** the fourteen partition files match the
  receipt’s digests and pass both routes.
  No register entry is an upper bound scoped to any of the fourteen counts; `T-189`’s
  beyond-horizon sides at 342, 461 and 542 are above the partition’s.
- **F7 (note, option D against the standing witness):** `within_margin` is `false` at
  all fourteen counts; the least ratio of gain to standing margin is
  $2.1 \times 10^{6}$, at 411, and the grid at 605 has margin 0.
- **F8 (note, the earlier certificates):** the new side is `0.002030649369…` below
  #1369’s at 461 and `0.001095163030…` below #1278’s latest at 999, with `within_margin`
  `false` at both and no symmetry pairing either with the new packing.
  At 605 it is `0.000177534017…` below the side on record for #1362; that packing could
  not be fetched (HTTP 403), so option D and identity against it are not measured.
- **F9 (note, the 461 public figure):** the stated `0.00203064` is the exact gain over
  #1369’s certificate cut at 8 places; rounded as the other columns are it would be
  `0.00203065`. Either the figure was truncated or the public coordinates the author
  compared are a packing more than $4.3 \times 10^{-9}$ shorter than that certificate,
  which is not held here.
- **F10 (note, identity against the standing packing):** 342 and 868 pair with the
  standing arrangement under a symmetry, with 17 and 34 squares moved beyond 0.1; 644
  does not pair one to one but moves only 33 squares beyond 0.1. The other eleven do not
  pair. The issue names 342, 605, 644 and 868 as close to public packings of the same
  count, credited to prvsiyan, goodpjw2008, jazivxt and JoeGun; the manifest’s holders
  at 342, 644 and 868 are prvsiyan, Sergio Fernández Rubio and malyshevdanil.
- **F11 (note, lineage across counts):** all 556 squares of the #1278 pinwheel are found
  in the new 605 and 369 of 371 squares of the new 371 in the new 411. Against the
  standing witness at each named count, most of it is present at 644, 761, 868, 903, 989
  (808 and 755) and 411 (454 and 542), 39% to 56% of the tilted squares at 417, 461,
  462, 411 (453) and 989 (866), and nothing tilted at 542 (495). The measurement cannot
  tell two related starts apart, and its second calibration met related packings at
  three counts.
- **F12 (note, the 342 statement):** the README’s “nine squares moved by more than 0.05”
  is not the count against the record copy that `credits.csv` names as the start: in the
  lineage measurement 20 squares lie more than 0.05 from their counterparts and 16 more
  than 0.1, and the maintained identity tool, which allows no shift, counts 17 beyond
  0.1. The README’s count may describe the move made before the positions were optimized
  again. The issue’s public figure at 342 also implies a public packing
  $1.28 \times 10^{-6}$ below the record copy.
- **F13 (note, the Kaggle scores):** the issue says leaderboard teams hold shorter sides
  at all fourteen counts without public coordinates.
  The manifest carries one of them, at 605, and the stated difference there is exact.
  The rest was not fetched.
- **F14 (note, overlaps):** 999 is in #1278, 605 in #1362, 461 in #1369 and #1279, and
  417, 462, 542, 644, 761, 868 and 903 in #1279; 342, 371, 411 and 989 are in no other
  entry. Where a side is on record it is larger.
- **F15 (note, credit as stated):** every packing but 605 and 371 starts from other
  people’s public packings, and the author asks that the credit lines of `credits.csv`
  be kept. For 411 and 989 the sources were identified after the search.
- **F16 (note, licences and notices):** MIT for the repository; CC BY 4.0, Apache 2.0
  and MIT sources as the NOTICE lists them; the folder ships Sergio Fernández Rubio’s
  own notice, and 411, and through it 371, are stated to use his 454.
- **F17 (note, AI statements):** as written.
  The issue and README: GPT-6.3 Astra did the search, the packings and the certificates,
  and Claude Opus 5.6 checked them and prepared the folder.
  The commit: `Co-Authored-By: Claude Opus 5.6`. This review ran on Claude.
- **F18 (note, the source’s logs):** the fourteen logs of `packing-witness verify` that
  the folder ships state the same side, pair count, least wall clearance, least pair gap
  and witness id as Route 1 here.
  They name commit `2d55be2d` of this repository, an ancestor of the `main` this review
  ran on, and Python 3.14.6 where this repository pins 3.14.7. No program of the source
  was opened or run.
- **F19 (note, controls and neighbours):** 70 of 70 control documents behaved as planned
  on both routes: fourteen unchanged rewritings accepted and 56 perturbed ones refused,
  among them the witness scaled down by $10^{-9}$ and two planted overlaps at every
  count. Adopting the bounds moves no neighbouring count.

## Open Questions for the Owner

This review decides none of these.
The intake row on `main` already holds most of them for the owner on bead `think-8c88`,
and they follow the open questions of
[this morning’s review](review-2026-12-23-upper-bounds-1359-to-1372.md#open-questions-for-the-owner)
as they apply here.

1. **Credit of the starting packings’ authors.** Whom the record credits at each count:
   the author asks that the credit lines of `credits.csv` be kept.
   At six counts the standing packing of the named start count is mostly present in the
   new one while the manifest’s holder is not the author the issue names (F11), so the
   named author and the recorded holder may both have a claim.
2. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above: 342, 644 and 868 keep most of the standing arrangement of
   their own count; 605 contains the author’s 556 of #1278 and, by the issue’s word,
   lies close to the public 605 of #1362, which was not measured.
3. **605 and the pinwheel.** Whether 605 is recorded as the author’s extension of his
   #1278 pinwheel, as a refinement of the public packing #1362 points to, or both, and
   how the earlier pinwheels the issue names are credited.
4. **Report order against the Kaggle scores.** The issue says shorter sides exist at all
   fourteen counts without public coordinates, and at 417 an earlier Kaggle side
   $2.5 \times 10^{-9}$ below the new one.
   How the rule of 14 October applies to scores reported without coordinates, at 605
   where the manifest carries one and at the thirteen counts where it does not.
5. **Report order against earlier issues.** How the rule applies at 999 against #1278,
   at 605 against #1362, at 461 against #1369 and #1279, and at seven more counts
   against the pointer #1279, whose sides are not on record.
6. **Registration and its path.** Whether and how the fourteen bounds enter the
   `n = 325..1024` partition, and in what order with the pending bounds of #1278, #1362
   and #1369 at 999, 605 and 461.
7. **Licence acceptability.** Whether packings adapted from sources under CC BY 4.0 and
   Apache 2.0 may enter the corpus from an MIT repository, under what notice, and
   whether Sergio Fernández Rubio’s notice must travel with 411 and 371.
8. **The `claim` value.** Whether an imported witness keeps
   `coordinate_provenance: verified` and the `certificate` block as the author wrote
   them (F3).
9. **The AI statement.** Which statement the record carries (F17).
10. **A tool for lineage across counts.** Whether the measurement this lane wrote
    becomes a maintained tool under OR-1, since reports that start from a packing of
    another count are now common.

## What Was Not Checked

- No program of the source was opened or run: `verify.py` and `verify_vertices.py` are
  as the author states them.
- No Kaggle data was fetched: no notebook, dataset, register version or leaderboard.
  The starting packings other than those this repository holds, the credit lines, the
  public sides and the leaderboard scores are as stated.
- The attachment of #1362 could not be fetched, so the public 605 and 877 were not
  compared; the file #1279 names was never held.
- The figures (`.png`) were not compared with the certificates.
- No statement about optimality or priority was reviewed; the issue makes none.
- A commit to the source after the pinned one is not covered, nor is a comment on the
  issue after it was read.
- The comparison is with `main` at `84f21d8a2d` and the partition pinned there.
- Neighbour monotonicity was read from the manifest’s sides and the issue’s 12-place
  figures.
- The lower bounds of the fourteen cases were not compared with the new sides.

## What I Ran

Everything of this lane ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`), one
process at a time. The lane used about 95 CPU-minutes, against its cap of two CPU-hours;
the longest single computation took 930 CPU-seconds.

| Program or step | Output | CPU time |
| --- | --- | ---: |
| `r1318_exact.py --selftest` | `13/13`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1395_derive.py`, twice | the claim-carrying copies of #1278’s 556 and 999 witnesses, with the digests the #1278 review pinned (`out/derived-nNNNN-issue1278.json`) | under 1 s |
| `rub_run.py`, fourteen counts in fourteen processes (Route 1, Route 2 on both encodings, the standing witness on both routes, five controls) | valid on both routes with exact agreement at fourteen counts, 70 of 70 controls as expected, `ALL_OK True` fourteen times | 67 min |
| `rub_run.py --skip-controls`, a first pass at eight counts, repeated above with controls | the same verdicts; its receipts were replaced by those of the run above | 11 min |
| `rub_bookkeeping.py` | custody and neighbours (`out/custody.json`, `out/neighbours.json`) | under 1 s |
| `devtools.contraction_margin --no-routes`, thirty runs, and `devtools.measure_identity`, fourteen runs | `within_margin: false` sixteen times; fourteen own margins (`out/contraction-*.json`, `out/identity-nNNNN.json`) | 13 min |
| `r1395_parent.py`, 50 runs | `out/parent-*.json` | 4 min |
| `r1395_tables.py` | `out/summary.json` and this document’s tables | under 1 s |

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
