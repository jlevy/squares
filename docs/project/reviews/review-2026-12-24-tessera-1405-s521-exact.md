# Tessera’s Claim That $s(521) = 23$ by a Finite Covering Certificate (#1405): Stage 4 Review Without the Witness, and an Audit of the Checker It Rests On

**Date:** 2026-12-24 UTC. **Subject:** issue
[#1405](https://github.com/jlevy/squares/issues/1405) (“Exact value s(521) = 23 via a
finite covering certificate: registration request”), filed 2026-12-23T22:59:56Z by the
GitHub account `Tessera868`, with the reporter’s one comment of 23:07:19Z and the label
`intake` when read. Its credit line is “Tessera, with the finite witness representation,
checker, and seed by asa.jp, building on the covering-measure lineage of Vachharajani
(T-443), Karakuş, and chelokot”.

**The witness was not read.** The issue’s material is two GitHub attachments,
`Tessera_s521_exact_certificate.zip` (stated SHA-256 `d9797bfc…09ac`) and
`Tessera_s521_verification_supplement.zip` (stated `a0acebd6…bcdd`). This session’s
proxy refused both downloads (HTTP 403) on the one attempt made for each, at 01:20:38Z
on 24 December, and no other route was tried.
**So this review cannot check the claim, and it does not.** It says what the missing
file is needed for, and it does the part that needs no witness: an audit of the checker
the claim rests on, which is public.

| Pinned object | Identity |
| --- | --- |
| The checker’s repository | [asa20261224/squares-k2-minus-8@c3938276](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070), commit `c393827610a703c1f017c534c4a9905e49971070`, tree `fa5e8ca1f9527329113a8fd8a3e0f0a742734e7b`, MIT; the source of issue #1399 |
| `exact/verify_exact.c` | SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc`, 381 lines; equal to its line in the tree’s `SHA256SUMS` |
| `k24_k25/verify_finite_b.c` | SHA-256 `b476897d31879dfc99243da28461c0ba05b0f39641e6f98faf1c139f14afea91`, 113 lines |
| `PROOF.md` | SHA-256 `c0e3e8a9…c6c1` |
| Certificate used for every control | `k24_k25/cover_k24.txt`, SHA-256 `8c2e7c31…35ce`, the certificate for $k = 24$ of issue #1399 |
| The witness of issue #1405 | `side23-cover.txt`, stated SHA-256 `7a2683e3…ff2b`; **not read** |

**Reviewed at:** `main` at `85f32eaf16` (the merge of #1406), still its head when this
was written.

**Reviewer:** Claude Fable 5.2, run as the blind Stage 4 review lane `lane-r1405` (bead
`think-85jv`). The pinned tree says that Claude Opus 5.6 wrote the checker and its
proof, so **the reviewer and the author of the checker are of one model family** (F12).
Issue #1405 names no model for its own AI agents.
The lane froze its plan and controls (`0572a7855c`) before any file of the pinned tree
was opened, its clean-room evaluator (`2a763101bc`) before any program of that tree was
opened, and its findings (`64bb0c1894`) before this document was finished.
Programs, digests and receipts are in
[`packing/resources/web/tessera-1405-review-2026-12-24/`](../../../packing/resources/web/tessera-1405-review-2026-12-24/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class, proposes no rung and decides no question of credit,
novelty or retrieval.

## Verdict

**The claim $s(521) = 23$ is not checked: the witness could not be fetched.
Nothing found here contradicts it.
The checker it names is general in the side, side 23 lies inside every hypothesis of
that checker and of its written proof, and this review found no defect in the checker by
reading all of it, by testing its bounds against exact values, and by feeding it planted
certificates, none of which it accepted.**

| Question | Answer | How |
| --- | --- | --- |
| Is $s(521) = 23$ proved by the witness? | **not checked** | the witness is in an attachment this session cannot fetch |
| Does the claim contradict `main`? | **no, verified here** | standing side 23 at 521 to 529; registered lower bounds $22.9589$ and $22.9587$ at 521 |
| Are the stated numbers consistent with each other and with the checker? | **yes, verified here** | $529$ less the stated mass is $8.0039998\ldots$, so the checker’s rule gives $c = 8$ and $n = 521$; twelve start columns for side 23; the tick is the checker’s |
| Does the pinned checker run a certificate for side 23 unmodified? | **yes, verified here** | read in the code; two synthetic files of side 23 ran, one to acceptance of its column and one to `REJECTED` |
| Is side 23 inside the hypotheses of `PROOF.md` for that checker? | **yes, verified by reading** | Lemma 1 and section 5 hold for any side from 6 to 30; nothing assumes $K \ge 24$ |
| Is the checker sound: does `PROVED` imply the covering inequality? | **no defect found**; verified by reading, not formally | every function read against `PROOF.md`; the derivatives and constants re-derived |
| Are its bounds below the true values? | **verified here on 7,014 boxes**; errors of second order would not show | bounds of the compiled checker against exact rational values from a program of this lane |
| Does it reject a bad certificate? | **yes, verified here**, once without the last word | five planted files refused on reading, two rejected after a search; a third search printed its open boxes and did not end within the limit |
| Does the archive’s copy of the checker equal the pinned file? | **not checked** | the archive is unread |

Three things the owner and the reporter should know before the detail:

- **A replay is cheap once the file is here.** The witness is one text file of about
  20,600 integers. By the reporter’s count the run is 457,914,638 bound evaluations; the
  certificate for $k = 24$ has 523,535,910 and took 1,144 CPU-seconds here in the 1399
  lane, and start column 0 of it took 48 CPU-seconds for 27,147,279 here.
  At those two rates a full replay of side 23 is 14 to 17 CPU-minutes on this machine.
- **The claim rests on the C checker alone, not on Lean.** Issue #1399’s theorem is
  proved in Lean for $k \ge 24$ and uses the C checker as a second route.
  For side 23 there is no Lean proof: the C checker and its hand proof in `PROOF.md`
  carry the whole lower bound.
  That is why this review audits them.
- **The audit bears on issue #1399 as well.** The 1399 review ran this checker once and
  did not audit it, and its one planted control gave no result.
  Findings F4 to F8 below are about the checker at the pin and hold for #1399’s three
  certificates as they do for a certificate of side 23. They are marked.

## Claims by Status

*Verified here* means decided by this lane’s own program or by a run made here.
*Verified by reading* means read in the source at the pin and checked by no program.
*Not checked* means stated by the reporter and not examined beyond that.

| Claim of issue #1405 | Status | Result |
| --- | --- | --- |
| The witness `side23-cover.txt` and the two archives, with their digests | not checked | HTTP 403, one attempt each |
| Total mass $40277894071985/77309411328 = 520.9960001001471$ | not checked for the witness; the arithmetic verified here | the fraction is in lowest terms and its decimal is as stated; $521$ less the mass is $309229903/77309411328 = 0.0039998998529\ldots$ |
| Every closed unit square in the open 23-square has measure at least 1 | not checked | this is what the twelve column runs decide |
| 457,914,638 bounds, 197,590,909 accepted boxes, 245,714 skips, no open box, smallest accepted bound 12,071 ticks | not checked | the four counters and the tick unit are the ones the pinned program prints |
| “The checker and its proof are unmodified at asa.jp’s pinned commit” | not checked for the archive’s copy | the pinned file is read here in full |
| The pinned checker accepts a certificate for side 23 as it is | verified here | the side is read from the file, 6 to 30; control S2 |
| The lemma the claim quotes (dilate, take concentric unit squares) | verified by reading in the review of #1399 | its F5: sound, and it avoids the double count on lines |
| Upper side: 521 squares fit at side 23 | on `main` | the integer grid |
| “The project’s frontier currently lists n=521 as open” | verified here | $22.9589 \le s(521) \le 23$ on `main` |
| “#1330 is relevant prior lower-bound work” | not examined | the register’s lower bounds at 521 are T-441 and T-458 |
| The comment: a replay in `verify_finite_b.c`, all 12 columns, `ACCEPTED` | not checked; the program read here | double precision with estimated tolerances and the same inequalities; see F9 |
| The comment: two further witnesses pass the integer checker | not checked |  |
| The comment: an “exact spatial debit criterion” as an alternative proof | not checked | no such program is in the pinned tree |
| Licences: upstream MIT preserved, new text CC BY 4.0, new code MIT | not checked for the archives | the pinned tree is MIT |
| No proof-assistant formalization, no human review | as stated |  |

## Scope and Order of Work

1. **Before any file of the pinned tree was opened** the lane read the issue, its
   comment, `main`’s request entry and the review of #1399, tried each attachment once,
   wrote nine audit questions and ten controls, ran the comparison with the register,
   and pushed all of it (`0572a7855c`).
2. **Before any program of the pinned tree was opened** it read `PROOF.md`, the README
   and the certificate for $k = 24$ as data, and wrote `r1405_spot.py`, an exact
   evaluator of the measure of a unit square, with its sample and the program that
   plants errors (`2a763101bc`). The format of the certificate is not described in the
   source’s prose; this lane took it from the docstring of the 1399 lane’s frozen
   checker, which is this project’s program, and confirmed it by the two exact masses of
   `PROOF.md` 3.1.
3. **Then** `exact/verify_exact.c` was read in full, all 381 lines, against `PROOF.md`,
   then `exact/test_exact.c`, `exact/test_exact.py` and `k24_k25/verify_finite_b.c`. The
   checker was compiled here and the controls run.
4. **After the reading** three things were added and are labelled so wherever they
   appear: the differential test `r1405_diff.py`, four mutated copies of the checker to
   test that test, and three synthetic files of side 23.
5. **Findings were frozen** (`64bb0c1894`) before this document was finished.
   Its sections on the reading of the checker were drafted while the last controls ran;
   every figure of a control or a test was filled in from the frozen receipts.

The source was handled as untrusted: a blobless clone without checkout, files written
out of Git objects into a directory of their own, Python with `-I`, and every run of
compiled source code with an empty environment, in a network namespace with no
interface, and under a limit of 20 CPU-minutes.

## The Claim Against the Record on `main`

**The claim contradicts nothing on `main`.**

| Count | $23^2 - n$ | Standing side | Tier | Register entries that name the count |
| ---: | ---: | ---: | --- | --- |
| 521 | 8 | 23 | grid | T-441, a lower bound: $s(521) \ge 229589/10000 = 22.9589$ |
| 522 | 7 | 23 | grid | T-442 and T-443: $s(522) = 23$ |
| 523 to 529 | 6 to 0 | 23 | grid | none; $s = 23$ follows from $s(522) = 23$ and the grid |

- **Lower bounds at 521.** T-441 gives $22.9589$. T-458, the family bound
  $s(k^2 - 8) > k - 0.95/k$ for $k \ge 10$, gives $10561/460 = 22.95869\ldots$ at
  $k = 23$, a little below T-441. Both are below 23, so each is implied by the claim.
- **Upper bounds.** Only the grid.
  The largest count with a standing side below 23 is 510, which is $23^2 - 19$.
- **What would be new.** One count, 521. The gap `main` holds there is
  $22.9589 \le s(521) \le 23$.
- **Beside issue #1399.** That theorem is $s(k^2 - 8) = k$ for $k \ge 24$, and its
  `PROOF.md` says in section 8 that “the cases $k \le 23$ and the family $k^2 - 9$ are
  not treated”. Issue #1405 is the next case down, by another reporter, with the same
  program.

`r1405_register.py` makes the comparison and refuses if a standing side is below 23;
`out/register.json` has the rows.

### The Stated Numbers

All of this is arithmetic on the issue’s text.
None of it is a check of the witness.

| Stated | Checked here | Result |
| --- | --- | --- |
| mass $40277894071985/77309411328$ | lowest terms; the denominator | $77309411328 = 2^{33} \cdot 3^2 = 144 \cdot 2^{32} / 8$; the checker’s unit of mass is $1/(144 \cdot 2^{32})$, so the mass is a whole number of units, as it must be |
| $= 520.9960001001471$ | the decimal | agrees to all 13 places |
| below 521 | $521 - \text{mass}$ | $309229903/77309411328 = 0.0039998998529\ldots$ |
| $n = 521$, that is $c = 8$ | the checker’s rule: the largest $c$ with mass below $K^2 - c$ | $529 - \text{mass} = 618784520527/77309411328 = 8.0039998998\ldots$, so $c = 8$ |
| twelve start columns | the checker’s count for a finite certificate, $(K + 1)/2$ in whole numbers | 12 for $K = 23$; arguments `0 0` to `11 11` are the twelve single columns |
| ticks of $1/(144 \cdot 2^{44})$ | the unit the program prints | the same; 12,071 ticks is $4.76 \cdot 10^{-12}$ |
| “geometric skips” | the program’s counter `special` | for a finite certificate it counts only boxes whose squares all have their centre beyond the lower left quarter |

The three certificates of #1399 have $K^2$ less the mass equal to $8.00500950$,
$8.00190158$ and $8.00400899$. The stated figure for side 23, $8.00399990$, is of the
same size. A smallest accepted bound of 12,071 ticks is below the 29,456 of $k = 24$ and
above zero, which is all the program requires.

## The Checker at the Pin

`exact/verify_exact.c` is 381 lines of C with integers only.
This section says what it does and why its last line means what it says, function by
function against `PROOF.md`. **Everything in this section is about the pinned program,
so it bears on issue #1399 as much as on #1405.**

### What `PROVED` Asserts, and the Chain Behind It

For a file that begins `FINITE K 12 4294967296` the last line of a complete run is
`PROVED: s(K^2-c) = s(n) = K`. The chain is:

1. **The measure.** The file gives $6K \times 6K$ cell densities for the lower left
   quarter and $\lfloor K/2 \rfloor$ rows of line densities.
   The program builds the whole measure by reflecting indices (`cellA`, `lineA`), uses
   one table for the lines $x = I$ and $y = I$, and refuses a quarter table that is not
   symmetric in the diagonal.
   So the measure has all eight symmetries of the container by construction.
   Every entry must be between 0 and $2^{35}$ (`rd`).
2. **The mass.** Added up in 128-bit integers; the run stops with `REJECTED` unless it
   is below $K^2$, and $c$ is the largest integer with mass below $K^2 - c$
   (`mass_report`). The lines $x = 0$ and $x = K$ carry nothing.
3. **Lemma 1** of `PROOF.md`: mass below $N$ and every closed unit square in the open
   container at least 1 give $s(N) \ge K$. The review of #1399 read it and found it
   sound where line densities make it delicate (its F5): the packing is enlarged first,
   so the squares that are summed are disjoint as closed sets, and two squares that
   share an edge on a line are never both charged with it.
4. **Symmetry.** A rotation of the container by a quarter turn moves the centre of a
   square into the lower left quarter and leaves its tilt unchanged modulo 90°; the
   reflection in the diagonal keeps that quarter and turns a tilt $\theta$ into
   $90° - \theta$. So it is enough to treat centres in the closed quarter and tilts from
   0° to 45°.
5. **The search.** A position is $(x_0, y_0, u)$: the lower left corner of the bounding
   box and $u = \tan(\theta/2)$. A centre in the quarter means
   $x_0 \le K/2 - (\sin\theta + \cos\theta)/2 \le (K - 1)/2$, and the start boxes cover
   $0 \le x_0, y_0 \le \lfloor (K + 1)/2 \rfloor$ and $0 \le u \le u_{\max}$ with
   $u_{\max}$ the least multiple of $2^{-50}$ at or above $\sqrt2 - 1$ (`isqrt2`). That
   contains every position that is needed, for odd and for even $K$.
6. **A box** is accepted when `bound` returns a positive number, and `bound` is a lower
   bound for $\mu(Q) - 1$ at every position of the box with $u > 0$. Otherwise the box
   is cut in two halves that cover it.
   A box smaller than $2^{-34}$ of a cell that is still not accepted is counted as open,
   and once a start box has more than 20 of those, every further box of it that is not
   accepted is counted as open without being cut.
7. **Upright squares** follow from the tilted ones by a limit (`PROOF.md` 5.1): a closed
   upright square contains, in every neighbourhood, the tilted squares with the same
   corner and small $u$, so its measure is at least their upper limit.
8. **The verdict.** Any open box ends the run with `REJECTED: open boxes`. A run on some
   of the columns ends with `PARTIAL RUN … no claim`. Only a run over all columns with
   no open box prints `PROVED`.

### The Skipped Boxes

`outside` skips a box when $X_0 + w > 6K$ cells or $Y_0 + w > 6K$ cells, where $X_0$,
$Y_0$ are the least coordinates of the box and $w$ is half of a lower bound for
$12(\sin\theta + \cos\theta)$ at the least $u$ of the box.
Since $\sin\theta + \cos\theta$ increases up to 45°, every position of such a box has
its centre strictly beyond the quarter, and the mirror image of the square is treated in
another box.
The skip is whole boxes only: a box with one position whose centre is in the
quarter is searched.
These are the “geometric skips” of the issue.
For a `FINITE` file there is no other kind: `settled`, the shortcut of the edge lemma
for the pattern of $K \ge 26$, returns at once.

### The Area Part (`edge`, `prepare`; `PROOF.md` 5.3)

With $g$ the area density less 1 and $F = \int_Q g$, the program computes $F$ at the
centre of the box as $\oint G\,dy$ around the square, cell by cell along each edge, with
$G$ the running sum of $g$ in $x$; $G$ is linear along an edge inside a cell, so the
value at the midpoint of each piece is exact.

This lane re-derived the three derivatives from the motion of the boundary and they are
the ones the program uses:

- $\partial F/\partial x_0 = \oint g\,dy$ and $\partial F/\partial y_0 = -\oint g\,dx$,
  which with the edge vectors $(s, -c)$, $(c, s)$, $(-s, c)$, $(-c, -s)$ are
  $c(I_3 - I_1) + s(I_2 - I_4)$ and $s(I_3 - I_1) + c(I_4 - I_2)$: `G[0]` and `G[1]`.
- For the angle, the normal speed of the point at parameter $t$ of the four edges is
  $s^2 - t$, $sc - t$, $c^2 - t$ and $1 - sc - t$, which gives
  $(s^2 I_1 - K_1) + (sc\,I_2 - K_2) + (c^2 I_3 - K_3) + ((1 - sc) I_4 - K_4)$: `G[2]`.

The variation of the three derivatives over the box is bounded by the integrals $J_i$:
along each edge, the time a point spends within the reach $r$ of a side of its cell,
times the largest jump of the density to the three neighbours across that side.
The reach is the half-width of the box plus $12 h_\theta$ cells, since every vertex
coordinate has derivative at most 1 in the angle; the program refuses a box whose reach
is a cell or more, so a displaced point is in the same cell or a neighbour.
The times are widened by 64 units of $2^{-58}$, more than the drift of the crossing
times. `V[0]`, `V[1]`, `V[2]` are the formulas $V_x$, $V_y$, $V_\theta$ of `PROOF.md`,
and the bound is its inequality (3).

### The Lines, Bound for Small Tilts (`Hi`, `Lo`, `pairmin`, `lines_small`; 5.4)

The contribution of the lines $x = J$ is $\sum_J (\Phi_J(e_J^+) - \Phi_J(e_J^-))$, with
$\Phi_J(z)$ the mass of the line below the height $z$ and $e_J^\pm$ the ends of its
chord. The program regroups the sum as pairs: the upper end on line $J + 1$ with the
lower end on line $J$. Both are functions of one number
$w = y_0 + c - (J - x_0)\cot\theta$.

This lane checked each step:

- **The identity.** The line through the upper right edge meets $x = J + 1$ at height
  $w + (1 - c)/s = w + u$. On the lower left edge the lower end is $w$; on the lower
  right edge it is $y_0 + (y_0 - w)\tan^2\theta$; on the upper right edge the upper end
  is $w + u$; on the upper left edge it is $H - (w + u - H)\tan^2\theta$ with
  $H = y_0 + s + c$. With the conventions for a line that misses the square these are
  the two formulas of `PROOF.md` 5.4.
- **`Hi` is below the upper end and `Lo` is above the lower end**, for every $y_0$ and
  $u$ of the box at once: each uses the least or greatest value of $y_0$, $s$, $c$,
  $s + c$, $u$ and $\tan^2\theta$ on the side that weakens it, and each rounding
  (`shup`, the offsets of 2 and 5 units) goes the same way.
- **The minimum over $w$.** Below $Y_1$ the bound increases with $w$, above the crossing
  point `ws` it decreases, and between them it is piecewise linear with breaks only at
  the listed points and at cell boundaries of the two lines.
  The program evaluates at both ends, at every break and on both sides of the one break
  that is not a whole number of units.
  `philo` rounds a mass down and `phihi` up.
- **The range of $w$** uses $\cot\theta$ at the end of the tilt interval that makes the
  range wider (`wlow`, `whigh`), with $\pm\infty$ when the box contains $u = 0$, and the
  functions return their limits there.
- **For the lines $y = J$** the same two functions serve, with the right end on line $J$
  and the left end on line $J + 1$, and $w = x_0 + s - u + (J - y_0)\cot\theta$; the
  left end on the upper left edge is then exactly $w$. The program’s range for $s - u$
  uses that $12(s - u)$ increases with $u$ up to $u = 0.4859$, which is beyond
  $\sqrt2 - 1$.
- **Which lines.** Every line that can have a chord of positive length is in the sum.
  A line left out can only add mass.

### The Lines, First-Order Bound (`first_order`, `addend`; 5.5)

Each end of a chord is one of two expressions, the chord’s mass is the minimum over the
four pairs, and the program expands each expression to first order about the centre of
the box.
This lane derived the eight expressions, their gradients in the position and the
angle, and the bounds for their second derivatives, and compared them with the code and
with the two tables of `PROOF.md` 5.5.

| End | Expression | $\partial/\partial\theta$ in the code | Second derivative: needed, and allowed in `PROOF.md` |
| --- | --- | --- | --- |
| $x = J$, lower, lower left edge | $y_0 + c - d\cot\theta$ | $(d - s) + d\cot^2\theta$ | $1 + 2D/\sin^3$; the same |
| $x = J$, lower, lower right edge | $y_0 + (d - s)\tan\theta$ | $(d - 2s) + (d - s)\tan^2\theta$ | $4.95 + 4D$; $5.25 + 4D$ |
| $x = J$, upper, upper left edge | $y_0 + c + d\tan\theta$ | $(d - s) + d\tan^2\theta$ | $1 + 4D$; the same |
| $x = J$, upper, upper right edge | $y_0 + s + c - (d - c)\cot\theta$ | $(d - c - s) + (d - c)\cot^2\theta$ | $1 + 1/\sin + 2D_c/\sin^3$; the same |
| $y = J$, left, lower left edge | $x_0 + (c - d)\tan\theta$ | $(c - d) + ((c - d)\tan\theta - s)\tan\theta$ | $3.54 + 4D_c$; $3.6 + 4D_c$ |
| $y = J$, left, upper left edge | $x_0 + (d - c)\cot\theta$ | $(2c - d) - (d - c)\cot^2\theta$ | $1 + 1/\sin + 2D_c/\sin^3$; the same |
| $y = J$, right, lower right edge | $x_0 + s + d\cot\theta$ | $(c - d) - d\cot^2\theta$ | $1 + 2D/\sin^3$; the same |
| $y = J$, right, upper right edge | $x_0 + s + c - (d - s)\tan\theta$ | $(c - d + s) - (d - s)\tan^2\theta$ | $1 + 4D_s$; $2.42 + 4D_s$ |

All eight gradients are right, and every allowed constant is at least the needed one.
The constants in the code (`COTREM`, `TANREM` with 63, 12, 44, 30) are the table’s
constants times 6 for the change from units to cells, rounded up.
Where a line may miss the square at some position of the box the program computes the
bound with it and without it and takes the larger; with it, the pair of expressions for
the side on which it misses is non-positive, as it must be, and both are always among
the pairs tried.
`addend` charges the difference between the density at the end point and
the densities of the pieces the end point can reach, in the direction that lowers the
bound, and uses density 0 outside the container, which is the rule whose absence was the
error of the earlier double-precision programs (`PROOF.md` 6.4).

### Rounding and Overflow

- **Direction.** In the bound for small tilts every value is rounded to the side that
  lowers the bound. In the area part and in the first-order bound some values are rounded
  without a direction; `PROOF.md` 5.6 lists them with a total of 1,432 ticks, and the
  program subtracts 16,384 from every bound.
  This lane recomputed the arithmetic of two of the seven rows (140 and 770 ticks) from
  the premises the rows state and found it right; it derived neither those premises nor
  the other five rows.
  The differential test below measures the same thing from outside.
- **Negative numbers.** Divisions that must round down or up go through `fdiv` and
  `cdiv`, which correct C’s rounding toward zero; right shifts of negative values are
  arithmetic in gcc and so round down, and `shup` rounds up.
- **Overflow.** Every narrowing from 128 to 64 bits goes through `to64`, which stops the
  program whether or not the sanitizer flags are given.
  Products are formed in 128 bits.
  A few sums of 64-bit values, such as the reach of an end point in `addend`, have no
  such guard, and for them the two `-fsanitize` options are what turns an overflow into
  a stop. **A build without those options is not covered by the argument.** On start
  column 0 of $k = 24$ the two builds gave the same counts (control C8). The command
  line in issue #1405 has both options.

### What Depends on the Side

| Place | Dependence on $K$ | Side 23 |
| --- | --- | --- |
| `main` | `FINITE` accepts $6 \le K \le 30$ | inside |
| `load_finite` | table $6K \times 6K$, $\lfloor K/2 \rfloor$ line rows, lines $I$ and $K - I$ weighted twice unless $2I = K$ | $138 \times 138$ and 11 rows; no middle line |
| `cellA`, `lineA` | reflection $i \mapsto 12K - 1 - i$; line $I \mapsto K - I$ | the middle column of unit blocks, $11 \le x \le 12$, is its own mirror image |
| start columns | $\lfloor (K + 1)/2 \rfloor$ | 12, which covers $x_0 \le 11$ |
| `outside` | the quarter ends at $6K$ cells | 138 |
| `PROOF.md` 5.6 | at most 360 cells per side; entries at most $2^{35}$ | 276 cells; the entry limit is checked on reading |
| `PROOF.md` 4, `settled` | the edge lemma, for the pattern of $K \ge 26$ only | not used for a `FINITE` file |
| the numbers 24, 25, 8 | not in the program |  |

**Side 23 is inside every stated hypothesis of the program and of its proof.**
`PROOF.md` states its theorem for $k \ge 24$ because those are the sides it has
certificates for; no step of Lemma 1 or of section 5 uses $K \ge 24$. So running the
pinned program on a certificate for side 23 is a use the program and its proof support.
What the issue must add is the certificate, and that is the part this review could not
read.

One point of procedure: the issue says the twelve columns were run by separate workers,
each with two equal column arguments.
Such a run ends with `PARTIAL RUN` and the words “no claim”.
The claim then comes from putting twelve of them together, which is sound if the twelve
runs used one file and one program.
The receipts that would show this are in the archive.

## Controls

Every planted certificate is made from `cover_k24.txt` by `r1405_plant.py`, whose
designs were frozen before the code was read; S1 and S2 are made by `r1405_synth.py` and
were designed after.
The program was compiled here with gcc 13.3.0 and the two sanitizer options, without
OpenMP, and run on one core.

| Control | Certificate | Outcome, exactly |
| --- | --- | --- |
| C0 | $k = 24$ unchanged, start column 0 | `start column 0 done: bounds 27147279, accepted boxes 11496839, special 5829, open 0`, then `PARTIAL RUN: columns 0 to 0 accepted, no claim`; 48.1 CPU-s. The three counts equal the author’s log for that column |
| C1 | cell densities times $1001/1000$: mass $568.365$, at least $24^2 - 8$ | mass line `K^2 - total mass = 4722105179208 / 618475290624 = 7.635074918585208..., so c = 7`; column 0 accepted (bounds 22,572,536, accepted boxes 9,427,940, special 5,406, open 0) and `PARTIAL RUN: columns 0 to 0 accepted, no claim`; 46.8 CPU-s. With $c = 7$ a complete run could print a claim about 569 only, never about 568 |
| C2 | cell densities times $41/40$: mass $577.24$, above $24^2$ | `REJECTED: total mass is not below K^2`, at once, before any search |
| C3 | every density times $999/1000$, start column 0 | 43 lines `open: …` within 84 seconds of the start and none after; **no column line and no `REJECTED` before the limit**: killed by the limit of 1,200 CPU-seconds at 1,191.6, exit 137. The column was not accepted; the word `REJECTED` was not reached |
| C4 | the 144 cells of the corner block set to 0, start column 0 | 85 lines `open: …`, the first of them present when the log was first read; then `start column 0 done: bounds 305896971, accepted boxes 92739026, special 5829, open 4105, 446 s` and `REJECTED: open boxes`; exit 1 after 444.3 CPU-s |
| C5 | one cell raised by 1000, its diagonal image left | `REJECTED: diagonal symmetry`, at once |
| C6 | one cell set to $2^{35} + 1$; one cell set to $-1$ | `REJECTED: entry missing, negative or too large`, both, at once |
| C7 | the header changed to side 23, the data left | `REJECTED: diagonal symmetry`, at once: the numbers are read as a stream into a $138 \times 138$ table, which is not symmetric |
| C8 | C0 with a build without the sanitizer options | the same three counts and the same smallest bound, 135,068 ticks; 50.6 CPU-s |
| C9 | this lane’s evaluator on the certificates of C3 and C4 | 286 and 61 of 9,446 squares below 1, so both planted errors are real violations |
| S1, after reading | side 23, every cell $1 - 2^{-12}$, no lines; start column 0 | 42,384 lines `open: …`, one for every start box that is searched; `start column 0 done: bounds 40682419, accepted boxes 0, special 21159, open 6000667, 90 s`; `REJECTED: open boxes`; exit 1 after 89.7 CPU-s |
| S2, after reading | side 23, every cell $1 + 2^{-12}$ except the centre block at 0, no lines; start column 0 | mass line `… = 0.871093750000000..., so c = 0`; `start column 0 done: bounds 42384, accepted boxes 42384, special 4272, open 0, 0 s`; `PARTIAL RUN: columns 0 to 0 accepted, no claim`. The two counts add to $12 \cdot 144 \cdot 27 = 46{,}656$, the start boxes of one column of side 23 |

**The checker accepted none of the planted certificates.** Five were refused on reading.
Of the three that needed a search, two ended in `REJECTED: open boxes` (C4, S1), and one
(C3) printed 43 open boxes and was killed by this lane’s limit before the program
reached the end of the column, where it would have printed `REJECTED`: the check at the
end of `main` is `if (open) die("open boxes")`. That is the evidence the review of #1399
did not have.

**It can be slow to say so.** The program prints a line for an open box only when the
search of its start box has ended, prints `REJECTED` only after the last column asked
for, and writes its first line, the mass, to a buffer that is flushed with the first of
those. In a start box that straddles the edge of a bad region the search first works
through the good side, where margins shrink to nothing, so the cost of one start box
varies widely: C4 took 9.2 times the CPU of C0 for the same column, and C3 was not done
after 24.8 times. This explains the planted control of the 1399 lane, which changed one
cell, ran one column for 10.5 CPU-minutes and saw no line of output: no start box with
an open box had finished, and nothing had been flushed.
It was not evidence against the checker.

## The Bounds Against Exact Values

### The Clean-Room Evaluator

`r1405_spot.py` reads a `FINITE` certificate, rebuilds the measure by the eight
symmetries, and computes the measure of a closed unit square exactly in rationals: the
square is cut along the grid cell by cell, and each integer line is charged with the
closed chord of the square on it.
It was frozen before the C program was opened.
For both finite certificates it returns $K^2$ less the mass exactly as `PROOF.md` 3.1
states it, $4950900578776/618475290624$ and $4948978405404/618475290624$.

On the certificate for $k = 24$, all exact, none below 1:

| Squares | Number | Least $\mu(Q) - 1$ |
| --- | ---: | --- |
| tucked into the corner, 15 tilts, three small steps in | 45 | $3.32 \cdot 10^{-4}$, the upright square in the corner |
| along the bottom wall | 208 | $3.32 \cdot 10^{-4}$ |
| upright, an edge on an integer line, just short of it, just past it | 684 | $3.83 \cdot 10^{-4}$ |
| slightly tilted, the lowest vertex on a crossing of two lines | 144 | $5.77 \cdot 10^{-4}$ |
| tilted by 45° to within $10^{-5}$, on a lattice of half units | 325 | $3.15 \cdot 10^{-4}$ |
| random, all tilts up to 90° | 6,000 | $8.71 \cdot 10^{-4}$ |
| random, bounding box within one unit of the bottom wall | 2,000 | $1.37 \cdot 10^{-3}$ |
| the 40 exact rechecks of the 1399 lane | 40 | $2.69 \cdot 10^{-4}$ |

**How this relates to the sampling of the 1399 review.** That review proved the
inequality for every upright square of this certificate (304,704 one-sided limits, least
excess $3.32 \cdot 10^{-4}$) and sampled 400,000 tilted squares in floating point, with
40 exact rechecks and a least value of $1 + 2.69 \cdot 10^{-4}$. This lane did not
repeat either. It adds two things.
First, a second evaluator: on the 40 squares that review rechecked exactly, this one
returns the same value to the last bit of the recorded number, in all 40, and its corner
value equals that review’s least upright excess.
Second, the squares a uniform sample does not reach: corners, walls, edges on lines and
the 45° end. Like that review’s sample, this is evidence at points only.
It is the differential test that uses the evaluator for something a sample cannot give.

### The Differential Test (Designed After Reading)

`r1405_diff.py` loads the source’s own harness `exact/test_exact.c`, which includes
`verify_exact.c` unchanged, asks it for the bound of a box, and compares that with the
exact value of $\mu(Q) - 1$ from the clean-room evaluator at five points of the box: the
centre, two corners and two inner points.
The bound taken is the largest of the three values the harness returns: the bound the
search uses and each of its two parts.
A bound above an exact value would be a counterexample to the checker’s soundness.
The source has a test of the same shape, `exact/test_exact.py`, with an exact evaluator
by the checker’s author; here the evaluator and the choice of boxes are this lane’s.

| Certificate | Boxes | Bound above an exact value | Least exact value less bound, in ticks | CPU |
| --- | ---: | ---: | ---: | ---: |
| $k = 24$: random boxes of sizes from $2^{-30}$ to 1 cell, each coordinate on a wall, a line or a cell boundary 45 times in 100, the tilt at $u = 0$ or at the largest $u$ 35 times in 100 | 2,500 | 0 | 16,422.05 | 190.0 s |
| $k = 24$: boxes the checker’s search accepts | 2,510 | 0 | $1.28 \cdot 10^{12}$ | 144.6 s |
| side 23: random boxes as above | 1,000 | 0 | 16,422.23 | 67.0 s |
| side 23: boxes the checker’s search accepts | 1,004 | 0 | $1.00 \cdot 10^{12}$ | 53.7 s |

Of the 3,500 random boxes, 3,372 had a positive bound, 1,251 had the bound for small
tilts as the larger of the two and 2,249 the first-order bound, so both are exercised.

**The file of side 23** is the certificate for $k = 24$ cut down by `r1405_synth.py`:
the first 138 rows and columns of its quarter table and the first 138 entries of its
first 11 line rows. It gives the odd side, with its middle column of blocks folded onto
itself, real densities and real lines.
It is not a certificate: its mass is $529 - 8.0149$, and this lane’s evaluator finds 104
of 9,296 sampled squares below 1, all with the square near the middle lines $x = 11$ or
$y = 11$, the least at $1 - 7.2 \cdot 10^{-3}$. So a witness for side 23 is not had by
cutting down the one for 24. For the test that does not matter: a bound must be below
the exact value whether or not the value is above 1. Two start boxes in which the
checker’s search left a box open were left out of the second part.

The smallest difference between an exact value and a bound is the figure to read: the
program subtracts 16,384 ticks for its undirected roundings, and a difference below that
would mean the roundings had used part of the allowance.
The least difference seen, 16,422 ticks, is 38 above the allowance: in the tightest box
found, the undirected roundings had used none of it.
The author’s own test reports 16,385 and, in the log at the pin, 16,408.8.

**The test can fail, for an error of first order.** Four copies of the checker, each
with one change, were run through it with 400 random and 400 accepted boxes of the
certificate for $k = 24$. The changes are `programs/mutation-1.diff` to
`mutation-4.diff` in the packet.

| Changed copy | Random boxes with a bound above an exact value | Accepted boxes with one | Detected |
| --- | ---: | ---: | --- |
| M1: the variations $V_x$, $V_y$, $V_\theta$ of the area’s derivatives set to 0 | 3 | 1 | yes |
| M2: the remainder and the density-change term of a line end dropped from the first-order bound | 0 | 0 | **no** |
| M3: `pairmin` returns the first value tried in place of the least | 38 | 0 | yes |
| M4: the first-order terms in the three variables dropped from the first-order bound | 192 | 0 | yes |

**M2 was not detected, and that limits what the test shows.** The term it removes is of
second order in the size of the box.
In a small box it is far below the allowance of 16,384 ticks, and in a large box the
first-order terms already hold the bound far below the exact values at the five points
tried. So the test would not see a remainder constant that is too small.
The constants of the table under
[The Lines, First-Order Bound](#the-lines-first-order-bound-first_order-addend-55) rest
on this lane’s derivation alone.
The second part of the test, on accepted boxes, caught one mutation in four: five points
are a weak stand-in for the least value over a box.

## Findings

Ordered by weight for a decision on the claim.
F4 to F8 are about the checker at the pin and are marked **(bears on #1399)**.

**F1. The witness was not read, so the claim is not checked (blocking).** Both
attachments were refused by this session’s proxy.
Unverified, all of it: the witness’s digest, its mass, the twelve column runs and their
counts, the equality of the archive’s checker with the pinned file, the replay in the
double-precision program, the two further witnesses and the alternative criterion.

**F2. The claim is consistent with `main` (verified here).** Standing side 23 at 521 to
529; registered lower bounds $22.9589$ (T-441) and $22.9587$ (T-458 at $k = 23$) at 521.
The claim would settle one count.

**F3. The stated numbers are consistent with each other and with the checker (verified
here; not a check of the witness).** The mass is a whole number of the checker’s units,
$529$ less the mass is $8.0039998\ldots$ so the program would print $c = 8$ and
$s(521)$, the column count is the program’s for side 23, and the counters and the tick
are the program’s.

**F4. The pinned checker is general in the side, and side 23 is inside every hypothesis
of it and of its proof (verified by reading; S1 and S2 run here) (bears on #1399).**
Stated in full in [What Depends on the Side](#what-depends-on-the-side).
The review of #1399 had said as much of the loaders (its F11); this one adds the bound
functions and the proof’s hypotheses, and two runs on files of side 23. The use the
issue describes is legitimate as far as the program goes.

**F5. No defect found in the checker by reading all of it (verified by reading, not
formally) (bears on #1399).** The chain from `PROVED` to the covering inequality, the
symmetry reduction, the skipped boxes, the area part with its three derivatives, the
bound for small tilts with its regrouping and its minimum over $w$, the first-order
bound with its eight expressions and their constants, the direction of the roundings and
the guards against overflow were each read against `PROOF.md` and, where there is a
formula, derived again.
The limits: the remainder constants of the first-order line bound have no test behind
them (F7); one reader, of the same model family as the author; the rounding budget of
`PROOF.md` 5.6 was not derived again, beyond the arithmetic of two of its rows; nothing
here is a formal proof of the program.

**F6. The checker rejects bad certificates (verified here) (bears on #1399).** Eight
planted bad files, none accepted.
Refused on reading: mass above $K^2$, an asymmetric table, an entry above $2^{35}$, a
negative entry, a header for the wrong side.
Rejected after a search with `REJECTED: open boxes`: the corner block set to zero (4,105
open boxes, 444 CPU-s) and a file of side 23 with every square below 1 (6,000,667 open
boxes). One search, all densities times $999/1000$, printed 43 open boxes and did not
reach the end of its column within 1,200 CPU-seconds.
A ninth file, whose mass is too large for $c = 8$, got $c = 7$ on its mass line.
This lane’s evaluator confirms that the planted errors are violations: 286 and 61 of
9,446 squares below 1. The source gives an account of its own, not checked here:
`PROOF.md` 6.4 says its checkers rejected three earlier versions of the certificates.

**F7. The checker’s bounds are below exact values wherever tested (verified here) (bears
on #1399).** On 3,500 random boxes and 3,514 accepted boxes, of the certificate for
$k = 24$ and of a file of side 23, no bound of the compiled checker was above the exact
value of $\mu(Q) - 1$ at any of five points of its box; the least difference was 16,422
ticks, against the 16,384 the program subtracts.
Three of four planted errors in the bounds were detected by the same test.
The fourth, a dropped second-order remainder, was not: the test is evidence about the
first-order structure and the rounding of the bounds, and says nothing about the
remainder constants.

**F8. The checker is slow and silent on the way to a rejection (verified here) (bears on
#1399).** Stated under [Controls](#controls).
It is not a matter of soundness.
It matters for anyone who plants an error to test the program: run one column, expect
the first line only when a start box with an open box has finished, and allow several
times the cost of the clean column.

**F9. The second program of the comment is the same inequalities in double precision
(verified by reading).** `k24_k25/verify_finite_b.c` reads the side from the file and
has no limit on it, so it too would run side 23. It implements the bounds of `PROOF.md`
section 5 in IEEE double precision with estimated tolerances; it is not interval
arithmetic, and the comment’s phrase “floating-interval verifier” says more than the
program does. `PROOF.md` 6.4 records that the owner of that repository found an error in
the line bound of these programs on 23 December and that they were corrected.
A pass there is a second implementation of the same bounds by the same author.
It is not a second method, which the issue itself says.

**F10. A build without the sanitizer options is not covered (verified by reading).**
Stated under [Rounding and Overflow](#rounding-and-overflow).
The issue’s command has them.

**F11. Small things in the program that do not touch soundness (verified by reading; C7
run here).** The loader reads numbers as one stream: line ends are not checked, and
numbers after the last expected one are ignored, so many files give one measure.
A run on single columns prints no claim.
Memory allocation is not checked.

**F12. Disclosure.** The pinned tree says Claude Opus 5.6 wrote the checker, its proof
and its tests. The reviewer is Claude Fable 5.2, of the same model family.
What this review did against a shared blind spot: it fixed its controls before reading
the code, wrote its exact evaluator before reading the code, and tested the bounds with
that evaluator. The reading itself has no such protection.
Issue #1405 says “AI agents generated and refined the candidate, ran the exact
computation and independent checks, and prepared the note” and names none; issue #1402,
from the same account 22 minutes earlier, names OpenAI’s agents.

**F13. This lane’s own slips, none of which changes a result.** The factor of control C2
was first $51/50$, which left the mass below 576; it was raised to $41/40$ before the
freeze. A stray variable in the evaluator was repaired before the freeze.
The first start of control C1 was stopped by the session’s limit on background tasks
before it wrote a line, and was run again.
The differential test was first started with relative paths from another directory,
failed to load the library, and was run again.
Its rule for a start box whose search leaves a box open was added after its run on
$k = 24$ had started; that receipt lacks the count, which is 0 there because the earlier
version stopped on such a box.
The copy of the log of S1 in the packet keeps 20 of its 42,384 `open:` lines and says so
in the file.

## Questions for the Reporter

Recorded for the coordinator; this lane posted nothing on the issue.

1. Could the witness `side23-cover.txt`, and the logs of the twelve column runs, be put
   where a session without access to GitHub attachments can read them: a public
   repository at a commit, or the file pasted into a gist?
2. Was there one complete run that printed `PROVED: s(23^2-8) = s(521) = 23`, or twelve
   runs of single columns, each of which prints `PARTIAL RUN … no claim`? If the latter,
   what ties the twelve receipts to one witness file and one binary?
3. Is the archive’s `verify_exact.c` byte for byte the pinned file (SHA-256
   `b6b4fd2e…6efc`)?
4. What is the “seed by asa.jp”: one of the three certificates of the pinned tree, and
   which?
5. Which models were the AI agents?

## Open Questions for the Owner

This review decides none of these.

1. **How the witness is obtained.** It is in two GitHub attachments that this session
   cannot fetch. Whether the owner fetches it, the reporter is asked to publish it in a
   repository, or the review waits; and how it is retained under
   [OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
   With the file, a full replay is 14 to 17 CPU-minutes.
2. **The evidence class.** The lower bound would rest on one run of a C program in exact
   integers and on a hand proof of its bounds in `PROOF.md`, with no proof assistant.
   This review read the program and tested it; it did not prove it.
   What a replay here would earn, beside T-443 at `V3/C3` on a replay outside Lean, is
   the owner’s to say.
3. **Credit between a pseudonym and asa.jp.** The issue asks for “Tessera” and credits
   asa.jp with “the finite witness representation, checker, and seed”.
   The checker, its proof and the method are asa.jp’s; the witness for side 23 is the
   reporter’s. How an entry would read, whether asa.jp is asked, and how AI authorship
   that names no model is recorded.
4. **Whether this audit carries to the entry of issue #1399.** Question 2 of that review
   asks whether a replay by a second machine is enough for `native_decide` or an
   independent implementation is wanted, and names this C checker as one, run there once
   and not audited. F4 to F8 are an audit of it and a test of its bounds.
   Whether that changes what #1399’s entry rests on, and whether the checker should then
   be run here on the certificates for $k = 25$ and for the pattern, about 1.2 CPU-hours
   by the author’s figures.
5. **Whether a Lean proof is wanted for side 23.** The Lean soundness theorem of the
   pinned tree holds for any table (the 1399 review, F11); side 23 would need a data
   module and twelve search modules, each a new compiled evaluation.
6. **The relation of the two issues.** #1399 was filed at 21:03Z for $k \ge 24$; #1405
   at 22:59Z for $k = 23$ with #1399’s program.
   Whether 521 is an entry of its own.
7. **Whether a reviewer of another system is wanted** (F12).

## What Was Not Checked

- **The witness of issue #1405 and everything that depends on it**: see F1.
- **A formal proof of the checker.** It was read and tested.
- **The rounding budget** of `PROOF.md` 5.6, beyond the arithmetic of two rows; the
  differential test measures its total from outside.
- **The pattern certificate’s path** through the checker (`load_cover`, `settled`, the
  edge lemma and its hypotheses (C1) to (C4)): read only as far as needed to see that a
  `FINITE` file does not enter it.
  That path matters for #1399’s $k \ge 26$, not for side 23.
- **A full run of the checker.** The 1399 lane made one, on $k = 24$, with output equal
  to the author’s log; this lane ran start column 0 only.
- **The checker under OpenMP**, which the issue’s command uses.
  The counters are summed by a reduction clause; this lane built without it.
- **`k24_k25/verify_finite_b.c` as a program**: read, not run.
- **The “exact spatial debit criterion”** of the comment.
- **Priority**: whether $s(521) = 23$ was published elsewhere was not searched.
- gcc, the C library and the machine.

## What I Ran

| Check | Result | CPU |
| --- | --- | ---: |
| The claim against the standing witnesses and the register | 9 counts, no contradiction | under 1 s |
| Masses of the two finite certificates, clean-room | equal to `PROOF.md` 3.1 | 1 s |
| Exact measure of 9,446 squares, certificate for $k = 24$ | none below 1; the 40 rechecks of the 1399 lane reproduced | 136.4 s |
| The same on two planted certificates (C9) | 286 and 61 below 1 | 121.6 s, 126.6 s |
| The same on the file of side 23 cut from $k = 24$ | 104 of 9,296 below 1 | 150.9 s |
| Checker, C0 and C8: column 0 of $k = 24$, with and without the sanitizer options | equal counts, equal to the author’s log | 48.1 s, 50.6 s |
| Checker, C1: mass 568.365, column 0 | $c = 7$; column accepted; no claim | 46.8 s |
| Checker, C2, C5, C6, C7 | refused on reading | under 0.1 s |
| Checker, C3: densities times $999/1000$, column 0 | 43 open boxes; killed at the limit | 1,191.6 s |
| Checker, C4: corner block zero, column 0 | `REJECTED: open boxes` | 444.3 s |
| Checker, S1 and S2: side 23, column 0 | `REJECTED: open boxes`; column accepted | 89.7 s, 0.1 s |
| Differential test, $k = 24$ and side 23 | 7,014 boxes, no bound above an exact value | 334.6 s, 120.8 s |
| Differential test on four mutated copies | three detected, one not | 195.7 s |

Python 3.14.7, standard library only; the programs that read source files run under
`python3 -I`. gcc 13.3.0 with `-O3 -fsanitize=signed-integer-overflow,shift
-fsanitize-undefined-trap-on-error`, without OpenMP, for the checker; `-O2` and the same
options for the shared library of the source’s harness.
About 51 CPU-minutes of computation in all, one core at a time, no run above 20 minutes.

## Comparison With Earlier Reviews

**Beside the review of #1399**, of the day before, on the same pinned tree.
That one checked a Lean theorem and left the C checker to a single run.
This one has no theorem and no certificate to check, and gives the checker the audit
that one did not.
The two are complementary: what that review verified about Lemma 1, the
certificates for $k \ge 24$ and the Lean route is cited here, not repeated.

**Beside the review of #1402**, from the same account 22 minutes earlier and also
without its attachment.
There the method itself was in the attachment, so nothing beyond the claim’s consistency
could be examined. Here the method is public and only the data is missing, so the review
can say that the route is sound as far as it was examined and that one file stands
between the claim and a replay.

## Relation to the Import

Nothing is registered and no record is edited.
Under OR-18 the packet keeps this lane’s programs and receipts and none of the source’s
files, apart from four short diffs that say how the mutated copies differ from
`verify_exact.c`.
[The packet’s README](../../../packing/resources/web/tessera-1405-review-2026-12-24/README.md)
gives the steps to repeat each check.
The owner questions are with bead `think-85jv`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
