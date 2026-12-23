# Upper Bounds at 28 Counts in Issues #1359, #1365, #1366, #1367, #1369, #1370, #1371 and #1372: Stage 4 Verification

**Date:** 2026-12-23 UTC. **Subject:** eight open issues, none with a comment when read,
that together report 28 packings of unit squares, one per count, each below this
repository’s standing side.

| Issue | Filed by (GitHub account) | Filed (UTC) | Counts | Source folder |
| --- | --- | --- | --- | --- |
| [#1359](https://github.com/jlevy/squares/issues/1359) | `JoostdeWinter` | 2026-12-21T08:51:18Z | 548, 693 | `kaggle_level_dec21/` |
| [#1365](https://github.com/jlevy/squares/issues/1365) | `JoostdeWinter641` | 2026-12-22T06:24:35Z | 593, 735, 924, 925 | `kaggle_level_dec22/` |
| [#1366](https://github.com/jlevy/squares/issues/1366) | `JoostdeWinter641` | 2026-12-22T06:32:35Z | 464, 509, 817 | `n464_n509_n817/` |
| [#1367](https://github.com/jlevy/squares/issues/1367) | `JoostdeWinter` | 2026-12-22T08:42:01Z | 861 | `n861/` |
| [#1369](https://github.com/jlevy/squares/issues/1369) | `cubres` | 2026-12-22T15:19:23Z | 461, 636, 653, 762, 799, 801, 806, 812, 860, 866, 904, 911, 912, 923, 986 | the whole repository |
| [#1370](https://github.com/jlevy/squares/issues/1370) | `JoostdeWinter` | 2026-12-22T17:21:29Z | 862 | `n862/` |
| [#1371](https://github.com/jlevy/squares/issues/1371) | `JoostdeWinter` | 2026-12-22T18:16:25Z | 932 | `n932/` |
| [#1372](https://github.com/jlevy/squares/issues/1372) | `JoostdeWinter` | 2026-12-22T21:06:22Z | 110 | `n110/` |

Two source repositories back them:

- **Seven issues, 13 counts:**
  [JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/c2621e8b51b328610b5322ca800105b0b1b5cdc6)
  at commit `c2621e8b51b328610b5322ca800105b0b1b5cdc6`, the head of `main` when read.
  The issues link the branch, not a commit; the pin is this lane’s. Root `LICENSE`: MIT,
  “Copyright (c) 2026 Joost de Winter”, 1,072 bytes, SHA-256
  `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a`, the file earlier
  reviews of this repository pinned.
- **Issue #1369, 15 counts:**
  [cubres/unit-square-certificates](https://github.com/cubres/unit-square-certificates/tree/d0551b8ae0ff71aa44204c25301cb3b13e2f30d6)
  at commit `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`, the commit the issue names and
  the repository’s only one.
  Root `LICENSE`: the Apache License 2.0, 11,176 bytes, SHA-256
  `0b3d8737f539569ff18bcd2f691ba202f039de9dbb1222172d79a7aac8bad659`.

**`JoostdeWinter641` is a different account name from `JoostdeWinter`.** Issues #1365
and #1366 came from the first, and their files are in the second’s repository; #1365
calls the #1278 packing, which `JoostdeWinter` filed, “my packing”.
This review records those facts and does not decide whether the accounts are one person
(owner question 2).

All 168 extracted files (114 and 54) are pinned by byte length and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/upper-bounds-1359-1372-review-2026-12-23/out/custody.json).
Every `SHA256SUMS` file matches the files it lists: 104 of 104 in the eight folders of
the first source and 53 of 53 in the second.
The digests of each witness and each integer certificate are under
[Pins](#pins-of-the-witnesses).

**Reviewed at:** `main` at `08087d5372`, the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`manifest.json` SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`), and for 110 the
house witness
[`packing/witnesses/known-best/n-110.yaml`](../../../packing/witnesses/known-best/n-110.yaml).

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 verification lane `lane-rub` (bead `think-zgzp`). Seven of the eight issues
say a Claude model did all or part of the work (finding F11), so this reviewer shares a
system family with most of the subjects.
The lane froze its plan and controls (`7704a26700`) before fetching any object of either
source, then its driver (`c166cde760`) before opening any program of a source, and it
opened none. Programs, digests and receipts are in
[`packing/resources/web/upper-bounds-1359-1372-review-2026-12-23/`](../../../packing/resources/web/upper-bounds-1359-1372-review-2026-12-23/README.md).
The shape of this report is that of the
[review of #1318](review-2026-12-17-de-winter-1318-n544-n581-n902-upper.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Authors

**Verdict: all 28 packings are valid, and each proves the upper bound its issue
states.** Two exact routes decided every count: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals on the `Witness/v2` file,
and the clean-room `Fraction` verifier of the #1318 packet on the integer certificate
and again on the `Witness/v2` file.
They agree exactly on the side, the least wall clearance and the least pair gap at every
count, and each issue’s 12-place figure is the exact ceiling of the certified side.

| Issue | $n$ | Exact certified side $S_n$ | Route 1 | Route 2 | Standing side on `main` | Exact gain | Option D: `within_margin` |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| #1359 | 548 | `23.8707932433280947091` | pass | pass | `23.8714463976743509` | `0.0006531543462561909` | `false` |
| #1359 | 693 | `26.7925443833665721982` | pass | pass | `26.7931986825442968` | `0.0006542991777246018` | `false` |
| #1365 | 593 | `24.815407554091671674158664204834` | pass | pass | `24.817557428952407` | `0.002149874860735325841335795166` | `false` |
| #1365 | 735 | `27.59604311663166991989831454596` | pass | pass | `27.6002422853147094` | `0.00419916868303948010168545404` | `false` |
| #1365 | 924 | `30.841618468928553729189658909089` | pass | pass | `30.8476584662329695` | `0.006039997304415770810341090911` | `false` |
| #1365 | 925 | `30.854303993128409373082019770204` | pass | pass | `30.8603747387696648` | `0.006070745641255426917980229796` | `false` |
| #1366 | 464 | `21.976800836197911319413020884952240778545912883` | pass | pass | `21.9798424061003788` | `0.003041569902467480586979115047759221454087117` | `false` |
| #1366 | 509 | `22.985368650717579449711349033508734665946282089` | pass | pass | `22.9874080350843191` | `0.002039384366739650288650966491265334053717911` | `false` |
| #1366 | 817 | `28.983614747964335672525774452174896127257780538` | pass | pass | `28.9838072562247225` | `0.000192508260386827474225547825103872742219462` | `false` |
| #1367 | 861 | `29.795414630710345830384583608889328433193681504` | pass | pass | `29.7961308770260458` | `0.000716246315699969615416391110671566806318496` | `false` |
| #1369 | 461 | `21.930562608128060020362682` | pass | pass | `21.9320019595867676` | `0.001439351458707579637318` | `false` |
| #1369 | 636 | `25.727251868561561669513853` | pass | pass | algebraic | enclosed | derived |
| #1369 | 653 | `25.97848611295581845603891` | pass | pass | `25.9793000733211055` | `0.00081396036528704396109` | `false` |
| #1369 | 762 | `27.996091747008558488561942` | pass | pass | `28` | `0.003908252991441511438058` | `false` |
| #1369 | 799 | `28.753897829463771597986253` | pass | pass | `28.7538987606938707` | `0.000000931230099102013747` | `false` |
| #1369 | 801 | `28.778968181869450779805921` | pass | pass | `28.7811365227581061` | `0.002168340888655320194079` | `false` |
| #1369 | 806 | `28.841212606011889098690282` | pass | pass | `28.8476303467306568` | `0.006417740718767701309718` | `false` |
| #1369 | 812 | `28.917539686329382275554472` | pass | pass | `28.9192199974748348` | `0.001680311145452524445528` | `false` |
| #1369 | 860 | `29.788369482697641291754899` | pass | pass | `29.7938180012007406` | `0.005448518503099308245101` | `false` |
| #1369 | 866 | `29.866004552862919970543989` | pass | pass | `29.8708286933986328` | `0.004824140535712829456011` | `false` |
| #1369 | 904 | `30.550277584100118515437266` | pass | pass | `30.551907492202697` | `0.001629908102578484562734` | `false` |
| #1369 | 911 | `30.661172113761926183618135` | pass | pass | `30.6703905168559044` | `0.009218403093978216381865` | `false` |
| #1369 | 912 | `30.687510516319134062707649` | pass | pass | `30.6919010970524541` | `0.004390580733320037292351` | `false` |
| #1369 | 923 | `30.829085339784050039968809` | pass | pass | `30.8359470317753471` | `0.006861691991297060031191` | `false` |
| #1369 | 986 | `31.841110341742391532687845` | pass | pass | `31.8474971835643386` | `0.006386841821947067312155` | `false` |
| #1370 | 862 | `29.812086455882719257138391104869` | pass | pass | `29.8220752533909221` | `0.009988797508202842861608895131` | `false` |
| #1371 | 932 | `30.932447667952996243179806464459` | pass | pass | `30.9344615410661307` | `0.002013873113134456820193535541` | `false` |
| #1372 | 110 | `10.99456612750232205437187488` | pass | pass | `10.9967833966315916395027784339902398445398`… | `0.00221726912926958513090355399023984453989872042677`… | `false` |

Every side and every gain in the table is an exact terminating decimal, except at 110,
where the standing side is a fraction with a 661-digit numerator and its decimal and the
gain are cut at the places shown, and at 636, where the standing side is the algebraic
number $13 + 9\sqrt{2}$ and the gain is enclosed
([The Standing Witness at 636](#the-standing-witness-at-636)). “Option D” is the owner’s
rule `think-b0w5`: `false` means the new side is below the standing packing shrunk to
first contact, so the count is not a restatement of the standing certificate.

Things for the authors to know:

- **Your witness files load here as submitted (F3).** All 28 pass this repository’s
  loader and schema unchanged.
- **Your two encodings hold the same packing** at every count, square for square and in
  the same corner order (F2).
- **Your programs were neither read nor run.** The brief of this lane was to run nothing
  from a source, so `verify.py`, `verify_vertices.py`, `check_witnesses.py` and
  `check.py` and the logs beside them are not checked.
- **No Kaggle data was fetched.** Parents, public sides and leaderboard scores are as
  you state them.

Sixteen findings, all notes; none blocking.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by both routes, which share
no code. *Measured* means computed by a maintained repository tool that decides padding
or identity and nothing about validity.
*Not checked* means read in an issue or a source and not checked.

| Claim | Status | Result |
| --- | --- | --- |
| Each file is a packing of $n$ unit squares in a square of side $S_n$, at 28 counts | verified here | true on both routes at all 28, with 0 disagreements between the two pair predicates of Route 2 |
| Each side “rounded up” at 12 places | verified here | true: each is the exact 12-place ceiling of $S_n$ |
| Each side is below the SquareMath value | verified here | true against the standing witness of each count; exact gains in the summary table |
| None is the standing packing with its padding removed | measured at 27 counts, derived at 636 | `within_margin: false` at 27 counts; at 636 the standing packing has touching pairs, so its margin is 0 |
| Relation of each packing to the standing arrangement | measured at 27 counts | under [Identity](#standing-holders-padding-option-d-and-identity); kind is not decided here |
| “Below the best public coordinates by …”, “Shortest public coordinates before” | not checked | no Kaggle file or database was fetched |
| The parent packing of each count and its licence | not checked | recorded as stated under [Stated Parents and Licences](#stated-parents-and-licences) |
| Leaderboard ties and the teams named | not checked | no leaderboard was fetched |
| The authors’ offline checkers and their logs of `packing-witness verify` | not checked | nothing of a source was run and no program was opened |
| #1369: nine of the fifteen packings are in a public Kaggle notebook, six are not | not checked | no notebook was fetched |
| The AI-assistance statements | not checked | recorded as written (F11) |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the eight issues, `git ls-remote` of both
  sources (refs only), this repository’s review of #1318 with its packet, the head of
  the review of #1332, the decision bead `think-b0w5`, and the partition’s
  `manifest.json` and `_receipt.json`. Of the clean-room verifier `r1318_exact.py` it
  had read the docstring and the function list.
- **Then** both sources were cloned with `--no-checkout` and the folders were extracted
  with `git archive` into empty directories.
  Listings, READMEs, notices and data files were read.
  The driver `rub_run.py` and the bookkeeping program were written, dry-run on count
  110, and frozen with the verifier’s digest.
- **Then** the frozen programs decided the files and the maintained tools measured them.
  Every Python process that read a source file ran with `-I`.
- **No program of either source was opened or run**, and no attachment and no Kaggle
  data was fetched. None of the eight issues carries an attachment.
- **Deviations from the frozen plan** are listed in
  [`frozen/findings.txt`](../../../packing/resources/web/upper-bounds-1359-1372-review-2026-12-23/frozen/findings.txt).
  The ones that bear on a reader’s trust:
  - The clean-room verifier is reused, not written for this review.
    It was frozen on 17 December before that review opened its source’s programs, and it
    shares no code with `sqpack` or with either source.
  - The standing witness at 636 is algebraic.
    Route 2 reads rational files only and `devtools.contraction_margin` refuses it, so
    it was decided by Route 1 alone, and a short program written after the freeze,
    `rub_n636_standing.py`, encloses the gain.
  - `rub_tables.py`, which prints this document’s tables from the receipts, was written
    after the freeze. It decides nothing.
  - The machine was shared with other lanes and heavily loaded.
    The last three counts (812, 923, 986) were run in separate processes of the same
    frozen driver so the lane would end sooner; the seconds in the receipts are wall
    time under that load and are not a measure of the checkers.
- **Not done.** No registry, witness, `result-requests.yaml` or `intake-watch.yaml` was
  edited, nothing was registered and nothing was adopted.

## Pins of the Witnesses

Paths are relative to each source’s root at the pinned commit: #1369’s in
`cubres/unit-square-certificates`, the others in `JoostdeWinter/square-packing`.

| Issue | $n$ | `Witness/v2` file | Bytes | SHA-256 | Integer certificate | Bytes | SHA-256 |
| ---: | ---: | --- | ---: | --- | --- | ---: | --- |
| #1359 | 548 | `kaggle_level_dec21/n548/witnesses/n548-basis.yaml` | 109,975 | `e2c1f1951cbf168976af4b10ed281ccb7a669f5e6116c2e654389cf2673697f0` | `kaggle_level_dec21/n548/certificates/n548.pin` | 28,523 | `500954b93cde9b1e17bd92d91bf51855b9dbdca9de21fa6c364acc970a86dc51` |
| #1359 | 693 | `kaggle_level_dec21/n693/witnesses/n693-basis.yaml` | 130,409 | `a9cd923b4ead3c23b2886e365483a3f00abb2fdbcef1e1dbb47ff0a730fea1b7` | `kaggle_level_dec21/n693/certificates/n693.pin` | 34,930 | `f909f3455a19f08b31841a1ff7a25352c7ce9cee71151c6e3d7ae2439fba696c` |
| #1365 | 593 | `kaggle_level_dec22/witnesses/n593-basis.yaml` | 154,717 | `94929c6fae1836f83d4bc678435ebdd2110eee831ec9c5f394052b66ee5e8300` | `kaggle_level_dec22/certificates/n593.pin` | 45,320 | `aa9c8c74459b72a3a97602b693769440a2a501ec895b3d75d730553da4534e28` |
| #1365 | 735 | `kaggle_level_dec22/witnesses/n735-basis.yaml` | 163,649 | `76e82bf88c1aea89a6939ebccc664a98672a07bd40f99e5d34381f6b5be62aed` | `kaggle_level_dec22/certificates/n735.pin` | 52,841 | `a4aa6835459ffd57661eebcf4585d108224b063cf8c5ad5e536ea27cf0f74881` |
| #1365 | 924 | `kaggle_level_dec22/witnesses/n924-basis.yaml` | 243,528 | `38e7a6f0a69071ed6a7c08e3e2683930f8f90a74ae52c6a43e76a0b2e576eb0c` | `kaggle_level_dec22/certificates/n924.pin` | 70,264 | `3bf096c2f2bc839b275748f5f3fe47bef977c58058adf45acbee78458a204b4d` |
| #1365 | 925 | `kaggle_level_dec22/witnesses/n925-basis.yaml` | 241,750 | `0dddd04d35eff5dbde73e202512c09ea0ba3890c66d7ad476c1ed47d1be55beb` | `kaggle_level_dec22/certificates/n925.pin` | 70,592 | `270bc9216290062e34b713424f7ead48beb9d65e041cbc54bc406a386f146d4d` |
| #1366 | 464 | `n464_n509_n817/witnesses/n464.yaml` | 181,853 | `7d9359068401dd84d74c2390efafecdf2ed37ce047daab75eee46723e1b3c46b` | `n464_n509_n817/certificates/n464.pin` | 53,321 | `6c38dabf854d1a98e108fe33a5d88eeecb7eca3fc64e9fdbd12c0a62c3ed5ced` |
| #1366 | 509 | `n464_n509_n817/witnesses/n509.yaml` | 195,311 | `88cffe2ac6355fbbe03478ef8aad6fea35af125d41cdbf1221d7ea2cacadb279` | `n464_n509_n817/certificates/n509.pin` | 58,454 | `7c0501cade72769cde03e338ca544916bef625b57fe4fc2766c33bf7b8ddfc3e` |
| #1366 | 817 | `n464_n509_n817/witnesses/n817.yaml` | 304,046 | `c9a2000373aa43c031256f6daaf71ddff6571f953105f364e7b07f29254db3c5` | `n464_n509_n817/certificates/n817.pin` | 92,767 | `4e3c723110610bb5f41c0fb906325e9ca25cb3a8c703f6469ace3c2f03283882` |
| #1367 | 861 | `n861/n861.yaml` | 287,338 | `bfcf50691bbf0ae1f91024e881622e76764abf916a909409f4ecff78b906bfdc` | `n861/n861.pin` | 93,904 | `c59ebd2dae7ae45d1327b178674ce933971fd4dc81a05d0f1f4166dd3857b9ac` |
| #1369 | 461 | `witnesses/n0461.yaml` | 149,708 | `7fb2b9efa534e5ecd289d5ad85fc1dff32d83d86e183eb5f765dbba2aa38de72` | `certificates/n0461.pin` | 32,052 | `043a6e57400f188e4a617b6e56c568a4ff066b80e27ea35921dd707f9e1807ac` |
| #1369 | 636 | `witnesses/n0636.yaml` | 220,368 | `268cf93ed233e7c9d15c65e203430dde1c3a83c470ee9aeba06998aa9aade865` | `certificates/n0636.pin` | 44,430 | `95c83c547c7af00951f1174b9e21d32c63530b2dac9dcba9b427746b3457e7fd` |
| #1369 | 653 | `witnesses/n0653.yaml` | 224,047 | `2d4634058e87a4df1f22fafa80e05d6fb0b5149a2dd36ad22dafe283422bf9d6` | `certificates/n0653.pin` | 44,967 | `cf70627fe859ffe6696e8047f12635c3ee2a6f5ed6969ede0623d8324ebe7411` |
| #1369 | 762 | `witnesses/n0762.yaml` | 254,089 | `4d010a2d8d53847b5caeef03c03d3a4be48eb54410fe709397a22276b7f5ab44` | `certificates/n0762.pin` | 52,398 | `3841db318b6ae11c503c00c9db6f385e7e87de6c9e4925510d742526d3e00516` |
| #1369 | 799 | `witnesses/n0799.yaml` | 268,037 | `382a3a8b4153a386312085abfe74c2539dbc5c7fd9f2834045e34fbcd99c02bb` | `certificates/n0799.pin` | 55,808 | `5dcef3526c38ff93ac7c5a9fd6436e5386f571298bd10ce06d8f49d0c71b80cb` |
| #1369 | 801 | `witnesses/n0801.yaml` | 279,094 | `c77406424efbd6707c85af9272241541d765fba7e372f6dd3a4c9b8002a91107` | `certificates/n0801.pin` | 54,568 | `ceb451e8fbde3e89fe5fc39a4cd9d56547b9424d1ccb63a6f0588d9a0cadc5dc` |
| #1369 | 806 | `witnesses/n0806.yaml` | 283,163 | `9df76db7c9d4df2a5af94c7b05c6e5c4e0848f04423267d24ecca56800cdf72c` | `certificates/n0806.pin` | 55,921 | `087d6ed0469b233583e413f8ab0011f1c13f9fac1e1e438fea61556cdebc6e7f` |
| #1369 | 812 | `witnesses/n0812.yaml` | 283,684 | `980482ae73815cfdb06249b5cfb3a96c510416cc913a4be5cecf435e01046eba` | `certificates/n0812.pin` | 56,758 | `deba2db009ca03478505104c96854322ca65bd0f30916a52b664a9a8abd7701e` |
| #1369 | 860 | `witnesses/n0860.yaml` | 301,714 | `d7b1bff94ec109bb5ead6304d3d8e1ffe01eed23d3113848c1617d90fa162264` | `certificates/n0860.pin` | 58,541 | `e4a1b3d152b43fe626445d6e187fcbc27d8f535f6a69f13d92947dd6a590b1ae` |
| #1369 | 866 | `witnesses/n0866.yaml` | 302,255 | `1035687a1d7cdab5c1cb89d91a0f0e3bf3dd903ca876a69be3bb2aed95d430c9` | `certificates/n0866.pin` | 59,951 | `42b1eecd687b0478b56a47d1139f09921b9c5dd59d3b7aa1552cb90a13e23ee0` |
| #1369 | 904 | `witnesses/n0904.yaml` | 318,930 | `ffb74a5dd5e0ddb321a35f5bf89281c8d40631542e30b4b461ce4d24c2843fcb` | `certificates/n0904.pin` | 64,019 | `7cec17a5913ca6f279fd7919374d534534e1965bd85c9eda461dd37b389e402d` |
| #1369 | 911 | `witnesses/n0911.yaml` | 318,822 | `49963f56c292919c78d8f8165678f604b911bc90de41e4cb34f45e485b89ca0c` | `certificates/n0911.pin` | 62,864 | `17c8f9f81a36f6a7c1f10a45159a610ac74f2e860ee73c1d4b1c621d2d00709a` |
| #1369 | 912 | `witnesses/n0912.yaml` | 319,801 | `d8ac44557583f7d5ea5ea390e1da56ceb93d1f03aa4b8289fc24851f7202ed09` | `certificates/n0912.pin` | 63,755 | `21e6453f03ea04002b58f0f8272a3f9f49183550d76b03e0dabf06ad4dc14ff3` |
| #1369 | 923 | `witnesses/n0923.yaml` | 316,335 | `ab9bd071e8e6fbd1b3b19b3a619df8a7fde52a8f0b2996a16a7301fb265710b9` | `certificates/n0923.pin` | 63,168 | `b796427a1ba26f1026dabc6f887affd56f68b5e5e74b50725dc80f99876278b4` |
| #1369 | 986 | `witnesses/n0986.yaml` | 345,612 | `e74f1776cf1b5a120fab2dcfe2350a5b3d6e70d889bfe7ab8ceff82815e983f0` | `certificates/n0986.pin` | 67,830 | `81528a7a6d7e1adf37fa479c1714c9d19f2ad077389ee0a3ea33a12ee9bd4503` |
| #1370 | 862 | `n862/n862.yaml` | 223,633 | `85f3feb51650d434560cd32ffd3a8f0507d4e2b5ce441cad8e9a2f82a1c453d6` | `n862/n862.pin` | 65,095 | `1b2e46e568a9abcc42701cfb1f5f1ecfa24104401f9852be3ddbf2462cc292c1` |
| #1371 | 932 | `n932/n932.yaml` | 264,192 | `713cdecdb9d8b52f3431f0d6608ae2dc72844181292465f42d0a9655e48b012e` | `n932/n932.pin` | 74,041 | `543f4217ae6b0d1406d010ce1e86023857797d959e6306cca5572d9f2d80be72` |
| #1372 | 110 | `n110/n110.yaml` | 28,708 | `d1520ecf171d3a46804a3caa854f0a391fd079656893fd35ed6903e2fbd5ece2` | `n110/n110.pin` | 7,653 | `3648d8cf35c457f049db30822623f8784a8d237124ae762dcf666c120ff6adef` |

The folders of the first source were last changed by commits `bbd21c9`
(`kaggle_level_dec21/`, 21 December), `4d8c219` (`kaggle_level_dec22/`), `c14a9b1`
(`n464_n509_n817/`), `5e64fda` (`n861/`), `56464fc` (`n862/`), `0272b77` (`n932/`) and
`c2621e8` (`n110/`), the last six on 22 December.

## Exact Verification

### The Number System of the Certificates

All 28 certificates are rational; none uses an algebraic number (F1).

- **The integer certificate** (`.pin`) has a first line `n H D` and one row `x y t` per
  square, in both sources.
  The container is $[0, H/D]^2$, a square has centre $(x/D, y/D)$, and its edge
  direction is $((D^2 - t^2)/(D^2 + t^2),\ 2Dt/(D^2 + t^2))$, so $t/D$ is the tangent of
  half the rotation angle.
  That direction has length exactly 1 for every integer $t$, so every square is exactly
  a unit square and nothing is scaled.
  This is the format of the #1318 certificates, which is why that packet’s verifier
  reads it unchanged.
- **The denominator** $D$ is $10^{19}$ at 548 and 693, $10^{26}$ at 110, $10^{30}$ at
  593, 735, 862, 924, 925 and 932, $10^{45}$ at 464, 509, 817 and 861, and $10^{24}$ at
  all 15 counts of #1369.
- **The `Witness/v2` file** is block YAML in the `center-basis` representation, with
  rational strings.

### Route 1: This Repository’s Verifier

Each `Witness/v2` file was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The driver validates each document as if it sat beside this repository’s schema, so no
file of a source could supply one.
#1369’s repository ships a `witnesses/witness.schema.yaml` of its own; it was not used.

### Route 2: Clean-Room Verifier

[`r1318_exact.py`](../../../packing/resources/web/de-winter-1318-review-2026-12-17/programs/r1318_exact.py)
(SHA-256 `41bc8cff6ec1eda4b107881ce3ea68dec14ecd058e2b1b0e6208ee8ac5f55e03`) imports the
Python standard library only and decides in `int` and `fractions.Fraction`. It was run
twice per count:

- **On the integer certificate**, which it parses itself.
  Here Route 2 shares neither an input file nor a parser with Route 1.
- **On the `Witness/v2` file**, parsed with PyYAML and handed over as a mapping, since
  the files are block YAML and not JSON.

It checks the count and the ids, that every square is exactly a unit square, and that
every corner lies in $[0, S_n]^2$. Every pair is decided: by the centre distance alone
when its square is at least 8, and otherwise by the separating-axis test (Method A),
with exact polygon clipping (Method B) deciding again every pair whose bounding boxes
meet. Its 13 synthetic self-tests pass (`out/selftest.json`).

### Results of Both Routes

| $n$ | Pairs tested | Touching pairs | Corner coordinates on a wall | Least wall clearance | Least pair gap | Method A/B disagreements | Issue’s side is the exact 12-place ceiling | Controls as expected |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 548 | 149,878 | 0 | 136 | 0 | $4.239 \times 10^{-19}$ | 0 | yes | 5 of 5 |
| 693 | 239,778 | 0 | 152 | 0 | $3.887 \times 10^{-19}$ | 0 | yes | 5 of 5 |
| 593 | 175,528 | 0 | 58 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 735 | 269,745 | 0 | 84 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 924 | 426,426 | 0 | 110 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 925 | 427,350 | 0 | 82 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 464 | 107,416 | 0 | 0 | $5.000 \times 10^{-41}$ | $1.000 \times 10^{-40}$ | 0 | yes | 5 of 5 |
| 509 | 129,286 | 0 | 0 | $5.000 \times 10^{-35}$ | $9.895 \times 10^{-35}$ | 0 | yes | 5 of 5 |
| 817 | 333,336 | 0 | 0 | $5.000 \times 10^{-35}$ | $9.817 \times 10^{-35}$ | 0 | yes | 5 of 5 |
| 861 | 370,230 | 0 | 0 | $5.000 \times 10^{-37}$ | $9.688 \times 10^{-37}$ | 0 | yes | 5 of 5 |
| 461 | 106,030 | 0 | 8 | 0 | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 636 | 201,930 | 0 | 0 | $1.001 \times 10^{-35}$ | $1.000 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 653 | 212,878 | 0 | 0 | $8.922 \times 10^{-36}$ | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 762 | 289,941 | 0 | 18 | 0 | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 799 | 318,801 | 0 | 0 | $5.077 \times 10^{-34}$ | $9.998 \times 10^{-13}$ | 0 | yes | 5 of 5 |
| 801 | 320,400 | 0 | 0 | $3.846 \times 10^{-29}$ | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 806 | 324,415 | 0 | 0 | $2.048 \times 10^{-30}$ | $9.997 \times 10^{-13}$ | 0 | yes | 5 of 5 |
| 812 | 329,266 | 0 | 0 | $4.455 \times 10^{-29}$ | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 860 | 369,370 | 0 | 0 | $4.388 \times 10^{-29}$ | $9.999 \times 10^{-13}$ | 0 | yes | 5 of 5 |
| 866 | 374,545 | 0 | 0 | $8.749 \times 10^{-31}$ | $9.999 \times 10^{-13}$ | 0 | yes | 5 of 5 |
| 904 | 408,156 | 0 | 0 | $8.307 \times 10^{-29}$ | $1.000 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 911 | 414,505 | 0 | 0 | $7.716 \times 10^{-30}$ | $1.000 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 912 | 415,416 | 0 | 0 | $1.222 \times 10^{-28}$ | $1.000 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 923 | 425,503 | 0 | 0 | $6.121 \times 10^{-32}$ | $1.001 \times 10^{-12}$ | 0 | yes | 5 of 5 |
| 986 | 485,605 | 0 | 0 | $6.383 \times 10^{-29}$ | $9.994 \times 10^{-13}$ | 0 | yes | 5 of 5 |
| 862 | 371,091 | 0 | 94 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 932 | 433,846 | 0 | 66 | 0 | $1.000 \times 10^{-20}$ | 0 | yes | 5 of 5 |
| 110 | 5,995 | 0 | 62 | 0 | $2.788 \times 10^{-17}$ | 0 | yes | 5 of 5 |

At every count Route 2 returns the same result from both encodings, the two encodings
give the same four corners for every square in file order, and Route 2’s side, least
wall clearance and least pair gap equal Route 1’s as exact rationals
(`out/route1-sqpack-nNNNN.json`, `out/route2-cleanroom-nNNNN.json`).

No two squares touch in any of the 28 packings (F5):

- **The thirteen packings of the first source** have least pair gaps from
  $1.0 \times 10^{-40}$ to $2.8 \times 10^{-17}$. Nine touch their walls; 464, 509, 817
  and 861 clear them by $5 \times 10^{-41}$ to $5 \times 10^{-35}$.
- **The fifteen packings of #1369** keep every pair about $10^{-12}$ apart; 461 and 762
  touch their walls and the other thirteen clear them by $9 \times 10^{-36}$ to
  $1.2 \times 10^{-28}$. Its README says each certificate rounds a floating-point
  packing at 24 decimals and takes the side from the rounded squares.
  The bound proved is $S_n$ as certified; about $10^{-12}$ of each side is padding.

## Controls

Five whole documents per count, each written as a `corners` `Witness/v2` file in JSON
and decided by both routes (`out/controls-nNNNN.json`):

| Control | Perturbation | Expected | Result at 28 counts |
| --- | --- | --- | --- |
| `K0_unchanged_corners` | the subject rewritten as corners, unchanged | both accept | both accept, 28 of 28 |
| `K1_tightest_pair_overlap` | planted overlap: one square of the tightest pair moved toward the other by the gap plus $10^{-30}$ | both refuse | both refuse, 28 of 28 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | both refuse | both refuse, 28 of 28 |
| `K4_duplicate_square` | planted overlap: the last square given the first square’s corners | both refuse | both refuse, 28 of 28 |
| `K5_scale_1e-9` | the witness scaled down by $10^{-9}$: every centre and the side multiplied by $1 - 10^{-9}$, each square kept an exact unit square | both refuse | both refuse, 28 of 28 |

`K0` shows that a refusal of `K1` to `K5` comes from the perturbation and not from the
rewriting. `K5` is refused exactly when a packing’s own uniform contraction margin is
below $10^{-9}$ of its side, so no certificate here carries that much padding.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The 27 standing files were fetched over HTTPS and
matched the SHA-256 the partition’s `_receipt.json` lists.
Twenty-six were verified here on both routes before their sides were used; the one at
636 is algebraic and was verified on Route 1 alone
(`out/standing-comparison-nNNNN.json`). `packing/frontier/results.yaml` holds no entry
above 324, so none of those 27 counts has a `T-` id.
None of the eight issues has an intake row on `main`.

**110 is in the $n \le 324$ register.** Its house is `T-174`, PingYou Ltd’s certificate
of pull request 574 (registered 14 October 2026), a refinement of the packing the case
record credits to Francisco Couzo, improved by Evan Daniel and PingYou Ltd.
The house witness is `W-known-best-n110`, with side $10.9967833966315916396\ldots$ and
both verified and reported upper lanes at that value; both routes accept it here.
The new side is below it by $0.002217269129\ldots$. Under the house rule a validated
result smaller than a case’s house is adopted in an intake pass; that is not done here.

### Standing Holders, Padding (Option D) and Identity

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
| 548 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $5.032 \times 10^{-10}$ | $6.532 \times 10^{-4}$ | $1.298 \times 10^{6}$ | `false` | yes | 10 | 125 | 0.700558 |
| 693 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $5.675 \times 10^{-10}$ | $6.543 \times 10^{-4}$ | $1.153 \times 10^{6}$ | `false` | yes | 4 | 110 | 0.244978 |
| 593 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $4.883 \times 10^{-12}$ | $2.150 \times 10^{-3}$ | $4.403 \times 10^{8}$ | `false` | yes | 21 | 163 | 0.50971 |
| 735 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $5.851 \times 10^{-10}$ | $4.199 \times 10^{-3}$ | $7.176 \times 10^{6}$ | `false` | no | 125 | 200 | 0.907533 |
| 924 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.040 \times 10^{-12}$ | $6.040 \times 10^{-3}$ | $1.000 \times 10^{9}$ | `false` | no | 331 | 404 | 1.12803 |
| 925 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $6.570 \times 10^{-10}$ | $6.071 \times 10^{-3}$ | $9.240 \times 10^{6}$ | `false` | no | 260 | 493 | 1.21287 |
| 464 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $2.421 \times 10^{-9}$ | $3.042 \times 10^{-3}$ | $1.256 \times 10^{6}$ | `false` | no | 281 | 326 | 1.14656 |
| 509 | areebbb | Kaggle competition notebook, 2026-11-23 | $4.603 \times 10^{-12}$ | $2.039 \times 10^{-3}$ | $4.430 \times 10^{8}$ | `false` | no | 310 | 372 | 1.15826 |
| 817 | avazaku | Kaggle competition notebook, 2026-12-01 | $5.647 \times 10^{-12}$ | $1.925 \times 10^{-4}$ | $3.409 \times 10^{7}$ | `false` | yes | 5 | 49 | 0.144958 |
| 861 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $6.337 \times 10^{-10}$ | $7.162 \times 10^{-4}$ | $1.130 \times 10^{6}$ | `false` | no | 282 | 375 | 1.06309 |
| 461 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.051 \times 10^{-9}$ | $1.439 \times 10^{-3}$ | $1.370 \times 10^{6}$ | `false` | no | 122 | 234 | 1.45092 |
| 636 | Frits Göbel | Göbel Göbel square construction (devtools.goebel_construction), 1979 | — | — | — | — | — | — | — | — |
| 653 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $5.188 \times 10^{-12}$ | $8.140 \times 10^{-4}$ | $1.569 \times 10^{8}$ | `false` | no | 138 | 240 | 1.08952 |
| 762 | Canonical integer square grid | Integer square grid (row-major-y-up), no date | 0 | $3.908 \times 10^{-3}$ | — | `false` | no | 369 | 385 | 1.41415 |
| 799 | areebbb | Kaggle competition notebook, 2026-11-23 | $5.773 \times 10^{-12}$ | $9.312 \times 10^{-7}$ | $1.613 \times 10^{5}$ | `false` | yes | 37 | 162 | 0.562148 |
| 801 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.395 \times 10^{-9}$ | $2.168 \times 10^{-3}$ | $1.555 \times 10^{6}$ | `false` | no | 319 | 402 | 1.08318 |
| 806 | areebbb | Kaggle competition notebook, 2026-11-23 | $8.512 \times 10^{-12}$ | $6.418 \times 10^{-3}$ | $7.540 \times 10^{8}$ | `false` | no | 316 | 428 | 1.0634 |
| 812 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $2.342 \times 10^{-10}$ | $1.680 \times 10^{-3}$ | $7.176 \times 10^{6}$ | `false` | yes | 40 | 193 | 0.595628 |
| 860 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.264 \times 10^{-12}$ | $5.449 \times 10^{-3}$ | $8.699 \times 10^{8}$ | `false` | no | 356 | 488 | 1.26658 |
| 866 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $5.956 \times 10^{-12}$ | $4.824 \times 10^{-3}$ | $8.100 \times 10^{8}$ | `false` | no | 143 | 341 | 1.1865 |
| 904 | avazaku | Kaggle competition notebook, 2026-12-01 | $1.518 \times 10^{-11}$ | $1.630 \times 10^{-3}$ | $1.074 \times 10^{8}$ | `false` | no | 309 | 678 | 0.553333 |
| 911 | areebbb | Kaggle competition notebook, 2026-11-23 | $6.082 \times 10^{-12}$ | $9.218 \times 10^{-3}$ | $1.516 \times 10^{9}$ | `false` | yes | 19 | 794 | 0.441742 |
| 912 | malyshevdanil | Kaggle competition notebook, 2026-11-24 | $6.087 \times 10^{-12}$ | $4.391 \times 10^{-3}$ | $7.214 \times 10^{8}$ | `false` | no | 348 | 445 | 1.19073 |
| 923 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $6.033 \times 10^{-12}$ | $6.862 \times 10^{-3}$ | $1.137 \times 10^{9}$ | `false` | no | 189 | 431 | 1.0887 |
| 986 | Sergio Fernández Rubio (GeiserX) | GeiserX/squares-in-squares (data/submission-best.csv.gz, Kaggle ref 58514241), 2026-11-18 | $1.549 \times 10^{-9}$ | $6.387 \times 10^{-3}$ | $4.124 \times 10^{6}$ | `false` | no | 206 | 501 | 1.13832 |
| 862 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $5.793 \times 10^{-12}$ | $9.989 \times 10^{-3}$ | $1.724 \times 10^{9}$ | `false` | no | 343 | 838 | 1.07049 |
| 932 | malyshevdanil | Kaggle competition notebook, 2026-11-29 | $6.050 \times 10^{-12}$ | $2.014 \times 10^{-3}$ | $3.329 \times 10^{8}$ | `false` | yes | 27 | 191 | 0.444223 |
| 110 | — | —, no date | 0 | $2.217 \times 10^{-3}$ | — | `false` | no | 33 | 51 | 0.870224 |

- **Option D:** `within_margin` is `false` at all 27 counts the tool measured.
  The smallest ratio of gain to standing margin is $1.6 \times 10^{5}$, at 799, where
  the gain itself is $9.3 \times 10^{-7}$. None of the 27 is the standing packing with
  its padding removed.
- **Eight packings pair with the standing arrangement** square for square under a
  symmetry of the box: 548, 593, 693, 799, 812, 817, 911 and 932. In each a minority of
  squares moves beyond 0.1 (4 to 40), so these keep most of the standing arrangement and
  change part of it.
- **The other nineteen measured counts do not pair** with the standing packing under any
  symmetry, 110 among them, where 33 of 110 squares move beyond 0.1. At 762 the standing
  packing is the $28 \times 28$ grid.

### The Standing Witness at 636

The standing witness at 636 is Frits Göbel’s 1979 construction as built by
`devtools.goebel_construction`, with side $13 + 9\sqrt{2} = 25.7279220613578554\ldots$
over $\mathbb{Q}(\sqrt{2})$. Route 1 accepts it, with 2,250 touching pairs
(`out/standing-n0636-algebraic.json`). The new side is the rational
`25.727251868561561669513853`, and the gain lies between two rationals that agree to 38
places, `0.00067019279629376970134551788728270712`. The contraction tool reads rational
witnesses only. A packing with a touching pair has contraction margin 0, because
shrinking the centre difference of a touching pair makes the two squares overlap; so the
standing floor is the standing side, and the new side is below it.
That is a derivation by this lane and not a receipt of the tool.
`devtools.measure_identity` was not run at 636 for the same reason.

### Neighbouring Counts

Against the manifest’s standing sides, no count below one of the 27 has a standing side
above the new side at that count, and no count above has one below it
(`out/neighbours.json`). The new sides at adjacent counts among the 28 increase with
$n$: 860, 861, 862; 911, 912; 923, 924, 925. Adopting these bounds would by itself move
no neighbouring count.

## Overlaps With Other Reports

Facts as read; the report-order rule is the owner’s to apply.

- **No count appears in two of the eight issues.**
- **735** is also in [#1278](https://github.com/jlevy/squares/issues/1278), filed by
  `JoostdeWinter` on 2026-12-16T08:13:30Z with `27.598709869299`. Its triage is pending
  on `main`. #1365 (22 December) states `27.596043116632` and asks that it be used for
  735\.
- **912** is in #1278 with `30.687995153017` (16 December) and among the 43 counts of
  the pointer [#1362](https://github.com/jlevy/squares/issues/1362)
  (2026-12-21T12:50:07Z), whose archive is an attachment and was not fetched; #1369
  reads #1362’s side as `30.687609589453`. #1369 (22 December) certifies
  `30.687510516320`.
- **911** is in [#1281](https://github.com/jlevy/squares/issues/1281)
  (2026-12-16T08:23:30Z) as a “light refinement” at `30.661201381834`, and among the 183
  counts of the pointer [#1279](https://github.com/jlevy/squares/issues/1279)
  (2026-12-16T08:16:38Z); #1369 reads the best open report as `30.661172209175` and
  certifies `30.661172113762`, below it by $9.5 \times 10^{-8}$.
- **762, 801 and 861** are among the 43 counts of #1362. #1369 reads #1362’s sides as
  `27.999312454409` and `28.780132790271` and certifies `27.996091747009` and
  `28.778968181870`. #1367 says #1362 already lists 861 and certifies `29.795414630711`.
- **Nineteen counts are among the 183 of #1279** (16 December): 461, 464, 509, 548, 593,
  653, 693, 806, 812, 860, 862, 866, 904, 911, 923, 924, 925, 932 and 986. #1279’s sides
  are in an attached file that was not fetched.
- **636, 799 and 817** are in none of #1278, #1279, #1281, #1358 and #1362, and neither
  is 110. [#1358](https://github.com/jlevy/squares/issues/1358) covers 934, 982 and 993
  only.
- **A smaller side without coordinates is listed at 762.** #1369 says the site carries a
  reported side `27.995547022329` from Kaggle’s leaderboard, below its certificate, so
  its certificate improves the verified bound only.
- **Nothing on `main` already improves any of the 28 counts**: each standing side is the
  partition’s, or at 110 the house’s.

## Stated Parents and Licences

Facts as read in the issues, the READMEs, the `notices/` files and #1369’s
`credits.csv`. None was checked against a source packing, and none is a decision about
credit.

| $n$ | Issue | Parent the author names | Licence the author states for it |
| ---: | ---: | --- | --- |
| 548 | #1359 | goodpjw2008’s Union Register v234; the register credits Malyshev Danil and dennis6886, contact polishing by goodpjw2008 | CC BY 4.0 |
| 693 | #1359 | goodpjw2008’s Union Register v234; credits jazivxt, JoeGun (jonathan1506) and venkateshwar jambula, polishing by goodpjw2008 | CC BY 4.0 |
| 593 | #1365 | prvsiyan’s A Square Deal, with a piece of JoeGun’s public 335-square packing | Apache 2.0; CC BY 4.0 for the piece |
| 735 | #1365 | the #1278 packing of the same repository, with the end pattern of JoeGun’s public 534-square packing | CC BY 4.0 for the end pattern |
| 924 | #1365 | goodpjw2008’s Union and Register Packings | CC BY 4.0 |
| 925 | #1365 | cosmorin’s public packing, through the same dataset | CC BY 4.0 |
| 464, 509 | #1366 | no parent packing: pinwheels “in the style of Evan Daniel’s packings” | MIT for Evan Daniel’s code and atlas |
| 817 | #1366 | prvsiyan’s A Square Deal; its credit line names JoeGun, avazaku and Ross Wade | Apache 2.0 |
| 861 | #1367 | cosmorin’s public packing, upstream jazivxt | CC BY 4.0 |
| 862 | #1370 | alessandrodaldossi’s public packing (A Few Hints from 1000 Square Packings, 10 December 2026) | CC BY 4.0 |
| 932 | #1371 | akibshaikh07’s public packing | Apache 2.0 |
| 110 | #1372 | the public 156-square packing found by Doğa Özden and improved by Mishapolk, two layers of squares removed in each direction | Apache 2.0, as the database lists it |
| 461, 636, 653, 762, 799, 801, 806, 812, 860, 866, 904, 923, 986 | #1369 | jazivxt’s notebook Boxed In Sub | Apache 2.0 |
| 911 | #1369 | akibshaikh07’s notebook | Apache 2.0 |
| 912 | #1369 | avazaku’s notebook | Apache 2.0 |

- **Where the first source read its parents.** The parents at 593, 817, 861, 862, 924,
  925, 932 and 110 were read from Cosm0rder’s Squares in Squares Database (version 41 of
  21 December 2026 where a version is given), which the notices say names the source,
  author and licence of each count.
  Those at 548 and 693 were read from the Kaggle dataset directly.
- **#1369’s parents are notebooks, not first finders.** Its README says the author of a
  source notebook is not always the first finder of a layout, and `credits.csv` quotes
  an earlier credit line for 13 of the 15 counts.
  It asks that those credits be kept and gives the credit name “prvsiyan (Kaggle)”; the
  issue was filed by the account `cubres` (owner question 2).
- **How much is new.** The authors say most of the gain below the standing side is the
  public authors’ work at 548, 693, 924, 925, 862 and 932 and at all 15 counts of #1369,
  whose stated gains over the public coordinates run from $1.6 \times 10^{-8}$ to
  $1.5 \times 10^{-3}$. Those figures were not checked.
- **Kaggle scores.** Every issue of the first source says its side is level with the
  per-puzzle leaderboard, that a team reached the score earlier with coordinates that
  are not public, and that it claims no priority.
  All but #1370 and #1371 name the team.
  #1369 says shorter sides have been submitted on Kaggle at all 15 of its counts.
- **Licences found in the folders:** the root licences above; this repository’s
  `LICENSE` as `notices/Squares-Project-LICENSE.txt`; the Apache License 2.0 text in
  every folder but `n861/` and `n862/`; Evan Daniel’s MIT licence at 548, 693 and in
  `n464_n509_n817/`; and in #1369’s repository `upstream-notices-goodpjw2008.txt`. No
  folder holds a CC BY 4.0 text; the notices link it.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2`, PyYAML’s parser, `sqpack.verify`’s
  separating-axis test over all pairs, and `sqpack.witness`’s reading of centre and
  basis.
- **Route 2** trusts CPython’s `int` and `Fraction` and its own 670 lines, held by 13
  self-tests and here by 140 control documents.
  It shares no code with Route 1 or with a source, and on the integer certificate no
  input file.
- **What the two share:** the Python interpreter, this reviewer and, in Route 2’s second
  run, the bytes of the `Witness/v2` file and PyYAML.
- **The measurements** read byte-identical copies of the witnesses; the receipts carry
  their SHA-256. `devtools.contraction_margin` also holds each certificate to its own
  exact wall and pair checks, a third exact reading of 27 new and 27 standing files.
- **Confirmation wording:** each bound is independently re-implemented on Route 2 and
  reproduced with this repository’s verifier on Route 1. It is not reproduced with the
  producers’ programs, which were not run.

## Findings

Sixteen notes, as frozen before this document was written.
None is blocking.

- **F1 (note, number system):** rational throughout.
  Both sources use the integer format of the #1318 certificates, `n H D` and `x y t`
  with $\tan(\theta/2) = t/D$, so every square is exactly unit and nothing is scaled.
  $D$ runs from $10^{19}$ to $10^{45}$.
- **F2 (note, encodings and digests):** the integer certificate and the `Witness/v2`
  file hold the same packing at all 28 counts, and every `SHA256SUMS` listing matches
  (104 and 53 files).
- **F3 (note, the witness files):** all 28 load as submitted.
  Each carries `claim` with `coordinate_provenance: verified` and
  `method: exact-algebraic`. `verified` is the schema’s word for coordinates this
  repository can re-derive; whether an imported copy keeps it is the import’s to set.
  The six files of `kaggle_level_dec21/` and `kaggle_level_dec22/` name no schema in
  their `softschema` block.
  The two of `kaggle_level_dec21/` carry a `source` block whose `url` is the Kaggle
  dataset of the parent packing, not the folder.
- **F4 (note, the issues’ figures):** each stated side is the exact 12-place ceiling of
  the certified side. The “SquareMath value” columns were not compared digit for digit;
  the exact gains in this review come from the standing witnesses.
- **F5 (note, slack in the certificates):** no two squares touch in any of the 28. The
  first source’s least pair gaps run from $1.0 \times 10^{-40}$ to
  $2.8 \times 10^{-17}$; #1369’s are about $10^{-12}$ at all 15 counts, the padding its
  rounding leaves. Nine packings of the first source and #1369’s at 461 and 762 touch
  their walls.
- **F6 (note, the standing witnesses):** the 27 partition files match the digests of the
  partition’s receipt.
  Twenty-six pass both routes; the one at 636 is algebraic over $\mathbb{Q}(\sqrt{2})$
  and passes Route 1, the only route here that reads it.
  At 110 the house `T-174` passes both.
- **F7 (note, option D):** `within_margin` is `false` at the 27 counts the tool
  measured; the least ratio of gain to standing margin is $1.6 \times 10^{5}$, at 799.
  At 636 the standing packing has 2,250 touching pairs, so its margin is 0 and the new
  side is below its floor; that step is this lane’s derivation.
- **F8 (note, identity):** eight packings pair square for square with the standing
  arrangement under a symmetry (548, 593, 693, 799, 812, 817, 911, 932), with 4 to 40
  squares moved beyond 0.1. Nineteen do not.
  636 was not measured.
- **F9 (note, the smallest gain):** at 799 the gain over the standing side is
  $9.31 \times 10^{-7}$, the issue’s figure.
  It is $1.6 \times 10^{5}$ standing margins, and the certificate’s own padding is about
  $10^{-12}$.
- **F10 (note, overlaps):** no count is in two of the eight issues.
  735 and 912 are in #1278, 911 in #1281, 762, 801, 861 and 912 in the pointer #1362,
  and nineteen counts in the pointer #1279; each of those reports is earlier and, where
  a side was readable here, larger.
  Nothing on `main` already improves any of the 28.
- **F11 (note, AI statements):** as written.
  #1359: “GPT-6.3 Astra did the work”; the commit that added its folder carries
  `Co-Authored-By: Claude Opus 5.5`. #1365, #1367, #1370, #1371 and #1372: “Claude Opus
  5.6 did the work”, with “the shared-angle idea came from Joost de Winter” in #1370 and
  #1371. #1366: “GPT-6.3 Astra and Claude Opus 5.6 did the work”.
  The six later commits of that source carry no trailer.
  #1369: “Claude (Anthropic) did the search and the certificates under human direction”,
  with part of the linear-programming code by GPT-6.3 Astra (OpenAI); its commit carries
  `Co-Authored-By: Claude Code`. This review ran on Claude.
- **F12 (note, accounts and names):** #1365 and #1366 were filed by `JoostdeWinter641`,
  the other five issues of that source by `JoostdeWinter`. #1369 was filed by `cubres`
  and asks for the credit name “prvsiyan (Kaggle)”. Neither identity was checked.
- **F13 (note, controls):** 140 of 140 control documents behaved as planned on both
  routes: 28 unchanged rewritings accepted, 112 perturbed ones refused, among them the
  witness scaled down by $10^{-9}$ and two planted overlaps at every count.
- **F14 (note, neighbours):** adopting the bounds moves no neighbouring count.
- **F15 (note, what was not run):** no program of a source was opened or run, by this
  lane’s brief. The authors’ checkers and logs are unverified statements, and so are the
  parents, the public sides and the leaderboard scores.
- **F16 (note, the 762 bound):** #1369 says the site lists a smaller reported side at
  762 without coordinates, so its certificate improves the verified lane only.
  The standing verified witness is the $28 \times 28$ grid.

## Open Questions for the Owner

This review decides none of these.

1. **Attribution at each count.** Whom the record credits where an author names a public
   parent and says most of the gain is the parent’s: the parents and the people their
   collections credit, beside the holder the manifest records, and for #1369 the earlier
   credit lines of `credits.csv`. The authors ask that these credits be kept.
2. **Accounts and names.** Whether `JoostdeWinter641` (#1365, #1366) is recorded as
   Joost de Winter, and whether the account `cubres` is credited as “prvsiyan (Kaggle)”
   as #1369 asks. prvsiyan is also the author the first source names as a parent at 593
   and 817.
3. **Licence acceptability.** Whether packings adapted from Kaggle notebooks and
   datasets stated as Apache 2.0 or CC BY 4.0 may enter the corpus from repositories
   under MIT and Apache 2.0, and under what notice.
4. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above: eight counts keep most of the standing arrangement.
5. **Report order.** How the rule of 14 October applies at 735, 911 and 912 against
   #1278 and #1281, and at 762, 801, 861, 912 and the nineteen counts of #1279 against
   the pointers, whose sides were not fetched here.
6. **The Kaggle scores.** Whether and how the record notes that leaderboard teams posted
   level or shorter scores earlier with no public coordinates, and at 762 the smaller
   reported side the site already lists.
7. **Registration and its path.** Whether and how 27 bounds enter the `n = 325..1024`
   partition, and whether 110 is adopted as the house at that count under the house
   rule, with the regularization a house change brings.
8. **Padded certificates.** Whether #1369’s fifteen certificates, which keep every pair
   about $10^{-12}$ apart, are recorded as they are.
   Under option D a later certificate of the same packing within that margin would be a
   restatement.
9. **The `claim` value.** Whether an imported witness keeps
   `coordinate_provenance: verified` and the `source` and `certificate` blocks as the
   authors wrote them (F3).
10. **The AI statement.** Which statement the record carries where the issue, the README
    and the commit trailer differ (F11).

## What Was Not Checked

- No program of either source was opened or run: the offline checkers, the witness
  comparison scripts and the logs of the authors’ runs of this repository’s verifier are
  as the authors state them.
- No Kaggle data was fetched: no dataset, notebook, leaderboard or database.
  Parents, public sides, leaderboard scores and the teams named are as stated.
- The attachments of #1279 and #1362 were not fetched, so the sides those pointers give
  at the overlapping counts are as #1369 and #1367 read them.
- The figures (`.png`), `scores.csv`, `bounds.csv` and `credits.csv` were not compared
  with the certificates; `credits.csv` was read for the parents only.
- `devtools.contraction_margin` and `devtools.measure_identity` were not run at 636,
  where the standing witness is algebraic.
- No statement about optimality was reviewed; the issues make none.
- A commit to either source after the pinned ones is not covered, nor is a comment on an
  issue after it was read.
- The comparison is with `main` at `08087d5372` and the partition pinned there.
- Neighbour monotonicity was read from the manifest’s sides and the issues’ 12-place
  figures.
- The lower bounds of the 28 cases were not compared with the new sides.

## What I Ran

Everything of this lane ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The
lane used about 100 CPU-minutes, against its cap of three CPU-hours; no single
computation ran past 30 minutes.

| Program or step | Output | CPU time |
| --- | --- | ---: |
| `r1318_exact.py --selftest` | `13/13`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `rub_run.py`, 28 counts in nine processes (Route 1, Route 2 on both encodings, the standing witness on both routes, five controls) | valid on both routes with exact agreement at 28 counts, 140 of 140 controls as expected; the driver’s exit flag is false only at 636, where Route 2 refuses the algebraic standing file | about 85 minutes |
| `rub_bookkeeping.py` | custody and neighbours (`out/custody.json`, `out/neighbours.json`) | under 10 s |
| `devtools.contraction_margin --no-routes`, 27 counts | `within_margin: false` 27 times (`out/contraction-nNNNN.json`) | about 12 minutes with the next row |
| `devtools.measure_identity`, 27 counts | `out/identity-nNNNN.json` | included above |
| `rub_n636_standing.py` | Route 1 on the algebraic standing witness; the enclosed gain (`out/standing-n0636-algebraic.json`) | about 1 minute |
| `rub_tables.py` | `out/summary.json` and this document’s tables | under 1 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the sources’ files.
An import lane can reuse the receipts, `out/summary.json` and the digests in
`out/custody.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
