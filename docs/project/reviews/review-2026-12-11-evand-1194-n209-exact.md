# Evan Daniel’s Exact Degree-8 Form of the 209-Square Packing T-347 (#1194): Stage 4 Mathematical Review

**Date:** 2026-12-11 UTC. **Subject:** the claims of issue
[#1194](https://github.com/jlevy/squares/issues/1194), by Evan Daniel, source
[evand/square-packing](https://github.com/evand/square-packing) at commit
`412e53061de276471314532b26aeb777939f2f20`,
`search/packer/candidates/s209_1204_sym.minpoly.json` (100,544 bytes, SHA-256
`18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c`):

- 209 unit squares fit in a square of side $S^*$, the unique root in a stated rational
  interval of
  $p(x) = x^8 - 68x^7 + 1905x^6 - 28450x^5 + 243533x^4 - 1160952x^3 + 2346759x^2 +
  2406990x - 14142262$, with $S^* = 14.94132244125930069652396770201498663914846\ldots$;
- every centre lies in $K = \mathbb{Q}[t]/f$,
  $f = t^8 + 2t^7 + 4t^6 + 14t^5 + 10t^4 + 4t^3 - 10t^2 - 8t - 1$, with one tilted class
  of 97 squares and 112 axis-parallel squares;
- the configuration is invariant under the quarter turn $(x, y) \mapsto (S^* - y, x)$
  exactly in $K$;
- it is the packing registered as T-347, in the form of its regularized view.

**Reviewer:** Claude (Anthropic), an AI reviewer run as the blind Stage 4 mathematical
and computational review lane `r1194`, model tier “fable”, reasoning setting “high”.
The import bead is `think-9u52`. The issue names no AI assistance; the source’s commit
carries a `Co-Authored-By` trailer naming Claude Fable 5.2, which is this reviewer’s
model (finding F5). The lane froze its plan and controls, then its clean-room programs,
before it opened `verify_exact.py`, `verify_sym.py` or any other program of the source;
the digests and the order are in
[`packing/resources/web/evand-1194-review-2026-12-11/`](../../../packing/resources/web/evand-1194-review-2026-12-11/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: mathematically sound, no gap found.
Every claim of the issue that can be stated exactly was decided by a clean-room checker,
and each is true as stated.**

- **The field and the side.** $f$ and $p$ are irreducible (each is irreducible modulo
  3), $p$ is the minimal polynomial of your `S.in_K`, and $S^*$ is the second of the
  four real roots of $p$ and the only one in your interval.
  Your 41 decimals are its truncation.
- **The packing.** All 836 wall conditions and all 21,736 pairs were decided by signs in
  $K$, with no distance filter: 56 wall contacts and 576 touching pairs as identities,
  780 and 21,160 strict, nothing overlapping.
  Your three counts follow from these (1,236 is $112 + 2 \cdot 548 + 28$), and your
  3,060 `equations` are exactly the corner incidences this review found.
- **The symmetry.** The quarter turn is an identity in $K$: 52 orbits of four and the
  centre square, with the permutation your file stores.
- **Which packing it is.** It is your regularized view to $2.1 \times 10^{-19}$ in every
  centre, and the project’s to $5.2 \times 10^{-19}$, with the same 576 contacts.
  Against T-347’s own certificate 153 squares agree and 56 are displaced, by up to
  $0.0794$; your issue says as much.
- **More than you claimed.** The Galois group of $f$ and of $p$ is $S_8$. The contact
  equalities alone determine every centre and the side; the quarter-turn equations are
  not needed for that.
- **Your checkers reproduce.** Both print the lines in the issue.

No finding is blocking, major or minor.
Six are notes: one on which configuration this is (F1), one on the comparison with T-347
shrunk to first contact (F2), one on the phrase “no rattler left” (F3), one on a file
the commit does not hold (F4), one on AI assistance (F5) and one on a rounded decimal
(F6).

## Scope

**Read before the plan was frozen:** issue #1194 (it had no comments); from the source
repository, the commit message, the file names under `search/exact/` and
`search/packer/candidates/s209_1204*`, and from the data file its key names, counts and
a few sample values, with fourteen lines of `README.md` and `EXACT_FORMS.md` seen as
search hits for the format; from this repository, the
[review of issue 1185](review-2026-12-10-de-winter-1185-n161-n188-lower.md) and its
packet README, the
[review of issue 1163](review-2026-12-08-de-winter-1163-n146-n293.md), the frontmatter,
regularization block and T-347 section of
[`n-209.md`](../../../packing/frontier/n-209.md), and the README of the retained packet
of issue 1135.

**Written and frozen before any source program was opened:** `r1194_exact.py`,
`r1194_check.py`, `r1194_identity.py`, `r1194_controls.py` and `r1194_selftest.py`,
tried on synthetic inputs only.
None had run on the subject.

**Run before any source program was opened:** the decision of parts (a), (b), (c) and
(e), the controls, and the identity comparison.

**Read after the decisions:** `verify_exact.py`, `verify_sym.py`, `symview.py`, two
functions of `minpoly.py` (`near_incidences`, `contact_expr`), and as data the solver
report `s209_1204.json` and the first line of `s209_1204.exact.txt`. Two programs were
written after the freeze and are marked so in the packet.

**Not read:** the rest of `minpoly.py`, `exactsolve.py`, the regularizer, and everything
else in the repository.

## Custody and Licences

| Item | Value |
| --- | --- |
| Commit | `412e5306…2f20`, dated 11 December 2026, 03:08 UTC; the issue opened at 03:17 |
| Data file | `s209_1204_sym.minpoly.json`, 100,544 bytes, SHA-256 `18c86ffe…279c`, as the issue states |
| Checkers | `verify_exact.py` `a0f38ca8…bab4` and `verify_sym.py` `c4869f52…7779`, as the issue states; standard library only, no network or file access beyond the input |
| Licence | The repository’s `LICENSE` is MIT, copyright 2026 Evan Daniel |
| T-347’s certificate | `s209_1204.cert` at the commit is byte-identical to the copy this repository retains from issue 1135, and so is `s209_1204_regularized.cert` |

This review retains none of the source’s files.
The packet holds this lane’s programs and receipts only.

## The Claim, Re-Derived

**The data.** An element of $K$ is a list of at most eight rationals, the coefficients
of $1, t, \ldots, t^7$. Square $i$ has a centre $(x_i, y_i) \in K^2$ and a half-angle
tangent $u_i \in \{0, t\}$; it is the closed unit square with edge directions
$e_1 = ((1 - u^2)/(1 + u^2),\ 2u/(1 + u^2))$ and its quarter turn.
The container is $[0, s]^2$ with $s$ = `S.in_K`. Everything is read at the real root
$t^*$ of $f$ in `field.t_interval`.

**Signs.** A reduced element with all coefficients zero is zero in $K$, hence zero at
$t^*$. Any other element is given a sign by a rational enclosure of $t^*$, refined by
bisection of $f$ between exact rational endpoints.
Irreducibility of $f$ guarantees that a nonzero element has a nonzero value, so the
refinement ends; a strict sign, once found, does not depend on it.
On the subject every one of 72,098 signs was settled by an enclosure of width $2^{-64}$.

**Walls.** A unit square with edge direction $(c, s)$ has half-extent
$H = (\lvert c \rvert + \lvert s \rvert)/2$ along both coordinate axes.
It lies in the closed container exactly when $x - H$, $s - x - H$, $y - H$ and
$s - y - H$ are all nonnegative.

**Pairs.** For an edge normal $n$ of either square write
$g_n = \lvert n \cdot d \rvert - h_A(n) - h_B(n)$, with $d$ the difference of centres
and $h$ the half-width along $n$. If some $g_n \ge 0$ the open projections on $n$ are
disjoint, so the interiors are.
If every $g_n < 0$, the two squares shrunk slightly about their centres still overlap on
every edge-normal axis, so by the separating-axis theorem they meet, and they lie in the
interiors of the originals.
So the interiors are disjoint exactly when $\max_n g_n \ge 0$, and the pair is touching
when that maximum is zero as an identity in $K$.

**Minimal polynomial.** With $f$ irreducible $K$ is a field.
The characteristic polynomial of multiplication by $s$ on $K$ is a power of the minimal
polynomial of $s$; it equals $p$, and $1, s, \ldots, s^7$ are independent, so the
minimal polynomial has degree 8 and is $p$.

**Symmetry.** $\rho(x, y) = (s - y, x)$ is the quarter turn about the centre of the
container. It maps square $i$ onto square $j$ exactly when $\rho(c_i) = c_j$ and the two
squares have the same set of edge directions.
Both are equalities of reduced elements of $K$.

**The source’s route**, as its checkers state it: each pair whose centres are within
$\sqrt 3$ gets one side line of one square with all four corners of the other on its
closed outer side, each corner condition proved by a rational interval or as an identity
modulo $f$; the walls are checked corner by corner; $p(s) = 0$ modulo $f$, and $p$
changes sign on an interval where $p'$ does not.
That route is sound.
It proves the root unique without irreducibility, as the issue says.

## What This Review Decided With Its Own Programs

| Check | Program | Result | Status |
| --- | --- | --- | --- |
| $f$ irreducible | `r1194_check.py` | Irreducible modulo 3, by this lane’s distinct-degree factorization | decided |
| Real roots of $f$ | same | Four (Sturm); exactly one in `field.t_interval`, the third: $t^* = -0.15725101710863185638971933\ldots$; the issue’s 15 decimals are its rounding | decided |
| $p$ is the minimal polynomial of $s$ | same | $p(s) = 0$ in $K$; the characteristic polynomial of $s$ equals $p$; power rank 8; $p$ irreducible modulo 3 | decided |
| $S^*$ is the unique root in `S.interval` | same | Sturm count 1 on the interval (width $2 \times 10^{-25}$); the enclosure of $s(t^*)$ lies inside; $S^*$ is the second of four real roots of $p$ | decided |
| Decimal expansion | same | $14.941322441259300696523967702014986639148462050630530555276216\ldots$; the issue’s 41 decimals are the truncation | decided |
| Gap to T-347’s side $R$ | same | $R - S^* = 1.494132244130133608515379493694 \times 10^{-19}$, positive; $R/S^* - 1 = 10^{-20} + 2.813 \times 10^{-32}$ | decided |
| Galois group | same | $S_8$ for $f$ and for $p$: cycle type $(5, 2, 1)$ at 7 gives a 5-cycle, so primitive and containing $A_8$ (Jordan); the 8-cycle at 3 is odd; both discriminants are non-squares. 301 primes below 2,000 show 19 cycle types | decided |
| Every wall | `r1194_exact.py` | 836 conditions: 56 touching as identities, 780 strict, 0 failing; 112 corner-on-wall incidences | decided |
| Every pair | same | 21,736 pairs: 576 touching as identities, 21,160 strict, 0 overlapping; 2,948 corner-on-side incidences; no corner strictly inside another square | decided |
| Quarter turn | same | A permutation with 52 cycles of four and one fixed square (index 179, at the centre), equal to the file’s `sigma` | decided |
| Classes | `r1194_check.py` | $u = t$ for 97 squares and $u = 0$ for 112; tilt $-17.873275533647834197695959726\ldots^\circ$ | decided |
| Denominators | same | The largest denominator of a centre coefficient is 16 | decided |
| Subfields | same | $\cos\theta$, $\sin\theta$, $\tan\theta$, $\sin 2\theta$, $\cos 4\theta$ and $S^*$ each generate $K$ | decided |
| Determinacy | same | 464 contact equalities, rank 419 of 419 unknowns at three primes, hence over $K$; see below | decided |
| Identity with T-347 | `r1194_identity_v2.py` | See the next section | decided |
| The source’s counts | `r1194_post.py` | Rebuilt from this lane’s decisions: 21,048, 1,236 and 4,860 | decided |
| The file’s `equations` | same | Its 2,948 `C` and 112 `W` entries are this lane’s incidences, as sets | decided |
| The source’s checkers | `verify_exact.py`, `verify_sym.py` | Both print the issue’s lines; 5.3 s and 0.04 s | replayed only |
| The solver report’s side | `r1194_post.py` | $S^*$ rounds to the report’s 63 decimals and to the point file’s 68 (difference below $2.4 \times 10^{-69}$) | decided |
| The derivation of $f$ from the KKT point | reading | `symview.py` read; the base form is not in the commit (F4) | read only |
| Design family, Kaggle leaderboard | — | — | not attempted |

**The source’s counts.** `verify_exact.py` counts 16 corner conditions a square against
the walls, and for each of the 688 pairs within $\sqrt 3$ four corner conditions on one
separating side line.
Of those $16 \cdot 209 + 4 \cdot 688 = 6{,}096$ conditions the identities are the 112
corners on walls, two corners for each of the 548 touching pairs of one class, and one
for each of the 28 touching pairs of mixed class: 1,236. The rest, 4,860, are strict.
21,048 pairs have centres further apart than $\sqrt 3$. All three agree.

## Identity With T-347

Three rational packings on `main` were compared with the exact form: T-347’s
certificate, the source’s regularized view of it (both retained from issue 1135), and
the project’s regularized view
[`n-209-regularized.yaml.gz`](../../../packing/atlas/known-best/regularized/n-209-regularized.yaml.gz).
All three have side $R$. In each case the nearest-centre matching is the identity on
indices, under no symmetry of the board.
Distances are upper bounds from rational enclosures; a contact of a rational packing is
a pair whose best axis gap is below $10^{-15}$.

| Against | Largest centre distance | After dilating the exact form by $R/S^*$ | Squares beyond $10^{-15}$ | Largest turn | Contacts shared / only exact / only rational | Wall contacts shared |
| --- | --- | --- | --- | --- | --- | --- |
| T-347’s certificate | $0.0794$ | $0.0794$ | 56 | $0.227^\circ$ | 455 / 121 / 0 | 45 of 56 |
| The source’s regularized view | $2.05 \times 10^{-19}$ | $5.75 \times 10^{-31}$ | 0 | $10^{-35}$ | 576 / 0 / 0 | 56 of 56 |
| The project’s regularized view | $5.12 \times 10^{-19}$ | $6.32 \times 10^{-19}$ | 0 | $10^{-35}$ | 576 / 0 / 0 | 56 of 56 |

- **Against the regularized views** the exact form is the same configuration: every
  square within $5.2 \times 10^{-19}$, the same 576 touching pairs and 56 wall contacts.
  The source’s view is the exact form dilated by $R/S^*$, to within
  $5.8 \times 10^{-31}$.
- **Against T-347’s certificate** 153 squares agree to $6 \times 10^{-31}$ after the
  dilation, and 56 are displaced by between $8.8 \times 10^{-4}$ and $0.0794$. Thirteen
  of the 56 are also turned: they are axis-parallel in the exact form and tilted by up
  to $0.227^\circ$ in the certificate.
  They are the 13 free squares of the source’s solver report.
  Every one of the certificate’s 455 contacts is a contact of the exact form, which has
  121 more.

So the exact form is the registered packing in the sense in which a regularized view is:
the same squares in the same arrangement, with the loose ones moved into contact.
It is not the certificate’s point, and the issue does not say it is.

## The Side Claims

**One tilted class, 97 and 112, denominators at most 16:** true, as tabulated.

**“No rattler left at an arbitrary rational, no pinned flat direction.”** Three things
were decided about this phrase.

- *Every square has a contact.* The least number of contacts of a square, walls
  included, is 2. The file’s `pins` is empty.
- *The contact equalities determine the configuration.* Take the orientations as given.
  Each of the 408 pairs that touch on exactly one axis gives one linear equation in the
  centres, and each of the 56 wall contacts one more.
  Those 464 equations have rank 419 in the 419 unknowns (418 coordinates and the side)
  after reduction modulo 10,039, 10,061 and 10,067 at a root of $f$. A full rank modulo
  a prime is a full rank over $K$, so the centres and the side are the unique solution.
  This is stronger than the issue’s statement: the quarter-turn equations are not
  needed. The 168 pairs that touch corner to corner, on two axes at once, are left out
  because either of their two equalities can be released without overlap; with them, or
  with the 3,060 corner incidences in their place, the rank is also 419.
- *It is not rigidity.* Twelve squares can each be translated alone by $10^{-30}$, in at
  least one of eight directions, with the packing still valid: three orbits of the
  quarter turn, squares 143, 144, 182, 183; 151 to 154; 163, 164, 185, 186. They are
  twelve of the 13 free squares of the solver report.
  Contacts are inequalities, and a square held by equalities on one side is free on the
  other.

Not decided: whether any set of squares can move together, local optimality, and global
optimality. The issue claims none of them.

## Trust Boundaries

| Component | Decided here independently | Rests on |
| --- | --- | --- |
| Field, side, feasibility, symmetry | In full, by exact rational and integer arithmetic | CPython 3.14.7’s integers and `fractions`; the correctness of this lane’s 2,200 lines, tried by 68 self-tests, among them 600 random pairs against exact polygon clipping |
| Galois group | In full, given Jordan’s theorem and the theorem that a transitive group with a cycle of prime length above half the degree is primitive | This lane’s factorization modulo primes |
| Identity | In full, against three files on `main` | The same |
| The source’s checkers | Nothing | The source’s own run, reproduced here |
| How $f$ and the configuration were found | Nothing | Not needed: the file is checked as given |

The clean-room programs and the source share no code.
They share the data file and the theorem.
They are not from different system families: the model that wrote this lane’s programs
is the model the source’s commit names (F5).

## Controls

| Control | Expected | Outcome |
| --- | --- | --- |
| K0a to K0e: synthetic packings in $\mathbb{Q}(\sqrt 2)$ with counts known by hand, their sharp perturbations, reducible polynomials, 600 random rational pairs against exact clipping | accept, refuse, refuse, agree | 68 of 68 self-tests, before the checker freeze |
| K1: one $x$ coordinate changed by $10^{-30}$, for three squares on the left wall and three squares touching a neighbour on the right | refused at that wall or pair; symmetry refused | As expected, six of six |
| K1b: the same change for three squares with room on the right | feasibility reported; symmetry refused | Feasible each time; symmetry refused |
| K2: the same data at the three other real roots of $f$ | refused | Refused: 124, 16 and 360 overlapping pairs; sides $15.5518\ldots$, $15.7626\ldots$ and $-1.8370\ldots$ |
| K3: side $S^* - 10^{-30}$ and $S^*(1 - 10^{-30})$ | refused at the far walls | 28 wall failures each, no overlap |
| K3: side $R$, squares unchanged | feasible; $p(R) \ne 0$ | Feasible with 28 wall contacts; $p(R) \ne 0$ |
| K4: one tilted square’s tangent negated (three squares), then all 97 | refused with named pairs | 3, 4 and 4 overlaps; 132 with all negated |
| K5: $p$’s constant term raised by 1; `S.interval` shifted by its width; $f$’s linear coefficient raised by 1 | $p(s) \ne 0$; no root; refused | As expected; in the changed field $p(s) \ne 0$ and each of its four real roots gives at least 196 overlaps |
| K6: two squares exchanged in the list | still valid and symmetric | As expected |
| K6: one square reflected in the vertical mid-line | symmetry refused | Refused; also 5 overlaps |
| K6: the whole configuration reflected | valid and symmetric, tilt $+\theta$ | As expected: the mirror image |

Deviations from the frozen plan, all recorded in the packet.

- **The determinacy system.** The plan named corner incidences as the equations.
  A corner that sits on another square’s corner lies on two side lines, and the second
  is no contact, so the checker uses one equation for each touching pair and axis and
  reports the corner-incidence system beside it.
  The checker-freeze commit says so.
- **K0e** was added before the checker freeze.
- **`r1194_identity.py` stopped on the project’s witness file.** Its reader took a later
  `side: same`, in the file’s regularization note, for the side.
  The first two comparisons had already printed.
  `r1194_identity_v2.py` differs by one line, reads the first `side` only, and gives the
  same two results and the third.
- **K1b found five squares, not “any”.** The frozen program looks for squares free to
  move right. A wider search over eight directions, written after the freeze, found
  twelve.

## Findings

**F1 (note, identity): the exact form is the regularized view, not the certificate’s
point.** 56 of 209 squares differ from T-347’s certificate by up to $0.0794$ and 13 are
turned by up to $0.227^\circ$; against either regularized view nothing differs above
$5.2 \times 10^{-19}$. The issue states this.
A record that calls it “the exact form of T-347” should say which configuration.

**F2 (note, record): the exact side is $1.83 \times 10^{-34}$ below T-347 shrunk to
first contact.** `devtools.contraction_margin` gives T-347 a margin of
$1.49413224413013178 \times 10^{-19}$, with binding pair 12 and 60, and
$R - S^* = 1.49413224413013361 \times 10^{-19}$. The difference, $1.83 \times 10^{-34}$,
is small beside the certificate’s own accuracy: its coordinates are decimals of 35
places and match the dilated exact form to $6 \times 10^{-31}$ on the 153 squares that
agree. A side above $S^*$ is what a valid packing of this arrangement must have if $S^*$
is a local minimum, which is not proved.
T-378 records the same kind of figure at 227, $1.43 \times 10^{-34}$.

**F3 (note, wording): “no rattler left” describes coordinates, not motion.** See The
Side Claims. Twelve squares still translate freely, and the source’s solver report calls
the KKT point “not isolated” with 63 flat motions.
The exact form is one point of a family of packings of the same side, chosen by the
regularizer and then pinned down by the contacts it made.

**F4 (note, custody): the base exact form is not in the commit.** The file’s
`source.exact_form` names `runs/exact-cur/s209_1210/cand.minpoly.json`, the form of step
1 of the issue’s derivation, with 13 free squares and 17 pinned directions.
It is not in the repository at the commit, so the issue’s control “the unsymmetrized
exact form is rejected by `verify_sym.py`” could not be repeated, and
`search/exact/EXACT_FORMS.md` there still lists 209 as open.
The claim needs neither.

**F5 (note, disclosure): the issue names no AI assistance, and the commit names this
reviewer’s model.** Issue 1135 said its work was done with Claude Code.
The commit of this subject carries `Co-Authored-By: Claude Fable 5.2`. This review’s
independence is of code and method: the programs were written from the mathematics
before the source’s were opened.
It is not independence of system family.

**F6 (note, wording): one rounded decimal.** The issue’s $t \approx -0.157251017108632$
is $t^*$ rounded to 15 places; its $\theta$ and $S^*$ are truncations.

## Questions for the Author

1. What AI assistance should the record state for this issue?
2. Will you commit the base form `runs/exact-cur/s209_1210/cand.minpoly.json` and update
   the 209 row of `EXACT_FORMS.md`?
3. Would you state “no rattler left at an arbitrary rational, no pinned flat direction”
   as a statement about the equations, for example “the contacts of the view determine
   every centre”, given that twelve squares can still move and that the quarter-turn
   rows are not needed for the rank?

## Verdict

**Mathematically sound; no gap found.**

- **Decided independently here (clean-room, exact arithmetic):** irreducibility of $f$
  and $p$; the real roots of both; that $p$ is the minimal polynomial of the stated
  element and $S^*$ its unique root in the stated interval; the decimals; the sign and
  size of the gap to T-347’s side; the Galois group $S_8$; every wall and every pair;
  the quarter turn and its orbits; the classes, the split and the denominators; the full
  rank of the contact equalities; the identity with the two regularized views and the
  differences from T-347’s certificate; the source’s three counts and its list of
  incidences; the controls as tabulated.
- **Reproduced with the source’s code (replayed only):** `verify_exact.py` and
  `verify_sym.py`.
- **Read only:** the builder `symview.py`.
- **Not attempted:** the design-family and leaderboard remarks; rigidity and optimality,
  which the issue does not claim.

## Rungs, Significance, Novelty, and Credit

Written after the findings freeze.
This section recommends and decides nothing; the choices are the owner’s.

**Kind:** T-376, T-377 and T-378 are `exact-side` results, each leaving its rational
house in place.
This claim has that shape, with two differences: the configuration is the
regularized view (F1), and it carries an exact symmetry.

- **Verification (`V`):** the claim has a machine certificate that replays with the
  source’s standard-library checkers, which is the predicate of `V3`.
- **Confirmation (`C`):** the claim is also decided by a clean-room re-implementation
  with a different pair test (separating axes on signs in $K$, where the source tests
  corners against one side line by intervals) and with irreducibility, which the source
  does not check. The reviews behind T-347 and T-376 to T-378 were by a different system
  family from the producer’s. This one is not (F5). Whether that supports `C3` is an
  owner question.

**Significance:** T-376 to T-378 were scored `S3`. Degree 8 is far lower than their
2,128, 2,717 and 480; the exact four-fold symmetry of a 209-square record is new to the
register’s exact forms.

**Novelty:** the side is new as an exact value.
It moves no bound: the verified upper bound at 209 stays T-347’s rational side, which is
$1.494 \times 10^{-19}$ above.

**Credit as the source states it:** Evan Daniel, same finder as T-347; the Kaggle
leaderboard listed the side to about $10^{-11}$ for other teams before, without
packings.

## What I Ran

Linux x86-64, CPython 3.14.7 run with `-I`. The packet README gives the commands.

| Run | Result | CPU (s) |
| --- | --- | ---: |
| `r1194_selftest.py`, five times while it was written | 68 of 68 tests pass | 3 |
| `r1194_check.py` on the subject | `VALID`, symmetric | 2 |
| `r1194_controls.py` | 26 of 26 as expected | 27 |
| `r1194_identity.py`, stopped at the third file, then `r1194_identity_v2.py` twice | As in the identity table | 32 |
| `r1194_post.py`, twice | Counts rebuilt; comparison with the contracted side; twelve movable squares | 22 |
| The source’s two checkers | The issue’s two lines | 6 |
| `devtools.contraction_margin` on T-347’s certificate | Margin $1.494132 \times 10^{-19}$ | 14 |

Total: about 2 CPU-minutes, against a budget of 8 CPU-hours for this lane.

## After the Freeze

Written after the findings freeze.
These are facts for the import lane and the owner; this review changes no record.

**What `main` records at 209.** The reported and the verified upper bound are both
T-347’s rational side $R = 3735330610314825174168345231607/(25 \cdot 10^{28})$,
displayed as $14.9413224412593007$, with `algebraic_degree: 1` and
`minimal_polynomial: null`. Those two fields describe the rational certificate.
[`exact-side-register.json`](../../../packing/frontier/exact-side-register.json) has no
entry at 209. The regularization block names the project’s regularized view as “a
drawing of T-347’s packing at the witness’s own side”.
Two issues are open at this count, this one and #573.

**What a comparison of exact sides sees.** Three exact numbers, in decreasing order:

| Side | Value | Above $S^*$ by |
| --- | --- | --- |
| $R$, T-347’s certificate | $14.941322441259300696673380926428$ exactly | $1.494132244130133609 \times 10^{-19}$ |
| $L'$, T-347 shrunk to first contact | $R - 1.49413224413013178 \times 10^{-19}$ | $1.829758927768 \times 10^{-34}$ |
| $S^*$, the claim | $14.941322441259300696523967702014\ldots$ | — |

The owner’s option D rule, as `devtools.contraction_margin` states it, calls a
re-certification new only if its side is below the predecessor shrunk to first contact.
Read on these numbers alone, $S^* < L'$, by $1.83 \times 10^{-34}$. Whether that test
applies to an exact form of a registered packing, and what it should conclude from a
difference the size of the certificate’s rounding, are owner questions.
T-378’s record states the like figure and keeps its house.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
