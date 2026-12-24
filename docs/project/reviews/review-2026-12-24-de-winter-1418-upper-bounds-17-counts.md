# Upper Bounds at Seventeen Counts Between 342 and 975 in Issue #1418: Stage 4 Verification

**Date:** 2026-12-24 UTC. **Subject:** issue
[#1418](https://github.com/jlevy/squares/issues/1418) (“Smaller certified upper bounds
for 17 counts between 342 and 975”), filed by Joost de Winter (`@JoostdeWinter`) at
2026-12-24T09:22:16Z, with no comment when read at 09:59Z. The issue reports seventeen
packings of unit squares, at 342, 370, 405, 409, 461, 553, 582, 635, 640, 643, 736, 759,
794, 918, 919, 970 and 975, each below this repository’s standing verified side.
It names the packings each one starts from, most of them other people’s public packings,
and asks that those credits be kept.

**Source:**
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/91e42d4063328cdf33bc66b3e1a76f2c9587a198/seventeen_packings_dec24)
at commit `91e42d4063328cdf33bc66b3e1a76f2c9587a198` (2026-12-24T09:19:14Z, three
minutes before the issue), the head of `main` when read.
The issue links the branch folder, not a commit; the pin is this lane’s. The seventeen
certificates are in `seventeen_packings_dec24/`.

All 78 files of the folder, the root `LICENSE` and six comparison files of the same
commit (8,644,553 bytes in 85 files) are pinned by byte length and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/out/custody.json),
and the folder’s `SHA256SUMS` matches all 77 files it lists.
The digests of each witness and each integer certificate are under
[Pins](#pins-of-the-witnesses).

**Reviewed at:** `main` at `6a8f656e9f`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`). When the review ran
the issue had no intake row on `main`; a records lane was entering it in parallel.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 verification lane `lane-r1418` (bead `think-1zns`). The issue says GPT-6.3
Astra did the work at twelve counts, Claude Opus 5.6 at four, both at 461, and that
Claude Opus 5.6 also checked the certificates and prepared the folder; the source’s
commit carries a `Co-Authored-By: Claude Opus 5.6` trailer.
So this reviewer shares a system family with the producer of four packings and with the
checker of all seventeen (finding F20). The lane froze its plan and controls
(`57911d4784`) before fetching any object of the source, then its subjects and two small
programs (`991741a386`) before opening any program of the source, and it opened none.
Receipts and findings were frozen (`76b35d955f`) before this document was written.
Programs, digests and receipts are in
[`packing/resources/web/de-winter-1418-review-2026-12-24/`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/README.md).
The method, the tools and the shape of this report are those of yesterday’s review of
[#1395](review-2026-12-23-de-winter-1395-upper-bounds-14-counts.md), the same author’s
previous batch. This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all seventeen packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every count: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals on the `Witness/v2` file,
and the clean-room `Fraction` verifier of the #1318 packet on the integer certificate
and again on the `Witness/v2` file.
They agree exactly on the count, the side, the least wall clearance and the least pair
gap at every count, and each 12-place figure of the issue is the exact ceiling of the
certified side. No rung is proposed here and nothing is registered.

| $n$ | Upper bound | Exact certified side $S_n$ | Issue’s side is its 12-place ceiling | Route 1 | Route 2 | Standing verified side on `main` | Exact gain | Option D: `within_margin` |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 342 | **verified** | `18.962243983264190989374878`… | yes | pass | pass | `18.9643008650643342` | `0.002056881800143210625121`… | `false` |
| 370 | **verified** | `19.75284457601982595016` | yes | pass | pass | `19.7532048604456893` | `0.00036028442586334984` | `false` |
| 405 | **verified** | `20.63130659044662886762` | yes | pass | pass | `20.6339460689321288` | `0.00263947848549993238` | `false` |
| 409 | **verified** | `20.73805720672051329977` | yes | pass | pass | `20.7394555130526738` | `0.00139830633216050023` | `false` |
| 461 | **verified** | `21.92712078830573340757` | yes | pass | pass | `21.9320019595867676` | `0.00488117128103419243` | `false` |
| 553 | **verified** | `23.95794994564822472557` | yes | pass | pass | `23.9614752972269907` | `0.00352535157876597443` | `false` |
| 582 | **verified** | `24.626691599795652447030521`… | yes | pass | pass | `24.6290191027367607` | `0.002327502941108252969478`… | `false` |
| 635 | **verified** | `25.69979960629964666636` | yes | pass | pass | `25.7011092849437687` | `0.00130967864412203364` | `false` |
| 640 | **verified** | `25.78079071678527688764` | yes | pass | pass | `25.7840971091685752` | `0.00330639238329831236` | `false` |
| 643 | **verified** | `25.82627026661096394353` | yes | pass | pass | `25.8294624396635738` | `0.00319217305260985647` | `false` |
| 736 | **verified** | `27.62669159970161518176` | yes | pass | pass | `27.6316188424486062` | `0.00492724274699101824` | `false` |
| 759 | **verified** | `27.9658094287931528254` | yes | pass | pass | `27.9699609242481481` | `0.0041514954549952746` | `false` |
| 794 | **verified** | `28.671404250906548350427915`… | yes | pass | pass | `28.6811071411859736` | `0.009702890279425249572084`… | `false` |
| 918 | **verified** | `30.77114433862624093312` | yes | pass | pass | `30.7717669937902255` | `0.00062265516398456688` | `false` |
| 919 | **verified** | `30.78231277352656710846` | yes | pass | pass | `30.7874170234435351` | `0.00510424991696799154` | `false` |
| 970 | **verified** | `31.63392439160754330559` | yes | pass | pass | `31.6348277803764863` | `0.00090338876894299441` | `false` |
| 975 | **verified** | `31.701723298753732860632302`… | yes | pass | pass | `31.7048631874110382` | `0.003139888657305339367697`… | `false` |

Each certified side is an exact terminating decimal, of 19 or 20 places at thirteen
counts and of 92 at 342, 582, 794 and 975, shown here cut at 24; the exact rationals are
in
[`out/summary.json`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/out/summary.json).
“Verified” means both routes accept the file, they agree exactly, the two encodings hold
the same $n$ squares, the stated side is the 12-place ceiling of the certified one, the
side is below the standing one, and all five controls behaved as planned.
“Option D” is the owner’s rule `think-b0w5`: `false` means the new side is below the
standing packing shrunk to first contact, so the count is not a restatement of the
standing certificate.

Things for the author to know:

- **Your witness files load here as submitted (F3).** All seventeen pass this
  repository’s loader and schema unchanged.
- **Your two encodings hold the same packing** at every count, square for square and in
  the same corner order (F2).
- **Your certificates are of two kinds (F5).**
  - The four with denominator $10^{92}$ (342, 582, 794, 975) are not padded: corners lie
    exactly on all four walls and the closest pair of squares is about three units of
    the denominator apart.
  - The thirteen with denominator $10^{20}$ carry a small margin.
    The closest pair is $1.2 \times 10^{-16}$ to $6.1 \times 10^{-15}$ apart, the layout
    stands off the two low walls, and shrinking each packing to first contact would take
    $4.5 \times 10^{-15}$ to $2.0 \times 10^{-13}$ off its side.
    The bound proved is the side you state.
- **Your table’s first three columns check out (F4).** Each “SquareMath value” is the
  standing side to within $6.4 \times 10^{-15}$, each “Below SquareMath by” is the exact
  gain rounded at 8 places, and 3,992,205 is the number of pairs Route 1 tested.
- **Every earlier side this repository can read at these counts is above yours (F8).**
  That includes your own of #1395 (342, 461), #1369’s (461) and #1362’s (970, 975).
- **Your “best public coordinates” figure is reproduced at eight counts (F9):** against
  the standing side at 370, 409, 553, 635, 640 and 918, and against your own #1395
  certificates at 342 and 461. At the other nine it rests on packings this repository
  does not hold.
- **Where this repository holds a start you name, the measurement finds it (F12).** For
  example 219 of the 247 tilted squares of your 794 are found in the record copy of
  avazaku’s 973, and 263 of 266 of the standing 705 in your 759.
- **Two things could not be checked against a file.** The attachment of #1362 could not
  be fetched, so your 794 was not compared with that issue’s public 738, whose side it
  matches to $4 \times 10^{-13}$ after adding one (F14), and option D against #1362’s
  970 and 975 was not measured.
- **The logs you ship of this repository’s verifier agree with Route 1 here** on the
  side, the pair count, the least wall clearance and the least pair gap (F21).
- **Your programs were neither read nor run.** `verify.py` and `verify_vertices.py` are
  not checked.
- **No Kaggle data was fetched.** The leaderboard scores, the team names, the versions
  of the Union Register and every public side this repository does not hold are as you
  state them.

Twenty-two findings, all notes; none blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by both routes, which share
no code. *Measured* means computed by a maintained repository tool or by a lane’s
program, which decide padding or resemblance and nothing about validity.
*Stated, not checked* means read in the issue or the source and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| Each file is a packing of $n$ unit squares in a square of side $S_n$, at seventeen counts | verified here | true on both routes at all seventeen, with 0 disagreements between the two pair predicates of Route 2 |
| Each “New side (rounded up)” | verified here | true: each is the exact 12-place ceiling of $S_n$ |
| Each side is below the “SquareMath value”, by the difference stated | verified here | true against the standing witness of each count; the stated values are within $6.4 \times 10^{-15}$ of the standing sides and the differences are the exact gains rounded at 8 places |
| “Below the best public coordinates by”, at 342, 370, 409, 461, 553, 635, 640 and 918 | verified here as to the number | the stated difference is the exact gain over the standing side (six counts) or over the author’s own #1395 certificate (342, 461), rounded at 8 places |
| “Below the best public coordinates by”, at the other nine counts | stated, not checked | `main` holds no public side that gives the stated difference (F9) |
| “The sides are also below those in … #1362 (970 and 975), #1369 (461) and #1395 (342 and 461)” | verified here | true, by the exact gains under [Other Reports at the Same Count](#other-reports-at-the-same-count) |
| “… #1279 (759, 794 and 919)” | stated, not checked | the three counts are in #1279’s list; its sides are in a file this repository never held |
| “Above the best Kaggle score by”; “equal” at 409 and 461; the leaderboard and its teams | stated, not checked | no leaderboard was fetched and the manifest carries no score at any of the seventeen counts |
| The folder holds an integer certificate and a `Witness/v2` file per count, two checkers and a log of this repository’s verifier per count | verified here as to the files | 17 of each, pinned; the seventeen logs agree with Route 1 (F21); the checkers were not opened |
| None is the standing packing with its padding removed | measured | `within_margin: false` at all seventeen counts |
| None is an earlier pending certificate with its padding removed | measured where the file could be read | `false` against #1395’s 342 and 461 and #1369’s 461; not measured against #1362’s 970 and 975 |
| “Starts from”: the author’s own packings of #1395 | measured | his 461 pairs with the new 461 square for square; 132 of 150 tilted squares of his 542 are in the new 640 and 73 of 150 in the new 918; 50 of 104 tilted squares of the new 342 are in his 342 (F11, F12) |
| “Starts from”: this project’s record copies (380, 759, 815, 973) | measured | consistent at 380 in 342 (96 of 104 tilted), 815 in 759 (209 of 272) and 973 in 794 (219 of 247); 65 of 272 against the standing 759 |
| The other “Starts from” entries | measured in part | against the standing witness at each named count, which is another author’s or another version’s packing (F12); the registers and notebooks named were not fetched |
| “In most cases one tilted region of each source was kept, the regions were joined, and upright squares filled the rest” | measured in part | consistent with the partial matches of F12; not decided |
| Credit lines of `credits.csv`, the licences of the sources, the search description | stated, not checked | recorded as stated |
| Both offline checkers pass all 3,992,205 pairs | stated, not checked | nothing of the source was run and no program was opened; the pair count is Route 1’s |
| The AI statement | stated, not checked | recorded as written (F20) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), yesterday’s review of #1395 with its packet, the driver of the packet of
  the review of #1359 to #1372, the rows for 738, 970 and 975 of the summary of the
  review of #1358 and #1362, a search of `packing/campaign/result-requests.yaml` and of
  `packing/frontier/results.yaml` for the seventeen counts, and the partition’s
  `manifest.json` and `_receipt.json`.
- **Then** the source was cloned with `--no-checkout` and extracted with `git archive`
  into an empty directory.
  The listing, the README, `credits.csv`, the NOTICE, two logs and the heads of the data
  files were read. The subjects file, a self-test receipt and two small programs were
  frozen: one measures the exact extent of a layout, the other lists coincidences of
  fractional parts.
- **Then** the frozen programs decided the files and the maintained tools measured them.
  Every Python process that read a source file ran with `-I`.
- **No program of the source was opened or run**, and no Kaggle data was fetched.
  The issue carries no attachment.
- **Deviations from the frozen plan** are listed in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/frozen/findings.txt).
  The ones that bear on a reader’s trust:
  - The driver, the bookkeeping program, the clean-room verifier and the lineage program
    are reused in place and unchanged, not written for this review.
    The verifier was frozen on 17 December before the review of #1318 opened its
    source’s programs, and it shares no code with `sqpack` or with the source.
  - The attachment of #1362 answered HTTP 403 in the one attempt the plan allowed.
    As the plan provides, the gains over its 970 and 975 are computed from the exact
    sides yesterday’s review recorded, and option D, identity and the comparison of the
    new 794 with its 738 are not measured.
  - `r1418_fractions.py` was corrected after its freeze, when its first run stopped on
    reading an earlier packet’s summary: one condition, in the reader and not in the
    measurement. Both digests are in the findings.
  - `r1418_parent_tilted.py` was written after the first lineage receipts were read.
    The frozen lineage program reports the one symmetry that places the most squares,
    which the upright squares decide; the addition repeats the measurement with that
    program’s own functions and reports every symmetry.
    Its figures stand beside the frozen ones and are marked as an addition.
  - The tables programs and the register search were written after the frozen programs
    had started. They decide nothing.
- **Not done.** No registry, witness, `result-requests.yaml` or `intake-watch.yaml` was
  edited, nothing was registered and nothing was adopted.

## Pins of the Witnesses

Paths are relative to `seventeen_packings_dec24/witnesses/` and
`seventeen_packings_dec24/certificates/` at the pinned commit.

| $n$ | `Witness/v2` file | Bytes | SHA-256 | Integer certificate | Bytes | SHA-256 |
| ---: | --- | ---: | --- | --- | ---: | --- |
| 342 | `n342.yaml` | 215,352 | `b2087c879c6c255422b2bf21c315e9dbbf4b0aaf677ab12869404700a0d220e1` | `n342.pin` | 75,244 | `810744fd85d042b2d2039ea194c42044085fa3774623c8bbc11e3c741d7abada` |
| 370 | `n370.yaml` | 66,574 | `84a555e67ee09fc10a7f4f760678e57d347bd99fbe8aee268eb06e5057bccd96` | `n370.pin` | 19,592 | `d9fe72b76a542f22cf16ca5ce8b78bcaae164be5d9c95ef4ae46836110d762fa` |
| 405 | `n405.yaml` | 77,865 | `078329944671ace872c726e8d62022f48d42932ea3eb2bfb5d7d090d4085e357` | `n405.pin` | 21,951 | `b78e6ba69fe79e690acf7e99ce205581fb5b4a55afec528c5759659b3f7dab19` |
| 409 | `n409.yaml` | 88,192 | `2e6550aea47bfa4583667ec9078dca7e04ae3b3bbc6aee99160f478f6de94fdf` | `n409.pin` | 21,930 | `96c4c42c70bb11d710ddb9917fe0aaa0aaea1322a44cb517cb18fbfb21cf47dd` |
| 461 | `n461.yaml` | 114,818 | `a24d700806e573928e19580fa53226c59d2f6838f321f4b2296cecfa64c7ddd9` | `n461.pin` | 26,235 | `f21a36c9b1ca3e1be707148f815544c8d37c54eb0a797ceec02231b02967b3c7` |
| 553 | `n553.yaml` | 108,895 | `9844adefcd87cbf5f7007e40bc5791dec4745488dc4407f45076d270d8178a10` | `n553.pin` | 30,426 | `63fb25793c6f2144892128e743678b2903a4e43c26cb582b7ff9b872d23c3ea4` |
| 582 | `n582.yaml` | 412,371 | `3d06a49a92859d7a816d8184bd9cb0a48dca4b6c5f5400926dbe009581156215` | `n582.pin` | 145,401 | `06392387c97b7816c06c770c7bbf706936870e07d58671be554bacd5387ebb7c` |
| 635 | `n635.yaml` | 124,203 | `9da878bd2add40cfd19483dd9199a896216ebf4912a080fe1e51070f9139c183` | `n635.pin` | 34,806 | `b23921bc54ee4607fbc02a4b7e081469e73e182cc4b868804d43d882a3a3e691` |
| 640 | `n640.yaml` | 109,226 | `f8c812b414a8e5191776090ac27b9477a71b81b088db0a1b53d78fc3e4143053` | `n640.pin` | 33,547 | `340dd152a83f7f9f972aee33cb9cf08075d0d35d9c09bf2bf50c2999d3cfd75f` |
| 643 | `n643.yaml` | 119,518 | `17a5f5fc9e046ccaac8143c6447d6c6d79bf5ee952d9271758d160e914f663e7` | `n643.pin` | 34,460 | `1f280ff0fa244f50eab3802484014a21e205a0a7d395362bfd2f87e62c8ffec8` |
| 736 | `n736.yaml` | 171,183 | `cfed74550dfa79c59ee3e406ae2c38b446f7dc49c89cb5d50b226c1bf6068b3f` | `n736.pin` | 43,348 | `8f388bf553cde46e4a2dd0e4a347b6807ce0aba14171fb5a2a2e8ac3e724efa2` |
| 759 | `n759.yaml` | 147,560 | `5b1c8d4f1c1fa969b5717504c5a5e8616c299f5a0cbe0e059360f32de03c869d` | `n759.pin` | 41,663 | `2fd34c098936af2762d8aafa6a7fb5b59f0362e495109fdc7d8d8c152ca407c0` |
| 794 | `n794.yaml` | 422,396 | `d7f44fc87b99c91de7d2ca91a80aaed67aed0b09892b860ee39db1ed91fd7c73` | `n794.pin` | 185,799 | `a91ac9c83ebd297904ba956e97e2f698b56caeb754227480c69ec6c3ec3d9c8b` |
| 918 | `n918.yaml` | 168,851 | `5da5808b9454698d2ac8e7eb1377e9c72ef3aedac05b4e720361a77c6a1289ef` | `n918.pin` | 49,449 | `f3a363548f123f3ba4e677ff578d651e082a6060e2c6eacda3e40397583a1cc5` |
| 919 | `n919.yaml` | 178,232 | `c02d5dcecfdcc234fece749557cdfbca9f6eaf8d50578e23c7c54677bcd24676` | `n919.pin` | 50,228 | `31dc5eb40910fa70f9652705b97c4fa9826bd2523212df3ee107184f205ba2b0` |
| 970 | `n970.yaml` | 180,065 | `3289b3204f130d21acfa78a270e1a31ef2692c704af4c7ee3ad6c858beb58e50` | `n970.pin` | 51,753 | `2d5b68d5489a9f6beda6d59a0ae795d4eeff7a833c527d057bc268649cb1e9f2` |
| 975 | `n975.yaml` | 555,225 | `6b5fa0fc39172005eb8041877a23b6b5f6eb6d41f22129590832f37ac82581b2` | `n975.pin` | 222,890 | `e1b4c03a48d31962511e1cbd67a34f879b6caf381a61023405cf97e521128a56` |

Licence, credit and notice files found, with their SHA-256:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `LICENSE` (repository root, MIT) | 1,072 | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |
| `seventeen_packings_dec24/README.md` | 9,891 | `6ea26849bbf2d77772d0744c61e34016686a2ae5f91cfc31ce37b86e9935a7bf` |
| `seventeen_packings_dec24/credits.csv` | 16,126 | `12a73ec2a15d8f8102160dd97ebe93a47e9cf7f10a3fba7f4adf64bcd17eff35` |
| `seventeen_packings_dec24/SHA256SUMS` | 6,635 | `7d70c4043298139bc477d9c314cec51c2857e966ac2e25193f70ab3d8ebae25c` |
| `seventeen_packings_dec24/notices/NOTICE.txt` | 2,149 | `130c579f972b07fa847b96507a1207e71a44a53788f5b60c388d7397b4c2d3c5` |
| `seventeen_packings_dec24/notices/CC-BY-4.0.txt` | 18,657 | `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411` |
| `seventeen_packings_dec24/notices/CC-BY-SA-4.0.txt` | 20,138 | `28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5` |
| `seventeen_packings_dec24/notices/Apache-2.0.txt` | 11,358 | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `seventeen_packings_dec24/notices/Squares-Project-LICENSE.txt` | 22,045 | `37e843e6f72de34505f3d361b4c74f2556dcf634610672ec270b0cff77ebeb21` |
| `seventeen_packings_dec24/verify.py` (not opened) | 1,001 | `3a0ad92797b70458938f3106612f8a537b8d3c05756d0292fa2112601a5c5cc3` |
| `seventeen_packings_dec24/verify_vertices.py` (not opened) | 1,424 | `0b5917d9a8c35e504b090225157529a4689a50fcd5a33db43730c2de9ebb451c` |

## Exact Verification

### The Number System of the Certificates

All seventeen certificates are rational; none uses an algebraic number and none a
floating-point figure (F1).

- **The integer certificate** (`.pin`) has a first line `n H D` and one row `x y t` per
  square, the format of the #1278, #1318, #1369 and #1395 certificates, and the README
  states it. The container is $[0, H/D]^2$, a square has centre $(x/D, y/D)$, and its
  edge direction is $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$, so $t/D$ is the
  tangent of half the rotation angle.
  That direction has length exactly 1 for every integer $t$, so every square is exactly
  a unit square and nothing is scaled.
- **The denominator** $D$ is $10^{92}$ at 342, 582, 794 and 975 and $10^{20}$ at the
  other thirteen.
- **The `Witness/v2` file** is one line of JSON, which is YAML, in the `center-basis`
  representation with rational strings.
- **What “exactly certified” means in these files.** Each certificate is a list of
  integers for which “no two squares overlap and all lie in the box” is a finite set of
  integer inequalities, and the bound proved is the rational $H/D$. It is an exact
  statement about that rational layout.
  It is not a closed form for the side of the underlying contact structure, and the
  issue claims none.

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
receipt of yesterday’s reviews).

### Results of Both Routes

| $n$ | $D$ | Pairs tested | Touching pairs | Corner coordinates on the low walls; on the high walls | Stated side less the enclosing side | Least pair gap | Own contraction $1 - \lambda^*$ | Own contraction margin | Method A/B disagreements | Controls as expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 342 | $10^{92}$ | 58,311 | 0 | 50; 68 | 0 | $3.386 \times 10^{-92}$ | $3.386 \times 10^{-92}$ | $6.075 \times 10^{-91}$ | 0 | 5 of 5 |
| 370 | $10^{20}$ | 68,265 | 0 | 0; 0 | $1.502 \times 10^{-15}$ | $4.522 \times 10^{-16}$ | $4.522 \times 10^{-16}$ | $9.900 \times 10^{-15}$ | 0 | 5 of 5 |
| 405 | $10^{20}$ | 81,810 | 0 | 0; 58 | $1.502 \times 10^{-15}$ | $5.596 \times 10^{-16}$ | $5.590 \times 10^{-16}$ | $1.248 \times 10^{-14}$ | 0 | 5 of 5 |
| 409 | $10^{20}$ | 83,436 | 0 | 0; 0 | $4.000 \times 10^{-20}$ | $7.389 \times 10^{-16}$ | $7.389 \times 10^{-16}$ | $1.458 \times 10^{-14}$ | 0 | 5 of 5 |
| 461 | $10^{20}$ | 106,030 | 0 | 0; 0 | $4.000 \times 10^{-20}$ | $8.536 \times 10^{-16}$ | $8.518 \times 10^{-16}$ | $1.783 \times 10^{-14}$ | 0 | 5 of 5 |
| 553 | $10^{20}$ | 152,628 | 0 | 0; 80 | $5.465 \times 10^{-15}$ | $3.380 \times 10^{-15}$ | $3.380 \times 10^{-15}$ | $8.307 \times 10^{-14}$ | 0 | 5 of 5 |
| 582 | $10^{92}$ | 169,071 | 0 | 26; 26 | 0 | $2.687 \times 10^{-92}$ | $2.686 \times 10^{-92}$ | $6.347 \times 10^{-91}$ | 0 | 5 of 5 |
| 635 | $10^{20}$ | 201,295 | 0 | 0; 0 | $2.270 \times 10^{-15}$ | $1.121 \times 10^{-15}$ | $1.090 \times 10^{-15}$ | $2.902 \times 10^{-14}$ | 0 | 5 of 5 |
| 640 | $10^{20}$ | 204,480 | 0 | 0; 82 | $1.502 \times 10^{-15}$ | $1.212 \times 10^{-16}$ | $1.208 \times 10^{-16}$ | $4.496 \times 10^{-15}$ | 0 | 5 of 5 |
| 643 | $10^{20}$ | 206,403 | 0 | 0; 80 | $8.500 \times 10^{-15}$ | $6.119 \times 10^{-15}$ | $6.119 \times 10^{-15}$ | $1.604 \times 10^{-13}$ | 0 | 5 of 5 |
| 736 | $10^{20}$ | 270,480 | 0 | 0; 0 | $8.541 \times 10^{-15}$ | $2.566 \times 10^{-15}$ | $2.566 \times 10^{-15}$ | $7.687 \times 10^{-14}$ | 0 | 5 of 5 |
| 759 | $10^{20}$ | 287,661 | 0 | 0; 92 | $2.270 \times 10^{-15}$ | $1.385 \times 10^{-15}$ | $1.385 \times 10^{-15}$ | $3.963 \times 10^{-14}$ | 0 | 5 of 5 |
| 794 | $10^{92}$ | 314,821 | 0 | 36; 76 | 0 | $3.425 \times 10^{-92}$ | $3.425 \times 10^{-92}$ | $9.476 \times 10^{-91}$ | 0 | 5 of 5 |
| 918 | $10^{20}$ | 420,903 | 0 | 0; 0 | $2.270 \times 10^{-15}$ | $1.117 \times 10^{-15}$ | $1.117 \times 10^{-15}$ | $3.552 \times 10^{-14}$ | 0 | 5 of 5 |
| 919 | $10^{20}$ | 421,821 | 0 | 0; 0 | $2.270 \times 10^{-15}$ | $5.433 \times 10^{-16}$ | $5.433 \times 10^{-16}$ | $1.835 \times 10^{-14}$ | 0 | 5 of 5 |
| 970 | $10^{20}$ | 469,965 | 0 | 0; 54 | $8.611 \times 10^{-15}$ | $6.119 \times 10^{-15}$ | $6.119 \times 10^{-15}$ | $1.961 \times 10^{-13}$ | 0 | 5 of 5 |
| 975 | $10^{92}$ | 474,825 | 0 | 62; 90 | 0 | $3.151 \times 10^{-92}$ | $3.151 \times 10^{-92}$ | $9.675 \times 10^{-91}$ | 0 | 5 of 5 |

At every count Route 2 returns the same result from both encodings, the two encodings
give the same four corners for every square in file order, and Route 2’s side, least
wall clearance and least pair gap equal Route 1’s as exact rationals
(`out/route1-sqpack-nNNNN.json`, `out/route2-cleanroom-nNNNN.json`). The seventeen
counts sum to 3,992,205 pairs, the number the source’s README gives.

### Padding and Slack

No two squares touch in any of the seventeen packings (F5). Three measurements say how
far each certificate is from tight, and they are the middle columns of the table above:

- **The least pair gap**, from both routes.
- **The certificate’s own contraction margin.**
  `devtools.contraction_margin --no-routes`, run on each new certificate alone, shrinks
  it until its squares first touch (`out/contraction-own-nNNNN.json`).
- **The stated side less the enclosing side.**
  [`r1418_extent.py`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/programs/r1418_extent.py)
  finds, in exact rationals on the integer certificate, the least and greatest corner
  coordinate along each axis; the least axis-parallel square that encloses the layout as
  placed has the greater of the two extents as its side (`out/extent-nNNNN.json`).

The two kinds of certificate differ:

- **$D = 10^{92}$ (342, 582, 794, 975): no padding.** The stated side is the enclosing
  side, with corner coordinates exactly on all four walls.
  The least pair gap is about three units of $1/D$ and the contraction to first contact
  takes under $10^{-90}$ off the side.
- **$D = 10^{20}$ (the other thirteen): a small margin.** The least pair gap is
  $1.2 \times 10^{-16}$ (640) to $6.1 \times 10^{-15}$ (643, 970), between $10^4$ and
  $10^6$ units of $1/D$, and the own contraction margin is $4.5 \times 10^{-15}$ (640)
  to $2.0 \times 10^{-13}$ (970). The layout stands off the two low walls by
  $3 \times 10^{-20}$ to $8.6 \times 10^{-15}$, so the stated side is above the
  enclosing side by $4.0 \times 10^{-20}$ (409, 461) to $8.6 \times 10^{-15}$ (970). Six
  of the thirteen have corners exactly on the two high walls and none on the low ones;
  the other seven touch no wall.

The 12-place ceiling of the enclosing side equals that of the stated side at every
count, so the issue’s figures do not depend on the margin.
The bound proved at each count is $S_n$ as certified.
Under option D a later certificate of one of the thirteen that gained less than its
contraction margin would be a restatement; the fifteen certificates of #1369 carried
about $10^{-12}$, the five of #1390 about $10^{-13}$ and the fourteen of #1395 under
$10^{-53}$.

## Controls

Five whole documents per count, each written as a `corners` `Witness/v2` file in JSON
and decided by both routes (`out/controls-nNNNN.json`):

| Control | Perturbation | Expected | Result at seventeen counts |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | the subject rewritten as corners, unchanged | both accept | both accept, 17 of 17 |
| `K1_tightest_pair_overlap` | planted overlap: one square of the tightest pair moved toward the other by the gap plus $10^{-30}$ | both refuse | both refuse, 17 of 17 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse | both refuse, 17 of 17 |
| `K4_duplicate_square` | planted overlap: the last square given the first square’s corners | both refuse | both refuse, 17 of 17 |
| `K5_scale_1e-9` | the witness scaled down by $10^{-9}$: every centre and the side multiplied by $1 - 10^{-9}$, each square kept an exact unit square | both refuse | both refuse, 17 of 17 |

`K0` shows that a refusal of `K1` to `K5` comes from the perturbation and not from the
rewriting. These are the five controls of yesterday’s reviews, unchanged; 85 of 85
documents behaved as planned.
`K5` is refused at the thirteen padded counts too: their margins are five orders of
magnitude below $10^{-9}$.

## Comparison With the Record on `main`

**The published partition** `corpus/n-325-1024/witnesses/v1` holds the standing packing
of every count from 325 to 1024. `manifest.json` and `_receipt.json` were fetched from
the storage host the pin names, and both have the SHA-256 that
`packing/storage/published-partitions.yaml` pins.
Seventeen standing witnesses were then fetched, and fifteen more for the lineage
measurement; each has the SHA-256 the receipt lists.

**The standing side is the standing witness’s exact side**, decided on both routes with
exact agreement, not the manifest’s `side_float`.

**The register on `main`.** No entry of `packing/frontier/results.yaml` is an upper
bound scoped to any of the seventeen counts.
`T-189` lists beyond-horizon sides at 342, 409 and 461, each above the partition’s (by
$4.06 \times 10^{-4}$, $2.80 \times 10^{-2}$ and $4.12 \times 10^{-2}$).

### Standing Holders, Option D and Identity

`devtools.contraction_margin --no-routes` gives the option-D verdict against the
standing witness. `devtools.measure_identity` measures whether the new packing is the
standing arrangement moved.

| $n$ | Holder in the manifest | Source in the manifest | Standing contraction margin | Gain | Gain over margin | `within_margin` | Pairs with the standing packing under a symmetry | Moved beyond 0.1 | Moved beyond 0.01 | Largest move |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 342 | prvsiyan | Kaggle competition notebook, 2026-11-20 | $3.663 \times 10^{-12}$ | $2.057 \times 10^{-3}$ | $5.616 \times 10^{8}$ | `false` | no | 72 | 121 | 0.972467 |
| 370 | areebbb | Kaggle competition notebook, 2026-11-23 | $3.807 \times 10^{-12}$ | $3.603 \times 10^{-4}$ | $9.464 \times 10^{7}$ | `false` | no | 153 | 188 | 1.08742 |
| 405 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $4.320 \times 10^{-10}$ | $2.639 \times 10^{-3}$ | $6.110 \times 10^{6}$ | `false` | no | 128 | 267 | 1.09617 |
| 409 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $9.916 \times 10^{-10}$ | $1.398 \times 10^{-3}$ | $1.410 \times 10^{6}$ | `false` | no | 151 | 231 | 1.02809 |
| 461 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.051 \times 10^{-9}$ | $4.881 \times 10^{-3}$ | $4.645 \times 10^{6}$ | `false` | no | 130 | 213 | 1.12796 |
| 553 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $7.164 \times 10^{-10}$ | $3.525 \times 10^{-3}$ | $4.921 \times 10^{6}$ | `false` | no | 207 | 305 | 1.07708 |
| 582 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $4.847 \times 10^{-12}$ | $2.328 \times 10^{-3}$ | $4.802 \times 10^{8}$ | `false` | no | 206 | 286 | 1.10481 |
| 635 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $4.362 \times 10^{-11}$ | $1.310 \times 10^{-3}$ | $3.002 \times 10^{7}$ | `false` | no | 203 | 296 | 1.11165 |
| 640 | prvsiyan | Kaggle competition notebook, 2026-11-20 | $5.062 \times 10^{-12}$ | $3.306 \times 10^{-3}$ | $6.531 \times 10^{8}$ | `false` | no | 96 | 181 | 1.02636 |
| 643 | prvsiyan | Kaggle competition notebook, 2026-11-20 | $1.411 \times 10^{-11}$ | $3.192 \times 10^{-3}$ | $2.262 \times 10^{8}$ | `false` | no | 175 | 415 | 1.07189 |
| 736 | areebbb | Kaggle competition notebook, 2026-11-23 | $5.273 \times 10^{-12}$ | $4.927 \times 10^{-3}$ | $9.344 \times 10^{8}$ | `false` | no | 283 | 625 | 1.07264 |
| 759 | avazaku | Kaggle competition notebook, 2026-12-01 | $5.493 \times 10^{-12}$ | $4.151 \times 10^{-3}$ | $7.557 \times 10^{8}$ | `false` | no | 218 | 344 | 1.10985 |
| 794 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $5.658 \times 10^{-12}$ | $9.703 \times 10^{-3}$ | $1.715 \times 10^{9}$ | `false` | no | 314 | 775 | 1.12147 |
| 918 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.236 \times 10^{-12}$ | $6.227 \times 10^{-4}$ | $9.985 \times 10^{7}$ | `false` | no | 126 | 201 | 1.09667 |
| 919 | areebbb | Kaggle competition notebook, 2026-11-23 | $2.158 \times 10^{-11}$ | $5.104 \times 10^{-3}$ | $2.365 \times 10^{8}$ | `false` | no | 371 | 530 | 1.15037 |
| 970 | malyshevdanil | Kaggle competition notebook, 2026-11-24 | $6.349 \times 10^{-12}$ | $9.034 \times 10^{-4}$ | $1.423 \times 10^{8}$ | `false` | no | 301 | 415 | 1.07709 |
| 975 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.295 \times 10^{-12}$ | $3.140 \times 10^{-3}$ | $4.988 \times 10^{8}$ | `false` | no | 369 | 425 | 1.17012 |

- **Option D.** The smallest ratio of gain to standing margin is $1.4 \times 10^{6}$, at
  409, so no count is a restatement of the standing certificate.
- **Identity.** No symmetry of the square pairs any new packing with the standing one
  square for square, and in the best assignment between 72 (342) and 371 (919) squares
  move more than 0.1. At every count the new packing is a different arrangement from the
  one `main` holds.
- **Holders.** The issue’s “Starts from” column names someone else’s packing of the same
  count at ten counts.
  The manifest’s holder is among the people it names at one of them, avazaku at 759; at
  the other nine the standing packing is held under another name (F18).

### Other Reports at the Same Count

`packing/campaign/result-requests.yaml` on `main` was searched by count, in entries and
in stated `s(n) <= value` figures
([`out/register-search.json`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/out/register-search.json)).
Five entries from #1269 on meet the seventeen counts (#1279, #1281, #1362, #1369 and
#1395), and two of them pin certificates this lane could read.

| $n$ | Earlier certificate | Its exact side | Exact gain over it | Its contraction margin | Gain over margin | `within_margin` | Pairs with it under a symmetry | Moved beyond 0.1 | Moved beyond 0.01 | Largest move |
| ---: | --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: | ---: |
| 342 | #1395 (the author’s own) | `18.964037704963315275607135`… | `0.001793721699124286232256`… | $6.115 \times 10^{-67}$ | $2.933 \times 10^{63}$ | `false` | no | 63 | 122 | 0.962246 |
| 461 | #1395 (the author’s own) | `21.928531958758574136068015`… | `0.001411170452840728498015`… | $6.315 \times 10^{-79}$ | $2.235 \times 10^{75}$ | `false` | yes | 2 | 105 | 0.187237 |
| 461 | #1369 (cubres) | `21.930562608128060020362682` | `0.003441819822326612792682` | $2.095 \times 10^{-11}$ | $1.643 \times 10^{8}$ | `false` | no | 170 | 251 | 1.16685 |

- **342, the author’s own #1395.** The new side is lower by `0.001793721699…`. The two
  do not pair under a symmetry; 63 squares lie beyond 0.1.
- **461, the author’s own #1395.** The new side is lower by `0.001411170452…`. The two
  pair square for square, with 2 squares moved beyond 0.1 and 105 beyond 0.01. The
  README says one arm of his 461 was exchanged for the arm of the public 419; an arm is
  its word for a band of tilted squares along one side of the box.
- **461, #1369 (cubres).** The new side is lower by `0.003441819822…`; nothing pairs.
  That certificate’s own margin is $2.1 \times 10^{-11}$.
- **461, #1281.** The entry states `21.931327946212` without a certificate on record;
  the new side is `0.004207157906…` below that figure.
- **970 and 975, #1362.** Yesterday’s review recorded exact sides for the public
  packings that issue attaches:
  [`SUMMARY.json`](../../../packing/resources/web/de-winter-1358-1362-review-2026-12-23/out/SUMMARY.json).
  The new sides are lower by `0.000903006228…` and `0.000254590274…`. The attachment
  could not be fetched, so option D and identity against those two packings are not
  measured. A difference of $2.5 \times 10^{-4}$ is far above any contraction margin
  measured in this corpus, but that is an inference and not a measurement.
- **461, 759, 794 and 919, #1279.** That entry is a pointer to a file of 303 counts
  whose sides this repository never held.
  Not compared.
- **Older entries.** 34 stated sides at these counts in entries #596 to #979 are all
  above the new sides, the nearest by $1.40 \times 10^{-3}$ (#979 at 409). #1278, #1390
  and #1318 touch none of the seventeen counts.

Where a side is on record, the new one is lower in every case.

### Neighbouring Counts

Read from the manifest’s `side_float` and the issue’s 12-place sides
(`out/neighbours.json`). The standing side at $n - 1$ is not above the new side at $n$
and the standing side at $n + 1$ is not below it, at any of the seventeen counts, so
adopting them forces no change at a neighbouring count.
918 and 919 are the one adjacent pair, and the new sides are in order.

## Lineage Across Counts

The issue’s “Starts from” column names, for every count, packings of the same count or
of another count. A packing of fewer squares can sit inside one of more squares after
whole or fractional shifts, so the maintained identity tool, which compares two packings
of one count in one box, does not apply across counts.
Yesterday’s lineage program,
[`r1395_parent.py`](../../../packing/resources/web/de-winter-1395-review-2026-12-23/programs/r1395_parent.py),
was reused unchanged.
For two packings whose sides differ by $b - a$ it sets
$k = \max(1, \operatorname{round}(b - a))$, tries the eight symmetries of the box, lets
each square of the smaller packing move by $j(b - a)/k$ along each axis for
$j = 0, \dots, k$, and matches squares one to one at least total cost.
It reports the symmetry that places the most squares within 0.1.

**That choice of symmetry misleads when the two packings share only a tilted region.**
The upright squares of any two packings of similar side line up under every symmetry, so
the symmetry with the most pairs can be one under which the shared tilted region does
not line up at all. After the first receipts showed this at 582 and 736 the lane wrote
[`r1418_parent_tilted.py`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/programs/r1418_parent_tilted.py),
which repeats the measurement with the frozen program’s own functions and reports, over
all eight symmetries, the most tilted squares of the smaller packing found within 0.1
with their orientation.
The tables give the frozen figure and then this addition.
The two agree wherever one packing is mostly inside the other.

**Reading the tables.** “Tilted” counts squares of the packing of fewer squares that are
turned more than 1 degree from the axes; a tilted square is found when its counterpart
lies within 0.1 and within 5 degrees.
The grid column replaces the packing of fewer squares by the square grid of its own
count in its own box, which shares nothing but the lattice with anything; it shows how
many pairs within 0.1 come from upright squares alone.
The measurement is binary64 and decides nothing about validity.

### Starts This Repository Pins, or the Source Holds

| New packing | Compared with | Packing of fewer squares | $k$ | Pairs within 0.1 | Tilted, within 0.1 and 5 degrees | Addition: most tilted found under any symmetry | Grid: pairs within 0.1 |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 582 | the new 736 of this issue | the new packing | 3 | 395 of 582 | 0 of 139 | 43 of 139 | 337 |
| 342 | the author’s 342 of #1395 | same count | 1 | 279 of 342 | 50 of 104 | 50 of 104 | — |
| 461 | the author’s 461 of #1395 | same count | 1 | 459 of 461 | 200 of 201 | 200 of 201 | — |
| 640 | the author’s 542 of #1395 | the other packing | 2 | 527 of 542 | 132 of 150 | 132 of 150 | 364 |
| 918 | the author’s 542 of #1395 | the other packing | 7 | 523 of 542 | 73 of 150 | 73 of 150 | 472 |
| 342 | the record copy of avazaku’s 380 | the new packing | 1 | 334 of 342 | 96 of 104 | 96 of 104 | 255 |
| 759 | the record copy of avazaku’s 759 | same count | 1 | 543 of 759 | 65 of 272 | 65 of 272 | — |
| 759 | the record copy of prvsiyan’s 815 | the new packing | 1 | 693 of 759 | 209 of 272 | 209 of 272 | 562 |
| 794 | the record copy of avazaku’s 973 | the new packing | 3 | 770 of 794 | 219 of 247 | 219 of 247 | 491 |

- **461 is close to the author’s 461 of #1395**: 459 of 461 squares and 200 of 201
  tilted squares are found.
- **640 holds most of his 542 of #1395** (527 of 542 squares, 132 of 150 tilted), which
  the issue calls “close to”; 918 holds about half of its tilted squares (73 of 150).
- **342 lies mostly inside the record copy of avazaku’s 380** (334 of 342 squares, 96 of
  104 tilted), more than it shares with the author’s own 342 of #1395 (50 of 104).
- **794 lies mostly inside the record copy of avazaku’s 973** (770 of 794 squares, 219
  of 247 tilted), and 759 mostly inside the record copy of prvsiyan’s 815 (693 of 759,
  209 of 272).
- **582 and 736 of this issue** are under
  [Two Coincidences](#two-coincidences-of-fractional-parts).

### Standing Witnesses at the Counts the Column Names

For the other starts the only file this repository holds is the standing witness of the
named count, which may be another author’s packing or another version of the one the
issue names. The registers and notebooks the source cites were not fetched.

| New packing | Count of the standing packing | Author the issue names | Holder in the manifest | Packing of fewer squares | $k$ | Pairs within 0.1 | Tilted, within 0.1 and 5 degrees | Addition: most tilted found under any symmetry | Grid: pairs within 0.1 |
| ---: | ---: | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| 342 | 381 | jazivxt | Sergio Fernández Rubio (GeiserX) | the new packing | 1 | 314 of 342 | 68 of 104 | 68 of 104 | 254 |
| 370 | 370 | JoeGun (jonathan1506), goodpjw2008 | areebbb | same count | 1 | 226 of 370 | 0 of 105 | 1 of 105 | — |
| 405 | 683 | Donart | areebbb | the new packing | 6 | 279 of 405 | 4 of 134 | 112 of 134 | 272 |
| 409 | 332 | alessandro daldossi | Sergio Fernández Rubio (GeiserX) | the other packing | 2 | 240 of 332 | 62 of 109 | 62 of 109 | 90 |
| 461 | 419 | jazivxt | Sergio Fernández Rubio (GeiserX) | the other packing | 1 | 345 of 419 | 81 of 144 | 81 of 144 | 269 |
| 553 | 506 | samanyu1808 | areebbb | the other packing | 1 | 329 of 506 | 3 of 167 | 72 of 167 | 346 |
| 582 | 736 | seddiktrk, jazivxt, JoeGun | areebbb | the new packing | 3 | 429 of 582 | 0 of 139 | 4 of 139 | 332 |
| 582 | 582 | jazivxt, JoeGun | malyshevdanil | same count | 1 | 376 of 582 | 0 of 139 | 8 of 139 | — |
| 635 | 913 | seddiktrk, samanyu1808 | areebbb | the new packing | 5 | 546 of 635 | 4 of 224 | 80 of 224 | 462 |
| 640 | 746 | Kaliden Aiarys | malyshevdanil | the new packing | 2 | 624 of 640 | 149 of 164 | 149 of 164 | 430 |
| 640 | 640 | nilanjansaha123, JoeGun | prvsiyan | same count | 1 | 544 of 640 | 81 of 164 | 81 of 164 | — |
| 643 | 643 | jazivxt, JoeGun | prvsiyan | same count | 1 | 471 of 643 | 74 of 192 | 74 of 192 | — |
| 643 | 545 | jazivxt, goodpjw2008 | malyshevdanil | the other packing | 2 | 525 of 545 | 141 of 165 | 143 of 165 | 366 |
| 736 | 736 | seddiktrk, jazivxt, JoeGun | areebbb | same count | 1 | 454 of 736 | 0 of 197 | 1 of 197 | — |
| 759 | 705 | jazivxt, JoeGun | Sergio Fernández Rubio (GeiserX) | the other packing | 1 | 695 of 705 | 263 of 266 | 263 of 266 | 505 |
| 794 | 794 | alessandro daldossi, Kaliden Aiarys | malyshevdanil | same count | 1 | 497 of 794 | 59 of 247 | 59 of 247 | — |
| 794 | 738 | not named: the count of #1362’s side | Sergio Fernández Rubio (GeiserX) | the other packing | 1 | 411 of 738 | 3 of 120 | 3 of 120 | 424 |
| 918 | 918 | JoeGun | areebbb | same count | 1 | 793 of 918 | 211 of 291 | 211 of 291 | — |
| 919 | 746 | Kaliden Aiarys, lightningv08 | malyshevdanil | the other packing | 3 | 638 of 746 | 84 of 175 | 84 of 175 | 477 |
| 919 | 919 | jazivxt, prvsiyan | areebbb | same count | 1 | 553 of 919 | 1 of 309 | 2 of 309 | — |
| 970 | 683 | Donart | areebbb | the other packing | 5 | 455 of 683 | 0 of 162 | 0 of 162 | 474 |
| 970 | 792 | jazivxt, JoeGun, alessandro daldossi | areebbb | the other packing | 3 | 627 of 792 | 0 of 220 | 35 of 220 | 474 |
| 975 | 913 | seddiktrk, samanyu1808 | areebbb | the other packing | 1 | 707 of 913 | 113 of 310 | 113 of 310 | 458 |
| 975 | 975 | prvsiyan, goodpjw2008, jazivxt | areebbb | same count | 1 | 608 of 975 | 0 of 327 | 11 of 327 | — |

- **Mostly present.** The standing 705 is in the new 759 almost whole (695 of 705
  squares, 263 of 266 tilted).
  The new 640 is mostly in the standing 746 (624 of 640, 149 of 164), the standing 545
  mostly in the new 643 (525 of 545, 143 of 165), and the new 918 shares 211 of its 291
  tilted squares with the standing 918.
- **A region present, by the addition only.** The new 405 shares 112 of its 134 tilted
  squares with the standing 683, which the frozen symmetry missed (4 of 134). The same
  holds on a smaller scale at 553 (72 of 167 of the standing 506), 635 (80 of 224 in the
  standing 913) and 970 (35 of 220 of the standing 792).
- **Part present.** 68 of 104 at 342 in the standing 381, 62 of 109 of the standing 332
  in 409, 81 of 144 of the standing 419 in 461, 84 of 175 of the standing 746 in 919,
  113 of 310 of the standing 913 in 975, 81 of 164 and 74 of 192 against the standing
  packings of their own count at 640 and 643, and 59 of 247 at 794.
- **Nothing tilted in common.** At 370, 582, 736, 919 and 975 the new packing shares at
  most 11 tilted squares with the standing packing of its own count, and the new 970
  none with the standing 683. The standing packings there are other authors’ than the
  ones the issue names, so this says the standing packing is not the start, and nothing
  about the named one.
- **Not measured.** The issue names a 493 by Chris Deotte as one start of 409. The
  standing 493 is an algebraic witness under Frits Göbel’s name, which the program
  cannot read.

### The Second Calibration

Each new packing was also measured against the standing witness of another count, fixed
in `subjects.json` before the runs, to show what an unrelated pair looks like.

| New packing | Other count | Holder in the manifest | $k$ | Pairs within 0.1 | Tilted, within 0.1 and 5 degrees | Addition: most tilted found under any symmetry |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 342 | 370 | areebbb | 1 | 236 of 342 | 1 of 104 | 2 of 104 |
| 370 | 380 | avazaku | 1 | 284 of 370 | 11 of 105 | 11 of 105 |
| 405 | 705 | Sergio Fernández Rubio (GeiserX) | 6 | 248 of 405 | 8 of 134 | 8 of 134 |
| 409 | 370 | areebbb | 1 | 164 of 370 | 0 of 103 | 0 of 103 |
| 461 | 381 | Sergio Fernández Rubio (GeiserX) | 2 | 264 of 381 | 35 of 129 | 35 of 129 |
| 553 | 493 | Frits Göbel | — | not measured | — | — |
| 582 | 746 | malyshevdanil | 3 | 387 of 582 | 8 of 139 | 8 of 139 |
| 635 | 918 | areebbb | 5 | 586 of 635 | 140 of 224 | 140 of 224 |
| 640 | 736 | areebbb | 2 | 501 of 640 | 58 of 164 | 58 of 164 |
| 643 | 640 | prvsiyan | 1 | 547 of 640 | 93 of 155 | 93 of 155 |
| 736 | 746 | malyshevdanil | 1 | 508 of 736 | 0 of 197 | 12 of 197 |
| 759 | 746 | malyshevdanil | 1 | 508 of 746 | 0 of 175 | 0 of 175 |
| 794 | 792 | areebbb | 1 | 591 of 792 | 84 of 220 | 84 of 220 |
| 918 | 919 | areebbb | 1 | 561 of 918 | 2 of 291 | 4 of 291 |
| 919 | 736 | areebbb | 3 | 537 of 736 | 37 of 196 | 37 of 196 |
| 970 | 705 | Sergio Fernández Rubio (GeiserX) | 5 | 613 of 705 | 2 of 266 | 2 of 266 |
| 975 | 918 | areebbb | 1 | 628 of 918 | 76 of 302 | 76 of 302 |

Nine of the sixteen measured pairs share at most 12 tilted squares.
Four found a related packing instead: 635 in the standing 918 (140 of 224), 643 against
the standing 640 (93 of 155), 794 against the standing 792 (84 of 220) and 975 against
the standing 918 (76 of 302). Three more share a smaller part (35 of 129 at 461, 58 of
164 at 640, 37 of 196 at 919). So the measurement separates a related packing from an
unrelated one, and it cannot tell two related starts apart: these packings share regions
across many counts.

## Two Coincidences of Fractional Parts

[`r1418_fractions.py`](../../../packing/resources/web/de-winter-1418-review-2026-12-24/programs/r1418_fractions.py)
compared the fractional parts of the seventeen new sides with each other and with every
side this repository records between 325 and 1024: 810 sides in all
(`out/fractions.json`). Two pairs agree within $10^{-6}$, and no other does.

| Larger count | Smaller count | Smaller side taken from | Whole shift $j$ | New side at the larger count | Side at the smaller count | Larger side less $j$ less smaller side |
| ---: | ---: | --- | ---: | --- | --- | ---: |
| 736 | 582 | new | 3 | `27.626691599701615181760000` | `24.626691599795652447030521` | -9.4037e-11 |
| 794 | 738 | issue 1362 | 1 | `28.671404250906548350427915` | `27.671404250906953821606815` | -4.0547e-13 |
| 970 | 683 | standing | 5 | `31.633924391607543305590000` | `26.634827787053221200000000` | -9.0340e-04 |
| 975 | 913 | standing | 1 | `31.701723298753732860632302` | `30.704863187688222200000000` | -3.1399e-03 |
| 409 | 332 | standing | 2 | `20.738057206720513299770000` | `18.739455512930427000000000` | -1.3983e-03 |

The last three rows are coincidences the plan noted in the standing packings; the new
sides at 970, 975 and 409 do not carry them over (F15).

**What a shared fractional part would mean if it were exact.** A row and a column of
upright unit squares can be added along two sides of any packing: $n$ squares in a box
of side $S$ become $n + 2\lfloor S \rfloor + 1$ squares in a box of side $S + 1$. That
construction is sound, and a bound obtained by it follows from the smaller one without a
new certificate. Neither pair here is that construction:

- **582 and 736.** Three borders on a 582-square packing of side 24.6267 add 49, 51 and
  53 squares and give 735, one fewer than 736. And the sides are not equal after the
  shift: exactly, $S_{736} = S_{582} + 3 - 9.4037 \times 10^{-11}$.
- **794 and #1362’s 738.** One border on a 738-square packing of side 27.6714 adds 55
  squares and gives 793, one fewer than 794. Exactly,
  $S_{794} = S_{738} + 1 - 4.0547 \times 10^{-13}$, with $S_{738}$ the side yesterday’s
  review recorded for the public 738 of #1362.

**What was measured at 582 and 736.** Under the symmetry that places the most squares,
395 of the 582 squares lie within 0.1 of a square of the new 736, against 337 for a
plain grid, and none of the 139 tilted squares does with its orientation.
Under a reflection, 43 of the 139 tilted squares do, each within 1 degree.
So the two packings share one tilted region of about 43 squares and differ in the rest;
a shared region that sets the side would explain the shared fractional part.
That agrees with the README: 582 takes “one corner of each” of the public 736 and the
public 582, and the new 736 is the public 736 with “one corner reworked and reflected”.
The issue’s own figures say the same of the public packings: its “best public
coordinates” difference is `0.00068322` at both counts, so the public 582 and 736 it
compares with share the fractional part too.
Neither public packing is held here; the standing 582 and 736 are other packings (8 and
1 tilted squares in common).

**What could not be measured at 794.** Whether the new 794 contains the public 738 of
#1362 is not known: the attachment answered HTTP 403. The standing 738 on `main` is
another packing, of side 27.67304…, and 3 of its 120 tilted squares are found.
What the lane did measure is that the new 794 lies mostly inside the standing 973
(above), one of the two starts the README names, and the side of the standing 973 does
not share the fractional part.
The README names neither a 738 nor #1362 at 794.

**Soundness.** No bound of the issue is inferred from another count.
Each of the seventeen has its own integer certificate, and each was decided on its own
file by both routes, so the verdicts above do not depend on how any layout was derived
or on whether these relations are understood (F16). Whether such related constructions
are recorded as separate results is a question for the owner.

## The Issue’s Other Columns

| $n$ | SquareMath value (places of the standing side) | Below SquareMath by (8 places of the exact gain) | Below the best public coordinates by | Checked against | Implied public side less the standing side | Above the best Kaggle score by | Shipped log agrees with Route 1 |
| ---: | --- | --- | --- | --- | --- | --- | ---: |
| 342 | `18.964300865064335`: ceiling at 15 | `0.00205688`: nearest/floor | `0.00179372`: nearest/floor | issue 1395 | -2.632e-04 | `0.00000330` | yes |
| 370 | `19.75320486044569`: nearest/ceiling at 14 | `0.00036028`: nearest/floor | `0.00036028`: nearest/floor | the standing side | -4.426e-09 | `0.00276887` | yes |
| 405 | `20.63394606893213`: nearest/ceiling at 14 | `0.00263948`: nearest/ceiling | `0.00040056`: stated, not checked: main records no such side | — | -2.239e-03 | `0.00113869` | yes |
| 409 | `20.739455513052675`: none (off by 1.200e-15) at 15 | `0.00139831`: nearest/ceiling | `0.00139831`: nearest/ceiling | the standing side | 3.668e-09 | `equal` | yes |
| 461 | `21.932001959586767`: floor at 15 | `0.00488117`: nearest/floor | `0.00141117`: nearest/floor | issue 1395 | -3.470e-03 | `equal` | yes |
| 553 | `23.96147529722699`: nearest/floor at 14 | `0.00352535`: nearest/floor | `0.00352535`: nearest/floor | the standing side | -1.578e-09 | `0.00085366` | yes |
| 582 | `24.62901910273676`: nearest/floor at 14 | `0.00232750`: nearest/floor | `0.00068322`: stated, not checked: main records no such side | — | -1.644e-03 | `0.00454164` | yes |
| 635 | `25.70110928494377`: nearest/ceiling at 14 | `0.00130968`: nearest/ceiling | `0.00130968`: nearest/ceiling | the standing side | 1.356e-09 | `0.00334204` | yes |
| 640 | `25.784097109168574`: none (off by -1.200e-15) at 15 | `0.00330639`: nearest/floor | `0.00330639`: nearest/floor | the standing side | -2.383e-09 | `0.00263840` | yes |
| 643 | `25.829462439663573`: floor at 15 | `0.00319217`: nearest/floor | `0.00142430`: stated, not checked: main records no such side | — | -1.768e-03 | `0.00249109` | yes |
| 736 | `27.631618842448606`: nearest/floor at 15 | `0.00492724`: nearest/floor | `0.00068322`: stated, not checked: main records no such side | — | -4.244e-03 | `0.00322969` | yes |
| 759 | `27.96996092424815`: nearest/ceiling at 14 | `0.00415150`: nearest/ceiling | `0.00141206`: stated, not checked: main records no such side | — | -2.739e-03 | `0.00346666` | yes |
| 794 | `28.68110714118598`: ceiling at 14 | `0.00970289`: nearest/floor | `0.00242278`: stated, not checked: main records no such side | — | -7.280e-03 | `0.00451468` | yes |
| 918 | `30.771766993790227`: none (off by 1.500e-15) at 15 | `0.00062266`: nearest/ceiling | `0.00062266`: nearest/ceiling | the standing side | 4.837e-09 | `0.00310156` | yes |
| 919 | `30.787417023443535`: nearest/floor at 15 | `0.00510425`: nearest/ceiling | `0.00347842`: stated, not checked: main records no such side | — | -1.626e-03 | `0.00220411` | yes |
| 970 | `31.634827780376487`: ceiling at 15 | `0.00090339`: nearest/ceiling | `0.00024462`: stated, not checked: main records no such side | — | -6.588e-04 | `0.00797756` | yes |
| 975 | `31.70486318741104`: nearest/ceiling at 14 | `0.00313989`: nearest/ceiling | `0.00017786`: stated, not checked: main records no such side | — | -2.962e-03 | `0.00213258` | yes |

- **“SquareMath value”.** At sixteen counts the figure is the manifest’s binary64
  `side_float` as Python prints it, and at 794 its rounding at 14 places.
  All seventeen are within $6.4 \times 10^{-15}$ of the standing exact side, so the
  column is the site’s figure and not an exact rounding (the table marks 409, 640 and
  918, where it is no rounding of the exact side at the places shown).
- **“Below SquareMath by”.** The exact gain rounded to the nearest at 8 places, at all
  seventeen counts.
- **“Below the best public coordinates by”.** At 370, 409, 553, 635, 640 and 918 it
  equals the gain over the standing side at 8 places, so by the issue the best public
  packing there is the standing one or within $5 \times 10^{-9}$ of it.
  At 342 and 461 it is the exact gain over the author’s own #1395 certificates.
  At the other nine it implies a public packing below the standing side by
  $6.6 \times 10^{-4}$ (970) to $7.3 \times 10^{-3}$ (794). At 970 and 975 that packing
  would also be below #1362’s, by $6.58 \times 10^{-4}$ and $7.67 \times 10^{-5}$. None
  of the nine is held here: stated, not checked (F9).
- **“Above the best Kaggle score by”.** Stated, not checked (F10). As stated, a
  leaderboard team has the same side at 409 (“CUDA out of memory”) and at 461
  (“inspector gadget”) and teams have shorter ones at the other fifteen, by
  $3.3 \times 10^{-6}$ (342) to $8.0 \times 10^{-3}$ (970), without public coordinates.
  The manifest carries no claim-only score at any of the seventeen counts.
  The Kaggle scores that this issue and #1395 imply at 342 and 461 agree within
  $10^{-8}$.
- **The shipped logs.** Each of the seventeen logs under `verification/` states the
  side, the pair count, the least wall clearance, the least pair gap and the witness id
  that Route 1 found here.
  They name commit `c8d397bd` of this repository, an ancestor of the `main` reviewed,
  and Python 3.14.6 where this repository pins 3.14.7 (F21).

## Stated Credit, Parents and Licences

Everything in this section is as the issue and the source state it.
The author’s request is in the issue: “The folder gives the full credit line and licence
of every source. Please keep these credits.”

- **Parents.** The issue’s table and the README’s “Construction and credits” table name
  one to three starts per count and a short description of the change.
  The README says positions and angles were optimized again after each change, and adds:
  “A shorter side here does not change who made the starting packings.”
- **Credit lines.** `credits.csv` has 34 rows: the count, the starting packing, the
  listed author, the credit line of the source, the source and its licence.
  Many lines name several people, since the public packings were improved in turn.
- **Sources found afterwards.** The README says 370, 640 and 918 came from a search that
  combined arms from a library without logging the source of each, that the sources were
  identified by matching tilted squares with public packings, and that for one arm of
  370 no close public match was found.
- **The author’s own starts.** 342, 461, 640 and 918 use his packings of #1395, which
  are pending on `main`.
- **This project’s record copies.** 380, 759 and 973 (avazaku) and 815 (prvsiyan) are
  cited by their case pages on the project’s site.
- **Licences.** The repository’s `LICENSE` is MIT. The folder’s `notices/NOTICE.txt`
  lists the sources by licence:
  - CC BY 4.0: two Kaggle sources of goodpjw2008 and this project’s record copies.
  - Apache 2.0: notebooks of lightningv08, Kaliden Aiarys and prvsiyan.
  - CC BY-SA 4.0: a dataset of prvsiyan, from which the starting files of 746 and 794
    were read. The NOTICE says: “The certificates, witnesses and figures of 794 and 919
    in this folder are shared under CC BY-SA 4.0 for this reason.”
  - No licence file found: Donart’s 683 in `bleronbaftiu21/squares-in-squares` at commit
    `bb9d5f2a`, used in 405 and 970. The README says the region was optimized again and
    that the certificates hold only the new coordinates.
  - `credits.csv` gives CC BY 4.0 for the author’s own packings of 23 December, which
    sit in the same MIT repository.
  - `notices/Squares-Project-LICENSE.txt` is byte-identical to this repository’s
    `LICENSE`.
- **AI statement.** Under [Findings](#findings), F20.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, `sqpack.verify`’s
  separating-axis test over all pairs, and `sqpack.witness`’s reading of centre and
  basis.
- **Route 2** trusts CPython’s `int` and `Fraction` and its own 670 lines, held by 13
  self-tests and here by 85 control documents.
  It shares no code with Route 1 or with the source, and on the integer certificate no
  input file.
- **What the two share:** the Python interpreter, this reviewer and, in Route 2’s second
  run, the bytes of the `Witness/v2` file and PyYAML.
- **The measurements** read byte-identical copies of the witnesses; the receipts carry
  their SHA-256. `devtools.contraction_margin` also holds each certificate to its own
  exact wall and pair checks, a third exact reading of the seventeen new files, the
  seventeen standing files and the three earlier certificates.
  `r1418_extent.py` is this lane’s, exact, and reuses Route 2’s parser of the integer
  certificate.
- **The lineage programs** are binary64 and have no test suite.
  What checks them is the grid calibration and the author’s own 461, which they find
  whole. The addition was written after results were seen, to correct a reading the
  frozen program got wrong; it is disclosed as such.
  Nothing in the verdict rests on either.
- **Model family.** The reviewer and the stated checker of the subject are Claude
  models. The verdict rests on two programs and on receipts a reader can re-run, not on
  the reviewer’s reading.
- **Confirmation wording:** each bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producer’s programs, which were not run.
  The producer’s own logs of this repository’s verifier state the same exact figures as
  Route 1 (F21).

## Findings

Twenty-two notes, as frozen before this document was written.
None is blocking.

- **F1 (note, number system):** rational throughout, in the integer format of the #1278,
  #1318, #1369 and #1395 certificates, with $D = 10^{92}$ at four counts and $10^{20}$
  at thirteen. “Exactly certified” means an integer certificate of the rational side
  $H/D$, not a closed form.
- **F2 (note, encodings and digests):** the integer certificate and the `Witness/v2`
  file hold the same $n$ squares at all seventeen counts, and the folder’s `SHA256SUMS`
  matches 77 of 77 files.
- **F3 (note, the witness files):** all seventeen load as submitted and name
  `witness.schema.yaml`. Each carries `claim` with `coordinate_provenance: verified` and
  `method: exact-algebraic`, no `source` block, and a `certificate` block whose `replay`
  is a command of the source.
  `verified` is the schema’s word for coordinates this repository can re-derive; whether
  an imported copy keeps it is the import’s to set.
- **F4 (note, the issue’s figures):** each stated side is the exact 12-place ceiling,
  each “SquareMath value” is within $6.4 \times 10^{-15}$ of the standing side, each
  “Below SquareMath by” is the exact gain rounded at 8 places, and the README’s pair
  count is exact.
- **F5 (note, two kinds of certificate):** the four at $D = 10^{92}$ are not padded; the
  thirteen at $D = 10^{20}$ carry least pair gaps of $1.2 \times 10^{-16}$ to
  $6.1 \times 10^{-15}$, own contraction margins of $4.5 \times 10^{-15}$ to
  $2.0 \times 10^{-13}$, and a stated side up to $8.6 \times 10^{-15}$ above the
  enclosing side of the layout as placed.
  No two squares touch at any count, and the 12-place figures do not depend on the
  margin.
- **F6 (note, the standing witnesses):** the seventeen partition files match the
  receipt’s digests and pass both routes.
  No register entry is an upper bound scoped to any of the seventeen counts; `T-189`’s
  beyond-horizon sides at 342, 409 and 461 are above the partition’s.
- **F7 (note, option D against the standing witness):** `within_margin` is `false` at
  all seventeen counts; the least ratio of gain to standing margin is
  $1.4 \times 10^{6}$, at 409.
- **F8 (note, other reports at the same count):** the new side is below the author’s own
  #1395 certificates at 342 and 461, below #1369’s at 461, below the figure #1281 states
  at 461 and below the sides on record for #1362 at 970 and 975, by the exact
  differences above. `within_margin` is `false` against the three certificates read.
  #1279’s sides at 461, 759, 794 and 919 are not on record.
- **F9 (note, the public figure):** reproduced at eight counts, against the standing
  side or the author’s own #1395 certificate; at nine it implies public packings this
  repository does not hold.
- **F10 (note, the Kaggle scores):** stated and not checked; “equal” at 409 and 461 and
  shorter at fifteen counts, by the issue’s word.
- **F11 (note, identity at the same count):** no new packing pairs with the standing
  one. The new 461 pairs square for square with the author’s 461 of #1395; the new 342
  does not pair with his 342.
- **F12 (note, lineage across counts):** the tables above.
  The frozen program’s choice of symmetry hid a shared tilted region at 405, 553, 582,
  635 and 970; the addition shows it.
- **F13 (note, 582 and 736):** the sides agree after a shift of 3 to
  $9.4 \times 10^{-11}$; the two packings share a tilted region of about 43 squares and
  are not related by adding rows.
- **F14 (note, 794 and #1362’s 738):** the sides agree after a shift of 1 to
  $4.1 \times 10^{-13}$; the relation could not be measured, and the new 794 lies mostly
  inside the standing 973.
- **F15 (note, the standing coincidences):** the relations the plan noted at 970, 975
  and 409 belong to the standing packings; the new sides are below them by the whole
  gain.
- **F16 (note, soundness of derived constructions):** every count has its own
  certificate and was decided on its own file; no bound is inferred from another count.
- **F17 (note, overlaps):** 342 is in #1395; 461 in #1395, #1369, #1281 and #1279; 759,
  794 and 919 in #1279; 970 and 975 in #1362. The other ten counts are in no other entry
  from #1269 on.
- **F18 (note, credit as stated):** every packing starts from other people’s public
  packings or from the author’s own of #1395, and the author asks that the credit stay.
  The sources of 370, 640 and 918 were identified after the search, and one arm of 370
  has none. At nine of the ten counts where the issue names someone else’s packing of the
  same count, the manifest holds the standing packing under another name.
- **F19 (note, licences and notices):** MIT for the repository; sources under CC BY 4.0,
  Apache 2.0 and CC BY-SA 4.0; one source with no licence file, used in 405 and 970; the
  files of 794 and 919 stated as shared under CC BY-SA 4.0.
- **F20 (note, AI statements):** as written.
  The issue: “GPT-6.3 Astra did the work for 342, 405, 553, 582, 635, 643, 736, 759,
  794, 919, 970 and 975. Claude Opus 5.6 did the work for 370, 409, 640 and 918. Both
  found the layout of 461. Claude Opus 5.6 also checked the certificates and prepared
  the folder.” The README adds that Claude Opus 5.6 shortened 553, 635, 643, 736, 759 and
  919 by local optimization and traced the sources, all under the author’s direction.
  The commit: `Co-Authored-By: Claude Opus 5.6`. This review ran on Claude.
- **F21 (note, the source’s logs):** the seventeen logs of `packing-witness verify`
  agree with Route 1 here.
  No program of the source was opened or run.
- **F22 (note, controls and neighbours):** 85 of 85 control documents behaved as planned
  on both routes: seventeen unchanged rewritings accepted and 68 perturbed ones refused,
  among them the witness scaled down by $10^{-9}$ and two planted overlaps at every
  count. Adopting the bounds moves no neighbouring count.

## Open Questions for the Owner

This review decides none of these.
Most follow the open questions of
[yesterday’s review of #1395](review-2026-12-23-de-winter-1395-upper-bounds-14-counts.md#open-questions-for-the-owner)
as they apply here.

1. **Report order against the Kaggle scores.** The issue says shorter sides exist at
   fifteen counts without public coordinates and that a team has the same side at 409
   and 461. How the rule of 14 October applies to scores reported without coordinates,
   and what “equal” means for the order at 409 and 461.
2. **Report order against other queued reports.** How the rule applies at 461 against
   #1369, #1281 and #1279, at 970 and 975 against #1362, and at 759, 794 and 919 against
   the pointer #1279, whose sides are not on record.
3. **The author’s own #1395 at 342 and 461.** Whether the bounds of #1395 at those two
   counts are superseded before they are registered, or recorded and then improved.
4. **Credit of the starting packings’ authors.** Whom the record credits at each count:
   the author asks that the credit lines of `credits.csv` be kept.
   The named author and the manifest’s holder differ at most counts (F18), the sources
   of 370, 640 and 918 were matched afterwards, and one arm of 370 has no source.
5. **Licence acceptability.**
   - Whether the 794 and 919 files, stated as shared under CC BY-SA 4.0, may enter a
     corpus under this repository’s terms, and under what notice.
   - Whether 405 and 970 may enter it while their stated source, Donart’s 683, has no
     licence file.
   - Whether packings adapted from sources under CC BY 4.0 and Apache 2.0 may enter from
     an MIT repository, as asked for #1395.
6. **Derived and related constructions.** Whether packings that share a region and a
   fractional part across counts (582 and 736; 794 and #1362’s 738) are recorded as
   separate results or with a stated relation, and whether a bound that does follow from
   another by adding rows would be recorded separately at all.
7. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above: no count pairs with the standing packing of its own
   count; 461 pairs square for square with the author’s #1395 packing; 759, 794, 342,
   640 and 643 hold or lie inside most of a standing packing of another count.
8. **The margin of thirteen certificates.** Whether a certificate with a contraction
   margin of $10^{-14}$ to $10^{-13}$ is recorded at its stated side, and what option D
   then says of a later certificate that gains less than that.
9. **Registration and its path.** Whether and how the seventeen bounds enter the
   `n = 325..1024` partition, and in what order with the pending bounds of #1395, #1369
   and #1362.
10. **The `claim` value.** Whether an imported witness keeps
    `coordinate_provenance: verified` and the `certificate` block as the author wrote
    them (F3).
11. **The AI statement.** Which statement the record carries (F20).
12. **A tool for lineage across counts.** Whether the measurement becomes a maintained
    tool under OR-1, now used in two reviews and corrected once.
    Its choice of symmetry should count tilted squares.

## What Was Not Checked

- No program of the source was opened or run: `verify.py` and `verify_vertices.py` are
  as the author states them.
- No Kaggle data was fetched: no notebook, dataset, register version or leaderboard.
  The starting packings other than those this repository holds, the credit lines, the
  public sides and the leaderboard scores are as stated.
- The attachment of #1362 could not be fetched, so its 738, 970 and 975 were not
  compared as packings; the file #1279 names was never held.
- Donart’s repository and its licence state were not fetched.
- The figures (`.png`) were not compared with the certificates.
- No statement about optimality or priority was reviewed; the issue and the README say
  they make none.
- A commit to the source after the pinned one is not covered, nor is a comment on the
  issue after it was read.
- The comparison is with `main` at `6a8f656e9f` and the partition pinned there.
  `main` moved to `56ee56a22e` while the review ran: `result-requests.yaml` did not
  change, and `results.yaml` gained eight entries from the literature, `T-469` to
  `T-476`, none scoped above 89 squares.
  The register search gives the same result on that tree.
- Neighbour monotonicity was read from the manifest’s sides and the issue’s 12-place
  figures.
- The lower bounds of the seventeen cases were not compared with the new sides.

## What I Ran

Everything of this lane ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The
lane used about one CPU-hour, against its cap of three; the longest single computation
took 417 CPU-seconds (975 with its controls).
Up to three processes ran at once, and fewer while the machine’s load was above 3.

| Program or step | Output | CPU time |
| --- | --- | ---: |
| `r1318_exact.py --selftest` | `13/13`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `rub_run.py`, seventeen counts in seventeen processes (Route 1, Route 2 on both encodings, the standing witness on both routes, five controls) | valid on both routes with exact agreement at seventeen counts, 85 of 85 controls as expected, `ALL_OK True` seventeen times | 38 min |
| `rub_bookkeeping.py` | custody and neighbours (`out/custody.json`, `out/neighbours.json`) | under 1 s |
| `r1418_extent.py`, seventeen runs | exact extents and slack (`out/extent-nNNNN.json`) | under 10 s |
| `devtools.contraction_margin --no-routes`, 37 runs, and `devtools.measure_identity`, seventeen runs | `within_margin: false` twenty times; seventeen own margins (`out/contraction-*.json`, `out/identity-nNNNN.json`) | 10 min |
| `r1395_parent.py`, 73 runs, of which 70 wrote a receipt | `out/parent-*.json` | 7 min |
| `r1418_parent_tilted.py`, 49 runs | `out/tilted-*.json` | 3 min |
| `r1418_fractions.py`, `r1418_register_search.py` | `out/fractions.json`, `out/register-search.json` | under 10 s |
| `r1418_tables.py`, `r1418_review_tables.py` | `out/summary.json` and this document’s tables | under 1 s |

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
