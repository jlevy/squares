# Joost de Winter’s Eleven Upper Bounds Between 343 and 1000 (#1278): Stage 4 Mathematical Review

**Date:** 2026-12-16 UTC. **Subject:** issue
[#1278](https://github.com/jlevy/squares/issues/1278) (“Smaller certified upper bounds
for eleven counts between 343 and 1000 (pinwheels and recombinations)”, filed
2026-12-16T08:13:30Z by Joost de Winter, `@JoostdeWinter`, no comments when read).
It asks for upper bounds at
$n = 343, 421, 556, 707, 735, 876, 912, 937, 978, 999, 1000$, backed by two folders of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/52aabe548c21d02b9b0641a447d71b437c7c0aca)
at commit `52aabe548c21d02b9b0641a447d71b437c7c0aca`:

- `pinwheels_dec16/` for the eight counts 343, 421, 556, 707, 876, 937, 999 and 1000: a
  `.pin` certificate and a `Witness/v2` file each, with three programs;
- `n735_n912_n978/` for 735, 912 and 978: a `Witness/v2` file each, with one program.

| Witness file | Bytes | SHA-256 |
| --- | ---: | --- |
| `pinwheels_dec16/witnesses/n0343.yaml` | 193,275 | `c704dad4216a820ef07396db4b01f0bceaddfd7d2e3fb31ac2158d9f00484e14` |
| `pinwheels_dec16/witnesses/n0421.yaml` | 340,711 | `b73f71e75a33feeab308c54c3683fe8880254917f60549726800f357ca4eef8b` |
| `pinwheels_dec16/witnesses/n0556.yaml` | 315,435 | `c25c4236eb31a24dce9979b92702ae44b7a9becb9bcccf97d62bccd284140297` |
| `pinwheels_dec16/witnesses/n0707.yaml` | 134,962 | `dccb157a17d3dc9103fecac5bf7dec2c7b8d970386c5e935764e53291a2341b4` |
| `n735_n912_n978/witnesses/n0735.yaml` | 177,039 | `09b2ad131e6edd50cd219dfdbf5e9404b0efa94f4587ba31a6e3166248d5bb56` |
| `pinwheels_dec16/witnesses/n0876.yaml` | 147,808 | `72ae42cbca733732788c408fd02fb862a15ff42697e80e33ba5af527f0189a4d` |
| `n735_n912_n978/witnesses/n0912.yaml` | 136,522 | `57057432c2b323f86a02feff3cf8fc525db09ea050dcbf224ff916c05c5d2dc2` |
| `pinwheels_dec16/witnesses/n0937.yaml` | 487,498 | `a5356148b97f0452243a2531dc22b04c77991dcc99c75cbfd77e904accbce465` |
| `n735_n912_n978/witnesses/n0978.yaml` | 149,502 | `075a11058bf69d81fe1e7ccf71b323130e5c6410b4b8759e43123d186a2aee51` |
| `pinwheels_dec16/witnesses/n0999.yaml` | 171,408 | `33e9b20023de573ef67e11145fb68bd1b85e90786144843cb316fa74a83be5c1` |
| `pinwheels_dec16/witnesses/n1000.yaml` | 551,339 | `f6ad5a73aad2badaf92642985aa30e17c29a662a41f88d8607a0270416654e88` |

All 30 files of the two folders and the root `LICENSE` are pinned by byte length, Git
blob and SHA-256 in
[`out/custody.json`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/out/custody.json).
The issue states no digests, so custody pins what was read and compares it with nothing.

**Reviewed at:** `main` at `22987ee03e`, and the published witness partition
`corpus/n-325-1024/witnesses/v1` pinned in
[`packing/storage/published-partitions.yaml`](../../../packing/storage/published-partitions.yaml)
(`tree_sha256` `c1f5c787a1d4ab64ade33b9a717a76724fee88db80179658c8dec0a33d9e596a`),
which is where this repository holds its known-best packings above 324.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the blind Stage 4 review lane `lane-r1278` (bead `think-uq5s`). The issue says GPT-6.3
Astra did the work, and the source commits carry `Co-Authored-By: Claude Opus 5.5`
trailers, so this reviewer shares a system family with the trailer (finding F6). The
lane froze its plan and controls (`e53d1a61a9`), then its clean-room checker and driver
(`6edc0ab06f`), then its receipts and findings (`c70994e5da`), before writing this
document. Programs, digests and receipts are in
[`packing/resources/web/de-winter-1278-review-2026-12-16/`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: all eleven packings are valid, and each proves the upper bound the issue
states.** Two exact routes decided every file: this repository’s
`sqpack.witness.exact_verify` over all pairs in GMP rationals, and a verifier this lane
wrote from the witness schema alone before fetching your repository.
They agree exactly on the side, the least wall clearance and the least pair gap of every
file. Your own programs were read and were not run.

Every side below is an exact terminating decimal.
“Standing side” is the exact side of the witness this repository holds at that count;
the margin is their exact difference.

| $n$ | Exact certified side $S$ | Issue’s bound (12 places, rounded up) | $S \le$ issue’s bound | Standing side on `main` | Exact margin | Verdict |
| ---: | --- | ---: | --- | --- | ---: | --- |
| 343 | `18.973352742315896122621838514609…` (74 places) | `18.973352742316` | yes, exact ceiling | `18.9755916434885999` | `0.002238901172703777…` | pass |
| 421 | `20.969502679608780559361279807054…` (74 places) | `20.969502679609` | yes, exact ceiling | `20.9723433958065642` | `0.002840716197783640…` | pass |
| 556 | `23.991916564341620761177690895315…` (74 places) | `23.991916564342` | yes, exact ceiling | `23.9954643340328167` | `0.003547769691195938…` | pass |
| 707 | `26.99333557963480576` | `26.993335579635` | yes, exact ceiling | `26.9951251454323376` | `0.00178956579753184` | pass |
| 735 | `27.598709869298921444685905056558557593` | `27.598709869299` | yes, exact ceiling | `27.6002422853147094` | `0.001532416015787955…` | pass |
| 876 | `29.9892756717218624` | `29.989275671722` | yes, exact ceiling | `29.9933577094396452` | `0.0040820377177828` | pass |
| 912 | `30.68799515301682` | `30.687995153017` | yes, exact ceiling | `30.6919010970524541` | `0.0039059440356341` | pass |
| 937 | `30.993109385809058769928125446951…` (73 places) | `30.993109385810` | yes, exact ceiling | `30.9997513292432128` | `0.006641943434154030…` | pass |
| 978 | `31.74891358342618` | `31.748913583427` | yes, exact ceiling | `31.7506695481380951` | `0.0017559647119151` | pass |
| 999 | `31.994506042775296` | `31.994506042776` | yes, exact ceiling | `31.9950431627126191` | `0.0005371199373231` | pass |
| 1000 | `31.996913641176424891027348986401…` (74 places) | `31.996913641177` | yes, exact ceiling | `32` (integer grid) | `0.003086358823575108…` | pass |

The five sides shortened with an ellipsis, in full:

- 343: `18.97335274231589612262183851460924023426282025494933890016307722646203609296`
- 421: `20.96950267960878055936127980705406725250927665712969489368478221684094800666`
- 556: `23.99191656434162076117769089531554616834371396140986696810600094913110435923`
- 937: `30.9931093858090587699281254469519461934621884453121744128012595167069454439`
- 1000: `31.99691364117642489102734898640136116931359268558625853460404922185317827447`

Three things for you to know:

- **Eight of your eleven witness files do not load here as submitted (F1).** The files
  under `pinwheels_dec16/witnesses/` have no `claim` block, which this repository’s
  `Witness/v2` schema requires, so `sqpack.witness.load_witness` refuses them before any
  geometry is read. `to_witness.py` writes none.
  The geometry is sound: with a claim block added in memory, and no coordinate touched,
  the same loader and verifier accept all eight.
  The three files under `n735_n912_n978/witnesses/` load as they are.
- **At 1000 your comparison figure is not a bound this repository holds (F2).** The
  witness on record at 1000 is the integer grid of side 32. Your `31.996998725105` is
  the side-only Kaggle figure that the partition’s manifest carries as a note, with no
  coordinates. Against the record your margin is `0.003086358824`; against that figure it
  is the `0.000085083929` you state.
  At the other ten counts your “current bound” is the standing side to within $10^{-12}$
  (F3).
- **Your `.pin` certificates and your witness files hold the same packings**, square by
  square in exact rationals, at all eight pinwheel counts.

Nine findings: one minor (F1) and eight notes; none blocking.

## Claims by Status

*Decided* means decided in exact rational arithmetic by both routes, which share no
code. *Measured* means computed by a maintained repository tool that decides identity or
padding and nothing about validity.
*Read only* means read in the issue or the source and not checked.

| Claim of issue #1278 | Status | Result |
| --- | --- | --- |
| Each of the eleven files is a packing of $n$ unit squares in a square of side $S$ | decided | true, 11 of 11, on both routes, with 0 disagreements between the two pair predicates of Route 2 |
| Each stated “new bound” is at least $S$ | decided | true, 11 of 11; each is the exact 12-place ceiling of $S$ |
| Each $S$ is below the bound on record at its count | decided | true, 11 of 11, against the exact side of the standing witness |
| The stated “current bound” is the bound on record | decided | true to within $10^{-12}$ at ten counts; false at 1000 (F2, F3) |
| The stated decreases | decided | agree with the exact margin to 12 places at ten counts; at 1000 the stated decrease is against the note’s figure, not the record (F2) |
| “The files in witnesses/ use the Witness/v2 format” | decided | true of 3; the other 8 lack the required `claim` block (F1) |
| The `.pin` certificates and the witness files hold the same packings | decided | true, 8 of 8 |
| The new packings are not the standing ones with padding removed | measured | `within_margin: false` at all eleven; the gain is at least $2.4 \times 10^{6}$ times the standing witness’s contraction margin |
| Relation of each packing to the standing arrangement | measured | reported under [Identity](#identity-against-the-standing-packings); kind is not decided here |
| Each checker “uses exact arithmetic and the standard library only” | read only | true as read; the programs were not run (F5) |
| Derivations from the packings of Evan Daniel, mizeroluckygall, JoeGun, goodpjw2008 and areebbb | read only | recorded under [Stated Provenance](#stated-provenance-and-licences-found); no source packing was fetched |
| “Beats every public coordinate collection I checked that day” | read only | none of the three collections was fetched (F8) |
| Kaggle per-puzzle leaderboard comparisons of 15 December 2026 | read only | side-only scores, no coordinates (F8) |
| “GPT-6.3 Astra did the work” | read only | the commit trailers name a different system (F6) |
| No claim of global optimality | read only | none is made, and none is reviewed |

## Scope and Order of Work

- **Before the plan was frozen** the lane read the issue, `git ls-remote` of the source
  (refs only), and this repository: the stage 4 runbook, the witness schema,
  `sqpack.witness`, the docstring of `devtools.contraction_margin`, the two reviews of
  15 December 2026 (#1269 with #1270, and #1271), and the frozen plan of the #1243
  packet with the first 60 lines of its checker.
  No object of the source had been fetched.
- **Before the checker was frozen** it was dry-run on one file only, the standing
  witness at 343 from this repository’s own published partition.
- **Then** the source was cloned with `--no-checkout`, the eleven witness files were
  extracted with `git show` into an empty directory, and the frozen programs decided
  them. Every Python process that read a source file ran with `-I`. Nothing in the clone
  was executed.
- **Four deviations from the frozen plan**, each recorded in
  [`frozen/findings.txt`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/frozen/findings.txt):
  - The driver was revised (`r1278_route1_controls_v2.py`) after the witness headers
    were read and before any source program was opened, so that a file refused only for
    its missing `claim` block is decided with one added by the review, the as-submitted
    verdict kept beside it.
  - Self-test `K0a` expects six touching pairs in a $2 \times 2$ grid, since the two
    diagonal pairs touch at a corner; the frozen control plan says four.
  - The author’s four programs were read while the frozen run was in progress, before
    its output was seen.
    No checker changed afterwards.
  - `r1278_pin_equivalence.py` and `r1278_runmod.py` were added after the freeze.
    Neither decides validity.
- **Not done.** The author’s programs were not run: this lane’s brief forbids running
  anything from the clone.
  No registry, `result-requests.yaml` or `intake-watch.yaml` was edited, and nothing was
  registered.

## Exact Verification

### Route 1: This Repository’s Verifier

Each document was parsed with `sqpack.witness.load_yaml`, validated by
`validate_witness_document` against
[`packing/witnesses/witness.schema.yaml`](../../../packing/witnesses/witness.schema.yaml),
and decided by `exact_verify(..., rational_backend="gmp")`, which tests every unordered
pair with no tolerance and no spatial filter.
The loader resolves the schema a file names relative to the file’s own directory; the
driver validates each document as if it sat beside this repository’s schema, so no file
of the source could supply one (`out/route1-sqpack.json`).

| $n$ | Loader, as submitted | Pairs tested | Touching pairs | Wall contacts | Least wall clearance | Least pair gap | Seconds |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 343 | refused: `claim` missing | 58,653 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 16.5 |
| 421 | refused: `claim` missing | 88,410 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 40.4 |
| 556 | refused: `claim` missing | 154,290 | 0 | 0 | $5.000 \times 10^{-70}$ | $1.000 \times 10^{-69}$ | 32.1 |
| 707 | refused: `claim` missing | 249,571 | 0 | 0 | $5.592 \times 10^{-14}$ | $1.050 \times 10^{-13}$ | 21.6 |
| 735 | accepted | 269,745 | 0 | 0 | $4.000 \times 10^{-36}$ | $5.613 \times 10^{-36}$ | 17.6 |
| 876 | refused: `claim` missing | 383,250 | 0 | 0 | $1.920 \times 10^{-14}$ | $3.840 \times 10^{-14}$ | 27.9 |
| 912 | accepted | 415,416 | 0 | 0 | $4.300 \times 10^{-14}$ | $4.759 \times 10^{-14}$ | 22.2 |
| 937 | refused: `claim` missing | 438,516 | 0 | 0 | $5.000 \times 10^{-23}$ | $1.000 \times 10^{-22}$ | 121.4 |
| 978 | accepted | 477,753 | 0 | 0 | $1.100 \times 10^{-14}$ | $1.454 \times 10^{-14}$ | 28.2 |
| 999 | refused: `claim` missing | 498,501 | 0 | 0 | $1.450 \times 10^{-11}$ | $1.450 \times 10^{-11}$ | 37.3 |
| 1000 | refused: `claim` missing | 499,500 | 0 | 0 | $5.000 \times 10^{-58}$ | $1.000 \times 10^{-57}$ | 128.9 |

The eight refused rows were then validated and verified with the review’s claim block
(`coordinate_provenance: reported`, `method: exact-algebraic`) added to the parsed
mapping; all eight passed.
Every packing is strictly separated: no two squares touch and no square touches a wall.
The seconds were measured on a machine shared with other lanes.

### Route 2: Clean-Room Verifier

[`r1278_exact.py`](../../../packing/resources/web/de-winter-1278-review-2026-12-16/programs/r1278_exact.py)
imports nothing of `sqpack`, `devtools` or the source: Python 3.14’s
`fractions.Fraction`, with PyYAML for parsing.
It checks that the count is $n$ and the ids are unique, that every basis is an exact
unit vector and every square an exact unit square, and that every corner lies in
$[0, S]^2$. It then decides each pair twice:

- **Method A:** the greatest signed distance between the two squares’ shadows on their
  four edge normals; interiors are disjoint iff it is at least 0.
- **Method B:** exact Sutherland–Hodgman clipping and twice the exact area of the
  intersection; interiors are disjoint iff it is 0.

A pair is skipped only when its centres are at squared distance 8 or more, where the gap
provably exceeds $3/4$; the program’s docstring gives the three-line argument.
Method B skips the clip when the pair’s bounding boxes are apart along $x$ or $y$, which
is itself a separating axis (`out/route2-cleanroom.json`).

| $n$ | Pairs decided by Method A | Clipped by Method B | Boxes apart | Too far to touch | A/B disagreements | Tightest pair (0-based) | Seconds |
| ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| 343 | 3,166 | 378 | 2,788 | 55,487 | 0 | `(141, 191)` | 4.2 |
| 421 | 3,924 | 416 | 3,508 | 84,486 | 0 | `(3, 50)` | 7.0 |
| 556 | 5,238 | 572 | 4,666 | 149,052 | 0 | `(3, 16)` | 5.6 |
| 707 | 6,799 | 956 | 5,843 | 242,772 | 0 | `(0, 1)` | 3.1 |
| 735 | 6,967 | 294 | 6,673 | 262,778 | 0 | `(43, 45)` | 2.4 |
| 876 | 8,477 | 1,115 | 7,362 | 374,773 | 0 | `(429, 448)` | 3.7 |
| 912 | 9,003 | 824 | 8,179 | 406,413 | 0 | `(312, 320)` | 3.1 |
| 937 | 9,066 | 1,046 | 8,020 | 429,450 | 0 | `(134, 135)` | 11.0 |
| 978 | 9,637 | 957 | 8,680 | 468,116 | 0 | `(308, 309)` | 5.0 |
| 999 | 9,698 | 1,185 | 8,513 | 488,803 | 0 | `(385, 460)` | 5.0 |
| 1000 | 9,713 | 1,099 | 8,614 | 489,787 | 0 | `(463, 464)` | 11.1 |

All eleven are valid.
Route 2’s side, least wall clearance and least pair gap equal Route 1’s as exact
rationals, numerator and denominator, on all eleven.

### The `.pin` Certificates

The issue’s stated check for the pinwheels runs on `certificates/*.pin`, not on the
witness files. `r1278_pin_equivalence.py` reads each `.pin` by the format paragraph of
`pinwheels_dec16/README.md` (first line $n$, numerator of the side, common denominator
$D$; then rows $x\ y\ t$ with centre $(x/D, y/D)$ and basis
$((D^2 - t^2)/(D^2 + t^2),\ 2tD/(D^2 + t^2))$) and compares it with the witness in file
order. Side, centres and bases are identical at all eight counts
(`out/pin-equivalence.json`), so the verdicts above hold for the `.pin` files too.

### The Author’s Programs, Read and Not Run

- `pinwheels_dec16/verify.py` (24 lines): integer arithmetic on the `.pin` rows.
  Walls by the axis half-width $(\lvert c \rvert + \lvert s \rvert)/2$; a pair is
  skipped at squared centre distance 2 or more, where two unit squares cannot overlap;
  otherwise the four-axis separating test with contact allowed.
  Sound as read.
- `pinwheels_dec16/verify_vertices.py` (30 lines): integer corners, bounding boxes, then
  projections on the four edge directions.
  Sound as read.
- `pinwheels_dec16/to_witness.py` (22 lines): writes the witness files from the `.pin`
  files, with no `claim` block (F1).
- `n735_n912_n978/check.py` (30 lines): `Fraction` arithmetic on the witness files: unit
  basis, corners in the closed box, a centre filter at $3/2$ on each axis, then the
  four-axis test with contact allowed.
  Sound as read.

None was relied on for the verdict.
F5 lists what reading them turned up.

## Controls

- **Synthetic self-tests, before the freeze (`out/selftest.json`):** 8 of 8 passed.
  They cover a touching grid in both representations, a 3-4-5 rotated contact, overlaps
  and a box shrink of $10^{-30}$, five malformed shapes and counts, 300 seeded random
  pairs with no Method A/B disagreement (178 overlapping, 122 disjoint, 3 of them
  touching), and the 12-place ceiling.
- **Subject controls, on all eleven witnesses and both routes (`out/controls.json`):**
  44 of 44 refused by Route 1 and by Route 2, with no Method A/B disagreement.

| Control | Perturbation | Refused by Route 1 | Refused by Route 2 |
| --- | --- | ---: | ---: |
| `K1_tightest_pair_overlap` | one square of the tightest pair moved along the separating normal by the gap plus $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K2_box_shrink` | side set to the greatest corner coordinate less $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K3_corner_deform` | basis cosine of the first square raised by $10^{-30}$ | 11 of 11 | 11 of 11 |
| `K4_duplicate_square` | last square given the first square’s centre and basis | 11 of 11 | 11 of 11 |

Each mutant’s reason is on file: Route 1 names the overlapping pair, the violated wall
or the non-unit edge, and Route 2 reports the same pair with a least gap of exactly
$-10^{-30}$ in `K1` and a least wall clearance of exactly $-10^{-30}$ in `K2`.

## Comparison With the Record on `main`

Above 324 this repository holds one exact witness per count in the published partition
`corpus/n-325-1024/witnesses/v1`. The eleven standing files were fetched over HTTPS,
each matched the SHA-256 its `_receipt.json` lists, and each was verified here on both
routes before its side was used (`out/standing-comparison.json`).

| $n$ | Standing exact side | Holder in the manifest | Issue’s “current bound” | 12-place ceiling of the standing side | Same reference? |
| ---: | --- | --- | ---: | ---: | --- |
| 343 | `189755916434885999/10000000000000000` | Sergio Fernández Rubio (GeiserX) | `18.975591643489` | `18.975591643489` | yes |
| 421 | `104861716979032821/5000000000000000` | areebbb | `20.972343395807` | `20.972343395807` | yes |
| 556 | `239954643340328167/10000000000000000` | malyshevdanil | `23.995464334033` | `23.995464334033` | yes |
| 707 | `16871953215895211/625000000000000` | malyshevdanil | `26.995125145432` | `26.995125145433` | yes, rounded to nearest |
| 735 | `138001211426573547/5000000000000000` | Sergio Fernández Rubio (GeiserX) | `27.600242285315` | `27.600242285315` | yes |
| 876 | `74983394273599113/2500000000000000` | avazaku | `29.993357709440` | `29.993357709440` | yes |
| 912 | `306919010970524541/10000000000000000` | malyshevdanil | `30.691901097052` | `30.691901097053` | yes, rounded to nearest |
| 937 | `1210927786298563/39062500000000` | Sergio Fernández Rubio (GeiserX) | `30.999751329243` | `30.999751329244` | yes, rounded to nearest |
| 978 | `317506695481380951/10000000000000000` | areebbb | `31.750669548138` | `31.750669548139` | yes, rounded to nearest |
| 999 | `319950431627126191/10000000000000000` | malyshevdanil | `31.995043162713` | `31.995043162713` | yes |
| 1000 | `32` | integer grid | `31.996998725105` | `32.000000000000` | **no** |

At 1000 the manifest’s entry carries a `claim_only_note`: the Kaggle team “Cats and
boxes” reported `31.996998725105293` on 2026-11-14 as a claim-only bound without public
coordinates, and the exact verified witness is the canonical integer grid of side 32.
The issue’s figure is that note’s. It is the only count where the issue’s reference and
this repository’s record differ by more than rounding.

`packing/frontier/source-coverage.yaml` also carries older beyond-horizon rows at four
of the counts, all weaker than the partition: `18.976291436857` at 343,
`20.976273997913` at 421, `27.617572177905` at 735 and `31.779516944583` at 978. The new
sides are below these too.
`packing/frontier/results.yaml` holds no entry above 324.

### Padding (Option D)

`devtools.contraction_margin --no-routes` shrank each standing witness until its squares
first touch and compared the new side with that floor, on exact sides
(`out/contraction-n*.json`). The owner’s rule of 17 November 2026 (`think-b0w5`, option
D) counts a later certificate as a restatement when it does not beat that floor.

| $n$ | Standing contraction margin | Gain of the new side | Gain over margin | `within_margin` |
| ---: | ---: | ---: | ---: | --- |
| 343 | $9.009 \times 10^{-10}$ | $2.239 \times 10^{-3}$ | $2.49 \times 10^{6}$ | `false` |
| 421 | $4.080 \times 10^{-12}$ | $2.841 \times 10^{-3}$ | $6.96 \times 10^{8}$ | `false` |
| 556 | $4.822 \times 10^{-12}$ | $3.548 \times 10^{-3}$ | $7.36 \times 10^{8}$ | `false` |
| 707 | $1.223 \times 10^{-11}$ | $1.790 \times 10^{-3}$ | $1.46 \times 10^{8}$ | `false` |
| 735 | $5.851 \times 10^{-10}$ | $1.532 \times 10^{-3}$ | $2.62 \times 10^{6}$ | `false` |
| 876 | $5.878 \times 10^{-12}$ | $4.082 \times 10^{-3}$ | $6.94 \times 10^{8}$ | `false` |
| 912 | $6.087 \times 10^{-12}$ | $3.906 \times 10^{-3}$ | $6.42 \times 10^{8}$ | `false` |
| 937 | $6.600 \times 10^{-10}$ | $6.642 \times 10^{-3}$ | $1.01 \times 10^{7}$ | `false` |
| 978 | $3.452 \times 10^{-11}$ | $1.756 \times 10^{-3}$ | $5.09 \times 10^{7}$ | `false` |
| 999 | $6.453 \times 10^{-12}$ | $5.371 \times 10^{-4}$ | $8.32 \times 10^{7}$ | `false` |
| 1000 | $0$ (grid) | $3.086 \times 10^{-3}$ | not defined | `false` |

### Identity Against the Standing Packings

`devtools.measure_identity` compared each new packing with the standing one under the
box’s eight symmetries (`out/identity-n*.json`). This is a measurement.
Whether a count is a new arrangement or a refinement is the owner’s to record.

| $n$ | Tilted beyond $1^\circ$, new (positive / negative) | Tilted beyond $1^\circ$, standing | Nearest centres pair one to one | Largest move | Moved beyond 0.1 | Tilt angles shared within $10^{-4\circ}$ |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 343 | 133 (133 / 0) | 116 (51 / 65) | no | 1.088 | 204 | 0 |
| 421 | 145 (145 / 0) | 138 (60 / 78) | no | 1.091 | 262 | 0 |
| 556 | 212 (212 / 0) | 156 (81 / 75) | no | 1.233 | 334 | 0 |
| 707 | 277 (277 / 0) | 222 (115 / 107) | no | 1.153 | 430 | 0 |
| 735 | 108 (57 / 51) | 108 (73 / 35) | no | 0.919 | 126 | 0 |
| 876 | 344 (344 / 0) | 304 (134 / 170) | no | 1.119 | 575 | 0 |
| 912 | 288 (144 / 144) | 280 (140 / 140) | yes | 0.785 | 35 | 0 |
| 937 | 361 (361 / 0) | 322 (199 / 123) | no | 1.152 | 581 | 0 |
| 978 | 335 (207 / 128) | 341 (207 / 134) | no | 1.048 | 349 | 9 |
| 999 | 372 (372 / 0) | 303 (139 / 164) | no | 1.173 | 620 | 0 |
| 1000 | 376 (376 / 0) | 0 | no | 1.412 | 548 | 0 |

The eight pinwheels tilt every tilted square the same way, as a pinwheel would, where
each standing packing tilts both ways.
At 912 the nearest-centre map pairs the two packings one to one with 35 squares moved
beyond 0.1, and at 978 nine tilt angles are shared with the standing packing, which the
manifest credits to areebbb, the author the issue names for its 978 source.

### Neighbouring Counts

Against the manifest’s standing sides, no count below any of the eleven has a standing
side above the new side, and no count above has one below it.
Adopting these eleven would by itself move no neighbouring count.

## Stated Provenance and Licences Found

Facts as read in the issue, the two READMEs, `notes/n0735.md` and the witness metadata.
None was checked against a source packing, and none is a decision about credit.

| Counts | Stated derivation | People and sources named |
| --- | --- | --- |
| 343, 421, 556, 707, 876, 937, 999, 1000 | pinwheels: a tilted core and four arms of aligned squares, core size and arm lengths varied, contacts refined, then converted to rationals; starting positions “partly from Evan Daniel’s atlas” | Evan Daniel (the pinwheels of cases 157 and 308) |
| 735 | a tilted diagonal band whose two ends come from a 534-square packing; 56 squares in 18 new rows between them | mizeroluckygall (534), through prvsiyan’s collection, version 105; JoeGun (`jonathan1506`), 735-square packing in version 106, “a structural reference and a comparison” |
| 912 | from the 912-square packing of the Squares-Feeder collection; a tilted region with a $21 \times 9$ footprint duplicated and transposed, the rest refilled | goodpjw2008 (credited by “the public Kaggle data”); the witness names `AHFE0924/Squares-Feeder` |
| 978 | a tilted section of the Squares-Feeder 540-square packing combined with one from the 978-square packing in Evan Daniel’s atlas, the second transposed, contacts refined | areebbb (978, through Evan Daniel’s atlas); the 540-square packing’s author is not named |

The issue asks: “Please keep these credits.”
`n735_n912_n978/README.md` asks to keep the credits to mizeroluckygall, jonathan1506,
prvsiyan, goodpjw2008, areebbb and Evan Daniel.
Both READMEs and the issue attribute the work to GPT-6.3 Astra.

Licence files found at the pinned commit:

| Path | What it is | SHA-256 |
| --- | --- | --- |
| `LICENSE` (repository root) | MIT, “Copyright (c) 2026 Joost de Winter” | `324f918c18cdddf76fb5365f1ff8b3c126bf83ab47937c59d1d2443ba61b9c7a` |
| `pinwheels_dec16/LICENSE-Evan-Daniel.txt` | MIT, “Copyright (c) 2026 Evan Daniel” | `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578` |
| `n735_n912_n978/credits/EVAND_LICENSE.txt` | the same MIT notice, byte for byte | `c51886c0f7e6724a7d89fc22cb237a1688ba1bbff04cb21a13b8e1a01fb15578` |
| `n735_n912_n978/credits/Apache-2.0.txt` | Apache License 2.0 text | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `n735_n912_n978/credits/CC-BY-SA-4.0.txt` | Creative Commons Attribution-ShareAlike 4.0 text | `28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5` |

`notes/n0735.md` says prvsiyan’s collection “lists CC BY-SA 4.0”. Neither README says
which source the Apache-2.0 text covers, and no licence is named for the Squares-Feeder
collection. The root MIT licence is the same file the review of #1269 and #1270 pinned.

## Trust Boundaries

- **Route 1** trusts CPython 3.14.7, `gmpy2` 2.3.1 and `sqpack.verify`’s separating-axis
  test over all pairs, and `sqpack.witness`’s materialization of centre-basis squares.
- **Route 2** trusts CPython’s `int` and `Fraction`, PyYAML’s `CSafeLoader` for parsing,
  and its own 470 lines, held by 8 self-tests and 44 subject controls.
  It shares no code with Route 1 or with the source.
- **What the two share:** the Python interpreter, PyYAML’s parser, the witness bytes,
  and this reviewer. A fault common to both would have to lie in one of those.
- **The measurements** (`contraction_margin`, `measure_identity`) read copies of the
  witnesses re-serialized with the review’s claim block; `out/derived-digests.json`
  shows each copy equals its source apart from that block.
- **Confirmation wording:** the eleven bounds are independently re-implemented here on
  Route 2 and reproduced with this repository’s verifier on Route 1. They are not
  reproduced with the producer’s code, which was not run.

## Findings

One minor finding and eight notes; none blocking.
F1 to F8 are the frozen findings; F9 was added while this document was written.

- **F1 (minor, `pinwheels_dec16/witnesses/n*.yaml`, eight files; `to_witness.py` lines
  16–20):** the files carry no `claim` block.
  `witness.schema.yaml` lists `claim` among its required properties, so
  `sqpack.witness.load_witness` refuses each with “witness: ‘claim’ is a required
  property”, and no maintained adapter of `devtools.upper_bound_reports` reads them as
  submitted. They also omit `softschema.schema`, which the loader defaults to
  `witness.schema.yaml`. The geometry is unaffected, and the three files of
  `n735_n912_n978/` load as they are.
  A `to_witness.py` that writes a claim block, as the three files of `n735_n912_n978/`
  carry, would let the eight load.
- **F2 (note, the issue’s table at 1000):** the “current bound” `31.996998725105` is the
  claim-only figure in the manifest’s `claim_only_note`, a Kaggle side with no public
  coordinates. The record’s witness is the integer grid of side 32. The margin against
  the record is `0.003086358824`; the issue’s `0.000085083929` is the margin against the
  note’s figure.
- **F3 (note, the issue’s “current bound” column):** at 707, 912, 937 and 978 the figure
  is $10^{-12}$ below the 12-place ceiling of the standing side, so it was rounded to
  nearest where the new bounds are rounded up.
  The “decrease” column agrees with the exact margin to 12 places at the ten counts
  other than 1000.
- **F4 (note, metadata of `n735_n912_n978/witnesses/*.yaml`):** `source.path` is
  `../lineage.csv`, which the folder does not hold; `certificate.replay` is
  `python verify.py N`, where the folder holds `check.py`; `certificate.pairs_tested` is
  $n(n-1)/2$ (269,745, 415,416 and 477,753), where `check.py` counts only close pairs.
  None of this bears on the geometry.
- **F5 (note, the author’s programs):** `verify.py` and `check.py` fail by `assert`,
  which `python -O` removes; `verify_vertices.py` raises on an overlap and asserts on a
  wall. `verify.py` prints $n(n-1)/2$ as its third column, not the number of pairs it
  tested. `check.py` prints the side as a binary64 number and still accepts basis keys
  `u` and `direction` that no file here uses.
- **F6 (note, AI disclosure):** the issue and both READMEs say GPT-6.3 Astra did the
  work. The two commits that added these folders, `5a3ea6fe` and `52aabe54`, carry
  `Co-Authored-By: Claude Opus 5.5` and `Claude-Session` trailers, as the commits
  reviewed for #1269 and #1270 did.
  This review ran on Claude, so it shares a system family with the trailer and none with
  the system the issue names.
- **F7 (note, an earlier commit):** commit `5a3ea6fe` held a fourth witness,
  `n735_n912_n973_n978/witnesses/n0973.yaml`; commit `33046981` removed it with the
  message “Remove n = 304 and n = 973, which tie earlier public packings”.
  The issue claims nothing at 973, and nothing at 973 was reviewed.
  The files at 735, 912 and 978 are byte-identical at `33046981` and at the pinned head.
- **F8 (note, side-only and collection comparisons):** the Kaggle leaderboard figures of
  15 December 2026 are scores with no coordinates.
  The statement that each side beats Alex Chilton’s starter kit, goodpjw2008’s Union and
  Register dataset and Squares-Feeder was not checked: none of the three was fetched.
- **F9 (note, padding left in the new certificates):** every file is strictly separated,
  with a least pair gap from $10^{-69}$ at 556 to $1.45 \times 10^{-11}$ at 999, so each
  stated side sits slightly above its own first-contact side.
  The bounds proved are the stated sides.

## Open Questions for the Owner

This review decides none of these.

1. **Credit.** How each count is credited, given the author’s request to keep the
   credits to Evan Daniel, mizeroluckygall, prvsiyan, JoeGun (`jonathan1506`),
   goodpjw2008 and areebbb, the unnamed author of the Squares-Feeder 540-square packing,
   and the holders the manifest already records at these counts.
2. **Licence acceptability.** Whether material derived from sources under Apache-2.0 and
   CC BY-SA 4.0, and from the Squares-Feeder collection whose licence the folder does
   not name, may enter the corpus, and under what notice.
3. **Kind.** Whether each count is a new arrangement or a refinement.
   The measurements are above; 912 and 978 are the two that stay closest to the standing
   packings.
4. **Registration and its path.** Whether and how these enter the `n = 325..1024`
   partition, and whether with the pending bounds of #1269, #1270 and #1271. The review
   of #1271 audits that path.
5. **The reference at 1000.** Whether the reply states the margin against the record
   (side 32) or against the claim-only note.
6. **The eight claim-less witness files.** Whether to ask the author for files with a
   claim block or to read these through an adapter at import.
7. **The earlier bead for 735, 912 and 978.** `think-8f45` records those three from
   commit `33046981` as a watch read with no issue; how it relates to #1278 is the
   triage lane’s.

## What Was Not Checked

- The author’s programs were not run, so no offline replay of `verify.py`,
  `verify_vertices.py` or `check.py` is on file.
- No source packing was fetched: the derivations, the comparison with three public
  collections and the Kaggle leaderboard figures are as the author states them.
- No statement about optimality, local or global, was reviewed; the issue makes none.
- The comparison is with the partition pinned on `main` at `22987ee03e`. A bound adopted
  after that commit is not in it.
- Neighbour monotonicity was read from the manifest’s sides, exact where the entry is
  rational and binary64 for its nine algebraic entries.

## What I Ran

Everything ran under CPython 3.14.7 (`packing/.venv/bin/python3 -I`). The lane used
about half a CPU-hour, against a cap of 40.

| Program or step | Output | Wall time |
| --- | --- | ---: |
| `r1278_exact.py --selftest` | `8/8`, `all_passed: true` (`out/selftest.json`) | under 1 s |
| `r1278_route1_controls_v2.py` (Route 1, Route 2, 44 controls, 11 standing witnesses; 4 workers) | 11 of 11 valid on both routes with exact agreement, 44 of 44 controls refused by both, `ALL_OK True` | 22 min on a shared machine |
| `r1278_pin_equivalence.py` | 8 of 8 `.pin` files equal their witnesses (`out/pin-equivalence.json`) | under 1 min |
| `devtools.contraction_margin --no-routes`, 11 counts | `within_margin: false` at all (`out/contraction-n*.json`) | 2 min |
| `devtools.measure_identity`, 11 counts | `out/identity-n*.json` | 9 s |

## Relation to the Import

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry, no
`result-requests.yaml` or `intake-watch.yaml` row and no published partition.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files; an
import lane can reuse the receipts and the digests in `out/custody.json`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
