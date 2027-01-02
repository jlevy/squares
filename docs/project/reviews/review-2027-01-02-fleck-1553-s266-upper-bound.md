# The Upper Bound $s(266) \le 16.822244266446$ in Issue #1553: Stage 4 Verification

**Date:** 2027-01-02 UTC. **Subject:** issue
[#1553](https://github.com/jlevy/squares/issues/1553) (“s(266) <= 16.822244266446:
registration request”), filed by the account `ctfleck` at 2027-01-02T02:36:03Z, open,
labelled `intake` by the owner at 02:55:45Z, with no comment when read at 02:56Z and
again before the last push.
The issue gives its credit name as “C. Thomas Fleck and Instinct (Instinct is an AI
assistant)”. It reports one packing of 266 unit squares, says the arrangement is not the
reporters’ own, and asks that the design be credited to the people a public Kaggle
register names.

**Source:** the issue body.
It holds the certificate, 266 lines `x y t` of decimals, and a twelve-line Python
checker, each in a fenced block.
There is no repository and no attachment.
The GitHub REST interface does not show whether a body was edited; the issue’s
`updated_at` is the time of the label, so the body has not changed since 02:55:45Z, and
an edit in the nineteen minutes before that cannot be excluded.

| Object | Identity |
| --- | --- |
| Issue body as UTF-8 | 15,041 bytes, SHA-256 `aa32c19f9053fdfb5a61bf490649c85441162f957dde818a3441e0a57abd13cb` |
| Certificate, the second fenced block | 266 lines, 12,325 bytes, SHA-256 `53eccb1d65628c9838c453c814bb08b829665732230c8855bce3efa1d07293b1` |
| Reporter’s checker, the first fenced block | 12 lines, 688 bytes, SHA-256 `7a48de607c288247b53d7e5d63088cc4a661ee1818b778102af895f9684b2104` |

**Reviewed at:** `main` at `97e21b52f3`, merged with the head of `main` before the last
push, `cbac03af9b`. The issue had no row in `result-requests.yaml` when the review ran.
That merge brings its row, at triage pending under bead `think-71mg` with nothing
retained or registered, and no earlier review of it.
The row names a second open report at 266, issue #1552, which this review then read
(F10).

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the stage 4 review lane `lane-r1553` (bead `think-i3gb`). The issue says “The search,
checking and this write-up were done by Instinct, an AI assistant”, and does not say
which system Instinct is built on, so whether this reviewer shares a family with the
producer is unknown (F8). Programs, receipts and digests are in
[`packing/resources/web/fleck-1553-review-2027-01-02/`](../../../packing/resources/web/fleck-1553-review-2027-01-02/README.md).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Reporter

**Verdict: the packing is valid and proves $s(266) \le 16.822244266446$.** Three exact
decisions agree: this repository’s two maintained routes over all 35,245 pairs, and a
separate check this lane wrote.
Your own script, run unchanged, prints the same verdict.
No rung is proposed here and nothing is registered.

| Quantity | Value | Status |
| --- | --- | --- |
| Squares | 266, all distinct | verified here |
| Overlapping pairs | 0 | verified here, three ways |
| Least box the layout fits as placed | side `841112213322253/50000000000000` = 16.82224426644506 exactly | verified here |
| Claimed side | 16.822244266446, above the exact side by $9.4 \times 10^{-13}$ | verified here |
| The layout as posted inside $[0, 16.822244266446]^2$ | yes; nearest wall $4.4 \times 10^{-13}$ away | verified here |
| Least gap between two squares | about $6.2499 \times 10^{-13}$, lines 87 and 251 | verified here |
| Standing verified side on `main` | 16.8230287507564760 (T-119, Evan Daniel) | the record |
| Gain over `main` | 0.000784484311415970… | verified here |

Things for the reporter to know:

- **Your lineage statement checks out against the register (F3, F4).** Your packing
  pairs square for square, in the same line order, with the 266 rows of goodpjw2008’s
  dataset at version 373. No square moves more than 0.0724 and none turns more than
  5.04°. The dataset’s row for 266 names the people you name.
- **Your gain over the register is real and is not padding removed (F5).** The
  register’s 266 rows are themselves a valid packing under this repository’s reading,
  with $1.9 \times 10^{-13}$ of slack.
  Your side is below it by $2.88 \times 10^{-7}$.
- **Your “SquareMath” figure is this repository’s standing side cut at twelve places
  (F6).**
- **The register lists a smaller side at 266 that nobody here can check (F7).** Its
  `L_lb` column, the Kaggle per-puzzle leaderboard, reads 16.822223196328615, which is
  $2.1 \times 10^{-5}$ below your claim.
  No coordinates for it were found.
- **Your script has no count check and no exit status (F2).** With the last line removed
  it prints `265 squares, 0 overlaps, side 16.82224426644506 True` and exits 0. The
  count in the first word is the only sign.
  That does not affect this certificate.
- **The issue states no licence for the certificate (F9).**
- **Another open report states a smaller side at 266, and it reached this repository 41
  minutes before yours (F10).** Issue #1552 points to an archive whose packing at 266
  has side 16.8204008783504726, which is 0.00184 below your claim.
  An interval computation here finds that packing free of overlap.
  Whether your bound is recorded beside it is the owner’s decision under the
  report-order rule; it does not change the verdict on your certificate.

Ten findings, all notes; none blocks the verdict.
F10 bears on whether the bound is recorded.

## Claims by Status

*Verified here* means decided in exact rational arithmetic by this repository’s two
routes and by the lane’s own program, with no rounding at any step.
*Replayed* means the reporter’s script printed it when run unchanged.
*Measured* means computed by a maintained repository tool that decides resemblance or
padding and nothing about validity.
*Stated, not checked* means read in the issue or the dataset and not checked.

| Claim | Status |
| --- | --- |
| The 266 posted squares have pairwise disjoint interiors | verified here; replayed |
| They lie in a square of side 16.822244266446 | verified here; replayed |
| The least enclosing side of the layout as placed is 16.82224426644506 | verified here; replayed as a binary64 print |
| $s(266) \le 16.822244266446$ | verified here; follows from the two lines above |
| The side is below the standing verified side on `main` by 0.000784484… | verified here |
| The arrangement is the register’s at 266, moved slightly | measured |
| The register’s own 266 rows are a valid packing of side 16.8222445545306… | verified here under the `kaggle-csv` reading, on both routes, as part of the contraction measurement |
| The side is below the register’s by $2.88 \times 10^{-7}$ and beyond its padding | measured |
| The design originates with Sargis Khachatryan (avazaku), with later work by sigmaborov, Emanuele Miranda and goodpjw2008’s hopper | stated by the issue and by the dataset’s `per_n.csv`; not checked against any earlier file |
| The search used “random slight shifts and leans, followed by a linear-programming re-squeeze” | stated, not checked |
| The work was done by Instinct at C. Thomas Fleck’s request | stated, not checked |
| Issue #1552’s packing at 266 has no overlap and fits a square of side 16.82040087835047 | interval-certified here by a program of this lane at 80 digits; not decided exactly and not by a maintained route |
| Optimality, or any local-optimum property | not claimed by the issue |

## The Certificate and Its Conversion

Each line is a centre $(x, y)$ and $t = \tan(\theta/2)$. The square’s edge direction is
$u = ((1 - t^2)/(1 + t^2),\ 2t/(1 + t^2))$, a rational unit vector, so every corner is
rational and no trigonometric value is computed.
Every number in the block is a plain decimal, 15 places for the centres and 15 places or
a bare `0` for $t$; 142 squares are upright and 124 are turned, 106 of them by more than
one degree (8.55° to 32.02°).

This is the form of Evan Daniel’s certificates, which `main` has registered since T-119:
a header `n S` and then `n` rows `x y t`. The conversion is therefore one header line.
`r1553_main_routes.py` gives the posted bytes behind `266 16.822244266446` to
`devtools.evand_exact_certificates.parse`, which reads each decimal as the rational it
names and refuses a wrong count, a wrong field count or a token that is no rational
literal. Nothing is rounded.

The program decides two boxes:

- **As posted.** The posted rows in $[0, 16.822244266446]^2$. This is the claim itself.
- **The least box.** Every centre moved by the exact least corner coordinate, which is
  `1/2000000000000` on both axes, and the box of side max(x extent, y extent).
  The shifted certificate is written in the repository’s own format with `p/q` literals
  and read back, and the two are compared for equality before it is decided.

## Three Decisions

| Checker | Code | Pairs tested | Overlaps | Side | Least gap | Verdict |
| --- | --- | ---: | ---: | --- | --- | --- |
| `sqpack.witness.exact_verify`, GMP rationals | this repository’s | 35,245 | 0 | `841112213322253/50000000000000` | `657914460027463644999696327297121/1052679935110232265630628300769000000000000000` | pass in both boxes |
| `devtools.check_rational_witness_independent.check_squares`, GMP rationals | this repository’s, sharing no geometry with the first | 35,245 | 0 | the same | the same | pass in both boxes |
| `r1553_sat.py`, `Fraction` | this lane’s, standard library only | 866 within reach | 0 | the same | the same, lines 87 and 251 | accept |
| `check266.py`, `Fraction` | the reporter’s, unchanged | all | 0 | `16.82224426644506` as printed | not reported | `266 squares, 0 overlaps, side 16.82224426644506 True`, exit 0 |

The first two are the pair `devtools.evand_arrangement_reports.run_case` runs for every
registered upper bound in this format.
They agree exactly on the side, the least pair gap and the least wall clearance:
`11/25000000000000` as posted and 0 in the least box.

The lane’s program differs in method.
It builds corners and tests each edge of one square against the corners of the other by
cross products, and takes the greatest edge clearance as the pair’s gap.
The repository routes and the reporter’s script project onto face normals.
The lane’s program also skips pairs whose centres are more than $\sqrt 3$ apart, which
cannot overlap and whose gap exceeds 0.2.

The reporter’s script was read before it was run: twelve lines that open `cert266.txt`,
compute in `Fraction` and print one line.
It ran in a directory holding only the certificate, under `env -i`, with `-I`, in a
network namespace with no interface.
Its test is the separating-axis test on the four face normals and is correct for unit
squares; touching is allowed, as it is on the repository’s routes.
Its side is the extent of the layout, so it checks the claim, not a stated placement.

What the checkers share: all four read the same bytes and all use exact rationals from
the standard `fractions` module or GMP. The two repository routes share the reader and
the half-angle conversion.
The lane’s program and the reporter’s script share nothing with the repository routes or
with each other beyond the language.

## Controls

Twelve altered inputs went to every checker that accepted the original.
Each behaved as planned; the receipt is
[`out/controls.json`](../../../packing/resources/web/fleck-1553-review-2027-01-02/out/controls.json).

| Alteration | Expected | Repository routes | Lane’s check | Reporter’s script |
| --- | --- | --- | --- | --- |
| None (the posted bytes) | accept | accept | accept | accept |
| Line 251 moved towards line 87 by $62 \times 10^{-14}$ | accept | accept | accept | accept |
| The same by $63 \times 10^{-14}$ | refuse | refuse: one overlapping pair | refuse: one overlap | refuse: `1 overlaps` |
| Line 122, on the right wall, moved right by $4 \times 10^{-13}$ | accept | accept | accept | accept |
| The same by $10^{-12}$ | refuse | refuse: outside the box | refuse: side above the claim | refuse: prints `False` |
| Line 2 replaced by a copy of line 1 | refuse | refuse: gap $-1$ | refuse: repeated pose | refuse: `1 overlaps` |
| Line 1 appended, 267 lines | refuse | refuse: 267 rows | refuse: 267 lines | refuse: `267 squares, 1 overlaps` |
| Last line dropped, 265 lines | refuse | refuse: 265 rows | refuse: 265 lines | refuse only by its count (F2) |
| Line 5 with two fields | refuse | refuse | refuse | refuse: exits 1 on an exception |
| Line 5 with `nan` for $t$ | refuse | refuse | refuse | refuse: exits 1 on an exception |
| Line 146, an upright square inside the block, given $t = 0.2$ | refuse | refuse: overlaps | refuse: four overlaps | refuse: `4 overlaps` |
| The posted bytes against a claim of the exact side less $10^{-20}$ | refuse | refuse | refuse | not run: the script fixes its claim in its text |

The second and third rows, and the fourth and fifth, bracket a refusal between an
accepted and a refused input $10^{-14}$ and $6 \times 10^{-13}$ apart.
A checker with a tolerance of $10^{-12}$ would fail them.

The reporter’s script is read as accepting only when it exits 0 and prints
`266 squares, 0 overlaps, side <number> True`. That reading is this lane’s; the script
itself returns no verdict.

## Against the Record on `main`

`main` holds one upper bound at 266.

| Field | Value on `main` at `97e21b52f3` |
| --- | --- |
| Verified upper bound | 16.8230287507564760, exact `8411514375378237985354391855627/500000000000000000000000000000` |
| Result | T-119, V3/C3, registered 2026-10-07 from issue #399 |
| Credit | Evan Daniel (`found_by`), source key `[Daniel new arrangements 2026-10-07]` |
| Witness | `W-known-best-n266`, `packing/witnesses/known-best/n-266.yaml` |
| Lower bound | 16.52027976 (T-440, de Winter) |

The posted side is below the standing one by exactly
`392242155707985354391855627/500000000000000000000000000000`, about
$7.8448 \times 10^{-4}$.

**It is a different arrangement from the standing witness.** `devtools.measure_identity`
finds no symmetry of the box under which the two packings pair square for square.
Under the best assignment 125 squares move by more than 0.1, the largest move is 1.13,
and the largest turn is 32.02°. The standing witness has 38 squares turned by more than
one degree and the posted packing has 106
([`out/identity-vs-main.json`](../../../packing/resources/web/fleck-1553-review-2027-01-02/out/identity-vs-main.json)).
So `main` does not hold the design the issue credits to others, at this count.

**Other reports at 266.** One open report states a smaller side, and it came first.

- **Issue #1552** (Don Yin and Shengyuan Cai, opened 2027-01-02T01:54:36Z, 41 minutes
  before this issue) reports an archive of 1,000 packings in
  [Don-Yin/squares-in-squares](https://github.com/Don-Yin/squares-in-squares/tree/4dac0f862c094fe36a9da6ce227bb060007c2956)
  at commit `4dac0f862c094fe36a9da6ce227bb060007c2956` (2027-01-02T01:30:18Z; data under
  CC BY 4.0 by `LICENSE-DATA`). The issue text does not name 266. The archive’s
  `data/PROVENANCE.csv` lists it as `strictly_own` with `L_bound` 16.8204008783504726,
  credited “Don Yin & Shengyuan Cai (independent discovery)”, and
  `data/packings/0266.json` (16,016 bytes, SHA-256
  `2b8eee153e7bafa276a763a8b5fee473670e804dda6964e0c2e1cdc721b5ef1e`) holds 266 rows of
  binary64 centres and angles in radians.
  That side is below this issue’s claim by 0.0018433880955 and below `main` by
  0.0026279.
- **That packing is free of overlap, by an interval computation.** `r1553_other266.py`
  reads each number as the rational its decimal names and encloses the sines and cosines
  with `mpmath.iv` at 80 digits.
  All 829 pairs within reach are shown disjoint, with a least gap of at least
  $2.0866 \times 10^{-14}$ (rows 70 and 75), which is the figure the archive’s own
  `min_sat_gap_dec` column gives.
  The layout’s extent is at most 16.82040087835046978, below the stated side
  ([`out/other-report-1552-n266.json`](../../../packing/resources/web/fleck-1553-review-2027-01-02/out/other-report-1552-n266.json)).
  This is not an exact decision and not one of the maintained routes; the stage 4 review
  of #1552 is another lane’s (`think-ffk2`). It has 95 squares turned by more than one
  degree, against 106 here; the two were not compared square by square.
- **What the rule says.** Under
  [Several Reports at One Count](../../../packing/campaign/result-import.md#several-reports-at-one-count),
  a weaker report that follows a stronger one is not recorded “unless there’s some key
  reason it should be recorded”.
  Whether an archive’s count that its issue does not name is a report at that count, and
  from when, is the owner’s to say; `main`’s row for #1552 asks the same.

The others do not bear on it.

- Issue #399 is the source of T-119 and is closed.
- Issue #593 (Mykhailo Polkovskyi, open) lists 266 at 16.8230287507564746 and names Evan
  Daniel there; its row on `main` says its sides equal or trail earlier reports
  everywhere but 237.
- Issue #1279 (de Winter’s pointer to public Kaggle packings, open) lists 183 counts
  from 304 to 998 and does not include 266.

## Against the Register

The coordinator’s note for this lane says the session’s proxy refuses Kaggle.
On 2027-01-02 at 03:04Z it did not: the dataset page and Kaggle’s public dataset API
answered without a credential, and this lane read the dataset’s metadata, `per_n.csv`
and `submission.csv` at version 373 (last updated 2027-01-01T23:35:43Z, three hours
before the issue). The notebook, the earlier versions and the leaderboard were not read.

The row for 266 in `per_n.csv`:

| Column | Value |
| --- | --- |
| `L_ours` | 16.822244554530638 |
| `L_public_nb` | 16.822244794784233 |
| `L_union` | 16.822244554530638 |
| `L_lb`, `L_front` | 16.822223196328615 |
| `credit` | “sigmaborov - Certified Contact Polish (merge + polish); Emanuele Miranda (emanuelemiranda) - Squares in Squares: Check, Repair, Merge 22.0405, 1 Jan 18:41 UTC (4.6e-05 tighter, v415); Sargis Khachatryan (avazaku) - 851 Squares \| What Half-Steps Leave Behind, 1 Jan 20:17 UTC (2.1e-06 tighter, v415); wider-move hopper here 1.9e-06 (v415)” |
| `change` | search |
| `lb_team` | Cats and boxes 😼 |
| `origin` | Sargis Khachatryan (avazaku) |
| `improved_here` | 1 |

The issue’s second comparison figure, 16.822244554530638, is `L_ours` digit for digit.

**The posted packing is the register’s arrangement, moved slightly.**
`devtools.measure_identity` pairs the 266 posted squares with the register’s 266 rows
one to one, by nearest centre, under the identity symmetry and in the same line order.
The largest displacement is 0.0724 and the largest turn 5.04°. Of the 266 squares, 95
move by more than $10^{-3}$, 35 by more than $10^{-2}$ and none by more than $10^{-1}$;
81 turn beyond the tool’s $10^{-6}$ threshold; all 106 tilted squares pair with tilted
squares of the same sign
([`out/identity-vs-register-v373.json`](../../../packing/resources/web/fleck-1553-review-2027-01-02/out/identity-vs-register-v373.json)).
That matches the issue’s description, “random slight shifts and leans”, and its
statement that the arrangement is not the reporters’.

**The gain over the register is beyond the register’s padding.**
`devtools.contraction_margin` reads the register’s rows through the `kaggle-csv`
adapter, and both exact routes accept them as a packing of side 16.8222445545306375….
Shrunk to first contact that packing has side 16.8222445545304514…, a margin of
$1.86 \times 10^{-13}$. The issue’s claimed side is below the register’s by
$2.880846 \times 10^{-7}$, about 1.5 million times that margin, so the tool reports
`within_margin: false`
([`out/contraction-register-v373.json`](../../../packing/resources/web/fleck-1553-review-2027-01-02/out/contraction-register-v373.json)).
Under the owner’s option D (`think-b0w5`) the report would not be a restatement of the
register’s packing, if the register’s packing were the predecessor.
Whether it is the predecessor is an owner question, since `main` does not hold it.

## Findings

All ten are notes.

- **F1. The certificate proves the claim.** Three exact decisions agree on 266 squares,
  no overlap, and the side `841112213322253/50000000000000`. The claim rounds that side
  up at twelve places with $9.4 \times 10^{-13}$ to spare.

- **F2. The reporter’s script does not check the count and returns no status.** It
  prints whatever count it read and exits 0 on any input it can parse, including one
  with overlaps or a side above the claim.
  A reader must check the printed line.
  With a line dropped it prints a line that differs from a pass only in `265`.

- **F3. The arrangement is the register’s at 266.** Measured, as above.

- **F4. The issue’s credit statement matches the dataset’s row.** Both name Sargis
  Khachatryan (avazaku) as origin, and sigmaborov, Emanuele Miranda and the register’s
  hopper after. Nothing here checks who had the layout first.

- **F5. The gain over the register, $2.88 \times 10^{-7}$, is not padding.** Measured,
  as above. The register’s rows were decided as a packing on both routes under one
  reading of Kaggle’s angle column; that reading is the tool’s.

- **F6. The issue’s “SquareMath frontier table” figure, 16.823028750756, is the standing
  side on `main` cut at twelve places.** It is below the exact standing side by
  $4.8 \times 10^{-13}$. The site itself was not read.

- **F7. A smaller side at 266 is listed and cannot be checked.** `L_lb` is
  16.822223196328615 for the team “Cats and boxes”, $2.107 \times 10^{-5}$ below the
  claim. The dataset describes that column as the per-puzzle leaderboard side.
  No coordinates for it are in the files read.
  The claim is the smallest side at 266 for which this repository has checked a packing.

- **F8. The producer’s system is not named.** The issue says an AI assistant called
  Instinct did the search, the checking and the write-up.
  Whether it shares a family with this reviewer is unknown.

- **F9. The issue states no licence for the certificate.** The only licence it mentions
  is the register’s, CC BY 4.0, whose packing the certificate is derived from.

- **F10. An earlier open report holds a smaller packing at 266.** Issue #1552’s archive
  states 16.8204008783504726 at 266, 41 minutes earlier and 0.00184 lower, and an
  interval computation here finds its packing free of overlap.
  If that count stands as a report, the report-order rule leaves this issue’s bound
  unrecorded. The certificate reviewed here is valid either way.

## Credit and Lineage Facts

This lane proposes no credit line.
The facts a records lane would need:

- The issue asks for the credit name “C. Thomas Fleck and Instinct (Instinct is an AI
  assistant)” and says: “The arrangement is not ours.
  … Please credit the design to them.
  Our part is only the small improvement”.
- The account is `ctfleck`, with no earlier association with this repository.
- The design’s origin and the three later contributors are as the dataset’s row states
  them (F4); the dataset is goodpjw2008’s, CC BY 4.0.
- The register’s 266 at version 373 was public at 2027-01-01T23:35:43Z; the issue
  reached this repository at 2027-01-02T02:36:03Z.
- `main` credits Evan Daniel at 266 for a different arrangement.
- Issue #1552’s archive credits its smaller 266 to Don Yin and Shengyuan Cai.

## What Was Not Checked

- Who first had the layout, and the notebooks and earlier dataset versions behind the
  register’s credit line.
- The Kaggle leaderboard and any packing behind `L_lb`.
- The search the issue describes.
- Whether the packing is locally optimal or can be squeezed further; the issue does not
  claim either.
- The issue body’s edit history.
- No test was added to the repository for the altered certificates; they are rebuilt by
  `r1553_controls.py` and not retained.
- The squaremath.org page.
- Issue #1552 beyond its 266: nothing else of that archive was read, and its 266 was not
  decided exactly or compared with this packing square by square.

## Open Questions for the Owner

1. **Report order against issue #1552 (F10).** Is the archive’s 266, which its issue
   does not name, a report at 266 from 01:54:36Z? If so this issue’s bound is the weaker
   and later one. Is the refinement of the register’s design a “key reason” to record it
   anyway, or does it become a note?
2. **Is the register’s own 266 the predecessor?** It is a valid packing under the
   repository’s reading, public three hours before the issue, CC BY 4.0, and not on
   `main`. Recording it first would make this report a refinement of it, credited after
   its finders. Recording only this report would leave the design’s credit to a note.
3. **Does option D apply against a predecessor that `main` does not hold?** Measured
   against the register’s rows the report is not within margin.
4. **The credit name.** The issue names a person and an AI assistant together.
5. **The licence.** The issue states none for the certificate.
   Is the presumption for submitted material enough here, given that the certificate
   derives from a CC BY 4.0 packing by others, or should the reporter be asked?
6. **The Kaggle reading.** This lane read a public dataset that the lane’s instructions
   described as unreachable.
   If the owner prefers that such data not be read, the two receipts that name the
   register can be dropped without changing the verdict.

## Cost

| Step | CPU |
| --- | ---: |
| Both repository routes, twice (two boxes) | 6 s |
| The lane’s check and the reporter’s script | 2 s |
| Controls: twelve inputs on three checkers, run twice | 108 s |
| `measure_identity`, twice | 12 s |
| `contraction_margin` on the register’s rows | 118 s |
| The interval look at issue #1552’s 266 | 1 s |
| **Total** | **about 250 s, 0.07 CPU-hours** |

The lane’s budget was one CPU-hour.
The two local validation tiers are not in the table: `packing-validate --records` passed
its 54 steps, and `--edit` passed every step but the type floor, which ran into its 900
s deadline on a host other lanes were loading and is left to hosted CI. Scratch files,
the Kaggle downloads, the clone of issue #1552’s source and the worktree’s environment
were removed afterwards.

## Relation to the Import

Nothing is imported or registered by this review, and no campaign, register or release
record is changed.
[The packet’s README](../../../packing/resources/web/fleck-1553-review-2027-01-02/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-i3gb`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
