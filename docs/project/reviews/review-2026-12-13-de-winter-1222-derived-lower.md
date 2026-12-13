# Joost de Winter’s 21 Derived Lower Bounds (#1222): Stage 4 Mathematical Review

**Date:** 2026-12-13 UTC. **Subject:** the claims of issue
[#1222](https://github.com/jlevy/squares/issues/1222) (“Close the verified lower-bound
table under deletion and integer borders”, filed 2026-12-12T07:17:35Z by the account
`JoostdeWinter`), with the archive `attachments/lower-derived-21.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/97eaa74bf7f18730136682ca3f39b1ca7aecb27d)
at commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`:

- 21 lower bounds, each from a bound already verified on another count, by deletion
  ($t = 0$) or by an integer border of width $t$;
- the border: with $k = \lfloor \sqrt n \rfloor$, a packing of $n$ squares at side
  $L \ge k$ takes a $t \times (k + t)$ grid above it and a $t \times k$ grid to its
  right at side $L + t$, adding $(k + t)^2 - k^2$ squares, so $s(n) \ge s(m) - t$
  whenever $m \le n + (k + t)^2 - k^2$, with a strict sign kept;
- “a table update, not a claim of 21 new independent proofs”, which supersedes no bound
  shown only as reported;
- the archive’s README: a closure over 1 to 324 under monotonicity, $t$-layer borders
  and $q$-fold tilings moves exactly these 21 counts.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `attachments/lower-derived-21.zip` | 5,082 | `355b90ded1069c289e2e56e657eed79543cc53b2748005cb2587d90f7e2f5df0` |
| its `lower-derived-21/README.md` | 1,334 | `d3aa4e2300901cfe572426a8fb9756d8760b0793e5e7935edafddddb73edbd0a` |
| its `lower-derived-21/derived-lower-bounds.csv` | 4,130 | `faad635b7e9af35fd12a9f1a5e9e6db83705d77eac621aa1c8ceeaf3289166dd` |
| its `lower-derived-21/verify_derived.py` | 6,713 | `3de935bf8a62f7d04dd641f97c912a031e0208998cd9b913bec69cca09ead019` |

**Reviewed at:** `main` at `0c7c343063`, and the pin above.

**Reviewer:** Claude, tbd-strong-max, maximum reasoning: an AI reviewer run as the blind
Stage 4 mathematical review lane `r1228`, which also reviewed issue #1228
([its review](review-2026-12-13-karakus-1228-half-integer.md)), whose border entries use
this issue’s argument.
The import bead is `think-5rod`. The issue says GPT-6.3 Astra (OpenAI) did the work, so
the producer’s tools and this reviewer are of two system families (F8). The lane froze
its plan and controls, then its checker, then its findings, before it opened the
archive; the digests and the order are in
[`packing/resources/web/de-winter-1222-review-2026-12-13/`](../../../packing/resources/web/de-winter-1222-review-2026-12-13/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: accepted.
All 21 rows are decided here in exact arithmetic from the register on `main`, both rules
are sound as you state them, and no finding is blocking, major or minor.**

- **Every row reproduced.** Thirteen deletion rows and eight border rows, each border
  with $t = 1$ and $m = n + 2k + 1$ exactly.
  Every premise is the verified lower bound of its count on `main`, and every bound is
  that premise less $t$, exactly; the surd at 18 is $4 + \sqrt 2 / 2$.
- **Every relation kept.** Eleven rows are strict, from strict premises of T-375; nine
  are non-strict, from non-strict ones; the row at 18 comes from
  $s(27) = 5 + \sqrt 2/2$, an equality (T-367), so $\ge$ is right there.
- **Every bound in its place.** Each lies above its count’s verified lower bound, below
  its reported lower bound and below its verified upper bound; the gains, from 0.001774
  at 18 to 0.139687 at 116, are your column to six places.
- **Your closure reproduces.** This review’s own closure of `main`’s verified lower lane
  over 1 to 324 moves exactly these 21 counts.
- **Your checker reproduces.** `verify_derived.py` prints its 21 rows,
  `21/21 claims pass, 5/5 negative controls refused` and `PASS`.
- **One row would be superseded.** Issue #1228 claims $s(127) > 23/2$, which would
  replace your row 127 (F4).

Nine findings, all notes.
There are two [questions](#questions-for-the-author).

## Claims by Status

*Decided* means decided by this review’s own program in exact arithmetic.
*Re-derived* means worked through by hand.
*Replayed only* means the source’s program was run here and printed what the source
says. *Measured* means a measurement that decides nothing about a bound.
*Read only* means the statement was read and nothing was run.

| Claim of the issue | Status | Result |
| --- | --- | --- |
| The 21 rows of the table | decided | all true |
| The border adds $(k + t)^2 - k^2$ squares when $L \ge k$ | re-derived | true (F2) |
| A strict premise stays strict | re-derived | true, by attainment |
| Each premise is confirmed: T-375 for ten counts, T-367 at 27 | decided against `main` | true (F1) |
| No unverified reported lower bound is assumed | decided against `main` | true |
| The table supersedes no bound shown only as reported | decided against `main` | true: every row is below its reported lower bound (F3) |
| The 117 example: $1200326/100405 - 1 = 1099921/100405$ | decided | true |
| The closure over 1 to 324 moves exactly these 21 counts | measured | reproduced (F5) |
| `verify_derived.py` passes | replayed only | `21/21 claims pass, 5/5 negative controls refused`, `PASS` |
| Retain the original certificates’ credits | read | for the owner |
| GPT-6.3 Astra did the work | read only | (F8) |

## Scope

**Read before the plan was frozen.** The lane’s brief; the issue’s body (no comments at
the read); the triage entry of the issue and the note of bead `think-5rod`, which give
the pin, the digest and that each premise equals its count’s verified lower bound; on
`main`, the frontmatter of `packing/frontier/n-027.md`, `n-115.md`, `n-116.md` and
`n-163.md`, and the rows of T-375’s `claims-final.csv` at the ten premise counts.

**Read after the findings freeze.** The archive: `README.md`, `derived-lower-bounds.csv`
and `verify_derived.py`. Then, for the comparison, the review of issue #1116, which
proved the two rules for that issue’s table.

**Never run.** Nothing was left unrun; the archive holds no other program.

## Custody and Licences

- The archive was written out of a `git clone --no-checkout` with `git cat-file` into a
  directory of its own, and unzipped into another.
- Its digest is the triage’s. It was added in commit `15ea4eb` on 12 December at 06:37
  UTC, 40 minutes before the issue, and is unchanged at the pin.
- The issue links the archive on the source’s `main` branch rather than at a commit; the
  triage pinned `97eaa74`, and the bytes reviewed are the pin’s.
- The root `LICENSE` is MIT, copyright Joost de Winter, and the root README says all
  files are released under it.
- The review packet retains no file of the archive: digests, this review’s programs and
  their receipts only.

## The Claim, Re-Derived

Each row says $s(n) \ge B - t$, or $s(n) > B - t$, from a premise $s(m) \ge B$, or
$s(m) > B$, with $t \in \{0, 1\}$.

- **R1, deletion ($t = 0$).** If $m \le n$ then $s(m) \le s(n)$: deleting squares from a
  packing of $n$ leaves a packing of $m$ in the same square.
- **R2, border ($t \ge 1$).** Let $k = \lfloor \sqrt n \rfloor$. A packing of $n$ unit
  squares in $[0, L]^2$ has $L^2 \ge n$, so $L \ge \sqrt n \ge k$. In $[0, L + t]^2$,
  put a grid of $t$ rows of $k + t$ squares in $[0, k + t] \times [L, L + t]$, which
  fits since $k + t \le L + t$, and a grid of $k$ rows of $t$ squares in
  $[L, L + t] \times [0, k]$, which fits since $k \le L$. The second lies below height
  $k \le L$ and the first above $L$, and both lie outside $[0, L]^2$, so all interiors
  are disjoint. That is $t(k + t) + tk = (k + t)^2 - k^2$ new squares, so
  $s(n + (k + t)^2 - k^2) \le s(n) + t$, and with R1, $s(m) \le s(n) + t$ for every
  $m \le n + (k + t)^2 - k^2$.
- **Strictness.** The minimum side is attained.
  If $s(m) > B$ and $s(n) \le B - t$, then $n$ squares fit at side $s(n)$, so $m$ fit at
  side $s(n) + t \le B$, a contradiction.
- **R3.** Each premise is the verified lower bound of its count on `main`, with the
  relation it is proved with.

A $t$-layer border is $t$ one-layer borders, each valid because the side stays at least
the current $\lfloor \sqrt{\cdot} \rfloor$; all eight border rows here use $t = 1$. This
is the rule behind T-365.

## What This Review Decided

`r1222_derive.py` read the issue’s table from the retained body, the case records on
`main` and T-375’s `claims-final.csv`, and checked each row in `fractions` and exact
comparisons of $a + b\sqrt c$ with squarefree radicands.

| $n$ | From $m$ | $t$ | Bound | Premise on `main` | Verified lower on `main` now | Gain |
| ---: | ---: | ---: | --- | --- | --- | ---: |
| 18 | 27 | 1 | $\ge 4 + \sqrt 2/2$ | T-367, an equality | $4.70533308$ | 0.001774 |
| 116 | 115 | 0 | $\ge 1375175/125616$ | T-375 | the strip bound, $10.807764$ | 0.139687 |
| 117 | 138 | 1 | $\ge 1099921/100405$ | T-375 | the strip bound | 0.098685 |
| 126 | 125 | 0 | $\ge 112847/10000$ | T-375 | $281/25$ (T-365) | 0.044700 |
| 127 | 125 | 0 | $\ge 112847/10000$ | T-375 | the strip bound | 0.002771 |
| 139 | 138 | 0 | $\ge 1200326/100405$ | T-375 | the strip bound | 0.130091 |
| 140 | 163 | 1 | $> 11.957943548469026$ | T-375, strict | the strip bound | 0.089127 |
| 149 | 148 | 0 | $\ge 122673/10000$ | T-375 | $306/25$ | 0.027300 |
| 150 | 148 | 0 | $\ge 122673/10000$ | T-375 | the strip bound | 0.009324 |
| 164 | 163 | 0 | $> 12.957943548469026$ | T-375, strict | the strip bound | 0.118981 |
| 165 | 190 | 1 | $> 12.962837446159188$ | T-375, strict | the strip bound | 0.083419 |
| 191 | 190 | 0 | $> 13.962837446159188$ | T-375, strict | the strip bound | 0.111808 |
| 192 | 219 | 1 | $\ge 2123/152$ | T-375 | the strip bound | 0.078677 |
| 220 | 219 | 0 | $\ge 2275/152$ | T-375 | the strip bound | 0.105699 |
| 221 | 250 | 1 | $> 14.968490987757593$ | T-375, strict | the strip bound | 0.072311 |
| 251 | 250 | 0 | $> 15.968490987757593$ | T-375, strict | the strip bound | 0.098065 |
| 252 | 283 | 1 | $> 15.972476438397816$ | T-375, strict | the strip bound | 0.069555 |
| 284 | 283 | 0 | $> 16.972476438397816$ | T-375, strict | the strip bound | 0.094137 |
| 285 | 318 | 1 | $> 16.97459518711171$ | T-375, strict | the strip bound | 0.065756 |
| 319 | 318 | 0 | $> 17.97459518711171$ | T-375, strict | the strip bound | 0.089257 |
| 320 | 318 | 0 | $> 17.97459518711171$ | T-375, strict | the strip bound | 0.060520 |

The strict bounds are the issue’s exact rationals, which terminate at the places shown.
The strip bound is T-083’s $1/2 + \sqrt{n - \lfloor \sqrt n \rfloor + 1/4}$. The
premises from T-375 are all proved under its evidence `E-de-winter-1060-lower-replay`;
the premise at 27 is T-367’s, under `E-n027-wlo2-1130-replay`.

### Controls

The plan stated each control and its expected outcome before the archive was opened.

| Control | What was changed | Outcome |
| --- | --- | --- |
| C1 | 117 from 139 at $t = 1$ | Refused by the count rule: $139 > 117 + 21$ |
| C2 | 116 from 115 with the sign made strict | Refused: the premise is non-strict |
| C3 | 116 from 115 with the bound raised by $10^{-12}$ | Refused: the bound is not the premise |

No control came out other than as stated.

## The Source’s Checker, Read and Replayed

Read after the findings were frozen.

**`verify_derived.py`** (standard library) holds its numbers as $a + b\sqrt c$ with
rational parts and decides each sign exactly (`sign_of_difference`, line 44). It carries
the premises, the current verified lower bounds and the 21 claims as constants
(`PREMISES`, line 80; `CURRENT`, lines 95 to 99; `CLAIMS`, line 102), re-derives each
bound by its rule, refuses a border whose $k$ exceeds $\sqrt n$ (line 140), and requires
each bound above the current one.
Its five controls include a border with $k$ above $\sqrt n$, at 117 and at 18. It reads
nothing from the register, so it checks the table against its own constants (F6); this
review checked them against `main`.

**`derived-lower-bounds.csv`** agrees with this review’s derivation and with `main` in
every row: rule, premise, bound and gain.
Its gain column is the 12-place floor, as its header says.

**Replayed only.** From a scratch directory outside the archive, with an empty
environment, on CPython 3.14.7:

```text
21/21 claims pass, 5/5 negative controls refused
PASS
```

The run took 0.02 CPU-seconds; the 21 lines above those two are in
`out/source-replay-1222.txt`.

## Against the Register

Facts for the import; this review changes no record and decides nothing about one.

- **The verified lane only.** Every bound is above its count’s verified lower bound and
  below its reported lower bound, so the table raises the verified lane at 21 counts and
  the reported lane at none.
- **The closure.** `r1222_post.py`, after the freeze, closed `main`’s verified lower
  lane over 1 to 324 under deletion, borders of any width with
  $k = \lfloor \sqrt n \rfloor$, or the larger of that and $\lfloor$ the verified bound
  $\rfloor$, and $q$-fold tilings $s(q^2 n) \le q\,s(n)$. It moved exactly these 21
  counts to exactly these values, in two passes, with no undecided comparison.
- **With issue #1228.** Adding that issue’s 39 claimed values to the closure changes no
  row here except 127, which $s(127) > 23/2$ supersedes.
  It also moves 155, 181, 209, 239, 271 and 305, which belong to that issue’s import
  ([its review](review-2026-12-13-karakus-1228-half-integer.md), F8).

## Trust Boundaries

- **This review’s checker** trusts CPython’s `Fraction` and its own exact comparison of
  surds, which its 17 self-tests exercise, and reads the case records on `main`.
- **With the source.** No code; this review’s checker was frozen before the archive was
  opened.
- **With `main`.** The premises are the register’s; this review takes them as
  established, as the issue does.
  They are T-375’s and T-367’s, each `V3`/`C3` on `main`.
- **System family.** The producer’s tools are GPT-6.3 Astra (OpenAI) by the issue; this
  reviewer is Claude (F8).

## Findings

Each finding is graded blocking, major, minor or note.
None is blocking, major or minor.

**F1 (note): every premise is on `main` with the relation the table uses.** The ten
premise counts are T-375’s, each the case record’s verified lower bound with evidence
`E-de-winter-1060-lower-replay`; the five strict ones, at 163, 190, 250, 283 and 318,
are strict rows of T-375’s `claims-final.csv` whose endpoints are the case records’.
The premise at 27 is T-367’s exact value, and 27 is closed on `main`, verified lower
equal to verified upper.

**F2 (note): the rules are sound, and the border is T-365’s.** Deletion needs only that
$s$ is nondecreasing.
The border needs $L \ge k$, true by area, and adds exactly $(k + t)^2 - k^2$ squares.
Every border row has $t = 1$ and $m = n + 2k + 1$, the one-layer step of T-365; the
archive’s README says the same, citing the review of issue #1116.

**F3 (note): the reported lane does not move.** Every bound is below its count’s
reported lower bound, as the issue says.
The gains are over the verified lane only.

**F4 (note, for the import): row 127 would be superseded.** Issue #1228 claims
$s(127) > 23/2$ by a finite measure, which this lane reviewed: its own checker accepts
it, replayed only here.
If that is imported, row 127, $s(127) \ge 11.2847$, is superseded.
No other row shares a count with that issue.

**F5 (note): the closure claim is reproduced.** On `main` the closure moves exactly the
21 counts, for either choice of $k$; borders of width 2 or more and $q$-fold tilings add
nothing.

**F6 (note): the archive’s checker checks the table against its own constants.**
`verify_derived.py` holds the premises and the current verified bounds as literals
(lines 80 to 99) and reads nothing from the register, so its `PASS` says the table is
consistent with those literals.
That they are the register’s was decided here, against `main` at `0c7c343063`.

**F7 (note): the archive is linked on a branch.** The issue’s link points at the archive
on the source’s `main` branch.
The triage pinned `97eaa74`; the archive has not changed since it was added in
`15ea4eb`.

**F8 (note): two system families.** The issue says GPT-6.3 Astra (OpenAI) did the work.
This reviewer is a Claude agent.

**F9 (note, for the owner): the filing account.** The issue was filed by `JoostdeWinter`
(id 31475448), which owns the source repository and is the account from which the
maintainer asked, on issue #1198, for a confirmation about the account
`JoostdeWinter641`. The commit that added the archive names
`31475448+JoostdeWinter@users.noreply.github.com` as author and committer, a field that
whoever pushes sets freely.

## Things That Did Not Go to Plan

- **The self-test found a gap before the checker freeze.** Two equal values written with
  different radicands, $\sqrt{1/2}$ and $\tfrac12\sqrt 2$, could not be compared; the
  radicands are now reduced to squarefree integers.
- **The frozen checker refused row 18 on the subject**, for a fault of its own: it took
  the relation at 27 from T-375’s row of `claims-final.csv`, a strict bound at
  $565532001/10^8$ that T-367’s exact value supersedes on `main`. It now takes a
  relation from that file only when the row’s endpoint is the case record’s, and uses
  $\ge$ at a closed count.
  The amendment was made before the findings freeze, and the frozen checker’s run is
  kept (`out/derive-1222-frozen-checker.json`).
- **The plan’s clock time is approximate.** It says about 04:45 UTC; the commit that
  froze it is dated 04:41:52.

## Comparison With Earlier Reviews

Read after the findings were frozen.
Before the freeze the lane had seen the review of issue #1116 only by its file name and
as the triage cited it.

[The review of #1116](review-2026-12-07-grotex-1116-derived-lower.md) proved deletion
monotonicity and the one-layer border with $s(n) \ge k$ for Jiahao He’s table, and a
closure of `main` then moved exactly eight counts, 110 to 112 and 122 to 126; that table
is T-365. This review’s derivation of the two rules agrees with that one.
The 21 counts here are what the same closure finds after T-375 and T-367 were
registered; 126 is in both tables, and this issue’s row raises T-365’s $281/25$ there to
$112847/10000$.

## Questions for the Owner

This review decides none of these.

1. **Significance.** The draft is S2. This review proposes **S1**, “a routine
   consequence”: every row is the image of a registered `V3`/`C3` bound under one of two
   rules the register already holds, no reported bound moves and no rule is new, and the
   issue calls itself a table update.
   T-156, a bound by monotonicity from T-155 scored S1 as “bookkeeping and a routine
   consequence”, is the nearest precedent in kind.
   T-365, the nearest in content, is S3 because it also raised the reported lane at five
   counts and brought the border rule into the register, which this issue does not do.
   S2 is defensible if the 21 verified moves are weighed as citable on their own.
2. **Rungs.** The rows are decided here by a clean-room exact derivation from the
   register, and the source’s checker was replayed.
   Which `V` and `C` rungs that supports is not decided here.
3. **Credit.** The issue asks to keep the premises’ credits: T-375’s for ten counts and
   T-367’s at 27. T-365, the precedent, credits its deriver “after” the premises’
   authors.
4. **Row 127** and issue #1228 (F4).

## Questions for the Author

1. Would you pin the archive by commit in the issue (F7)? `97eaa74` is what this review
   read.
2. `verify_derived.py` checks the table against constants (F6). Would a version that
   reads the premises from the register’s case records help the next update?

## Verdict

**Accepted.** All 21 bounds follow from bounds verified on `main` by deletion or a
one-layer border, decided here in exact arithmetic with the relations kept, and both
rules are sound. They raise the verified lower bound at 21 counts and the reported lower
bound at none; row 127 would be superseded by issue #1228 if that is imported.
The archive’s checker agrees, replayed only.

## What I Ran

All programs ran under CPython 3.14.7 (`packing/.venv/bin/python3`) with `-I`.

| Program | Output | CPU |
| --- | --- | ---: |
| `r1222_selftest.py` | 17 of 17 | under 1 s |
| `r1222_derive.py`, frozen | 20 rows accepted, row 18 refused for the relation at 27 | under 1 s |
| `r1222_derive.py`, amended | 21 of 21; controls 3 of 3 | under 1 s |
| `r1222_post.py` | the archive matches; the CSV agrees; the closure moves exactly the 21 | 3.5 s |
| The archive’s `verify_derived.py` | `21/21 claims pass, 5/5 negative controls refused`, `PASS` | 0.02 s |

Under 10 CPU-seconds in all.
No validation is held back.

## Relation to the Import

This review registers nothing and touches no register, frontier page, claim, witness or
result.

- **For the import lane.** The subject is the issue’s table and the archive at the pin,
  with the digests above.
  The receipts are in the packet’s `out/`: `derive-1222.json` for the rows,
  `post-1222.json` for the archive and the closure, and `source-replay-1222.txt` for the
  replay.
- **Order with #1228.** If both are imported, row 127 is the only one to drop.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
