# Grid deficiency

[All results](../README.md#results) · [Notation](notation.md) · [Main results](#main-results) · [By grid size](#values-and-bounds-by-grid-size) · [By deletion count](#fixed-deletion-thresholds) · [Open questions](#open-questions) · [Verification](#verification)

**How many tiles must we remove from a square grid before the rest fit in a smaller square?** We can rearrange the remaining unit squares and rotate each one freely. They may touch, but their interiors must stay disjoint.

Start with nine tiles. [Kearney and Shiu](https://doi.org/10.37236/1631) showed that after three deletions the six remaining squares still need side three. Remove one more and [five fit at side $2+1/\sqrt2$](https://erich-friedman.github.io/papers/squares/squares.html).

<p align="center">
  <img src="assets/shrinking-square.gif" width="320" alt="Four tiles disappear from a three-by-three grid. The center square turns and the corner squares slide inward as the boundary shrinks.">
</p>

For a $k\times k$ grid, write $c^\ast(k)$ for the **most deletions that still force side $k$** and $D(k)$ for the **fewest that allow a strictly smaller side**. Thus $c^\ast(3)=3$ and $D(3)=4$. The thresholds differ by one for every positive integer $k$ and grow at the same rate.

```math
D(k)=c^\ast(k)+1=\Theta(k^{3/8}).
```

## Main results

| Question | Answer |
| --- | --- |
| [What happens on small grids?](#values-and-bounds-by-grid-size) | The first 25 grids give exact values and intervals. For example, $c^\ast(5)=5$ and $6\le c^\ast(9)\le9$. |
| [When do fixed deletions stop helping?](#fixed-deletion-thresholds) | Six deletions still force side $k$ from $k=9$, seven from $11$ and eight from $16$. These are sufficient starting sides. |
| [How much waste is there just below an integer?](#the-jump-in-wasted-space) | It tends to $D(k)$ as the side approaches $k$ from below, then drops to zero at $k$. |
| [How fast does the cost grow?](#the-cost-of-shrinking-a-perfectly-tiled-square) | The order is $k^{3/8}$. Four orientations suffice. With only three the cost grows like $k^{2/5}$. |
| [What can we guarantee on a given grid?](#an-explicit-deletion-bound-for-every-grid) | For every $k\ge2$, removing $\lfloor(2k/23)^{3/8}\rfloor$ tiles still forces side $k$. |
| [How much can the threshold increase in $r$ steps?](#twelve-steps-and-a-reusable-corner) | At most $r$ for $r\ge12$, $r-1$ for $r\ge17$ and $r-2$ for $r\ge20$. |
| [Does $D(k)/k^{3/8}$ converge?](#limit-points) | Its limit points form a closed interval. Whether the endpoints agree is open. |
| [What bounds are known for the endpoints?](#deficiency-coefficients) | The upper endpoint is at most $64/18^{3/8}\approx21.65$. A working manuscript gives a lower endpoint of at least $8.2172$. |

## Values and bounds by grid size

Write $s(n)$ for the least square side that holds $n$ tiles. The [finite square packing catalogue](finite-square-packing.md#results-by-count) lists bounds by tile count. Here each row starts from a grid side and uses two counts. If $a$ tiles fit below side $k$ but $b$ tiles require side $k$, then

```math
k^2-b\le c^\ast(k)\le k^2-a-1.
```

Consecutive counts give an exact answer. At side five, 19 tiles fit below five and 20 require five, so $c^\ast(5)=5$. Below side nine we can fit 71 tiles and rule out 75. The three intermediate counts, 72, 73 and 74, account for the gap.

![Grid deficiency for sides 1 through 25. The first six rows give single values under the cited inputs. The intervals widen to 8 through 20 at side 25. The table gives both endpoints.](assets/grid-deficiency.svg)

Each range includes both endpoints. **†** marks a bound that uses one of the four [reported equalities](#reported-equalities) below. The table and figure show what follows from the linked constructions and proofs.

| Grid side $k$ | $c^\ast(k)$ | Tiles fitting below $k$ | Tiles requiring $k$ |
| ---: | ---: | ---: | ---: |
| 1 | **0** | 0 | 1 |
| 2 | **2** | 1 | [2](https://squaremath.org/cases/2.html) |
| 3 | **3** | [5](https://squaremath.org/cases/5.html) | [6](https://doi.org/10.37236/1631) |
| 4 | **4**† | [11](https://squaremath.org/cases/11.html) | [12](https://github.com/hol-light-family/SquarePacking/tree/3f2174f00ccaf956b36b88bb992909a8c83ab5f3/n12) |
| 5 | **5** | [19](https://squaremath.org/cases/19.html) | [20](https://squaremath.org/cases/20.html) |
| 6 | **6**† | [29](https://squaremath.org/cases/29.html) | [30](https://github.com/jlevy/squares/issues/1368) |
| 7 | 6–7† | [41](https://squaremath.org/cases/41.html) | [43](https://github.com/jlevy/squares/issues/1444) |
| 8 | 5–8 | [55](https://squaremath.org/cases/55.html) | [59](https://squaremath.org/cases/59.html) |
| 9 | 6–9 | [71](https://squaremath.org/cases/71.html) | [75](finite-square-packing.md#six-deletions-from-a-square-grid) |
| 10 | 6–9 | [90](https://squaremath.org/cases/90.html) | [94](https://squaremath.org/cases/94.html) |
| 11 | 7–10 | [110](https://squaremath.org/cases/110.html) | [114](finite-square-packing.md#seven-deletions-from-a-square-grid) |
| 12 | 7–11 | [132](https://squaremath.org/cases/132.html) | [137](finite-square-packing.md#seven-deletions-from-a-square-grid) |
| 13 | 7–11 | [157](https://squaremath.org/cases/157.html) · [Certificate](../verification/external/steps/data/157.txt) | [162](finite-square-packing.md#seven-deletions-from-a-square-grid) |
| 14 | 7–12 | [183](https://squaremath.org/cases/183.html) | [189](finite-square-packing.md#seven-deletions-from-a-square-grid) |
| 15 | 7–13 | [211](https://squaremath.org/cases/211.html) | [218](https://squaremath.org/result/t-439.html) |
| 16 | 8–14† | [241](https://squaremath.org/cases/241.html) | [248](https://github.com/jlevy/squares/issues/1444) |
| 17 | 8–15 | [273](https://squaremath.org/cases/273.html) | [281](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 18 | 8–15 | [308](https://squaremath.org/cases/308.html) · [Certificate](../verification/external/steps/data/308.txt) | [316](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 19 | 8–16 | [344](https://squaremath.org/cases/344.html) · [Certificate](../verification/external/grid-deficiency/data/344.txt) | [353](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 20 | 8–17 | [382](https://squaremath.org/cases/382.html) · [Certificate](../verification/external/grid-deficiency/data/382.txt) | [392](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 21 | 8–17 | [423](https://squaremath.org/cases/423.html) · [Certificate](../verification/external/steps/data/423.txt) | [433](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 22 | 8–18 | [465](https://squaremath.org/cases/465.html) · [Certificate](../verification/external/grid-deficiency/data/465.txt) | [476](https://github.com/jlevy/squares/issues/1416) |
| 23 | 8–18 | [510](https://squaremath.org/cases/510.html) · [Certificate](../verification/external/grid-deficiency/data/510.txt) | [521](https://github.com/jlevy/squares/issues/1405) |
| 24 | 8–19 | [556](https://squaremath.org/cases/556.html) · [Certificate](../verification/external/grid-deficiency/data/556.txt) | [568](https://github.com/jlevy/squares/issues/1399) |
| 25 | 8–20 | [604](https://squaremath.org/cases/604.html) · [Certificate](../verification/external/grid-deficiency/data/604.txt) | [617](https://github.com/jlevy/squares/issues/1399) |

### Reported equalities

The four marked rows use [Juneyoung Lee’s HOL Light proof for 12](https://github.com/jlevy/squares/issues/1142), [Joost de Winter’s result for 30](https://github.com/jlevy/squares/issues/1368) and [Poojan Vachharajani’s results for 43 and 248](https://github.com/jlevy/squares/issues/1444). Without those inputs, [13](https://squaremath.org/cases/13.html), [31](https://squaremath.org/cases/31.html), [44](https://squaremath.org/cases/44.html) and [249](https://squaremath.org/result/t-439.html) tiles still force the corresponding side. In each marked row this lowers the left endpoint by one and leaves the right endpoint unchanged.

**Verification.** The two counts in each row link to the arguments or constructions. The [table check](verification.md#grid-deficiency-tables) recomputes the intervals and the figure. The [Squares Project survey](https://github.com/jlevy/squares/blob/64160cf45196af29a7600d96760cb3df11ac0ef7/packing/frontier/STATUS.md) covers counts through 324. The [saved rational packings](../verification/external/grid-deficiency/README.md) verify the upper endpoints at sides 19–25 offline. The [increment bounds](#twelve-steps-and-a-reusable-corner) also use the certificates at sides 13, 18 and 21.

### Guarantees for larger grids

These guarantees hold at **every** side in the indicated range. A smaller lower bound on one row of the preceding table does not show that the actual deficiency decreases.

| Grid sides | Guaranteed lower bound | How the range is covered |
| --- | --- | --- |
| $k\ge9$ | $c^\ast(k)\ge6$ | [Six deletions](finite-square-packing.md#six-deletions-from-a-square-grid), beginning with $s(75)=9$ |
| $k\ge11$ | $c^\ast(k)\ge7$ | [Sides 11–14](finite-square-packing.md#seven-deletions-from-a-square-grid), [de Winter at 15–18](https://squaremath.org/result/t-439.html) and [Vachharajani from 19](https://github.com/jlevy/squares/issues/1331) |
| $k\ge16$ | $c^\ast(k)\ge8$ | [Eight deletions](finite-square-packing.md#eight-deletions-from-a-square-grid), including the cited result for 248 at side 16 |
| $k\ge32$ | $c^\ast(k)\ge9$ | [asa.jp’s nine-deletion result](https://github.com/asa20261224/squares-k2-minus-9/tree/fe374ed5898eb224bfd5237345328c46210ced64), beginning with $s(1015)=32$ |

The [combined seven-deletion proof](../SquarePacking/Finite/SevenDeletions.lean#L77) takes both cited ranges as inputs. The last three rows also yield [nine, ten and eleven cubic deletions](cubic-asymptotics.md#nine-ten-and-eleven-deletions-from-a-cubic-grid), respectively.

For an upper bound, [556 tiles below side 24](../verification/external/grid-deficiency/data/556.txt) give $D(24)\le20$. The [reusable corner](#twelve-steps-and-a-reusable-corner) then gives $c^\ast(k)\le F(k)\le20+k-24$ for $k\ge24$. Together with [Hosono’s uniform upper bound, Theorem 1](https://github.com/jlevy/squares/issues/1249), this gives

```math
c^\ast(k)\le\min\left\lbrace k-4,\;\left\lceil25k^{3/8}\right\rceil-2\right\rbrace
\qquad(k\ge24).
```

**Verification.** The lower bounds combine the linked results. The [Lean deduction for eight](../SquarePacking/Finite/EightDeletions.lean#L170) takes four cited cases or ranges as inputs. The [nine-deletion proof](https://github.com/asa20261224/squares-k2-minus-9/blob/fe374ed5898eb224bfd5237345328c46210ced64/README.md) is an external Lean project with compiled certificate checks. The linear upper bound uses [Lean and computation](verification.md#twelve-steps). Hosono’s bound is a cited theorem valid from $k=2$.

## Fixed deletion thresholds

Fix the number $d$ of deleted tiles. How large must the grid be for these deletions to leave the required side unchanged **from then on**?

Let $K(d)$ be the least positive integer $K$ with $K^2>d$ such that $s(k^2-d)=k$ for every integer $k\ge K$. Such a threshold exists because $c^\ast(k)$ tends to infinity.

For $k^2>d$ we have $s(k^2-d)=k$ exactly when $d\le c^\ast(k)$. A single packing with $s(j^2-d)<j$ forces $K(d)\ge j+1$. An upper bound needs a proof for **all** subsequent grids. We do not assume monotonicity in $k$.

| Deletions $d$ | $K(d)$ | Obstruction to starting earlier | Sufficient range |
| ---: | ---: | --- | --- |
| 1, 2 | **2** | $1^2\le d$ | [Two squares require side two](https://squaremath.org/cases/2.html), then use the next row |
| 3 | **3** | $s(1)<2$ | [Six squares at side three](https://doi.org/10.37236/1631), [13 at four](https://squaremath.org/cases/13.html), then use the five-deletion result |
| 4 | **4**† | [5 fit below 3](https://squaremath.org/cases/5.html) | [12 at side four](#reported-equalities), then the next row |
| 5 | **5** | [11 fit below 4](https://squaremath.org/cases/11.html) | [20](https://squaremath.org/cases/20.html), [31](https://squaremath.org/cases/31.html), [44](https://squaremath.org/cases/44.html) and [59](https://squaremath.org/cases/59.html) force sides 5–8, then [six deletions](#guarantees-for-larger-grids) |
| 6 | 6–9 | [19 fit below 5](https://squaremath.org/cases/19.html) | [All sides from 9](finite-square-packing.md#six-deletions-from-a-square-grid) |
| 7 | 7–11 | [29 fit below 6](https://squaremath.org/cases/29.html) | [All sides from 11](#guarantees-for-larger-grids) |
| 8 | 8–16† | [41 fit below 7](https://squaremath.org/cases/41.html) | [All sides from 16](finite-square-packing.md#eight-deletions-from-a-square-grid) |
| 9 | 9–32 | [55 fit below 8](https://squaremath.org/cases/55.html) | [asa.jp from 32](#guarantees-for-larger-grids) |
| 10 | 11–5300 | [90 fit below 10](https://squaremath.org/cases/90.html) | [Two-angle argument](#an-explicit-deletion-bound-for-every-grid) |
| 11 | 12–6800 | [110 fit below 11](https://squaremath.org/cases/110.html) | [Two-angle argument](#an-explicit-deletion-bound-for-every-grid) |
| 12 | 14–8400 | [157 fit below 13](../verification/external/steps/README.md#finite-inputs) | [Two-angle argument](#an-explicit-deletion-bound-for-every-grid) |
| 13 | 15–10500 | [183 fit below 14](https://squaremath.org/cases/183.html) | [Two-angle argument](#an-explicit-deletion-bound-for-every-grid) |

**Why 58 squares matter.** With the [reported results for 30 and 43](#reported-equalities), six deletions still force the grid at sides six and seven. Only side eight remains between these cases and the theorem from nine onward. Thus $K(6)=6$ if $s(58)=8$, and $K(6)=9$ if $s(58)<8$. The [local certificate](finite-square-packing.md#lower-bounds-for-43-and-58-squares) gives $7.9804\le s(58)\le8$.

**Verification.** The table uses monotonicity in the [number of tiles](../SquarePacking/Deficiency/Basic.lean#L135). The † entries use the same reports as above. Without the 12-square result we have $4\le K(4)\le5$, and without the 248-square result we have $K(8)\le17$. The upper bounds for 10–13 use the [partially formalized reductions](verification.md#effective-deficiency).

## The jump in wasted space

Let $P(x)$ be the largest number of unit squares that fit at side $x$ and $W(x)=x^2-P(x)$ the uncovered area. Write $P(k^-)$ for the largest count that fits at **some** side strictly below $k$. Once that many tiles fit, they also fit at every larger side up to $k$. So $P(x)=P(k^-)$ throughout some interval immediately to the left of $k$.

```math
\lim_{x\uparrow k}W(x)=k^2-P(k^-)=D(k),\qquad W(k)=0.
```

For example, just below side three the area approaches nine while the tile count stays at five. At side three a complete grid fits. This explains the jump of four even though the change in side length can be arbitrarily small.

The [uniform waste bound](wasted-space.md#approaching-an-integer-from-below) applies throughout the half-unit interval below $k$, including sides where the tile count is still changing.

**Verification.** Lean proves the [relation between the thresholds](../SquarePacking/Deficiency/Basic.lean#L189), the [constant tile count just below $k$](../SquarePacking/Deficiency/Basic.lean#L219) and the [left limit](../SquarePacking/Deficiency.lean#L32).

## The cost of shrinking a perfectly tiled square

Sungjoon Ryu proved a [lower bound of order $k^{1/3}$](https://doi.org/10.5281/zenodo.23213564) and [constructed smaller packings](https://doi.org/10.5281/zenodo.23278927) after $O(k^{3/8})$ deletions. Hakan Karakuş’s [matching lower bound](../papers/the-cost-of-shrinking-a-perfectly-tiled-square.pdf) shows that every packing needs at least a constant times $k^{3/8}$ deletions for large $k$.

**Why shrinking even one side costs tiles.** Suppose $N$ squares fit when we reduce the width of an integer $a\times b$ rectangle below $a$. A horizontal cut crossing opposite edges of a tile uses at least one unit of width. At most $a-1$ such crossings fit side by side. The same cut may also clip corners of tilted tiles. Combining a [count of crossings at many heights](../SquarePacking/Deficiency/ChordCounting.lean#L249) with a [bound on the squared tilts](../SquarePacking/Fourier/IntegerRigidity.lean#L13) of nearly aligned tiles gives $b\le C E^{8/3}$ for an absolute constant $C$, where $E=ab-N$ counts the missing tiles. Taking $a=b=k$ gives the exponent $3/8$.

**Why four orientations suffice.** The [four-orientation construction](../papers/how-many-orientations-does-strict-compression-need.pdf#page=6) aligns many rows along a single cut. A fourth angle lets the tiles along the walls absorb the rounding losses that would accumulate if each row were fitted separately. With [at most three orientations](orientations.md#strict-compression) the cost rises to order $k^{2/5}$.

**Verification.** Lean proves [both directions of the growth law](../SquarePacking/Deficiency/Asymptotics.lean#L33) $c^\ast(k)=\Theta(k^{3/8})$. The [lower bound](../SquarePacking/Deficiency.lean#L23) allows arbitrary rotations. For the upper bound, any packing of $n$ tiles below side $k$ gives $D(k)\le k^2-n$. Applying this to the [four-orientation construction](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33) gives the [explicit bound](../SquarePacking/Deficiency/Asymptotics.lean#L23) $D(k)\le 18000k^{3/8}$ for $k\ge10^{32}$. Lean also proves the bounds for packings with [three](../SquarePacking/WastedSpace/CompressionAngles/Three.lean#L56) and [four orientations](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78).

[Lower-bound paper](../papers/the-cost-of-shrinking-a-perfectly-tiled-square.pdf) · [LaTeX](../papers/the-cost-of-shrinking-a-perfectly-tiled-square.tex) · [Orientation counts](orientations.md#strict-compression) · [Consequences for cubes](cubic-asymptotics.md#the-shell-construction-and-strict-compression)

## An explicit deletion bound for every grid

The growth rate alone does not tell us how many tiles we can remove from a particular board. The two-angle argument gives a bound for every integer $k\ge2$.

```math
c^\ast(k)\ge\left\lfloor(2k/23)^{3/8}\right\rfloor
\ge\left\lfloor\tfrac25 k^{3/8}\right\rfloor.
```

For an integer $d\ge1$, the first floor guarantees $s(k^2-d)=k$ whenever $23^3d^8\le (2k)^3$. In particular $K(d)\le\lceil(23/2)d^{8/3}\rceil$. Testing a particular $d$ directly can improve the starting side.

| Deletions $d$ | First $k$ from the floor | Sufficient $k$ by direct calculation |
| ---: | ---: | ---: |
| 9 | 4031 | 4030 |
| 10 | 5338 | 5300 |
| 11 | 6883 | 6800 |
| 12 | 8680 | 8400 |
| 13 | 10746 | 10500 |

These starting sides describe this particular argument. For nine deletions the [specialized proof](#guarantees-for-larger-grids) starts at 32. Neither calculation establishes the least possible starting side.

**Why two angles?** The proof uses one tilt threshold to discard horizontal lines and a second to estimate the remaining tilt energy. At nine deletions, [comparing two disk radii](../SquarePacking/Deficiency/Effective/Projection.lean#L73) around the same tile centers tightens the projection bound. Above 100 deletions a [Fourier estimate](../SquarePacking/Deficiency/Effective/Tail.lean#L101) controls the energy at all larger scales.

**Verification.** Partial Lean. The [final deduction](../SquarePacking/Deficiency/Effective/Bound.lean#L104) uses [exact scalar checks](../verification/external/effective/README.md) and geometric and analytic reductions proved in the paper. For two through eight deletions it also invokes [asa.jp’s theorem after Poojan Vachharajani](https://github.com/jlevy/squares/issues/1399) for $k\ge24$. The floor first reaches two at $k=74$. The [direct calculation for nine](../SquarePacking/Deficiency/Effective/Bound.lean#L45) is independent of that citation.

[Paper](../papers/two-angle-thresholds-for-square-deficiency.pdf) · [LaTeX](../papers/two-angle-thresholds-for-square-deficiency.tex) · [Inputs to the proof](verification.md#effective-deficiency)

## Twelve steps and a reusable corner

If a small board can shrink, how much does that help on a larger one? A packing below side $t$ gives a bound on the increase over **every** interval of length $r\ge t-1$, regardless of the starting side $k$.

| Interval length | Upper bound on $c^\ast(k+r)-c^\ast(k)$ | Packing used |
| --- | --- | --- |
| $r\ge1$ | $r+1$ | $D(1)=1$ |
| $r\ge12$ | $r$ | [Joost de Winter’s 157 squares](https://squaremath.org/cases/157.html) give $D(13)\le12$ |
| $r\ge17$ | $r-1$ | [Evan Daniel’s 308 squares](https://squaremath.org/cases/308.html) give $D(18)\le16$ |
| $r\ge20$ | $r-2$ | [Sergio Fernández Rubio’s 423 squares](https://squaremath.org/cases/423.html) give $D(21)\le18$ |

For example, every 17 consecutive steps contain at least one step where $c^\ast$ stays the same or decreases. Otherwise its increase would be at least 17, while the 308-square packing limits it to 16.

**Reusing the corner.** Removing at most one tile [clears a half-by-one rectangle](../SquarePacking/Deficiency/Steps/Corner.lean#L224) at a corner. A tilted column and a shifted upright tile let us add a border while leaving the same opening at the next side length. We pay for the initial deletion only once. For $2\le t\le r$, [extend the board](../SquarePacking/Deficiency/Steps/Join.lean) from $t$ to $r$ and join it to the board of side $k$. For $t=r+1$, [overlap the boards](../SquarePacking/Deficiency/Steps/Overlap.lean) in a unit square and remove at most one tile between them. The proof treats $k=1$ separately.

Taking the best available starting board gives, for all integers $k,r\ge1$,

```math
c^\ast(k+r)-c^\ast(k)\le F(r+1),
\qquad F(j)=\min_{1\le i\le j}\bigl(D(i)+j-i\bigr).
```

The envelope $F$ tracks the true cost to within one deletion. For every $j\ge1$,

```math
F(j+1)=\min\lbrace D(j+1),F(j)+1\rbrace,
\qquad 0\le D(j)-F(j)\le1.
```

The gap is sharp since $F(2)=2$ and $D(2)=3$.

**Verification.** Lean + computation. The [envelope](../SquarePacking/Deficiency/Steps/Envelope.lean#L59) and [increment bounds](../SquarePacking/Deficiency/Steps/Envelope.lean#L76) use [two geometric tests](../verification/external/steps/README.md#geometric-inputs) checked over the reals. The three numerical improvements each require one [rational packing](../verification/external/steps/README.md#finite-inputs). Feasibility suffices in each case.

[Paper and diagrams](../papers/twelve-steps-and-a-reusable-corner.pdf) · [LaTeX](../papers/twelve-steps-and-a-reusable-corner.tex) · [Run the checks](verification.md#twelve-steps)

## Deficiency coefficients

To study the constant in the growth law, put $a_k=D(k)/k^{3/8}$. Using $c^\ast(k)$ instead subtracts $k^{-3/8}$, so the two sequences have the same limit points.

### Limit points

The limit points of $a_k$ fill the closed interval from its liminf to its limsup. This conclusion is independent of the numerical estimates below.

Joining two compressed squares loses at most one tile from the two connecting grids. Hence

```math
D(m+n)\le D(m)+D(n)+1\qquad(m,n\ge1).
```

Taking $n=1$ shows that $D(k)$ can increase by at most two in one step. An upward step of $a_k$ is therefore at most $2/(k+1)^{3/8}$. For any value strictly between the two endpoints, the sequence crosses it from below infinitely often. The overshoot tends to zero, so the crossing values approach it.

**Verification.** The [Lean proof of the interval theorem](../SquarePacking/Deficiency/Asymptotics.lean#L58) uses the [join inequality](../SquarePacking/Deficiency/Coefficients/Join.lean#L52) to control upward steps. The four-orientation construction gives [an eventual bound of 18,000 on $a_k$](../SquarePacking/Deficiency/Asymptotics.lean#L51), supplying the remaining hypothesis of the [crossing argument](../SquarePacking/Deficiency/Coefficients/Limits.lean#L45).

### Lower coefficient

The working manuscript *Separating the two directions in square packing* gives

```math
\liminf_{k\to\infty}a_k\ge
\left(\frac{54975581388800000}{2644666443}\right)^{1/8}
=8.21721907\ldots
```

The proof follows horizontal and vertical trajectories separately, so a change of tilt is charged only once. Appendix P compares the tilts of nearby trajectories by recovering the vertical grid phase at both ends. With that comparison even the elementary estimate $8.04368209\ldots$ gives

```math
s\left(k^2-\left\lfloor8k^{3/8}\right\rfloor\right)=k
\qquad\text{for all sufficiently large integers }k.
```

A finite recurrence sharpens the coefficient to $8.21721907\ldots$. Without Appendix P the elementary and recurrence bounds are $7.37608900\ldots$ and $7.53522311\ldots$ respectively. None gives an explicit starting grid.

**Verification.** Partial Lean. Lean proves the [integer path argument](../SquarePacking/Deficiency/Coefficients/Paths.lean#L61) and the [four-wall estimate](../SquarePacking/Deficiency/Coefficients/Budget.lean#L53). An [exact computation](../verification/external/coefficients/README.md#lower-bound) checks the recurrence. The geometric comparisons, Appendix P and the reduction to integer paths remain manuscript arguments.

[Manuscript](../papers/separating-the-two-directions-in-square-packing.pdf) · [LaTeX](../papers/separating-the-two-directions-in-square-packing.tex)

### Middle-angle extension

An addendum proposes doubling the charge for intermediate tilts. **The additional geometric argument is under review.** If it holds, then

```math
\liminf_{k\to\infty}a_k\ge
\left(\frac{439804651110400000}{2644666443}\right)^{1/8}
=10.65641472\ldots
```

This would force side $k$ even after $\lfloor10k^{3/8}\rfloor$ deletions for all sufficiently large $k$. The earlier lower bound is independent of this extension.

The issue is whether a tile edge can pay for two different changes of tilt. The argument assigns each split to one endpoint of the full edge between its neighbors. Where a full edge itself carries the increased charge, alignment of the rows must rule out those endpoint charges.

**Verification.** Partial Lean. The [finite accounting](../SquarePacking/Deficiency/Coefficients/Charging.lean#L49) and [numerical deduction](../SquarePacking/Deficiency/Coefficients/Middle.lean#L54) assume the [geometric assignment and phase estimates](../verification/external/coefficients/README.md#middle-angles).

[Addendum](../papers/middle-angles-in-square-packing.pdf) · [LaTeX](../papers/middle-angles-in-square-packing.tex)

### Upper coefficient

Building on Ryu’s construction, [Hiroaki Hosono (wand125), Theorem 2](https://github.com/jlevy/squares/issues/1249) obtained the leading coefficient $64/18^{3/8}=21.649744958\ldots$ with error $O(k^{7/20})$. This already gives the upper bound on the limsup. The working manuscript here proposes a smaller error term.

```math
D(k)\le\frac{64}{18^{3/8}}k^{3/8}+O(k^{1/3}),
\qquad a_k\le\frac{64}{18^{3/8}}+O(k^{-1/24}).
```

Reversing the main tilt lets two blocks meet directly. Varying the integer starting heights controls the accumulated rounding error along the walls. Optimizing the three parameters of this family gives the displayed coefficient. Other constructions might do better.

**Verification.** Partial Lean for the proposed refinement. Lean proves the [block counts and loss identities](../SquarePacking/Deficiency/Coefficients/Blocks.lean#L47). The [288 example blocks](../verification/external/coefficients/README.md#upper-bound) illustrate the geometry. Joining the blocks and bounding the cumulative rounding error remain manuscript arguments.

[Manuscript](../papers/square-packing-just-below-an-integer.pdf) · [LaTeX](../papers/square-packing-just-below-an-integer.tex)

## Open questions

- [Can 58 unit squares fit below side eight?](#fixed-deletion-thresholds)
- Does $D(k)/k^{3/8}$ converge? If so, what is its limit?
- Is $c^\ast(k)$ nondecreasing, as [Friedman conjectured](https://erich-friedman.github.io/papers/squares/squares.html)?
- Is $c^\ast(k+1)\le c^\ast(k)+1$ for every $k\ge2$? The step from one to two increases the threshold by two.

## Verification

| Result | Proof and inputs |
| --- | --- |
| [Values by grid size](#values-and-bounds-by-grid-size) and [fixed deletions](#fixed-deletion-thresholds) | [Packing checks and table arithmetic](verification.md#grid-deficiency-tables) · [Reported inputs](#reported-equalities) · [Bounds for all larger sides](#guarantees-for-larger-grids) |
| [Thresholds](../SquarePacking/Deficiency/Basic.lean#L152) and waste | **Lean** · [Left limit](../SquarePacking/Deficiency.lean#L32) |
| Growth order | **Lean** · [Two-sided theorem](../SquarePacking/Deficiency/Asymptotics.lean#L33) · [Height estimate](../SquarePacking/Deficiency/CompressionNecessity.lean#L138) · [Exponent](../SquarePacking/Deficiency/Compression.lean#L99) · [Matching bounds for packings](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78) |
| Explicit bound | **Partial Lean** · [Perimeter test](../SquarePacking/Deficiency/Effective/Levels.lean#L148) · [Paper, computation and cited input](verification.md#effective-deficiency) |
| Increments | **Lean + computation** · [Envelope](../SquarePacking/Deficiency/Steps/Envelope.lean#L59) · [Geometric checks and packing certificates](verification.md#twelve-steps) |
| Limit points | **Lean** · [Closed interval of limit points](../SquarePacking/Deficiency/Asymptotics.lean#L58) · [Upward crossings](#limit-points) |
| Coefficient estimates | **Partial Lean** · [Lower bound](#lower-coefficient) · [Conditional improvement](#middle-angle-extension) · [Proposed error term](#upper-coefficient) · [Checks and remaining arguments](verification.md#deficiency-coefficients) |

[Proof coverage](verification.md#proof-coverage) · [Building the Lean proofs](verification.md#lean-proofs) · [Lean library](lean.md)
