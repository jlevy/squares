# Blind Stage 4 Review Plan: Seventeen Upper Bounds of Issue 1418

**Lane:** `lane-r1418` (bead `think-1zns`). **Frozen:** 2026-12-24 UTC, before any
object of the source repository was fetched and before any file of it was opened.

## 1. What Was Read Before This Freeze

- The title and body of issue 1418, filed by the account `JoostdeWinter` at
  2026-12-24T09:22:16Z, with no comment when read at 09:59Z; kept as
  `programs/issue-as-read.json`. The issue carries the label `intake` and no
  attachment.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` at
  `91e42d4063328cdf33bc66b3e1a76f2c9587a198`. Refs only; no object was fetched. The
  issue links the branch folder `seventeen_packings_dec24`, not a commit, so the pin is
  this lane's.
- This repository on `main` at `6a8f656e9f`: `AGENTS.md`; yesterday's review of issue
  1395 with its packet (README, plan, control plan, subjects, `r1395_parent.py`,
  findings digests); `rub_run.py` of the packet
  `upper-bounds-1359-1372-review-2026-12-23`; the README and the rows for 605, 738, 970
  and 975 of `SUMMARY.json` in the packet of the review of issues 1358 and 1362; a
  search of `packing/campaign/result-requests.yaml` and of
  `packing/frontier/results.yaml` for the seventeen counts.
- `manifest.json` and `_receipt.json` of the published partition
  `corpus/n-325-1024/witnesses/v1`, fetched over HTTPS (`manifest.json` SHA-256
  `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`). These are this
  repository's record, not the source.

Not read: any file of the source repository at the commit above, and any other review
of this issue. None is on `main`, on a pushed branch or in an open pull request when
checked at 09:57Z. A records lane enters the issue in `result-requests.yaml` in
parallel; this lane does not touch that file.

## 2. Claims Under Review

Seventeen packings of unit squares, each stated with its side "rounded up" at 12 places
(`D12`), in the folder `seventeen_packings_dec24` of the source. The issue's table, as
read:

| $n$ | `D12` | "SquareMath value" | "Below SquareMath by" | "Below the best public coordinates by" | "Above the best Kaggle score by" | "Starts from" |
| ---: | --- | --- | --- | --- | --- | --- |
| 342 | `18.962243983265` | `18.964300865064335` | `0.00205688` | `0.00179372` | `0.00000330` | the author's 342 in issue 1395, 380 (Sargis Khachatryan, avazaku), 381 (jazivxt) |
| 370 | `19.752844576020` | `19.75320486044569` | `0.00036028` | `0.00036028` | `0.00276887` | 370, JoeGun (jonathan1506) and goodpjw2008 (Ross Wade's hopper) |
| 405 | `20.631306590447` | `20.63394606893213` | `0.00263948` | `0.00040056` | `0.00113869` | 683, Donart (bleronbaftiu21/squares-in-squares) |
| 409 | `20.738057206721` | `20.739455513052675` | `0.00139831` | `0.00139831` | equal | 332 (alessandro daldossi) and 493 (Chris Deotte) |
| 461 | `21.927120788306` | `21.932001959586767` | `0.00488117` | `0.00141117` | equal | the author's 461 in issue 1395 and 419 (jazivxt) |
| 553 | `23.957949945649` | `23.96147529722699` | `0.00352535` | `0.00352535` | `0.00085366` | 506, samanyu1808 |
| 582 | `24.626691599796` | `24.62901910273676` | `0.00232750` | `0.00068322` | `0.00454164` | 736 (seddiktrk, jazivxt, JoeGun) and 582 (jazivxt, JoeGun) |
| 635 | `25.699799606300` | `25.70110928494377` | `0.00130968` | `0.00130968` | `0.00334204` | 913 (seddiktrk, samanyu1808) |
| 640 | `25.780790716786` | `25.784097109168574` | `0.00330639` | `0.00330639` | `0.00263840` | close to 746 (Kaliden Aiarys), 640 (nilanjansaha123, JoeGun) and the author's 542 in issue 1395 |
| 643 | `25.826270266611` | `25.829462439663573` | `0.00319217` | `0.00142430` | `0.00249109` | 643 (jazivxt, JoeGun) and 545 (jazivxt, goodpjw2008) |
| 736 | `27.626691599702` | `27.631618842448606` | `0.00492724` | `0.00068322` | `0.00322969` | 736 (seddiktrk, jazivxt, JoeGun) |
| 759 | `27.965809428794` | `27.96996092424815` | `0.00415150` | `0.00141206` | `0.00346666` | 759 (avazaku), 705 (jazivxt, JoeGun) and 815 (prvsiyan) |
| 794 | `28.671404250907` | `28.68110714118598` | `0.00970289` | `0.00242278` | `0.00451468` | 794 (alessandro daldossi, Kaliden Aiarys) and 973 (avazaku, samanyu1808) |
| 918 | `30.771144338627` | `30.771766993790227` | `0.00062266` | `0.00062266` | `0.00310156` | 918 (JoeGun), close to the author's 542 in issue 1395 |
| 919 | `30.782312773527` | `30.787417023443535` | `0.00510425` | `0.00347842` | `0.00220411` | 746 (Kaliden Aiarys, lightningv08) and 919 (jazivxt, prvsiyan) |
| 970 | `31.633924391608` | `31.634827780376487` | `0.00090339` | `0.00024462` | `0.00797756` | 683 (Donart) and 792 (jazivxt, JoeGun, alessandro daldossi) |
| 975 | `31.701723298754` | `31.70486318741104` | `0.00313989` | `0.00017786` | `0.00213258` | 913 (seddiktrk, samanyu1808) and 975 (prvsiyan, goodpjw2008, jazivxt) |

Further statements of the issue that this review checks or records:

- "The sides are also below those in #1279 (759, 794 and 919), #1362 (970 and 975),
  #1369 (461) and #1395 (342 and 461)."
- "In most cases one tilted region of each source was kept, the regions were joined,
  and upright squares filled the rest. All positions and angles were then optimized
  again."
- "At 370, 640 and 918 the search log does not name the sources, so they were worked
  out afterwards by matching the squares."
- The folder holds "an exact integer certificate and a Witness/v2 file for each count,
  two offline exact checkers and the log of a passing run of packing-witness verify at
  commit c8d397b".
- On the Kaggle per-puzzle leaderboard of 24 December two teams have the same side at
  409 and 461 and teams have shorter sides at the other 15 counts, without public
  coordinates.
- The credit lines, the licences, the search description and the AI statement ("GPT-6.3
  Astra did the work for 342, 405, 553, 582, 635, 643, 736, 759, 794, 919, 970 and 975.
  Claude Opus 5.6 did the work for 370, 409, 640 and 918. Both found the layout of 461.
  Claude Opus 5.6 also checked the certificates and prepared the folder.") are recorded
  as stated.

Three coincidences in the table, noted before the freeze as facts to explain:

- 582 and 736 have sides `24.626691599796` and `27.626691599702`: the fractional parts
  agree to nine places and the counts differ by 154.
- 794 has side `28.671404250907`, and issue 1362 gave `27.671404250907` at 738: the
  12-place figures differ by exactly 1 and the counts by 56.
- In the manifest the standing sides at 683 and 970 are `26.634827787053…` and
  `31.634827780376…`, at 913 and 975 `30.704863187688…` and `31.704863187411…`, and at
  332 and 409 `18.739455512930…` and `20.739455513052…`; the issue names 683 as a start
  of 970, 913 of 975 and 332 of 409.

## 3. Order of Work

1. Freeze this plan, `controls-plan.json` and the issue text; commit and push.
2. Clone the source with `git clone --no-checkout` into a fresh directory and extract
   the folder with `git archive` at the pinned commit into an empty directory. Nothing
   of the source is run at any point, its checkers included.
3. Read the directory listing, READMEs, credit and licence files, logs and data files
   only. The driver is `rub_run.py` and the bookkeeping program `rub_bookkeeping.py` of
   the packet `upper-bounds-1359-1372-review-2026-12-23`, the clean-room verifier
   `r1318_exact.py` of the 1318 packet, the module runner `r1278_runmod.py` of the 1278
   packet and the lineage program `r1395_parent.py` of the 1395 packet, all reused in
   place, unchanged and pinned by SHA-256. If the folder's layout or a file format
   differs from what those programs read, and the format is documented in prose or
   evident from the data, an adapter is written before any source program is opened and
   frozen with the rest; a format documented only in a program is recorded as not
   checked. Freeze `subjects.json`, any adapter, the two small programs of section 4
   (`r1418_extent.py`, `r1418_fractions.py`) and the self-test receipt with digests;
   commit and push before any program of the source is opened. No program of the source
   is needed for the verdict and the lane does not plan to open any.
4. Run both routes, the controls, the standing comparison and the measurements. Freeze
   receipts and findings; commit.
5. Write the review document, the packet README, and the `document-map.yaml` and
   `SYNOPSIS.md` rows.

## 4. What Is Decided or Measured, per Count

- **Pin.** Repository, commit, path, byte length and SHA-256 of each integer
  certificate and of each `Witness/v2` file, the licence and credit files found, and the
  AI-assistance statement as written.
- **Number system.** Whether the coordinates are rational, algebraic or decimal, read
  from the data, and what "exactly certified" means in the files: which object the two
  routes decide and whether every square is exactly a unit square.
- **Route 1.** `sqpack.witness.load_yaml`, `validate_witness_document` against this
  repository's schema, then `exact_verify(rational_backend="gmp")` over all pairs, on
  the `Witness/v2` data as submitted.
- **Route 2.** `r1318_exact.decide` on the integer certificate, which it parses itself,
  and again on the `Witness/v2` data.
- **Agreement.** The two routes must agree exactly on the count, the side, the least
  wall clearance and the least pair gap. The issue's `D12` must be the exact 12-place
  ceiling of the side; a difference is a finding, and the bound proved is the exact
  side.
- **Padding and slack.** The least pair gap and least wall clearance; the certificate's
  own exact contraction margin by `devtools.contraction_margin`; and, by
  `r1418_extent.py` in exact rationals on the integer certificate, the least and
  greatest corner coordinate along each axis, so that the stated side is compared with
  the least axis-parallel square that encloses the layout as placed (the greater of the
  two extents). A stated side above that enclosing side is slack and is reported with
  its size; the bound proved is the stated side either way.
- **Controls.** As `controls-plan.json`, the five of yesterday's reviews: both routes
  must accept the unchanged rewriting and refuse each perturbed document, at every
  count. One process per count under a limit of 20 CPU-minutes; a count whose process
  hits the limit is run again without controls and its controls are recorded as not
  run.
- **Standing value.** The file `n-NNNN.yaml` of the partition, held to the digest its
  `_receipt.json` lists and decided on both routes; holder and source from
  `manifest.json`. The search before this freeze found no entry of
  `packing/frontier/results.yaml` scoped to any of the seventeen counts, and the
  beyond-horizon sides of `T-189` at 342, 409 and 461, each compared exactly with the
  partition's. The exact gain is the standing side less the new side, as a fraction.
  The issue's "SquareMath value" and "Below SquareMath by" columns are compared with
  them.
- **Option D (`think-b0w5`).** `devtools.contraction_margin --no-routes`, the standing
  witness against the new one, on exact sides: `within_margin` true is a restatement,
  false a result beyond the standing packing's first-contact floor.
- **Other reports at the same count.** Found by the search of `result-requests.yaml`
  before this freeze. For each, who is lower and by how much, exactly where both sides
  are exact:
  - 342 and 461 against the author's own certificates of issue 1395
    (`fourteen_packings_dec23/witnesses/n342.yaml`, SHA-256
    `14f2675691f80d10a9df6489561efd086aaaa1738717e32364cc6116cd771771`, and
    `n461.yaml`, `38af4b83392cdf0d16ddb8e71a6188e614f0a331e63b406869718faf99507d5b`, as
    yesterday's review pinned them), read from the source repository at the commit this
    lane pins if the blobs have those digests, else at
    `8ae6f7c627e5500e59639b306dc732707f4129f7`: exact gain, option D and identity.
  - 461 against the certificate of issue 1369 (`cubres/unit-square-certificates` at
    `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`, `witnesses/n0461.yaml`, SHA-256
    `7fb2b9efa534e5ecd289d5ad85fc1dff32d83d86e183eb5f765dbba2aa38de72`): exact gain,
    option D and identity. Against the pointer of issue 1281, which states
    `21.931327946212` at 461 for a public dataset: the difference of the stated
    figures.
  - 970 and 975 against the packings of issue 1362 (`Squares-43/witnesses/n-0970.yaml`,
    SHA-256 `d07c5f185919f93b24f3d67044ad0a60468a57a7b5d1ff397ee38da536a05132`, and
    `n-0975.yaml`, `29e28dbe47d851d9d5a23743d40575fab6450b43c104160c0fa4dd38faa8d4d3`,
    in the attachment `Squares-43.1.zip`, archive SHA-256
    `b015227c6d9c19e180219beadac7bd3466141762b951e0018bdda63e514be92d`), if the
    attachment can be fetched in one attempt and matches the digests; otherwise the
    gains are computed from the exact sides yesterday's review of issue 1362 recorded
    and option D and identity against them are recorded as not measured. No other route
    to the attachment is tried.
  - 461, 759, 794 and 919 are in the list of the pointer issue 1279, whose sides are in
    files this repository never held: not compared.
  - Earlier registered or queued sides at any of the seventeen counts that a search of
    the two registers finds are compared as numbers.
- **Identity, same count.** `devtools.measure_identity` of each new packing against the
  standing one, and against each earlier certificate read above, with the pairing under
  the box's eight symmetries as the tool reports it. Whether a count is a new
  arrangement or a refinement stays the owner's.
- **Lineage across counts ("Starts from") and containment.** `r1395_parent.py`,
  unchanged, to the definition frozen in the 1395 plan; it is binary64 and decides
  nothing. It is run:
  - new against new: the new 582 in the new 736;
  - new against the author's 1395 certificates: 342 against his 342, 461 against his
    461, and 640 and 918 against his 542 (`fourteen_packings_dec23/witnesses/n542.yaml`,
    SHA-256 `e63a3e89f9f277d6f8d202d86e2ae16805a08b913165889a4343d0e9b8776be9`);
  - the new 794 against the 738 of issue 1362 (`Squares-43/witnesses/n-0738.yaml`,
    SHA-256 `1b9806065091c635eaa901d6293954b409f936a1ddc05bfc5427966fdc1e7082`) if the
    attachment is fetched, and against the partition's standing 738 either way;
  - every count against the partition's standing witness at each count the "Starts
    from" column names (332, 370, 380, 381, 419, 493, 506, 545, 582, 640, 643, 683, 705,
    736, 746, 759, 792, 794, 815, 913, 918, 919, 973, 975), with the manifest's holder
    beside the author the issue names. The manifest's holder is not the named author at
    most of them, and whether a standing file is the version the author started from is
    not known and is not claimed. A standing file the program cannot read (the standing
    493 is an algebraic witness) is recorded as not measured;
  - two calibrations per start, as in the 1395 review: the integer grid of the start's
    count in a box of the start's side, and the standing witness of the nearest other
    count named anywhere in the column.
  A start that `main` neither holds nor pins is recorded as not measured.
- **The coincidences.** Exactly, from the certified sides: $S_{736} - S_{582} - 3$ and
  $S_{794} - 1 - S_{738}$ with $S_{738}$ the exact side yesterday's review recorded for
  issue 1362, and the same differences for 970 and 683, 975 and 913, 409 and 332 against
  the standing sides. `r1418_fractions.py` lists, for each new side, every count of the
  manifest and every side recorded by the reviews of issues 1362, 1369, 1390 and 1395
  whose fractional part is within $10^{-6}$ of the new side's. The lineage rows above
  say whether a smaller packing is found whole in the larger one. Whether a packing
  built by adding rows and columns to another is sound is decided by the two exact
  routes on the file itself and by nothing else; whether such a packing is recorded
  separately is the owner's.
- **The issue's other columns.** "Below the best public coordinates by" is checked
  where `main` records the side of a public packing at the count: the standing side and
  the sides of issues 1362, 1369 and 1395. "Above the best Kaggle score by" is checked
  where the manifest carries a claim-only Kaggle score. Everything else in those two
  columns is recorded as stated and not checked. No Kaggle data is fetched.
- **The shipped log.** A log of `packing-witness verify` is data: its figures are
  compared with Route 1's, and the commit it names is looked up in this repository.
- **Neighbours.** Whether a new side moves a neighbouring count, from the manifest's
  sides and the new sides, among them the pairs 918 and 919, 640 and 643, 405 and 409.
- **Overlaps.** The seventeen counts in the entries of `result-requests.yaml` on `main`
  and in the reviews on `main`: values and dates as facts. The report-order rule is the
  owner's to apply.

## 5. Budget and Stops

Three CPU-hours for the lane, no single computation past 20 CPU-minutes, at most one
core while the machine's load is above 3; a count that hits the stop is recorded
undecided. No registry, witness, request or watch file is edited, nothing is registered
and nothing is adopted. Credit of the starting packings' authors, report order against
unpublished Kaggle scores and against other queued reports, licence, registration, kind,
adoption and whether packings derived by adding rows are recorded separately are listed
as owner questions and not decided.
