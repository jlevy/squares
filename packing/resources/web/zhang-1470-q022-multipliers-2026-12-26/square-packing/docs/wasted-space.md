# Wasted space in square packing

[All results](../README.md#results) · [Notation](notation.md) · [Main results](#main-results) · [Proof idea](#why-the-exponent-is-three-fifths) · [Sharp minimum](#how-little-can-half-a-unit-cost) · [Near integers](#approaching-an-integer-from-below) · [Open questions](#open-questions) · [Verification](#verification)

**How much area must remain uncovered when we enlarge a square by half a unit?** A $k\times k$ grid leaves $k+1/4$ units of area unused at side $k+1/2$. By tilting and rearranging the tiles we can fit extra squares and recover most of that area. The minimum uncovered area $W(x)$ at side $x$ satisfies

```math
\boxed{W(k+\tfrac12)=\Theta(k^{3/5})}.
```

Let $P(x)$ be the largest number of unit squares that fit at side $x$, and $s(n)$ the least side holding $n$ tiles. Tiles may rotate freely and touch along their boundaries. Their interiors must be disjoint. The waste $W(x)=x^2-P(x)$ grows while the count stays fixed and drops each time another tile fits.

![A yellow square holds navy unit squares as the side increases from 2 to 4. The graph traces the rising waste and the drops when more tiles fit.](assets/packing-sweep.gif)

The moving dot leaves a small yellow square at each half-integer, $2.5$ and $3.5$. The last tilted arrangement is [Walter Trump’s packing of eleven squares](https://trump.de/square-packing/index.htm).

## Main results

Here $k$ is a positive integer. Growth estimates describe large $k$. The symbols $\lesssim$ and $\gtrsim$ allow constant factors, and $\asymp$ means both bounds hold.

| Question | Answer |
| --- | --- |
| [How much does half a unit cost?](#the-cost-of-half-a-unit-in-square-packing) | The waste has order $k^{3/5}$. The same order holds at $k+r$ for every fixed $0<r<1$. |
| [What forces waste in a rectangle?](#why-the-distance-to-an-integer-appears) | For $p=\max\lbrace a\lVert b\rVert,b\lVert a\rVert\rbrace$, where $\lVert t\rVert$ is distance to the nearest integer, $W(a,b)\gtrsim\min\lbrace p,p^{3/5}\rbrace$. |
| [How small can the waste be at half-integers?](#how-little-can-half-a-unit-cost) | For $k\ge6$ the minimum is $25/4$, attained at $k=6$. The same method gives [bounds for half-integer rectangles](#half-integer-rectangles). |
| [When can the waste be at most five?](#when-can-a-packing-beat-the-grid) | For $6\le x<10$, exactly when $x^2\le\lfloor x\rfloor^2+5$. The upright grid is optimal throughout this range. |
| [What happens just above an integer?](#just-above-an-integer) | $W(k+r)\asymp\min\lbrace kr,k^{3/5}\rbrace$ uniformly for $0<r\le1/2$. |
| [What happens just below an integer?](#approaching-an-integer-from-below) | $W(k-\delta)\gtrsim k^{3/8}$ uniformly for $0<\delta\le1/2$, even though $W(k)=0$. |

<a id="why-half-integer-squares-waste-area"></a>

## The cost of half a unit in square packing

[Roth and Vaughan](https://doi.org/10.1016/0097-3165(78)90005-5) proved a lower bound of order $k^{1/2}$ in 1978. [Chung and Graham’s Challenge 3](https://fanchung.ucsd.edu/wp/spacking.pdf#page=12) asked whether the exponent could be raised by a fixed positive amount. Hakan Karakuş’s [lower bound](../papers/the-cost-of-half-a-unit-in-square-packing.pdf) raises it by $1/10$.

[Bui](https://arxiv.org/abs/2508.04603v2) and [McClenagan](https://arxiv.org/abs/2602.01484) obtained the upper bound $W(x)=O(x^{3/5})$ for all sufficiently large real $x$. Thus half-integers attain the worst possible order of waste. The repository proves **both directions in Lean**, using a [three-orientation construction](orientations.md#how-the-third-orientation-helps) for the upper bound.

[Matching bounds in Lean](../SquarePacking/WastedSpace.lean#L81) · [The cost of half a unit in square packing](../papers/the-cost-of-half-a-unit-in-square-packing.pdf) · [Three orientations suffice for optimal-order square packing](../papers/three-orientations-suffice-for-optimal-order-square-packing.pdf#page=7)

## Why the exponent is three fifths

### A half-unit shift reverses the grid phase

Imagine starting an upright grid at each wall. Opposite grids agree at integer side lengths. At a half-integer side they disagree by half a cell. Record a displacement $t$ by its **phase** $e(t)=\exp(2\pi i t)$. A shift by a whole cell leaves the phase unchanged, while half a cell changes its sign.

To follow the horizontal phase through a tile, subtract the tile’s own horizontal coordinate from the position on the board. At the entry and exit edges that coordinate is $0$ or $1$, so the phase agrees with the surrounding grid. The difficult crossings are through the other two edges. A path following the tile direction runs almost parallel to them, which lets the proof [bound the effect of those crossings](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=4) by nearby uncovered area.

In an $a\times b$ rectangle with $N$ tiles, write $E=ab-N$. Let $A(t)$ be the sum of squared inclinations $\theta_Q^2$ over tiles with $\theta_Q\le t$, where inclination is the absolute angle from alignment. Following the two grid phases through the packing gives, for a small cutoff $\sigma$ and an absolute constant $K$,

```math
a\lvert e(b)-1\rvert+b\lvert e(a)-1\rvert
\lesssim E/\sigma+A(K\sigma).
```

The left side measures the mismatch between opposite walls. The first term on the right bounds the effect of gaps and paths that encounter large tilts. Nearly upright tiles can absorb some mismatch too, but their contribution is quadratic in the angle. At side $L=k+1/2$ the left side is $4L$. How much mismatch can small tilts absorb?

### How one Fourier mode measures tilt

Integrate the diagonal wave $e(x+y)$ over one tile. An upright unit square contributes zero. For a tile centered at $(x_Q,y_Q)$ and tilted through a small angle $\theta$, the response is

```math
e(x_Q+y_Q)\,S(\cos\theta+\sin\theta)\,S(\cos\theta-\sin\theta),
\qquad S(t)=\frac{\sin(\pi t)}{\pi t},\quad S(0)=1.
```

The two arguments of $S$ move to opposite sides of its simple zero at $1$. The two values of $S$ therefore have opposite signs, and their product has magnitude of order $\theta^2$ for either direction of tilt. The center phases could still cancel. The proof weights the wave by a smoothed prediction of the conjugate center phase so that the small-tilt contributions add.

On the tiles the integral now measures angular energy. Over the whole board the oscillations largely cancel. Comparing the two evaluations at smoothing radius $1/\tau$ gives

```math
A(\tau^2)\lesssim 1+E/\tau^2+\tau E^2.
```

### Balancing the two errors

For large $E$, choose $\tau=E^{-1/3}$. Both error terms become $E^{5/3}$. Taking $\sigma$ proportional to $\tau^2$ with $K\sigma\le\tau^2$ makes $E/\sigma$ the same order. For bounded $E$, a fixed cutoff and $A(\pi/4)\lesssim E^2$ suffice. At a half-integer side this gives

```math
4L\lesssim E+E^{5/3}
\qquad\Longrightarrow\qquad E\gtrsim L^{3/5}.
```

**Why the construction matches.** Fill a corner with an upright grid and pack tilted stacks into two bands of width $h$. The stacks lose $O(L/\sqrt h)$ area. Two [staircase layers](orientations.md#how-the-third-orientation-helps) keep the loss at their ends to $O(h^{3/4})$. Balancing these costs gives $h\asymp L^{4/5}$ and waste $O(L^{3/5})$.

[Phase transport, p. 4](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=4) · [Fourier estimate, p. 8](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=8) · [Boundary argument, p. 10](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=10)

### Counting tilted tiles

If $T_+$ tiles are tilted, then $A(t)\le t^2T_+$. At a half-integer side the boundary estimate gives $L\lesssim E/\sigma+\sigma^2T_+$. With $E=O(L^{3/5})$, take $\sigma$ to be a large constant times $L^{-2/5}$ so the first term accounts for at most half the mismatch. The second term then forces [$T_+\gtrsim L^{9/5}$](../SquarePacking/WastedSpace/TiltCounts.lean#L101).

<a id="two-inclination-intervals"></a>[Two different inclination scales](orientations.md#how-many-tiles-must-turn) must occur in the same packing. <a id="counting-the-two-orientations"></a><a id="counting-the-three-orientations"></a>The [counts with two or three orientations](orientations.md#counts-with-two-or-three-orientations) explain what changes under an angle limit. <a id="constructing-the-populations"></a>[Matching examples](orientations.md#constructing-the-populations) show how much the counts can vary.

<a id="when-a-fourth-inclination-is-necessary"></a><a id="sharp-counts-at-several-thresholds"></a><a id="prescribing-the-limiting-counts"></a>
Reaching the largest possible count above a tilt threshold can force a [fourth inclination](orientations.md#when-a-fourth-inclination-is-necessary). For several thresholds, see the [exact number of orientations](orientations.md#sharp-counts-at-several-thresholds) and the [criterion for limiting counts](orientations.md#prescribing-the-limiting-counts).

## Why the distance to an integer appears

Write $\lVert t\rVert$ for the distance to the nearest integer. Since $\lvert e(t)-1\rvert=2\sin(\pi\lVert t\rVert)\ge4\lVert t\rVert$, the same proof gives a bound on the minimum waste $W(a,b)$ for **all real side lengths** $a,b>0$.

```math
p=\max\lbrace a\lVert b\rVert,b\lVert a\rVert\rbrace,
\qquad p\lesssim E+E^{5/3},
\qquad W(a,b)\gtrsim\min\lbrace p,p^{3/5}\rbrace.
```

For a square of side $x=k+r$ with $0<r<1$, $p=x\min(r,1-r)$. At each fixed $r$ this grows linearly with $k$. Together with the upper bound this gives $W(k+r)=\Theta_r(k^{3/5})$. The constants can be taken uniformly when $r$ stays a fixed distance from both endpoints. [Gerko](https://hexagonmath.org/2611.01452v1) also obtained the fixed-fraction result.

### Just above an integer

<a id="adding-squares-to-a-grid"></a><a id="the-uniform-additive-gap"></a>
For large $k$ and $0<r\le1/2$, [Gerko’s Theorem 3(a)](https://hexagonmath.org/pdf/2611.01452v1#page=2) gives $W(k+r)\asymp\min\lbrace kr,k^{3/5}\rbrace$. The [Lean proof](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) covers both unrestricted packings and packings with at most three orientations. The terms balance at $r=k^{-2/5}$, the scale of the side increase needed for the [first extra tile](adding-squares.md#the-first-extra-square). This transition also determines the [gap above the area bound](adding-squares.md#the-uniform-additive-gap).

**When the grid still wins.** If $r>0$ and $r=o(k^{-2/5})$, the [exact grid count](../SquarePacking/WastedSpace/GridThreshold.lean#L62) gives $W(k+r)=2kr+r^2$ for all sufficiently large $k$. In particular, even when $kr\to\infty$, the ratio $W(k+r)/((k+r)r)$ tends to $2$. This answers [Gerko’s question about the limit](../papers/one-more-square-above-a-grid.pdf#page=2).

<a id="the-explicit-tile-margin"></a><a id="summing-over-a-packing"></a><a id="tilted-tiles-above-a-grid"></a>
The [signed tile estimate](adding-squares.md#the-explicit-tile-margin) helps explain why the grid stays optimal. Even one extra tile can force [both tilt populations](orientations.md#tilted-tiles-above-a-grid). <a id="adding-tiles-with-one-or-two-orientations"></a>With [only two orientations](orientations.md#adding-tiles-to-a-grid) the first extra tile costs order $k^{-1/3}$. <a id="averaging-the-ends-of-tilted-rows"></a>At side $k+3/5$, [averaging the ends of tilted rows](adding-squares.md#averaging-the-ends-of-tilted-rows) gives an explicit waste bound for every grid size.

## How little can half a unit cost?

The growth theorem guarantees that the waste eventually exceeds any fixed value. Can any half-integer square larger than the one at side $6.5$ waste less than the $6\times6$ grid there?

```math
W(6.5)=\frac{25}{4}=\min_{k\in\mathbb Z,\,k\ge6} W(k+\tfrac12).
```

At $6.5$ the grid leaves $6.5^2-36=25/4$. The starting point is sharp too. For $0\le k<6$ the grid alone leaves $k+1/4<25/4$.

The **computer-assisted proof** excludes the first count that would violate the bound. For integers $k\ge6$ the three formulations are equivalent.

```math
W(k+\tfrac12)\ge\frac{25}{4}
\quad\Longleftrightarrow\quad P(k+\tfrac12)\le k^2+k-6
\quad\Longleftrightarrow\quad s(k^2+k-5)>k+\tfrac12.
```

Give the board a nonnegative density such that every unit square in it captures mass at least one. Disjoint interiors then bound the number of tiles by the total mass. At $6.5$ the certificate has mass $36.99998999997$. Even this tiny margin below $37$ rules out a 37th tile, and the grid fits 36.

The [six individual measures](finite-square-packing.md#fifteen-strict-side-bounds) cover $6\le k\le11$. One [periodic construction](../verification/external/square-packing/PROVENANCE.md#periodic-fields-and-verifier) covers every larger board. Both build on work by Hiroaki Hosono and Joost de Winter. The proof of the minimum is independent of the cited side bounds used in the [grid comparison](#when-can-a-packing-beat-the-grid).

### Half-integer rectangles

The four corners supply a fixed saving in mass relative to area. Each extra unit of wall has mass exactly equal to its area, so the saving persists as either side grows. For a square, a saving just above $21/4$ suffices. Since $(k+1/2)^2$ has fractional part $1/4$ and the tile count is an integer, the next possible waste above $21/4$ is $25/4$.

| Board sides $k+1/2,\ell+1/2$ | Saving in mass | Upper bound on tile count |
| --- | ---: | --- |
| $k,\ell\ge12$ | $5.2518716919$ | $k\ell+\lceil(k+\ell)/2\rceil-6$ |
| $k,\ell\ge16$ | $5.7503345627171875$ | $k\ell+\lfloor(k+\ell)/2\rfloor-6$ |

For $k,\ell\ge12$, equal parity forces waste at least $25/4$ and opposite parity at least $23/4$. For $k,\ell\ge16$ the latter improves to $27/4$.

The finer measure also tolerates a small enlargement. With $L=k+1/2$ and $k\ge16$, the proof moves each tile separately back inside the original board. Lean [bounds the mass gained at a wall](../SquarePacking/Finite/FineGrid/Windows.lean#L135) for either direction of motion. Together with the local coverage checks, this gives

```math
s(k^2+k-5)>L+\frac1{84L}.
```

The paper’s appendix gives an independent argument by slicing. With waste $E$ on a square of side $L$, it proves $L\lVert L\rVert\le E+400E^2/\sqrt3$ without computation. This suffices for the same $25/4$ bound once $k\ge12750$. An independent [six-direction proof](../SquarePacking/WastedSpace/Slicing.lean) obtains both appendix inequalities using [local geometric checks](../verification/external/planar/README.md#six-slicing-directions).

[How little can half a unit cost?](../papers/how-little-can-half-a-unit-cost.pdf) · [LaTeX](../papers/how-little-can-half-a-unit-cost.tex) · [Enlargement argument](../papers/how-little-can-half-a-unit-cost.pdf#page=6) · [Slicing argument](../papers/how-little-can-half-a-unit-cost.pdf#page=8)

### When can a packing beat the grid?

For $6\le x<10$ put $k=\lfloor x\rfloor$. **Every packing with more than $k^2$ tiles wastes strictly more than five units of area.** Thus

```math
W(x)\le5\quad\Longleftrightarrow\quad x\le\sqrt{k^2+5}.
```

On the right-hand interval $P(x)=k^2$. The theorem leaves open whether the grid stays optimal farther to the right.

For each $k=6,7,8,9$ it suffices to consider $k^2<n\le(k+1)^2-5$. The last count requires side at least $k+1$. At each earlier count a lower bound $L_n$ for $s(n)$ gives $L_n^2-n>5$. The closest case is $n=65$, where $8.366602^2-65=5.000029026404$.

**Inputs.** The [grid argument](../papers/how-little-can-half-a-unit-cost.pdf#page=7) uses [twelve local certificates](../SquarePacking/Finite/Endpoints.lean#L50) and [32 cited side bounds](../verification/external/square-packing/data/survey.csv) from the [original survey](../verification/external/square-packing/PROVENANCE.md). The [finite catalogue](finite-square-packing.md#results-by-count) records later improvements for 43, 58, 75 and 94 tiles. The [original fifteen measures](finite-square-packing.md#fifteen-strict-side-bounds) also include 104, 105 and 127. [All 47 inputs](../verification/external/square-packing/inputs.txt)

## Approaching an integer from below

At every integer $k$ the grid has zero waste. From the left the waste tends to the [first deletion count that permits compression](grid-deficiency.md#the-jump-in-wasted-space), $D(k)=c^\ast(k)+1$. The following bound holds over the **entire half-interval**, with one absolute constant $c>0$ for all sufficiently large $k$.

```math
W(k-\delta)\ge c k^{3/8},\qquad 0<\delta\le\tfrac12.
```

A horizontal section of width $k-\delta$ can contain at most $k-1$ central chords of unit tiles. This leaves at least $1-\delta\ge\tfrac12$ to account for on each tested line. Measuring waste in the actual container preserves this half-unit even when $\delta$ depends on $k$. The proof also gives $W(a,b)\gtrsim\max\lbrace b^{3/8},b/a\rbrace$ for integer heights $b$ sufficiently large and widths $a\ge1$ within half a unit strictly below an integer. [Square and rectangle bounds](../SquarePacking/WastedSpace/BelowInteger.lean#L126) · [Phase estimate on real sections](../SquarePacking/Transport/RealSectionDefect.lean)

<a id="strict-compression"></a><a id="noninteger-optima"></a>
For a packing of $N$ tiles at side $k-\delta$, the deletion count in [strict compression](orientations.md#strict-compression) splits as $k^2-N=E+2k\delta-\delta^2$. Here $E$ is the waste in the smaller square and $2k\delta-\delta^2$ is the area removed. The distinction also enters the [two-orientation criterion for exact optima](orientations.md#noninteger-optima).

### Estimates under review

The full proposed order for $W(k-\delta)$ is

```math
F(k,\delta)=\max\left\lbrace k^{3/8},\;k^{6/11}\delta^{3/11},\;k^{3/5}\delta^{2/5}\right\rbrace.
```

| Setting | Proved lower bound | Proposed order in the working draft |
| --- | --- | --- |
| Square of side $k-\delta$ | $W(k-\delta)\gtrsim k^{3/8}$ | $F(k,\delta)$ |
| Area excess $s(n)^2-n$ for $n=k^2-m$, $1\le m\le k$ | $\min(m,c k^{3/8})$ for an absolute $c>0$ | $\min(m,\max(k^{3/8},(km)^{3/11},k^{1/5}m^{2/5}))$ |
| Rectangle of large integer height $b$ and width $1\le a=k-\delta\le b$ | $W(a,b)\gtrsim\max(b^{3/8},b/a)$ | $\max(F(b,\delta),b/a,b\sqrt{\delta/a})$ |

The three terms in $F$ exchange dominance at $\delta=k^{-5/8}$ and $\delta=k^{-3/7}$. The argument for the full profile uses a signed periodic test, a diagonal Fourier estimate on selected strips and a construction under sloping roofs. **Lean proves the middle column. The full profiles in the last column remain under review.** The [prescribed-count bound](../SquarePacking/WastedSpace/BelowInteger.lean#L192) also covers $m=0$.

For example, at $m=\lfloor\sqrt k\rfloor$ the proposed order for prescribed counts would give $s(n)-\sqrt n\asymp k^{-13/22}$. The left limit in the rectangle prediction would give a deletion cost of order $\max(b^{3/8},b/k)$ to narrow a $k\times b$ grid while keeping the height $b$ fixed, for $2\le k\le b$.

## Open questions

- Does $W(k+1/2)/k^{3/5}$ converge? If so, what is its limit?
- For fixed $0<r<1$, how does the leading behavior of $W(k+r)$ depend on $r$?
- How far below an integer does the waste stay of order $k^{3/8}$? The proposed profile predicts a transition at a shortfall of order $k^{-5/8}$.

## Verification

| Claim | Proof and inputs |
| --- | --- |
| Half-integer order | **Lean** · [Lower bound](../SquarePacking/WastedSpace.lean#L35) · [Three-orientation construction](../SquarePacking/WastedSpace/Orientations.lean#L135) · [Both bounds together](../SquarePacking/WastedSpace.lean#L81) |
| All rectangles and fixed fractional parts | **Lean** · [Rectangle and square lower bounds](../SquarePacking/WastedSpace.lean#L22) · [Fixed fraction](../SquarePacking/WastedSpace.lean#L68) · [General upper bound](../SquarePacking/WastedSpace/Orientations.lean#L154) · [Sharp order away from integers](../SquarePacking/WastedSpace/Orientations.lean#L160) |
| Near integers | **Lean** · [Above](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) · [Exact grid count](../SquarePacking/WastedSpace/GridThreshold.lean#L62) · [Below](../SquarePacking/WastedSpace/BelowInteger.lean#L126) · [Rectangle height](../SquarePacking/WastedSpace/BelowInteger.lean#L107) and [aspect ratio](../SquarePacking/WastedSpace/BelowInteger.lean#L149) · [Prescribed counts](../SquarePacking/WastedSpace/BelowInteger.lean#L192). The [full proposed profile](#estimates-under-review) remains under review. |
| Sharp minimum $25/4$ | **Lean + computation** · [Measure bound](../SquarePacking/Finite/Measure.lean#L69) · [Uniform inequality](../SquarePacking/Finite/HalfIntegers.lean#L35) · [Equality](../SquarePacking/Finite/HalfIntegers.lean#L54) · [Minimum](../SquarePacking/Finite/HalfIntegers.lean#L68) · [Six boards and periodic coverage](../verification/external/square-packing/README.md) |
| Rectangles and the extra $1/(84L)$ | **Lean + computation** · [Parity bounds](../SquarePacking/Finite/Rectangles.lean#L40) · [Fine field](../SquarePacking/Finite/Rectangles.lean#L50) · [Wall shifts](../SquarePacking/Finite/FineGrid/Windows.lean#L135) · [Enlargement](../SquarePacking/Finite/Envelope.lean#L72) · [Local coverage checks](verification.md#finite-squares-and-half-integer-rectangles) |
| Waste at most five for $6\le x<10$ | **Lean + computation** and 32 cited bounds · [Extra tiles](../SquarePacking/Finite/Grid.lean#L51) · [Exact threshold](../SquarePacking/Finite/Grid.lean#L88) · [Source of each input](../verification/external/square-packing/README.md#local-and-cited-inputs) |

### The paper and the Lean proof

The [lower-bound paper](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=10) integrates the phase error over a strip. Lean bounds the [flux across tile edges](../SquarePacking/Transport/PhaseEdgeFlux.lean#L36) separately and obtains [phase predictions](../SquarePacking/Transport/RealPrediction.lean#L197) from the regularized fields of the [earlier proof](https://github.com/Hakkush-07/square-packing/tree/e12e5458523741d8fd8258ff3e1179d971898f19). That proof used Fejér kernels and four copies of the packing. The current proof uses one diagonal mode on any real rectangle.

[Exterior grids](../SquarePacking/Geometry/RealExteriorGrid.lean) · [Boundary estimate](../SquarePacking/WastedSpace/BoundaryCost.lean#L23) · [Tile response](../SquarePacking/Fourier/RotatedFrequency.lean#L183) · [Diagonal moment](../SquarePacking/Fourier/DiagonalMoment.lean#L51) · [Transverse interaction](../SquarePacking/Transport/JointFlow.lean#L109) · [Energy estimate](../SquarePacking/Fourier/DiagonalRigidity.lean#L61) · [Choice of scale](../SquarePacking/Fourier/DiagonalRigidity.lean#L102)

[LaTeX source](../papers/the-cost-of-half-a-unit-in-square-packing.tex) · [Lean library](lean.md) · [Build the proofs](verification.md#lean-proofs) · [Run the finite checks](verification.md#finite-squares-and-half-integer-rectangles)
