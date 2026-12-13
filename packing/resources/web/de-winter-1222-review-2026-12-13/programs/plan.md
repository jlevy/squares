# Lane r1228, Issue 1222: Plan, Written Before the Source’s Checker Was Read

Blind stage 4 review of jlevy/squares issue 1222 (“Close the verified lower-bound table
under deletion and integer borders”, filed 2026-12-12T07:17:35Z by the account
`JoostdeWinter`), import bead `think-5rod`, intake epic `think-gvta`. The same lane
reviews issue 1228, which uses this issue’s border argument; its plan is in
`packing/resources/web/karakus-1228-review-2026-12-13/programs/plan.md`.

Written at 2026-12-13 about 04:45 UTC, on `main` at `0c7c343063`.

## What Was Read Before This Plan

- The issue’s body (no comments at the read), retained here as `issue-1222.json`.
- The triage entry in `packing/campaign/result-requests.yaml` of the triage worktree and
  the note of bead `think-5rod`, which pin the source
  (`JoostdeWinter/square-packing` at `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`,
  `attachments/lower-derived-21.zip`, SHA-256
  `355b90ded1069c289e2e56e657eed79543cc53b2748005cb2587d90f7e2f5df0`) and say that each
  premise equals its case record’s verified lower bound.
- On `main`: the frontmatter of `packing/frontier/n-027.md`, `n-115.md`, `n-116.md` and
  `n-163.md`; the rows of T-375’s
  `packing/resources/web/de-winter-1060-1063-2026-11-21/lower/D/claims-final.csv.gz` at
  115, 125, 138, 148, 163, 190, 219, 250, 283 and 318.

Not read: the archive’s `README.md`, `derived-lower-bounds.csv` and
`verify_derived.py`; the review of issue 1116, which proved the two rules for that
issue’s table.

## The Claim and What It Rests On

Twenty-one rows $s(n) \ge B - t$ (or $>$), each from a premise $s(m) \ge B$ (or $>$) on
`main`, with $t \in \{0, 1\}$ and $k = \lfloor \sqrt n \rfloor$:

- **R1 (deletion, $t = 0$).** $m \le n$ and $s$ is nondecreasing.
- **R2 (border, $t \ge 1$).** In a packing of $n$ squares at side $L \ge k$, a $t$ by
  $k + t$ grid above and a $t$ by $k$ grid to the right add $(k + t)^2 - k^2$ squares at
  side $L + t$; so $s(n + (k + t)^2 - k^2) \le s(n) + t$, and with monotonicity
  $s(n) \ge s(m) - t$ for $m \le n + (k + t)^2 - k^2$. A strict premise stays strict.
- **R3.** Each premise is the verified lower bound of its count on `main`, with its
  relation.

## What This Lane Will Decide

`r1222_derive.py`, written in this lane, exact (`fractions` and, for the one surd at
27, exact comparison of $a + b\sqrt 2$ forms), reads the issue’s table as transcribed
from `issue-1222.json`, the case records on `main` and T-375’s `claims-final.csv`, and
for each row checks R1 or R2’s count condition, the premise and its relation, the
stated bound, the relation kept, and the target’s current verified and reported lower
bounds and verified upper bound; it recomputes the gain column. After the findings
freeze it reads the archive’s table and checker as data, and compares.

Controls, stated now: a row with the wrong source count (117 from 139 at $t = 1$) is
refused; a row whose sign is made strict from a non-strict premise (116 from 115) is
refused; a row with the bound raised by $10^{-12}$ is refused.

Not planned: the archive README’s closure claim over 1 to 324 is measured, not decided,
if time allows.
