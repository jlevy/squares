# Tutorial: Square Packing from First Principles

- Human oversight: [**Joshua Levy**](https://x.com/ojoshe)
- Agents: **Opus 5**, **Fable 5**, **Fable 5.1**, **Opus 5.5**, and **GPT-6 Astra**
- First published October 1, 2026 · Last revised December 25, 2026

How small a square can hold eleven unit squares?
A $4\times4$ grid leaves five spaces empty.
Rotating some of the squares gives a packing with side about $3.87708$, and a matching
lower-bound proof establishes that no smaller square works.
Finding the arrangement and proving that it is best are different problems.

<figure>
<img src="packing/atlas/rendering/trump11-overview.svg" alt="Walter Trump’s exact packing of eleven unit squares.">
<figcaption>

Walter Trump’s 1979 construction: six squares are axis-aligned and five share an oblique
tilt of about 40.18°. Ahmed’s 2026 proof establishes its optimality; the repository
records the complete machine checks at `V3/C3` in [T-060](packing/frontier/RESULTS.md).
The drawing shows the construction; the proof excludes every smaller container.
Segments mark shared edge intervals; dots mark point contacts.
They are computed in the exact number field and clipped to the participating squares.

</figcaption>
</figure>

This basic tutorial develops the geometry and the distinctions needed to read a packing
result. The [advanced tutorial](TUTORIAL-ADVANCED.md) develops linear programming, exact
arithmetic, search, regularization, and computer-assisted proofs.
Result statuses below were checked against the repository’s register on 25 December 2026
(with earlier finite-search examples retaining their cited campaign snapshots); the
[case records](packing/frontier/README.md) hold the maintained bounds.

## 1. The Problem

A **unit square** has side length one.
We place $n$ of them inside a larger square.
Each may translate and rotate independently.
They may touch along edges or at corners, but their **interiors must be disjoint**: no
positive-area overlap is allowed.
Every point of every small square must lie in the container, whose boundary is also
allowed to touch them.

The number $s(n)$ is the **smallest container side** that permits such a packing.
The minimum is attained: there is a best packing, even when we do not know it.
One way to see why is to take progressively smaller feasible containers and use the
bounded positions and angles to extract a convergent subsequence.
Containment and non-overlap survive the limit.
The compactness background is discussed in
[Martin’s work, listed with the mathematical references](TUTORIAL-ADVANCED.md#11-further-reading).

A **pose** specifies one square’s center and angle.
A **configuration** specifies the poses of all $n$ squares and the container side.
A **feasible configuration**, or packing, satisfies containment and non-overlap.
These definitions separate something a search program can propose from something that
has been checked to fit.

If the small squares had side $a$ instead of one, multiplying every coordinate by $a$
would multiply the answer by $a$. Fixing the small side at one removes that irrelevant
choice of scale.

## 2. Bounds and Small Examples

An **upper bound** $U$ means $s(n)\le U$: some packing fits at side $U$. A construction
proves such a bound once its geometry has been verified.
A **lower bound** $L$ means $s(n)\ge L$: every feasible container has side at least $L$.
It must account for arrangements we have never found, with every permitted rotation.
When a verified construction and a lower-bound proof meet at the same value, they prove
**global optimality**.

Two bounds require almost no geometry.

- **Area:** the small squares have total area $n$, so a container of area $s^2$ needs
  $s^2\ge n$. Therefore $s(n)\ge\sqrt n$.
- **Grid:** a square grid with $m=\lceil\sqrt n\rceil$ rows and columns has room for
  $m^2\ge n$ unit squares.
  Removing the unused ones gives $s(n)\le m$.

Thus

$$
\sqrt n\le s(n)\le\lceil\sqrt n\rceil.
$$

For $n=m^2$, the two sides agree: **$s(m^2)=m$**. For eleven squares they give only
$3.3166\ldots\le s(11)\le4$, leaving substantial room for better geometry.

| Number of squares | Optimal side | What the example teaches |
| --- | --- | --- |
| 1 | $1$ | One square fills its container |
| 2 or 3 | $2$ | Area alone need not give the answer; these classical lower bounds require geometry |
| 4 | $2$ | The area and grid bounds meet |
| 5 | $2+\sqrt2/2\approx2.70711$ | A tilted construction improves on the side-3 grid |
| 9 | $3$ | Another exact grid case |
| 10 | $3+\sqrt2/2\approx3.70711$ | A tilted construction improves on the side-4 grid |

The [three-square](packing/frontier/n-003.md), [five-square](packing/frontier/n-005.md),
and [ten-square](packing/frontier/n-010.md) records give the proofs and constructions.
Göbel supplied the five- and ten-square constructions; Stromquist supplied the
lower-bound proof for ten.
The decimal approximations in the table help compare sizes; the expressions with
$\sqrt2$ specify the exact values.

There is another useful comparison rule: **$s(n)\le s(n+1)$**. Removing a square from
any packing of $n+1$ produces a packing of $n$ at the same side.
Consequently a verified upper bound at a larger count may already imply a proposed upper
bound at a smaller one.
The register’s [T-156](packing/frontier/RESULTS.md) is an example: its bound for 290
squares follows from an existing certificate for 291.

## 3. Why Rotation and Contact Matter

Rotation changes how a square uses horizontal and vertical space.
An axis-aligned unit square spans one unit in each direction.
At $45^{\circ}$ it spans $\sqrt2$ in each, so rotating a square makes its bounding box
larger. The improvement comes from how several squares fit around one another, rather
than from a tilted square becoming smaller.

At eleven squares, restricting every orientation to $0^{\circ}$ or $45^{\circ}$ gives a
lower bound of $2+(4/3)\sqrt2\approx3.885618$, by Stromquist’s restricted-orientation
theorem. Trump’s packing fits below that side, at $3.8770835900\ldots$, so those two
orientation classes cannot contain an optimum.
Its five tilted squares use an angle near $40.18^{\circ}$ instead.
The [eleven-square case](packing/frontier/n-011.md) records the restricted theorem and
the unrestricted result separately.

A drawing can make two edges look touching when a tiny gap or overlap separates them.
A **contact** is an exact geometric equality: two square boundaries meet, or a square
meets a container wall.
For Trump’s exact construction, 14 of the 55 pairs touch.
Checking all contacts and all remaining separations is part of proving the construction
valid.

A **jammed backbone** is a contact-constrained subset that cannot move collectively in
the declared setting.
Other squares may still move without changing the side.
A **rattler** has room to move inside a cage formed by the other squares and the
container; a **slider** moves along a permitted family of positions.
Such motion does not disprove optimality, because the container need not become smaller.

For example, three axis-aligned unit squares with centers

$$
(1/2,1/2),\qquad(3/2,1/2),\qquad(t,3/2),\quad 1/2\le t\le3/2
$$

all fit in a side-2 container.
The top square can slide across the two bottom squares.
Every value of $t$ gives an optimal packing because $s(3)=2$. Changing coordinates
therefore need not discover a different optimal family.
The
[advanced tutorial](TUTORIAL-ADVANCED.md#2-refinement-corners-and-connected-families)
explains how relabeling squares, rotating or reflecting the container, and continuous
motion affect the objects a search should count.

**Rigidity**, **uniqueness**, and **optimality** ask different questions.
Rigidity rules out local motion in a declared setting.
Uniqueness says all optimal packings are the same after specified symmetries.
Optimality says none fits in a smaller container.
Each requires its own argument.

## 4. What a Computer Can Establish

A numerical search chooses centers and angles, measures overlaps or separation, and
adjusts the configuration to improve the container side.
It explores only some of the possible arrangements.
A run that finds nothing better supplies a search result, not a lower-bound proof.

<a id="the-cell-decomposition"></a> <a id="3-cells-basins-and-two-traps"></a>
<a id="the-quench-map"></a>

Refinement improves a candidate near where it already lies.
A **local minimum** cannot be improved by a sufficiently small feasible change, while a
**global minimum** is best among all feasible configurations.
Even proving the first does not prove the second.
The advanced tutorial separates
[refinement from exploration](TUTORIAL-ADVANCED.md#2-refinement-corners-and-connected-families)
and explains how
[fixed-angle linear programs](TUTORIAL-ADVANCED.md#1-configuration-space-and-linear-programs)
make part of the search tractable.

### Numerical and Exact Coordinates

Floating-point numbers have finite precision.
A program may treat a tiny negative clearance as zero within a **tolerance**, a stated
allowance for numerical error.
That can help locate a promising packing, but an overlap smaller than the tolerance is
still an overlap. Printing a hundred digits does not establish that those digits
represent a valid construction.

An **exact certificate** instead specifies data and checks that decide the claim without
such an allowance. Rational coordinates use fractions of integers.
Algebraic coordinates can specify a root of a polynomial, distinguish it from the
polynomial’s other roots, and express the remaining coordinates in terms of that root.
Then a checker can decide whether a contact is exactly zero and whether every other
clearance has the correct sign.

<a id="from-a-numeric-solution-to-an-exact-one"></a>
<a id="contact-graphs-stationary-branches-and-rattlers"></a>

The advanced tutorial explains how
[typed contacts and stationary branches](TUTORIAL-ADVANCED.md#contact-graphs-stationary-branches-and-rattlers)
support
[exact reconstruction from numerical candidates](TUTORIAL-ADVANCED.md#from-a-numeric-solution-to-an-exact-one).

**Rigorous interval arithmetic** offers another route: it encloses the true answer,
including rounding error.
If an entire clearance interval is positive, separation is proved.
An interval that straddles zero leaves that test unresolved; it does not prove a
contact. Certified equations can establish exact contacts, but ordinary approximate
residuals cannot.

There are accordingly two different uses of “exact”:

- An **exact construction** proves feasibility at its stated side, hence an upper bound.
- An **exact value of $s(n)$** also requires a lower-bound argument excluding every
  smaller side.

A rational construction may sit slightly above a suspected algebraic optimum.
Its certificate can be completely exact while its bound remains weaker than the optimum.

### What the Status Labels Mean

The project records the statement being checked separately from the strength of its
evidence. For an individual evidence entry:

| Label | What has been established |
| --- | --- |
| `reported` | A named source states the claim |
| `numerically-checked` | A finite computation checked specified predicates at recorded precision and tolerance |
| `verified` | An exact check, rigorous certificate, or proof establishes the stated claim and its premises |

Whole results use two further scales.
**Verification (`V`)** describes the verification supported by the source packet;
**confirmation (`C`)** describes what a party beyond the producing run has established.
A source’s proof and this project’s replay are separate facts.
At `V3/C3`, the result has checkable support and the confirmation meets the
corresponding rung. Higher rungs require specified reviews and human oversight; formal
source code alone does not earn them.

**Significance (`S`)** rates importance, and **novelty (`N`)** records the supported
origin or novelty assessment.
An `S5` result can still be `V0/C1`: important enough to follow, but only reported and
read here. Neither significance nor a large number of printed digits proves the
mathematics. [Epistemics](epistemics.md) defines the complete scales and the evidence
each requires.

Even two passing checkers may share a parser, arithmetic library, or interpretation of
the claim. The record therefore states whether confirmation reproduced the producer’s
code, reimplemented it with shared components, or used an independent implementation,
and whether the check covered the whole claim or a sample.

## 5. Reading the Current Results

Eleven squares illustrate how the evidence fits together.
Trump’s exact construction proves an upper bound.
Ahmed’s proof supplies the matching lower bound, after a complete finite cover of
possible arrangements, exact exclusions, and a local argument around the surviving
configuration. The repository records the equality $s(11)=3.877083590022814\ldots$ as
**T-060, `V3/C3`**. Its checks share some arithmetic and construction components with
the source; this is documented confirmation, with its degree of independence stated.

Uniqueness is recorded separately as **T-112, `V3/C2`**: every optimum is Trump’s
packing up to container symmetry and relabeling.
Its additional equality-case argument has a different confirmation status from the
bound. A Lean formalization of the value has also been reported, but the complete build
and expert-review requirements for raising its formal-verification rung have not been
met in the retained record.
These distinctions are in the [results register](packing/frontier/RESULTS.md).

At seventeen squares, the register shows how a reported claim transitions to a verified
one. On 12 October 2026, Marc Leonard Overbeck’s candidate optimality proof (**T-153**)
and Oscar Fitzharding’s separate Lean formalization (**T-154**) both reported Bidwell’s
side, approximately $4.6755300936$; because full replays of those packets remained
outstanding, the verified lane kept $n = 17$ open at
$4.66044275 < s(17) \le 4.675530093604551$ until an independent route closed it.
On 15 December 2026, DrTorkal’s proof (**T-417**, `V3/C3`) independently closed $s(17)$
at Bidwell’s exact degree-18 algebraic side—together with **T-418** through **T-420**
classifying all optimal $n = 17$ packings as a closed six-ball $D^6$ and proving that
the splitting field of the minimal polynomial of $s(17)$ has Galois group $S_{18}$ (not
solvable by radicals).
By contrast, at twelve squares (**T-245**, **T-385**), $s(12) = 4$ remains reported
rather than verified in the [case record](packing/frontier/n-012.md): a reported claim
never silently becomes a confirmed equality without passing replay.

Many recent improvements concern larger constructions rather than optimality.
For example, Daniil Ostashev’s **T-158** supplies exact rational certificates for 175,
232, and 264 squares.
Each proves its stated upper bound.
None supplies a matching lower bound.
The [source packet](packing/resources/web/dostashev-records-2026-10-12/README.md)
credits the constructions and the earlier pieces they build on.

Two quantities help avoid misreading progress:

- The **bound gap** is the distance between the verified upper and lower bounds.
  It is zero at eleven and seventeen and remains positive at open cases such as twelve.
- A **search gap** compares one run’s best side with a named standing best.
  A run can remain far from the optimum even after somebody else has proved its value.

A new report, an accepted intake review, and an adopted bound are also different steps.
The
[14 October intake ledger](packing/campaign/issue-intake/upper-bounds-20261014/README.md)
compares reported sides; it does not verify their certificates.
Only the case records establish which bounds the project has adopted.

## 6. Reading a Packing Picture

The atlas shows geometry alongside evidence and attribution.
A displayed square may come from a numerical source witness or from an exact
certificate. The accompanying record tells you which, what side was checked, and who
supplied the arrangement.
Pixels alone establish none of those facts.

A **regularized view** makes an existing arrangement easier to read: it may straighten
near-axis squares, close contacts, or align sub-blocks.
The source witness is retained.
Under the [regularization policy](docs/project/policies/regularization-policy.md), the
drawing keeps the source record’s evidence tier and credit; an exact redraw does not
silently upgrade either.
If the process produces a certificate below the case’s verified upper bound, that
certificate takes a separate result-registration path.
[The advanced tutorial](TUTORIAL-ADVANCED.md#4-certificates-regularization-and-evidence)
explains the checks and side comparisons.

A useful way to inspect any claimed improvement is to identify the exact statement:
which $n$, which side, and whether it concerns a construction, a lower bound, rigidity,
or global optimality.
Then follow its evidence link.
A claim about one packing is often much easier to establish than a claim about every
possible packing.

## 7. What Happens as `n` Grows

Everything above looks at one finite count $n$ at a time—the **finite frontier**. A
complementary **asymptotic and general-theorem frontier** asks how optimal packings
behave as $n$ and the container side $x$ grow without bound.
(In asymptotic notation below, $O(\cdot)$ gives an upper order of growth up to a
constant factor, $\Omega(\cdot)$ gives a lower order, and $\Theta(\cdot)$ means the
quantity is bounded both above and below by positive constant multiples of the reference
function—not merely matching in exponent, since $k^a$ and $k^a \log k$ share an exponent
without having the same order.)

Let $N(x)$ be the largest number of unit squares that fit in a square of side $x$. As
$x$ moves across one integer cycle $[k, k + 1]$, three distinct questions appear, each
with its own scaling law:

- **Wasted space $W(x) := x^2 - N(x)$ (away from integers):** An axis-parallel grid in a
  square of side $k + \tfrac{1}{2}$ leaves area $O(k)$ uncovered.
  Tilting squares does far better: the standing order at half-integer samples (and at
  every fixed $k + r$ with $0 < r < 1$) is $W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$,
  combining unrefereed, unformalized `V3/C1` upper bounds of Bui (2025) and McClenagan
  (2024 thesis / February 2026 arXiv preprint, neither stating an explicit constant)
  with Karakuş’s review-audited Lean lower bound (November 2026, ineffective constant).
- **Deficiency $c^{\ast}(k) := \max\lbrace c \ge 0 : s(k^2 - c) = k\rbrace$ (just below
  integers):** Uniform lower bounds on $W(x)$ vanish as $x \to k^-$, where the grid is
  optimal until more than $c^{\ast}(k)$ squares are removed.
  The standing order is $c^{\ast}(k) = \Theta(k^{3/8})$, pairing Karakuş’s
  review-audited Lean lower bound (ineffective constant) with Hiroaki Hosono’s
  unformalized uniform upper bound $c^{\ast}(K) \le \lceil 25 K^{3/8}\rceil - 2$ for
  every $K \ge 2$ (`#1249`, review-audited with clean-room checks, unregistered).
- **Side excess just above integers $\delta_k := s(k^2 + 1) - k$ (and mid-row
  behavior):** Adding one square past a $k \times k$ grid forces a small jump
  $\Omega(k^{-1/2}) \le \delta_k \le O(k^{-2/5})$—combining Evan Daniel’s `#1245` lower
  bound (audited math, Lean replay pending) with the unrefereed, unformalized `V3/C1`
  $O(k^{3/5})$ upper-bound corollary (and a December 2026 Lean claim of
  $\Theta(k^{-2/5})$ awaiting review)—while across the middle of a row
  $s(k^2 + \lceil c k\rceil) - k \to c/2$.

None of the 2025–2026 asymptotic theorems yet carries this project’s `V4/C4` record
(mechanized evidence, two retained adversarial reviews, and a retained human oversight
record); separately, all 2025–2026 asymptotic bounds are unrefereed preprints or
repositories.

Two distinctions prevent misreading asymptotic results:

1. **Effective versus ineffective constants.** A proof by compactness can establish the
   exact exponent—such as $W(k + \tfrac{1}{2}) \ge c\thinspace k^{3/5}$ or
   $c^{\ast}(k) \ge c\thinspace k^{3/8}$—without producing any numerical value for $c$
   or the starting threshold $k_0$. Bounds with explicit constants therefore stay useful
   even after the exponent is matched:

   - Wang, Dong, and Li’s $W(x) \le (16\sqrt{2} + 38)\thinspace x^{5/8}$, from a 2016
     arXiv preprint, has the strongest explicit constant reviewed here, though it prints
     no starting threshold.
     A Lean commit by Karakuş claims $1800\thinspace L^{3/5}$ for $L \ge 2000^5$ and
     awaits review.
   - Ryu’s $c^{\ast}(k) \ge \lfloor 0.06285\thinspace k^{1/3}\rfloor$ starts at
     $k = 10^{24}$. His preprint gives this coefficient only as a limit; the starting
     point comes from this project’s review.
   - Hosono’s $c^{\ast}(K) \le \lceil 25 K^{3/8}\rceil - 2$ covers every $K \ge 2$. It
     has been audited here but is not yet a registered result.

2. **Small-`n` patterns are transient.** Clean geometric families such as Göbel’s
   $45^{\circ}$ strips and Friedman’s off-centre constructions hold many early records,
   yet their angles do not change as $k$ grows, and these two kinds are proved to waste
   linear area $\Omega(k)$, so they eventually lose to $O(k^{3/5})$ constructions.
   Two orientations are enough to do better if the tilt may shrink: writing $W_m(x)$ for
   the minimum waste with at most $m$ orientations modulo $\pi/2$, a band tilted by an
   angle of order $k^{-1/3}$ gives $W_2(k + r) = O(k^{2/3})$ for each fixed $0 < r < 1$.
   Lean work by Karakuş, not yet reviewed, claims $W_2(L) \le 36\thinspace L^{2/3}$ for
   $L \ge 4{,}000{,}000^3$ and $W_3(L) \le 1800\thinspace L^{3/5}$ for $L \ge 2000^5$.

See [Asymptotic Frontier on squaremath.org](https://squaremath.org/asymptotics.html) for
the complete tables, crossover plots, general theorems, open problems, and documented
historical errata.

## 8. Further Reading

<a id="7-further-reading"></a> <a id="contents"></a>
<a id="the-state-of-n--11-in-one-table"></a>
<a id="how-a-weighted-atomic-lower-bound-proof-works"></a>
<a id="how-the-finite-covering-lp-searches-for-atoms"></a>
<a id="why-condition-on-corner-squares"></a> <a id="2-the-configuration-space"></a>
<a id="thirty-four-dimensions-become-one"></a>

<a id="trap-1a-fixed-angle-cell-solve-is-not-a-basin"></a>
<a id="trap-2a-point-basin-need-not-be-a-terminal-component"></a>
<a id="the-generalized-lesson-learned-twice"></a> <a id="4-the-corner"></a>
<a id="5-algebra-versus-numerics"></a> <a id="why-exactness-is-not-optional"></a>
<a id="the-number-field"></a> <a id="how-many-roots-does-a-packing-need"></a>
<a id="assurance-method-and-precision"></a>

<a id="6-what-is-built-and-what-is-not"></a>
<a id="7-how-the-search-is-approached-and-why"></a> <a id="the-catalogue"></a>
<a id="the-strategy-why-pointing-should-beat-scaling"></a>
<a id="steering-keep-the-loss-change-what-you-keep"></a>
<a id="relaxation-ladders-turn-rare-event-search-into-path-following"></a>
<a id="calibration-must-match-mechanism-not-just-difficulty"></a>
<a id="near-misses-are-the-data"></a> <a id="8-what-is-known-and-what-is-not"></a>
<a id="established"></a> <a id="open"></a>
<a id="9-how-an-optimality-proof-is-built"></a> <a id="three-parts"></a>
<a id="the-cap-above-the-optimum"></a>
<a id="the-centre-box-and-capacity-one-covers"></a> <a id="symmetry-and-orbits"></a>
<a id="sub-pattern-exclusion-by-containment"></a>
<a id="selection-versus-certification"></a>
<a id="what-makes-a-certificate-admissible"></a>
<a id="a-local-minimum-modulo-sliders"></a> <a id="capture"></a>
<a id="why-exact-arithmetic-dominates-the-cost"></a> <a id="10-a-vocabulary-card"></a>
<a id="11-a-notation-card"></a> <a id="12-further-reading"></a>
<a id="what-does-the-arithmetic-here"></a> <a id="13-where-to-go-next"></a>

| To explore | Read |
| --- | --- |
| Linear programs, exact arithmetic, search and proofs | [Advanced Tutorial: Square Packing, Search, and Proof](TUTORIAL-ADVANCED.md) |
| Current bounds, sources and witnesses for each size | [The frontier](packing/frontier/README.md) |
| Large-`n` asymptotics, general theorems, open problems and errata | [Asymptotic Frontier on squaremath.org](https://squaremath.org/asymptotics.html) |
| How historical record packings were found | [How Record Square Packings Are Found](https://squaremath.org/papers/square-packing-methods-survey.html) |
| The complete eleven-square argument | [Eleven-Square Optimality](https://squaremath.org/papers/n11-optimality-review.html) |
| Evidence grades, confirmation and credit | [Epistemics](epistemics.md) |
| The program, tools and retained research | [Results register](packing/frontier/RESULTS.md) and [development guide](development.md) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
