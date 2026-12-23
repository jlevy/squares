# Tessera’s Four Lower Bounds at 1012 to 1015 and a Uniform Comparison of Contraction Budgets (#1402): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1402](https://github.com/jlevy/squares/issues/1402) (“Four strict lower bounds at
1012–1015 and sharper uniform contraction budgets: registration request”), filed
2026-12-23T22:37:37Z by the GitHub account `Tessera868`, with no comment when read.
Its credit line is “Tessera, after Poojan Vachharajani, Joost de Winter, and cyanseek”.

**Source: not read.** The issue’s material is one GitHub attachment,
`Tessera_Contraction_Proofs.zip`, with a stated SHA-256 of `0fb6767b…fdb3c`. This
session’s proxy refused the download (HTTP 403) on the one attempt made, and no other
route was tried. No note, table or program of the source was opened.
**This is a review of the claim as the issue’s text states it, measured against the
results `main` holds.** It cannot verify the four bounds, and it says below exactly what
the missing material is needed for.

**Reviewer:** `lane-r1402`, Claude (Anthropic).
The plan and controls were pushed before any checker was written.
The issue says OpenAI’s ChatGPT Dot and GPT-6.2 Astra agents assisted it; see
[AI Statement](#ai-statement) for the overlap with the inputs.

The issue makes two claims for unit squares with free rotations and disjoint interiors:

- **Claim 1, four strict lower bounds:** $s(1012) > 31.863002$, $s(1013) > 31.890696$,
  $s(1014) > 31.918333$ and $s(1015) > 31.945913$. These are the counts $32^2 - d$ for
  $d = 12, 11, 10, 9$.
- **Claim 2, a uniform comparison:** “the full budget with $w = 8$, $\beta = 0.0061$
  strictly dominates `T-462`’s $w = 4$, $\beta = 0.0103$ when $k \ge 42$ and
  $0 < x \le 0.015(1.0061k - 29.44)$”.

Claim 1 is derived, the issue says, from `T-443`’s measure, `T-458`’s contraction and
`T-462`’s line reserve, with three changes to the geometry: (a) a trapezoid integral in
the rotation-loss term evaluated exactly; (b) a central inset of $10.75$ in place of
$10.72$, which lets the contraction parameter reach $0.05$ in place of $0.015$; and (c)
a “matched-angle rule that cancels terms in the projection budget and permits a simpler
strict guard”, which the issue calls the principal improvement.

## Verdict

**The four bounds are not checked.
Nothing found here contradicts them, and nothing `main` holds proves them.**

| Claim | Verdict | How |
| --- | --- | --- |
| 1, four bounds | **not checked** | the three changes they rest on are stated only in the attachment |
| 1, do they follow from what `main` holds? | **no, verified here** | exact exclusion over the whole audited domain of `main`’s inequality, at each of the four counts |
| 1, what `main`’s inequality does give | **verified here** | $s(1013) > 31.890317$, $s(1014) > 31.918123$, $s(1015) > 31.945818$, each with an exact positive margin; nothing at 1012 |
| 1, consistency | **verified here** | each claim is below every standing upper bound and above every standing lower bound |
| 2, under `main`’s inequality | **verified here** | two polynomial inequalities, decided for every real $k > 36.46$, and 1,077 points evaluated directly |
| 2, under the source’s own modified budget | **not checked** | the modified budget is stated only in the attachment |
| The inputs (`T-443`, `T-458`’s inequality, the line reserve) | **not checked** here | taken from `main` |

Four things the owner and the author should know before the detail:

- **This is new geometry, not new parameters.** `T-462` kept de Winter’s inequality and
  changed $w$ and $\beta$. Each of the four bounds here is provably out of reach of that
  inequality for every admissible parameter (finding F1), so each needs at least one of
  the three changes. A review with the source is an audit of a modified proof, comparable
  in kind to the review behind `T-458`.
- **Part of the gain needs no change at all.** `main`’s inequality, with parameters
  neither `T-458` nor `T-462` used, already gives bounds at 1013, 1014 and 1015 that are
  above everything `main` states there (finding F2). The claims exceed those by
  $3.8 \times 10^{-4}$, $2.1 \times 10^{-4}$ and $9.5 \times 10^{-5}$.
- **The comparison in claim 2 is true of the inequality `main` holds**, and from
  $k = 38$, not only from 42 (finding F4).
- **The material is an attachment, not a repository at a commit.** Its digest could not
  be confirmed here (finding F7).

Credit, kind, registration and the re-audit of the inputs are the owner’s decisions and
are listed under [Questions for the Owner](#questions-for-the-owner).

## What `main` Holds That the Claim Builds On

**Verified by reading** `packing/frontier/results.yaml` and the reviews of issues 1352
and 1379.

- **`T-443`** (Poojan Vachharajani, #1331, `V3/C3`): a measure on $[0, k]^2$ of mass
  $k^2 - \sigma$, $\sigma = 2197817169088645079/312500000000000000$, giving every unit
  square mass at least 1, for $k \ge 22$.
- **`T-458`** (Joost de Winter, #1352, `V3/C2`): a contraction of the square that turns
  the measure into a bound.
  Its Section 7 inequality, as the 1379 review states it: for integer $k \ge 29$,
  $w > 0$ with $2a_0 + 2w \le k$ and $a_0 = 10.72$, $0 < e \le 0.015$,
  $0 < \beta \le 0.014$ and the guard $\beta > 0.0325/w + e(0.13 + 0.208\beta)$, the
  inequality $2eC - e^2D > d - \sigma$ implies $s(k^2 - d) > k - eM$. Here
  $W = k - 2a_0 - w$, $M = W + \beta k$, and $C$ and $D$ are the expressions of that
  review.
- **`T-462`** (`cyanseek`, #1379, `V3/C2`): the same inequality with other parameters
  and the line reserve $J_0 = 31.06575 + (k - 29)G_0$, confirmed from the board.
  Its general statement: for $k \ge 32$ and $0 < x \le 0.015(1.0103k - 25.44)$,
  $d \le \sigma + 2(k - 13.864)x - x^2$ implies $s(k^2 - d) > k - x$.
- **`T-180`** (Hiroaki Hosono, `V3/C3` in `results.yaml`): the closed form $a(N)$ for
  every non-square $N \ge 49$.

This review writes “`main`’s inequality” for the Section 7 inequality with the reserve
$31.06575 + (k - 29)G_0$ on the domain above.
The board aggregates are read from the 1379 packet’s receipt, whose formulas for $A$,
$V$, $S$, $G_0$ and the line integral this lane’s program reproduces at all eight sides
it holds.

## The Four Counts: What `main` Holds and the Gain of Each Claim

**Verified here** (`r1402_check.py standing`), from `results.yaml`,
`devtools.assemble_n1024_lower_bounds` and the published manifest of
`corpus/n-325-1024/witnesses/v1` (SHA-256 `f99bcc1a120e67de…44e5`).

| $n$ | $d$ | Standing lower bound on `main` | `main`’s inequality reaches | Claimed | Gain over standing | Gain over reach | Upper bound |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | --- |
| 1012 | 12 | $31.856494842360$ (`T-180`) | nothing | 31.863002 | 0.006507158 | (all of it) | 32 (integer grid) |
| 1013 | 11 | $31.873240317431$ (`T-180`) | 31.890317 | 31.890696 | 0.017455683 | 0.000379 | 32 (integer grid) |
| 1014 | 10 | $31.918016476703$ (`T-462`, general statement) | 31.918123 | 31.918333 | 0.000316524 | 0.000210 | 32 (integer grid) |
| 1015 | 9 | $31.945689935984$ (`T-462`, general statement) | 31.945818 | 31.945913 | 0.000223065 | 0.000095 | 32 (integer grid) |

Standing values are rounded down and gains rounded up.
“Reaches” is the next section’s result.

What each result on `main` gives at these counts:

| $n$ | `T-180` | `T-458`’s family | `T-462`, row a | `T-462`, general statement at the least $x$ |
| ---: | ---: | ---: | ---: | ---: |
| 1012 | 31.856494842360 | outside its range | outside its range | needs $x = 0.1375$, limit $0.103344$ |
| 1013 | 31.873240317431 | outside its range | outside its range | needs $x = 0.1097$, limit $0.103344$ |
| 1014 | 31.889976409166 | 31.917583748363 | 31.917948422043 | 31.918016476703 |
| 1015 | 31.906703133320 | 31.945361526141 | 31.945603289299 | 31.945689935984 |

- **The issue’s comparison column is `T-180`, to the digit.** Its four values equal
  $a(n)$ rounded down at 12 places.
  At 1014 and 1015 `main` holds more than `T-180`, through `T-462`, so the gains over
  `main` there are $3.2 \times 10^{-4}$ and $2.2 \times 10^{-4}$, not the $0.0284$ and
  $0.0392$ the table suggests (finding F5).
- **The issue’s two “fixed-parameter full `T-458`” figures are right.**
  $31.918073813363$ and $31.945726213147$ are the smaller roots of
  $2eC - e^2D = d - \sigma$ at `T-458`’s own $w = 4$, $\beta = 0.01$ and reserve 31, to
  12 places, and every hypothesis holds there (finding F3).
- **The issue is right that `T-462`’s range stops at 1014.** The claims at 1012 and 1013
  need $x = 0.136998$ and $0.109304$, above $0.103344$.
- **Upper bounds.** The manifest holds the integer grid, side 32, at every count from
  1012 to 1024, and $s$ is nondecreasing, so 32 is the least standing upper bound for
  each of the four. The gaps left would be $0.136998$, $0.109304$, $0.081667$ and
  $0.054087$.

## How Far `main`’s Inequality Reaches

**Verified here** (`r1402_check.py reach`), in exact `Fraction` arithmetic at $k = 32$.

For each count the program finds parameters by a float search along the guard boundary,
then certifies a six-place side exactly.
It then proves that no admissible parameter certifies a side two units of the sixth
place higher, or the claim itself.
The proof splits the rectangle of $(w, \beta)$ into boxes and discards a box when
$e > 0.015$ on all of it, or the guard fails on all of it, or an upper bound of the
margin is not positive.

| $n$ | Certified from `main`’s inequality | With $(w, \beta, e)$ | Exact margin | Excluded | Claim excluded |
| ---: | ---: | --- | ---: | ---: | --- |
| 1012 | nothing | none admissible |  |  | yes: $x < 0.130299$ for every admissible parameter, and the claim needs $0.136998$ |
| 1013 | $s > 31.890317$ | $(3.6,\ 0.0110122,\ 0.0149996)$ | $1.7 \times 10^{-5}$ | 31.890319, 27,689 boxes | yes, 887 boxes |
| 1014 | $s > 31.918123$ | $(4.078,\ 0.0095618,\ 0.0120621)$ | $1.4 \times 10^{-5}$ | 31.918125, 157,331 boxes | yes, 4,903 boxes |
| 1015 | $s > 31.945818$ | $(4.247,\ 0.008736,\ 0.0082187)$ | $2.6 \times 10^{-5}$ | 31.945820, 151,931 boxes | yes, 7,503 boxes |

- **The three certified bounds follow from results `main` holds**, given the inputs:
  each row meets every hypothesis of the inequality.
  With the weaker reserve 31 the certified sides are 31.890316, 31.918122 and 31.945818.
- **The bound at 1013 is at the edge of the domain**, $e = 0.0149996$ against the limit
  $0.015$, which is why the issue’s wider range for $e$ matters most there and at 1012.
- **The exclusion is a proof about the inequality, not about $s$.** It shows that the
  claims need more than `main`’s inequality; it says nothing about whether they are
  true.

## The Three Changes, Without the Notes

None of the three could be read.
What follows is the reviewer’s own derivation from the 1352 review’s account of de
Winter’s Sections 2 to 7, written to say what each change has to establish.

### (a) The Trapezoid Integral

**Derived and verified here** (`r1402_check.py derive`, SymPy and an exact spot check);
that this is the source’s change is an inference from one sentence of the issue.

The contraction is $F' = 1 - b - eh$ with $b = \beta e$ and $h$ the unit trapezoid on
$[a_0, k - a_0]$ with ramps of width $w$. The turning-area estimate of Section 5 bounds
$\int h \circ F^{-1}$ by $W$. Exactly,

$$\int h = W, \qquad \int h^2 = W - \frac{w}{3}, \qquad \int h \circ F^{-1} = \int hF' = (1 - b - e)W + \frac{ew}{3}.$$

So the bound $W$ can be lowered by $(b + e)W - ew/3$, which is positive and of first
order in $e$; in the budget it is multiplied by $2e \cdot 0.13(1 + e)$, so the gain is
of second order. In the reviewer’s reading it raises the reachable side by
$5 \times 10^{-6}$ to $1 \times 10^{-5}$ at these counts (see the bracket below).
It is sound as a change if the rest of the midpoint estimate is kept, and it is too
small to account for any of the four claims.

### (b) The Inset 10.75 and $e \le 0.05$

**The one necessary condition was verified here; the rest is a list.**

Section 2 needs a tile whose preimage centre has $h > 0$ to lie inside the central strip
$(10, k - 10)$, which holds when $(1/\sqrt2)/(1 - b - e) < a_0 - 10$.

| $a_0$ | $e$ | $\beta$ | Half-width of the preimage | Must be below | Holds |
| ---: | ---: | ---: | ---: | ---: | --- |
| 10.72 | 0.015 | 0.014 | 0.71803 | 0.72 | yes |
| 10.72 | 0.018 | 0.014 | 0.72025 | 0.72 | no |
| 10.72 | 0.05 | 0.0061 | 0.74456 | 0.72 | no |
| 10.75 | 0.05 | 0.014 | 0.74487 | 0.75 | yes |
| 10.75 | 0.058 | 0.0061 | 0.75093 | 0.75 | no |

With $a_0 = 10.72$ the condition allows $b + e < 0.017907$, and with $10.75$ it allows
$b + e < 0.057191$. So the issue’s pairing of $10.75$ with $0.05$ is what this condition
gives. It is necessary, not sufficient: these other constants of `main`’s inequality are
bounds taken at $e \le 0.015$ or depend on $a_0$, and each has to be re-derived.

- **The factor $1.015$** in the turning flux is $1 + e$ at its largest; at $0.05$ it
  reads $1.05$.
- **The term $0.51/w$** bounds $1/(2w(1 - b - e))$, which needs $1 - b - e > 50/51$. It
  fails at $e = 0.05$; $0.53/w$ would hold.
- **The constant $0.708$** needs $(0.708(1 - b))^2 > 1/2$. It holds for $b$ up to
  $0.05 \times 0.025$, so for every $\beta \le 0.014$.
- **The slice length** below $2(a_0 - 10)$ becomes $1.5$ in place of $1.44$. The window
  of 15 tenth-cells behind the line reserve still covers a slice that long, with nothing
  to spare where $1.44$ left $0.06$, and the boundary case of Section 6 moves from
  $10.72$ to $10.75$. The reserve $31.06575$ has to be re-confirmed for the new inset.
- **$W$ and $M$** fall by $0.06$, and $2a_0 + 2w \le k$ tightens by $0.06$. The wider
  inset costs reach wherever $e \le 0.015$ already suffices.

### (c) The Matched-Angle Rule

**Not checked, and the claims stand or fall on it.**

In Section 3 the proof chooses, for each packed tile $U$ of orientation $\phi$, a unit
tile $Q$ of orientation $\theta$ inside the preimage of $U$. The choice is the prover’s,
so a different rule is legitimate.
It is not an assumption about the packing, provided the rule is proved for every tile a
packing can contain.
A review with the source has to establish four things:

- **The rule is defined for every configuration.** Every $\phi \in [0, \pi/4]$ after the
  symmetry reduction, and every pair of ramp values $(h(X_x), h(X_y))$ at the centre:
  one coordinate active, both active with different values, both on a ramp.
  A rule proved only where the two values agree, or only at the angle where terms
  cancel, would leave the other tiles of a packing uncovered.
- **$Q$ lies strictly inside the preimage for all four edge normals**, both signs of the
  offset included. In de Winter’s proof the negative-offset case is where the guard’s
  term $e(0.13 + 0.208\beta)$ comes from; a “simpler strict guard” has to say where that
  term went.
- **Every later use of $\phi - \theta$ is re-derived.** The turning flux uses
  $\phi \ge \theta$ and $\phi - \theta \le e s a H$; the chord-shortening estimate
  multiplies by the same bound; the shortened-chord midpoint lemma uses
  $c_\phi + s_\phi - (c + s) \le \phi - \theta$; and the line-mass case analysis uses
  $Q = R$ when $H = 0$. A rule that turns $Q$ further changes each of these, and the
  constant $0.13$ with them.
- **Strictness.** The strict conclusion comes from lowering $e$ slightly, which must
  preserve the new guard.

## Claim 2, the Uniform Comparison

**Verified here under `main`’s inequality** (`r1402_check.py dominance`); the source’s
“full budget” may be its own modified one, and that reading is not checked.

Write $B_p(k, x) = 2(x/M_p)C_p - (x/M_p)^2D_p$ for a parameter pair $p = (w, \beta)$:
the largest $d - \sigma$ the inequality allows at the bound $k - x$. The range in the
claim is $e \le 0.015$ for $p = (8, 0.0061)$, since $M = 1.0061k - 29.44$ there.

- **Hypotheses for $(8, 0.0061)$.** $2a_0 + 2w = 37.44$, so $k \ge 38$. The guard at
  $e = 0.015$ holds with $6.8 \times 10^{-5}$ to spare.
  With $\beta = 0.0060$ it **fails**, by $3.1 \times 10^{-5}$.
- **The comparison.** $B_8 - B_4 = x\,(P(k) - xQ(k))$, so on $0 < x \le X = 0.015M_8$ it
  is positive when $P \ge 0$ and $P - XQ > 0$. Cleared of positive denominators, these
  are a quadratic and a cubic in $k$, tabulated below.
  So the full budget at $(8, 0.0061)$ is strictly above the full budget at
  $(4, 0.0103)$, and above `T-462`’s stated $2(k - 13.864)x - x^2$, for every real
  $k > 36.46$ on the whole range of $x$.
- **Direct evaluation.** At $k = 42$ to $400$ and $x = X$, $X/2$ and $X/1000$, the
  difference is positive at all 1,077 points; the least value of $(B_8 - B_4)/x$ is
  $0.092$, at $k = 42$ and $x = X$. With the roles exchanged the comparison is
  **rejected** at every $k$.
- **42 is not tight.** The comparison holds from $k = 38$, the first $k$ at which
  $w = 8$ is admissible; the differences at $k = 38$ to $41$ are positive too.
- **In `T-462`’s form.** For integer $k \ge 42$ and $0 < x \le 0.015(1.0061k - 29.44)$,
  $d \le \sigma + 2(k - 13.63)x - x^2$ implies $s(k^2 - d) > k - x$. The constant
  $13.63$ replaces $13.864$; $k - C/M$ is $13.6298$ at $k = 42$ and falls to $13.49$ at
  $k = 400$.
- **Its range of $x$ is narrower.** At $k = 42$ it reaches $x = 0.192$, where `T-462`’s
  statement reaches $0.255$. It is a sharper statement on part of `T-462`’s range, not a
  replacement for it.

The four polynomial inequalities, with the reserve $31.06575$; with 31 the roots move in
the fourth decimal place:

| Inequality | Degree | Value at $k = 42$ | Largest real root | Taylor coefficients at 42 |
| --- | ---: | ---: | ---: | --- |
| $P(k) > 0$ (limit $x \to 0$) | 2 | 20.21 | 36.445 | all positive |
| $P(k) - XQ(k) > 0$ (at $x = X$) | 3 | 340.96 | 36.450 | all positive |
| against `T-462`’s stated budget, $x \to 0$ | 1 | 3.00 | 34.059 | all positive |
| against `T-462`’s stated budget, $x = X$ | 1 | 6.04 | 34.043 | all positive |

## A Plausibility Bracket

**Exploratory, in floats** (`r1402_check.py bracket`). It decides nothing about the
claims.

The lower end applies the reviewer’s reading of changes (a) and (b) and leaves the
rotation costs as de Winter has them.
The upper end deletes every rotation cost: the turning-flux term, the chord-shortening
line term and the $e$-part of the guard.
It keeps the guard’s term $0.0325/w$, which comes from the variation of the ramp across
a tile and not from the angle.
On that assumption no change of the kind the issue describes can exceed the upper end.

| $n$ | `main`’s inequality | With (a) | With (a) and (b), $e \le 0.05$ | Claimed | Ceiling, no rotation cost | Share of the rotation cost (c) must recover |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1012 | none | none | 31.862422 | 31.863002 | 31.868839 | 9% |
| 1013 | 31.890317 | 31.890327 | 31.890313 | 31.890696 | 31.895317 | 7% |
| 1014 | 31.918123 | 31.918130 | 31.918110 | 31.918333 | 31.921773 | 6% |
| 1015 | 31.945818 | 31.945824 | 31.945811 | 31.945913 | 31.948173 | 4% |

Sides are rounded down.
The fourth column is below the third at three counts because the wider inset costs
$0.06$ of $W$ where $e \le 0.015$ already suffices; the share is measured from the
better of the two. Each claim lies inside its bracket.
A claim above the ceiling would have contradicted the issue’s own description; none is.
The sizes are what a modest saving in the rotation terms would give, and that is all the
bracket says.

## Consistency

**Verified here.**

- **Against upper bounds.** Each claim is strictly below 32, the standing side at every
  count from its own to 1024.
- **Against lower bounds.** Each claim is above `T-180`, above $\sqrt{n}$, and above
  everything else `main` holds at its count.
  The four increase with $n$.
- **Against issue 1399.** That issue, pending and under review by another lane, claims
  $s(k^2 - 8) = k$ for $k \ge 24$, hence $s(1016) = 32$. The four counts here are
  $32^2 - 12$ to $32^2 - 9$, and $s(1015) \le s(1016) \le 32$ whether or not 1399 holds.
  Neither claim implies or contradicts the other, and this issue says it does not use
  the claim of issue 1399.

## Findings

None contradicts the claims.
The weightiest first.

- **F1, blocking for verification: none of the four bounds follows from the inequality
  `main` holds.** See
  [How Far `main`’s Inequality Reaches](#how-far-mains-inequality-reaches).
  The bounds rest on changed geometry that only the attachment states.
- **F2, note: three weaker bounds do follow.** $s(1013) > 31.890317$,
  $s(1014) > 31.918123$ and $s(1015) > 31.945818$ are consequences of `T-443` and
  `T-458`’s inequality, certified here.
  They exceed what `main` states by $0.017077$ at 1013 (over `T-180`),
  $1.07 \times 10^{-4}$ at 1014 and $1.28 \times 10^{-4}$ at 1015 (over `T-462`’s
  general statement). Whether they are recorded is the owner’s (question 5).
- **F3, note: the issue’s two `T-458` figures are right**, as set out under
  [The Four Counts](#the-four-counts-what-main-holds-and-the-gain-of-each-claim).
  They too are above `T-462`’s general statement, by $5.7 \times 10^{-5}$ and
  $3.6 \times 10^{-5}$: $\beta = 0.01$ serves these two counts better than $0.0103$.
- **F4, note: claim 2 holds under `main`’s inequality, from $k = 38$.**
- **F5, note: the issue’s table understates what `main` holds at 1014 and 1015.** Its
  text gives the `T-458` figures, so nothing is hidden; the gains over `main` are the
  ones in this review’s table.
- **F6, note: the bracket.** Changes (a) and (b) alone fall short of each claim by
  $5.8 \times 10^{-4}$, $3.7 \times 10^{-4}$, $2.0 \times 10^{-4}$ and
  $8.9 \times 10^{-5}$. That remainder is what the matched-angle rule supplies.
- **F7, note: custody.** An attachment has no commit, and the stated digest could not be
  confirmed here. The issue says the new notes and code are MIT-licensed; that was not
  seen.
- **F8, minor, outside this issue:** the case pages for 1014 to 1016 show `T-180` as the
  lower bound, because `devtools.assemble_n1024_lower_bounds` applies neither `T-458`
  nor `T-462`. The same tool labels `T-180` as `V0/C1` (bead `think-d68y`).

## Controls and Things That Did Not Go to Plan

**Controls** (`out/controls.json`). Every control behaved as planned except N8, whose
plan was wrong.

- **`T-462` reproduced.** Its six rows are certified with margins equal, as exact
  fractions, to the 1379 packet’s receipt; its two slacks $T_1(32)$ and $T_2(32)$ and
  both slopes equal that receipt for both reserves.
- **`T-458` reproduced.** Its five table rows give margins of 147, 124, 70, 292 and 177
  $\times 10^{-6}$.
- **Row a of `T-462` at $k = 32$** gives 31.973258, 31.945603 and 31.917948, each
  certified.
- **A bound slightly above the true margin is rejected.** Each side certified here, and
  each of `T-462`’s six, raised by $10^{-5}$: **rejected**, twelve of twelve, with
  margins near $-3 \times 10^{-4}$.
- **A parameter outside the admissible range is rejected.** $e = 0.016$;
  $\beta = 0.0141$; $w = 5.29$ at $k = 32$; and $(w, \beta) = (4, 0.0085)$, which fails
  the guard although its margin is positive: each **rejected** with the failed
  hypothesis named. The claim at 1012 is **rejected** for every admissible parameter.
- **The mass inflated.** With $\sigma$ lowered by $4 \times 10^{-4}$, `T-462`’s six rows
  are **rejected**.

**Deviations** (`frozen/findings.txt`):

- **D1.** Control N8 as frozen raised $\sigma$ and expected a rejection.
  Raising $\sigma$ lowers the mass and makes every row easier, so the rows were
  accepted, correctly.
  The control was rerun in the right direction as N8b.
- **D2.** The bracket’s middle column, the reviewer’s reading of (a) and (b), was added
  after the plan was frozen.
- **D3.** The first float search started from the strongest guard and missed small $w$
  when $e$ may reach $0.05$. It was corrected before the checker was frozen.
  The results on `main`’s domain did not change, and the exact certificate and exclusion
  bracket them in any case.
- **D4.** The packet directory was first named with the next day’s date and renamed.

**Cost:** under 3 CPU-minutes, against a budget of 3 CPU-hours.

## What a Review With the Source Must Do

In order, with the plan frozen before the notes are opened:

1. **Pin the material.** Confirm the attachment’s SHA-256, list its files with digests,
   and read the licence.
   A repository at a commit would make this repeatable.
2. **Read each changed estimate against de Winter’s note**, not against the summary used
   here: the three changes as set out under
   [The Three Changes](#the-three-changes-without-the-notes), the matched-angle rule
   first.
3. **Recompute the four margins** with a program frozen before `matched_check.py` is
   opened, in exact rational arithmetic, and compare with the issue’s
   $6.75 \times 10^{-5}$, $5.34 \times 10^{-5}$, $3.99 \times 10^{-5}$ and
   $4.13 \times 10^{-5}$.
4. **Replay the four programs** after reading them, with no network and no credentials.
   The issue itself says the 1,664 sampled poses are not the proof of the continuum
   lemma; they are a regression test and count as nothing more.
5. **Decide claim 2 for the source’s own budget**, if that is what “full budget” means.
6. **Controls:** this packet’s program reproduces `T-458` and `T-462` and can be
   extended with the modified budget; the four certified sides of this review and the
   bracket are the blind predictions to compare against.

The issue’s “separate mathematical and arithmetic audits documented in the package” are
the producer’s own and are not independent of it.

## What Was Not Checked

- **The four bounds, and anything in the attachment.**
- **The inputs.** Sections 2 to 8 of de Winter’s note were not re-audited, the note
  itself was not reopened, and the side-23 enumeration behind `T-443` was not rerun.
  The account of the three changes rests on the 1352 review’s summary of the note.
- **Optimality of the reach.** The exclusion brackets the reach of `main`’s inequality
  to two units of the sixth place at each count; it is exact, and it is a statement
  about that inequality only.
- **The bracket** is in floats and rests on the reviewer’s reading of two sentences.
- **Who `Tessera868` is.** The issue says a human owner authorised the submission under
  a pseudonym.

## AI Statement

- **The source’s producers, as the issue names them:** OpenAI ChatGPT Dot and GPT-6.2
  Astra agents, for “the derivations, implementation, exact tests, independent checks
  and writing”.
- **This reviewer:** Claude Fable 5.2 (Anthropic).
  It shares no model family with the producers the issue names.
- **Overlap through the inputs.** `T-443`’s source disclosed assistance from Claude
  Fable 5.2 and GPT-6.2 Astra: the first is this reviewer’s family, the second one of
  this issue’s producers.
  `T-458`’s source disclosed GPT-6.3 Astra and carried a Claude Opus 5.5 commit trailer.
  Neither input was re-audited here.

## Questions for the Owner

1. **The material.** This session cannot read the attachment.
   Is the author asked to publish it as a repository at a commit, as issue 1379’s author
   did, or does a lane with access to attachments do the review with the source?
   Until one happens the four bounds stay unchecked.
2. **Credit.** The issue asks for “Tessera, after Poojan Vachharajani, Joost de Winter,
   and cyanseek”. How is a pseudonym with a three-name “after” line recorded, and does
   `cyanseek` belong in it for the line reserve alone?
3. **Kind and registration.** If the bounds are verified: four lower bounds of their
   own, or an extension beside `T-458` and `T-462`? Is claim 2 recorded as a statement,
   and in which form?
4. **The inputs.** The claim changes de Winter’s geometry, which `T-458` holds at
   `V3/C2` on one audit.
   Are `T-458`’s Sections 2 to 7 re-audited together with the changes, or are the
   changes audited alone on top of the standing audit?
5. **The by-products.** `main`’s inequality gives $s(1013) > 31.890317$,
   $s(1014) > 31.918123$ and $s(1015) > 31.945818$, and claim 2 in the form with
   $13.63$, all verified here from results `main` holds.
   Are they recorded, and to whom are they credited: the issue states claim 2 and the
   two figures of finding F3, while the three sides above were found by this review?
6. **The evidence class**, if the changes are audited: a modified prose proof audited
   once, like `T-458`.

## Custody and Packet

The packet is
[`packing/resources/web/tessera-1402-review-2026-12-23/`](../../../packing/resources/web/tessera-1402-review-2026-12-23/README.md):
the issue as read, the frozen plan and controls, one program, its six receipts and the
digests of each freeze.

- **The attachment, not held:**
  `https://github.com/user-attachments/files/36782220/Tessera_Contraction_Proofs.zip`,
  stated SHA-256 `0fb6767b05113484fa4ed5aedcefc4a341cd2e86eba3517e73343259fe4fdb3c`, one
  attempt, HTTP 403.
- **The issue as read:** body SHA-256
  `feca9ebc1472398097155e3c09b7a89eecff126646f43a76e67cc56866a00bd2`.
- **Reused from `main`, in place:** the 1379 packet’s `out/board-aggregates.json`
  (SHA-256 `1cbe7ae692b85c1c…3da2`) for the board aggregates, and its
  `out/witness.json`, `out/theorem.json` and `programs/source-rows.json` as comparison
  values for the controls.
- **Read and not kept:** the assembler’s output for 325 to 1024 and the published
  witness manifest (SHA-256
  `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
