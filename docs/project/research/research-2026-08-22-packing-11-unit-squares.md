# Research: Packing 11 Unit Squares in a Square

**Date:** 2026-08-22 (last updated 2026-09-07)

**Author:** Claude (agent), for mailto:samanthadrakova@gmail.com

**Status:** The literature report is preserved as of 2026-08-25, with dated source
corrections. The project summary records results through the 2026-09-06 refresh; the
2026-09-07 n26 review corrects the table’s source-reported lower bounds for n26–27. The
same day’s [MacIver review](../reviews/review-2026-09-07-maciver-square-packing.md) adds
his missing computational artifacts to the source-availability table; his three
manuscripts are now archived, and no operative bound changes from that addition.
A source correction of 2026-10-02 withdraws this report’s claim that McClenagan 2026
misattributes Montgomery’s exponent: the misreading was this archive’s own transcription
([D-515](../../../defects.md)).

**Current status, 2026-09-30:** `s(11)` is now verified exactly at Walter Trump’s
algebraic side by [T-060](../../../packing/frontier/RESULTS.md) and the exact witness
[T-011](../../../packing/frontier/RESULTS.md).
The [case record](../../../packing/frontier/n-011.md) and
[proof review](../reviews/review-2026-09-29-n11-optimality.md) supersede the dated bound
status below; the literature analysis remains preserved.

## How to read the citations

Claims in this document carry an inline key in bold brackets, e.g.
**[Stromquist 2003]**. Every key resolves in two places:

1. The [References](#references) section below, with full bibliographic detail and a
   URL.
2. **A local copy** in [`resources/`](../../../packing/resources/README.md) — the
   original PDF, a cleaned Markdown transcription, and the unedited extraction it was
   cleaned from.

So every cited source can be read and grepped locally without re-fetching:

```bash
grep -rn "unavoidable" packing/resources/papers/*.md
```

Where a claim rests on a source that could **not** be retrieved, it is marked
**[secondary]** and the obstacle is recorded in the resources README. Those claims are
the weakest in this document and are flagged again in [Open Questions](#open-questions).

## Current Summary Through 2026-09-06

**By 2026-09-22.** T-033 carried this project’s bound to `3.8269975…`, and Kleddamag’s
`s(11) > 31/8 = 3.875`, developed from T-026’s certificate, was then the verified lower
bound, about `0.0021` below Trump’s packing; see
[`n-011`](../../../packing/frontier/n-011.md).
The summary below is kept as of its date.

T-022 sharpens the project’s lower bound to

```text
s(11) >= 38100*sqrt(8100042893309449)/899996306539
      = 3.810025723614703407193395411021535...
```

The resulting certified interval extends to Trump’s verified 1979 construction at
`3.87708359002281417730789706010096...`; its width is approximately
`0.06705786640811077`. T-022 is a uniform fixed-core dilation corollary of the frozen
T-018 certificate. It replays T-018’s five conditions, then proves the sharper
strict-containment inequality separately.
Rational density and upward embedding prove the displayed `>=` statement.
The argument does not establish the separate strict inequality beyond the displayed
algebraic number; this does not qualify the proved lower bound.
See [T-022](../../../packing/frontier/RESULTS.md) and its exact proof packet.

The lower-bound improvement remains `apparently-novel` in the repository’s scoped sense.
The
[frozen 2026-09-05 literature refresh](../../../packing/resources/web/literature-refresh-2026-09-05/README.md)
and the
[case-specific search receipt](../../../packing/resources/web/s11-lower-bound-literature-audit-2026/README.md)
located no earlier public lower bound above Stromquist’s `2 + 4/sqrt(5)`. A bounded
[endpoint-specific audit](../../../packing/resources/web/s11-exact-endpoint-literature-audit-2026-09-06/README.md)
then found no public occurrence of T-022’s exact endpoint or formula on the searched
surfaces. These are statements about the searched public record, not claims of absolute
priority; the receipts list the search boundaries and inaccessible sources.

## Literature Refresh Addendum (2026-09-05)

The bounded
[frozen refresh](../../../packing/resources/web/literature-refresh-2026-09-05/README.md)
found no earlier public `n = 11` lower bound above Stromquist’s value.
It also added two sources that do not change the project’s lower-bound frontier:

- Brandwijk’s externally published exact capsule states `s(17) > 89/20 = 4.45`, below
  T-019’s `459/100 = 4.59`, so it does not move `n = 17` through `19`. The refresh
  matched the retained hashes, built the vendored checker, ran its 55 tests, and ran the
  fast checksum check.
  It did not complete the 60,393,653-node replay locally; the full-replay result remains
  source-reported.
- De Winter’s mutable report proposes upper-bound constructions for `n = 68`, `126`, and
  `206`. The coordinates were unavailable and the geometry was not replayed.
  Those proposed constructions are irrelevant to lower-bound novelty at `n = 17` through
  `21`.

These findings do not change T-018 or T-019’s `apparently-novel` status.
That label describes the bounded public search and its retained receipts, not absolute
priority.

## Historical Overview (2026-08-25)

The original report recorded what could be established by 2026-08-25 about packing 11
unit squares into the smallest possible enclosing square.
It is written to support *full technical understanding* of the problem and its
literature, not to introduce the topic pedagogically.
Claims are separated by assurance: reported, numerically checked, or formally verified.
Method, precision, tolerance, and verification origin remain separate.

The motivating observation is that `n = 11` is the smallest case of a natural,
easily-stated geometry problem that remains **unsolved** after nearly fifty years.
The best known packing dates from 1979 and has never been improved; the lower-bound
value was published in 2003. This audit found a gap in its printed proof, preregistered
a one-coordinate repair, and then certified that repair exactly in exp-017. A gap of
roughly 0.088 in the side length separated them at that date.
Understanding precisely *where* that gap comes from — and why the available proof
technique cannot close it — is the substance of this document.

The document also catalogues, at length, the two inventories that define the field’s
reach: the **search strategies** that have produced every known packing, and the **proof
strategies** that have produced every known bound.
The asymmetry between them is the clearest available explanation of why the problem is
stuck.
A dedicated section assesses whether the Kirchhoff/Tutte electrical-network method
famous from the squared-square literature can be brought to bear here; the conclusion is
that it provably cannot, though the instinct behind it does survive in another form.

A secondary purpose is corrective.
Widely circulated summaries of this problem, including the briefing that prompted this
research, state that Stromquist’s 2003 paper *proved* Walter Trump’s 11-square packing
optimal. That is false, and the error is consequential enough to be worth stating
precisely. See [Corrections to Common Summaries](#corrections-to-common-summaries).

## Historical Addendum: Project Results as of 2026-08-30

**Added 2026-08-30.** This section preserves the project state on that date.
The results below postdated the original report and were the project’s own; at that date
none moved `s(11)`, which remained open with the original report’s gap.
The [current summary](#current-summary-through-2026-09-06) records the later lower-bound
improvement.

**The exact route now closes end to end, and the difference is exactly zero.**
`discharge` stops at the side, which is a claim about a *number*. The round trip carries
it back to a claim about a *packing*: eleven squares, fourteen touching pairs, valid
under `exact_sign`, and the reconstructed side equal to the field generator **exactly**
rather than to a tolerance.
`n = 11` is where this is available, and the reason is specific rather than lucky.
A pose unknown `t_i` is an angle with no representation in `ℚ(s)` at all, but Trump’s
construction is already over `ℚ(u)` with `u = tan(a/2)`, so recovering `u` from `s` is a
derivation and not a search: `ℚ(s) = ℚ(u)`, both degree eight, so writing each `s^i` in
the power basis of `ℚ(u)` gives a square rational system with one solution, and a
singular one is refused rather than fitted.

**The contact system determines the pose, and the earlier claim that it did not was a
bug.** With contacts extracted and assembled from the packing, the contact Jacobian
reaches **full rank, 34 of 34**, with the residual unmoved at `8.9e-16`. An earlier
shortfall of four was not a property of the packing: an `edge-edge` contact had been
written as one equation where collinearity in the plane is two, leaving one square free
to pivot about the shared point.
That is [`D-361`](../../../defects.md), class `soundness`, direction `conservative` — it
made the pipeline look further from a solvable system than it was.
The same extractor reproduces this structure exactly under exact arithmetic.

**A cell can be certified without a float solver anywhere in the chain.** The exact LP
constructs its own first feasible vertex from the exact data and agrees with the known
answer here, with a typed refusal on an infeasible program.
This matters at `n = 29`, where no float solver produces a feasible vertex to begin
from; `n = 11` is the case where the answer is known and the method could therefore be
checked.

**What had not changed by 2026-08-30.** `s(11)` was still unsolved.
The upper bound was Trump’s 1979 packing, the lower bound was still `2 + 4/√5`, and
roughly `0.088` still separated them.
The [synopsis](../../../SYNOPSIS.md#what-is-built) carries the current state of every
capability named here; this section records only which of this report’s open items the
project has since answered for itself.

## Historical Report Body (2026-08-25)

The report body below preserves the literature and project state audited on 2026-08-25,
except for explicitly dated source corrections.
In particular, its `[3.788854, 3.877084]` intervals and `0.088230` gaps are historical,
not the current project frontier.
See the [current summary](#current-summary-through-2026-09-06) for the post-report
interval.

## Questions to Answer

1. What exactly is the state of knowledge for `s(11)` — what is proved, and what is only
   conjectured?
2. What is Trump’s packing, and what is its exact algebraic characterization?
3. What did Stromquist actually prove in 2003, and what was Gardner’s conjecture?
4. What proof technique establishes lower bounds, and why has it stalled at `n = 11`?
5. Which cases *are* solved, by whom, and by what methods?
6. What computational work has attacked this, and what did it find?
7. How does the asymptotic theory of square packing relate to small cases like `n = 11`?
8. What would a resolution of `n = 11` plausibly require?
9. What is the full inventory of *search* strategies used to find packings, and which
   have actually produced records?
10. What is the full inventory of *proof* strategies used for bounds over the last
    century, and which remain untried here?
11. Does the Kirchhoff/Tutte electrical-network method for squared squares transfer to
    this problem?

## Scope

**Included:** packing `n` *unit* (equal, congruent) squares into a smallest enclosing
square, with unrestricted rotation; the exact case `n = 11`; the proof machinery for
lower bounds; the historical record; computational searches; the asymptotic wasted-space
literature insofar as it bears on the problem’s structure.

**Included by contrast:** the squared-square dissection tradition (Dehn, Moroń, Sprague,
the Trinity Four, Duijvestijn), covered specifically to establish whether its machinery
transfers. See
[The squared-square tradition](#the-squared-square-tradition-kirchhoff-tutte-and-why-the-method-does-not-transfer).

**Excluded:** packing *unequal* or consecutively-sized squares as a research goal in its
own right (a distinct problem — see
[Adjacent Problems](#adjacent-problems-deliberately-out-of-scope)); packing squares into
circles, triangles, or rectangles except where cited for contrast; circle packing;
online/streaming packing algorithms; bin-packing complexity theory.

## Findings

### Notation and trivial bounds

Following the standard convention established in Friedman’s survey and used throughout
the literature:

> `s(n)` is the side of the smallest square into which `n` unit squares can be packed.

Packings permit arbitrary rotation and translation, and require only non-overlapping
interiors. Two elementary bounds hold for all `n`:

- **Area (lower):** `s(n) ≥ √n`, since `n` unit squares have total area `n`.
- **Grid (upper):** `s(n) ≤ ⌈√n⌉`, by the axis-aligned grid packing.

For `n = 11` these give `3.31662… ≤ s(11) ≤ 4`. Both are far from tight.
The entire difficulty of the problem lies between them.

### The State of Knowledge for n = 11 on 2026-08-25

| Quantity | Value | Status | Source |
| --- | --- | --- | --- |
| Area lower bound | `√11 ≈ 3.316625` | Trivial | — |
| **Best certified lower bound** | `2 + 2√(4/5) = 2 + 4/√5 ≈ 3.788854` | **Exact here; published proof has gap D-152** | [exp-017](../../../packing/campaign/series/series-000-smoke-and-calibration/experiments/exp-017-h-041-stromquist-repaired-figure14.md); value stated in **[Stromquist 2003]**, Thm 2 |
| **Best known packing (upper bound)** | `≈ 3.877084` | **Construction only** | Trump 1979, via **[Friedman DS7]**, **[Kingbird]** |
| Lower bound for 0°/45°-only packings | `2 + (4/3)√2 ≈ 3.885618` | **Proved** | **[Stromquist 2003]**, Thm 3 |
| Grid upper bound | `4` | Trivial | — |

The certified interval is `[3.788854…, 3.877084…]`, of width `≈ 0.088230`. Exp-017
independently establishes its lower endpoint with a source-distinct repair; Stromquist’s
proof remains false as printed, so the repaired coordinate and certificate are not
attributed to him.

Two facts about this table are worth stating explicitly because they are frequently
garbled:

1. **`s(11)` is not known.** It is the smallest `n` for which `s(n)` is undetermined.
2. **The 0°/45° bound (3.8856) exceeds the best known packing (3.8771).** This is not a
   contradiction — it is the entire point of Theorem 3, and the mechanism by which
   Gardner’s conjecture was settled.
   See below.

### Trump’s packing (1979): structure and exact characterization

The best known packing of 11 unit squares was found by **Walter Trump** in 1979, a
German physics teacher and recreational mathematician.
It improved an earlier packing of Göbel’s. Friedman’s survey notes that “many people
have independently discovered this packing,” so priority is shared in practice even
though 1979/Trump is the standard attribution.

**Geometry.** The configuration places most squares axis-aligned, with a group of middle
squares tilted at approximately **40.182°** — an angle that is neither 0° nor 45°, and
which has no simple closed form.
**[Friedman DS7]** describes it as: “The middle squares are tilted about 40.182°, and
there is a small gap between these squares.”
The reported high-precision value of the tilt is

```
40.18193729032971646523034236806062154252265849634355838751445324…°
```

Trump reportedly computed this in 1979 on a Hewlett-Packard HP-67 programmable RPN
pocket calculator and sent the result to Martin Gardner.

**Exact side length.** The container side length is the algebraic number

```
s = 3.877083590022814…
```

which is a root of the degree-8 polynomial

```
s⁸ − 20s⁷ + 178s⁶ − 842s⁵ + 1923s⁴ − 496s³ − 6754s² + 12420s − 6865 = 0
```

*Independently checked during this research* (see [Methodology](#methodology)). The
irreducibility and real-root count are exact; the decimal substitution is numerical:

- The polynomial is **irreducible over ℚ**. The conjectured `s(11)` is therefore an
  algebraic number of degree exactly 8.
- It has exactly **two real roots**: `≈ −1.853032478972508` and `≈ 3.877083590022814`.
  The second is the packing value.
- Substituting the published 15-digit value gives `P(s) ≈ −6.4 × 10⁻¹³`, consistent with
  it being the root to available precision.

**Rigidity.** Both **[Friedman DS7]** and **[Kingbird]** mark this packing as **rigid**:
the squares admit no continuous deformation, and the configuration is pinned by vertices
of unit squares lying on edges of other unit squares or of the container.
Rigidity is what makes the exact algebraic value computable at all — the contact
conditions form a determined polynomial system — and it is evidence of local optimality.
It is *not* evidence of global optimality, and this distinction is the crux of the open
problem.

#### The exact construction: contact equations, coordinates, and closed form

The full defining data of Trump’s packing is recoverable.
It was reconstructed from **[Ellsworth SVG]** and is now replayed by the repository’s
exact algebraic verifier — the annotated source of the `n = 11` diagram in David
Ellsworth’s catalogue, archived locally at
`packing/resources/papers/kingbird-square-11-provenance.svg`.

**Composition.** The eleven squares split as **six axis-aligned and five tilted**. The
axis-aligned six are: one in a corner, one mirrored against the opposite side, one
offset along the top at `x₀`, and an L-shaped block of three.
The five tilted squares form a single rigid group, all at the same angle `a`, rotated
about the point `(1,1)` and offset by `r₁`.

**The tilt angle.** `a = 40.1819372903297164652303423680606…°`, and `sec a` is a root of

```
x⁸ − 2x⁷ − x⁴ + 2x³ + 8x² − 12x + 5 = 0
```

The algebraic quantities `sec a`, `cos a`, `sin a`, `tan(a/2)`, and `s` lie in the
degree-8 number field used by the exact verifier.
The angle `a` itself, measured in radians, is transcendental: if a non-zero `a` were
algebraic, Lindemann–Weierstrass would make `exp(i a)` transcendental, whereas algebraic
`cos a` would make it a root of `z² - 2 cos(a)z + 1` and therefore algebraic.

**The two contact equations.** The entire configuration is pinned by just two equations
in `s` and `a`:

```
(s − 2)·cos a + (s − 3)·sin a = 2

cos a + (s − 1 + (s − 2)·cot a)·csc a − cot a·(3 + 2·cot a) − sin a − (2 − (s − 2)·sin a)·tan a = 1
```

Eliminating `a` between them yields the degree-8 minimal polynomial for `s`.

**A closed form for `s` in terms of `a`.** Solving the first equation alone gives a
strikingly compact relation:

```
s = 2 + (2 + sin a) / (cos a + sin a)
```

This is the cleanest available characterisation of the packing: one elegant identity
plus one messy transcendental constraint, whose joint elimination is degree 8.

**Derived constants** (the offsets that place the tilted block):

| Constant | Closed form | Value |
| --- | --- | --- |
| `s` | root of the degree-8 polynomial | `3.87708359002281417730789706010096` |
| `a` | `arcsec` of the degree-8 root | `40.1819372903297164652303423680606°` |
| `x₀` | `1 + 2·sec a − (s−2)·tan a` | `2.03255831434961478706261630031475` |
| `r₁` | `1 − (s−3)·cos a` | `0.329908598887370278746514124701845` |
| `u₁` | `((1+r₁)·cos a − 1)·csc a` | `0.024874535025596953980475509175010` |
| `v₁` | `cos a − sin a` | `0.118782607549453467521102077399075` |
| `v₂` | `(s−1)·csc a − r₁ − (3+u₁)·cot a` | `0.547441432087314221163298461396782` |

*Numerically checked independently in this research at 40-digit precision:* both contact
equations hold with residuals below `10⁻³²`; the closed form for `s` reproduces the
published value to the same precision; all five derived constants match their closed
forms; and `sec a` satisfies the degree-8 polynomial above with residual `≈ 3 × 10⁻³³`.

**History of the exact solution — distinct from the packing itself.** This deserves
separating, because conflating the two is the source of the “Gensane–Ryckelynck improved
`n = 11`” confusion:

- **1979 — Walter Trump** finds the packing.
  Published in Gardner’s collection *Fractal Music, Hypercards and More* (1991).
- **1980 — independent rediscovery** by Mats Gustafsson and Magnus Thulin, in the
  Swedish periodical *Ronden*; also reported by Gardner in November 1980
  **[Ellsworth SVG]**. Note the nuance: **[Friedman DS7]** records that the *original
  discovery* “has been incorrectly attributed to Gustafson and Thule,” i.e. priority is
  Trump’s and theirs was a rediscovery.
  Friedman also notes many independent rediscoveries generally.
- **Before 19 May 2004 — Gensane and Ryckelynck** compute the first *exact algebraic*
  solution, in the DCG paper (p. 10 of 13). They eliminate using a system of **14
  equations**. They do not publish `s` in reduced root form: only the cosine of one
  angle (offset by 45°), with a formula in terms of that root given for `2/s` rather
  than `s`, though presented as a formula for `s`.
- **4 June 2023 — David Ellsworth** obtains the reduced root form — the degree-8 minimal
  polynomial recorded throughout this document — and shows the elimination needs only
  **two** equations rather than fourteen.
- **4 June 2023, some 13 hours later — Boris Alexeev** independently confirms it by a
  substantially different method.

### What Stromquist actually proved (2003)

**[Stromquist 2003]** — Walter Stromquist, “Packing 10 or 11 Unit Squares in a Square,”
*The Electronic Journal of Combinatorics* **10** (2003), #R8. Submitted 26 Nov 2002;
accepted 26 Feb 2003; published 18 Mar 2003. MR subject classifications 05B40, 52C15.

The paper contains **three** theorems, and conflating them is the source of most public
confusion.

**Theorem 1.** Ten pairwise non-intersecting boxes cannot exist in the interior of a
square of side `s = 3 + √(1/2)`. Consequently

```
s(10) = 3 + ½√2 ≈ 3.707107
```

This *is* an exact determination — `n = 10` is solved.

**Theorem 2, as stated.** Let `s = 2 + 2√(4/5) ≈ 3.789`. Then eleven non-intersecting
boxes cannot exist inside a square of side `s`. Its claimed consequence is

```
s(11) ≥ 2 + 2√(4/5) = 2 + 4/√5 ≈ 3.788854
```

This is a **lower bound only**. It does not match Trump’s `≈ 3.877084`, and Stromquist
makes no claim that it does.
D-152 invalidates the printed Figure 14 cover.
Exp-017 separately proves the same inequality with the preregistered source-distinct
repair `G'=(.79,1.85)`; this restores the numerical lower bound without retroactively
validating the published proof.

**Theorem 3.** Let `s = 2 + (4/3)√2 ≈ 3.886`. Then eleven non-intersecting boxes cannot
exist inside a square of side `s` *if each box has orientation 0° or 45° with respect to
the container*. So any **45° packing** of 11 squares needs side at least
`2 + (4/3)√2 ≈ 3.885618`. The abstract writes this constant equivalently as
`2 + 2√(8/9)`; the two agree, since `2√(8/9) = 4√2/3`. This bound is realized — hence
tight — by a packing due to **Pertti Hämäläinen** (correspondence, 20 April 1980).

#### The Gardner conjecture argument

Martin Gardner conjectured (*Scientific American*, “Mathematical Games,” October 1979,
with follow-ups in November 1979, March 1980, and November 1980) that `n = 11` is the
first case in which an optimal packing *requires* orientations other than 0° and 45°.

The proof is a two-line comparison, and it is elegant precisely because it sidesteps
determining `s(11)`:

- By Theorem 3, **any** packing restricted to 0°/45° needs side `≥ 3.885618`.
- Trump’s packing achieves side `≈ 3.877084 < 3.885618`, using a `≈ 40.182°` tilt.
- Therefore no 0°/45° packing can be optimal: a non-45° packing strictly beats every 45°
  packing.

Stromquist’s closing line: this “establishes the truth of Martin Gardner’s conjecture.”

**The logical shape matters.** The conjecture is about the *necessity of oblique
orientations*, not about the *value* of `s(11)`. It is settled by bracketing a
restricted class from below and exhibiting an unrestricted construction that beats it.
`s(11)` itself is untouched by the argument and remains open.

For contrast, the two smaller cases with tilted squares — `n = 5` and `n = 10` — both
use 45° tilts, which is why 11 is the first case where genuinely oblique angles are
forced.

### The lower-bound method: boxes, nonavoidance lemmas, unavoidable points

The technique of **[Stromquist 2003]**, inherited from his own 1984 memoranda and from
**[Friedman DS7]**, is the standard machinery for square-packing lower bounds.

**The box device.** A **box** is defined as the interior of any square of side *strictly
greater than 1*. To establish `s(n) ≥ a`, one proves the equivalent statement that `n`
non-overlapping boxes cannot be packed inside a square of side exactly `a`. As
Stromquist puts it, “we treat boxes as if they were unit squares, and rely on the extra
margin of size to convert equations into inequalities as needed.”
This converts a closed-condition problem into an open-condition one and removes
degenerate boundary cases.

**Unavoidable point sets.** The core idea:

> Find a set `P` of points inside the container `S` such that **every** box placed
> inside `S` must contain at least one point of `P`. Such a `P` is called *unavoidable*.
> If `|P| = n − 1`, then `n` non-overlapping boxes are impossible: by pigeonhole two
> boxes would have to contain the same point, contradicting non-overlap.

**Theorem 2 is a two-stage argument, not a single pigeonhole.** This is worth setting
out exactly, because the simplified version — “ten unavoidable points, eleven boxes,
done” — misses the device that carries the proof.

*Stage one.* Stromquist places **ten** points in the square of side `2 + 2√(4/5)`. Four
sit at `(1, 1)`, `(s/2, 1)`, `(3/2 − s/4, s/2)` and `(1/2 + s/4, s/2)`; the rest are
placed symmetrically.
The vertical distance between the rows is `s/2 − 1 = √(4/5) ≈ 0.894`, and the triangles
in the construction are congruent with sloping sides of length exactly 1. These ten
points are **not** an unavoidable set, and the paper says so: “Nonavoidance lemmas apply
to all of the regions shown *except for the rectangles at the top and bottom*.” A box
can evade all ten, but only by sitting in one of those two rectangles.

*Stage two.* A second configuration of **twelve** points is introduced, chosen so that
the escaping box — pinned to the top or bottom rectangle up to symmetry, by Lemmas 4 and
6 — must contain **all three** of the points marked `A`:

```
A = { (1, .9),  (s/2, .9) ≈ (1.894, .9),  (1 + √(1/5), 1.12) ≈ (1.447, 1.12) }
```

The paper asserts that nonavoidance lemmas cover every region of that second figure.
If that assertion held, one box swallowing three points would leave nine points for the
remaining ten boxes, and the pigeonhole would close.
The source audit below finds that the printed twelve-point set is not unavoidable.
Exp-017 proves the corresponding implication only for its explicitly different repaired
set.

**A source-proof gap and an exact one-coordinate repair.** Let `L=10001/10000`, take
`cos(theta)=10/sqrt(829)` and `sin(theta)=27/sqrt(829)`, and center an open square at
`(37L/(2sqrt(829)),11/8)`. Its left support is `x=0`; its other three container
clearances are strict.
Exact radical comparisons show that it avoids all twelve printed Figure 14 points, with
the smallest margin about `4.94e-5` at `G=(.8,1.85)`.

The failed drawn cell is precise.
The outer quadrilateral from `G` to `A1=(1,.9)` invokes Lemma 4 with `(a,b)=(.95,.8)`,
but the true threshold is `f(.95)≈.798153437834`. This invalidates the proof as printed;
it does not refute the numerical lower bound.
Exp-016 terminally rejects the original H-010 claim by exact retained replay.
H-041 was registered before testing the nearby repair that moves only `G.x` from `.8` to
`.79`. Exp-017 then certifies the complete chain: an exact 18-cell Figure 13 cover plus
four exceptions in one Klein-four orbit, the same-box A-triple, an exact repaired Figure
14 tiling with 26 faces, 28 vertices, and 53 edges, and the final `3+9` capacity count.
Thirteen mutations exercise source identity, tiling completeness, boundary closure, sign
premises, capacity, and retained-record coverage.
Uniform scaling of any hypothetical side-`<s` unit-square packing into the side-`s`
container converts it to the strict open-box setting, so the exact certificate proves
`s(11) >= 2 + 4/sqrt(5)`.

The repair is a result of this repository, not part of the paper and not externally
peer-reviewed. It restores the lower-bound value without closing the gap to Trump.

**Theorem 3 has exactly the same shape** — ten points as in the first figure but at the
new `s`, the 45°-strengthened Lemma 7 forcing an escaping box into a known position, and
then twelve points of which one box must contain three ("Again these 12 points form an
unavoidable set in the context of 45° packings, and since three of them are in one
box…"). The `A`-points move to `(1, s−3)`, `(s/2, s−3)`, `(1.5, 1.3)`.

**Why the correction matters.** The three-points-in-one-box step is a *threshold*
certificate: a box is charged **three** units of resource rather than one.
That is already a departure from plain hitting-set counting, and it means the
resource-starvation generalisation catalogued below — weighted points, sliding points,
measured segments, continuously varying families — does not begin with **[Bentz 2010]**.
It is present, in a discrete form, in the 2003 proof that defines the field’s frontier
for `n = 11`. Stromquist also notes the second figure is *robust*: “any point in the
figure could be moved by a small amount in almost any direction without causing the
argument to fail. The critical distances are all in [the first figure]” — i.e. the
binding constraints are the stage-one geometry, and stage two has slack.
(All quotations and coordinates here are from the archived transcription of
**[Stromquist 2003]**, checked against its raw extraction.)

**Nonavoidance lemmas.** Proving that a candidate set is genuinely unavoidable requires
geometric lemmas of the form “if the *center* of a box lies in region `R`, the box must
intersect a specified part of `∂R`.” Stromquist presents six such lemmas (Lemmas 1–6),
of which Lemmas 1–3 are taken from Friedman’s survey, plus two further lemmas (7 and 8)
specific to the 45° analysis.
Representative statements:

- **Lemma 1.** For `a ≤ 1` and `b ≤ 1`, any box whose center is in the rectangle
  `[0,a] × [0,b]` must intersect the x-axis, the y-axis, or the point `(a,b)`.
- **Lemma 2.** If `T` is a triangle with all sides of length at most 1, any box whose
  center is in the interior of `T` must contain one of the vertices of `T`.
- **Lemma 5.** A specialized statement about the pentagon with vertices `(1,0)`,
  `(1,1)`, `(2,1)`, `(2.12,0.9)`, `(2.12,0)`, needed for the `n = 10` argument.

**A source-table correction.** Stromquist’s middle numerical row for Lemma 4 chooses the
smaller root of a cubic obtained after squaring the stationarity equation.
At `a = √(4/5)`, that root gives `θ ≈ 24.0788°` but violates the unsquared sign
condition `cos θ ≤ a`. The true minimum is at `θ ≈ 31.45595°`, with
`f(a) ≈ 0.9145377886`, rather than the printed `.926`. The particular application with
`b=.9` still goes through.
The complete Figure 14 cover does not: its distinct `a=.95,b=.8` cell is the
source-proof gap recorded below.

The 45°-restricted case (Theorem 3) exploits the fact that the projections of a 45° unit
vector are at most 1, which brings the triangle lemmas into play in a stronger form
(Lemmas 7 and 8); its counting stage is the same twelve-point, three-points-in-one-box
argument described above.

**Why this method has a ceiling.** The unavoidable points are placed at coordinates
built from the container side `s` and from unit distances — that is, from rational
functions of `s` and square roots.
The bound one can prove is therefore naturally an algebraic number of low degree.
Both lower-bound constants claimed in this paper — the proved `3 + ½√2` and the
currently repair-pending `2 + 4/√5` — are degree-2 algebraic numbers.
The conjectured `s(11)` is degree **8** (verified above by exact irreducibility).
There is no evident way for a finite unavoidable-point configuration with low-degree
coordinates to certify a degree-8 threshold.
This is, in our assessment, the structural reason the method stalls well short of
`3.877084`, and it is the single most useful insight in this document.

#### The unifying abstraction: resource starvation

Reading the primary papers rather than their summaries reveals that the field already
has a general name for what all its lower-bound proofs are doing.
**[Bentz 2016]** states it plainly:

> Optimality proofs for square packing utilize arguments based on *resource starvation*.
> Subsets of a containing square are associated with numerical resources in such a way
> that each packed box uses up a certain amount of resources (by intersecting the subset
> corresponding with the resource).
> The overall amount of resource available limits the number of boxes that can be
> packed.

This is the correct level of generality, and it organises the whole inventory.
A lower-bound proof chooses a **resource measure** on the container and shows each box
must consume a fixed quantum of it:

| Resource | Quantum per box | Where used |
| --- | --- | --- |
| A finite point set, each point worth 1 | 1 point | The classical unavoidable-points method: **[Friedman DS7]**, **[Stromquist 2003]** |
| A point set with one **sliding point** on a segment | 1 point, for every placement of the slider | **[Bentz 2010]** |
| **Line segments, measured by length of intersection** | A minimum intersection length | **[Bentz 2010]**, Corollary 7 |
| **Weighted points, segments, and a rectangular area combined** | A weighted quantum | A “more complex configuration” cited by **[Bentz 2016]** |
| A **continuously varying family** of point sets | 1 point, uniformly along the family | **[Bentz 2016]**, Theorem 8 |

The progression is a steady weakening of the discreteness assumption, and it matters for
the transversal reading below: the field has *already* moved from counting points to
measuring lengths.
**[Bentz 2010]**'s Corollary 7 is a genuinely fractional statement — a
box whose centre lies in a certain rectangle without containing its vertices must
intersect two specified segments with total intersection length at least
`2√2 − 2 ≈ 0.828`. That is a measure-valued transversal condition, not a hitting-set
condition.

**The ε-shrinking step.** **[Friedman DS7]** gives the precise mechanism by which an
unavoidable set yields a bound, and it is worth quoting because it is where compactness
enters:

> To show that `s(n) ≥ k`, we will find a set `P` of `(n−1)` points in a square `S` of
> side `k` so that any unit square in `S` contains an element of `P` (possibly on its
> boundary). Shrinking these by a factor of `(1 − ε/k)` gives a set `P'` of `(n−1)`
> points in a square `S'` of side `(k − ε)` …

The rescaling converts a statement about the closed container into one about every
slightly smaller container, which is exactly what forces `s(n) ≥ k` rather than
`s(n) > k − ε` for each `ε` separately.

#### Kearney–Shiu’s duality, precisely

**[Kearney–Shiu 2002]** is the one genuinely different idea in the lower-bound
literature, and the mechanism is elegant enough to record exactly.

Their proof of `s(6) = 3` and `s(7) = 3` starts from a 7-point unavoidable set in the
square of side 3 — essentially Friedman’s, whose own `s(7) = 3` proof needed a more
complicated “almost unavoidable set” of 5 points.
Then:

1. Colour those 7 points **green**; call it the green lattice in `S`.
2. Rotate the lattice a **right angle** about the centre `(3/2, 3/2)`, giving 7 **red**
   points.
3. Because `S` is a *square*, the rotated configuration is also unavoidable.
   The red lattice is therefore the **dual** of the green one.
4. The two lattices share the centre, so their union has **13 distinct points**, in
   three classes: the centre (the **C-point**, which is both green and red), the **8
   A-points** furthest from it, and the **4 B-points** at distance `1/2` from it.
   Each lattice is thus four A-points, two B-points and the C-point.
5. Any unit square covering the C-point must also cover a point of the other colour; the
   case analysis closes from there.

The move is to exploit the container’s own symmetry group to manufacture a second
certificate for free, then reason about the *interaction* of the two.
It is a genuinely different lever from placing better points, and it is the only place
in this literature where symmetry is used as a proof engine rather than merely to reduce
cases.

Kearney and Shiu also prove constructive results in the other direction, by applying
simultaneous Diophantine approximation to their construction.
With `δ_n` defined by `s(n² + 1) ≤ n + δ_n` and `n_r` the smallest `n` such that
`δ_n ≤ 1/r`, they prove

```
n_r ≤ p(⌈τ⌉) ≤ p(⌈3r/2⌉) = 27r³/2 + O(r²),   where p(t) = 4t³ + 4t² + 3t + 1
```

— *cubic* in `r`, not `r^{3/2}` (an earlier draft of this document misread the displayed
fraction). They give `4 ≤ n₂ ≤ 43`, and by the same ideas `n₃ ≤ 239`, `n₄ ≤ 625`,
`n₅ ≤ 1320`, `n₆ ≤ 2493`, `n₇ ≤ 4072`; for large `r` Erdős–Graham gives the stronger
`n_r ≪ r^{11/4}`. They also show `δ₈ < 0.536`, `δ₄₂ < 0.507` and `δ₄₃ < 1/2`, and remark
that improving either bound “represents an interesting challenge”.

### The Landscape of Solved Cases in the Historical Report

Exact values of `s(n)` known as of this research:

| `n` | `s(n)` | Attribution |
| --- | --- | --- |
| perfect squares `m²` | `m` | Trivial |
| 1 | 1 | Trivial |
| 2, 3, 4 | 2 | Classical |
| **5** | `2 + ½√2 ≈ 2.707107` | Göbel, via **[Friedman DS7]** |
| 6 | 3 | **[Kearney–Shiu 2002]** — first *published* proof (see the priority ledger below) |
| 7, 8 | 3 | **[El Moumni 1999]** — earliest located publication of the result, with the printed `n = 7` route blocked by D-344–D-347; independent later proofs include **[Friedman DS7]** and **[Kearney–Shiu 2002]** |
| 9 | 3 | Trivial (`3²`) |
| **10** | `3 + ½√2 ≈ 3.707107` | **[Stromquist 1984]**, Memo II; published as **[Stromquist 2003]**, Thm 1 |
| **11** | **OPEN** — in `[3.788854, 3.877084]` | — |
| 13 | 4 | **[Bentz 2010]** |
| 22 | 5 | **[Bentz 2016]** |
| 33 | 6 | **[Bentz 2016]** |
| 46 | 7 | **[Bentz 2010]** |

General families:

- **Nagamochi (2005):** `s(m² − 1) = s(m² − 2) = m` for `m ≥ 2`. **Retrieved and read**;
  the paper is open access in the *Electronic Journal of Combinatorics* (an earlier pass
  of this research recorded it as unlocated, which was wrong).
  It is titled *Packing Unit Squares in a Rectangle*, and the square-container result is
  a corollary of a rectangle theorem — see the general bound immediately below.
  **Corrected 2 October 2026:** the paper’s proof is incomplete, its Lemma 1 being false
  (Karakuş 2026); see the
  [correction under the general bound](#nagamochis-general-lower-bound--the-only-closed-form-bound-beyond-area).
- **`s(m² − 3) = m`** established for `m = 3, 4, 7`, extended by Bentz to `m = 5, 6`
  (via `s(22) = 5` and `s(33) = 6`), supporting the conjecture that it holds for all
  `m ≥ 3`.

#### Nagamochi’s general lower bound — the only closed-form bound beyond area

Nagamochi’s theorem is stated for rectangles, and it is the one general-purpose lower
bound in this literature that applies to every `N` without a bespoke construction.
For real `a, b ≥ 2`, no more than

```
ab − (a + 1 − ⌈a⌉) − (b + 1 − ⌈b⌉)
```

unit squares can be packed in any `a′ × b′` rectangle with `a′ < a` and `b′ < b`. From
this he deduces that for any integer `N ≥ 4`,

```
s(N) ≥ min{ ⌈√N⌉,  √(N − 2⌊√N⌋ + 1) + 1 }
```

and in particular `s(n²) = s(n² − 1) = s(n² − 2) = n` for every `n ≥ 2`.

**Correction, 2 October 2026.** Nagamochi’s Lemma 1, the per-square scoring assertion
his rectangle bound is summed from, is false for every container with `a > 3` and
`b > 2` (Karakuş 2026; chelokot 2026), and the paper has no other proof of the rectangle
bound, so the closed form above and both exact families are unproved by this paper at
every `N ≥ 10`. Nothing is disproved, and no packing beating any of its values is known.
Karakuş proves the weaker `s(N) ≥ 1/2 + √(N − ⌊√N⌋ + 1/4)` for every nonsquare `N ≥ 8`
and, with it, `s(m² − 1) = m`; `s(m² − 2) = m` rests on chelokot’s Lean proof alone.
The register now holds Nagamochi’s values as reported bounds, and `T-007`, `T-083`,
`T-084`, `T-085` and `T-086` record where each part stands
([review](../reviews/review-2026-10-02-nagamochi-lemma1-karakus.md)). This section is
kept as written.

For `n = 11` this gives `min{4, √6 + 1} ≈ 3.449`, which is **weaker than Stromquist’s
`3.7889`** and so changes nothing for the headline case.
Its value is elsewhere: for most open `n` it is the best lower bound in print that does
*not* require someone to construct an unavoidable point set by hand, which makes it the
default entry in the [open-frontier table](#the-open-frontier-what-is-actually-unknown)
below. The same paper records a conjecture of Friedman’s worth tracking: once
`s(n² − k) = n` holds for some `n` and `k`, then `s((n+1)² − k) = n + 1`.

#### Priority, claims, and what was actually published

This subject’s history is unusually full of unpublished, lost, and late-surfacing work,
and attributions in secondary sources are correspondingly unreliable.
**[Friedman DS7]** puts it plainly: “The number of claims far outweighs the number of
published results in this area.”
The ledger, as best it can be reconstructed:

| Result | Claimed by | Published proof or treatment |
| --- | --- | --- |
| `s(7) = s(8) = 3` | Bajmóczy, per Schrijver, per Göbel (unpublished) | **El Moumni (1999)**, *Studia Sci. Math. Hungar.* 35, 281–290 — earliest located publication; its printed `n = 7` route has D-344–D-347 |
| `s(6) = 3` | Stromquist 1984 memoranda; also Trevor Green (2000, private) — neither published | **[Kearney–Shiu 2002]** |
| `s(10) = 3 + ½√2` | Stromquist 1984 Memo II contains the proof | **[Stromquist 2003]** |
| `s(14) = s(15) = 4`, `s(24) = 5` | Stromquist “claimed to know how to prove” (1984) | **[Friedman DS7]**; `s(15)` also El Moumni (1999) |
| `s(11) = 3.877084…` | conjectured since 1979; never claimed as proved | **none — open** |
| `n = 11` packing | Trump 1979; independently rediscovered many times, incl. Gustafsson–Thulin 1980 | construction only |

Two consequences. First, **El Moumni is the earliest located publication asserting
`s(7) = s(8) = 3` and `s(15) = 4`**, three years before Kearney–Shiu, and is absent from
most summaries of this field including earlier drafts of this document.
The printed `n = 7` proof route is not locally verified; the values have independent
later proofs, and Kearney–Shiu’s genuine first is `s(6) = 3`. Second, Stromquist’s 1984
Daniel H. Wagner Associates memoranda I–III sit behind a remarkable share of the claim
column.

The recovered El Moumni paper reveals the intended method without closing the executable
replay gap. Its `n = 7` route divides a hypothetical square of side `3 - α` into a
near-`3 × 3` grid, selects three packed squares that avoid four cross points, and forces
their centres into five narrow middle regions.
A parallel-line lemma lower-bounds the total length cut from any unit square; three
symmetry cases then end in either a length contradiction or another forced square.
For `n = 15`, the paper applies the same line-intersection lemma to a general lower
bound and states that direct substitution gives `s(15) = 4`; that route was not audited
here.
This is a finite geometric proof pattern worth replaying independently; it does not
supply a lower bound for `n = 11`.

That replay is currently blocked by four defects in the printed `n = 7` route.
First, Proposition 2 proves `min(2(√2 - d), 1)`, but Theorem 1 substitutes `d = 1 - ε`
and uses `B = 2√2 - 2 + 2ε` without the minimum.
The omission matters on the nonempty interval `(3 - 2√2)/2 < ε ≤ (2 - √2)/6`. An
explicit source-distinct repair can retain both branches: the printed contradiction
applies when `B ≤ 1`, while `B > 1` gives three unit contributions in total available
length `2 - 2ε < 2`. Second, printed page 287 states `|pr| = 2√2 - 4 - ε`, which is
negative throughout the allowed domain.
An exact source-distinct coordinate packet now derives and replays `3√2 - 4 - √2ε`
throughout the printed epsilon domain, but that is a repository correction, not printed
text. Third, the same paragraph draws its cross-section line through `o1` although the
premises concern `o4`. Fourth, the diameter display uses an undefined point `i`; the
packet retains the midpoint of `[a1,a2]` only as a separately tagged source-distinct
candidate that reproduces the display.
[D-344](../../../defects.md) through [D-347](../../../defects.md) therefore block a
complete source-faithful control.
No center or line repair, triangle or polygon incidence, packed-square geometry, Case 2,
feasibility or optimality, theorem verdict, or `n = 11` transfer was admitted.
These defects do not overturn the independently established value or alter any `n = 11`
claim. The Stromquist memoranda remain unpublished, but are now archived from the
author’s own site. Memoranda I and II contain the detailed `n = 6` and `n = 10` proofs.
Memorandum III proves the `0°/45°` `n = 11` bound and, on p. 10, asserts the
unrestricted `2 + (4/5)√5` bound without giving its point set or proof.
It therefore supplies no missing certificate or repair for the 2003 Figure 14 gap.

Friedman’s survey supplies relatively simple proofs for `n = 2, 3, 5, 8, 15, 24, 35` and
more complicated ones for `n = 7, 14`. Stromquist’s 2003 abstract notes that at that
time, for larger `n`, published proofs of exact values existed “only for
`n = 14, 15, 24, 35`, and when `n` is a square.”

**A structural observation.** Every solved non-trivial case has `s(n)` equal to either
an integer or a degree-2 algebraic number of the form `k + ½√2`. No case with a
higher-degree answer has ever been resolved.
`n = 11` would be the first, and this is likely not a coincidence but a reflection of
the proof technology’s reach.

**`n = 11` is the smallest open case, but not the only small one — `n = 12` is open
too.** This is worth stating because at least one secondary summary asserts `s(12) = 4`
on the bogus ground that “12 squares fit in a 4×4 arrangement”, which establishes only
`s(12) ≤ 4`. The catalogue **[Kingbird]** is unambiguous about proof status: its
`n = 10` entry reads “Proved by Walter Stromquist in 2003”, its `n = 13` entry “Proved
by Wolfram Bentz”, and its **`n = 11` entry carries no proof attribution at all** — only
“Found by Walter Trump in 1979” and “Rigid.”
For `n = 12`, note the direction of implication: since 12 squares are easier to pack
than 13, proving `s(12) = 4` is **strictly stronger** than proving `s(13) = 4`.
`s(13) = 4` is proved; `s(12) = 4` is not, and 12 appears in no published list of
settled cases. So the open region begins at 11 and continues at 12.

**A cautionary counterexample.** It was conjectured that `s(n² − n) = n` for small `n`.
**[Friedman DS7]** records the first counterexample, due to **Lars Cleemann**:
`s(17² − 17) < 17`, i.e. 272 unit squares fit in a square of side 17 with room to spare.
Three of its squares are tilted at 45°, and *the other tilted squares* at `arctan(8/15)`
— most of the 272 remain axis-aligned.
The boundary has since moved three times: the retained **[Kingbird]** captures record
sub-grid packings at `m = 16` (Hajba, 2015), `m = 12` (Arslanov, 2019), and `m = 11`
(Cantrell, February 2025, `n = 110`), so the conjecture is now known false for every
`m ≥ 11` *(updated 2026-08-31)*. The lesson generalises well beyond that family:
plausible patterns in this subject fail at sizes far beyond where intuition or
small-case data would suggest, which is a standing argument against believing
`s(11) = 3.877084…` merely because nothing has beaten it.

*Note on source discrepancies:* enumerations differ between sources.
Wikipedia lists `n = 2, 3, 5, 6, 7, 8, 10, 13, 14, 15, 24, 34, 35, 46, 47, 48`, omitting
`n = 23`, which Nagamochi’s family supplies from `m = 5`. Other enumerations do include
it: `2, 3, 5, 6, 7, 8, 10, 13, 14, 15, 22, 23, 24, 33, 34, 35`. The union across
sources, plus Nagamochi’s family stated in general form, is the safe reading; `n = 23`
**is** covered by the theorem, and Wikipedia’s omission appears to be an incomplete
enumeration rather than a mathematical subtlety.
**Corrected 2 October 2026:** Nagamochi’s proof of that family is incomplete (Karakuş
2026; see the
[correction under the general bound](#nagamochis-general-lower-bound--the-only-closed-form-bound-beyond-area)),
but `s(23) = 5` also follows from Bentz’s `s(22) = 5` by monotonicity.

### The open frontier: what is actually unknown

This section preserves the 2026-08-25 frontier snapshot, with a source correction on
2026-09-07: the n26–27 rows now include Green’s stronger lower bound as reported by
Friedman’s survey, Theorem 9 and Table 2. Its proof remains unrecovered; the
[verification review](research-2026-09-07-stromquist-n26-verification.md) distinguishes
that report from the independently verified bounds.
The table remains a historical inventory with source corrections, rather than the
current project frontier.

The solved cases above are the exceptions.
This table is the complement — **every open `n ≤ 100`** — and it is the spine of any
systematic attack on this problem, because it shows at a glance where the proof
machinery stops and how far short it falls.

Upper bounds are the best known packings from **[Kingbird]**; `grid` in the *how* column
marks an `n` the catalogue does not picture, where the trivial `⌈√n⌉` packing is still
the best known. `deg` is the algebraic degree of the conjectured optimum where the
catalogue records a minimal polynomial.
The original lower bounds used four sources: the area bound `√n`, Nagamochi’s general
closed form, monotonicity from the largest proved `m ≤ n`, and the value stated in
Stromquist’s Theorem 2 for `n ≥ 11`. Exp-017 now supplies an exact source-distinct
certificate for the last value; D-152 still requires every provenance display to say
that the published Figure 14 proof is false as printed.
The n26–27 correction additionally uses Green’s reported bound, cited by Friedman as
private communication in 2000. **Corrected 2 October 2026:** Nagamochi’s closed form is
now a reported bound, its Lemma 1 being false (Karakuş 2026), and Karakuş’s weaker
general bound is the verified one where nothing stronger is; see the
[correction under the general bound](#nagamochis-general-lower-bound--the-only-closed-form-bound-beyond-area).

This table and the solved-case table below are **generated** from
[`packing/frontier/`](../../../packing/frontier/README.md), where the same facts live as
one schema-validated artifact per `n` with provenance, links into the local archive, and
an editorial note on each case.
The duplication is deliberate — this report should be readable end to end without
opening the data — and it is safe because the tables are rendered by
`devtools.render_research_tables`, which `packing-validate` rechecks.
Use the structured form to query or plot; use these tables to read.

<!-- BEGIN GENERATED: frontier-open (devtools.render_research_tables) -->

| `n` | best reported `s(n)` | how | deg | reported lower bound | from | gap |
| --- | --- | --- | --- | --- | --- | --- |
| 18 | `(7/2) + (1/2)√7` = 4.82287566 | hand | — | 4.705 | counting | 0.1179 |
| 19 | `3 + (4/3)√2` = 4.88561808 | hand | — | 4.8275 | counting | 0.0581 |
| 20 | 5 | grid | — | 4.9125 | counting | 0.0875 |
| 26 | `(7/2) + (3/2)√2` = 5.62132034 | extension | — | 5.555 | counting | 0.0663 |
| 27 | `5 + (1/2)√2` = 5.70710678 | strip | — | 5.655 | counting | 0.0521 |
| 28 | 5.82444462 | annealing | 6 | 5.7425 | counting | 0.0819 |
| 29 | `24534865107674036688168549876397025785476132874112370099771467927504056975875987776681455985875024244254213572886097261458084288767455559197653938689488649902066228662684853391396663327014033932373723477506069710425226218750526706135891585179797517343019488443339867249715360890013756666854628979176900944993305442261602772842180838440053667420917480395180220066666602334511722453879594972998191138612834034189666510059905050426568116428378640731543810807747891542284864038369907643508459843509205620695587608368557533498173488519528447981793482358600152308521631459565592767014183052501199151931076562879250106887616015278050875978119717926899218680011808702390993996536195830670260972350387443818823426662369027496193945575599138014543670320983369783863929251334778825936608589267984001537304179324158789246196108802236193481133294548709295335474346256527544613659984746868470460857727484675678537346741164019856884567986913934704956927321686209550808604138457927403334411832210594036476801938126308790969489032002021963023705206483679471872149687890566611443899435653214191799667499764111469459385033095127931344323459448933275284125181277683793104256050531452804725334403790564783668180540557925744070464684545649032408833632838438910661813484030778674222303675402958374138153085439248296679730701126691111630742632653637849625799540379878830607499958400806445626950768552900180049729020839822237918053913692758374445410695986201178837254745307861725778970345267181802138568964810374228407899464496680162178116797606104631259924089248154437042373925033307272942769766239315424518195846205980008361535060213644205099149816040655058140387176369175347126651923289738983179736034453072062298517733929444973959326041866213931560671058617171889088120835739271365353588567878531477697526577302776627625153488856099874787185474253160414731224686151501675402728352580934099397733963238715051627968686911414459275184683424784163644191544707377182384601048542578683951517983159198963572073487749781532348390081793066311053790977197895164959450212581707715858563399258411304003599006319077167663800875019623826094756719222309800908141246359094069406089611981416987407570927946930756422932236652442311952880289753229889653917790471125660627044950535988555435869596551538259114765832766790488411832484772360835487671284213135964427186102124863000233796141278872662965770217771690365276248657719966519254396208/4134741101514774825128795556716042227961798785923906182461358460239918424782567413226407211403203065887739199609118084844533471798679416900735032687473222139680760065590940944078234018015370334443128772607933060444000826617769429646882194583220599963273124225726071777932738764595777987721482365783510337019481236506878836287721256689347799807863951388092667648197563925993938390556531505228608954855292930046726399665713751905730833652017210190663827825661322365063724262883246743380492604927786523721825931831886303155063551654710154578169238652367383102078792000130468658641539801741146889224943442810013209072949461457217339392927864030591169892883726839884880594167460487749243589056331690253699842043479578088884954988951340936860924955322743194977380476502898903410854524818203652027795198144692092594657450033887027432586825094110442844464606853681664319033486389387445736214034648895232429305200383123921501470838824817050243022153810427067912956942772219391824845560443747547400843195049198930533146285574982530233459642803642285852596410633979360461440217163898024968451883257550199336829150031495720132797637319132645987063404501212699321705824766887053681261752487880911742084111713948715586118826460029866243412955813075255128613682606937176468037935097555448704569843358216916775243025949351743902174698612665846213152609786378184952030306093106808751354257494437791937397557320503668105995208209305535886191424772995183160168155795973488716123209693421756294653489941963987963470670675939442599780713172144359901210230692152439814696253554319377531586894873990381499235730768339867996867328907448233810242342899234366597370788054658934954410215490093061628299835361415650502735274254384722944822121189889481733221480599225541033150521791602097236911676058943766150551365114305649138572343660857535228979083917905543053139843750484912743933307704134563365828870127440166022411140550453711645377040805715862280799298958039516958431092020836360669755785671136319313346695819974050474113917337370449084604146353831484738751871298385136659525010746969348827942534339711929337559777205045248731333573416596885461197747132145825993130411956264953672744857178743458111168300805276706096833515134514702136577188472029912623847531283031692405241550695989903352952233750694266905747073315282264735651376143483435574343954773982361734961798348911999812513553974602740493739669761924137585813615` = 5.93383346 | annealing | 1 | 5.82 | counting | 0.1138 |
| 30 | 6 | grid | — | 5.8925 | counting | 0.1075 |
| 31 | 6 | grid | — | 5.9775 | counting | 0.0225 |
| 37 | 6.59861961 | hand | 8 | 6.4975 | counting | 0.1011 |
| 38 | `6 + (1/2)√2` = 6.70710678 | strip | — | 6.545 | counting | 0.1621 |
| 39 | 6.81072208 | annealing | 5 | 6.6625 | counting | 0.1482 |
| 40 | `4 + 2 √2` = 6.82842712 | hand | — | 6.718 | counting | 0.1104 |
| 41 | 6.92669309 | annealing | 42 | 6.775 | counting | 0.1517 |
| 42 | 7 | grid | — | 6.8475 | counting | 0.1525 |
| 43 | 7 | grid | — | 6.9075 | counting | 0.0925 |
| 50 | `7 + (4/7)` = 7.57142857 | annealing | — | 7.4 | counting | 0.1714 |
| 51 | `(16+5*√2)/3` = 7.69035594 | — | 2 | 7.47 | counting | 0.2204 |
| 52 | `7 + (1/2)√2` = 7.70710678 | strip | — | 7.55 | counting | 0.1571 |
| 53 | `(13/2) + (1/2)√7` = 7.82287566 | annealing | — | 7.6275 | counting | 0.1954 |
| 54 | `7 - (1/2)√2 + sqrt(1 + √2)` = 7.84666719 | hand | — | 7.685 | counting | 0.1617 |
| 55 | 7.94577101 | annealing | — | 7.728 | counting | 0.2178 |
| 56 | 8 | grid | — | 7.8025 | counting | 0.1975 |
| 57 | 8 | grid | — | 7.8725 | counting | 0.1275 |
| 58 | 8 | grid | — | 7.935 | counting | 0.065 |
| 65 | `5 + (5/2)√2` = 8.53553391 | hand | — | 8.35 | counting | 0.1855 |
| 66 | `3 + 4 √2` = 8.65685425 | hand | — | 8.43 | counting | 0.2269 |
| 67 | `8 + (1/2)√2` = 8.70710678 | strip | — | 8.48 | counting | 0.2271 |
| 68 | `9296812072643584234724477346638423535447122960279345716426597248026952628315180667853586707468720824894321429346719565979154112394972516303375222710855174456225157628403440320371616633286675274712674661175239707186174137008844970322355579194107487018099253642045085283732525025286559935/1056600571100771183749261187443033325390495084119727074531770304234311920295383017609296645477449604555608283511875119932868401074842185927030175152572735402624973730937773037226920838854442380447085914701328645860460427517009221703698952120142237130389011811364286948629355167571657144` = 8.79879524 | — | 1 | 8.53 | counting | 0.2688 |
| 69 | 8.82719466 | annealing | 38 | 8.62 | counting | 0.2072 |
| 70 | `root(89s^5-3225s^4+46044s^3-322984s^2+1110284s-1492988, 8.8809603715555795946966915749233641589945, 8.8809603715555795946966915749233641589946)` = 8.88096037 | — | 5 | 8.6575 | counting | 0.2235 |
| 71 | 8.94407156 | annealing | — | 8.721 | counting | 0.2231 |
| 72 | 9 | grid | — | 8.76 | counting | 0.24 |
| 73 | 9 | grid | — | 8.813 | counting | 0.187 |
| 74 | 9 | grid | — | 8.8675 | counting | 0.1325 |
| 75 | 9 | grid | — | 8.94 | counting | 0.06 |
| 82 | `6 + (5/2)√2` = 9.53553391 | hand | — | 9.32 | counting | 0.2155 |
| 83 | 9.63475765 | extension | 672 | 9.37 | counting | 0.2648 |
| 84 | `643848336672378144388330971905263096473299811191218206394905407404656989308393758025217071610231666737538564016203250451453535531735003610521318534480388660376021020379809831875350191184275109547523803708422931841876965601518064883643879798749343690306770736088274942389043353555402079/66390252153249964848490970128851986115452292249127039433602332899858427040521450875992257319377684357754397985211363615917122487043330833624519279861420299203763062813702520502655643439486627578101219474036231278819400620924130776903984784590846522947312025217853673052062616008141844` = 9.6979348 | — | 1 | 9.4225 | counting | 0.2754 |
| 85 | `(11/2) + 3 √2` = 9.74264069 | hand | — | 9.475 | counting | 0.2676 |
| 86 | `7470065580155047983027381331197148409268780536667356481805395539196969724289142048907145532581867407434242437115941966413360928715095403529472966139887513472662538884557307490475425013950391928312032210053608740826195588452739440747072562354102126638774210934611962967859197996074866647699614740874497263709733046130148367678778494594331968934832642111237457255394553147967524339866824411039481330690311866569668196627608602016088411716937033871895765646771663078407338224233/760657669891663291788230920375658371415108092917196347901022781490469748639759353237494096575610446213228855786704963026135906166112695488134282456831666342658226885474959268611590744938176154878067481847401407246417838022725588773141810353292024105113846715068146367416553317500750372548039305574452784808174342406986320298848380234976168168885041866019534428395152579776556269471768747541934302871015237268428236612726888683874584828866470712740578527765181042538897450833` = 9.82053541 | — | 1 | 9.503 | counting | 0.3175 |
| 87 | 9.83881527 | annealing | 41 | 9.58 | counting | 0.2588 |
| 88 | `9882451030481246819427281665997/1000000000000000000000000000000` = 9.88245103 | — | 1 | 9.62 | counting | 0.2625 |
| 89 | `5 + (7/2)√2` = 9.94974747 | hand | — | 9.65 | counting | 0.2997 |
| 90 | `283097290828433062400431254317097234439248852683102663418830216278332305959948738073773183281942509413305771080804753939783330863242170157550095973633087579198725959676783372420698609802953140657026017770845629744797804232145558959033371397710077808634454134575706283302518427812327221303833665806574374705101515921453620227217593400189656345684165330864292579767547387692201466190355530349739303723417126974888/28326615239379221810789364416434129669968904915114686353407118880620204374076650817760256940140475028161650688247701507442230362442862468879030277447161537073203535093323841480528455941097931502809848111311591800870227400461072285543158038901167057151654964432810489360950928816799550744689987469637659738662545878209056999259353234520372047980341155930915414876001901644295646775136930961803283801563962353985` = 9.99403877 | — | 1 | 9.73 | counting | 0.264 |
| 91 | 10 | grid | — | 9.7625 | counting | 0.2375 |
| 92 | 10 | grid | — | 9.77 | counting | 0.23 |
| 93 | 10 | grid | — | 9.88 | counting | 0.12 |
| 94 | 10 | grid | — | 9.972 | counting | 0.028 |
| 101 | `7 + (5/2)√2` = 10.53553391 | extension | — | 10.28 | counting | 0.2555 |
| 102 | `root(2s^4-62s^3+564s^2-1304s-951, 10.6058286964315783603846766570880096669418, 10.6058286964315783603846766570880096669419)` = 10.6058287 | — | 4 | 10.28 | monotone from `s(101)` | 0.3258 |
| 103 | `100928095310412815244250519418227545234720318544000068153269873777471151427020619699603062010412445428938294781697076774572463729269656831468837491312812017268810211334273813427727938065932761741857025461059903086996608979578939033229873578202811348487704015661615905086116609602862361630832161582189608151186101531485634786668487716806200035152885164916924496508046437370611070769300963176820249236913366636018145372977460800231486683946163084100570623095872104577534/9450875761740824821648876288807454024647797218137859138882489489051310004570391475627397877577000466445012861924582272727794228240051746684840070275526232820858583550478398380501106729919956059423940778109605161577430772037838922602397827643371881109858916448918121656203450795761575671588477316023277251569017188890102726286881221212112779325114975071781677010840316961935629829180636322612553717749549409262451476704324821339609976540780987676264143956339288064659` = 10.67923205 | — | 1 | 10.28 | monotone from `s(101)` | 0.3992 |
| 104 | `10 + (1/2)√2` = 10.70710678 | strip | — | 10.288528 | counting | 0.4186 |
| 105 | `2854551256916106915744834398151514676111884333420604838461511626834017351014435226811343975731053785918305907361898317634367868646170883061913961881343643516913186271487311762170630616712028668658291895788399223410442855206098058382959343186811479/264572331461948992373170008365888873623136380945766290440998223598756402954694335502438666033345148115173178602886488315544726628551535410299977334405105895938492197964569078208342281727363051693139516778295527556468690091272353374167491966966159` = 10.78930378 | — | 1 | 10.35476 | counting | 0.4345 |
| 106 | 10.82290804 | — | — | 10.403977 | counting | 0.4189 |
| 107 | `10 - (1/2)√2 + sqrt(1 + √2)` = 10.84666719 | — | — | 10.43679 | counting | 0.4099 |
| 108 | `784486179677573581991671750502627647690849586315837067524969581719432573131816575701996805775810683190356963481048249437688278531515088276722668684203536782312550970389724710204791776796466633913283058017708370027620419738095784643318869869830251266633372895467029627071662430818071267/71939390732892786308108684741508629641699074976010803840294931177844619752318328260334740244990201471845694327319816922121412586841233786246385477865838612662698183807605944712358552400692382953629903438860750830990483480097357305500507667288338480599543227312734648617526189636189266` = 10.90482101 | — | 1 | 10.630038 | counting | 0.2748 |
| 109 | `77048775744870704249016736832610469086415324701767622918617757120832774961909650280840034508088021596621011577705828367416028128550435308160178796822943658853681668010745854836758324550270597468978493787420957347623/7036874417766398006615713414024855066367484336951114500387011858924703216896760814081444756051720693947120279336617047992243690757003605247166108605326334229018965414512158055871100786464723368461728873374141120512` = 10.94928958 | — | 1 | 10.630038 | counting | 0.3193 |
| 110 | `1736638156753523285225307388396491782263704290521143250095651224687524275668860401424969395725474935215388716801778867846856600679885583005057817592474946617919427284945007850585475422517741760110483473988044544670354043500361232344348482248172048034155473596830341946347691622922083435411340826491755719914424873947081277604394610799435691854480962517679850475953717795369955279626799959538266383345325854208441789526728777759422002822900183256420251945053484987480624563734774938625277619426001627171201677398549812348216240965159318328897690091645970484943653396239046935685194571094594702222250201288938954824069225527937323799708655609575735471205730940600/157922375490770358824926912605378548637175236246314186937632125305310951912027173043467387816673882451391359865261423845476586613995678012413413444969185054245574866272741219119148626454050008991097419516746580374777648886488894237617882091689574625016410735181979192761293273582035239469902198649430105773680133404667219778103328489549716199336029844912821453685859472792582499454737422911860239085591798707043021841864086514953584785004428428160460244137879705715252120455082637924040731141476819056998931456685471868869001547790313566929452999758212083896871645119910131889728688283917771128103651336300108117008007118650473164721287977855213489447690135489` = 10.9967834 | — | 1 | 10.6 | counting | 0.3968 |
| 111 | 11 | grid | — | 10.654002 | counting | 0.346 |
| 112 | 11 | grid | — | 10.711734 | counting | 0.2883 |
| 113 | 11 | grid | — | 10.768589 | counting | 0.2314 |
| 114 | 11 | grid | — | 10.8 | counting | 0.2 |
| 115 | 11 | grid | — | 10.854957 | counting | 0.145 |
| 122 | `8 + (5/2)√2` = 11.53553391 | extension | — | 11.229281 | unavoidable points | 0.3063 |
| 123 | `root(s^6-50s^5+971s^4-9068s^3+39604s^2-55382s-48483, 11.5913781454976981594349494020130208086995, 11.5913781454976981594349494020130208086996)` = 11.59137815 | — | 6 | 11.229281 | monotone | 0.3621 |
| 124 | `6 + 4 √2` = 11.65685425 | hand | — | 11.229281 | monotone | 0.4276 |
| 125 | `11 + (1/2)√2` = 11.70710678 | strip | — | 11.229281 | monotone | 0.4778 |
| 126 | `11742640687119285146522492579501/1000000000000000000000000000000` = 11.74264069 | — | 1 | 11.313324 | counting | 0.4293 |
| 127 | `11800793726614962238623103308879/1000000000000000000000000000000` = 11.80079373 | — | 1 | 11.371667 | counting | 0.4291 |
| 128 | 11.82509197 | — | 40 | 11.410198 | counting | 0.4149 |
| 129 | `593500692520223217223007670039029699948354116213961/50000000000000000000000000000000000000000000000000` = 11.87001385 | — | 1 | 11.442207 | counting | 0.4278 |
| 130 | `1630482212250534749495684348468745661746514652544432446446497736335489885499945256155951099005434237976830378707152731118421416717015956792094666797927815559286032644142251562561121609965348115827144239546613944915871819672551649322626229969239692942922207059395787706607340948706624950286653424054764549401364745390010907049914030504382024786602040918563001562415882101817419131386333135569939237782070137517786/136987331474260485712016672910545470277887599309416295568420709270396317001170999012153554260622781851181311032644348267002455424324888160772468640808025059720671713645117098048238530086936993535996956024186831579471539592985583576767380803243658576638384450479961594266155971706579730650241180817289069607082600043426026507876996126124551219199155747621553874916078280451667874713128515457862263963631355257767` = 11.90243065 | — | 1 | 11.485541 | counting | 0.4169 |
| 131 | `40660686319501780181281422414763260057290265310194371034724635965772189559970395436581187269186851613874431698993186533678604712353895827808123332145188073256415474160893416162252932996565378589473476988133671079735872616833265150556787642429629295554416749671403199567131712186652686112655687363672840404603831591244698430940223366473062823901815908468900401118544184654472868402692742033756050222165048972323028232231293039643162722427265607217173197659261441175141349763/3402664822369646172987589877847586486544073585687201884617675737462156062335290895038645462483807424734683283061218355144247256164890507987411193321685266252710633111607458490122863713345144654409985875823110521257287676164502037552869844918226803859590960941708304669203552616938135867626032826959625597912526145899759570912012182662382446315217328976569506783699730165543218610917028273615767873413437150911472031220052774513534130934072702169706939216009283460599244300` = 11.94965959 | — | 1 | 11.545545 | counting | 0.4041 |
| 132 | `29940120959008518809321792381784194561366154929588804750577800289555120369865408680444352359453817994064394036272845081533643558510907037866820298055603899602933748036672382028267459576409124073981009540056142854406780197934128275523774369426111643883528289742078410057825766433892095556050609840605731079359109/2500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 11.97604838 | — | 1 | 11.6 | counting | 0.376 |
| 133 | 12 | grid | — | 11.638088 | counting | 0.3619 |
| 134 | 12 | grid | — | 11.689565 | counting | 0.3104 |
| 135 | 12 | grid | — | 11.741207 | counting | 0.2588 |
| 136 | 12 | grid | — | 11.792119 | counting | 0.2079 |
| 137 | 12 | grid | — | 11.818851 | counting | 0.1811 |
| 138 | 12 | grid | — | 11.869673 | counting | 0.1303 |
| 145 | `9 + (5/2)√2` = 12.53553391 | extension | — | 12.24 | counting | 0.2955 |
| 146 | `12583782190151860342292508597077/1000000000000000000000000000000` = 12.58378219 | — | 1 | 12.24 | monotone | 0.3438 |
| 147 | `12651043553172632772258400324749/1000000000000000000000000000000` = 12.65104355 | — | 1 | 12.24 | monotone | 0.411 |
| 148 | `7 + 4 √2` = 12.65685425 | hand | — | 12.24 | monotone | 0.4169 |
| 149 | `12 + (1/2)√2` = 12.70710678 | strip | — | 12.280427 | counting | 0.4267 |
| 150 | `5 + (11/2)√2` = 12.77817459 | extension | — | 12.33287 | counting | 0.4453 |
| 151 | `(23/2) + (1/2)√7` = 12.82287566 | — | — | 12.385317 | counting | 0.4376 |
| 152 | 12.8307188 | — | — | 12.415705 | counting | 0.415 |
| 153 | `root(41s^7-3241s^6+109412s^5-2044236s^4+22823142s^3-152216062s^2+561320689s-882583879, 12.8700138504044643444601534007805939989658, 12.8700138504044643444601534007805939989659)` = 12.87001385 | — | 7 | 12.446832 | counting | 0.4232 |
| 154 | `1615137617595210068732072760947/125000000000000000000000000000` = 12.92110094 | — | 1 | 12.486669 | counting | 0.4344 |
| 155 | `2590452188930112807053435932173/200000000000000000000000000000` = 12.95226094 | — | 1 | 12.540954 | counting | 0.4113 |
| 156 | `4363383631833461012864094168077225538160801476253502138612982276261873869841387905117634212055002684897717638691430964288762267030489058958604821851073898430250247070464873970091420752929788616012883011782516253352136144578402429248703576607845893026260427413542005508425479107495176073195722275136493013375587952645686791792074508039633925002302550843396784460792715022440534084257619069363896709605946394008561667828079812731545983009472415478171355892819905219537145419474493687551802158288285485914172812141515284342204336971650610619686000217352971052415310264146918/336238405007239379630707540211266900327255962960896477087398586446942480838178415879143459331285244115985734349286160111427828099816949976413633289481614859214623416396138182518229836102348703448676338705110988018733427942669060894945632099523199766112539551787459523117246826291991019595672815993156100373379759514167433206397828288257673058017103998118791968701424741116054077592769980565435639421963925790616661099542628471852844865492300710641406931603539264735214078109210981200562802944057184732691580088538304804744286213110261846881614264538212983431976447401689` = 12.97705309 | — | 1 | 12.591233 | counting | 0.3858 |
| 157 | `129933026113432236413372793549657716631187442425245801744283606793974218710058937592366709087048731338017528033289023283642767554572063457698437749660264199173945900886886411321189343067195192146616036359183804176225069306100476941522988597256113139114360980862141007303341357995510774692842598946408083952550389/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 12.99330261 | — | 1 | 12.625379 | counting | 0.3679 |
| 158 | 13 | grid | — | 12.671719 | counting | 0.3283 |
| 159 | 13 | grid | — | 12.718841 | counting | 0.2812 |
| 160 | 13 | grid | — | 12.765153 | counting | 0.2348 |
| 161 | 13 | grid | — | 12.8 | counting | 0.2 |
| 162 | 13 | grid | — | 12.835591 | counting | 0.1644 |
| 163 | 13 | grid | — | 12.881663 | counting | 0.1183 |
| 170 | `10 + (5/2)√2` = 13.53553391 | extension | — | 13.200123 | unavoidable points | 0.3354 |
| 171 | `13 + (4/7)` = 13.57142857 | composition | — | 13.200123 | monotone | 0.3713 |
| 172 | `68073449266417902875731444504397353080948636510008788494074901346554621234067836850359508283217091151617293345704765597620532720216748329971077389083491353418932974579641169639600471792485777408126210951129517439049081740527681703556068106591546355205618993526718753941580999034473172609240711483901276626480150415782426077068314323222352192806771235673530809486365100087884940749013465546212340678368503595082832170911516172933457047655976205327202167483299710773890834913534189329745796411696396004717924857774081262109511295174390490817405276817035560681065915463552056189935267187539415809990344731726092407114839012766264801504157824252963338216590433234354923261917/5000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 13.61468985 | — | 1 | 13.200123 | monotone | 0.4146 |
| 173 | `8 + 4 √2` = 13.65685425 | extension | — | 13.205893 | counting | 0.451 |
| 174 | `13 + (1/2)√2` = 13.70710678 | strip | — | 13.253706 | counting | 0.4534 |
| 175 | `13764050051543175143919941166751/1000000000000000000000000000000` = 13.76405005 | — | 1 | 13.301302 | counting | 0.4627 |
| 176 | `137958723184364072631738953307277133712331066995515103744502117015291642972051776912348029686675350647263/10000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 13.79587232 | — | 1 | 13.348684 | counting | 0.4472 |
| 177 | 13.82297973 | — | — | 13.39683 | counting | 0.4261 |
| 178 | `13 - (1/2)√2 + sqrt(1 + √2)` = 13.84666719 | extension | — | 13.42 | counting | 0.4267 |
| 179 | `root(89s^5-5450s^4+132794s^3-1608644s^2+9684049s-23168258, 13.8809603715555795946966915749233641589945, 13.8809603715555795946966915749233641589946)` = 13.88096037 | — | 5 | 13.450789 | counting | 0.4302 |
| 180 | `6194346144378321456675767534077756328623247675411241413453408781166166606871902757859506787976319615815304260042007215630809216902803500847640261064143882768831210744700008908682831492071958401344036988514746503944560271174377064571633670628701881/445136243361197781533188949444432298460479094752935142214696839251669086090493140856909588891551217431886476207464591050873834180089942997535243270129799908546531984700008908682831492071958401344036988514746503944560271174377064571633670628701881` = 13.9156185 | — | 1 | 13.487634 | counting | 0.428 |
| 181 | `16368768623968587466722475177756009218933968182035786122592801558835723742848645038874627410122759593530237175774954835234518283479585029058800495728098964209379170999473524984921317670710994363959864219073940315764421487862683993269212604726933299983596961520722380004772371889431145486829100366858107467734866818177597880296086112617323394554872271976219540033356302209720255395632195879917663501203170696491754507304045130172517739559696071908598273403899707586358422400762891773154483900671827714990983764557929603333834111232946420497162547612838910829519737843996455608238600220632732353876588428261691988701429638085801573515798742523088389476268056627429/1173319501952468502533799406513979413673409576647862962152829873652092610833779978612158965794001591353291303969014032132517214490219393763132325554622510416332180515914452136029494292775173298618308659393788212058165539299264877207849514452109530713374551969597997454504118843288979292221293966371762814549617881411565062545484284710784977178813745279568731357990052009142777834379065703473677497107726708026030274628851374488118980051764759524950197956914258940819048608158861854768095848615809595036708479009941039299216281830352831711995394680835299368357241434075107305744729469823609739949003083086618780743933869758030492663566868046669948774367936428316` = 13.95081953 | — | 1 | 13.537203 | counting | 0.4136 |
| 182 | `606885380821647984051071597953593958083522894993232401674823293796508251658955891606547485617590006057756304801258406166131625685534912131097006942215663098122164884434590869887965195449166256049711981739642380413610895472067051680485375335573000002136917507869267671140887691675629099478751901405601681933181347129346462240663161064402636394894694640548879278709213375324816877090650727702309220536684307397/43439196246891252420106127169347337768520030443201166807685380555852236422384686932278421155843863951681886550108791837607456031367614498242612925232606376162023056299405652313798279839255975429483310467680721993471702364930249057236769225237896816426366363493336324124409553308000427653455370131104138880333363977124319391287156957750755171451053754294600151023907504244364200983633555950577924051905803237` = 13.97091644 | — | 1 | 13.582913 | counting | 0.388 |
| 183 | `13999580178736252502081470897571/1000000000000000000000000000000` = 13.99958018 | — | 1 | 13.613834 | counting | 0.3857 |
| 184 | 14 | grid | — | 13.657214 | counting | 0.3428 |
| 185 | 14 | grid | — | 13.700238 | counting | 0.2998 |
| 186 | 14 | grid | — | 13.742698 | counting | 0.2573 |
| 187 | 14 | grid | — | 13.785006 | counting | 0.215 |
| 188 | 14 | grid | — | 13.807188 | counting | 0.1928 |
| 189 | 14 | grid | — | 13.849481 | counting | 0.1505 |
| 190 | 14 | grid | — | 13.891624 | counting | 0.1084 |
| 197 | `11 + (5/2)√2` = 14.53553391 | extension | — | 14.187765 | unavoidable points | 0.3478 |
| 198 | `14 + (4/7)` = 14.57142857 | extension | — | 14.187765 | monotone | 0.3837 |
| 199 | `1461468985328358057514628890087947061618972730200175769881498026931092424681356737007190165664341823168492765447/100000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 14.61468985 | extension | 1 | 14.187765 | monotone | 0.4269 |
| 200 | `9 + 4 √2` = 14.65685425 | extension | — | 14.187765 | monotone | 0.4691 |
| 201 | `14 + (1/2)√2` = 14.70710678 | strip | — | 14.231587 | counting | 0.4755 |
| 202 | `(1417-19*√3)/94` = 14.72437271 | — | 2 | 14.275138 | counting | 0.4492 |
| 203 | `7 + (11/2)√2` = 14.77817459 | — | — | 14.318524 | counting | 0.4597 |
| 204 | `37006617107763534914381969496642325090313922292189244598162441802514930384141697918601013363876301972168260049832223152529132990760926895687358737464701143836389/2499999999999797653843391556716939166342334689359543674751234334074845094565549368200731770467367112211656055765377908426348009547706423924908102500000000000000` = 14.80264684 | — | 1 | 14.361748 | counting | 0.4409 |
| 205 | 14.82445115 | — | 40 | 14.4 | counting | 0.4245 |
| 206 | `1223609997982181899327474020683534653041525074969898265282644569547726266708260615140168279849783182857734547733454385104358734995157640901092307333891688040602236444978407872140880471992533870789/82341650967465981745876736310260163538791940974825854123623672717865693325753318280173856967162643122562910382290418371361713532032347112101060566333907427127648441277041009314295759406365191888` = 14.86015866 | — | 1 | 14.42 | counting | 0.4402 |
| 207 | `root(89s^5-5895s^4+155484s^3-2040616s^2+13321964s-34599284, 14.8809603715555795946966915749233641589945, 14.8809603715555795946966915749233641589946)` = 14.88096037 | — | 5 | 14.454083 | counting | 0.4269 |
| 208 | `244337722756614881947904606513320201490581227795561103036344169239122759470663709072243749437495607797007171810630029252773599638037131220289587214774637276170745093112169016651031100229836118182824430215092328823015501164347923342823197134457172229998629024531739549878705274188567029778659391592076034273080109741132053583559435144392806490300443944843635196092131201204130986465362476425617877005993032020677262999556238950/16371564570278680484751897861265524087888488370784709062226348587123820258650942158462067366428318298277786625630152850003470950258928993064051012823853626225606385988741677340779596770163853076200671207882324160231142848859870688323163495056542936932146532446038920443793258796318215074124100102971089938482904688852559307234252742490902114291898386420412410987283598704613377092247288341299163355582395905801288406437968727` = 14.92451877 | — | 1 | 14.488469 | counting | 0.436 |
| 209 | `371631425503885720434685536400475957243021764553498251652441268436843733965091811718257636557969551571857281735323653226234550389543493188239500235588160281967509005018047099289179848152690079289283917705906247582656270052153612689325849097613198456443699192332658697524476361933328333939613081819258513207809401109590211276754214098153911388606128195686134934083594307620823814826880068362880836684184910359830122101328544270693925096721371549390278745943748448859035945911/24864570793128933465141343508302379246129312968503956629644145329043816714219147352879048448267869086566630755890929539102829705799918153795190652564872530053067236690704358356563853740672920852310662909032793813002983761060395909535209506891166278496027720227080792399400581984949467518382332715498075703639634776049775740958054888473304487100637155338515082484497957619279274318887264329553422773232265767872549954847406053847733483992092413452674122091791373846780644819` = 14.94622323 | — | 1 | 14.53408 | counting | 0.4121 |
| 210 | `14971214601588191477949459822729/1000000000000000000000000000000` = 14.9712146 | — | 1 | 14.575979 | counting | 0.3952 |
| 211 | `7496774813149710519467765230441/500000000000000000000000000000` = 14.99354963 | — | 1 | 14.605093 | counting | 0.3885 |
| 212 | 15 | grid | — | 14.644747 | counting | 0.3553 |
| 213 | 15 | grid | — | 14.684205 | counting | 0.3158 |
| 214 | 15 | grid | — | 14.723719 | counting | 0.2763 |
| 215 | 15 | grid | — | 14.762789 | counting | 0.2372 |
| 216 | 15 | grid | — | 14.8 | counting | 0.2 |
| 217 | 15 | grid | — | 14.822241 | counting | 0.1778 |
| 218 | 15 | grid | — | 14.861195 | counting | 0.1388 |
| 219 | 15 | grid | — | 14.900031 | counting | 0.1 |
| 226 | `12 + (5/2)√2` = 15.53553391 | extension | — | 15.176574 | unavoidable points | 0.359 |
| 227 | `7781812826162574542396221861851/500000000000000000000000000000` = 15.56362565 | — | 1 | 15.176574 | monotone | 0.3871 |
| 228 | `389901077915794162667528670804703057/25000000000000000000000000000000000` = 15.59604312 | — | 1 | 15.176574 | monotone | 0.4195 |
| 229 | `15650161513876431064009548865321/1000000000000000000000000000000` = 15.65016151 | — | 1 | 15.176574 | monotone | 0.4736 |
| 230 | `15 + (28/41)` = 15.68292683 | — | — | 15.212986 | counting | 0.4699 |
| 231 | `15 + (1/2)√2` = 15.70710678 | strip | — | 15.253112 | counting | 0.454 |
| 232 | `9270312719729485877929206373413320495989325279994356754585588147902018110587184487947819712951080632778709877682641406525792984329872459482528829890785707061495821652810135547219579412757666012237586186337567217147007172617278098900363758100631329826464590734619989869582960875654445897909426117736054289275225019721874998198402417524487688089553767430972198452589477200328335963025106448602551664593698321331048229820084561043844787089034096067234445374813673746729769564689079169200687625618289234191131919898927220533576604045243998141553076352626536963615334791811819997/588235294117647058823529411764705882352941176470588235294117660139747159257401467336361151193546869151109875535820966285100341240999861309741583087078902320472176017647058823529411764701813789837722598667956670720086238899315152071578554137848370269991690764572029136234457299724620019118270213963949020037979710625751269519498023451143979303872982865313425336527741723515308701458447866907525455056948131000838712795944865753708999227849401207650378790704223290535374100416479150656560741613024941133941238391330897600414405049312657790600260891462129807065622784225881935` = 15.75953162 | — | 1 | 15.29311 | counting | 0.4664 |
| 233 | `8 + (11/2)√2` = 15.77817459 | hand | — | 15.33298 | counting | 0.4452 |
| 234 | `(29/2) + (1/2)√7` = 15.82287566 | — | — | 15.372725 | counting | 0.4502 |
| 235 | 15.82660563 | — | 83 | 15.402946 | counting | 0.4237 |
| 236 | `7930967195303679308621899285697/500000000000000000000000000000` = 15.86193439 | — | 1 | 15.424737 | counting | 0.4372 |
| 237 | `7946902790286257950560892592790212320958676854694607924320412173363198622054157973944358922838901462991353136461368499165061680331955164844634344813782108987875995306999995495473410179037/499999999999998167404285406886123034824891787536070549392135121397247758199740083729787990057513880395962253368301469622325141378849372259504489115545014376665503124698090000000000000000` = 15.89380558 | — | 1 | 15.457091 | counting | 0.4367 |
| 238 | `35728622684361818685044703387253548405084737148947049563991573349350531450517189361997296827196181867307323487852027586908201972247359240172767611886928421809851299645259403769975028465428723881200648753800497613135305021205267517370536146639136006494453651127315049874533758096595842879567405249461191499718382432586700202333000900838699780546214860350362183663310417808812595945000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000/2243681430050174528355584571481748754043837235244973583567492781285569779963476504551827946796347941314168948486397805894560872816580251761134038077125776211733862014680187371184327985623547732927299970801457052171426187803651103991947012636439229675758897166743153037473044180011174188068720274133349306078488219523691021094356125801945825900312017254658263323186696514765855187131641888124779511079415297224310750811673122235254339184563403336800664843061419666644710353` = 15.92410679 | — | 1 | 15.489198 | counting | 0.4349 |
| 239 | `461500386675455415165922534162784600939385778754966332199195296802976997094560415253346281614110538085408634308994066586822408727197689968084974970735855015534144205111428819614415003011792978491979034285553135924709806421107750964760004323021240752902081739710259828500775416125360116621577488009896874458250522180563702870080532352574518342662639063410211095103748683068330898080088846747575963844190519672291184930425537692350761039881274868055407240593800089757821237508636034526340190633311529669156685764613028805148645773430534824012748250690999609945932250604206189179838013482636190359428528198591648558926612478826974533689505723183035928528364479548929845/28937017689084449169502197273772870791150774801904273135355972631552875127851738594914325535216538043576395805315248038473932481741146773118358010928080929926131220619016014218484724333053680885326379660879634291748539072683595221826738864045711146401879041655340767897268002310741616570420687556346692506615254401839422718108974076659923534047120695746528881207923543207522752704853090267718037382721621425955435480305192498680589860898141388368028382212757437485962311299794230409903381021757754364926080713071812076057338962806740837583708880031845798181511195954244287663603881935578276066592666918804043008344720751461946139394200878088111286741682813854079761` = 15.94844333 | — | 1 | 15.531441 | counting | 0.417 |
| 240 | `4837790798878514530718220386688569613503752958487258517094783555758591691919121307918778604461148446933763821673452294783185911006137316784179663961016129155076795604753755562494442740343779506525763043284606910243353127578458098875766498550382090526777494420363210827276819115783003522625657614420004797297892984830512100519848719188283801217400153357793391335077243535668076174343643746690006871857389853524330890075636160283626687803969296841791450986882838023978092374647294075511664543370255745695969408293355439284361521043889923018574384885700495643080377079527305726032003756531229842075834300079732188639341876074821494678865298876808894448151899978184021/302935887378387743536818853537316782375954253118131314520155767177935478820196107411691066926668992174152051691192481859956215939162568765048776311247724974769988972836801987818820042975423419799421865768832737631855484727628352254906846327598375127435083280741738579314870882113238021358723709292520509776858166026554227101326922890425435139805890292759552406547178638547623585803592737264923504113965358385608522436389041644780208044413309906422310495267719988723934133074802572744306229969055300100626015073268994639716820872482525035519495893312374568851587898673291623961096558226610007735041692739068952437889083926861059727987831897508279460224083906843964` = 15.96968534 | — | 1 | 15.570113 | counting | 0.3996 |
| 241 | `15987117095150238758321758129189/1000000000000000000000000000000` = 15.9871171 | — | 1 | 15.6 | counting | 0.3871 |
| 242 | 16 | grid | — | 15.634313 | counting | 0.3657 |
| 243 | 16 | grid | — | 15.670624 | counting | 0.3294 |
| 244 | 16 | grid | — | 15.707471 | counting | 0.2925 |
| 245 | 16 | grid | — | 15.743756 | counting | 0.2562 |
| 246 | 16 | grid | — | 15.779946 | counting | 0.2201 |
| 247 | 16 | grid | — | 15.8 | counting | 0.2 |
| 248 | 16 | grid | — | 15.835101 | counting | 0.1649 |
| 249 | 16 | grid | — | 15.87121 | counting | 0.1288 |
| 250 | 16 | grid | — | 15.907225 | counting | 0.0928 |
| 257 | `13 + (5/2)√2` = 16.53553391 | extension | — | 16.166376 | unavoidable points | 0.3692 |
| 258 | `root(16s^8-1856s^7+96688s^6-2961168s^5+58397980s^4-760410616s^3+6395601648s^2-31839825596s+71986131121, 16.5634480021337893796001817112513963158640, 16.5634480021337893796001817112513963158641)` = 16.563448 | — | 8 | 16.166376 | monotone | 0.3971 |
| 259 | `8295008219614994781143527184138157614865452268963473035780950495090016439229989562287054368276315229730904537926946071561900959/500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 16.59001644 | — | 1 | 16.166376 | monotone | 0.4236 |
| 260 | `92820987387498608349764668021455135432903288428069533853009935949866463655504222641114267827444427613063348980726059665270519698216863690042094048828236792474480958179974943978076543713095277260132412914303697371812726063028067370648992045300625031569853383494057530351554753111226364750647989350964017828592235953153280140010396070506681757305702473963958171596586711171292978596566225164530420351270581232058345732752210319565055305376611971650945873626234499065140911861855471609889230285879113582980487558713206049705848320872081176555846953835147354634284635019967388422028191442518376547470644551112556698439655636518053482178535316553697988943157931866644924093880745878688824292644363223765247478057897690846627764403135005647039024114424849983732157118691065891323187863450604173492933473919263457246978109647818122786711193451367157/5580357142857142857142857142857142857142857142857142857142857201967049795746998364896908203438482377041226510934904732136890440759553394135014801782770440577711865197890796312089288766869834840166866367026145386349135913476895578406912971176500136445826295386059856222167716064325558107800566707036481926764855710642197921752192020608139659472501641887089559556434605190289672444937685482799698668218448472436637429528671758975029267917746083435030799158070417494755929749973182083630464303852131909721636587584536357447301665889337986451116903238158412894559095636011798778282101518284155166237886167265146609823591076662010768599375385810278581348976051942179922002156873568241355141447366059485507843260248984829360004573709713926321489167926346880417573004950443094169549585529186068961617633431354373400372487430395916572010665469160498` = 16.63352094 | — | 1 | 16.166376 | monotone | 0.4671 |
| 261 | `16678779875342909814935228949556872144510169322720439043903849404833631271622783233929391985967917167236257682819779965761/999999999999999999999999999999999999999999999999999999999999999999999999999999999999999934663120000000000000000000000000` = 16.67877988 | — | 1 | 16.192481 | counting | 0.4863 |
| 262 | `521816094334356075877658927847/31250000000000000000000000000` = 16.69811502 | — | 1 | 16.234323 | counting | 0.4638 |
| 263 | `(1605-19*√3)/94` = 16.72437271 | — | 2 | 16.271414 | counting | 0.453 |
| 264 | `6807010167861674423442345362971581053221927158733622211168271311032793351262153128303086533662058369399648259104636256998830702545905138631936675051617474721861905376727923194865207552939894886961566349184967710495985833524111241755620935531119816657400571907571712660546460968118834519328437522759982209268305523967962643386795593627/405851529990788316287855750663820710924303511084826530844320864044793788842076985315940155655213603754257746597736872717537642737023238479681978701201508517612801030182657926548477475990483695936099700197998668481014258042334682410073019769405068274884152701803588540111292321805113190634680372852175000000000000000000000000000000000` = 16.77216831 | — | 1 | 16.308403 | counting | 0.4638 |
| 265 | `9 + (11/2)√2` = 16.77817459 | hand | — | 16.345291 | counting | 0.4329 |
| 266 | `8411514375378237985354391855627/500000000000000000000000000000` = 16.82302875 | — | 1 | 16.382131 | counting | 0.4409 |
| 267 | `4209703817487065565108620335551/250000000000000000000000000000` = 16.83881527 | — | 1 | 16.407687 | counting | 0.4311 |
| 268 | `8435006925202232172230076700390296999482947661447087509257467/500000000000000000000000000000000000000000000000000000000000` = 16.87001385 | — | 1 | 16.429141 | counting | 0.4409 |
| 269 | `844486503679774317585107924944840911514046390352810484872889230225239253111359589201293736258560538790041827703575563097600734949321301742514066552675399358882567550296990778328354922052489/49999999999999554941040741449920408797906372494862114492551489038797682405469787883155370439039646925857378463717403819287236408489602490010763460626843245006227561308936090000000000000000` = 16.88973007 | — | 1 | 16.459628 | counting | 0.4301 |
| 270 | `43934277986751282262817557929258138288085364773235511845199672548058553666131923126869054148384582401810765884723418711945280798167806970120024584390397821510492781165393209112241682097564742202512458870053916224139277933938517893094753230030619221813987875226636728396191555881899198055567584927146962161009547675738360821661047490676465378715497102737699581408401233605028583885313550821997343170558475264832727300626312979780276897944315256883422531507025231169963902614409354698526430359392940257944477480798354779176357475937842862634468664481900437504145278016615146199215040315019947669820679043999120864961922830620322235983084611450878187928102570329614755939813590496456548217370843992443275535517267249001087659718972543119653299013964550921827105379808575467663313607369845896736490871076041967202939446671052941997634803128632778596843384432895415715204959723157001162719078576586643333493998497922533405503602659650455618004148944779917624964602063621913170087303530950736317125652075610832749852346488341565680375849901616861557906562415476855848545690476024721576863639283371112853608733287056144456676213164364392783412833761326223714275192799015716290470101835978875360081431198044131080872991264444203955462408107249666328583674249695995831801435919305781607477969586545443958082215931868597878781594454289930712539838765319147519363455553903505035879673939757787610619877832285876233498552575620592136695966542317701225504224933553299056456320243534438846077056718463438880154240719749741103312467086608443079720700836209175368178815854847752192400122316904116990109762571755428506761123930451467816420217963457078034057658816022694276156611380534579071565215322597495159469296770920793633036963288399371665312415990266042009416690061655566811905040611754734210528746613527295594434091465612491197841159003214769377169465383618588269937869384821831082111602426810747400722403976673660043378004183535672879128779767167874644376046688067921654772293683341916306705099241779817492382714783084048758085688755790933305883252473819945169989348540337899635/2595466559267328315879291857478173814778687008879287393337084876734177806433113029439704575350245132957678651020543298167975918976361683464251297239396916592650707795225963689241141114652104009995613487786124066716959891535041271466553505219130925011069546726282713709371215244619930362669301022162085776368046886445954211120314411914394533939412898339214939146247421839014378687327010919398620840243652324905951625657023256669612841027156563569245020590332284527473331102572234083585488849037333218530987941387644615768731543062461624652178211123901446114226939486446074201502499903880141490369407420814518185166210464797828187626010568907968011699969822376209555290718131383626821808069913286278941168021103905635197399095725239277962834170957326818848393060003083831777599464110277946511656562006054754797424093574063552559002732154168471082084853619555574815238011336355704177294983979846889717611680130211270857244859744661430367467876396822240328915161763223224282496624064396435985231555607752839349723614763053592595249898155730062295307834060373041985480235100402517461351354347933259845347800064307990519816043091516865154109993275291072511618564015207460698533543518424880101088849127996181847857915993539886658706549700804653869048086965010573882093313165958207530271090917706308671192510557133840816753895948357640620837559542047231387116942692421211654976473414611694425437974559522866237802957118848949293408773665389003887953499381750640648347200272893498637648319590358119859588147700215142116960549925592407980159046811920320491911380989035427511733896938565767693443388567761554656093538206507050664371719380071051068197501617206068902078014469882010190425781695534209752086975168448560215817414974673850326798469484540886514367185063587554952299487948335130161072719305070723638569324924054336222436381113069778845369933019674988861578050850640192606396240228735179666404466324919692483729026030033516129585935451549678348203321544208743581572417438139699047719708827883946904347425361496854577586035168091685792406297643264562772189302840358358673` = 16.92731422 | — | 1 | 16.489841 | counting | 0.4375 |
| 271 | `16948947733713657510723401112423/1000000000000000000000000000000` = 16.94894773 | — | 1 | 16.52918 | counting | 0.4198 |
| 272 | `1801697873809196196798886763306756956702218986258946097793315232183379164112433046748794737126733359544944933553543562082226898565476678803172117025279732515233299152933600510077846435806297473456036090963396292418618529326339008597650803666551896610707562518477289494972509559060681239701318868418631314071565859444321199006841368215621604466794823238118689431702557601297741418784840956014633360049023360553587/106197739467665872755179761485623204100403075784230660427175969842953851541888497778414209779646811910122063548119896048288649384939610289023111674449688573410132024632009261961726688365005066404659720218151886259537780306247077546420540525854190970525639274038271630726459194611591663450881249465485508819393586943557439318157168210597765363208313699235170042347698910356055369828478701408949837400372424093881` = 16.96550118 | — | 1 | 16.565086 | counting | 0.4004 |
| 273 | `17454303099778181798416840854802636353828422576296985831292428198240867826222263141592551808728899537067806269134820497231748778303532762543056866396950637254247264055216741822676571732624126563420755734210013815533274948666800274734772589513931159489342183563660935868652540617895453837/1027695430265192547658232307129751213234420906562910804885449259143084030295017688284074075430999441727778610373973056464159201149812229990232794376968440974241562121718429647545295018212838008873922863452480648955356905798174273878287866435429457161515999470783203722668149292198621809` = 16.98392596 | — | 1 | 16.6 | counting | 0.3839 |
| 274 | 17 | grid | — | 16.625277 | counting | 0.3747 |
| 275 | 17 | grid | — | 16.659126 | counting | 0.3409 |
| 276 | 17 | grid | — | 16.693086 | counting | 0.3069 |
| 277 | 17 | grid | — | 16.727275 | counting | 0.2727 |
| 278 | 17 | grid | — | 16.761062 | counting | 0.2389 |
| 279 | 17 | grid | — | 16.794773 | counting | 0.2052 |
| 280 | 17 | grid | — | 16.812486 | counting | 0.1875 |
| 281 | 17 | grid | — | 16.846217 | counting | 0.1538 |
| 282 | 17 | grid | — | 16.879871 | counting | 0.1201 |
| 283 | 17 | grid | — | 16.913449 | counting | 0.0866 |
| 290 | `14 + (5/2)√2` = 17.53553391 | composition | — | 17.157031 | unavoidable points | 0.3785 |
| 291 | `14 + (5/2)√2` = 17.53553391 | composition | — | 17.157031 | monotone | 0.3785 |
| 292 | `17590016439230092219882547056721/1000000000000000000000000000000` = 17.59001644 | — | 1 | 17.157031 | monotone | 0.433 |
| 293 | `17623065212060701770633564247069/1000000000000000000000000000000` = 17.62306521 | — | 1 | 17.157031 | monotone | 0.466 |
| 294 | `12 + 4 √2` = 17.65685425 | extension | — | 17.178735 | counting | 0.4781 |
| 295 | `3539623003739878885735661164959/200000000000000000000000000000` = 17.69811502 | — | 1 | 17.218111 | counting | 0.48 |
| 296 | `17 + (1/2)√2` = 17.70710678 | strip | — | 17.252682 | counting | 0.4544 |
| 297 | `2771789930982648706964773143376521183579542254469769042281514821668318400855235528876372121118923392199805279917691597900244395470466500399244703088837555169406502653157316418063170272472749700766022952357153436794707246798261523123813034222349783199652472152271757293343837277652953159175956044287440349952533/156250000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 17.73945556 | — | 1 | 17.287171 | counting | 0.4523 |
| 298 | `10 + (11/2)√2` = 17.77817459 | extension | — | 17.321578 | counting | 0.4566 |
| 299 | `125728612095913984911985662743251948644735591594829309295678641307621806421001126743869366750684259589260162383260460181311759331331190465805876946363625345405242767216375185392622950485524319119772558362088336452888607975101058289058911057684356013864215392034017941633128799635859881417564823967964965573759418274488321337544614604391252487033354046723249210979015198142444493803498180904178616060391224035528/7065931049074289356718238032395289417342084085955403458332422916436780535401202075845085326585568062006895515531355320273789410744959552770004310126465097119797707192318529079592754485953820276047638406631615250595791011612999822013375941962755027395517851545475649414184955224252422617037438049315914175893078660941465519252027134239988966796511484417283877070614693600316851683255525325357337126147108687705` = 17.79363699 | — | 1 | 17.355904 | counting | 0.4377 |
| 300 | 17.82412339 | — | 40 | 17.390577 | counting | 0.4335 |
| 301 | 17.84666719 | — | — | 17.41202 | counting | 0.4346 |
| 302 | `root(41s^7-4676s^6+228167s^5-6174286s^4+100060237s^3-971038592s^2+5224500584s-12020885374, 17.8700138504044643444601534007805939989658, 17.8700138504044643444601534007805939989659)` = 17.87001385 | — | 7 | 17.433426 | counting | 0.4366 |
| 303 | `447544731828911039747777636237071350718715813575203650644682965517518811603884689802495778772042992023292265444653372109230293195215370185029543202786115810159713/24999999999999931932159172221288855294099116562124920847557711161993959344477155085573888905125695641180191552412077693918175854406830032031612900000000000000000` = 17.90178927 | — | 1 | 17.461986 | counting | 0.4398 |
| 304 | `1261077541855581416719787694345358253299903676103027342676285013038071183210748799627928408433510057286528547694817870277123258020101880789734316552323159553535970152254576550320596553272554593754548960986520773562915572879178706007987261966769214787987229644522156683730711069279471799490756080277566071032131509600200566873247473574679429438440506382407985449085863277253828143025836684126017596694766433299594664284877721111918330585967223832879778803930754783400643048236601663658156927842682977379030288276635539681394123570529470733648268042223680183762595301908446672973252528034861564170579310320576919756525817899083392701342396635885265909274728906411881987540843170601770822553860498053063723796904010057420902814289726941452499/70368923383016490346476259218909279975984971109759540040842304268864941834816701641461964277823356037157604543684491382521489790526721563183714929601302766759815405353134351386686718499549171441598309692579462034233009335464273829389223207350149478153027194288482509331388343968840828197607225187154553043566113180617397395630884731765398809066118351873686532851544269764257168034469863060373872276368011510951022373779940895460932724783635371230408050854163872412529949085941090995752060093729350951704060449022313690070146588752209924061221564555632630827462407640216620327921465083976041738059763520649171932431887269240074056197484089049841285999699356011915623054895359177034740178783100829239253102966387118092564560506542214246840` = 17.92094409 | — | 1 | 17.490383 | counting | 0.4306 |
| 305 | `44864389596853971677645995840034572507912162990586880878860956041536014514347204438234416389597/2500000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000` = 17.94575584 | — | 1 | 17.527223 | counting | 0.4185 |
| 306 | `29747339450171653545008860529794416101216303998098829142486124250849477755542914625528498168416930564051291075686116391787703140088694262453013108930369115158777878435008618578568308635728571495158387601978088486878435237832882689178268953726564586929353872155049826720229944317464703085875724533851689863304957799490416163159089129091282975925243427730794412578004022324035379756337487230092040093417589331850626413967734466708228921045763733837083780870375348067856131978025337372248863958565260298999061526650230293711805354626155737995813623527714033737335299672612160249566426072867238386269291963639747879316827836146118448929282630348382648623549134290095/1655994055368487623867789972457693481616317502481527369459694729869469116633538656901972030565213924794115303335535553169872853841290933108193291991356698832123156317488907756350952781009057155438435195047963841429204179446422034407826401505877014348050762142817975377406515794070008894931802767217007571784935190351388303428206536819574776498880887340010056873014202242606937576008427643647228766407310970568949378384348206368419790195716281562373687235455916631577207434055194446021539227868242283260583205210665246598210826316974012824860260418943319260875408169291819367548230084426091466458204363536274929507794187250417898151315185644790468268681051384162` = 17.96343372 | — | 1 | 17.560729 | counting | 0.4027 |
| 307 | `6191357540797576227185134217782976971894625481840059891498026605379078829776386664351461910468127746842413941577529359528152334391154601305228704212647492987394070791725786484083662276071258927831758373739387017432883119127253756995407410999648729297443325557665269481969714951827464436321531508301439947648659387244369915205395068531888860859211830987852815294314887814928725005572996000141719046652524603757/344361644524164984313423445279713779208459400268518290592859467412587548286306429506259775848620108078448479013845441997181091772682422857225836057751861175420307944065537917212109641955547116849253633256304248815043072231027075150802450740796660472485866384423636966819487395792642186381969177981405128969719994883966248167147531155265410328175990404127229364204567338765637984245592888773962016068834040090` = 17.97923096 | — | 1 | 17.594161 | counting | 0.3851 |
| 308 | `3599429824254181747030632150463/200000000000000000000000000000` = 17.99714912 | — | 1 | 17.61662 | counting | 0.3805 |
| 309 | 18 | grid | — | 17.648888 | counting | 0.3511 |
| 310 | 18 | grid | — | 17.680877 | counting | 0.3191 |
| 311 | 18 | grid | — | 17.712867 | counting | 0.2871 |
| 312 | 18 | grid | — | 17.744547 | counting | 0.2555 |
| 313 | 18 | grid | — | 17.776163 | counting | 0.2238 |
| 314 | 18 | grid | — | 17.8 | counting | 0.2 |
| 315 | 18 | grid | — | 17.824345 | counting | 0.1757 |
| 316 | 18 | grid | — | 17.855922 | counting | 0.1441 |
| 317 | 18 | grid | — | 17.887437 | counting | 0.1126 |
| 318 | 18 | grid | — | 17.918889 | counting | 0.0811 |

<!-- END GENERATED: frontier-open -->

**The solved cases, for contrast.**

<!-- BEGIN GENERATED: frontier-solved (devtools.render_research_tables) -->

| `n` | reported `s(n)` | reported basis | source | formal lane |
| --- | --- | --- | --- | --- |
| 1 | `1` | perfect square | classical | proved |
| 2 | `2` | counting | classical | proved |
| 3 | `2` | counting | classical | proved |
| 4 | `2` | perfect square | classical | proved |
| 5 | `2 + (1/2)√2` | unavoidable points | Frits Göbel (1979) | proved |
| 6 | `3` | unavoidable points | Michael Kearney, Peter Shiu (2002) | proved |
| 7 | `3` | counting | Said El Moumni (1999) | proved |
| 8 | `3` | counting | Said El Moumni (1999) | proved |
| 9 | `3` | perfect square | classical | proved |
| 10 | `3 + (1/2)√2` | unavoidable points | Walter Stromquist (2003) | proved |
| 11 | `3.87708359` | counting | Ahmed (2026) | proved |
| 12 | `4` | unavoidable points | Jatloe, Gurevitch, Lewis, Ahmed (2026) | proof audit pending |
| 13 | `4` | unavoidable points | Wolfram Bentz (2010) | proved |
| 14 | `4` | unavoidable points | Erich Friedman (2009) | proved |
| 15 | `4` | counting | Said El Moumni (1999) | proved |
| 16 | `4` | perfect square | classical | proved |
| 17 | `4.67553009` | counting | Overbeck (2026) | proof audit pending |
| 21 | `5` | counting | Evan Daniel (2026) | proved |
| 22 | `5` | unavoidable points | Wolfram Bentz (2016) | proved |
| 23 | `5` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 24 | `5` | unavoidable points | Erich Friedman (1999) | proved |
| 25 | `5` | perfect square | classical | proved |
| 32 | `6` | counting | Evan Daniel (2026) | proved |
| 33 | `6` | unavoidable points | Wolfram Bentz (2016) | proved |
| 34 | `6` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 35 | `6` | unavoidable points | Erich Friedman (1999) | proved |
| 36 | `6` | perfect square | classical | proved |
| 44 | `7` | counting | Khalili, Gharabaghi (2026) | proved |
| 45 | `7` | counting | Evan Daniel (2026) | proved |
| 46 | `7` | unavoidable points | Wolfram Bentz (2010) | proved |
| 47 | `7` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 48 | `7` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 49 | `7` | perfect square | classical | proved |
| 59 | `8` | counting | Hosono (2026) | proved |
| 60 | `8` | counting | Evan Daniel (2026) | proved |
| 61 | `8` | monotone | Evan Daniel (2026) | proved |
| 62 | `8` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 63 | `8` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 64 | `8` | perfect square | classical | proved |
| 76 | `9` | counting | Greff (2026) | proved |
| 77 | `9` | counting | Hosono (2026) | proved |
| 78 | `9` | counting | Evan Daniel (2026) | proved |
| 79 | `9` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 80 | `9` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 81 | `9` | perfect square | classical | proved |
| 95 | `10` | counting | Greff (2026) | proved |
| 96 | `10` | counting | Evan Daniel (2026) | proved |
| 97 | `10` | counting | Evan Daniel (2026) | proved |
| 98 | `10` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 99 | `10` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 100 | `10` | perfect square | classical | proved |
| 116 | `11` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 117 | `11` | counting | Evan Daniel (2026) | proof audit pending |
| 118 | `11` | counting | Evan Daniel (2026) | proved |
| 119 | `11` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 120 | `11` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 121 | `11` | perfect square | classical | proved |
| 139 | `12` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 140 | `12` | counting | Evan Daniel (2026) | proof audit pending |
| 141 | `12` | counting | Evan Daniel (2026) | proved |
| 142 | `12` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 143 | `12` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 144 | `12` | perfect square | classical | proved |
| 164 | `13` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 165 | `13` | counting | Evan Daniel (2026) | proof audit pending |
| 166 | `13` | counting | Evan Daniel (2026) | proved |
| 167 | `13` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 168 | `13` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 169 | `13` | perfect square | classical | proved |
| 191 | `14` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 192 | `14` | counting | Evan Daniel (2026) | proof audit pending |
| 193 | `14` | counting | Evan Daniel (2026) | proved |
| 194 | `14` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 195 | `14` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 196 | `14` | perfect square | classical | proved |
| 220 | `15` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 221 | `15` | counting | Evan Daniel (2026) | proof audit pending |
| 222 | `15` | counting | Evan Daniel (2026) | proved |
| 223 | `15` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 224 | `15` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 225 | `15` | perfect square | classical | proved |
| 251 | `16` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 252 | `16` | counting | Evan Daniel (2026) | proof audit pending |
| 253 | `16` | counting | Evan Daniel (2026) | proved |
| 254 | `16` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 255 | `16` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 256 | `16` | perfect square | classical | proved |
| 284 | `17` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 285 | `17` | counting | Evan Daniel (2026) | proof audit pending |
| 286 | `17` | counting | Evan Daniel (2026) | proved |
| 287 | `17` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 288 | `17` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 289 | `17` | perfect square | classical | proved |
| 319 | `18` | counting | Khalili, Gharabaghi (2026) | proof audit pending |
| 320 | `18` | counting | Evan Daniel (2026) | proof audit pending |
| 321 | `18` | counting | Evan Daniel (2026) | proved |
| 322 | `18` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 323 | `18` | Nagamochi | Hiroshi Nagamochi (2005) | proved |
| 324 | `18` | perfect square | classical | proved |

<!-- END GENERATED: frontier-solved -->

**What the table says.** Five things, none of them visible from the list of solved cases
alone.

1. **`n = 11` has the smallest gap of any case with a non-trivial record — but not the
   smallest gap outright.** At `0.0882` it is far ahead of the next such case, `n = 19`
   at `0.4215`, nearly five times wider.
   Three cases *do* have smaller gaps: `n = 97` (`0.0557`), `n = 78` (`0.0627`) and
   `n = 61` (`0.0718`), all still held by the trivial grid with Nagamochi’s bound nearly
   tight. An earlier hand-written version of this table claimed `n = 11` was the smallest
   outright; generating the data corrected it.
   Those three are `10² − 3`, `9² − 3` and `8² − 3` — **consecutive unproved members of
   the family `s(m² − 3) = m`**, which is proved exactly for `m = 3, 4, 5, 6, 7`. Their
   conjectured optima are integers, their gaps are the narrowest in the table, and they
   are essentially undiscussed.
   On this evidence they, not `n = 11`, are the most tractable unproved cases at
   `n ≤ 100`.
2. **Nagamochi’s bound is doing nearly all the work.** For 63 of the 65 open cases it is
   the best lower bound in print.
   Only `n = 11` and `n = 12` are governed by a bespoke argument — Stromquist’s — and
   that argument has never been extended.
   The lower-bound frontier is, almost everywhere, a *general* theorem that nobody has
   improved on in twenty years.
3. **`n = 12` is the worst-served small case.** Its best proved lower bound is
   Stromquist’s `s(11)` bound inherited by monotonicity; nothing specific to 12 has ever
   been proved, leaving a gap of `0.2111` against the trivial grid packing.
   Note the direction of implication: since 12 squares are easier to pack than 13, and
   `s(13) = 4` *is* proved, proving `s(12) = 4` is **strictly stronger** than the
   published Bentz result.
4. **Algebraic degree explodes immediately past 11.** `s(11)` is degree 8; `s(17)` is
   degree 18. Every *solved* case is degree ≤ 2. Whatever certifies these values will
   not be an unavoidable point set with coordinates built from unit distances.
5. **The grid is still the record for 31 of the 65 open cases**, in ranges where no
   tilted construction has ever been found to beat it.
   These are where a modern search program has the most obvious room to contribute — and
   also where a *proof* is most plausibly within reach of the existing technique,
   because the conjectured optimum is an **integer**.

Point 5 is the practical one: if the object is to prove something new rather than to
find something new, the targets are the open cases with integer conjectured optima, not
`n = 11`.

#### `n = 12` to `n = 16`: the next targets after 11

The five cases immediately above `n = 11` deserve separate treatment, because they are
where a realistic proof attempt would start and they are consistently skipped in
summaries that stop at “11 is the first open case.”

| `n` | best known | conjectured optimum | proved? | why it is interesting |
| --- | --- | --- | --- | --- |
| 12 | `4` (grid) | integer `4` | **open** | Strictly stronger than the proved `s(13) = 4`; no bespoke bound exists |
| 13 | `4` | integer `4` | **proved** — **[Bentz 2010]** | The template: an integer optimum reached by continuously varying families |
| 14 | `4` | integer `4` | **proved** — **[Friedman DS7]** | Almost-unavoidable sets plus a 5-case enumeration |
| 15 | `4` | integer `4` | **proved** — **[El Moumni 1999]**, **[Friedman DS7]** | Also covered by Nagamochi (`4² − 1`) |
| 16 | `4` | integer `4` | **proved** (perfect square) | Trivial |

The striking feature is that **`n = 12` is the only open case in this range**, it is
surrounded on both sides by proved values of exactly `4`, and its own optimum is
near-certainly `4` as well.
It is the closest thing this subject has to low-hanging fruit, and the reason it is
unpicked is instructive: 13 is *easier* to prove than 12, because a lower-bound argument
must exclude packings of `n` squares, and excluding 12 squares from a side-4 container
is a strictly stronger statement than excluding 13. The unavoidable-point method’s
difficulty scales with how *few* squares must be excluded, which inverts the usual
intuition that small `n` is easy.

For a computational proof effort, `n = 12` is therefore the recommended first target: an
integer optimum (so no high-degree algebraic threshold is needed, which is the specific
obstruction at `n = 11`), a container of modest size, and a result that would be the
first new proved value of `s(n)` since 2018.

### Catalogue of search strategies for finding packings (upper bounds)

Every entry in the record tables is a **construction**. No upper bound in this subject
has ever been obtained non-constructively: to show `s(n) ≤ a` somebody must exhibit a
packing. The strategies below are ordered roughly from human to machine, and the table
records which are known to have produced records.

<!-- BEGIN GENERATED: search-strategies (devtools.render_research_tables) -->

| # | Strategy | Family | Mechanism | Produced records? |
| --- | --- | --- | --- | --- |
| 1 | Axis-aligned grid | constructive | The `⌈√n⌉` trivial packing | Yes — optimal for perfect squares and the general `m²−1`, `m²−2` families; `m²−3` is proved only for `m = 3, 4, 5, 6, 7` |
| 2 | Hand geometric insight | constructive | Human construction, often on paper | Yes — Trump `n=11`, Göbel, Hämäläinen, Bidwell `n=17` |
| 3 | 45° tilted families | constructive | A block of squares rotated a half-turn diagonal | Yes — `n=5`, `n=10` |
| 4 | Diagonal strips of width `k` | constructive | A tilted band crossing the container, corners filled | Yes — Stenlund `n=66` (width-3 strip) |
| 5 | Strip + “L” augmentation | constructive | Extend a strip packing with an L-shaped border block | Yes — best known `n=83` from the `n=66` strip |
| 6 | Rational-slope tilts | constructive | Tilts at `arctan(p/q)` making contacts commensurate | Yes — e.g. `arctan(8/15)`, `arcsin((√7−1)/4)` for `n=18` |
| 7 | Composition / self-similarity | constructive | Combine copies of a smaller good packing | Yes — Ellsworth Dec 2025 joined two `s(50)` copies for `s = 13 + 4/7` |
| 8 | Parametric families for structured `n` | constructive | Formulas for `n = m²−k`, `n = m²−m`, `n(n−1)` | Yes — Arslanov et al. on `n(n−1)` |
| 9 | Asymptotic border constructions | constructive | Tilt squares near the boundary to absorb fractional waste | Yes — Erdős–Graham and successors, asymptotic only |
| 10 | Simulated annealing | stochastic search | Stochastic perturbation with a cooling schedule | Yes — the current workhorse. Schadt’s program; Ellsworth’s modified version. The qualification the record-holders supply themselves: the `n = 55` provenance comment says that without special modifications the annealer almost always gets stuck just above the trivial size, and that record was found from a cherry-picked state produced by a reimplementation of entry 11 rather than from randomness. Nothing in the surveyed literature makes the cooling schedule the interesting variable — Johnson et al.'s Observations 4 and 5 found no schedule worth having, while their Observation 6 and Part II’s 91-versus-89-colour result both moved on the neighbourhood alone. |
| 11 | Billiard / inflation | stochastic search | Grow squares to a jammed state, perturb, repeat | Yes — Gensane–Ryckelynck (`n = 29, 37`; alternative `n = 18`), and the `n = 29` record stood from 2004 to December 2025. It is not an annealer: the acceptance rule is strictly greedy and there is no temperature. The “perturb” in the mechanism above is the load-bearing step and is specific — a *simultaneous* displacement of every object at once, which is what walks the search along a path of solid configurations to a genuine local optimum. Gensane’s open companion paper on spheres in a cube states all four procedures verbatim and reports that plain billiards suffices in two dimensions while perturbation is indispensable in three; a freely rotating square in the plane also has three degrees of freedom. `sqsearch` has the single-object moves and not this one. |
| 12 | Basin hopping / multistart | stochastic search | Many random starts into local optimisation | Standard in packing generally, and better evidenced on circles than the tidy story suggests. Addis, Locatelli and Schoen built monotonic basin hopping on a conjectured funnelling landscape and improved 32 instances at `n <= 130`; Grosso et al. then counted why plain multistart is the wrong shape, finding roughly 16,000 distinct local minimisers by `n = 40` out of 50,000 random-start local searches, and swept the perturbation magnitude to a sharp optimum at 0.8. What no source establishes is that it beats annealing: Ye, Huang and Lü’s Table 3 has population basin hopping losing every non-tie on the 30 contest instances while the annealer tied 7 and won 3. |
| 13 | Nonlinear programming | stochastic search | Continuous variables with pairwise non-overlap constraints | Standard; scales poorly with `n` |
| 14 | SAT / constraint programming | stochastic search | Reduce feasibility at a fixed side to a Boolean or CP instance | Used for 2D orthogonal packing; awkward under free rotation |
| 15 | Branch and bound over contact classes | stochastic search | Enumerate combinatorial structures, optimise within each | Used in exact cutting-and-packing |
| 16 | Genetic / evolutionary search | stochastic search | Population methods over configurations | Used in the wider packing literature. The nearest first-party application to this problem is a learned policy rather than a population: Sam Burns’s Squarl (August 2026) trains a graph-transformer policy by REINFORCE over contact-group actions on 17 squares with a CUDA wall-pressure polisher, reached a near-record basin at 4.677648 (eleven axis-aligned squares and six at one tilt of 39.6319 degrees, a topology the author reports as distinct from Bidwell’s) from four separate searches, and did not beat Bidwell’s 4.675530 in its final nine-hour run; the arrangement is retained, its contact graph not reconstructed here. |
| 17 | Exact algebraic refinement | exact refinement | Fix the contact graph, solve the polynomial system | Used in the field to derive algebraic records and now exercised in this repository’s exact lift and promotion cases. A reported exact side still does not supply an exact pose or a solvable contact system. |
| 18 | Rigidity-guided enumeration | exact refinement | Enumerate rigid contact graphs, then solve each | Standard in sphere/disk packing; the natural analogue here |
| 19 | Interval-verified local optima | exact refinement | Certify a local optimum with interval arithmetic | Used for circle packing; not seen applied to `s(11)` |
| 20 | Catalogue-driven record chasing | workflow | Human-computer loop against a public record table | Yes — how the tables actually advance |
| 21 | Replica exchange over a pressure ladder | stochastic search | Many parallel chains at different inflation pressures, swapping configurations between neighbouring levels | Not here, but it is the annealing-family method currently setting packing records on the sibling problem, which is why it is catalogued separately from entry 10. Hard particles are athermal, so raising the temperature exchanges nothing; the parameter worth exchanging is the pressure (Odriozola, J. Chem. Phys. 131:144107, 2009). Basurto, Gurin, Specht and Odriozola (J. Chem. Phys. 161(4):044110, 2024) ran hard disks in a circular cavity at N = 300 to 720 and identified 108 novel maximal packings, some beating the existing configuration by more than 0.001 in packing fraction, with Packomania’s maintainer as a coauthor; a 2026 out-of-equilibrium successor (Comput. Phys. Commun. 320:109990) reports new records to N <= 1000. Never pointed at squares in a square. It is a shorter step from the current record engine than it looks: Ellsworth’s 65,536 GPU threads are already independent replicas without the exchange. Both 2024 and 2026 papers are unretrieved, so the replica count, the ladder spacing and the cost per record are not in hand. |
| 22 | Thresholding search / threshold accepting | stochastic search | Accept any move no worse than a decaying threshold; no temperature and no Metropolis exponential | Not here. On equal circles and spheres, Lai, Hao, Xiao and Glover’s perturbation-based thresholding search improved 156 best-known circle results for 2 <= n <= 400 and 66 best-known sphere results. Its measurement is the reason this entry is catalogued at all: with the acceptance rule held fixed, changing only the perturbation operator moved the success rate over 100 runs from 0% to 100% on one sphere instance and reversed that on one circle instance, which is the sharpest published evidence that the acceptance rule is not what separates these methods. TAMSASS-PECS had earlier reported forty new equal-circles-in-a-square results on the same acceptance rule. Never applied to squares in a square. |
| 23 | Lubachevsky-Stillinger inflation and event-driven molecular dynamics | stochastic search | Grow particles among elastic collisions, event by event, until the collision rate diverges and the system jams | Not here, and the 2026-09-09 simulation survey concludes it cannot be. It is catalogued separately from entry 11 because conflating the two is the error that makes it look available: Gensane and Ryckelynck’s inflation FACTOR for two rotated squares is closed form (their Proposition 1), while the COLLISION TIME under rotation is not. Klement, Lee, Anderson and Engel (arXiv:2104.06829) state that event-driven dynamics for anisotropic particles requires solving collision equations involving trigonometric functions, solvable “only … numerically by iteration with approximations and … necessarily slow”; the only non-spherical generalisation (Donev, Torquato and Stillinger 2005) restricts itself to shapes with continuously differentiable overlap potentials; and Jiao, Stillinger and Torquato could not run the superdisk family into the square limit for numerical reasons. Torquato and Stillinger’s review adds the decisive two-dimensional fact: the protocol “typically yields a highly crystalline collectively jammed packing in two dimensions”, which for congruent squares is the trivial grid. Published growth rates run 1e-2 down to 1e-9 with jamming declared at reduced pressure above 1e12. The one square case that works is the non-rotating one, which is the trivial packing. |
| 24 | Adaptive shrinking cell | stochastic search | Make the container a degree of freedom, so a trial move can strain or shrink it, with overlap forbidden by an exact separating-axis test and the shrink rejected when it collides | Not here, and never run on congruent squares: Torquato and Jiao exclude the cube as “the only Platonic solid that tiles space”, and Maher, Stillinger and Torquato simulate rhombi only at intermediate angles, recording maximal density 1 for the whole family. That degeneracy is the periodic formulation’s, not the mechanism’s. The mechanism is the one Torquato and Jiao name as load-bearing in their own words: the cell strain “corresponds to non-trivial collective motions of the particle centroids … It is this collective motion that enables the algorithm to explore the configuration space more efficiently”, which is exactly the defect exp-201 measured here seventeen years later. Its two-dimensional protocol is fully published: acceptance-ratio target 50 percent, strictly downhill strain, compression schedules of 1000, 100 and 10 trial moves per particle, termination when density gains fall below 1e-10 over 100 strain steps, and a contact pass to 6e-10 of the characteristic length for shapes with flat edges, excluding rattlers. Its linear-programming form beat Lubachevsky-Stillinger at matched density from 1.5 hours to 10 minutes in three dimensions and 193.5 hours to 8.3 hours in six, reaching the densest known in dimensions two to six where the inflation runs reached it only in two and three. One bounded-container adaptation exists, for spheres in a cylinder, and it adds the wall as one more linear inequality. |
| 25 | Constraint projection (divide and concur, relaxed-reflect-reflect) | stochastic search | Resolve overlap by projecting bodies apart and iterating, with reflections rather than plain alternation so the iteration does not stall at a consistent-but-infeasible point | Not here, and it is the 2026-09-09 survey’s first-ranked candidate. It is the only mechanism in either survey with a published cold, whole-benchmark result on the sibling problem: Gravel and Elser ran divide and concur on n equal disks in a unit square for every n from 2 to 200, up to 400 random starts each, using “No information about the known packings … apart from their densities”, and reached the best known within 1e-9 on 143 of 197 values while BEATING it on 38, the smallest at n = 91. The same framework with the cell parameters folded into the configuration space produced new densest packings of tetrahedra and of four-dimensional simplices, so it also works on non-spherical bodies. Kallus’s 2011 thesis specifies the convex-polytope non-overlap projection the square case needs; at d = 2 with eight vertices across a pair it is trivially cheap. Published settings: the RRR map with beta = 0.5 for nonconvex constraints, metric update rate 1e-3, success at a normalised error below 1e-4, and an m-monotone restart rule that also measures per-instance difficulty. The two halves, a bounded round container on the disk side and unbounded periodic polytopes on the shape side, have never been joined; squares in a square sits between them. The graphics form of the same idea, position-based dynamics, has never been used as a packing optimiser at all: the arXiv query returns zero. |
| 26 | Non-smooth contact dynamics | stochastic search | Perfectly rigid bodies under the Signorini graph and the Coulomb cone, stepped implicitly, solved by Gauss-Seidel sweeps over the contact list | Not here, and the 2026-09-09 survey judges it a dead end for search while keeping one job for it. Three reasons it cannot be the searcher. It has never been used as one: an OpenAlex sweep for contact dynamics with densest packing and optimisation returns seven records, none of them a packing-optimisation paper, and the nearest variant, which couples a periodic cell to an external pressure, produces random close packings whose density is INSENSITIVE to every dial it exposes. Its non-penetration is exact in the contact law and approximate in the discrete gap, which the container’s measured 3.7e-33 slack ceiling here disqualifies. And its force field is indeterminate at exactly edge-to-edge polygon contact, which Dubois, Acary and Jean name explicitly and which is every interior contact at the trivial grid. The job it keeps is the necessary-condition test: load a retained best-known packing, run the law with no target, and check the four fully immobile non-grid records hold still while the other thirty move only the squares the translation-escape screen already lists. The only rigid complementarity solver with 2D convex polygons as a first-class primitive is LMGC90, whose public repository declares no licence. |
| 27 | Continuation on a smoothed overlap penalty | stochastic search | Replace the non-smooth overlap by a smooth surrogate, minimise it with a gradient or quasi-Newton method, then sharpen the surrogate and re-minimise from the previous solution | Not here. Nurmela and Ostergard’s equal-circles-in-a-square engine is the cleanest instance and every part of it is published: energy (lambda / d^2)^m, a sin reparameterisation that removes the container constraint rather than penalising it, steepest descent with a Goldstein-Armijo line search then a modified Newton method, m started between 10 and 100 and DOUBLED per level to about 1e6 (1e50 in some cases), lambda reset each level to the square of the shortest distance, and at least 50 random starts per n. It produced 21 new best-known packings over 21 <= n <= 50, and the 1999 exhaustive proof later confirmed its answers were optimal at every n from 21 to 27. More and Wu give the alternative schedule shape, a LINEAR ramp of a Gaussian smoothing radius to zero over 10 to 20 levels, and the measured comparison: continuation succeeded on every problem where multistart failed at the two largest sizes. The obstruction for squares is that every record-quality disk potential is a function of one scalar per pair and a rotating square has no such scalar. The alternative to smoothing is to remove the maximum EXACTLY, by making each pair’s separating-line angle a continuous variable, which is exact for convex pieces and admits free rotation (Peralta, Andretta and Oliveira 2018) - the continuous version of what Squarl and exp-006 both do discretely. |
| 28 | Differentiable simulation as an optimiser | stochastic search | Differentiate through a physics or geometry simulator and descend on the resulting gradient | Not here, and the 2026-09-09 survey judges it a dead end on measurements rather than on argument. Suh, Simchowitz, Zhang, Tedrake and Zhang prove the first-order estimator is biased wherever the dynamics are discontinuous and, worse, biased with LOW empirical variance, so the usual diagnostic does not detect it; their geometric-discontinuity example is a ball against a rectangular wall. Zhong, Han and Brikis measured two independent position-based implementations returning a position gradient of 0.0000 and -0.0020 where the analytic answer is -1.0000, because the projection that resolves interpenetration destroys the dependence on the initial condition, which rules out the obvious hybrid with entry 25. The one differentiable PACKING system found (Gupta and Raman 2026) computes overlap on axis-aligned bounding boxes: two unit squares tilted 45 degrees have bounding boxes of side sqrt(2), so the surrogate would hold them about 41 percent too far apart, and every interesting record here uses tilted squares. This repository has its own version of the same finding: exp-006 measured a kink at the n = 11 optimum where Powell and Nelder-Mead both lost to plain descent. |

<!-- END GENERATED: search-strategies -->

**On strategy 17, exact algebraic refinement.** This is the step that turns a numerical
packing into a theorem-shaped object, and it is how the degree-8 polynomial for `n = 11`
exists at all. Once a numerical search has converged, the *combinatorial* structure is
read off: which square touches which, and along which edge.
Each contact becomes a polynomial equation in the positions and tilt angles.
If the configuration is **rigid**, the resulting system is zero-dimensional, and
eliminating variables (classically by resultants, in modern practice by a Gröbner basis)
yields a univariate polynomial whose relevant root is the exact side length.
For Trump’s packing that eliminant is the irreducible degree-8 polynomial recorded
above. Note what this gives and does not give: an *exact* value for that contact class,
and no information whatsoever about other contact classes.

**On strategy 10, simulated annealing.** The record tables are, in practice, maintained
by annealing. The activity is current and competitive: David Ellsworth found
`s(131) = 11.95654869347733` in January 2026 using a modified version of Thomas Schadt’s
simulated annealing program, starting from a packing Károly Hajba found in November
2024; `s(156)` was improved by Arslanov, Mustafin and Shangitbayev (2019), then by
Ellsworth (Dec 2024), then Cantrell (Mar 2025), then Ellsworth again (Jan 2026).
Best-known packings are catalogued to `n = 324`.

**The significance for `n = 11`.** Strategies 10, 11, 12 and 13 have all been pointed at
this case, and none has beaten a configuration found by hand in 1979 and refined on a
pocket calculator. That is about as strong as purely empirical evidence gets.
It is also, by construction, evidence that cannot become a proof: a search that fails to
find something better has certified nothing.

### Catalogue of proof strategies for bounds

Lower bounds are where the mathematics lives, and the inventory is strikingly short.
Almost every proved value of `s(n)` rests on one idea — unavoidable point sets — with
successive papers refining rather than replacing it.

<!-- BEGIN GENERATED: proof-strategies (devtools.render_research_tables) -->

| # | Strategy | Family | Mechanism | Used on this problem? |
| --- | --- | --- | --- | --- |
| 1 | Area counting | elementary | `s(n) ≥ √n` | Yes — trivially, never tight for non-squares |
| 2 | Unavoidable point sets | unavoidable points | Place `n−1` points every unit square must hit; pigeonhole | Yes — Göbel 1979 is the integral precursor; the method is the workhorse for nearly every proved case |
| 3 | Nonavoidance lemmas | unavoidable points | Geometric sublemmas certifying a set is unavoidable | Yes — Friedman’s Lemmas 1–3; Stromquist’s 1–6 |
| 4 | The “box” relaxation | unavoidable points | Use squares of side strictly `>1` so conditions are open | Yes — Stromquist’s framing device |
| 5 | Duality / lattice rotation | unavoidable points | Rotate the unavoidable lattice a quarter turn; colour argument | Yes — Kearney–Shiu combine two unavoidable lattices in a dual counting argument for `s(6) = s(7) = 3` |
| 6 | “Almost unavoidable” sets + forcing | unavoidable points | Force squares into positions, then derive further points | Yes — Friedman, for the harder `n = 7, 14` |
| 7 | Continuously varying families | unavoidable points | Replace a fixed point set by a parametrised family | Yes — Bentz 2016, for `s(22)=5`, `s(33)=6` |
| 8 | Generalised unavoidable points | unavoidable points | Assign nonnegative scores to points, segments, and area so every unit square consumes more than one unit | Yes — Nagamochi 2005, including `s(m²−1) = s(m²−2) = m`. Corrected 2 October 2026: his Lemma 1 is false, so that proof is incomplete; Karakuş 2026 proves `s(m²−1) = m` again by a strip measure, and chelokot’s Lean compensation proof, replayed here, proves `s(m²−2) = m` |
| 9 | Restricted-orientation analysis | unavoidable points | Prove a bound for a *subclass* of packings | Yes — Stromquist Thm 3 (0°/45°), settling Gardner |
| 10 | Exhaustive case analysis | unavoidable points | Enumerate combinatorial configurations | Yes — inside most of the above |
| 11 | Symmetry reduction | unavoidable points | Quotient the search by the container’s symmetry group | Yes — standard within case analyses |
| 12 | Area-charging / measure arguments | asymptotic | Assign waste to regions and integrate | Yes — but asymptotically (Roth–Vaughan) |
| 13 | Analytic number theory | asymptotic | Bound waste via `√(x − ⌊x⌋)` behaviour | Yes — Roth–Vaughan, asymptotic only |
| 14 | “Good square” reduction | asymptotic | Show near-axis-aligned squares suffice asymptotically | Yes — asymptotic only (arXiv:2504.09489) |
| 15 | Interval arithmetic + branch and bound | modern machinery | Rigorously exclude all configurations numerically | Yes for circles (n≤33); yes for unit squares with rotation but only n=3 |
| 16 | SOS / Positivstellensatz certificates | modern machinery | Certify semialgebraic infeasibility via SDP | No application to `s(n)` was found in the retrieved corpus |
| 17 | Global pose-space LP/SDP relaxations with dual certificates | modern machinery | Bound the full packing-feasibility problem via a relaxation’s dual solution | No global pose-space application to `s(n)` was found; the fractional hitting LP is strategy 22 |
| 18 | Machine-checked formal proof | modern machinery | Verify a case analysis in Lean/HOL Light/Isabelle | No machine-checked `s(n)` theorem is on record. The nearest thing is anabologyco-maker’s August 2026 Lean 4 layer over its `s(17) >= 4.5705` weighted certificate: `native_decide` theorems replay the finite checks (certificate arithmetic and D4 symmetry, the two endpoint audits, and all 148,937 orientation cells), so the trust base is the Lean kernel plus its compiler rather than the C++ and Python checkers; the event-completeness layer and the measure argument are not formalized, and the bound is source-backed here. Adjacent precedents remain Flyspeck (2014) and sphere packing in dimension 8 (Feb 2026). Not applied to any first-party certificate; T-019’s finite checks are the natural first target. |
| 19 | Electrical-network / Kirchhoff methods | dissection tradition | Linear circuit laws on a dissection graph | Not applicable — see below |
| 20 | Graph encodings of dissections (c-nets) | dissection tradition | Enumerate planar graphs of a tiling | Not applicable — dissection-only |
| 21 | Transversal / hitting-set theory | transversal and wider | `τ ≥ ν`; bound the piercing number | Applied explicitly by Bašić–Slivková (2018), who study the piercing number of all unit-square poses in a square, connect it to s(n), and derive a specialized n=61 lower bound. Classical unavoidable-point proofs are the integral special case, and the strongest integral instances on record are the August 2026 GitHub certificates for n = 17: sixteen rational points made strictly unavoidable by an exact pose-space subdivision with pure-integer checkers (Mira 4.450837 and 4.468292, Fort 4.456575). Mira’s 4.468292 certificate adds a strict triangle-piercing leaf: a unit square whose centre lies strictly inside a triangle with all sides shorter than one contains a vertex in its interior, an orientation-free discharge that the classical triangle lemma of Stromquist’s tradition supplies. Brandwijk’s 89/20 capsule (July 2026) and this repository’s green17 set (4.426213) are the same family. |
| 22 | Fractional transversals and LP duality | transversal and wider | Relax piercing to an LP; use the dual fractional packing | Integral unavoidable points, Kearney--Shiu’s dual counting, Nagamochi’s scored point/segment/area resources, and Bentz’s resource-starvation framing form the older lineage. Burns’s August 2026 n=17 note gives the pure-atomic, exact-rational direction-net architecture; Massaccesi uses LP to generate fixed weights. The repository replays that certificate as T-015, supplies a reusable generator, and retains first-party instances T-017 through T-020 at n = 11, 12, 17--21. Their finite coverage decisions are checked both by exact event-cell sweeps and by a method-distinct interval branch-and-bound. The certificates are new instances of an established fractional-cover principle, not a new principle. anabologyco-maker’s August 2026 candidate at `9141/2000 = 4.5705` decides the same kind of measure another way: no shrunken square and no direction net, but an exact partition of the orientation interval by the 1,344,862 event polynomials of the arrangement (an exact Bernstein prefilter, then Sturm chains) into 148,937 open cells, each audited at one exact rational tangent with the true closed unit square, plus the two endpoints. That removes the containment loss and the `5B` ceiling of the shrink reduction, and lets atoms sit exactly one unit from the walls, which this repository’s sweep cannot reach; its decisive stages are source-backed here. |
| 23 | Integrality-gap bounds (Wegner-type) | transversal and wider | Bound `τ/ν` for families of squares | Bounds exist for squares [Caoduro–Sebő]; no connection to `s(n)` was found in the retrieved corpus |
| 24 | Gallai- and Helly-type theorems | transversal and wider | Structural results forcing small transversals | No application to `s(n)` was found in the retrieved corpus |
| 25 | Delsarte/Cohn–Elkies LP bounds | transversal and wider | Auxiliary functions certifying density bounds | Powerful for lattice sphere packing; no bounded-container `s(n)` analogue was found in the retrieved corpus |
| 26 | SDP hierarchies (Lasserre/de Laat et al.) | transversal and wider | Strengthen LP bounds via moment relaxations | Applied to packing density (arXiv:2001.00256, arXiv:1308.4893); no bounded-container `s(n)` analogue was found in the retrieved corpus |
| 27 | Compactness / limit arguments | transversal and wider | Guarantee the optimum is attained; justify the box device | Yes — foundationally [Martin 2000] |
| 28 | Discharging | transversal and wider | Assign and redistribute local charges | Used in combinatorial geometry; no `s(n)` application was found in the retrieved corpus |
| 29 | Probabilistic method | transversal and wider | Random constructions or averaging | No exact small-`n` application was found in the retrieved corpus |
| 30 | Chromatic / clique-ratio arguments | transversal and wider | Bound `χ/ω` for square intersection graphs | Adjacent [Caoduro–Sebő]; the retrieved result is not a bound on `s(n)` |

<!-- END GENERATED: proof-strategies -->

**The shape of the inventory.** Strategies 2–11 are one family: place points, prove they
are unavoidable, count.
Strategies 12–14 are a separate family that only speaks asymptotically.
Strategies 15–18 are general-purpose modern machinery, of which only 15 has been aimed
at rotating unit squares at all (reaching `n = 3`). Strategies 19–20 belong to a
different problem entirely.
Strategies 21–30 are the wider packing-and-covering toolkit; 21 is the same idea the
field already uses, under a name that connects it to a literature it has never drawn on
— see
[The transversal reformulation](#the-transversal-reformulation-what-the-unavoidable-points-method-really-is).

That is the honest state of the field: one technique does nearly all the work, and it
has not moved on `n = 11` since 2003.

**Why elimination succeeds on the construction but cannot attack the problem.** This is
the sharpest structural point in the catalogue, and it explains an apparent paradox: the
exact value of Trump’s packing falls out of *two* equations, yet the problem is
intractable.

The resolution is that elimination operates **after** the combinatorial structure is
fixed. Trump’s configuration has a known contact graph; imposing it collapses the
configuration space to two free parameters (`s` and `a`), and eliminating one gives a
degree-8 univariate polynomial.
Cheap.

A *proof* must instead quantify over **every** contact structure — including ones nobody
has drawn. Attacking that directly means deciding a semialgebraic formula over the full
configuration space: for eleven squares that is `11 × 3 = 33` variables (a centre and an
angle each) plus the container side, so **34 variables**, under a disjunctive
non-overlap condition for each of the 55 pairs.
Cylindrical algebraic decomposition, the general decision procedure for such formulas,
is **doubly exponential in the number of variables** in the worst case.
At 34 variables that is not a large computation; it is an impossible one.

This is the same wall from a different direction as the `n = 3` ceiling on rigorous
interval methods. Fixing the combinatorics makes the algebra trivial; quantifying over
the combinatorics makes it astronomical.
Every viable proof strategy in this subject is therefore a way of **partitioning the
combinatorial possibilities cheaply** — which is exactly what unavoidable point sets do,
and exactly why the field has one technique.

**Rigidity theory offers the closest structural handle.** In the disk-packing
literature, the space of packings with a *fixed* contact graph is known to be a smooth
manifold (via the Cauchy–Alexandrov stress lemma), and generic-radius packings of `n`
disks admit at most `2n − 3` contacts.
Analogous counting for tilted unit squares would bound how many contact structures are
even candidates for rigidity, which is the natural way to make the combinatorial
enumeration finite and small.
No such enumeration for squares was found.

**Strategy 18 is newly credible.** Formal verification of major packing theorems has
gone from heroic to routine within a decade:

- **Flyspeck (2014)** — Hales and collaborators completed a computer-verified formal
  proof of the **Kepler conjecture** on densest sphere packing in three dimensions,
  using HOL Light and Isabelle, after roughly a decade of effort.
- **Dimension 8 (February 2026)** — a project launched in March 2024 by Hariharan and
  Viazovska formally verified in **Lean** that the `E₈` lattice packing is optimal, with
  the final stages completed by an autoformalization model (arXiv:2604.23468).

Both are packing optimality results with heavy case analysis and interval arithmetic —
structurally the same kind of object an `s(11)` proof would be.
The caveat as first written here was that **formalisation only verifies a proof that
already exists** — neither project discovered its theorem.
That remains true of *those* projects and is **no longer true in general**: AlphaProof
Nexus (arXiv:2605.22763, May 2026) resolved 9 of 353 open Erdős problems and 44 of 492
open OEIS conjectures autonomously, at a few hundred dollars each, by pairing a frontier
model with the Lean compiler in a loop.
The correction matters less than it sounds for `s(11)` specifically — those problems had
short proofs once found — but formal proof search is now a *search* method with a
correctness guarantee attached, not only a transcription method.

For `s(11)` there is still no candidate proof to formalise, so this strategy remains
downstream of a gap nobody has closed.
What *is* available today is the other direction: the **upper bound** is a finite
algebraic statement and could be formalised now, which would be the first formal theorem
about `s(n)` for any non-trivial `n`. See
[Lean for Square-Packing Proofs and Validation](research-2026-08-22-lean-for-packing-proofs-and-validation.md)
for what is reachable when, and for the certificate pattern that makes a result
verifiable by a third party who does not trust our code.

**Strategy 15, revised.** An earlier draft of this document called rigorous interval
branch-and-bound “the most plausible untried line of attack.”
That assessment was wrong, and the correction is the most useful calibration in this
research.

The technique is not untried — it is *developed*, and its ceiling for rotating squares
is brutally low.

- **For circles**, it is mature.
  Markót and collaborators produced computer-assisted optimality proofs for the densest
  packings of equal circles in a square at `n = 28, 29, 30` (roughly 53, 50 and 21 CPU
  hours respectively) and later `n = 31, 32, 33`, using interval branch-and-bound with
  dedicated acceleration.
- **For unit squares with free rotation**, the state of the art is Montanher, Neumaier,
  Markót, Domes and Schichl, “Rigorous packing of unit squares into a circle” (*J.
  Global Optim.*, 2018). They use an interval branch-and-bound framework with
  forward-backward constraint propagation, implemented in C++ over the Filib++ and Moore
  interval libraries. Rotation is handled by giving each square an angle `θ ∈ [0, π/2)`
  and fixing `θ₁ = 0` without loss of generality.
  Non-overlap is handled by a **sentinels** method: nine designated points per square
  are checked for penetration into other squares, reducing the pairwise condition to
  nine non-smooth function evaluations.
- **They rigorously solved `n = 3`.** The result is
  `r₃ ∈ [1.288470508005₄₇, 1.288470508005₅₃]`, obtained on an ordinary laptop.
  They state the method generalises to any number of squares, but the published rigorous
  frontier for *rotating* unit squares is three.

The gap between `n = 3` and `n = 11` is the entire point.
Rotation costs an extra continuous dimension per square *and* turns non-overlap from one
smooth inequality (circles) into a disjunctive condition, and the configuration space
grows accordingly. Eleven squares is not a modest extrapolation from three; it is eight
additional rotational degrees of freedom on top of sixteen positional ones.

So the honest assessment is the reverse of the earlier one: this is the most *developed*
of the modern approaches, it has been aimed at rotating unit squares, and it currently
falls short of `n = 11` by a very large margin.
That makes it a benchmark for how hard rigorous certification of `s(11)` would be,
rather than a promising shortcut.

### The transversal reformulation: what the unavoidable-points method really is

One observation reframes the entire lower-bound literature, and it does not appear to be
made explicitly in the packing sources surveyed here.

**An unavoidable point set is a transversal.** In geometric combinatorics, given a
family `F` of sets, a *transversal* (equivalently a *piercing set* or *hitting set*) is
a set of points meeting every member of `F`. Its minimum size is the **piercing number**
`τ(F)`. The maximum number of pairwise disjoint members is the **packing number**
`ν(F)`. Trivially `τ ≥ ν` [Caoduro–Sebő 2024].

Now take `F` to be the family of *all* unit squares (at all positions and all angles)
contained in a container square `S` of side `a`. Then:

- A set of points that every unit square in `S` must contain is precisely a
  **transversal of `F`**.
- Friedman’s and Stromquist’s “unavoidable set of `n−1` points” is exactly a transversal
  of size `n−1`, witnessing `τ(F) ≤ n−1`.
- The pigeonhole step — `n` disjoint squares would force two to share a point — is
  precisely the inequality `ν(F) ≤ τ(F) ≤ n−1`, hence `ν(F) < n`, hence `s(n) > a`.

So every lower-bound proof in this subject is a **`τ`-upper-bound certificate**, and
`s(n) > a` is the statement `ν < n` for the container of side `a`. The method is not
merely *like* a hitting-set argument; it is one.

**Why the reframing is worth making.** Geometric transversal theory is a substantial
field with its own machinery and its own open problems, and it has apparently never been
pointed at computing `s(n)`:

- **Gallai’s theorem**: for intervals on the line, `τ = ν` exactly.
  The plane is where the gap opens.
- **Wegner’s conjecture (1965)**: for finite families of axis-parallel rectangles,
  `τ ≤ 2ν − 1`. The best general upper bound is `τ = O(ν·(log log ν)²)`
  [Correa–Feuilloley–Pérez-Lantero–Soto].
- **Wegner’s conjecture is false** [Counterexamples 2026]: an explicit triangle-free
  family of 64 rectangles has `ν = 16` and `τ ≥ 32`, and the constant 2 itself fails —
  the LP integrality gap can approach `5/2`, giving `τ ≥ (5/2 − ε)ν`. **Crucially, the
  counterexamples are rectangles; the paper says nothing about squares**, so the square
  case remains open.
- **For squares specifically**, Caoduro and Sebő prove `τ/ν ≤ 6` for unit squares under
  *arbitrary rotation* — the first non-trivial bound for unconstrained orientations —
  and `≤ 10` for varying sizes, with constructions attaining 3 and 4. For axis-parallel
  unit squares the supremum of `τ/ν` is known only to lie in `[3/2, 2]`.

**The catch, stated honestly.** These `τ/ν` results concern *finite* families of squares
given in advance, whereas the packing problem needs the *infinite* family of all unit
squares placeable in `S`. The quantities are not interchangeable, and a `τ/ν` ratio
bound does not directly yield an `s(n)` bound.
What the reframing supplies is not an immediate theorem but a **vocabulary and a body of
technique** — LP relaxations of hitting set, integrality gaps, Helly- and Gallai-type
results, fractional transversals — that the `s(n)` literature has developed
independently and in isolation, one unavoidable point set at a time.

**And the field is already halfway there without saying so.** The resource-starvation
progression above — points worth 1, then sliding points, then *line segments measured by
intersection length* **[Bentz 2010]**, then a combined system of **weighted** points,
segments and a rectangular *area*, then continuously varying families **[Bentz 2016]** —
is precisely a drift from integral transversals toward **fractional, measure-valued**
ones. A system of *weighted* points is a fractional transversal in the most literal
sense: it assigns each point a value in `[0,1]` and requires the total collected by any
box to reach a threshold, which is exactly the LP relaxation `τ*` of the hitting-set
problem. Bentz’s Corollary 7, requiring a minimum total intersection *length* of
`2√2 − 2` rather than a point hit, is a fractional certificate in all but name.
That the field arrived there independently, without the transversal vocabulary, is
suggestive: `τ*` (fractional piercing) is an LP whose dual is a fractional packing, and
LP duality is exactly the kind of certificate this literature currently lacks and keeps
re-deriving by hand.

Whether anything crosses over is untested.
We flag it as the most interesting *conceptual* gap found in this research, distinct
from the most promising *computational* one.

**Where to start, concretely.** The entry points into that literature, for anyone who
wants to test the crossover rather than admire it, are: the **fractional Helly**
theorems and their `(p, q)` consequences; the **Alon–Kleitman** bounded-`τ*/ν`
machinery, which is the canonical route from a fractional transversal bound to an
integral one for families with Helly-type structure; and the LP-duality pairing of `τ*`
with fractional packing, which is the exact certificate shape **[Bentz 2010]**'s
Corollary 7 and **[Bentz 2016]**'s continuously varying families keep re-deriving by
hand.
The obstacle to a direct import is stated above and is real — those results concern
finite families given in advance, and `s(n)` needs the infinite family of all placeable
unit squares — but the infinite family here is *parametrised by a compact
three-manifold* `(x, y, θ)`, which is exactly the setting in which fractional Helly
arguments are usually made to work.

### A foundational point usually skipped: is `s(n)` attained?

Nearly every source writes `s(n)` as “the side of the smallest square into which `n`
unit squares can be packed”, presupposing a minimum rather than an infimum.
The presupposition is correct but not quite free.

The configuration space is compact — `n` centres range over a closed bounded region and
`n` angles over a circle — and the non-overlap condition is closed, so a limit of valid
packings is a valid packing and the infimum is attained.
Compactness results of exactly this type are established in general form by
[Martin 2000], who shows that “for every `ε`” packing statements are equivalent to their
exact counterparts: if a collection packs into every `(1+ε)`-expansion of a compact set,
it packs into the set itself.

This is also the technical reason Stromquist’s **box** device is legitimate.
Defining a box as the interior of a square of side *strictly* greater than 1, and
proving that `n` boxes cannot fit in a container of side exactly `a`, yields `s(n) ≥ a`
precisely because of the limiting argument: were `s(n) < a`, one could inflate a
witnessing packing slightly and obtain `n` boxes in the container.
The device converts closed conditions into open ones, which is what makes the
nonavoidance lemmas usable, and compactness is what makes the conversion sound.

### Computational attacks

**[Gensane–Ryckelynck 2005]** — “Improved Dense Packings of Congruent Squares in a
Square,” *Discrete & Computational Geometry* **34** (2005) 97–109. **Retrieved and read
in full** (Springer serves the PDF openly; an earlier pass of this research recorded it
as paywalled, which was wrong — see [Methodology](#methodology)). They link `sₙ` to the
supremum of the maximal **inflation** `ω(C)` over admissible configurations `C`, and
derive from its properties an algorithm analogous to the *billiard* methods used for
packing congruent disks or spheres in a bounded domain: configurations are perturbed and
inflated until they jam.

**What they actually did at `n = 11`, from the paper itself.** This is the origin of the
persistent “Gensane–Ryckelynck improved `n = 11`” confusion, and with the primary in
hand it can be stated exactly.
Their abstract does claim an improvement — “We improve the best known packings of `n`
equal squares for `n = 11, 29` and `37`” — and §7 explains what that means for 11:

> The best known packing is due to Trump and apparently to many other people.
> In [3] we find that `s₁₁ ≤ 3.8772` for a packing given in Fig.
> 3\. We have obtained **this packing** several times with `s₁₁ = 3.87708359…`, a result
> which is slightly better.

So the improvement is to the **recorded numerical bound** — Friedman’s rounded `3.8772`
sharpened to `3.87708359…` — for the **same configuration**, Trump’s, which their figure
reproduces. No denser arrangement was found.
Both readings in circulation are therefore half-right, and the resolution is that
“improved the packing” and “improved the published number for the packing” were
conflated somewhere downstream.

**Their exact solution.** They also computed the algebraic characterization, by
“eliminating with Maple a system of **14 polynomial equations**” whose unknowns are the
square side, `z = cos θ`, `z' = sin θ`, the coordinates `(aᵢ, bᵢ)` of the five tilted
squares, and `α > 0`, the distance between the two upper detached squares.
The result they publish is the cosine of the angle `θ` of the five central squares, as a
real root `z₀` of a polynomial *irreducible over* `ℚ(√2)`:

```
80z⁸ − 128√2·z⁷ − 32z⁶ + 144√2·z⁵ + 72z⁴ − 112√2·z³ + 40z² − 12√2·z − 7
```

*Verified here by exact real-root counting:* this polynomial has exactly two real roots,
and the relevant one is

```
z₀ = 0.99646642997738577107…,   arccos z₀ = 4.81806270967028353…°
```

which is exactly `45° − 40.1819372903297164652…°`. **Their `θ` is the complement of the
standard tilt angle against the diagonal**, so the paper reports `cos(45° − a)` where
the catalogues report `a ≈ 40.182°`. That offset, plus a normalization in which their
`s` is the *side of the small squares* inside a container `[−L, L]²` (with `s = c√2` for
`c` the half-diagonal) rather than the container side for unit squares, is why the
published formula does not look like a formula for `s(11)` and cannot be read off as
one. It is the same packing and the same algebraic number, in a different frame.

Two further details worth recording.
Their “crucial relation”, obtained from the distance between two dashed sides of their
figure, is a compact expression of the form `s = √2·4z/(2 + 5z − z')` as printed; the
displayed fraction does not survive PDF extraction unambiguously and the reconstruction
above does not reproduce `s(11)` under any normalization tried here, so **it should be
read from the PDF before being relied on** — the polynomial and angle checks above are
the load-bearing results.
And at `n = 17` they report `s₁₇ = 4.6755300960455` from a four-equation degree-7 system
in `cos θ₁, cos θ₂, sin θ₁, sin θ₂`, remarking that Friedman’s rounded `4.6755` “seems
to be false”; the current catalogue value is `4.67553009360455…`, so the two agree only
to nine decimals and one of the two transcriptions carries a slip.

**Consistency with the record.** Nothing was retracted, every catalogue continues to
attribute `n = 11` to Trump 1979, and in **February 2023** Thierry Gensane confirmed by
correspondence that their program **could not** improve the 1979 packing — consistent
with §7, which describes recovering it rather than beating it.
The `explainxkcd` annotation’s “discovered by Walter Trump in 1979 and refined by
Gensane et al. in 2004” is, read carefully, correct: *refined*, not replaced.

**A 2023 note.** Walter Trump’s “Packing of 11 unit squares in a square with minimum
size” is publicly available from his author site and is retained in the local archive.
It gives the incidence description, an implicit tilt equation and a degree-8 polynomial
in `cos φ`, then calls the 1979 configuration absolutely rigid.
It also states the necessary boundary plainly: any improvement would require an
essentially different geometrical arrangement.
This is a local-rigidity claim about that arrangement, not a global-optimality proof.

**Interpretation.** Nearly fifty years of search, including modern global-optimization
methods, has failed to beat a configuration found by hand on a pocket calculator in
1979\. This is strong empirical evidence that Trump’s packing is optimal, and
correspondingly weak evidence about how to *prove* it.

### The squared-square tradition: Kirchhoff, Tutte, and why the method does not transfer

There is a second, older, and far more successful body of work on “squares in squares”
which is frequently — and understandably — mistaken for this one.
It deserves a careful treatment here both because its machinery is genuinely beautiful
and because the temptation to import it is strong.

#### What the Trinity Four actually did

In the 1930s four Cambridge undergraduates — R. L. Brooks, C. A. B. Smith, A. H. Stone
and W. T. Tutte — attacked the problem of **dissecting** a rectangle into squares of
*distinct* sizes with *no gaps* (a “perfect” squared rectangle).
Their 1940 paper, “The dissection of rectangles into squares” (*Duke Math.
J.* **7**, 312–340), reformulated the geometry as an electrical network, via what is now
called a **Smith diagram**.

The correspondence, checked against **[squaring.net BSST]**, is exact:

| Circuit object | Geometric object |
| --- | --- |
| Node / terminal | A maximal horizontal line segment in the dissection |
| Wire / edge | A component square, joining the node of its top edge to that of its bottom edge |
| Current magnitude | The side length of that square |
| Potential difference across the wire | The height of that square (equal to its side) |
| Potential difference between the poles | The vertical side of the whole rectangle |
| Resistance | Unit (1 ohm) on every wire |
| Kirchhoff’s current law at a node | Total width of squares resting on a seam equals total width hanging beneath it |
| Kirchhoff’s voltage law around a circuit | Net change in level around any closed path is zero |

With unit resistance, Ohm’s law `V = IR` collapses to `V = I` — voltage equals current —
which is precisely the statement that height equals width, i.e. that the tile is a
*square* rather than a rectangle.
That is the pivot of the whole construction.
Solving the resulting linear system by matrix algebra yields the currents, hence the
side lengths; because the system is linear with rational coefficients, the solution is
**always rational**, and clearing denominators produces integer squared rectangles.

So the account given to you is accurate on the mechanism.
Two historical refinements are worth recording:

- **Priority for the first perfect squared *square* belongs to Roland Sprague, not the
  Trinity Four** **[squaring.net Sprague]**. Sprague, in Berlin, assembled perfect
  rectangles (including Moroń’s 33×32 and 65×47) into an order-55 compound squared
  square of side 4205, published in 1939 — before Brooks, Smith, Stone and Tutte
  published theirs. The Cambridge group built the *theory*; Sprague got the first square
  into print.
- The lowest-order simple perfect squared square is **order 21, side 112**, found by A.
  J. W. Duijvestijn on 22 March 1978 by computer search over c-nets, and it is unique.

#### Why it cannot be carried over to `s(11)`

The method has three structural prerequisites, and the 11-unit-squares problem violates
all three.

1. **It requires a gapless tiling.** Nodes are *maximal horizontal seams*; the network
   exists only because every point of the rectangle is covered and the seams partition
   it. Trump’s packing is 73.18% dense — the container has area 15.0318 against 11 units
   of square, leaving 4.0318 of waste, about 26.8%. There are no spanning seams to
   become nodes, and no conservation law across a gap.
2. **It requires squares of distinct size.** The information content of a Smith diagram
   is that different currents flow through different wires.
   With eleven *equal* squares every current is identical, the network is degenerate,
   and the linear system says nothing.
3. **It requires axis-aligned squares.** Kirchhoff’s current law translates into a
   statement about widths meeting along a *horizontal* seam.
   A square tilted at `≈ 40.182°` has no horizontal edge and belongs to no seam.

There is a fourth objection, and it is decisive on its own.
**The method produces rational answers by construction.** Linear equations with rational
coefficients have rational solutions; that rationality is exactly why the Trinity Four
could scale their dissections to integers, and it is the source of the method’s power.
But the conjectured `s(11)` is a root of an *irreducible degree-8* polynomial over ℚ
(verified here by exact polynomial arithmetic).
A technique whose output is always rational cannot, even in principle, produce an
irrational algebraic number of degree 8. This is not a matter of the method being
unwieldy here — it is provably the wrong codomain.

#### What the right analogue actually is

The productive way to hold the intuition is this.
Tutte’s insight was: *impose the contact structure as a system of equations and solve
algebraically, rather than searching geometrically.* That insight **does** transfer.
It is exactly strategy 17 in the construction catalogue above, and it is how the
degree-8 polynomial for Trump’s packing is obtained: read off the contact graph, write
each tangency as a polynomial equation, and eliminate.
The same programme is standard in the rigidity-theoretic study of sphere and disk
packings, where contact graphs, rigidity, and Gröbner-basis elimination are routine
tools.

What changes is the *algebra*, and the change is the whole difficulty:

|  | Squared rectangles (Tutte) | Unit squares packed with gaps |
| --- | --- | --- |
| Contact conditions | Linear (seam widths sum) | Quadratic and trigonometric (tilt angles) |
| Solution field | ℚ — always rational | Algebraic of high degree (8 for `n = 11`) |
| Structure | Planar graph + linear algebra | Semialgebraic variety |
| Gaps | None permitted | Essential — 26.8% here |
| Right tool | Kirchhoff’s laws, matrix algebra | Elimination theory, real algebraic geometry |

So the promising direction is real, but it is not Kirchhoff’s laws.
It is the modern descendant of the same instinct: treat the packing as a semialgebraic
set and bring real algebraic geometry to bear — elimination for the constructions
(already done, and it is where the degree-8 polynomial comes from), and
Positivstellensatz-style infeasibility certificates for the bounds (strategy 16, and as
far as this research found, never attempted here).
That, together with interval branch-and-bound (strategy 15), is where we would look.

### Asymptotic theory, and why it does not help

A parallel and much more active literature studies `W(x)`, the **wasted area** when
packing unit squares into a large square of side `x`.

| Result | Bound on `W(x)` | Approx. exponent |
| --- | --- | --- |
| Erdős–Graham (1975), upper | `O(x^{7/11})` | 0.6364 |
| Montgomery (unpublished), upper | `O(x^{(3−√3)/2 + ε})` | 0.6340 |
| Chung–Graham (2009), upper | `O(x^{(3+√2)/7} log x)` | 0.6306 |
| **Wang–Dong–Li (2016)**, upper | `O(x^{5/8})` | 0.6250 |
| Chung–Graham (2020), upper — **claim withdrawn in effect** | `O(x^{3/5})` | 0.6000 |
| Bui (2025), McClenagan (2026), upper | `O(x^{3/5})` | 0.6000 |
| **Roth–Vaughan (1978), lower** | `w(α) ≫ (‖α‖·α)^{1/2}` when `α(α−[α]) > 1/6`; `‖α‖` = distance to the nearest integer | ≥ 0.5 at half-integers |
| Ryu (2026, unrefereed preprint), lower, as `x → k⁻` for integer `k` | `k² − M(k) ≥ 0.033 log k`, the limit of `W(x)` there | — (order `log k`) |

The Erdős–Graham result is the historical origin of the insight that **tilted** unit
squares beat axis-aligned ones — the same phenomenon that makes `n = 11` interesting,
appearing asymptotically.
Their paper also poses a conjecture that remains open in its own right: with `f(a)` the
maximal total circumference of `a` non-overlapping squares packed in a unit square,
`f(k² + 1) = 4k`.

**The upper-bound chain, stated carefully.** Two corrections to the version of this
history that circulates in secondary summaries.
The step from `0.631` to `0.600` was not a single move: **Wang, Dong and Li**
(arXiv:1603.02368, 2016) improved Chung–Graham’s `O(x^{(3+√2)/7} log x)` to
`O(x^{5/8})`, and did the same for the dual *covering* problem, taking the minimum
number of unit squares needed to cover the large square from
`x² + O(x^{(3+√2)/7} log x)` to `x² + O(x^{5/8})` **[Wang–Dong–Li 2016]**. And the
`O(x^{3/5})` bound claimed by Chung and Graham in 2020 **contains an error**: McClenagan
states it flatly — “this result has an error in it, which brings the best known bound
back” — and the point of both 2025–26 papers is to *establish* `O(x^{3/5})` by a new
route, not to re-derive an already-sound one **[McClenagan 2026]**,
**[Waste-0.6 2025]**. Treat `O(x^{3/5})` as dating from 2025, not 2020.

**The Roth–Vaughan lower bound, stated from the paper.** The 1978 paper was retrieved
after earlier passes failed, and its theorem settles a question three secondary sources
disagreed about. In full:

> **THEOREM.** Suppose that `α(α − [α]) > 1/6`. Then
> 
> ```
> w(α) ≫ (‖α‖ α)^{1/2}
> ```
> 
> where `‖α‖` denotes the distance of `α` from the nearest integer.

with `w(α) = α² − sup_𝒜 |𝒜|` over packings `𝒜` of unit squares into a square of side
`α`. Three points, each correcting something previously written here or in the secondary
literature:

1. **The side condition uses the fractional part; the bound uses the distance to the
   nearest integer.** They are different quantities and the theorem uses both, which is
   how renderings that pick one and apply it to the other go wrong.
2. **There is no `10⁻¹⁰⁰` constant.** The relation is Vinogradov `≫` — an implied
   absolute constant, never given a numerical value anywhere in the paper.
   Both **[Friedman DS7]** and **[McClenagan 2026]** report an explicit `10⁻¹⁰⁰`; that
   constant appears nowhere in Roth and Vaughan.
   An earlier draft of this document repeated it and called it “emblematic” of how weak
   these constants are — a rhetorical point resting on a number the source does not
   contain.
3. **The complementary case is covered by a remark, not left open.** If
   `α(α − [α]) ≤ 1/6` then `sup_𝒜 |𝒜| = [α]²`, so `w(α) ≫ α(α − [α])`, and Roth and
   Vaughan note this is essentially best possible.

The headline corollary, which is how the abstract states it: *in packing a square of
side `n + ½` with unit squares, the wasted space always has area `≫ n^{1/2}`.* This is
what rules out `W(x) = O(x^α)` for any `α < 1/2`, the form the rest of the literature
quotes (**[Good-Squares 2025]** writes it `W(x) ∉ o(x^{1/2})`).

Two further things the paper settles in passing.
It records **Montgomery’s** unpublished improvement as `(3 − √3)/2 + ε = 0.633974… + ε`,
confirming the corrigendum **[Friedman DS7]** issued in March 2023 ~~and contradicting
**[McClenagan 2026]**, which attributes `(3+√2)/7` to Montgomery~~. *(Corrected
2026-10-02: McClenagan makes no such attribution.
Rendered PDF page 1 prints Montgomery’s bound as `O(x^{(3−√3)/2})`, in agreement with
Roth and Vaughan; the `(3+√2)/7` came from this archive’s cleaned transcription of that
page, which swapped the paragraph’s exponents, [D-515](../../../defects.md).
Montgomery’s exponent as stated here, and DS7’s corrigendum, stand.)* And it records
that Erdős and Graham *speculated* the truth is `O(α^{1/2})`; Roth and Vaughan say they
are “dubious as to the validity of such a small bound” but prove that if it is true, it
is essentially best possible.

Roth and Vaughan also introduced the notion of a **good square** — one whose inclination
is at most `10⁻¹⁰` — and it has since been shown that for computing the asymptotic
growth of wasted space it suffices to consider packings with only good squares
**[Good-Squares 2025]**.

**Integer sides from below (added 2026-10-05).** Roth and Vaughan’s bound tends to zero
as `α → k⁻`, and at `α = k` the `k × k` grid wastes nothing.
Sungjoon Ryu’s preprint of 5 October 2026 treats exactly that limit
**[squarepacker k2-minus-c 2026]**. Let `M(k)` be the largest number of unit squares in
`[0,k]²` that are pairwise disjoint as closed sets.
Then `s(n) < k` exactly when `n ≤ M(k)`, and the preprint proves
`k² − M(k) ≥ 0.033 log k` for every integer `k ≥ 2`. So `s(k² − c) = k` for every fixed
`c` and all large `k`. The method sharpens Roth and Vaughan’s fundamental lemma with
explicit constants. The bound says nothing at any reachable `k`: below `k = 10¹³` it is
the elementary `k² − M(k) ≥ 1`, and it gives `s(k² − 4) = k` only for `log k > 120.24`.
The constant `0.033` rests on a computer-assisted lemma, whose certificate this
repository re-ran in full with the author’s own programs; without the lemma the proof
gives `0.027`. One AI review here read the proof and found no blocking defect.
No human has refereed it, and the author states that it was developed with extensive
assistance from Claude (Anthropic).
[`asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)
records the bound and what was checked.

**Why this is irrelevant to `n = 11`.** These are asymptotic statements with unspecified
constants — Roth and Vaughan’s bound is stated with Vinogradov `≫` and never evaluates
its implied constant at all.
Ryu’s constants are explicit, and his bound is the elementary `k² − M(k) ≥ 1` below
`k = 10¹³`. They describe behaviour as `x → ∞` and carry no information at `x ≈ 3.88`.
The small-case and asymptotic branches of this subject share an origin and a moral
(tilting helps) but are methodologically disjoint.
No asymptotic improvement will ever settle `n = 11`.

### Corrections to common summaries

The briefing that prompted this research, and many secondary summaries, contain errors
worth recording so they are not propagated.

| Claim | Verdict | Correct statement |
| --- | --- | --- |
| Stromquist’s paper “mathematically proves Walter Trump’s 11-square breakthrough” | **False** | It proves a lower bound `s(11) ≥ 3.7889`, which does not match Trump’s `3.8771`. `s(11)` is unresolved. |
| The paper “verifies that 11 is the first instance where the optimal configuration forces a non-45-degree tilt” | **True** | This is exactly Gardner’s conjecture, settled via Theorem 3 plus Trump’s construction. |
| `s(10) = 3 + √3 ≈ 3.707`, `s(11) ≤ 2 + 2√3 ≈ 3.789` (seen in an AI-generated search summary) | **False** | Arithmetically impossible: `3 + √3 ≈ 4.732`. The correct constants are `3 + ½√2` and `2 + 4/√5`. A LaTeX-mangling artifact. |
| `n = 11` is “the smallest example where the best known packing contains squares at three different angles” | **False** | That is `n = 17` (Bidwell, 1998). `n = 11` uses two orientation classes: axis-aligned and `≈ 40.182°`. |
| The Trinity Four “discovered the first Perfect Squared Squares” | **Misattributed** | Roland Sprague published the first perfect squared square (order 55, side 4205) in 1939, ahead of Brooks–Smith–Stone–Tutte. The Cambridge group built the theory. |
| Kirchhoff’s-law / Smith-diagram methods are a promising route to new bounds here | **False** | The method requires a gapless tiling by distinct axis-aligned squares and yields rational answers by construction. All four conditions fail for `s(11)`. See the dedicated section. |
| Gensane and Ryckelynck (2004/05) improved the `n = 11` packing | **False** | They computed its first *exact algebraic solution*, not a denser packing. The 1979 configuration is unchanged. |
| *Our own earlier draft:* rigorous interval branch-and-bound is “the most plausible untried line of attack” | **Wrong — corrected** | It is not untried. It has been applied to rotating unit squares (Montanher et al. 2018) and rigorously reaches `n = 3`. It is the most *developed* modern approach and falls far short of `n = 11`. |
| *Our own earlier draft:* the Roth–Vaughan bound is `W(x) ≥ 10⁻¹⁰⁰√(x·\|x − ⌊x⌋ + 1/2\|)`, “stated precisely in [Friedman DS7]” | **Wrong — corrected against the primary** | The theorem is `w(α) ≫ (‖α‖ α)^{1/2}` under `α(α − [α]) > 1/6`. The bound uses distance to the **nearest integer**; the side condition uses the **fractional part**; and there is **no explicit constant at all**. |
| **[Friedman DS7]** and **[McClenagan 2026]**: the Roth–Vaughan bound carries an explicit `10⁻¹⁰⁰` | **False** | No such constant appears anywhere in Roth and Vaughan. The relation is Vinogradov `≫`, whose implied constant is never evaluated. Two independent secondary sources carry the same phantom number. |
| ~~**[McClenagan 2026]**: Montgomery’s improvement is `O(x^{(3+√2)/7})`~~ | ~~**False**~~ **Withdrawn 2026-10-02**: McClenagan makes no such claim | Roth and Vaughan record it as `(3 − √3)/2 + ε = 0.633974… + ε`, matching the corrigendum **[Friedman DS7]** issued 1 March 2023. `(3+√2)/7` is Chung–Graham’s 2009 exponent. *(Corrected 2026-10-02: McClenagan’s PDF, page 1, prints Montgomery’s bound as `O(x^{(3−√3)/2})`, and Chung–Graham 2009 as `O(x^{(3+√2)/7} log x)`. The claim this row refuted was this archive’s misreading of that page, [D-515](../../../defects.md); the correct statement here stands.)* |
| *Our own earlier draft:* Kearney–Shiu prove `n_r ≤ 27r^{3/2} + O(r²)` | **Wrong — corrected** | The bound is `27r³/2 + O(r²)` — cubic in `r`, from `p(⌈3r/2⌉)` with `p(t) = 4t³ + 4t² + 3t + 1`. A misread fraction. |
| *Our own earlier draft:* Stromquist’s Theorem 2 is “ten unavoidable points, eleven boxes, pigeonhole” | **Wrong — corrected** | The ten points are *not* unavoidable; the proof is two-stage and finishes with twelve points of which one box must contain **three**. Same for Theorem 3. See [What Stromquist actually proved](#what-stromquist-actually-proved-2003). |
| *Our own earlier draft:* Gensane–Ryckelynck and Nagamochi could not be retrieved | **Wrong — corrected** | Both are freely available: Springer serves the Gensane–Ryckelynck PDF openly, and Nagamochi is open access in *Electron. J. Combin.* 12 #R37. Both are now in the local archive and read. |
| *Our own earlier draft:* Kearney–Shiu gave the first published proof for `n = 6, 7, 8, 9` | **Partly wrong — corrected** | Their first is `s(6) = 3`. **El Moumni (1999)** is the earliest located publication asserting `s(7) = s(8) = 3` and `s(15) = 4`; its printed `n = 7` route has D-344–D-347, while later independent proofs establish the values. See the [priority ledger](#priority-claims-and-what-was-actually-published). |

The third row is a useful caution: at least one automated summarizer produced
self-contradictory arithmetic while citing a correct source.
Every numeric constant in this document was re-derived or checked numerically.

### Cultural and expository record

- **Martin Gardner**, “Mathematical Games,” *Scientific American*, October 1979, with
  follow-ups November 1979, March 1980, November 1980. This is where the problem entered
  wide circulation and where the conjecture was posed.
  Trump’s packing reached Gardner by correspondence in 1979 and was first published
  correctly in one of Gardner’s books.
- **xkcd 2740, “Square Packing.”** Depicts “improving” the `n = 11` record with a
  hydraulic press, citing `s < 3.877084`; the joke is that crushed squares are no longer
  squares. The explainxkcd annotation correctly notes the packing is unproven.
- **Stand-up Maths (Matt Parker)**, “The Insane World of Polygon Packings” — visual
  treatment of how grid patterns give way to tilted arrangements.
- **Erich Friedman’s Packing Center** and the **Kingbird “Squares in Squares”
  catalogue** are the two live record directories; Kingbird supplies exact minimal
  polynomials and SVG layouts, and marks configurations rigid or not.

### Adjacent problems (deliberately out of scope)

These are frequently conflated with the present problem in casual sources:

- **Packing consecutive/unequal squares** (sides `1, 2, …, n`) — a different problem
  with its own literature (e.g. guillotine-cutting asymptotics, *Optimization Letters*
  16 (2022) 2775–2785). A search for “square packing” papers will surface these; they
  say nothing about `s(11)`.
- **Squared squares / perfect dissections** (gapless tilings by *distinct* squares) —
  the Tutte–Kirchhoff tradition, treated at length above because its machinery is so
  often assumed to apply here.
  It does not.
- **Covering** a square by squares (as opposed to packing) — different objective.
- **Packing unit squares in a circle, triangle, or rectangle** — related technique
  (unavoidable points), different constants.

## Historical Key Insights

1. **The problem was open, and the gap was structural, not incidental.** As of
   2026-08-25, the certified interval was `[3.788854, 3.877084]`. D-152 left the
   published lower-bound proof false as printed; exp-017 independently certified the
   lower value with H-041’s source-distinct repair.
   At that date, the numerical endpoints had stood unimproved for over two decades
   (lower) and nearly five (upper).

2. **Gardner’s conjecture was settled without solving the problem.** Stromquist proved
   the *necessity* of oblique tilts by bounding the 0°/45° class from below at
   `3.885618` and pointing at Trump’s `3.877084`. This is a clean example of resolving a
   qualitative question while the quantitative one stays open — and it is the single
   most misunderstood point in the popular literature.

3. **Algebraic degree is the likely obstruction.** Every solved case has `s(n)` of
   degree ≤ 2 over ℚ. The conjectured `s(11)` is a root of an irreducible degree-8
   polynomial (verified here by exact polynomial arithmetic).
   Unavoidable-point arguments certify thresholds built from unit distances and
   container coordinates, which naturally produce low-degree constants.
   Closing the `n = 11` gap by that method would require certifying a degree-8 threshold
   — no such argument is known, and it is not obvious one exists.

4. **Contact equations explain computability but not global optimality.** Trump’s
   contact conditions determine the displayed algebraic side value.
   Exp-013 now certifies all complete branchwise fixed-side linearized cones and proves
   qualitative local isolation by a finite-branch argument.
   It supplies no explicit radius and says nothing about whether a different contact
   class does better, which is precisely what a global proof must exclude.

5. **The failure of computation is informative in one direction only.** Fifty years of
   search, including a purpose-built billiard/inflation algorithm, has not beaten a
   hand-computed 1979 configuration.
   That raises confidence in the *conjecture* and provides no leverage on the *proof*.

6. **Bentz’s technique is the most plausible route forward.** His proofs of `s(22) = 5`
   and `s(33) = 6` replace fixed unavoidable point sets with “continuously varying
   families of such sets.”
   That is a genuine strengthening of the method’s expressive power.
   Whether it can reach an irrational, high-degree target rather than an integer one is,
   as far as this research found, untested.

7. **The two literatures do not meet.** Asymptotic wasted-space bounds (now at
   `O(x^{3/5})`) and exact small-case results share the tilting insight and nothing
   else. Progress on `n = 11` will not come from that direction.

8. **The proof inventory is far narrower than the search inventory.** Twenty distinct
   construction strategies have produced records; essentially *one* proof idea —
   unavoidable point sets — underlies nearly every proved value, with later papers
   refining it (duality, forcing, continuously varying families) rather than replacing
   it. A field with one load-bearing technique stalls when that technique reaches its
   limit, which is what appears to have happened at `n = 11`.

9. **The Kirchhoff/Tutte method is provably the wrong tool, not merely an awkward one.**
   Beyond needing a gapless tiling of distinct axis-aligned squares — three conditions
   `n = 11` violates outright — the method solves *linear* systems and therefore always
   returns *rational* side lengths.
   The conjectured `s(11)` is irrational of degree 8. No amount of adaptation lets a
   rational-output method emit a degree-8 irrational.
   What does survive is Tutte’s deeper instinct — impose contacts as equations and solve
   algebraically — which is exactly how the degree-8 polynomial is derived.
   The algebra just stops being linear, and that is the whole difficulty.

10. **Rigorous certification is developed, and its ceiling for rotating squares is
    `n = 3`.** This corrects an earlier assessment in this document.
    Interval branch-and-bound is mature for circles (optimality proofs to `n = 33`) and
    has been applied to unit squares *with free rotation* by Montanher et al.
    (2018), who rigorously settled three squares in a circle using a sentinels
    formulation of non-overlap.
    Eleven squares means eight more rotational degrees of freedom on top of sixteen
    positional ones, against a disjunctive non-overlap condition.
    The technique is therefore a **measure of the difficulty** of certifying `s(11)`,
    not a shortcut past it.
    Positivstellensatz/SOS certificates remain, as far as this research found, genuinely
    unattempted.

11. **The lower-bound literature has one abstraction and four instantiations.**
    **[Bentz 2016]** names it: *resource starvation*. Associate a numerical resource
    with subsets of the container, show each packed box must consume a quantum of it,
    and count. The instantiations are points worth 1, points with a slider, line segments
    measured by intersection length, and continuously varying families.
    Seen this way the field’s apparent single technique is really one idea being
    progressively de-discretised — and the natural next step, an explicitly fractional
    LP certificate, is the one nobody has taken.

12. **Kearney–Shiu is the only place symmetry is used as a proof engine.** Their duality
    rotates an unavoidable lattice a quarter-turn about the container’s centre; because
    the container is a *square*, the rotated set is unavoidable too, giving a second
    certificate for free, and the proof reasons about the interaction of the two.
    Every other proof in the literature uses symmetry only to reduce case counts.

13. **Plausible patterns here fail late.** The conjecture `s(n² − n) = n` survives small
    cases and then dies — first in print at `n = 17`, where Cleemann packed 272 unit
    squares into a side-17 square with room to spare, and by February 2025 at every
    `m ≥ 11` (Cantrell’s `n = 110`). That is a direct argument against inferring `s(11)`
    from the fact that fifty years of search has not beaten Trump.

14. **The packing is fully explicit, and the algebra is small.** The whole configuration
    — six axis-aligned squares and five tilted at a common angle — is pinned by just
    **two** contact equations, from which the degree-8 polynomial follows by
    elimination. One of them reduces to the compact
    `s = 2 + (2 + sin a)/(cos a + sin a)`. Gensane and Ryckelynck needed fourteen
    equations in 2004; Ellsworth showed two suffice in 2023. The obstruction to proving
    optimality is emphatically *not* that the candidate is complicated — it is that
    nothing rules out the configurations nobody has thought of.

## A Research Program

The preceding sections describe what is known.
This one describes what to do about it, ordered by value per unit of effort, and it is
written on the assumption that the work will be done with modern computational tooling
and coding agents rather than by hand.

It rests on one observation that the
[open-frontier table](#the-open-frontier-what-is-actually-unknown) makes unavoidable:
**the search side of this problem is healthy and the proof side is not.** Records move
monthly; the lower-bound frontier is a 2005 general theorem plus one 2003 argument that
covers two values of `n`. Any program should be weighted accordingly.

### Foundations: finish the archive and the survey

1. **Retrieve the remaining primaries.** El Moumni (1999) and Trump (2023) are now
   archived with source-faithful notes.
   The Chung–Graham papers (2009 and 2020) were archived on 2026-10-05 from Ron Graham’s
   publication page, as PDFs with raw extractions and no cleaned transcription yet.
   The remaining priority route is Arslanov–Bui (2025), under the three-format archive
   discipline in [`resources/`](../../../packing/resources/README.md).
2. **Machine-readable record corpus.** A first version now exists:
   [`frontier/`](../../../packing/frontier/README.md) carries one schema-validated
   artifact per `n ≤ 100`, built by parsing the catalogue’s *prose* for upper bounds and
   computing lower bounds from four sources.
   What it does not yet carry is geometry — the next step is parsing the catalogue SVGs
   into `(x, y, θ)` triples with their algebraic definitions, which is what would let
   every record be independently audited by the exact verifier.
   Extending the corpus past `n = 100` is mechanical for the structured fields; the
   editorial is the part that does not automate.

### The verifier, and why it comes before the searcher

3. **Ship the exact verifier as a real tool.** The layered design, the language boundary
   and the measured budgets are in
   [Infrastructure for Square-Packing Exploration](research-2026-08-22-infrastructure-for-packing-exploration.md).
   The reference implementation in [`packing/`](../../../README.md) certifies `s(11)`
   exactly in 0.35 s of pure Python; the production version is a filtered
   exact-predicate kernel over `ℚ(α)` on top of FLINT or CGAL. Its value is not the
   checking — it is that a search program with an exact oracle can *publish claims that
   mean something*, which no current record-setting program can do.

### Search: an open baseline where none exists

4. **Build an open GPU/many-core annealer.** The collision-detection engineering is
   already solved by `jagua-rs` under MPL-2.0 with continuous rotation; the annealing
   layer on top is comparatively simple.
   Copy the determinism discipline recorded in the FrankenSim study — counter-based RNG
   keyed by `(seed, kernel, tile, index)`, fixed-slot reductions in tile order — so that
   basin statistics are reproducible and citable.
5. **Point the modern evolutionary-search stack at `s(n)`.** As the companion tooling
   document records, the AlphaEvolve benchmark ecosystem is active, open, contested to
   the fifth decimal on adjacent problems, and **has never been aimed at
   squares-in-squares**. Seeded with the record corpus and scored by the exact verifier,
   it would test directly whether that class of method can rediscover Trump’s basin and
   the low-`n` records — a question nobody has asked.
   Success would be informative; failure would be more informative.

Where to *point* this machinery is its own question, taken up in
[A Search Philosophy for Square Packing](research-2026-08-23-search-philosophy-and-landscape-cartography.md):
the registered premise is that record constructions may have low hit probability under
named baseline proposers, so the first search artifact should be a provisional endpoint
atlas over the LP-quench map, steered by structural diversity rather than by reshaping
the loss — boiled down to testable form in the standing review’s register (H-11–H-15,
series S6).

### Proof: the lane where nothing automated has ever run

This is the part of the program with no incumbents at all.

6. **Machine-verify the existing unavoidable sets.** “Does every unit square in `[0,k]²`
   contain a point of `P`?” is a decision problem in three parameters `(x, y, θ)` — well
   inside the reach of interval branch-and-bound or an SMT solver with nonlinear
   arithmetic. Every published lower bound in this subject rests on such sets, checked
   only by referees with pencils.
   Nobody has ever machine-checked one.
7. **Search for new unavoidable configurations, targeting `n = 12`.** Per
   [the `n = 12`–`16` analysis](#n--12-to-n--16-the-next-targets-after-11), `n = 12` is
   the only open case in its range, its optimum is near-certainly the integer `4`, and
   an integer target sidesteps the degree-8 obstruction that blocks `n = 11`. The search
   is discrete-continuous — place points, verify unavoidability, minimise count — which
   is the same shape as item 5 but aimed at proofs rather than packings.
   Two lessons from this document constrain the design usefully: threshold certificates
   (a box charged three points, as in Stromquist’s Theorem 2) are admissible and already
   classical, and weighted or measure-valued resources (Bentz) are the direction the
   field was already drifting.
8. **Test the transversal crossover.** The fractional-transversal literature has
   machinery — fractional Helly, Alon–Kleitman, LP duality — that this field has been
   hand-deriving for forty years without naming.
   Even a negative result would be worth writing down.
9. **Formalise one small existing proof.** Friedman’s Lemmas 1–3 plus `s(2) = s(3) = 2`,
   then Stromquist’s Theorem 1, in Lean.
   Small, self-contained, and it would surface any informal gaps in the lemma layer that
   every other result stands on.
   The precedent is now strong: dimension-8 sphere packing went sorry-free in February
   2026, with an autoformalisation agent closing the remaining goals in five days.

### Two calibrations to keep the program honest

**Do not target `s(11)` with a rigorous solver.** The only computer-assisted optimality
proof for rotatable unit squares in any container covers **three** squares in a circle,
and took ten minutes to do it.
Eleven squares is eight more rotational degrees of freedom on top of sixteen positional
ones, against a disjunctive non-overlap condition and a degree-8 irrational target.
That ceiling is a measurement of the difficulty, not an invitation.

**Search cannot settle this problem.** Fifty years of it has not beaten a 1979 hand
construction, which raises confidence in the conjecture and provides no leverage on the
proof. A search that fails to find something better has certified nothing.
Every item in the proof lane above exists because of this.

## Open Questions

- [ ] Can the unavoidable-point method, or Bentz’s continuously-varying refinement,
  prove any lower bound of algebraic degree > 2? This appears to be the key
  methodological question gating `n = 11`.
- [ ] What *is* the best lower bound obtainable in principle from a finite unavoidable
  point set in a container of side `≈ 3.877`? Is there a proved ceiling below
  `3.877084`?
- [ ] Could a rigorous computer-assisted proof (interval arithmetic plus
  branch-and-bound over contact classes, as used for rigorous circle packing in a
  circle) close the gap?
  This has been done for related packing problems but no attempt on `s(11)` was found.
- [x] ~~Verify the Gensane–Ryckelynck `n = 11` entry~~ — **resolved**: they produced the
  first exact algebraic solution of Trump’s packing (14-equation elimination, publishing
  a formula for `2/s`), not an improved packing.
  Nothing was retracted; the secondary literature mis-described an exact-solution result
  as a record improvement.
- [x] ~~Obtain the exact coordinates of all 11 squares~~ — **resolved**: extracted from
  the catalogue SVG source, numerically cross-checked at 40-digit precision, and
  replayed by the exact algebraic verifier.
  See
  [The exact construction](#the-exact-construction-contact-equations-coordinates-and-closed-form).
- [x] ~~Retrieve the Gensane–Ryckelynck primary text~~ — **resolved**: Springer serves
  the PDF openly; retrieved, read, archived, and its `n = 11` section is now quoted
  directly above rather than through Ellsworth’s annotations.
  Their published polynomial was checked with exact polynomial arithmetic and its
  `45°`-offset angle was numerically cross-checked here.
- [x] ~~Locate Nagamochi (2005)~~ — **resolved**: open access as *Packing Unit Squares
  in a Rectangle*, *Electron.
  J. Combin.* **12** #R37. Archived; its general lower bound is now recorded and used
  throughout the [open-frontier table](#the-open-frontier-what-is-actually-unknown).
- [x] ~~Obtain Roth & Vaughan (1978) and settle the exact form of the lower bound~~ —
  **resolved**: the paper was supplied and is archived.
  The theorem is `w(α) ≫ (‖α‖ α)^{1/2}` under `α(α − [α]) > 1/6`, with `‖α‖` the
  distance to the nearest integer, and **there is no `10⁻¹⁰⁰` constant** — the relation
  is Vinogradov `≫`, and both **[Friedman DS7]** and **[McClenagan 2026]** report a
  constant the paper does not contain.
  See [the asymptotic section](#asymptotic-theory-and-why-it-does-not-help).
- [x] ~~Obtain El Moumni (1999), *Studia Sci.
  Math. Hungar.* **35** 281–290~~ — **resolved**: the Hungarian Academy’s REAL-J archive
  serves the full volume.
  The retained article states `s(7) = 3` and `s(15) = 4` and presents center forcing,
  line-intersection bounds, and finite symmetry cases; D-344 through D-347 block a
  source-faithful replay of its printed `n = 7` route.
  The method is recorded here without transferring it to `n = 11`.
- [x] ~~Obtain Stromquist’s 1984 Wagner Associates memoranda I–III~~ — **resolved**: all
  three PDFs are linked from the author’s publication page and are retained with raw OCR
  and page-checked reading aids; Git records changes to those repository-owned files.
  Memorandum III’s detailed proof is restricted to `0°/45°`; its p. 10 unrestricted
  `2 + (4/5)√5` statement is only an assertion and does not repair the printed 2003
  Figure 14 cover.
- [x] ~~Obtain the full text of the March 2023 “Packing of 11 unit squares in a square
  with minimum size” note~~ — **resolved**: the author’s site serves the public PDF.
  ResearchGate’s blocked route is no longer relevant.
  The note supports the incidence description, the degree-8 angle relation, and local
  rigidity of that arrangement; it does not prove global optimality.
- [ ] Read the “crucial relation” of **[Gensane–Ryckelynck 2005]** off the PDF directly:
  its displayed fraction does not survive text extraction unambiguously, and the
  reconstruction attempted here does not reproduce `s(11)` under any normalization
  tried.
- [ ] Reconcile the two published values for `s(17)`: **[Gensane–Ryckelynck 2005]**
  report `4.6755300960455`, **[Kingbird]** `4.67553009360455…`. They agree to nine
  decimals; one transcription carries a slip.
- [ ] Locate Boris Alexeev’s independent June 2023 derivation and record the
  “substantially different method” it used.
- [ ] Trace the 1980 Gustafsson–Thulin rediscovery to the primary Swedish source
  (*Ronden*); Ellsworth notes he has not read it directly either.
- [x] ~~Resolve the `n = 23` discrepancy~~ — **resolved**: `n = 23` is covered by
  Nagamochi’s `s(m²−1) = s(m²−2) = m` at `m = 5`, and other enumerations list it
  explicitly. Wikipedia’s list is simply incomplete.
  (**Corrected 2 October 2026:** Nagamochi’s proof of that family is incomplete, its
  Lemma 1 being false (Karakuş 2026); `s(23) = 5` also follows from Bentz’s `s(22) = 5`
  by monotonicity.)
- [ ] Has any Positivstellensatz/SOS infeasibility certificate ever been attempted for a
  square-packing lower bound, in any case, at any `n`? Nothing was found.
- [ ] What is the practical branching cost of interval branch-and-bound on `s(11)` given
  the disjunctive separating-axis condition?
  Is the case explosion merely large or genuinely prohibitive?
- [ ] Did Gensane–Ryckelynck’s inflation algorithm ever explore contact classes for
  `n = 11` other than Trump’s, and is that enumeration recorded anywhere?
- [ ] Confirm whether Packomania covers squares-in-squares records or is circle-focused;
  it was listed in the source briefing but not checked here.

## Source Availability

Every source this document cites is either in the local archive under
[`resources/`](../../../packing/resources/README.md) or listed here.
The structured form is
[`frontier/source-availability.yaml`](../../../packing/frontier/source-availability.yaml);
the tables below are generated from it.

**Re-test this list rather than inheriting it.** A “not retrievable” verdict is a
negative search result, and this document has now made that error eight times.
The latest corrections are El Moumni’s article in a public Hungarian Academy volume scan
and Trump’s note on his own site.
Earlier corrections include Markót at PMC, Roth–Vaughan supplied on request, and
Stromquist’s memoranda on the author’s publication page.

<!-- BEGIN GENERATED: sources-recovered (devtools.render_research_tables) -->

| Source | How it was recovered |
| --- | --- |
| **[Roth–Vaughan 1978]** Inefficiency in Packing Squares with Unit Squares | Supplied by the requester after ScienceDirect refused automated clients. |
| **[Markót 2021]** Improved interval methods for solving circle packing problems in the unit square | Open access at PMC; the earlier pass recorded it unretrieved without testing. |
| **[Gensane–Ryckelynck 2005]** Improved Dense Packings of Congruent Squares in a Square | Springer serves the PDF openly at its /content/pdf/ URL; the earlier attempt fetched the article landing page. |
| **[Nagamochi 2005]** Packing Unit Squares in a Rectangle | Open access in Electron. J. Combin.; cited by exact title in the archived DS7 reference list all along. |
| **[Wang–Dong–Li 2016]** A New Result on Packing Unit Squares into a Large Square | On arXiv. |
| **[Stromquist 1984]** Packing Unit Squares Inside Squares, I-III | The author’s official publication page at https://www.walterstromquist.com/publications.html links squares1.pdf, squares2.pdf and squares3.pdf directly; “unpublished” described their publication status, not their present-day retrievability. |
| **[El Moumni 1999]** Optimal Packings of Unit Squares in a Square | The Hungarian Academy’s REAL-J institutional repository publicly serves the complete published volume at https://real-j.mtak.hu/5478/; the article is PDF pages 287-296 (printed pages 281-290). The full source scan and faithful text extraction are retained locally. No article DOI was verified. |
| **[Trump 2023]** Packing of 11 unit squares in a square with minimum size | Walter Trump’s public author page at https://trump.de/square-packing/index.htm links the full PDF directly. The author copy and faithful text extraction are retained locally; ResearchGate’s blocked download is no longer the acquisition route. |
| **[Chung–Graham 2009]** Packing equal squares into a large square | Ron Graham’s publication page at https://mathweb.ucsd.edu/~ronspubs/ links the authors’ copy as 09_03_square_packing.pdf, a 14-page preprint of the JCTA article. It was listed as behind a ScienceDirect paywall with the author’s copy unreachable from this environment; the page answered on 2026-10-05, once the session’s egress policy was widened, and the copy and its pdftotext extraction are retained. |
| **[Chung–Graham 2020]** Efficient packings of unit squares in a large square | The same page links the authors’ preprint, “to appear in Discrete and Computational Geometry”, as pre_square_packing.pdf, 13 pages; retained with its pdftotext extraction on 2026-10-05. It is the preprint, not the published version; the step McClenagan says “has an error in it” can now be read in it, which has not yet been done. |

<!-- END GENERATED: sources-recovered -->

### Still unretrieved

Ordered by how much rests on them.
`Obstacle` records the mechanism, not a guess: `paywall` means a landing page was served
in place of the PDF on a re-test, not that access was assumed to be blocked.

<!-- BEGIN GENERATED: sources-unretrieved (devtools.render_research_tables) -->

| Source | Year | Where | Obstacle | What rests on it |
| --- | --- | --- | --- | --- |
| **[Arslanov–Bui 2025]** Note on “efficient packings of unit squares in a large square” | 2025 | Discrete Comput. Geom. | paywall | Current continuation of the Kearney-Shiu delta_n / n_r line. |
| **[MacIver 2026 n17 artifacts]** Supporting C1-C14 certificates, exact ledger, and theorem replay for the seventeen-square lower-bound manuscript | 2026 | Supporting computational artifacts cited by an author-hosted manuscript | unpublished | Independent replay of the historical source claim s(17), s(18) > (40sqrt(2)+19)/17 + 1/200 and assessment of the deformed-scaffold conditional counting method. Neither current verified 459/100 lower bound depends on these artifacts. |
| **[Plakhta 2021]** Configuration spaces of squares in a rectangle | 2021 | Algebraic & Geometric Topology 21, 1445-1478 | bot-blocked | H-032’s literature routing for affine Morse-Bott analysis of square configuration spaces in a rectangle; it is context and method, not a classification of the exact optimal-moduli spaces asked there. |
| **[Gardner 1979]** Mathematical Games | 1979 | Scientific American, Oct 1979 (also Nov 1979, Mar 1980, Nov 1980) | print only | Origin of the conjecture Stromquist settled. |
| **[BSST 1940]** The dissection of rectangles into squares | 1940 | Duke Math. J. 7, 312-340 | paywall | The Smith-diagram correspondence, currently sourced to squaring.net -- an excellent specialist source but a secondary one. The rationality argument that makes the non-transferability section decisive does not depend on it. |
| **[Markót 2004]** Optimal Packing of 28 Equal Circles in a Unit Square - The First Reliable Solution | 2004 | Numerical Algorithms | paywall | Calibration only. Its successor, Markót 2021, is archived and carries the same method at n = 31, 32, 33. |
| **[Gustafsson–Thulin 1980]** Problem Ronden | 1980 | Ronden (Swedish periodical), Apr/Sep/Dec 1980 | obscure periodical | The independent 1980 rediscovery of Trump’s packing. Priority is Trump’s regardless; this would only settle the rediscovery’s details. |
| **[Hämäläinen 1980]** Correspondence, 20 April 1980 | 1980 | private correspondence | private correspondence | The optimal 45-degree packing of 11 squares realising the Theorem 3 bound. |

<!-- END GENERATED: sources-unretrieved -->

**What this list is for.** It is the fact-checking boundary of this research.
Every claim in this document either traces to a file in `resources/` — where the
original PDF and its extraction sit side by side, with a cleaned transcription or an
explicitly bounded reading aid — or traces to something in the table above, and is
marked **[secondary]** where it does.
A reader auditing a claim should be able to tell which case they are in without leaving
the repository.

Recovering Stromquist’s memoranda closes the largest provenance gap, but the memoranda
do not close the 2003 proof gap: Memo III asserts the unrestricted lower bound without
the mechanism needed to check it.
Exp-017 instead supplies an explicitly source-distinct exact repair.
The highest-priority remaining acquisition is Arslanov–Bui (2025); the Chung–Graham
2009/2020 asymptotic papers were archived on 2026-10-05. El Moumni (1999) and Trump
(2023) are now retained; the claims visible in those sources remain bounded to the
published small-`n` statements and one arrangement’s local structure.

## Methodology

Research began on 2026-08-22 by web search and direct retrieval of primary sources, with
a source-recovery update on 2026-08-27 and numerical or symbolic checks where the
document makes such a claim.

**Primary sources retrieved in full.** Stromquist’s 2003 paper was downloaded as PDF and
its text extracted locally (via `pdfminer.six`, after repairing a broken `cffi`
installation) so that theorem statements, lemma statements, and the reference list could
be read directly rather than through summaries.
This proved essential: the abstract’s mathematical notation is mangled by every
automated summarizer encountered, and one search summary returned arithmetically
impossible constants.

**Independent verification performed.**

- Confirmed `3 + √(1/2) = 3.7071067811865475`,
  `2 + 2√(4/5) = 2 + 4/√5 = 3.78885438199983176…`, and
  `2 + 4√2/3 = 2 + 2√(8/9) = 3.885618083164127`, establishing that the abstract’s two
  forms of the Theorem 3 constant agree.
- Evaluated the degree-8 polynomial at the published side length:
  `P(3.87708359002281) ≈ −6.4 × 10⁻¹³`, consistent to available precision.
- Factored the polynomial symbolically (SymPy): **irreducible over ℚ**, with exactly two
  real roots, the positive one being `3.877083590022814`.
- Computed the 2026-08-25 open interval width: `0.088229208022982…` (re-derived at
  50-digit precision; an earlier draft quoted a float64 value correct only to ~12
  digits).

**Sources that could not be retrieved.** Several primaries remain unavailable through
the routes checked, including Arslanov–Bui (2025), the BSST 1940 paper, Gardner’s print
column, and Hämäläinen’s correspondence; the Chung–Graham papers, long on this list,
were archived on 2026-10-05. Claims that still rest on secondary reporting are marked as
such and flagged in [Open Questions](#open-questions).

**Link validation.** All 30 cited URLs were re-checked with `curl` after the third pass.
Twenty-eight return HTTP 200. Two return bot-blocking codes to automated checkers but
are valid in a browser: ScienceDirect (403) and YouTube (429). Two defects found in the
first pass were fixed: a citation pointing at the wrong Electronic Journal of
Combinatorics article, and a dead author-hosted copy of Erdős–Graham (1975) — the latter
now resolves to the Stanford technical report CS-TR-75-483, which is live.

**Second research pass (same day).** The strategy catalogues, the squared-square
section, and the Kirchhoff transferability assessment were added in a second pass.
The Smith-diagram correspondence was checked line by line against squaring.net’s
exposition rather than reproduced from memory or from the briefing; the priority
question (Sprague vs.
the Trinity Four) was checked separately and the briefing’s attribution corrected.
The non-transferability argument rests on four independent conditions, of which the
rationality objection is self-contained and decisive: it follows from the linearity of
Kirchhoff’s laws together with the degree-8 irreducibility established in the first
pass. The `n = 23` question left open after the first pass was resolved.

**Third research pass (bead-tracked).** Work was decomposed into a tbd epic hierarchy so
that no strand is lost, and this pass executed the highest-priority beads.
It produced the exact construction data, resolved the Gensane–Ryckelynck question from
the catalogue’s own cited provenance, and overturned this document’s earlier claim that
rigorous interval branch-and-bound was untried.
All contact equations and derived constants were numerically checked at 40-digit
precision with mpmath; residuals are below `10⁻³²` throughout.

**Fourth pass — technical review and remediation (same day).** The document was reviewed
end to end against its own archive, every substantive claim class was rechecked, and the
findings were applied here rather than kept in a separate review document.
What that pass changed:

- **Rechecked independently** with exact SymPy polynomial operations and 50-digit mpmath
  arithmetic: irreducibility, real-root counts, and resultant eliminations were exact;
  the contact equations, closed form, tilt angle, derived constants, and Stromquist
  constants were numerical checks with residuals below `10⁻⁴⁷`. All held.
  The current exact replay is `uv run --frozen python -m cases.trump11.verify_exact`.
- **Retrieved two sources previously recorded as unavailable.** Springer serves the
  **[Gensane–Ryckelynck 2005]** PDF openly at its `/content/pdf/` URL — the earlier pass
  had fetched the article landing page and concluded paywalled.
  **[Nagamochi 2005]** is open access in the *Electronic Journal of Combinatorics*; its
  citation was in the archived **[Friedman DS7]** reference list the whole time.
  **[Wang–Dong–Li 2016]** was also retrieved.
  All three are archived with their PDF and a faithful `pdfminer.six` extraction;
  cleaned transcriptions are still to be written, and the archive README records that.
  (The extraction again required repairing a broken `cffi` installation.)
- **Read the Gensane–Ryckelynck `n = 11` section directly** and rewrote it from the
  paper: the 14-equation Maple elimination, the polynomial over `ℚ(√2)`, and the fact
  that their claimed “improvement” at `n = 11` is a sharpening of the recorded *number*
  for Trump’s configuration, not a better packing.
  Their published root was numerically checked here to be `cos(45° − a)`, which explains
  why the formula does not look like one for `s(11)`.
- **Corrected five substantive errors**, each recorded in
  [Corrections to Common Summaries](#corrections-to-common-summaries): the Roth–Vaughan
  formula and its attribution, the Kearney–Shiu exponent, the two-stage structure of
  Stromquist’s Theorems 2 and 3, the retrievability conclusions, and the El Moumni
  priority omission.
- **Built the [open-frontier table](#the-open-frontier-what-is-actually-unknown)** by
  parsing the archived record catalogue programmatically for upper bounds, degrees and
  analytic status, and evaluating four lower-bound sources per `n`. Counts quoted in the
  surrounding analysis (65 open cases, 63 governed by Nagamochi, 31 where the grid is
  still the record) were recomputed from the parse rather than estimated.
  The same caveat as the other parsed statistics applies: these are counts of annotation
  text and may miscount entries phrased unusually.
- **Re-checked currency** by search: no change to either `s(11)` bound was found, the
  catalogue’s `n = 11` entry still carries no proof attribution, and no result for
  squares-in-squares has come out of the AlphaEvolve benchmark ecosystem.
  Negative results from search remain weak evidence, per the standard below.

**Confidence.** High for everything sourced to the Stromquist paper (read directly),
Friedman’s survey, Gensane–Ryckelynck (read directly), and the numeric verifications.
The retained Trump note directly supports its source-faithful local-structure and local-
rigidity statements; it does not supply a global optimality proof.
High for the Smith-diagram correspondence and the squared-square history — with the
caveat that these were checked against squaring.net, an excellent specialist source but
still a secondary one; the BSST 1940 primary remains unretrieved (Project Euclid, not
open access), and the rationality objection that makes the section decisive does not
depend on it.
The claims that interval branch-and-bound and SOS certificates have *never*
been applied to `s(11)` are negative results from search, and negative results from
search are weak: they mean nothing was found, not that nothing exists.
The fourth pass supplies a concrete cautionary instance of exactly this: two sources
this document had recorded as *unavailable* turned out to be freely downloadable, one of
them open access in the same journal as much of the rest of the bibliography.
A “not retrievable” conclusion is itself a negative search result and should be
re-tested rather than inherited.

**Fifth pass — recovered Stromquist memoranda (2026-08-24).** The author’s publication
page directly linked all three scans.
Memo III confirms the detailed restricted-angle proof but gives only a one-sentence
assertion of the unrestricted `2 + (4/5)√5` bound.
No memo supplies the later Figure 14 coordinates, cover routing, or a coordinate repair.
The recovery corrects the proof history and source ledger without upgrading the
evidential status of the 2003 lower-bound proof.

**Sixth pass — exact falsification and source-distinct repair (2026-08-24).** Exp-016
certifies a strict escape from the printed Figure 14 set.
Exp-017 changes only `G=(.8,1.85)` to `G'=(.79,1.85)` and certifies the full finite
cover and capacity argument.
The published proof remains false as printed, while the numerical inequality now has an
independent exact computer-assisted certificate in this repository.

**Seventh pass — author-prompted memo review (2026-09-07).** All 47 scanned pages were
visually reviewed against the current explainer.
The [dedicated review](research-2026-09-07-stromquist-memos-and-helper-arguments.md)
corrects the introductory chronology to the 1984 statement and 2003 publication, credits
Memo II’s complete 1984 ten-square proof, and expands the archive’s reading aids.
It retains independently reviewed conditional counting and five-dot obstruction
arguments, plus exact finite controls.
A correction to the six-square case summary distinguishes Kearney–Shiu’s geometric
two-lattice proof from pure five-dot counting.
None of these changes improves a packing bound.

## References

Every key below resolves to a local copy under
[`resources/`](../../../packing/resources/README.md) unless marked **[not retrieved]**.
Local stems are given as `papers/<stem>` or `web/<stem>`. Papers normally have a PDF,
cleaned Markdown, and faithful raw extraction; the image-only Stromquist memoranda
instead have explicitly bounded reading aids and unedited raw OCR.

### Core literature on `s(n)`

- **[Stromquist 2003]** — Walter Stromquist, “Packing 10 or 11 Unit Squares in a
  Square,” *Electron. J. Combin.* **10** (2003), #R8.
  [Online](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v10i1r8) ·
  local `papers/stromquist-2003-packing-10-or-11-unit-squares`. *The central paper; read
  in full during this research.*
- **[Friedman DS7]** — Erich Friedman, “Packing Unit Squares in Squares: A Survey and
  New Results,” *Electron.
  J. Combin.*, Dynamic Survey DS7. Last substantive revision 14 Aug 2009; the archived
  HTML also carries a **corrigendum dated 1 March 2023** correcting the typeset
  Montgomery exponent to `(3−√3)/2`, which is the form used above.
  [Online](https://www.combinatorics.org/files/Surveys/ds7/ds7v5-2009/ds7-2009.html) ·
  local `papers/friedman-ds7-packing-unit-squares-in-squares`,
  `web/friedman-ds7-survey-2009-html`.
- **[Kearney–Shiu 2002]** — M. J. Kearney and P. Shiu, “Efficient packing of unit
  squares in a square,” *Electron.
  J. Combin.* **9** (2002), #R14.
  [Online](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v9i1r14) ·
  local `papers/kearney-shiu-2002-efficient-packing-unit-squares`. *Duality method;
  first published proof that `s(6) = 3`, and treats `s(7)`.*
- **[Bentz 2010]** — Wolfram Bentz, “Optimal Packings of 13 and 46 Unit Squares in a
  Square,” *Electron. J. Combin.* **17** (2010), #R126.
  [Online](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v17i1r126/pdf/)
  · local `papers/bentz-2010-optimal-packings-13-and-46`.
- **[Bentz 2016]** — Wolfram Bentz, “Optimal Packings of 22 and 33 Unit Squares in a
  Square,” arXiv:1606.03746. [Online](https://arxiv.org/abs/1606.03746) · local
  `papers/bentz-2016-optimal-packings-22-and-33`. *Continuously varying families of
  unavoidable sets.* **On the date:** cited throughout this document by its arXiv year,
  2016; **[Kingbird]** dates the proof October 2018 and the companion tooling document
  once wrote “Bentz 2018”. Same result, three defensible dates — arXiv 2016 is the
  convention here.
- **[Arslanov et al.]** — M. Z. Arslanov, S. A. Mustafin, Z. K. Shangitbayev, “Improved
  packings of n(n−1) unit squares in a square,” *Electron.
  J. Combin.* **28**(4).
  [Online](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v28i4p22/pdf/)
  · local `papers/arslanov-improved-packings-n-n-1`.
- **[Gensane–Ryckelynck 2005]** — T. Gensane and P. Ryckelynck, “Improved Dense Packings
  of Congruent Squares in a Square,” *Discrete Comput.
  Geom.* **34** (2005) 97–109.
  [Article](https://link.springer.com/article/10.1007/s00454-004-1129-z) ·
  [open PDF](https://link.springer.com/content/pdf/10.1007/s00454-004-1129-z.pdf) ·
  local `papers/gensane-ryckelynck-2005-improved-dense-packings`. *The inflation /
  stochastic-billiard algorithm; the 14-equation elimination and the `ℚ(√2)` polynomial
  for `cos(45° − a)`.* **Retrieved and read in full** — earlier passes recorded it as
  paywalled after fetching the article landing page rather than the `/content/pdf/` URL.
- **[Nagamochi 2005]** — Hiroshi Nagamochi, “Packing Unit Squares in a Rectangle,”
  *Electron. J. Combin.* **12** (2005), #R37 (submitted 29 Sep 2004, published 30 Jul
  2005).
  [Online](https://www.combinatorics.org/ojs/index.php/eljc/article/view/v12i1r37) ·
  local `papers/nagamochi-2005-packing-unit-squares-in-a-rectangle`. *The general
  rectangle theorem, the closed-form lower bound for every `N ≥ 4`, and the
  `s(n²) = s(n²−1) = s(n²−2) = n` corollary.* **Open access** — an earlier pass of this
  research recorded it as unlocated, which was wrong.
  **Corrected 2 October 2026:** its Lemma 1 is false for every container with `a > 3`
  and `b > 2` (Karakuş 2026), so the rectangle theorem and its corollaries are unproved
  by this paper; see the
  [correction under the general bound](#nagamochis-general-lower-bound--the-only-closed-form-bound-beyond-area).
- **[El Moumni 1999]** — Said El Moumni, “Optimal Packings of Unit Squares in a Square,”
  *Studia Sci. Math. Hungar.* **35** (1999), no.
  3–4, 281–290. [Institutional volume scan](https://real-j.mtak.hu/5478/), article at
  PDF pages 287–296; local `papers/el-moumni-1999-optimal-packings-unit-squares`. This
  is the earliest located publication asserting `s(7) = s(8) = 3` and `s(15) = 4`; D-344
  through D-347 block a source-faithful replay of its printed `n = 7` route, while later
  independent proofs establish the values.
- **[Trump 2023]** — Walter Trump, “Packing of 11 unit squares in a square with minimum
  size.” [Author page](https://trump.de/square-packing/index.htm) · local
  `papers/trump-2023-packing-11-unit-squares`. The retained author copy describes the
  displayed arrangement’s local rigidity; it does not establish global optimality.
- **[Gardner 1979]** — Martin Gardner, “Mathematical Games,” *Scientific American*,
  October 1979 (also Nov 1979, Mar 1980, Nov 1980). Origin of the conjecture.
  **[not retrieved]** — print.
- **Pertti Hämäläinen**, correspondence, 20 April 1980 — the optimal 45° packing of 11
  squares. **[not retrieved]** — cited by **[Stromquist 2003]**.
- **[Stromquist 1984]** — Walter R. Stromquist, “Packing Unit Squares Inside Squares,”
  I–III, Daniel H. Wagner, Associates internal memoranda, September 11, October 15, and
  November 15, 1984. [Memo I](https://www.walterstromquist.com/papers/squares1.pdf) ·
  [Memo II](https://www.walterstromquist.com/papers/squares2.pdf) ·
  [Memo III](https://www.walterstromquist.com/papers/squares3.pdf) · local
  `papers/stromquist-1984-packing-unit-squares-inside-squares-*`. *Memo III proves the
  restricted `0°/45°` result and only asserts the unrestricted bound; it does not repair
  the 2003 Figure 14 proof.*

### Rigorous computational methods (the certification frontier)

- **[Montanher et al. 2018]** — T. Montanher, A. Neumaier, M. C. Markót, F. Domes, H.
  Schichl, “Rigorous packing of unit squares into a circle,” *J. Global Optim.*
  [Online](https://pmc.ncbi.nlm.nih.gov/articles/PMC6394747/) · local
  `web/montanher-2018-rigorous-packing-unit-squares-circle`. *Interval branch-and-bound
  with sentinels; the rigorous frontier for rotating unit squares, at `n = 3`.*
- **[Markót 2004]** — M. C. Markót, “Optimal Packing of 28 Equal Circles in a Unit
  Square — The First Reliable Solution,” *Numerical Algorithms*.
  [Online](https://link.springer.com/article/10.1023/B:NUMA.0000049472.75023.0a) ·
  **[not retrieved]**.
- **[Markót 2021]** — M. C. Markót, “Improved interval methods for solving circle
  packing problems in the unit square,” *J. Global Optim.* **81** (2021).
  [Online](https://pmc.ncbi.nlm.nih.gov/articles/PMC8550790/) · local
  `web/markot-2021-improved-interval-methods-circle-packing`. *Optimality proofs for 31,
  32 and 33 circles.* **Open access** — an earlier pass recorded it unretrieved without
  testing.

### Transversal / hitting-set theory

- **[Basic-Slivkova 2018]** — Bojan Bašić and Anna Slivková, “On optimal piercing of a
  square,” *Discrete Applied Mathematics* **247** (2018), 242–251.
  [Online](https://doi.org/10.1016/j.dam.2018.03.048) · local
  `papers/basic-slivkova-2018-optimal-piercing-square`. *Defines the piercing number of
  all unit-square poses in a square, applies it directly to `s(n)`, and derives a
  case-specific `n=61` bound that is weaker than Nagamochi’s 2005 general bound.*
- **[Caoduro–Sebő]** — Marco Caoduro and András Sebő, “Packing, Hitting, and Colouring
  Squares,” arXiv:2206.02185. [Online](https://arxiv.org/abs/2206.02185) · local
  `papers/caoduro-sebo-packing-hitting-colouring-squares`. *`τ/ν ≤ 6` for unit squares
  under arbitrary rotation.*
- **[Wegner-CE 2026]** — “Counterexamples to Wegner’s Conjecture for Rectangles,”
  arXiv:2606.17854. [Online](https://arxiv.org/abs/2606.17854) · local
  `papers/wegner-counterexamples-rectangles`. *Refutes `τ ≤ 2ν − 1` for rectangles;
  squares untouched.*
- **[Martin 2000]** — Greg Martin, “Compactness Theorems for Geometric Packings,”
  arXiv:math/0005054. [Online](https://arxiv.org/abs/math/0005054) · local
  `papers/martin-2000-compactness-theorems-geometric-packings`.

### Asymptotic wasted-space literature

- **[Erdős–Graham 1975]** — P. Erdős and R. L. Graham, “On packing squares with equal
  squares,” *J. Combin.
  Theory Ser. A* **19** (1975), 119–123; this copy is Stanford tech report CS-TR-75-483.
  [Online](http://i.stanford.edu/pub/cstr/reports/cs/tr/75/483/CS-TR-75-483.pdf) · local
  `papers/erdos-graham-1975-on-packing-squares-with-equal-squares`.
- **[Roth–Vaughan 1978]** — K. F. Roth and R. C. Vaughan, “Inefficiency in packing
  squares with unit squares,” *J. Combin.
  Theory Ser. A* **24** (1978), 170–186 (received 1 Nov 1976; Imperial College London).
  [Online](https://www.sciencedirect.com/science/article/pii/0097316578900055) · local
  `papers/roth-vaughan-1978-inefficiency-packing-squares`. *The only lower bound in the
  asymptotic literature.* **Retrieved 2026-08-22**; ScienceDirect still refuses
  automated clients, so the copy was supplied directly.
  The archived transcription is deliberately **partial** — abstract, introduction and
  Theorem read from the page image; the 1978 scan’s OCR is too degraded to transcribe
  Sections 2–7 without reconstructing mathematics.
- **[McClenagan 2026]** — Rory McClenagan, “Optimally Packing a Large Square by Unit
  Squares,” arXiv:2602.01484. [Online](https://arxiv.org/abs/2602.01484) · local
  `papers/mcclenagan-2026-optimally-packing-large-square`.
- **[Wang–Dong–Li 2016]** — Shuang Wang, Tian Dong, Jiamin Li, “A New Result on Packing
  Unit Squares into a Large Square,” arXiv:1603.02368 (Jilin University).
  [Online](https://arxiv.org/abs/1603.02368) · local
  `papers/wang-dong-li-2016-new-result-packing-unit-squares`. *The `O(x^{5/8})` step,
  for both the packing-waste and covering-waste problems.*
- **[Arslanov–Bui 2025]** — M. Z. Arslanov, H. D. Bui, “Note on ‘efficient packings of
  unit squares in a large square’,” *Discrete Comput.
  Geom.* (2025),
  [doi:10.1007/s00454-025-00767-w](https://doi.org/10.1007/s00454-025-00767-w).
  **[not retrieved]** — Springer; cited by **[Waste-0.6 2025]**. *Current continuation
  of the Kearney–Shiu `δₙ`/`n_r` line.*
- **[Good-Squares 2025]** — “Square Packing with Asymptotically Smallest Waste Only
  Needs Good Squares,” arXiv:2504.09489. [Online](https://arxiv.org/pdf/2504.09489) ·
  local `papers/square-packing-good-squares-2504.09489`.
- **[Waste-0.6 2025]** — “Square packing with O(x^0.6) wasted area,” arXiv:2508.04603.
  [Online](https://arxiv.org/pdf/2508.04603) · local
  `papers/square-packing-x06-wasted-area-2508.04603`.

### Record catalogues (where the numbers actually live)

- **[Kingbird]** — “Squares in Squares,” exact minimal polynomials, rigidity flags, SVG
  layouts. [Online](https://kingbird.myphotos.cc/packing/squares_in_squares.html) · local
  `web/kingbird-squares-in-squares`.
- **[Kingbird-compared]** — “Older / Alternative Packings”: which record fell to which
  method, and when.
  [Online](https://kingbird.myphotos.cc/packing/squares_in_squares__compared.html) ·
  local `web/kingbird-squares-in-squares-compared`.
- **[Ellsworth SVG]** — `square-11.svg`. Its XML comments carry David Ellsworth’s
  provenance notes, the two contact equations, the derived constants, and the
  exact-solution history.
  **The single most information-dense source found on this case.**
  [Online](https://kingbird.myphotos.cc/packing/square-11.svg) · local
  `papers/kingbird-square-11-provenance.svg`.
- **[Friedman Center]** — Erich Friedman’s Packing Center, squares page.
  [Online](https://erich-friedman.github.io/papers/squares/squares.html) · local
  `web/friedman-packing-center-squares`.
- **[Kingbird]** is also the clearest source on *proof status*: entries carry an
  explicit “Proved by …” line where one exists, and `n = 11` carries none.
  Its records are live — several were improved by David Ellsworth as recently as
  February 2026.
- **[Wikipedia]** — “Square packing.”
  [Online](https://en.wikipedia.org/wiki/Square_packing) · local
  `web/wikipedia-square-packing`.

### The squared-square dissection tradition (a different problem, for contrast)

- **[BSST 1940]** — R. L. Brooks, C. A. B. Smith, A. H. Stone, W. T. Tutte, “The
  dissection of rectangles into squares,” *Duke Math.
  J.* **7** (1940), 312–340. [Online](https://projecteuclid.org/euclid.dmj/1077492259) ·
  **[not retrieved]**.
- **[squaring.net BSST]** — the precise Smith-diagram correspondence.
  [Online](http://www.squaring.net/history_theory/brooks_smith_stone_tutte_II.html) ·
  local `web/squaring-net-brooks-smith-stone-tutte-II`.
- **[squaring.net Sprague]** — priority for the first published perfect squared square.
  [Online](http://www.squaring.net/history_theory/sprague.html) · local
  `web/squaring-net-sprague`.
- **[CPSS 2013]** — “Compound Perfect Squared Squares of the Order Twenties,”
  arXiv:1303.0599. [Online](https://arxiv.org/abs/1303.0599) · local
  `papers/compound-perfect-squared-squares-1303.0599`.
- [squaring.net — Simple Perfect Squared Squares, Order 21](http://www.squaring.net/sq/ss/spss/o21/spsso21.html)
  — Duijvestijn’s unique lowest-order example.
- [Trinity Mathematical Society — The Squared Square](https://tms.soc.srcf.net/about-the-tms/the-squared-square/)
- [Wolfram MathWorld — Perfect Square Dissection](https://mathworld.wolfram.com/PerfectSquareDissection.html)

### Expository

- [xkcd 2740, “Square Packing”](https://www.explainxkcd.com/wiki/index.php/2740:_Square_Packing)
- [Stand-up Maths, “The Insane World of Polygon Packings”](https://www.youtube.com/watch?v=jWT08JVb-fk)
- [Wikimedia Commons: Packing 11 unit squares in a square with side length 3.87708359…](https://commons.wikimedia.org/wiki/File:Packing_11_unit_squares_in_a_square_with_side_length_3.87708359....svg)

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
