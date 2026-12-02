# Review Plan for Issue 1115 (an 18-Square Case Exclusion), Frozen Before the Proof Was Read

Lane r1115, bead `think-8blv`, 2026-12-02. This plan is written from the issue's body
alone (`issue-1115.json`, the REST reply of 05:48:02Z, body only; its one comment is not
read). Nothing of the source repository has been opened: not `proof.md`, not `proof.pdf`,
not the figure, not `verify.py`. Source pin, by the issue:
`zengxiaohan66-ui/square-packing-18-case-exclusion` at
`096d5e4aa92c365dabb3c4efbfbc0aa8972573b6`. For form only, I read this repository's
review of 2026-11-20 of issue 1050 and `result-import.md` stage 4. The triage bead
`think-omud` and the request entry on `main` were read; they hold no verdict.

## The Claim

Let $L > 0$ and let $Q_1, \dots, Q_{18}$ be closed unit squares in $[0, L]^2$ with
pairwise disjoint interiors. The *reduced tilt* of a square is the least angle between
one of its edge directions and a container edge direction, a number in $[0°, 45°]$.

**Claim.** If 16 of the squares have reduced tilt $0$ and each of the other two has
reduced tilt in $[36°, 45°]$, then $L \ge 603/125 = 4.824$.

- The two tilts may differ, and each may be turned either way: a square at angle
  $\theta \bmod 90°$ has reduced tilt $\min(\theta, 90° - \theta)$, so the family is
  $\theta_{17}, \theta_{18} \in [36°, 54°]$.
- Contact is allowed between squares and with the walls.
- It is a statement about one family, not a bound on $s(18)$. It says nothing about
  packings with another number of tilted squares or a tilt below $36°$.
- It is non-trivial only for $L$ in $[\sqrt{18}, 603/125)$: below $\sqrt{18}$ the area
  refuses any 18 squares.

## What a Proof Must Establish

The issue describes a point-method proof. Read from its three sentences, a complete
argument needs each of the following, and the review checks each against `proof.md`.

- **P0 (the range of $L$).** The contradiction hypothesis $L < 603/125$ and whatever
  lower end the proof uses; every constant that depends on $L$ must be valid over the
  whole range, not at an endpoint.
- **P1 (the points).** A set of 16 points, possibly depending on $L$, such that every
  axis-parallel closed unit square inside $[0, L]^2$ has one of them in its *interior*.
  Boundary cases matter: a point on a square's edge belongs to no interior.
- **P2 (the assignment).** The 16 parallel squares and the 16 points are in bijection,
  and no point lies in either closed tilted square. This needs disjoint interiors only.
- **P3 (row and column order).** Two squares assigned to points of one row overlap in
  their $y$-projections, so their $x$-projections are interior-disjoint; the four squares
  of a row are then ordered with unit steps, and likewise in columns. Whatever interval
  each coordinate is then confined to must follow from P1 to P3 and the walls.
- **P4 (always-covered regions).** Each region the proof says a parallel square always
  covers must be covered for every admissible position of that square.
- **P5 (the inscribed shape).** The convex set the proof inscribes in a tilted square
  must lie in the unit square for *every* reduced tilt in $[36°, 45°]$ and both senses of
  turn. (Expected: a diamond $\lvert x \rvert + \lvert y \rvert \le r$ with
  $r \le 1/(2\cos 36°) = (\sqrt5 - 1)/2$; any rational $r$ used must not exceed it.)
- **P6 (the nine gaps are all the places).** Every position of a tilted square inside the
  container must put its inscribed shape in one of the nine gaps. This must rule out, by
  argument and not by picture: a tilted square against a wall or in a corner; one between
  two squares of a row or column away from a four-square crossing; one that spans two
  gaps; and it must use the wall constraint on the *tilted square* itself, not only on
  its inscribed shape, wherever it uses a wall.
- **P7 (the pairs).** For every unordered pair of gaps, the two tilted squares in those
  gaps force overlapping interiors or contradict P3. The count must be 45 with both
  squares in one gap included, or a stated symmetry reduction that is a symmetry of the
  hypotheses (the eight symmetries of the box preserve the family). A pair argument may
  use only what both tilted squares certainly contain (P5) and what the parallel squares
  certainly cover (P4).
- **P8 (the arithmetic).** Every numeric inequality used holds, exactly, over the range
  of $L$ of P0.
- **P9 (the conclusion matches the claim).** Closed inequality $L \ge 603/125$; both tilts
  free in the closed range; no general-position, distinct-tilt or no-contact assumption
  left in the argument.

## What I Will Try to Break

- A hidden assumption that the tilted squares touch nothing, or that the two tilts are
  equal, or are exactly 45°.
- Open versus closed: points on boundaries, a tilted square's vertex on a wall, a
  diamond touching a covered region.
- P6: a placement the nine gaps do not cover.
- P7: a pair dismissed by a symmetry that is not one, or by a picture.
- Constants valid at $L = 603/125$ and not below (or the reverse).
- The inscribed shape taken at 45° and used for 36°.

## Checks

Every program is this lane's own, imports nothing from the source or from this
repository, and runs as `python -I` under the project interpreter (CPython 3.14.7, with
NumPy and SciPy from the project's locked environment).

### C1. Counterexample Search (Frozen Before `verify.py` Is Opened)

`r1115_search.py` looks for a packing in the family with side below $603/125$.

- **Variables.** Centres of 18 squares, two angles confined to $[36°, 54°]$, and the
  side.
- **Feasibility.** For each pair, the separation is the largest gap over the edge
  normals of both squares (the separating-axis theorem for two convex polygons); walls
  by the support function.
- **Method.** Stage A: from a start in a loose box, minimize the sum of squared
  penetrations (pairs and walls) with L-BFGS while the side shrinks stepwise; stage B:
  SLSQP minimizing the side under the separation and wall constraints, restarted until
  the side stops falling. A candidate counts only if its worst violation is at most
  $10^{-9}$.
- **Starts.** (i) random centres and tilts; (ii) the 16 parallel squares on a jittered
  $4 \times 4$ lattice stretched to the box, with the two tilted squares at random
  places and at every unordered pair of the nine lattice interstices, of the wall
  midpoints and of the corners; (iii) starts derived from the record's best packing
  `W-known-best-n018` and from the construction of issue 1050 (`six-tilt18.json`, as
  retained in this repository): for every choice of two of their tilted squares, those
  two turned into $[36°, 54°]$, every other square turned to the axes, the centres
  scaled out, then compacted; (iv) the 5-square motif of side $2 + 1/\sqrt2$ embedded in
  a lattice.
- **What it must report first.** How many tilted squares the record's best packing and
  the issue 1050 construction have, and at what tilts: whether either lies in the family
  decides what the claim excludes.
- **Decision rule.** Any candidate with side below $603/125 - 10^{-9}$ goes to C2. A
  refutation is claimed only for a configuration C2 accepts exactly. Otherwise the
  result is "none found", with the number of starts by kind, the least side found and
  its tilts. "None found" is evidence, not proof.
- **Controls, stated now.**
  - K1: the same program with 4 parallel squares and 1 tilted in $[36°, 54°]$ must reach
    $2 + 1/\sqrt2 = 2.70711$ ($s(5)$), and never go below it.
  - K2: with all 18 tilts free, the start taken from the record's best packing must stay
    feasible at its side and must not fall below $(7+\sqrt7)/2 - 10^{-7}$.
  - K3: with all 18 tilts free and random starts, the least side reached, reported as a
    measure of the search's power at 18 squares (a search that cannot find the record's
    side from random starts is weaker evidence in the family too, and the review says
    so).
  - K4: nested families. With the two tilts confined to $[\theta_0, 90° - \theta_0]$ for
    $\theta_0 \in \{45°, 40°, 36°, 30°, 24°, 15°, 0°\}$, the least side found must be
    non-increasing as $\theta_0$ falls; a violation is a search failure and its
    configuration is fed back as a start. This also measures how sharp 36° is.
  - K5: the family at 17 parallel squares and 1 tilted in the range must not go below 5
    if the point method is right (17 parallel squares need 17 points); a result below 5
    here would be a finding against the method, not only the claim.
- **Budget.** One worker process; at most one hour per run; the whole lane under 40
  CPU-hours.

### C2. Exact Checker

`r1115_exact.py` reads a configuration with rational centres and rational
$t = \tan(\theta/2)$ per tilted square, and decides exactly, in `fractions.Fraction`:
every wall inequality, every pair by the separating-axis test on all eight normals
(clearing the denominators $1 + t^2$), and the tilt range by comparing $t$ with rational
enclosures of $\tan 18°$ and $\tan 27°$ derived in the program from
$\tan^2 18° = 1 - 2/\sqrt5$ and $\tan 27° = \sqrt5 - 1 - \sqrt{5 - 2\sqrt5}$, each
verified by its minimal polynomial and a sign change.
Controls: it accepts a 5-square packing at a rational side above $2 + 1/\sqrt2$ and
refuses it below; it refuses a tilt of 35.9°; it refuses a closed pair.

### C3. Step-by-Step Read and Lemma Falsifiers

`proof.md` is read line by line. For every lemma or displayed inequality with a
quantitative content, `r1115_lemmas.py` gets one test written from the lemma's
*statement* (not its proof): exact evaluation where the statement is a finite rational
inequality, and otherwise a numerical falsifier that samples or optimizes over the
lemma's hypotheses looking for a violation. Each test is listed in the review with what
it covers; a lemma with no test is named as hand-checked only.

### C4. The Source's Checker

Only after C1 to C3 are frozen: read `verify.py`, run it as published (assertions on)
from a copy, under the project interpreter with `-I`, map each assertion to a step of
the proof, and say which steps no assertion covers. Mutations, stated now and each
expected to be refused:

- M1: the threshold raised from $603/125$ to $4.83$ and to $4.9$ (if the script still
  passes, the proof's method reaches further than claimed, which is information, not a
  defect; if it fails, where).
- M2: the tilt bound lowered (the inscribed shape enlarged beyond what 36° allows, or the
  angle constant set to 35°) where the script has such a constant.
- M3: one gap pair removed from the enumeration, if the script counts them.
- M4: one inequality of the final combination reversed.
- M5: run under `python -O`: the receipt must say whether any check survives without
  assertions.

## Verdict Vocabulary

*Proved*, *proved with stated gaps*, *gap found*, *refuted*. A gap is located by step
and comes with what would close it. Whether and how the record registers a
restricted-family exclusion is the owner's question and is not decided here.
