# Lane r1194: Plan and Controls, Written Before the Source's Programs Were Read

Blind stage 4 review of jlevy/squares issue 1194 (Evan Daniel, 11 December 2026,
03:17 UTC): the packing registered as T-347 at 209 squares has an exact form of
algebraic degree 8, with an exactly four-fold symmetric configuration in the field.

Subject: `evand/square-packing` at `412e53061de276471314532b26aeb777939f2f20`,
`search/packer/candidates/s209_1204_sym.minpoly.json`, 100,544 bytes, SHA-256
`18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c` (matches the issue).
The two checkers the issue names, `search/exact/verify_exact.py` and `verify_sym.py`,
have the digests the issue states; neither has been opened.

## What Was Read Before This Plan

- The lane's brief and `lane-env.md`; `AGENTS.md`.
- On `main` at `0f10fd8eac`: the review of issue 1185 and its packet README (shape and
  disclosure practice); the review of issue 1163 (T-376 and T-377); the frontmatter,
  the regularization block and the T-347 section of `packing/frontier/n-209.md`; the
  README of the retained packet `evand-issue1135-2026-12-05` and the first lines of its
  `s209_1204.cert` (the format); the T-376 paragraph of `n-146.md`; the totals of
  `exact-side-register.json`.
- Issue 1194's body (no comments), retained as `issue-1194.json`.
- From the source repository at the pinned commit: the commit message, the file names
  under `search/exact/` and `search/packer/candidates/s209_1204*`, the `LICENSE` digest,
  and from the data file its key names, counts and a few sample values (field, side,
  classes, two squares, three incidences, the head of `sigma`). Thirteen lines of
  `search/exact/README.md` and one of `EXACT_FORMS.md` were seen as `grep` hits for the
  format; no program was opened.

Not read: every `.py` file of the source; `symview.py`, `minpoly.py`, `verify_exact.py`,
`verify_sym.py` in particular.

## The Data, as This Lane Reads It

Coefficient lists are in ascending powers.
`field.f` is $f$; an element of $K = \mathbb{Q}[t]/f$ is a list of at most 8 rationals.
`S.in_K` is the side; `S.poly` is $p$; `S.interval` and `field.t_interval` are rational
intervals.
Square $i$ has centre $(x_i, y_i) \in K^2$ and a half-angle tangent $u_i \in K$; it is
the closed unit square $\{c_i + a e_1 + b e_2 : \lvert a \rvert, \lvert b \rvert \le
1/2\}$ with $e_1 = ((1 - u^2)/(1 + u^2),\ 2u/(1 + u^2))$ and $e_2$ its quarter turn.
The key `m` is 0 for every square; the checker refuses any other value, since its
meaning is not known to this lane.
The container is $[0, S]^2$. The embedding is the real root $t^*$ of $f$ in
`field.t_interval`.

The lists `equations`, `symmetry.sigma`, `symmetry.orbits`, `classes`, `stats` and the
decimal strings are not inputs of any decision.
They are compared with what the checker finds, after it has found it.

## What Will Be Decided, and How

All verdicts are in exact arithmetic: `fractions.Fraction` and Python integers,
arithmetic in $K$ modulo $f$, rational interval arithmetic for signs.
No float enters a verdict. Standard library only.

**Signs in $K$.** An element whose reduced coefficient list is zero is zero.
Otherwise its sign at $t^*$ is taken from a rational enclosure of $t^*$ refined by
bisection of $f$ (sign change at exact rational endpoints, one root in the starting
interval by Sturm’s theorem), with widths $2^{-64}, 2^{-128}, \ldots, 2^{-8192}$; an
element not decided at the last width makes the whole run `UNDECIDED`. Irreducibility
of $f$ makes “nonzero list” the same as “nonzero value”; the strict signs do not depend
on it.

**(a) Field and side.**

1. $f$ irreducible over $\mathbb{Q}$: factor degrees modulo primes (own distinct-degree
   factorization), accepted when one prime gives a single factor of degree 8, or when the
   degree patterns of several primes leave no proper factor degree. If that fails, a
   second method by certified complex root enclosures (no subset of roots has an integer
   product polynomial); if both fail, `not decided`.
2. Real roots of $f$ counted by Sturm’s theorem and isolated; exactly one in
   `field.t_interval`; its leading digits against the issue’s $-0.157251017108632$.
3. $p(s) = 0$ in $K$ for $s$ = `S.in_K`, exactly.
   The characteristic polynomial of multiplication by $s$ on $K$, computed exactly, is
   compared with $p$; $1, s, \ldots, s^7$ independent over $\mathbb{Q}$ (an $8 \times
   8$ rational determinant). With 1 these give: $p$ is the minimal polynomial of $s$,
   irreducible of degree 8, and $\mathbb{Q}(s) = K$. Independently, $p$’s own factor
   degrees modulo primes.
4. Sturm count of $p$ on `S.interval` is 1 and $s(t^*)$ lies in it, so $S^*$ is the
   unique root there. All real roots of $p$ are listed, and the position of $S^*$ among
   them.
5. The decimal expansion: the issue’s 41 decimals are the truncation of $S^*$, by a
   rational enclosure.
6. $R - S^*$ for T-347’s side $R = 3735330610314825174168345231607/(25 \cdot 10^{28})$:
   sign and a rational enclosure; also $R/S^* - 1$ against $10^{-20}$.

**(b) Feasibility, every wall and every pair.**

- Walls: for each square and each of the four walls, the slack $x - H$, $S - x - H$,
  $y - H$, $S - y - H$ with $H = (\lvert \cos\theta \rvert + \lvert \sin\theta
  \rvert)/2$ in $K$: zero (touching, an identity), positive (strict), or negative
  (refusal). Also per corner, to count corner-on-wall incidences.
- Pairs: all $\binom{209}{2} = 21{,}736$. For each of the edge-normal axes $n$ of the
  two squares, $g_n = \lvert n \cdot d \rvert - h_A(n) - h_B(n)$ in $K$, with $d$ the
  centre difference and $h$ the half-width.
  The interiors are disjoint exactly when some $g_n \ge 0$: if every $g_n < 0$ the
  squares shrunk slightly about their centres still overlap on every edge-normal axis,
  so they meet, and they lie in the interiors.
  A pair is `strict` when some $g_n > 0$, `touching` when $\max g_n = 0$ as an identity
  in $K$, `overlap` (refusal) when every $g_n < 0$. No distance filter decides
  anything; a filter may only choose the order of work.
- For touching pairs and walls the checker also lists incidences in the plainest sense
  it can: a corner of one square on a side segment of another, or on a wall, as an
  identity in $K$. These counts, the pair counts and the wall counts are reported and
  then compared with the source’s 1,236 / 4,860 / 21,048 and with the 3,060 listed
  `equations`, whose meaning is established only after the source’s checker is read.
  A difference in bookkeeping is reported as such; a touching pair the source lists
  that this checker finds strict or overlapping, or the reverse, is a finding.

**(c) Symmetry.** For $\rho(x, y) = (S - y, x)$: for every square $i$ exactly one square
$j$ has centre $\rho(c_i)$ as an identity in $K$ and the same set of edge directions
($e_1^j \in \{\pm e_1^i, \pm e_2^i\}$ exactly).
The map $i \mapsto j$ is then a permutation; its cycle type is reported (claimed: 52
cycles of length 4 and one fixed square, whose centre must be $(S/2, S/2)$) and compared
with `symmetry.sigma`.

**(d) Identity with T-347.** Against three rational packings on `main`: T-347’s
certificate `s209_1204.cert`, the source’s regularized view
`s209_1204_regularized.cert` (both retained in `evand-issue1135-2026-12-05`), and the
project’s regularized view `n-209-regularized.yaml.gz`. For each: the best of the eight
symmetries of the board composed with a nearest-centre matching, required to be a
bijection; the largest and the distribution of centre distances and of angle
differences modulo a quarter turn, by rational enclosures; and the contact structure:
the set of touching pairs of the exact form against the set of pairs of the rational
packing whose best axis gap is below $10^{-15}$, as matched. “Same packing” will be
reported as numbers: how many squares within $10^{-15}$, how many moved further and by
how much, how many contacts shared, gained and lost.
It is expected, from the issue’s own statement, that the exact form is close to the
regularized view everywhere and differs from the raw certificate at its rattlers.

**(e) Side claims.**

- One tilted class, 97 and 112: the distinct values of $u$ in $K$ and their counts; the
  angle $2 \arctan t^*$ in degrees by a rational enclosure (alternating series).
- Denominators at most 16: the largest denominator of a centre coefficient in the power
  basis, read from the file.
- “No rattler left at an arbitrary rational, no pinned flat direction.”
  What will be decided: (i) the number of squares with no exact contact at all; (ii)
  the rank of the linear system in the 419 unknowns (centres and side), orientations
  fixed, formed by every exact corner-on-side and corner-on-wall incidence the checker
  finds, with and without the quarter-turn equations.
  The rank is computed modulo a prime at which $f$ has a root; a rank of 419 there is a
  proof of rank 419 over $K$, and a smaller rank there proves nothing over $K$ and is
  reported, at three primes, as an indication.
  Full rank with the quarter-turn equations is the checkable content of “determined by
  the contacts and the symmetry alone”. What will not be decided: rigidity, whether any
  square can move, local or global optimality, and whether the incidences used are the
  source’s.
- Galois group of $f$ (and so of $p$): Frobenius cycle types at primes below 2,000.
  If they contain what Jordan’s theorem needs for $S_8$ or $A_8$, the group is decided
  (with the discriminant’s squareness for the parity).
  Otherwise the observed cycle-type frequencies and the discriminant are reported and
  the group is `not decided`, unless an exact invariant found on the way pins it; no
  external algebra system gives a verdict.

**(f) Controls.** In `controls-plan.json`, frozen with this plan.

## After the Checker Is Frozen

Read `verify_exact.py` and `verify_sym.py`; run each once on a copy of the data file,
in an empty environment with `-I`, and record the output as `replayed only`. Map the
source’s counts to this checker’s.
The source’s builder (`symview.py`, `minpoly.py`) is read for what it states, not run.

## Register Comparison (Facts Only)

What `main` records at 209 (`algebraic_degree`, `minimal_polynomial`, the exact form of
the reported and verified sides), the exact value of $R - S^*$, and what a comparison of
exact sides under the owner’s option D rule would see: the exact side claimed, T-347’s
exact side, and T-347 shrunk to first contact as `devtools.contraction_margin` measures
it. This lane decides nothing about the record.

## Budget

8 CPU-hours for the lane; any single computation stopped at 30 minutes and recorded
undecided. Expected use is well under one CPU-hour.
