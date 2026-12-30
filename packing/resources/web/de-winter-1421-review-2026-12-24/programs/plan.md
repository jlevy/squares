# Review Plan for Issue 1421 (Frozen Before the Source Was Cloned)

Lane `lane-r1421`, bead `think-djhy`. Frozen 2026-12-24 UTC, about 11:40.

## What Is Under Review

Issue 1421 (`JoostdeWinter`, 2026-12-24T10:36:05Z, no comment when read; body SHA-256
`bb8cd1e5…e8ed`) claims seven strict lower bounds, $s(775) > 27.936310$,
$s(832) > 28.948510$, $s(891) > 29.954990$, $s(951) > 30.918410$, $s(952) > 30.959440$,
$s(1014) > 31.925360$ and $s(1015) > 31.962850$, and two general bounds for positive
integers $j$: $s(k^2 - 8 - j) > k - j/(2(k - 19.10))$ for $k \ge 30$ and $6j \le k - 20$,
and $s(k^2 - 8 - j) > k - j/(2(k - 18.69))$ for $k \ge 32$ and $5j \le k - 19$.

The proof, by the issue's account, stretches a packing on a smaller board to side $k$ and
weighs the stretched tiles with asa.jp's measure for $k \ge 26$ (issue 1399). Its material
is the folder `seven_lower_bounds_dec24` of `JoostdeWinter/square-packing`: a ten-page
note, the table, and four programs.

**Every bound here is conditional on the covering inequality of issue 1399 for
$k \ge 26$.** That inequality is reviewed on `main`, all 54 of its compiled evaluations
were replayed, and it is not registered. This review does not re-audit it.

Before this plan was frozen the lane read: the issue; `AGENTS.md`; the reviews of issues
1352, 1379, 1399 (with its addendum) and 1402 on `main`; the 1399 packet's
`r1399_measure.py`; the 1402 packet's `r1402_check.py`. It read no file of the source
and did not open the repository's web pages.

## Inputs Taken From `main`, Not Re-Audited

- The covering inequality of issue 1399 for $k \ge 26$: a measure on $[0, k]^2$ of mass
  $k^2 - \sigma_8$, $\sigma_8 = 4950281786640/618475290624$, giving every closed unit
  square in the board measure at least 1. Unregistered.
- `T-443`, `T-458`'s Section 7 inequality and `T-462`, as the 1379 and 1402 reviews state
  them, for the baseline only.
- `T-180` through `devtools.assemble_n1024_lower_bounds`, and the published manifest of
  `corpus/n-325-1024/witnesses/v1` (SHA-256 `f99bcc1a…44e5`).

## The Blind Part, Done Before the Clone

`programs/blind-derivation.md` and `programs/r1421_blind.py`, with the receipt
`out/blind.json`. They fix, before the source is seen:

- **K1.** What `main` holds at each of the seven counts, the gain of each claim over it,
  the standing upper bounds, and what the issue's "earlier lower bound" column is.
- **B1.** What `main`'s contraction inequality reaches at each count with $k \ge 29$.
- **B2.** What the reviewer's own stretch proves from the 1399 measure when a tile gains
  only where the measure is plain area.
- **B3.** A ceiling no claim may exceed.
- **K2.** The two general bounds at the seven counts, and against `T-462`'s row a.

## The Review Proper, in Order

1. **Custody (K3).** `git clone --no-checkout` into a fresh directory; pin the commit;
   write the folder's files out of Git objects; SHA-256 of the note and of the table
   against the issue; the table's Git blob against `k26_and_up/cover_c8.txt` at
   asa.jp's pin `c393827610a7…`; licence; commit trailers and stated AI assistance.
2. **The table as data (K4).** With the 1399 packet's `r1399_measure.py`, in place: the
   mass deficit $\sigma_8$ at the five sides 28 to 32; whether the centre is plain area
   (class $(12, 12)$: every cell density $2^{32}$, no line mass), which B2 and the issue's
   sentence "a stretched tile far from the walls has an area above 1" both need.
3. **The note, line by line.** The TeX source if the folder has one, else text extracted
   from the PDF by a tool run from elsewhere. For each lemma: the statement; whether the
   proof is complete; the direction of every inequality; where closed sets and strict
   inequalities enter. The list of things the note must establish is in
   `blind-derivation.md`, section 4, and each gets a verdict: verified by reading,
   verified by exact recomputation, verified by sampling, or not verified. Every gap is
   recorded with its line, however small.
4. **A clean-room recomputation (K5, K6), frozen before any program of the source is
   opened.** From the note's final inequality and the table's parameters, in exact
   `Fraction` arithmetic: the largest side the inequality certifies at each of the seven
   counts, compared with the stated digits (a strict lower bound must be rounded down);
   the two general bounds for every $k$ in their ranges, by whatever argument the note
   gives and by direct evaluation to $k = 400$; each hypothesis at its boundary.
5. **An independent test of the wall lemma (K7), frozen with the same commit.** Tiles
   near a wall, random and adversarial (many heights, angles, positions near a corner and
   at the ends of the stretched zone): the weight of the stretched tile, computed by the
   1399 packet's exact evaluator, against what the note claims for it. A counterexample
   is a blocking finding. Absence of one is evidence, not proof.
6. **The source's programs (K9).** Read in full, then run from the extracted commit under
   `env -i` with `-I -B`, no network, 20 CPU-minutes each at most: `strip/check.py`,
   `strip/tests.py`, `strip/example.py`, `second_check/run.py`. For each: what it proves
   and what it samples. One planted error in a copy (a cost-table entry lowered, or the
   nearest equivalent) must make a check fail.
7. **Relations, as facts (K10).** To issue 1402's bounds at 1014 and 1015 and to that
   review's by-products; to `T-462`; whether the general bounds exceed `T-458` or `T-462`
   anywhere, and `T-180`.
8. Findings frozen; then the review.

## What Would Change the Verdict

- A stretched tile, found by K7 or by reading, whose weight is below what the note
  claims: **blocking**.
- A step of the note that does not follow and that the reviewer cannot repair in a few
  lines: **blocking for verification**; the bounds are then "not verified", with the
  line.
- K5: a stated bound above what the note's inequality certifies: **finding against that
  bound**.
- B3 or K1: a claim at or above the ceiling or an upper bound: **contradiction**.
- Otherwise each step is reported as verified, and how, or not verified. No rung is
  assigned and no owner question is decided.

## Owner Questions Expected, Not Decided Here

The conditional status on issue 1399; the evidence class of a hand proof with programs;
credit among de Winter, asa.jp, Vachharajani, cyanseek, Tessera and the named models; the
report order against issue 1402.

## Budget

3 CPU-hours for the lane, 20 CPU-minutes for any one computation, one core while the load
is above 3, tree under 1 GB.
