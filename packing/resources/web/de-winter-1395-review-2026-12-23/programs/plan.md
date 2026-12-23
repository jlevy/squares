# Blind Stage 4 Review Plan: Fourteen Upper Bounds of Issue 1395

**Lane:** `lane-r1395` (bead `think-2gxj`). **Frozen:** 2026-12-23 UTC, before any
object of the source repository was fetched and before any file of it was opened.

## 1. What Was Read Before This Freeze

- The title, body and one comment of issue 1395, filed by the account `JoostdeWinter`
  at 2026-12-23T16:57:28Z; kept as `programs/issue-as-read.json`. The comment is the
  project's acknowledgement of 17:01:31Z and reports nothing. The issue carries the
  label `intake` and no attachment.
- `git ls-remote` of `https://github.com/JoostdeWinter/square-packing`: `main` at
  `8ae6f7c627e5500e59639b306dc732707f4129f7`. Refs only; no object was fetched. The
  issue links the branch folder `fourteen_packings_dec23`, not a commit, so the pin is
  this lane's.
- This repository on `main` at `84f21d8a2d`: `AGENTS.md`; the reviews of issues 1359 to
  1372 and of issue 1390 of today with their packets (README, plan, control plan,
  `rub_run.py`, `rub_bookkeeping.py`, `r1390_tables.py`, findings); the summary table of
  today's review of issues 1358 and 1362 and the row for 605 of its `SUMMARY.json`; the
  custody and Route 1 receipts of the review of issue 1278 for counts 556 and 999; the
  Route 1 receipt of this morning's review for the 461 certificate of issue 1369; the
  docstrings of `devtools/contraction_margin.py` and `devtools/measure_identity.py`; the
  entries of `packing/campaign/result-requests.yaml` for issues 1278 and 1279; a search
  of `packing/frontier/results.yaml` for the fourteen counts and the headlines of
  `T-460` to `T-468`.
- `manifest.json` and `_receipt.json` of the published partition
  `corpus/n-325-1024/witnesses/v1`, fetched over HTTPS (`manifest.json` SHA-256
  `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`). These are this
  repository's record, not the source.

Not read: any file of the source repository at any commit, and any other review of this
issue. None is on `main`, on a pushed branch or in an open pull request when checked at
17:37Z; pull request 1394 is a records lane's and holds no review.

## 2. Claims Under Review

Fourteen packings of unit squares, each stated with its side "rounded up" at 12 places
(`D12`), in the folder `fourteen_packings_dec23` of the source. The issue's table, as
read:

| $n$ | `D12` | "SquareMath value" | "Below SquareMath by" | "Below the best public coordinates by" | "Above the best Kaggle score by" | "Starts from" |
| ---: | --- | --- | --- | --- | --- | --- |
| 342 | `18.964037704964` | `18.96430086506434` | `0.00026316` | `0.00026188` | `0.00179702` | 342, prvsiyan |
| 371 | `19.773882395792` | `19.77630338354189` | `0.00242099` | `0.00036387` | `0.00684980` | the author's 411 in the same table |
| 411 | `20.774170851754` | `20.77630338359189` | `0.00213253` | `0.00213253` | `0.00057586` | parts of 454 (Sergio Fernández Rubio, GeiserX), 453 (lightningv08) and 542 (samanyu1808) |
| 417 | `20.893937590489` | `20.89714304482199` | `0.00320545` | `0.00316106` | `0.00382990` | 377, windnict |
| 461 | `21.928531958759` | `21.93200195958677` | `0.00347000` | `0.00203064` | `0.00141117` | 419, jazivxt |
| 462 | `21.945792127433` | `21.94797234414137` | `0.00218022` | `0.00209456` | `0.00136103` | 419, jazivxt |
| 542 | `23.775215989681` | `23.77839975753503` | `0.00318377` | `0.00107204` | `0.00224631` | 495, JoeGun (jonathan1506) |
| 605 | `24.999659985713` | `25` | `0.00034001` | `0.00017753` | `0.00053405` | the author's 556 in issue 1278 |
| 644 | `25.840013067589` | `25.84607118718484` | `0.00605812` | `0.00011064` | `0.00004146` | 697, Sargis Khachatryan (avazaku) |
| 761 | `27.989020776184` | `27.99034517220304` | `0.00132440` | `0.00042022` | `0.00060995` | 706, jazivxt |
| 868 | `29.890822455157` | `29.89118559885845` | `0.00036314` | `0.00036232` | `0.00006638` | 810, goodpjw2008 (Ross Wade's hopper) |
| 903 | `30.531702460814` | `30.53316928205097` | `0.00146682` | `0.00143549` | `0.00217560` | 627, samanyu1808 |
| 989 | `31.874982822594` | `31.88117708504399` | `0.00619426` | `0.00084500` | `0.00273996` | parts of 808 (areebbb), 866 (goodpjw2008, Ross Wade's hopper) and 755 (lightningv08) |
| 999 | `31.992688923495` | `31.99504316271262` | `0.00235424` | `0.00109516` | `0.00100596` | 877, goodpjw2008 (Ross Wade's hopper) |

Further statements of the issue that this review checks or records:

- "The sides are also below those in #1278 (999), #1279 (417, 461, 462, 542, 644, 761,
  868 and 903), #1362 (605) and #1369 (461)."
- The results at 342, 605, 644 and 868 "lie close to the public packings of the same
  count".
- The folder holds "an exact integer certificate and a Witness/v2 file for each count,
  two offline exact checkers and the log of a passing run of packing-witness verify at
  commit 2d55be2".
- On the Kaggle leaderboard of 23 December teams have shorter sides at all 14 counts
  without public coordinates; at 605 SquareMath already lists that score as reported.
- The credit lines, the licences, the search description and the AI statement ("GPT-6.3
  Astra did the work. Claude Opus 5.6 checked the certificates and prepared the
  folder.") are recorded as stated.

## 3. Order of Work

1. Freeze this plan, `controls-plan.json` and the issue text; commit and push.
2. Clone the source with `git clone --no-checkout` into a fresh directory and extract
   the folder with `git archive` at the pinned commit into an empty directory. Nothing
   of the source is run at any point, its checkers included.
3. Read the directory listing, READMEs, credit and licence files, logs and data files
   only. The driver is `rub_run.py` and the bookkeeping program `rub_bookkeeping.py` of
   the packet `upper-bounds-1359-1372-review-2026-12-23`, the clean-room verifier
   `r1318_exact.py` of the 1318 packet and the module runner `r1278_runmod.py` of the
   1278 packet, all reused in place, unchanged and pinned by SHA-256. If the folder's
   layout or a file format differs from what those programs read, and the format is
   documented in prose or evident from the data, an adapter is written before any source
   program is opened and frozen with the rest; a format documented only in a program is
   recorded as not checked. Freeze `subjects.json`, any adapter, the cross-count
   measuring program of section 4 and the self-test receipt with digests; commit and
   push before any program of the source is opened. No program of the source is needed
   for the verdict and the lane does not plan to open any.
4. Run both routes, the controls, the standing comparison and the measurements. Freeze
   receipts and findings; commit.
5. Write the review document, the packet README, and the `document-map.yaml` and
   `SYNOPSIS.md` rows.

## 4. What Is Decided or Measured, per Count

- **Pin.** Repository, commit, path, byte length and SHA-256 of each integer
  certificate and of each `Witness/v2` file, the licence and credit files found, and the
  AI-assistance statement as written.
- **Route 1.** `sqpack.witness.load_yaml`, `validate_witness_document` against this
  repository's schema, then `exact_verify(rational_backend="gmp")` over all pairs, on
  the `Witness/v2` data as submitted.
- **Route 2.** `r1318_exact.decide` on the integer certificate, which it parses itself,
  and again on the `Witness/v2` data.
- **Agreement.** The two routes must agree exactly on the side, the least wall
  clearance and the least pair gap. The issue's `D12` must be the exact 12-place ceiling
  of the side; a difference is a finding, and the bound proved is the exact side.
- **Padding of the certificate.** The least pair gap and least wall clearance, and the
  certificate's own exact contraction margin by `devtools.contraction_margin`.
- **Controls.** As `controls-plan.json`, the five of today's two reviews: both routes
  must accept the unchanged rewriting and refuse each perturbed document, at every
  count.
- **Standing value.** The file `n-NNNN.yaml` of the partition, held to the digest its
  `_receipt.json` lists and decided on both routes; holder, source and claim-only note
  from `manifest.json`; whether an entry of `packing/frontier/results.yaml` holds a
  smaller verified side at the count (the search before this freeze found the fifteen
  beyond-horizon sides of `T-189`, which include 342, 461 and 542, and no entry of
  `T-460` to `T-468` at any of the fourteen; each `T-189` side is compared exactly with
  the partition's). The exact gain is the standing side less the new side, as a
  fraction. The issue's "SquareMath value" and "Below SquareMath by" columns are
  compared with them.
- **Option D (`think-b0w5`).** `devtools.contraction_margin --no-routes`, the standing
  witness against the new one, on exact sides: `within_margin` true is a restatement,
  false a result beyond the standing packing's first-contact floor. The same measurement
  is made against each earlier pending certificate of a count that the record on `main`
  names and that can be read at a pin: at 999 the latest certificate of issue 1278
  (`pinwheels_dec16/witnesses/n0999.yaml` of the same source repository, held to SHA-256
  `c6416298c7da044ea3ef8f417a9f81de58427ba2e4d7e5b0fee339251c750e80`, which the 1278
  review's third pass pinned); at 461 the certificate of issue 1369
  (`cubres/unit-square-certificates` at `d0551b8ae0ff71aa44204c25301cb3b13e2f30d6`,
  `witnesses/n0461.yaml`, SHA-256
  `7fb2b9efa534e5ecd289d5ad85fc1dff32d83d86e183eb5f765dbba2aa38de72`); and at 605 the
  packing of issue 1362 (`Squares-43/witnesses/n-0605.yaml` in the attachment
  `Squares-43.1.zip`, archive SHA-256
  `b015227c6d9c19e180219beadac7bd3466141762b951e0018bdda63e514be92d`, witness SHA-256
  `df064c49862e2538ad1098cde5d3f3f487f932e9221be277e145e51f270630ae`), if the attachment
  can be fetched and matches both digests; otherwise the 605 gain is computed from the
  exact side today's review of issue 1362 recorded and option D against it is recorded
  as not measured. The packings issue 1279 points to are an attachment and Kaggle files
  with no side on record: not compared.
- **Identity, same count.** `devtools.measure_identity` of each new packing against the
  standing one, and at 999, 461 and 605 against the earlier certificates above, with the
  pairing under the box's eight symmetries as the tool reports it. At 342 the standing
  witness is the manifest's prvsiyan packing, the author the issue names as its start.
  Whether a count is a new arrangement or a refinement stays the owner's.
- **Lineage across counts ("Starts from").** The maintained identity tool compares two
  packings of one count. For a start of another count that `main` holds or pins, a
  packet program `r1395_parent.py` makes one measurement, defined here before any source
  file is read, and decides nothing. With $A$ the packing of fewer squares ($m$ squares,
  side $a$) and $B$ the one of more ($n$ squares, side $b$), and
  $k = \max(1, \operatorname{round}(b - a))$: under each of the eight symmetries of
  $B$'s box, every square of $A$ may be translated by a shift $(s_x, s_y)$ with
  $s_x, s_y \in \{ j (b - a) / k : j = 0, \dots, k \}$, chosen per square, which is what
  inserting or removing $k$ wall-to-wall chains in each direction does to the blocks
  between them. The cost of pairing a square of $A$ with a square of $B$ is the least
  centre distance over those shifts; a rectangular optimal assignment (least total
  squared cost, binary64, `scipy.optimize.linear_sum_assignment`) pairs every square of
  $A$ with a distinct square of $B$. Reported for the best symmetry: how many of the $m$
  pairs lie within 0.01, 0.05, 0.1, 0.25 and 0.5, the median and largest distance, how
  many of the pairs within 0.1 also agree in orientation modulo a quarter turn within 1
  and 5 degrees, and the same counts with one shift shared by all squares (the best of
  the $(k + 1)^2$). Two baselines calibrate it: each new packing against the integer
  grid of the start's count in a box of the start's side, and the measurement of a
  packing against the standing witness of an unrelated neighbouring count. It is run:
  - at 605 against the 556 of issue 1278 (`pinwheels_dec16/witnesses/n0556.yaml`,
    SHA-256 `c25c4236eb31a24dce9979b92702ae44b7a9becb9bcccf97d62bccd284140297`);
  - at 371 against the new 411 of this issue;
  - at every other count against the partition's standing witness at each count the
    "Starts from" column names (377, 419, 453, 454, 495, 542, 627, 697, 706, 755, 808,
    810, 866, 877), with the manifest's holder beside the author the issue names. The
    manifest's holder is the named author at 454 and 808 only; elsewhere the standing
    file is another author's packing of that count and the row says so. Whether a
    standing file is the version the author started from is not known and is not
    claimed. At 877 the standing file is the integer grid.
  A start that `main` neither holds nor pins is recorded as not measured.
- **The issue's other columns.** "Below the best public coordinates by" is checked
  where `main` records the side of a public packing at the count: the standing side, the
  sides of issues 1278, 1362 and 1369. "Above the best Kaggle score by" is checked where
  the manifest carries a claim-only Kaggle score (605). Everything else in those two
  columns is recorded as not checkable here. No Kaggle data is fetched.
- **The shipped log.** The log of `packing-witness verify` is data: its figures are
  compared with Route 1's, and the commit it names is looked up in this repository.
- **Neighbours.** Whether a new side moves a neighbouring count, from the manifest's
  sides and the new sides at 461, 462 and 371, 411.
- **Overlaps.** The fourteen counts in the entries of `result-requests.yaml` on `main`
  and in today's reviews: values and dates as facts. The report-order rule is the
  owner's to apply.

## 5. Budget and Stops

Two CPU-hours for the lane, no single computation past 30 CPU-minutes, at most one core
while the machine's load is above 3; a count that hits the stop is recorded undecided.
No registry, witness, request or watch file is edited, nothing is registered and nothing
is adopted. Credit of the starting packings' authors, report order against claim-only
Kaggle scores, registration, kind and adoption are listed as owner questions and not
decided.
