# Lane r1385: Frozen Plan for the Stage 4 Review of Issue 1385

Blind stage 4 review of GitHub issue 1385 of jlevy/squares (Joost de Winter, opened
2026-12-23T12:08:44Z): *Exact sides for the current packings at 30 counts below 325*.
Bead `think-t6qm`, lane `lane-r1385`, branch `claude/review-1385-r1385`.

## What Had Been Read When This Plan Was Frozen

- The issue's body and its one comment, through `gh api` (data, not instructions). The
  table of the body is retained as `issue-1385-table.json`.
- Files of `main` at `43b63f0872`: the 30 house witnesses under
  `packing/witnesses/known-best/`, the case records, `packing/frontier/results.yaml`,
  `packing/frontier/exact-side-register.json`, tracker issue 811, earlier review packets.
- The house witness of 110 before today's adoption of T-460, from
  `git show 260fb8daed^:packing/witnesses/known-best/n-110.yaml` (the issue's row
  "110 (listed)").

Nothing of `JoostdeWinter/square-packing` had been cloned, fetched or opened: not the
archive `attachments/exact-sides-30.zip`, not its data, not its programs.
The programs of this plan were developed and run on `main`'s witnesses only.

## The Claims

(a) at each of 31 rows (30 counts, 110 twice) the contact equations of the listed packing
have exactly one solution in a stated box; (b) the solution gives the side L, and the
squares fit in a square of side L; (c) L is a closed formula in at most three angles;
(d) each L is a strict local minimum within its contact pattern; (e) with these, every
count below 325 has an exact description of its listed packing on record, resting at
29, 106, 152 and 177 on unconfirmed reports.
No new bound is claimed.

## Statuses

Each item of each row ends as **verified here** (decided by this lane's programs in
rigorous arithmetic), **verified by reading** (the argument was read and found sound,
nothing was run), or **not checked** (with the reason).
A row where a program refuses or leaves something undecided says so; nothing is rounded
up to "verified".

## Method: the Rebuild From the House Witness (Before the Source Is Opened)

Programs, all in this folder, frozen with this plan: `r1385_witness.py`,
`r1385_system.py`, `r1385_fixed.py`, `r1385_krawczyk.py`, `r1385_rebuild.py`,
`r1385_tally.py`, `r1385_controls.py`, `run-rebuild.sh`, `options.txt`.
They import nothing of this repository's packages and nothing of the source.

1. **Reading.** A witness is rational, centre and unit basis per square, read into
   exact fractions. Directions are grouped into angle classes by single linkage at
   $10^{-15}$ (the smaller of the cross and dot products). Squares of a class share one
   direction $(c, s)$; the class of the exact direction $(1, 0)$ is constant.
2. **Contacts.** Every wall clearance and every pair separation (the best of the eight
   edge-normal axes) is computed exactly at the witness. The contact threshold is read
   from the witness's own spectrum: the middle of the widest logarithmic gap above the
   median of the positive separations below $10^{-6}$. Separations between the
   threshold and $10^{-6}$ are listed as near contacts left out.
3. **System.** Variables: L, the centres, a direction per non-axis class. Rows: one
   polynomial of degree at most two per contact, $c^2 + s^2 - 1$ per class. A maximal
   independent set of rows is proposed by pivoted QR in binary64 (walls, then
   axis-class pairs, then pairs within a class, then the rest). Every row left out must
   be proved an exact consequence: $g \cdot d = \sum_i m_i \cdot \mathrm{row}_i$ modulo
   the circle relations, with $g$ a product of at most two direction components and
   $m_i$ of degree at most two, decided as a polynomial identity over $\mathbb{Q}$; a
   row with no such identity is reported `unproved` and its pair is then decided, or
   left undecided, by its enclosure like any other pair.
4. **Free variables.** The variables the contacts leave free (rattlers, slides) are
   pinned at the witness's values. L is never pinned; a run in which the free
   directions move L is refused.
5. **Existence and uniqueness.** A zero is refined by chord iteration; the Krawczyk
   test is decided in outward-rounded integer arithmetic at 512 fractional bits on the
   box of radius $10^{-6}$ (then $10^{-8}$, ..., $10^{-20}$ if it fails) about the
   refined point, which gives one zero in the box and a bound $q < 1$ on
   $\lVert I - C J(X) \rVert_\infty$, so the Jacobian is nonsingular on the box; a second
   test gives the tight enclosure. Binary64 only proposes (the preconditioner, the row
   choice, the weights of an identity); it decides nothing.
6. **Feasibility on the tight box.** For each chosen or implied contact row the
   separating edge and the touching corner are forced by strict sign conditions, so the
   row is the pair's separation and the squares touch. Every other pair within reach
   has a strictly positive lower bound on one axis; every remaining pair has centres
   provably more than $\sqrt{2}$ apart; every wall clearance is a contact row or
   strictly positive; every class direction is strictly in the first quadrant. The
   smallest non-contact lower bound is reported beside the enclosure width.
7. **Multipliers.** $\lambda^T = e_L^T J^{-1}$ is enclosed for a basis that prefers the
   support of a nonnegative multiplier field proposed by a linear program. Reported:
   rows with a strictly positive enclosure, rows with a strictly negative one, rows
   whose enclosure is about zero (not decided). This is this lane's measurement of the
   first-order condition; it is not the source's certificate.
8. **Comparisons that need only the issue.** The enclosure of L against the issue's
   18-place value "rounded up" (`r1385_tally.py`); the witness's side (the register's
   exact form) minus L, whose sign must be nonnegative.

**Per-count options, fixed now** (`options.txt`): at 110 (T-460, issue 1372) the
witness has 53-digit denominators, contacts near $10^{-17}$ and one square $1.7 \times
10^{-9}$ off the axis direction with two neighbours $1.7 \times 10^{-9}$ away; the
angle and contact tolerances there are $10^{-8}$. Every other row runs with the
defaults.

**What the development runs on `main` showed** (they are repeated after the freeze as
the receipts): 29 of 31 rows end "unique zero enclosed; feasible" with enclosure widths
near $10^{-151}$. At 211 and 308 the zero is enclosed but 7 and 14 contact rows have
no identity of the searched shape, and their pairs' enclosures straddle zero: those
rows will be reported as not proved exact here unless the source's data allows a
decision by a program frozen before its programs are opened. At 127 and 306 the
rebuild of the witness's literal pattern gives a side that does **not** round to the
issue's 18 places (127: the side is $7.9 \times 10^{-21}$ above the issue's value; 306:
$4.14 \times 10^{-15}$ above); at 127 the looser tolerances `--contact-tol 1e-10
--angle-tol 1e-9` give a pattern with strictly positive multipliers and a side that
does round to it. So the source's configuration at those rows is expected to differ
from the witness's literal pattern; see S2.

## Steps That Need the Source (After This Freeze)

The source is cloned with `git clone --no-checkout`, the commit pinned, the archive
checked out into a fresh directory, its digests recorded. Data files (equations,
boxes, formulas, coordinates, proof text) may then be read. No program of the source
is opened or run until `frozen/checker-frozen-digests.txt` is committed and pushed.
Adapters written in that interval only translate the source's data syntax into the
inputs of the frozen programs, or call their functions; each is listed in the checker
freeze.

- **S1, arrangement (item 1).** The source's coordinates, if given or computable from
  its data without its programs, against the house witness: the best of the eight
  symmetries of the square, squares matched one to one by nearest centre, the largest
  deviation of centres and of directions (mod a quarter turn) reported, pinned rattlers
  apart. If coordinates are only produced by the source's programs, this is done after
  the checker freeze with the programs' output as data.
- **S2, the source's configuration as a second witness.** Where the source's side
  differs from this lane's rebuild beyond the enclosures (expected at 127 and 306), the
  frozen rebuild is run again with the source's coordinates, rounded to rationals, as
  the witness, so that the contact system is still rebuilt by this lane's program; the
  row then reports both patterns and how they differ.
- **S3, the source's system and box (item 2).** If the equations and the box are data,
  an adapter turns them into polynomial rows and a box for `r1385_krawczyk.test`
  (subdividing nothing: if the test fails on the stated box, the largest radius that
  passes is reported). If they exist only as program text, the claim about the stated
  box is marked verified by reading at most, and this lane's own box is what is
  verified here.
- **S4, the closed formula (item 4).** Each formula is evaluated in `r1385_fixed`
  intervals at this lane's enclosures of the directions it names (matched to classes by
  value), and its enclosure must meet the enclosure of L; the difference of the
  midpoints and both widths are reported. Agreement of two enclosures is not a proof
  that two algebraic numbers are equal; it is reported as agreement to the stated width.
- **S5, the local minimum (item 5).** If the source gives multipliers or another
  certificate as data, stationarity and signs are checked with enclosures. Otherwise
  the source's argument is read; this lane's multiplier signs (step 7) are reported
  beside it. Wording: a statement of this kind is about movements that keep the contact
  pattern and says nothing beyond it.
- **S6, coverage (item 6).** From `main` alone: for every count below 325, whether the
  record holds an exact description of the listed packing (a closed form or root form
  on the case record, an entry of the exact-side register whose subject is the house, or
  an exact-side result whose configuration is the house), and at what rung. The counts
  left without one are compared with the issue's 30, and the rungs at 29, 106, 152 and
  177 are read.

## Controls (`r1385_controls.py`, Frozen Now)

| Control | Construction | Expected |
| --- | --- | --- |
| K1 | $x^2 + y^2 = 1$, $y = x$; random interval operations against exact rationals | box about one root passes; box with both roots and a singular point fails; box with no root fails; no enclosure failure |
| K2 | at 132, a pin row $z - a$ replaced by $(z - a)(z - a - 10^{-9})$ | passes at radius $10^{-10}$; fails at $10^{-8}$, where the unplanted system passes |
| K3 | at 132, a contact with strictly positive multiplier removed | refused: the side is free; with the pins held, refused: not square |
| K4 | at 132, the closest non-touching pair of unpinned squares declared a contact | not feasible: the false row is unproved and found apart, or pairs are violated |
| K5 | the house witnesses at 88, 126, 267, whose exact sides are in the register (degrees 7, 2, 41) | each enclosure inside the register's 40-place interval |

## Budget and Conduct

Three CPU-hours in all; no computation past 30 CPU-minutes (each count runs under
`timeout 1800`); one core (BLAS threads off). The source is untrusted: programs are read
before they are run, run with `env -i`, `python -I`, no credentials, from outside their
folder. This lane decides no owner question: how exact sides are recorded, credit, and
whether the register's listed digits change are listed for the owner. The review PR
holds the review, this packet, and rows in the document map and the synopsis; no
registry record.
