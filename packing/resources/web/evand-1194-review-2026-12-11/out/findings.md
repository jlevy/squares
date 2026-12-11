# Lane r1194: Findings, Frozen 11 December 2026

Blind stage 4 review of jlevy/squares issue 1194. Subject:
`search/packer/candidates/s209_1204_sym.minpoly.json` in evand/square-packing at
`412e53061de276471314532b26aeb777939f2f20`, SHA-256 `18c86ffe…279c`.

## Verdict

**Mathematically sound; no gap found.** Every claim of the issue that this lane could
state exactly is decided by the clean-room checker, and each is true as stated.

## Decided (clean-room, exact arithmetic, before the source's checkers were read)

- **(a) Field.** $f$ is irreducible over $\mathbb{Q}$ (irreducible modulo 3). It has
  four real roots; `field.t_interval` holds exactly one, $t^* =
  -0.1572510171086318563897193323\ldots$, the third. The issue's $-0.157251017108632$
  is its rounding to 15 places.
- **(a) Side.** $p(s) = 0$ in $K$ for $s$ = `S.in_K`; the characteristic polynomial of
  $s$ on $K$ equals $p$ coefficient for coefficient; $1, s, \ldots, s^7$ are
  independent. So $p$ is the minimal polynomial of $s$, irreducible of degree 8 ($p$ is
  also irreducible modulo 3), and $\mathbb{Q}(S^*) = K$. $p$ has four real roots; exactly
  one lies in `S.interval` (width $2 \times 10^{-25}$), and $s(t^*)$ lies there: $S^*$
  is the second real root of $p$.
- **(a) Decimals.** $S^* =
  14.941322441259300696523967702014986639148462050630530555276216\ldots$; the issue's 41
  decimals are its truncation.
- **(a) Gap.** $R - S^* = 1.494132244130133608515379493694 \times 10^{-19} > 0$ for
  T-347's side $R$, and $R/S^* - 1 = 10^{-20} + 2.813 \times 10^{-32}$.
- **(a) Galois group, not claimed by the issue.** $S_8$ for $f$ and for $p$: irreducible;
  cycle type $(5, 2, 1)$ at 7, whose square is a 5-cycle, so the group is primitive and
  contains $A_8$ by Jordan's theorem; an 8-cycle at 3 is odd. Both discriminants are
  non-squares.
- **(b) Feasibility.** `VALID`. 836 wall conditions: 56 touching (identities in $K$), 780
  strict, none failing. 21,736 pairs: 576 touching, 21,160 strict, none overlapping.
  72,098 signs, all decided at the first precision ($2^{-64}$). Corner incidences: 2,948
  corner-on-side and 112 corner-on-wall.
- **(c) Symmetry.** Invariant under $(x, y) \mapsto (S^* - y, x)$ exactly in $K$: 52
  cycles of four and one fixed square (index 179, at the centre).
  The permutation found equals the file's `sigma`.
- **(d) Identity.** With the index-to-index matching and no board symmetry, in all
  three comparisons:

  | Against | Largest centre distance | After dilation by $R/S^*$ | Squares beyond $10^{-15}$ | Contacts shared / only exact / only rational | Wall contacts shared |
  | --- | --- | --- | --- | --- | --- |
  | T-347's certificate `s209_1204.cert` | $0.0794$ | $0.0794$ | 56 | 455 / 121 / 0 | 45 of 56 |
  | The source's regularized view | $2.05 \times 10^{-19}$ | $5.75 \times 10^{-31}$ | 0 | 576 / 0 / 0 | 56 of 56 |
  | The project's regularized view | $5.12 \times 10^{-19}$ | $6.32 \times 10^{-19}$ | 0 | 576 / 0 / 0 | 56 of 56 |

  Against T-347's own certificate 153 squares agree to $6 \times 10^{-31}$ after the
  dilation, 56 are displaced by $8.8 \times 10^{-4}$ to $0.0794$, and 13 of those (the 13
  free squares of the source's solver report) are also turned, by at most
  $\arcsin(3.96 \times 10^{-3}) = 0.227^\circ$.
- **(e) Classes and denominators.** Two values of $u$: $t$ (97 squares) and 0 (112). The
  tilt is $-17.873275533647834197695959726243\ldots^\circ$. The largest denominator of
  a centre coefficient is 16.
- **(e) Determinacy.** No square is without a contact (least degree 2). The 464
  equations of the one-axis touching pairs (408) and wall contacts (56) have rank 419 in
  the 419 unknowns, modulo 10,039, 10,061 and 10,067 at a root of $f$, hence over $K$:
  with the orientations fixed, the centres and the side are the unique solution of the
  contact equalities, without the quarter-turn equations.
- **(f) Controls.** 26 of 26 as expected; 68 of 68 self-tests before the freeze.
  The three other real roots of $f$ give sides $15.5518\ldots$, $15.7626\ldots$ and
  $-1.8370\ldots$ and 124, 16 and 360 overlapping pairs.

## Computed After the Source's Checkers Were Read

- The source's counts follow from this lane's decisions: 21,048 pairs with centre
  distance squared above 3; $1{,}236 = 112 + 2 \cdot 548 + 28$ (corner-on-wall
  identities, same-class touching pairs twice, mixed-class touching pairs once);
  $4{,}860 = 16 \cdot 209 + 4 \cdot 688 - 1{,}236$.
- The file's 3,060 `equations` are this lane's corner incidences, as sets.
- Replayed only: `verify_exact.py` and `verify_sym.py` print the issue's two lines.
- $S^*$ is the rounding of the 63-decimal `S_exact` of the source's solver report, and of
  the 68-decimal side of its point file (difference below $2.4 \times 10^{-69}$).

## Findings

None is blocking, major or minor. Six notes.

- **F1 (note, identity).** The exact form is the regularized view, not T-347's
  certificate: see the table. The issue says so.
- **F2 (note, record).** T-347 shrunk to first contact has side $L'$ with margin $R - L' =
  1.49413224413013178 \times 10^{-19}$ (`devtools.contraction_margin`, binding pair 12
  and 60). $S^* < L'$ by $1.83 \times 10^{-34}$, by exact comparison.
  The certificate's coordinates are rounded at 35 decimals.
  T-378 records the same kind of figure at 227 ($1.43 \times 10^{-34}$).
- **F3 (note, wording).** "No rattler left at an arbitrary rational, no pinned flat
  direction" is true of the coordinates and is not rigidity. Twelve squares (three
  orbits; twelve of the thirteen free squares of the source's solver report) can each
  translate alone by $10^{-30}$ with the packing still valid.
  The source's solver report says the KKT point is not isolated (63 flat motions).
- **F4 (note, custody).** The base exact form the file names under `source.exact_form`
  (`runs/exact-cur/s209_1210/cand.minpoly.json`) is not in the repository at the commit,
  and `EXACT_FORMS.md` there still lists 209 as open.
  The claim does not need either.
- **F5 (note, disclosure).** The issue names no AI assistance. The commit carries a
  trailer naming Claude Fable 5.2, the model of this reviewer.
- **F6 (note, wording).** The issue's $t \approx -0.157251017108632$ is a rounding where
  its other decimals are truncations.

## Not Decided

Rigidity, local or global optimality; that the incidences are those of the source's
regularizer; the design-family remark (109, 132, 157); the Kaggle leaderboard remark; how
$f$ was derived from the KKT point.
