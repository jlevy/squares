# Flowers’s Lower Bounds at 53 and 54 by Re-Solved Line Weights (#1523, #1524): Stage 4 Review With a Replay on Both of de Winter’s Checkers

**Date:** 2026-12-31 UTC. **Subject:** issues
[#1523](https://github.com/jlevy/squares/issues/1523) (“s(53) >= 7.67612: registration
request”, filed 2026-12-31T00:33:08Z) and
[#1524](https://github.com/jlevy/squares/issues/1524) (“s(54) >= 7.73885132:
registration request”, 00:46:00Z), both by `jareth89-gif`, credit name Anthony Flowers,
both open with the label `intake`; and the one comment on #1524
([8240735412](https://github.com/jlevy/squares/issues/1524#issuecomment-8240735412),
01:34:37Z), in which the reporter raises his own bound at 54. #1523 had no comment when
read. Each claim is one certificate of weights on line segments, in the text format of
Joost de Winter’s `lower_bounds_dec22_lines`, which the reporter checked with de
Winter’s `src/check.cpp`. The issues say that AI agents of two vendors, a Claude system
and a Codex system, carried out the weight search and the replay at the reporter’s
direction.

**The material is public and was read.** Each certificate is the only file of a GitHub
gist, pinned by the issue to a revision.
This review calls them `53.txt`, `54.txt` and `54b.txt`; the last is the `54.txt` of the
comment’s gist.

| Pinned object | Identity |
| --- | --- |
| `53.txt`, #1523 | gist `d71a6955ec0bd4a1b359a011ad6e8da4` at `011450de83379489d34b4acc8722c6b9caa03eac`; 48,724 bytes, 154 lines, SHA-256 `f1a0e929be749a65ee0b9130b80b0e459f8a5540ba85b8bb79930a696933815e` |
| `54.txt`, #1524, the issue body | gist `28024d4f7749cddb268b18a0348ca6f9` at `a918fa06ada821e18fcf938b070588c6bd4fe8f3`; 45,496 bytes, 151 lines, SHA-256 `e87939cdcd16929f38492f8511ce347024d35a09432a48f1cd431c470ef5613b` |
| `54b.txt`, #1524, the comment | gist `ec7f67cfa3b8e268b2f6d08d5124b8b4` at `ab0351d229e594fdf90f30379d0af7d0cd022766`; 44,586 bytes, 151 lines, SHA-256 `96638ce0204d7bfbce11bcc223c392109bd75206c36d02ef59688b5a33afe15b` |
| The checkers | `src/check.cpp` SHA-256 `f9c5616eae49684253907c788ee85fe378a1a568112408bfefb4c5a2055ec274` (299 lines) and `src/cross.cpp` `379fee15eb2b96ec4fed730b528b75b5624c3867a11ffe90a0f8634a2927e08d` (122 lines), by Joost de Winter, MIT licence, as `main` retains them under [`packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/`](../../../packing/resources/web/de-winter-eight-lower-bounds-2026-12-25/README.md); `check.cpp` is the registered verifier `V-de-winter-1454-line-checkers` |
| De Winter’s certificates at the same counts | `witnesses/53.txt` and `witnesses/54.txt` of the same folder, the basis of `T-534` |

**Reviewed at:** `main` at `c6da1605b0` (the merge of #1525, which entered both issues
at triage). The work began at `b21fdd4157`; the final runs and the comparison with the
record were made at `c6da1605b0`.

**Reviewer:** Claude, at the tier and reasoning setting its coordinator assigned, run as
the Stage 4 review lane `lane-r1523` (bead `think-pri7`). Three parties to these claims
are of one system family: one of the reporter’s two agents, by the issues; the system
that wrote `check.cpp` under de Winter’s direction, by that folder’s README; and this
reviewer. The review of 27 December that put `check.cpp` on `main` was by an agent of
another vendor. No plan was frozen in a commit before the runs.
Programs, digests and receipts are in
[`packing/resources/web/flowers-1523-1524-review-2026-12-31/`](../../../packing/resources/web/flowers-1523-1524-review-2026-12-31/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml`, `evidence.yaml` or
`verifiers.yaml` entry and no `result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit,
supersession, retention or licence.

## Verdict

**All three certificates are the pinned files, and every figure the issues and the
comment state about them was obtained again here.** The header, the rounded total, the
threshold, the margin and the side of each were recomputed by this lane’s own program in
exact integers. `check.cpp`, taken from `main` with its registered digest and built by
the command the issues give, prints the stated line for each: `PASS`, the margin, the
regions, the boxes and the depth, all equal.

**The second checker, which the reporter did not run, also passes all three.**
`cross.cpp` passes each certificate in all 32 of its parts.

**That every unit square holds weight at least $T$ is decided by de Winter’s two
programs and by nothing else.** They share one set of estimates.
This lane’s own programs decide the counting inequality and the upright squares exactly,
and searched for a square that holds too little without finding one; the search can
refute and cannot prove.

**The margins of 8, 2 and 18 are no weakness.** They are margins of an exact integer
inequality whose rounding goes against the claim, and in each file $T$ is the least
threshold for which that inequality holds.
The room that matters is in the coverage, where each certificate passes `check.cpp` up
to a threshold about one part in a million higher and no further.
Nothing that decides `PASS` is floating-point.

**At 54 the comment’s bound is the claim that stands.**
$s(54) \ge 193471533/25000000 = 7.73886132$ is the reporter’s own later and stronger
report and implies the issue body’s $7.73885132$. Both certificates were reviewed in
full and both hold up to the same standard.

**The certificates are de Winter’s measures, re-fitted.** Each has the heights, knots
and table shape of de Winter’s certificate at the same count, and more than 99.99% of
its mass lies on segments that de Winter’s also weights.
The issues say so: “the re-solved weights at a larger side”.

**No licence is stated anywhere, so the packet retains no certificate.** It keeps their
digests and how they were fetched.

No finding is blocking or major.
What class and rung this evidence earns, whether and how the bounds are registered and
credited, and whether the files are retained are the owner’s:
[Open Questions for the Owner](#open-questions-for-the-owner).

## Claims by Status

Four classes are used: **proved** (a hand argument, read here and found complete),
**verified here** (computed by this lane’s own programs in exact arithmetic),
**replayed** (decided by a program this lane did not write, run here unmodified), and
**stated, not checked**. The replayed rows say whose program it was, and whether the
reporter had used it.

| Claim | Status |
| --- | --- |
| Each file is the one the issue pins: one commit per gist, the pinned revision its head, no later revision | Verified here |
| Each file is well formed: integers only, the header’s shape, heights and knots increasing and symmetric about the middle, no negative density | Verified here; the same by de Winter’s `audit` and by the assertions of both checkers (replayed) |
| The rounded totals are 49,858,979,584, 18,124,646,560 and 19,076,486,832, and lie 8, 2 and 18 below $nT$ | Verified here; replayed by `audit`, `check.cpp` and `cross.cpp` |
| The sides are exactly $191903/25000$, $193471283/25000000$ and $193471533/25000000$ | Verified here |
| Each side exceeds the largest lower bound `main` holds at its count, by the amount stated | Verified here |
| A non-negative weight on segments with total $C < nT$, of which every closed unit square in the board holds at least $T$, gives $s(n) \ge L$ | Proved (de Winter’s `PROOF.md`, Section 1; read here) |
| Every upright unit square in each board holds at least $T$ | Verified here, exactly |
| Every unit square at every position and angle holds at least $T$ | Replayed: `check.cpp`, the program the reporter used, with his counts; `cross.cpp`, which he did not use. Not decided by a method independent of de Winter’s estimates |
| The estimates both checkers share (`PROOF.md`, Section 3) | Stated here, not re-derived; read line by line in the review of 27 December, which this review relies on |
| No 64-bit sum in `check.cpp` can overflow on these three files | Verified here (the exact largest window weight is below $2^{62}$); replayed with integer traps under two compilers |
| “A damaged copy (one weight set to −1) was refused, exit 2” | Replayed: exit 2 from both checkers, and refused by `audit` |
| “Built with clang++ on Windows”, with these counts | The counts are replayed on Linux with GCC and with Clang; the reporter’s own run is stated, not checked |
| “Our contribution is the re-solved weights at a larger side” | Verified here as a description of the files; how the weights were found is stated, not checked |
| $s(53) \ge 7.67612$, $s(54) \ge 7.73885132$, $s(54) \ge 7.73886132$ | Each follows from the rows above; its weakest row is the coverage, which is replayed |

## Cost

The lane used about 2.5 CPU-hours of its 4 on research computing, on two cores of a
machine shared with other lanes.
One plain run of `check.cpp` on a certificate takes 8 to 12 CPU-seconds, and one of
`cross.cpp` 1.5 to 3.5 CPU-minutes.
One pass of every program over the three files, which is what the receipts hold, is 69
CPU-minutes and about 45 minutes of wall time; the table of every run is in
[What I Ran](#what-i-ran).
The rest went on a first pass over the two files of the issue bodies, before the comment
arrived, and on locating finding F4. The review adds 11 programs and 18 receipts under
`packing/resources/web/` and this document, and no test, check or record to any
validation tier.

## Scope and Order of Work

The lane read the two issues first, as data, then fetched the two certificates of the
issue bodies and read them as numbers.
It read de Winter’s `PROOF.md`, `verify.py`, `check.cpp`, `cross.cpp`, `tests/damage.py`
and `tests/probe.cpp` on `main`, and the review of 27 December that registered `T-534`.
It then wrote its programs and ran them in this order: custody, the exact arithmetic,
the replay, the controls, the search for a light square.
The comment on #1524 arrived while the controls were running.
Its certificate was fetched under the same rules and every program was run again on all
three files, so the receipts in the packet are of one pass over the three.

The controls the coordinator’s brief named were fixed before anything ran: a weight
changed so that the margin turns negative, a segment moved, the side raised by one unit
of the claim. The others were added as the work went, and one of them, the emptied inner
segment, after the first controls had shown that most refusals came from the counting
assertion and not from the coverage.

On `main` the lane read the triage records of both issues after its own comparison had
run; they agree with it (see
[The Claims Against the Record](#the-claims-against-the-record-on-main)). It read no
other review in progress.
Nothing in either issue, the comment, the three gists or their pages addressed the
reviewer or asked for anything beyond registration.

## What the Issues Claim

Three lower bounds, each “a lower bound only”:

- **#1523:** $s(53) \ge 191903/25000 = 7.67612$, by `53.txt`, of total rounded weight
  49,858,979,584, eight below 53 times the threshold 940,735,464.
- **#1524, the body:** $s(54) \ge 193471283/25000000 = 7.73885132$, by `54.txt`, of
  total 18,124,646,560, two below 54 times 335,641,603.
- **#1524, the comment:** $s(54) \ge 193471533/25000000 = 7.73886132$, by a second file,
  of total 19,076,486,832, eighteen below 54 times 353,268,275. “Small improvement to
  this request.”

For each the reporter states the line de Winter’s unmodified `src/check.cpp` printed,
that de Winter’s exact weight audit accepted the file, and that a copy with one weight
set to −1 was refused.
The command given is
`g++ -O3 -std=c++17 -pthread -o check src/check.cpp && ./check 53.txt 2`, with the
remark “our run was built with clang++ on Windows”.

The issues state their own limits, and this review found them accurate: “The checker and
the method are both de Winter’s; we have no independent checker of our own for this
form”, and “`cross.cpp` was not run.
No formalisation. No outside party has checked it.”
The lineage line of #1523 reads: “Builds directly on de Winter’s weighted-line method
and published 53 certificate (#1454, #1325); credit to him for the method.
Our contribution is the re-solved weights at a larger side.”
#1524 says the same of the 54 certificate and names #1454 alone.
The disclosure: “AI assistance.
Yes.
The weight search and the replay were carried out by AI agents (Claude and Codex) at
my direction.” The credit line: “Anthony Flowers, independent researcher (GitHub
@jareth89-gif).”

Neither issue claims a packing, an exact value, a new method or a new checker.

## The Claims Against the Record on `main`

`T-534` (Joost de Winter, #1454, `V3`/`C3`) holds the reported and the verified lower
bound of both case records.
Nothing else on `main` claims more at either count.

| Count | `main` holds | Claimed | Gain | Best packing on `main` | Gap before | Share of the gap |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 53 | $383799713/50000000 = 7.67599426$ | $191903/25000 = 7.67612$ | $6287/50000000 = 0.00012574$ | 7.82287566 | 0.14688 | 0.086% |
| 54, the body | $193464033/25000000 = 7.73856132$ | $193471283/25000000 = 7.73885132$ | $29/100000 = 0.00029$ | 7.84666719 | 0.10811 | 0.27% |
| 54, the comment | the same | $193471533/25000000 = 7.73886132$ | $3/10000 = 0.0003$ | 7.84666719 | 0.10811 | 0.28% |

The gains are the ones the issues state.
The comment’s bound is $1/100000$ above the body’s. Each claim stays below the best
packing’s side, so none contradicts an upper bound.
A lower bound at $n$ is also one at every larger count; `main` already holds
$s(54) \ge 7.73856132$ above the claim at 53 and
$s(55) \ge 48649389/6250000 = 7.78390224$ above both claims at 54, so no other case
moves.

The triage records of 31 December (`think-wce7`, `think-9h4f`) state the same bounds on
`main` and the same gains.
They were written from the issue bodies before the comment and say the certificates were
not downloaded.

## Material and Identity

Each gist was cloned once into a fresh directory without a checkout, and the file was
written from the Git blob.
The first two were cloned again when the third was fetched, with the same bytes.
Nothing from a clone was run.

- **Each gist has one commit.** It is the pinned revision, the gist’s `HEAD` and its
  only branch, and it holds one file.
  The gist pages show a revision count of 1. No later revision existed at 01:55Z on 31
  December.
- **The commits are dated three or four seconds before the issue or comment that names
  them** (00:33:04Z, 00:45:56Z, 01:34:34Z), under the author name Anthony Flowers.
- **The files are plain.** Digits, spaces and newlines only; the header of each is the
  one the issue quotes.
- **No licence.** No gist has a licence file, and no issue, comment or gist description
  states one. A public gist without a licence grants no right to redistribute, so the
  packet keeps digests and the acquisition record and not the files.
- **The API for gists was refused** to this session and was not routed around; the
  revision history comes from the clones and the public pages.

The checkers are not the reporter’s. They were taken from `main`, where they have been
pinned by digest since 25 December, six days before these certificates were committed.
De Winter’s repository at its head of 31 December has the same blobs.

## What a Certificate of This Form Proves

The argument is de Winter’s `PROOF.md`, and it is short.
Put a non-negative weight on finitely many segments in a board of side $L$, of total
$C$. If every closed unit square in the board, at every position and angle, holds weight
at least $T$, and $C < nT$, then $s(n) \ge L$: were $n$ squares to fit in a smaller
board, a dilation to side $L$ would pull them strictly apart, the $n$ closed squares
would be disjoint, and they would hold at least $nT > C$ between them.
The dilation is why the conclusion is the weak inequality.

A file gives the side $N$, the threshold $T$, $h$ heights, $k + 1$ knots and a table of
densities, all integers in units of $1/G$ with $G = 10^9$. The same table is laid on the
horizontal lines at the heights and on the vertical lines at the same abscissas, so the
weight has the eight symmetries of the board.
Two things then have to hold:

1. **The count.** $C = 2 \sum_{ij} \lceil w_{ij} (K_j - K_{j-1}) / G \rceil < nT$, in
   exact integers. Each segment’s mass is rounded up, so $C$ is at least the true total.
2. **The coverage.** Every unit square holds at least $T$. The checkers cut the slopes
   and the centres into boxes, bound the weight in each box from below by integer
   interpolation with every bound rounded down, and halve a box whose bound is below the
   target until all pass.

The first is a finite computation anyone can repeat.
The second is where the mathematics is, and the estimates it uses (the chord of a square
on a line, the wall, the interpolation) are those of `PROOF.md`, Section 3.

## The Replay

`check.cpp` and `cross.cpp` were taken from `main`; the replay program refuses to build
unless their SHA-256 equal the folder’s `SHA256SUMS` and `check.cpp`’s equals the digest
in `verifiers.yaml`. Every run had an empty environment and no network.

**Every stated figure was obtained.** “Here” is `r1523_arith.py` for the first five rows
of each file and `check.cpp`, built by the issues’ command with GCC 13.3, for the rest.

| File | Figure | Stated | Here |
| --- | --- | --- | --- |
| `53.txt` | count, side in units of $1/G$ | 53, 7,676,120,000 | 53, 7,676,120,000 |
|  | threshold $T$ | 940,735,464 | 940,735,464 |
|  | rounded total $C$ | 49,858,979,584 | 49,858,979,584 |
|  | $nT - C$ | 8 | 8 |
|  | side as a fraction | $191903/25000$ | $191903/25000$ |
|  | `check.cpp` | `PASS`, margin 8 | `PASS`, margin 8 |
|  | regions, boxes, depth | 250002, 1267739, 51 | 250002, 1267739, 51 |
|  | de Winter’s `audit` | accepted | accepted, cost 49,858,979,584 |
|  | a density set to −1 | refused, exit 2 | refused, exit 2 |
| `54.txt` | count, side in units of $1/G$ | 54, 7,738,851,320 | 54, 7,738,851,320 |
|  | threshold $T$ | 335,641,603 | 335,641,603 |
|  | rounded total $C$ | 18,124,646,560 | 18,124,646,560 |
|  | $nT - C$ | 2 | 2 |
|  | side as a fraction | $193471283/25000000$ | $193471283/25000000$ |
|  | `check.cpp` | `PASS`, margin 2 | `PASS`, margin 2 |
|  | regions, boxes, depth | 227997, 798503, 44 | 227997, 798503, 44 |
|  | de Winter’s `audit` | accepted | accepted, cost 18,124,646,560 |
|  | a density set to −1 | refused by both | refused, exit 2 |
| `54b.txt` | count, side in units of $1/G$ | 54, 7,738,861,320 | 54, 7,738,861,320 |
|  | threshold $T$ | 353,268,275 | 353,268,275 |
|  | rounded total $C$ | 19,076,486,832 | 19,076,486,832 |
|  | $nT - C$ | 18 | 18 |
|  | side as a fraction | $193471533/25000000$ | $193471533/25000000$ |
|  | `check.cpp` | `PASS`, margin 18 | `PASS`, margin 18 |
|  | regions, boxes, depth | 227997, 1954911, 55 | 227997, 1954911, 55 |
|  | de Winter’s `audit` | accepted | accepted, cost 19,076,486,832 |
|  | a density set to −1 | refused | refused, exit 2 |

The line `check.cpp` prints was the same, digit for digit, from four builds: the issues’
command, run with one thread and with two; the same with `-march=native`; Clang 18 with
`-fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`; and GCC
at `-O1` with the same traps.
No trap fired. The reporter’s counts from Clang on Windows are therefore the counts of
GCC and Clang on Linux.
The verdict is integer arithmetic and has to agree everywhere; the box counts also
depend on floating-point choices, and they agreed as well.
A fifth build, GCC at `-O3` with the traps, also passes but with other box counts; that
is finding F4 and does not touch the verdict.

**The audit.** The issues’ “exact weight audit” is the function `audit` of de Winter’s
`verify.py`. Its script reads only its own folder, so `r1523_audit.py` calls the
function, unmodified, on each certificate.
It accepts all three with the costs above and refuses the copy with a density of −1. It
tests the header, the order, the symmetry and $0 < C < nT$; it is the same computation
as this lane’s, by another hand, and says nothing about coverage.

**The second checker.** `cross.cpp` was run in its 32 parts, plain and with GCC’s traps,
and passes every part of every file:

| File | Roots | Nodes | Depth | Margin | CPU |
| --- | ---: | ---: | ---: | ---: | ---: |
| `53.txt` | 67,318 of 67,318 | 7,076,576 | 38 | 8 | 3.4 min |
| `54.txt` | 60,232 of 60,232 | 2,862,650 | 33 | 2 | 1.4 min |
| `54b.txt` | 60,232 of 60,232 | 2,858,100 | 41 | 18 | 1.5 min |

**The baseline.** The same builds on de Winter’s own certificates at 53 and 54 print the
counts of the review of 27 December (250182, 1176784, 36 and 228933, 774528, 33), which
was made with Apple Clang on another architecture.

## The Arithmetic and the Margins

A margin of 2 in a total of eighteen thousand million invites the question of whether
the claim rests on rounding.
It does not, for three reasons that were each checked.

**The count is exact and rounds against the claim.** $C$ adds each segment’s mass
rounded up to a whole unit, in 128-bit integers in both C++ programs (`check.cpp` line
259, `cross.cpp` line 99) and in unbounded integers in `verify.py` and here.
The true totals are smaller than $C$ by the rounding:

| File | $nT - C$ | True total, units of 1 | Rounding of $C$, units of $1/G$ | $nT$ minus true total, units of $1/G$ | Relative |
| --- | ---: | ---: | ---: | ---: | ---: |
| `53.txt` | 8 | 49.858978487028 | 1,096.972 | 1,104.972 | $2.2 \cdot 10^{-8}$ |
| `54.txt` | 2 | 18.124645620718 | 939.282 | 941.282 | $5.2 \cdot 10^{-8}$ |
| `54b.txt` | 18 | 19.076485986490 | 845.510 | 863.510 | $4.5 \cdot 10^{-8}$ |

**The margin is small because $T$ was chosen as small as the count allows.** In all
three files $T = \lfloor C/n \rfloor + 1$, the least integer with $nT > C$. A smaller
threshold is easier to cover, so a search that fixes the weights and then sets $T$ ends
at exactly this value, and $nT - C$ is then whatever is left below one multiple of $n$.
De Winter’s own certificates at these counts have margin 10. The size of the margin
carries no information about how safe the certificate is.

**Nothing that decides `PASS` is floating-point.** In `check.cpp` the comparison that
passes a box is between 64-bit integers, with the bound rounded down.
Its floating-point values choose which side of a box to halve (lines 234 to 238), which
lines to compute again (lines 81, 103 and 157 to 164) and when to give up early on a box
(line 188), and a square root’s first guess, which integer loops then correct (line 59).
Each of these can cost time and none can make a box pass; the review of 27 December
reached the same reading.
`cross.cpp` has no floating-point value outside that corrected guess and its printed
messages. The identical counts from builds that differ in vector width, in fused
multiplication and in compiler agree with this.

The integer comparison does have to be exact.
A diagnostic that includes the unmodified `check.cpp` through its own `PROBE` hook shows
that among the boxes that pass, the least excess of the bound over the target is
$4.6 \cdot 10^{-10}$, $1.8 \cdot 10^{-9}$ and $1.6 \cdot 10^{-11}$ of the target for the
three files. A box is halved until it passes, so this is how fine the subdivision went,
not a measure of slack; it does mean the verdict has no tolerance to absorb a bound
rounded the wrong way.

**No sum overflows.** `check.cpp` line 264 asserts that twice a crude bound on the
weight of a 1.415 by 1.415 window stays below $2^{63}$, while `part()` at line 213 adds
two such sums before halving, which needs $2^{62}$; that is finding F1 of the review of
27 December. The exact largest weight of a closed window of that size, both directions
counted, is:

| File | Exact largest window weight | Of $2^{62}$ | Twice the one-direction maximum | The checker’s own figure | Largest corner sum seen |
| --- | ---: | ---: | ---: | ---: | ---: |
| `53.txt` | $3.6335 \cdot 10^{18}$ | 0.788 | $3.641 \cdot 10^{18}$ | $5.358 \cdot 10^{18}$ | 0.353 of $2^{62}$ |
| `54.txt` | $1.2937 \cdot 10^{18}$ | 0.281 | $1.352 \cdot 10^{18}$ | $1.782 \cdot 10^{18}$ | 0.125 of $2^{62}$ |
| `54b.txt` | $1.3616 \cdot 10^{18}$ | 0.295 | $1.423 \cdot 10^{18}$ | $1.876 \cdot 10^{18}$ | 0.131 of $2^{62}$ |

All three are below $2^{62}$, so the closing argument of that finding holds here as it
did for `T-534`. For `53.txt` the checker’s own figure is above $2^{62}$, as it was for
all eight of de Winter’s files; for the two files at 54 even that figure is below.
The column “twice the one-direction maximum” is the quantity the review of 27 December
tabulates as the exact maximum: it bounds the true maximum from above, and for de
Winter’s 53 and 54 it gives that review’s $3.869 \cdot 10^{18}$ and
$4.025 \cdot 10^{18}$ where the joint maximum is $3.861 \cdot 10^{18}$ and
$3.852 \cdot 10^{18}$.

**The upright squares were decided here without the checker.** For axis-parallel unit
squares the weight is piecewise linear in the corner with jumps where an edge meets a
line, and its infimum over the closed squares is a finite exact computation.
It is $1.000244\,T$, $1.000600\,T$ and $1.000595\,T$ for the three files, over 90,525,
86,320 and 86,320 cells, none below $T$. This is one slice of the coverage, and by these
figures not the tight one.

## How Much Room the Coverage Has

Two measurements bracket the least weight any unit square holds.

**From below, by the checker.** Keeping the weights and raising only the threshold,
`check.cpp` still passes up to $T + d$ and no further:

| File | Largest $d$ that passes | Relative to $T$ | `cross.cpp` at $T + d$ | $nT - C$ at $T + d$ |
| --- | ---: | ---: | --- | ---: |
| `53.txt` | 1,490 | $1.58 \cdot 10^{-6}$ | passes, all 32 parts | 78,978 |
| `54.txt` | 365 | $1.09 \cdot 10^{-6}$ | passes, all 32 parts | 19,712 |
| `54b.txt` | 587 | $1.66 \cdot 10^{-6}$ | passes, all 32 parts | 31,716 |

One step higher `check.cpp` ends `UNDECIDED`, which is a box it could not pass within
its depth and not a square shown to be light.

**From above, by search.** `r1523_poses.py` uses no estimate of de Winter’s. It
evaluates the weight a rotated unit square holds from the definition: three million
random poses in binary64, a descent from the 400 lowest of them and from 1,500 poses
taken from the boxes `check.cpp` halved most, then the 60 lowest poses again in exact
rational arithmetic, with the angle given by a rational half-angle tangent so that the
square is exactly a unit square.

| File | Poses tried | Exact poses below $T$ | Lowest exact weight | Above $T$, units of $1/G$ |
| --- | ---: | ---: | ---: | ---: |
| `53.txt` | 15.9 million | 0 of 60 | $1.0000051255\,T$ | 4,821.8 |
| `54.txt` | 15.9 million | 0 of 60 | $1.0000118323\,T$ | 3,971.4 |
| `54b.txt` | 15.9 million | 0 of 60 | $1.0000017868\,T$ | 631.2 |

So the least weight any unit square holds is at most 5.1, 11.8 and 1.8 parts in a
million above $T$ for the three files, and if the checkers are sound it is at least 1.6,
1.1 and 1.7 parts in a million above.
For `54b.txt` the two measurements nearly meet: `check.cpp` proves $T + 587$ and the
search found a square at $T + 631.2$, so there the checker’s bound is within
$1.3 \cdot 10^{-7}$ of a weight that is attained.
The lowest squares found are tilted, at 44.3°, 36.1° and 43.7°, not upright.
A search that finds nothing proves nothing.
What it adds is a test the checker could have failed: `check.cpp` asserts that no square
holds less than $T + d$, and one pose found below that would refute it.
None was found; the lowest lie 3,332, 3,606 and 44 units of $1/G$ above the largest
thresholds the checker passes.

**De Winter’s own certificates have far more room.** The same bisection on his files at
53 and 54 passes up to $T + 30{,}857$ and $T + 440{,}720$, which is $3.1 \cdot 10^{-5}$
and $4.4 \cdot 10^{-4}$ of $T$, with `cross.cpp` passing at both.
The new certificates leave about a twentieth and a four-hundredth of that.
They are tuned close to the checker, as a search that raises the side until the program
just passes will be, and that is why the next two sections matter.

## Damaged Certificates

Every damaged copy was built from the pinned file, audited by this lane’s arithmetic to
say what the damage did to the count, and given to both checkers.
A control is refused when the program exits non-zero and prints no `PASS`.

| Control | What it does to the count | `check.cpp` | `cross.cpp` |
| --- | --- | --- | --- |
| One density raised by the least amount that brings $C$ above $nT$ (+14, +1 and +33 units: margins −8, −6, −6) | margin negative | assertion, line 260 | assertion, line 100 |
| One density raised by one unit so that $C = nT$ (`53.txt` only; the others have no such entry) | margin 0 | assertion, line 260 | assertion, line 100 |
| The threshold lowered by one unit | margins −45, −52, −36 | assertion, line 260 | assertion, line 100 |
| One square fewer in the header | margin negative | assertion, line 260 | assertion, line 100 |
| The side raised by one unit of the claim’s last decimal ($10^{-5}$ at 53, $10^{-8}$ at 54), the upper half of the heights and knots moved with it | margins −141,324, −134, −118 | assertion, line 260 | assertion, line 100 |
| The side raised by 2 units of $1/G$, the least the format allows, in the same way | margins −136, −82, −66 | assertion, line 260 | assertion, line 100 |
| The side raised in the header alone, by 1 and by 2 | unchanged | assertions, lines 251 and 253 | assertions, lines 91 and 93 |
| One knot moved by one unit, its mirror image left | unchanged | assertion, line 254 | assertion, line 94 |
| The line at height 1 and its mirror image moved inward by $10^{-3}$, and by $10^{-6}$ | unchanged | `UNDECIDED`, region 0 | `UNDECIDED` |
| The same lines moved by one unit of $1/G$ | unchanged | assertion, line 277 | assertion, line 109 |
| The heaviest line 3% lighter | margin larger | `UNDECIDED`, region 0 | `UNDECIDED` |
| The heaviest segment on a line more than two units from the walls, which is on the line at height 3, set to zero | margin larger | `UNDECIDED`, region 284 or 275 | `UNDECIDED` |
| The threshold raised by 0.1% | margin larger | `UNDECIDED`, region 0 | `UNDECIDED` |
| One density set to −1, the reporter’s own control | unreadable | exit 2, “cannot read the witness” | exit 2 |

**All 46 controls were refused by both programs, and none passed**: 16 for `53.txt` and
15 for each of the others.
Three things about what they show:

- **The three controls the brief asked for are refused, but two of them by the count,
  not the coverage.** Raising a weight or the side makes $C$ exceed $nT$ at once,
  because $T$ is already minimal; the programs stop at the counting assertion before any
  geometry runs. The moved segment is refused by the symmetry assertion when it is moved
  alone, and by the coverage when it is moved with its mirror image.
- **Five controls keep the count satisfied and test the coverage**: the two moved lines,
  the lighter line, the emptied segment and the raised threshold.
  All are refused. The emptied segment is the only one not caught in the first region; it
  lies in the middle of the board.
  The move by one unit of $1/G$ is refused earlier, by an assertion on the least gap
  between cuts, and tests neither.
- **A line moved by one millionth of a unit is refused.** The heavy lines sit at
  whole-number distances from the walls, where an upright square pushed into the corner
  still holds the line at height 1 on its far edge.
  Moved inward by a millionth, the line is out of that square’s reach, and both checkers
  stop in the first region, which is that corner.

The bisection of the last section is the finest control: one unit of threshold beyond
the largest passing value is not passed.

## The Certificates Against de Winter’s

The issues say the certificates build on de Winter’s published ones.
The files bear this out in detail.

| Quantity | `53.txt` | `54.txt` | `54b.txt` |
| --- | ---: | ---: | ---: |
| Heights and knots, against de Winter’s | 302 and 153, the same | 296 and 155, the same | 296 and 155, the same |
| Side above de Winter’s, units of $1/G$ | 125,740 | 290,000 | 300,000 |
| Lower-half heights unmoved, moved | 3, 148 | 3, 145 | 3, 145 |
| Lower-half knots unmoved, moved | 4, 74 | 4, 75 | 4, 75 |
| Order of all heights and knots merged | the same | the same | the same |
| Threshold over de Winter’s | 0.940940 | 0.335838 | 0.353475 |
| Nonzero densities: new, de Winter’s, in both | 6,009, 2,489, 2,430 | 5,168, 2,629, 2,331 | 4,335, 2,629, 2,290 |
| Median ratio of a density to de Winter’s | 0.941259 | 0.335728 | 0.353373 |
| Share of the mass on segments de Winter’s also weights | 99.9956% | 99.9980% | 99.9976% |
| Mass that differs, segment by segment, as a share of the whole | 0.0065% | 0.0110% | 0.0121% |
| True total over threshold, new and de Winter’s | 52.99999883, 52.99999001 | 53.99999720, 53.99998952 | 53.99999756, 53.99998952 |

Masses are compared in units of each file’s own threshold, segment by segment in the
order of the tables.
Three things follow.

- **The skeleton is de Winter’s.** The number of heights and knots, their order and the
  table’s shape are unchanged.
  De Winter’s heights sit at multiples of $1/24$ from either wall; the new files keep
  the whole-number lines where they were, move the far side’s lines out with the wall,
  and shift the lines between by amounts from zero to the whole difference of the sides.
- **The measure is de Winter’s to one part in ten thousand, at another scale.** Every
  density is multiplied by about the ratio of the thresholds, and after that the two
  measures differ, segment by segment, in about 0.01% of the mass.
  The reporter’s files add two to three and a half thousand light segments that de
  Winter’s leaves empty, which together carry 0.002% to 0.004% of the mass.
- **What changed is how much room is left.** De Winter’s certificates pass `check.cpp`
  with the threshold raised by $3.1 \cdot 10^{-5}$ and $4.4 \cdot 10^{-4}$; the new ones
  by about $10^{-6}$ (see
  [How Much Room the Coverage Has](#how-much-room-the-coverage-has)). The new densities
  are also fitted to the rounding of the count: `53.txt` loses 1,097 units to rounding
  up over 47,608 terms, where de Winter’s loses 9,980 over 19,644, the half unit a term
  that unfitted values give.
  The larger sides are consistent with spending room de Winter’s certificates left, on
  his lines.

`54b.txt` stands to `54.txt` as a further step of the same kind: the same skeleton, the
side 10,000 units larger, 895 of the light segments dropped and 62 added, and 0.0016% of
the mass moved.

“Re-solved weights at a larger side” is therefore an accurate description.
How the re-solving was done is not published and no check here needs it.

## What the Checkers’ Independence Amounts To

The reporter did not write the program that accepts his certificates, and that program
had been reviewed on `main` before he used it.
It is worth being exact about what that gives.

**What it gives.**

- **The checker could not have been fitted to the certificates.** `check.cpp` has been
  pinned by digest on `main` since 25 December, and the replay here used those bytes.
  A claimant who writes both a certificate and its checker can share one mistake between
  them; that failure is excluded.
- **The checker has had one adversarial reading.** The review of 27 December read
  `PROOF.md`, `check.cpp` and `cross.cpp` line by line, replayed eight certificates with
  traps and ran controls, and the owner registered the result at `V3`/`C3`. This review
  read the same files and found nothing against that reading, without repeating it.
- **A second implementation agrees.** `cross.cpp` keeps separate arithmetic: 128-bit
  integers throughout, every segment by itself, every box from scratch, no reuse between
  boxes and no floating-point heuristic.
  A mistake in `check.cpp`’s vector code, its reuse of bounds, its overflow guard or its
  heuristics would not be shared.
  The reporter did not run it, so its three passes are new evidence and not a repetition
  of his.

**What it does not give.**

- **Independence from the producer.** In the record’s sense, `check.cpp` is the code the
  result’s producer used: the weights were searched until this program passed.
  A replay with it shows that the stated run is real and repeatable on another machine
  and compiler. It adds nothing about whether the program is right.
- **Protection against a search that finds the checker’s weak point.** Fitting a
  certificate to a fixed checker is the reverse risk of the one excluded above.
  An optimiser that pushes the side up until the program barely passes is the process
  most likely to land on an unsound corner, if there is one.
  These certificates pass with about one part in a million to spare, which is where such
  a corner would be used.
  What stands against it here is `cross.cpp`, the controls, and a search that found no
  square below $T$, nor below the highest threshold either checker passes.
- **A second method.** Both programs take their bounds from `PROOF.md`, Section 3, and
  make their first cuts in the same places.
  An error in an estimate would pass both.
  No program that decides coverage without those estimates exists in the record or was
  written here.
- **A human reading.** The checker’s author worked through an AI system, its reviewer
  was an AI agent, the reporter’s search and replay were done by AI agents, and this
  review is by one.

The class this adds up to is the one `T-534` was given for de Winter’s own certificates,
with one difference in each direction: here the certificates’ producer is not the
checkers’ author, and here the certificates were tuned against the checker by a third
party. Whether that is the same rung is the owner’s question 1.

One more fact bears on it.
De Winter’s certificates at these counts, two of the eight on which the checker was
reviewed, leave it twenty to four hundred times the room these do.
At 53 and 54 the review of 27 December therefore did not see the checker work this close
to its own limit, and the three files here do.

## Findings

No finding is blocking or major.
File and line are at the pins above.

**F1, minor: no licence on the certificates.** None of the three gists has a licence
file, and neither issue, the comment nor a gist description grants any right.
`main` could record the digests and the bounds; it could not retain the files, and a
gist can be edited or deleted by its owner.
The evidence for a registered bound would then live only in a third party’s mutable
store. De Winter’s folder, by contrast, carries an MIT licence and is retained whole.

**F2, minor: the reporter ran one of the two checkers.** Both issues say “`cross.cpp`
was not run”, and so does the comment.
It was run here and passes all three files, so nothing follows for the claims; a report
of this form would be stronger with it, and it costs one and a half to three and a half
CPU-minutes per file.

**F3, note: the certificates are tuned to within about $10^{-6}$ of `check.cpp`’s own
limit.** See [How Much Room the Coverage Has](#how-much-room-the-coverage-has).
It is no defect of the certificates.
It is the reason the checker’s soundness carries the whole claim, and the reason a
second method would be worth more here than for a certificate with room to spare.

**F4, note: GCC 13.3 at `-O3` with the signed-overflow trap gives other box counts for
`check.cpp`, and the cause is a wrong value at lines 196 to 197.** With
`g++ -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`
the three files pass with 1,967,325, 1,317,615 and 2,586,954 boxes at depths 57, 54 and
58, against 1,267,739, 798,503 and 1,954,911 at 51, 44 and 55 from every other build; de
Winter’s own files at 53 and 54 show the same effect.
No trap fires. `r1523_trapdiff.py` prints the inputs and results of the early-exit test
for one region in both builds: the inputs are identical, the plain build’s vector `two`
(`check.cpp` lines 196 to 197) equals the source’s arithmetic recomputed in Python, and
the trapping build’s does not, while `one` and `avg` agree in both.
The early exits at line 198 rise from 133,418 to 496,553, and the instrumented trapping
build counts two boxes fewer than the uninstrumented one, so its count moves with
unrelated changes to the code.
I read this as a code-generation fault of that compiler at that level with that
sanitiser on the vector type, and did not take it further.
The value feeds only a decision to give up on a box, so it can add boxes and cannot pass
one. Clang with the same traps and GCC at `-O1` with them give the plain counts, and
those are the trapping builds this review relies on.
Anyone who follows finding F2 of the review of 27 December and replays with GCC’s
sanitiser will see counts that differ from the stated ones for this reason.

**F5, note: the earlier review’s “exact max $1.415^2$ weight” column is an upper bound,
not the exact maximum.** It equals twice the largest weight of one direction (see
[The Arithmetic and the Margins](#the-arithmetic-and-the-margins)). The conclusion it
supports, that the weight is below $2^{62}$, is unaffected, since the true maximum is
smaller.

**F6, note: the controls the brief named test the count more than the coverage.** With
$T$ minimal, any increase of a weight or of the side fails the counting assertion before
the geometry is reached.
This review added controls that keep the count satisfied.
It is a remark on this review’s own design, not on the source.

**F7, note: `tests/damage.py` and the reporter’s control both exercise `check.cpp`
only**, as the review of 27 December already noted for the former.
Every control here was run on both programs.

## Questions for the Reporter

1. Under what licence do you offer the three certificate files?
   Without one the project can record their digests and cannot keep the files.
2. Does the comment’s certificate replace the one in the body of #1524, or do you ask
   for both to be recorded?
3. Would you run `cross.cpp` on your files and state its line (F2)?
4. Were the heights and knots moved by a rule, or re-optimised with the weights?
   The files show the whole-number lines kept and the others shifted by varying amounts.
5. Do you expect further raises at these counts?
   The second certificate at 54 came 49 minutes after the first.

## Open Questions for the Owner

None is decided here.
The triage records (`think-wce7`, `think-9h4f`) already ask whether the bounds are
registered before review, for the class and rung, and for the credit.

1. **Registration and rung.** Whether the bounds are registered, and at what
   verification and confirmation rung.
   What exists: the pinned files; the count and the upright slice verified here in exact
   arithmetic; coverage replayed with both of de Winter’s checkers, with integer traps,
   with every stated figure reproduced; 46 damaged copies refused by both; a search that
   found no light square; no second method for coverage; no human reading.
   `T-534` was registered at `V3`/`C3` on a replay of the same two programs.
   The differences from that case are set out in
   [What the Checkers’ Independence Amounts To](#what-the-checkers-independence-amounts-to).
2. **Which claim at 54.** The comment’s $193471533/25000000$ is the reporter’s later and
   stronger report and implies the body’s. Whether the body’s bound and certificate are
   recorded at all, as history or as a superseded value, or only the comment’s.
3. **Supersession of `T-534` at 53 and 54, and how the earlier holder is shown.**
   `T-534` is one entry for eight counts; a registration would take the reported and the
   verified lower lane of two of them, six days after de Winter reported them, by
   0.00012574 and 0.0003. How the case records of 53 and 54 and `T-534` itself show de
   Winter as the earlier holder is the owner’s.
4. **The lineage credit to de Winter.** The issues credit him “for the method” and name
   his published certificate.
   The files show more than a shared method: the same heights, knots and table, and
   99.99% of the mass on his segments.
   Whether the entry credits de Winter for the method alone, or also names his
   certificates as the starting point of these, and in what words.
5. **The credit name and the AI disclosure.** The reporter asks for “Anthony Flowers,
   independent researcher (GitHub @jareth89-gif)” and discloses that AI agents of two
   vendors did the search and the replay at his direction.
   He is new to the record.
   How the entry words the credit and the disclosure is the owner’s.
6. **Retention and licence.** Whether to ask the reporter for a licence before anything
   is registered; whether a bound may be registered on digests of files the project does
   not hold; and, if a licence is given, where the certificates are kept.
   A gist carries no licence unless it states one, and these state none (F1).
7. **Further small raises.** Two certificates at 54 arrived within the hour, 0.00001
   apart, and each still passes the checker with about a millionth of the threshold to
   spare. Whether each such step is reviewed and registered as it comes, or gathered.

## What Was Not Checked

- **Coverage by a second method.** The only procedures that decided “every unit square
  holds at least $T$” are de Winter’s two programs.
  This lane’s search can refute and found nothing.
- **The estimates of `PROOF.md`, Section 3.** Read, not re-derived.
  This review relies on the reading of 27 December for them, and on its reading of
  `check.cpp`’s reuse of bounds and directed rounding.
- **The reporter’s search.** Not published; nothing here depends on it.
- **The reporter’s own run**, with Clang on Windows.
  Its stated output was reproduced on Linux; the run itself was not observed.
- **`tests/probe.cpp`**, de Winter’s comparison of the checker’s bounds with true
  weights in random squares, was read and not run on these files.
- **Other machines.** One machine, x86-64; two compilers.
  The baseline agrees with a replay on another architecture.
- **The gists after 01:55Z on 31 December.** A later revision would not change what was
  reviewed, which is pinned by digest, and could remove it from public view.
- **Lean.** None is claimed.

## What I Ran

| Program | What | Wall | CPU |
| --- | --- | ---: | ---: |
| `r1523_fetch.sh` | custody of the three gists, twice | seconds | seconds |
| `r1523_arith.py` | exact arithmetic of three files and de Winter’s two | 2.6 s | 2.6 s |
| `r1523_audit.py` | de Winter’s `audit` on three files and three damaged copies | under 1 s | under 1 s |
| `r1523_replay.py` | nine builds; `check.cpp` six ways, `cross.cpp` twice, the diagnostics, on three files; the baseline | 12 min | 21.7 min |
| `r1523_trapdiff.py` | the anomaly of F4, two instrumented builds on one file | 1 min | 1 min |
| `r1523_controls.py` | 46 damaged copies on both programs; three bisections; `cross.cpp` at each largest threshold | 11.5 min | 18.0 min |
| `r1523_controls.py --baseline` | the same bisection on de Winter’s two files | 4.4 min | 7.9 min |
| `r1523_poses.py` | three searches of 15.9 million poses, 180 exact poses | 6.8 min each | 6.7 min each |

Before the comment arrived the same chain had been run once on the two files of the
issue bodies, and the controls twice; with the experiments that located F4 that is the
rest of the CPU time in [Cost](#cost).
The receipts are of one pass over the three files but not of one invocation of
`r1523_all.sh`: an edit to that script while it ran stopped it after the controls, and
the searches and the baseline were started again by hand.

## Relation to the Import

The triage records of both issues are on `main` under beads `think-wce7` and
`think-9h4f`; they were written from the issue bodies and do not yet hold the comment.
This review is the stage 4 work of bead `think-pri7` and changes none of them.
The packet keeps this lane’s programs and receipts, the issues and the comment as read,
and the digests of the three certificates; it keeps no file of the reporter’s, for want
of a licence, and none of de Winter’s, which `main` already retains.
[The packet’s README](../../../packing/resources/web/flowers-1523-1524-review-2026-12-31/README.md)
gives the commands to fetch the certificates again and repeat every check.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
