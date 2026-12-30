# Orientations and tilt in square packing

[All results](../README.md#results) · [Notation](notation.md) · [I. Number of orientations](#part-i-how-many-orientations-are-necessary) · [II. Tilt counts](#part-ii-how-many-tiles-must-tilt-and-by-how-much) · [Open questions](#open-questions) · [Verification](#verification)

**How many angles does a tight packing need?** At sufficiently large half-integer sides, **three orientations** come [within 3.46% of the least possible waste](#how-close-can-three-orientations-get). **Four orientations** are [necessary](#three-orientation-gap) and [sufficient](#a-four-orientation-upper-bound) to attain the sharp leading coefficient. Three also suffice for the side increase needed to add one tile to a grid. Shrinking the grid with the fewest deletions up to a constant factor takes **four**.

An **orientation** is a signed angle modulo a quarter turn. Its **inclination** $\alpha_Q$ is the absolute value of the representative in $[-\pi/4,\pi/4)$. Thus $+\theta$ and $-\theta$ give two orientations but one inclination when $0<\theta<\pi/4$.

<a id="theorems"></a>

## Part I. How many orientations are necessary?

For $N$ unit squares packed at side $L$, the waste is $E=L^2-N$. With at most $j$ freely chosen orientations, write $W^{(j)}(L)$ for the minimum waste and $s^{(j)}(N)$ for the minimum side. For unrestricted packings write $W(L)$ and $s(N)$.

For a positive integer $k$, let $D^{(j)}(k)$ be the fewest deletions from a $k\times k$ grid that allow the remaining tiles to fit at a side strictly below $k$ with at most $j$ orientations. We may rearrange every tile and choose the angles afresh for each packing.

<a id="waste-minimum-side-and-grid-thresholds"></a>

Each entry gives the order up to constant factors as $k$ grows. **Bold** marks the first number of orientations that attains the unrestricted order.

| Quantity | Two orientations | Three orientations | Four or more |
| --- | :---: | :---: | :---: |
| [Waste at a half-integer side](#the-cost-of-limiting-orientations) $W^{(j)}(k+1/2)$ | $k^{2/3}$ | **$\boldsymbol{k^{3/5}}$** | $k^{3/5}$ |
| [Side increase for one extra tile](#adding-tiles-to-a-grid) $s^{(j)}(k^2+1)-k$ | $k^{-1/3}$ | **$\boldsymbol{k^{-2/5}}$** | $k^{-2/5}$ |
| [Deletions for strict compression](#strict-compression) $D^{(j)}(k)$ | $k^{1/2}$ | $k^{2/5}$ | **$\boldsymbol{k^{3/8}}$** |

**Does the same number of angles attain the exact optimum?** Matching the order allows a constant factor. Exact optimality requires $s^{(j)}(n)=s(n)$. For all sufficiently large $n$, [two orientations suffice exactly when the optimum side is an integer](#noninteger-optima). There are entire [intervals of tile counts](#when-four-orientations-beat-three) where every optimum needs at least four distinct inclinations.

[Waste](#the-cost-of-limiting-orientations) · [All tile counts](#upper-bounds-for-every-tile-count) · [Near integers](#two-orientations-near-integers) · [Shrinking and enlarging a grid](#shrinking-and-enlarging-a-grid) · [Exact optima](#noninteger-optima) · [Fixed angles](#a-fixed-set-of-angles)

### The cost of limiting orientations

Suppose $\mathrm{dist}(L,\mathbb Z)\ge\delta$ for a fixed $0<\delta\le1/2$. As $L$ grows, the minimum waste has the following orders.

| Available orientations | Minimum waste | One choice attaining the order |
| --- | --- | --- |
| One | $\Theta_\delta(L)$ | Upright grid |
| Two | $\Theta_\delta(L^{2/3})$ | Grid and one tilt of order $L^{-1/3}$ |
| Three or more | $\Theta_\delta(L^{3/5})$ | Grid and tilts $-\theta,+\gamma$ with $\theta\asymp L^{-2/5}$ and $\gamma\asymp L^{-1/5}$ |

The [two-orientation upper bound](#two-orientations-near-integers) gives $W^{(2)}(L)\le5L^{2/3}$ for **every $L\ge0$**. The three-orientation estimate holds for sufficiently large real $L$. The lower bounds allow every angle to depend on $L$. For fixed $0<r<1$, the ratio $W^{(2)}(k+r)/W(k+r)$ therefore grows like $k^{1/15}$. At integer sides a grid has zero waste.

For a fixed $0<r<1$, choosing the stack height according to the distance $1-r$ to the next integer gives an explicit coefficient.

```math
\limsup_{k\to\infty}\frac{W^{(2)}(k+r)}{k^{2/3}}
\le 3\bigl(4(1-r)\bigr)^{1/3}.
```

[Proof](../papers/extra-squares-and-a-fixed-tilt.pdf#page=4) · [Finite estimate](../SquarePacking/Finite/Goebel/FixedFraction.lean#L21) · [Lean bound with arbitrary positive slack](../SquarePacking/Finite/Goebel/FixedFraction.lean#L42)

#### Why two orientations cost more

Write $`p=L\,\mathrm{dist}(L,\mathbb Z)`$. For one orientation a [chord argument](../SquarePacking/WastedSpace/Chords.lean#L122) gives $E\gtrsim p$. With two orientations it gives $bp\lesssim E$, where $b$ is the largest inclination. For small $b$ a [Fourier estimate](../SquarePacking/WastedSpace/BoundedTilt/Energy.lean#L68) gives $p\lesssim E+bE^2$. Combining the inequalities yields $E\gtrsim\min\lbrace p,p^{2/3}\rbrace$. If $b$ is bounded away from zero the chord bound alone suffices.

#### How the third orientation helps

[Bui and McClenagan](wasted-space.md#the-cost-of-half-a-unit-in-square-packing) obtained the unrestricted upper bound $O(L^{3/5})$. Hakan Karakuş’s construction adapts McClenagan’s alternating staircases to achieve that order with just three orientations.

Place an integer grid in a corner and fill the two remaining bands with parallel stacks. A quarter turn lets the second band reuse the tilt of the first. For bands of width $h$, the stacks lose $O(L/\sqrt h)$ area. Filling the ends with upright cells costs $O(h)$, giving $h\asymp L^{2/3}$ for two orientations. Two staircase layers reduce the cost of the ends to $O(h^{3/4})$. Balancing the costs now gives $h\asymp L^{4/5}$ and waste $O(L^{3/5})$.

![A block of 2,041 squares. Teal squares have the same inclination in both layers. In the enlarged rows, the line through the starting vertices changes slope.](assets/three-orientation-block.svg)

The block shown has 2,041 tiles, with $q=8$ and width offset $1/2$ in the [exact check](../verification/external/orientations/README.md#staircase-blocks). The dots mark the starting vertices. In the upper layer the next tile advances one unit along its edge and slides a little in the perpendicular direction. This changes the slope of the row of starting vertices while preserving the tile orientation. The row count resets the output width to the interval needed by the next block.

[Three orientations suffice for optimal-order square packing](../papers/three-orientations-suffice-for-optimal-order-square-packing.pdf) · [LaTeX](../papers/three-orientations-suffice-for-optimal-order-square-packing.tex) · [Block checks](../verification/external/orientations/README.md#staircase-blocks)

#### A four-orientation upper bound

Write $L=k+r$ with $k$ an integer and $0\le r\le1$. A fourth orientation gives an explicit upper coefficient throughout the interval. With $\Delta=1-r$ the bound is

```math
W(L)\le W^{(4)}(L)\le
\frac{10}{3}\bigl(12\sqrt{2}\,\Delta\bigr)^{2/5}L^{3/5}
+O\bigl(\Delta^{9/20}L^{11/20}+\sqrt L\bigr).
```

For every fixed $0<r<1$ the [matching lower bound](wasted-space.md#where-does-the-sharp-coefficient-come-from) proves that **four orientations attain the unrestricted leading coefficient**. At half-integers the coefficient is $7.8405268168\ldots$. The upper estimate is uniform even when $\Delta$ tends to zero. At integer sides the grid gives zero waste.

In each of the four ends of the bands, alternating layers fill a trapezoid. The fourth orientation lets the rows on the two sides tilt differently. The exposed boundary slowly changes slope. A [sequence of ramps and tents](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=5) restores the original slope by gathering the gap into a narrow triangle, where upright columns recover most of its area. For stacks whose tiles have an edge of slope $-t$, the leading costs of the stacks and the ends are $2Lt$ and $16\sqrt{2}(1-r)t^{-3/2}$. Minimizing their sum gives the coefficient above.

[A four-orientation upper bound for square packing](../papers/a-four-orientation-upper-bound-for-square-packing.pdf) · [LaTeX](../papers/a-four-orientation-upper-bound-for-square-packing.tex) · [Explicit remainder and threshold](../SquarePacking/WastedSpace/FourAngles/Envelope.lean#L67)

#### How close can three orientations get?

For each **fixed** $0<r<1$, there is a $\delta_r>0$ such that three orientations waste at least $1+\delta_r$ times the unrestricted minimum for all sufficiently large $k$. The [gap](#three-orientation-gap) persists even if the three angles change with $k$. For $L=k+r$ and the [sharp unrestricted coefficient](wasted-space.md#where-does-the-sharp-coefficient-come-from) $F(r)$,

```math
(1+\delta_r)W(L)\le W^{(3)}(L)\le
\left(\frac{32}{27}\right)^{1/5}F(r)L^{3/5}
+O_r(L^{11/20}).
```

At half-integers the unrestricted coefficient is $7.8405268168\ldots$ and this construction gives an upper coefficient of $8.111524558576\ldots$. The ratio of the two coefficients is $(32/27)^{1/5}=1.0345637159\ldots$. Thus three orientations eventually come within **3.46%** of unrestricted waste. The [strict lower bound](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L156) gives no numerical value for $\delta_r$.

**Where does the factor come from?** Keep the central stacks at slope $-t$ and give both alternating layers the same positive tilt. Changing the number of slots across the end wall from $1/t$ to $3/(2t)$ lets the rows fit both ways. The cut changes by a fixed amount per pair, so the same ramps and tents can restore it after a known number of pairs. The leading cost of the ends becomes $\frac{64}{3}\sqrt{4/3}(1-r)t^{-3/2}$. Balancing it against $2Lt$ gives the factor above.

**Why is there a gap?** Suppose three orientations could approach the sharp coefficient. The [largest tilt](#high-intervals) would then have to spread into new parts of the packing. Even after trimming the windows near boundaries, this would give a fixed amount of newly occupied width on the $L^{4/5}$ scale. Measuring the turns of the tiles on those same windows gives an upper bound that becomes arbitrarily small as we shorten the observation blocks. The [two estimates](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshConflict.lean#L40) are incompatible.

[Construction, §9](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=11) · [Proof of the gap, §6](../papers/sharp-waste-at-a-fixed-fractional-part.pdf#page=6) · [Upper limit](../SquarePacking/WastedSpace/ThreeAngles/Limit.lean#L33) · [Upper comparison](../SquarePacking/WastedSpace/ThreeAngles.lean#L22) · [Strict lower comparison](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L156)

#### A finite packing with four orientations

At side 1,572,864.5, an upright grid and three tilted directions fit **2,473,902,629,914 squares**, gaining 1,467,418 tiles over the upright grid alone. The two positive tilts alternate in the end walls. A single negative tilt serves both bands of parallel stacks.

```math
W^{(4)}(3145729/2)\le 421785/4.
```

The [integer certificate](../verification/external/orientations/four-angle/README.md) checks the joins between pieces as well as the individual pieces. The bound describes one packing, with no claim of optimality.

#### Upper bounds for every tile count

An upright grid and at most two bands sharing a single tilt give [a strict half-unit bound](goebel-packings.md#less-than-half-a-unit-above-the-area-bound) $s^{(2)}(N)<\sqrt N+1/2$ for **every $N\ge1948$**. Allowing the stack height to depend on $N$ gives the first bound below. The second follows by combining it with the three-orientation waste estimate.

```math
s^{(2)}(N)-\sqrt N\le \frac{3}{(2\sqrt N)^{1/3}},
\qquad
s^{(3)}(N)-\sqrt N\le \frac{1000}{N^{1/5}}
\qquad(N\ge1).
```

The [distance to the next grid](goebel-packings.md#bounds-for-every-tile-count) sharpens the first estimate for nonsquare counts. The powers $N^{-1/6}$ and $N^{-1/5}$ are sharp as uniform orders. At $N=k^2+1$, the [one-extra-tile bounds](#adding-tiles-to-a-grid) have these orders, while $\sqrt{k^2+1}-k\le1/(2k)$. At perfect squares both gaps vanish.

[Choosing the stack height](goebel-packings.md#bounds-for-every-tile-count) · [Theorem 4](../papers/smaller-squares-for-goebel-packings.pdf#page=6) · [Lean proof of sharpness](../SquarePacking/Finite/Goebel/Sharp.lean#L52)

**Four orientations.** For each positive count $N$ put $\rho(N)=\lceil\sqrt N\rceil-\sqrt N$, the gap from the area bound to the next available grid side. Then

```math
s(N)\le s^{(4)}(N)\le\sqrt N+
\frac{10}{3}3^{2/5}\rho(N)^{2/5}N^{-1/5}+O(N^{-9/40}).
```

Choose the band size at $\sqrt N$ before enlarging the side. If the trial side reaches the next integer, the grid already suffices. Otherwise the shortfall is at most $\rho(N)$, so the [uniform waste bound](#a-four-orientation-upper-bound) ensures that the added area pays for the waste. The error is additive and can exceed the correction close to a perfect square.

The [matching lower bound](adding-squares.md#one-formula-for-every-count) now covers **every count** with an additive error $o(N^{-1/5})$. In particular $s^{(4)}(N)-s(N)=o(N^{-1/5})$. The [uniform waste formula](wasted-space.md#one-formula-across-the-row) gives the analogous result for the whole interval of side lengths between consecutive integers.

[Theorem 4 and the first extra square](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=10) · [All counts](../SquarePacking/WastedSpace/FourAngles/Inverse.lean#L105) · [Smaller error for large counts](../SquarePacking/WastedSpace/FourAngles/Inverse.lean#L28)

### Two orientations near integers

The two sides have different transition scales. For $0<r\le1/2$ the orders below are uniform as $k$ grows. The explicit upper bounds work for **every positive integer $k$**, with the upright direction and at most one other orientation.

| Side | Order of the minimum waste | Upper bound | Transition |
| --- | --- | --- | --- |
| $k+r$ | $\min\lbrace kr,k^{2/3}\rbrace$ | $5\min\lbrace kr,k^{2/3}\rbrace$ | $r=k^{-1/3}$ |
| $k-r$ | $\max\lbrace \sqrt k,(k^2r)^{1/3}\rbrace$ | $9\max\lbrace \sqrt k,(k^2r)^{1/3}\rbrace$ | $r=k^{-1/2}$ |

The [first upper bound](../SquarePacking/WastedSpace/TwoOrientations.lean#L31) works throughout $0\le r<1$. Taking $k=\lfloor L\rfloor$ gives [the all-sides bound](../SquarePacking/WastedSpace/TwoOrientations.lean#L42) for $L\ge1$. For $L<1$ the whole area is at most $L^{2/3}$.

#### Above the integer

The sign of the transported phase forces nearly a full turn on most lines once the waste is much smaller than $kr$. A second proof in Lean uses the [summed signed estimate](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L155) for very small $r$. If $E$ is smaller than a sufficiently small multiple of $kr$, at least $kr$ extra tiles fit and the chord bound gives $b\lesssim E/k$. The signed estimate charges the extra count to $809r$ times the angular energy $A$, so $k\le809A$. The bound $A\lesssim E+bE^2$ now gives $E\gtrsim k^{2/3}$. For larger $r$ the estimate away from integers applies.

#### Below the integer

Even a tiny shortfall prevents a horizontal line from crossing $k$ full tile widths. For $L=k-r$, Lean combines the [middle-height chord count](../SquarePacking/WastedSpace/TwoOrientationBelow/Sections.lean) with a [weighted Fourier estimate](../SquarePacking/WastedSpace/TwoOrientationBelow/Separation.lean#L112). For sufficiently large $k$ they give [two inequalities](../SquarePacking/WastedSpace/TwoOrientationBelow/Height.lean#L216) for every packing with at most two orientations,

```math
L\lesssim E^2,\qquad rL\lesssim E+E^3/L.
```

The first forces $E\gtrsim\sqrt k$ for every positive shortfall. Multiplying the second by $L$ and using the first gives $rk^2\lesssim E^3$. The second term dominates for $r>k^{-1/2}$.

**Matching construction.** Set $u=\max\lbrace \sqrt{k},(k^2r)^{1/3}\rbrace$. If $2k\le9u$, the grid of side $k-1$ suffices. Otherwise choose $q=\lceil3u/2\rceil$ and an upright core of side $k-q$. The [two bands](../SquarePacking/Finite/Goebel/NearIntegers.lean#L58) have height $q-r$. A stack of $q$ squares fits this height at a tilt satisfying $q\cos\theta+\sin\theta=q-r$ and $\sin\theta<2u/k$. Averaging the stack positions bounds the waste by $7u+2+(3u+2)u/k\le9u$.

#### Deleting tiles from the grid

Strict compression takes $\Theta(\sqrt k)$ deletions with two orientations, compared with [$\Theta(k^{3/8})$](grid-deficiency.md#the-cost-of-shrinking-a-perfectly-tiled-square) with unrestricted rotations. The following counts suffice even if one orientation must be upright.

| Target side | Sufficient deletions for $k\ge1$ | At $k=1000$ |
| --- | --- | ---: |
| [Any strict decrease](../SquarePacking/Finite/Goebel/Compression.lean#L91) | $\lfloor4\sqrt{2k}+2\rfloor$ | 180 |
| [Side $k-1/\sqrt k$](../SquarePacking/Finite/Goebel/NearIntegers.lean#L90) | $\lfloor9\sqrt k+6\rfloor$ | 290 |

These are upper bounds on the required number of deletions. In the first row, for $k\ge6$ take $q=\lfloor\sqrt{2k}\rfloor$. The [construction](../SquarePacking/Finite/Goebel/Compression.lean#L44) reaches side $k-1/q^3$. The loss is approximately $4k/q+2q$, which explains the choice of $q$.

**Exactly $m$ deletions.** For $0\le m\le k$ put $F_m=\max\lbrace\sqrt k,(km)^{1/3}\rbrace$. Then

```math
s^{(2)}(k^2-m)^2-(k^2-m)\le\min\lbrace m,9F_m\rbrace.
```

The grid gives the first term. If $m>9F_m$, take $L=\sqrt{k^2-m+9F_m}$. Then $0<k-L\le1/2$ and $k^2(k-L)\le km$. The waste estimate below $k$ gives $W^{(2)}(L)\le9F_m$, so at least $k^2-m$ tiles fit. The [matching lower bound](../SquarePacking/WastedSpace/TwoOrientationBelow.lean#L139) gives order $\min\lbrace m,F_m\rbrace$ uniformly for large $k$.

[Two-orientation square packing near integers](../papers/two-orientation-square-packing-near-integers.pdf) · [LaTeX](../papers/two-orientation-square-packing-near-integers.tex)

### Shrinking and enlarging a grid

#### Strict compression

With freely rotating tiles the [first deletion count that permits compression](grid-deficiency.md) is $D(k)=c^\ast(k)+1$. With a limit on orientations, each new tilt lets the construction save space in a different part of the packing.

| Available orientations | Deletions $D^{(j)}(k)$ | Angles in the construction |
| --- | --- | --- |
| Two | $\Theta(k^{1/2})$ | Grid and parallel stacks |
| Three | $\Theta(k^{2/5})$ | Add a common tilt for the end columns |
| Four or more | $\Theta(k^{3/8})$ | Add one tilt for the walls |

Sungjoon Ryu’s construction and Hakan Karakuş’s lower bound give the [unrestricted order](grid-deficiency.md#the-cost-of-shrinking-a-perfectly-tiled-square). The [four-orientation construction](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33) attains it. Three orientations require a factor of order $k^{1/40}$ more deletions. This lower bound still holds if **both signs** of each of three inclinations are allowed.

**An explicit bound with three orientations.** For every integer $k\ge1$, set $t=k^{1/5}$. Then

```math
D(k)\le D^{(3)}(k)\le\min\left\lbrace 20t^2,\;15.24t^2+54t\right\rbrace.
```

For $t\ge12$, [one tilt](../papers/how-many-orientations-does-strict-compression-need.pdf#page=11) shortens both strips and a second tilt fills columns at all four ends. The columns leave room for upright rows along both walls. The tilts have the same sign and tangents at most $3.001/t^3$ and $2.75/t$. At $k=12^5=248{,}832$ the bound allows 2,842 deletions and the [exact count](../verification/external/orientations/README.md#strict-compression) gives 2,720. For smaller grids the [two-orientation estimate](#deleting-tiles-from-the-grid) suffices. Inverting the bound gives a [lower bound on $K(d)$](grid-deficiency.md#explicit-bounds-on-the-starting-side).

**Where the fourth angle saves tiles.** With three orientations, a single column tilt serves all four ends of the bands. Rounding the upright rows separately can still waste too much. The [fourth angle](../papers/how-many-orientations-does-strict-compression-need.pdf#page=6) lets many rows share an aligned cut and fills the thin regions along the walls.

At the optimal deletion order, every packing has [four distinct groups of tiles](#four-simultaneous-tilt-counts) corresponding to the grid, stacks, columns and walls in the construction.

[How many orientations does strict compression need?](../papers/how-many-orientations-does-strict-compression-need.pdf) · [LaTeX](../papers/how-many-orientations-does-strict-compression-need.tex) · [Lower bound for three inclinations](../papers/how-many-orientations-does-strict-compression-need.pdf#page=2) · [Finite checks](../verification/external/orientations/README.md#strict-compression)

#### Adding tiles to a grid

How much must the side increase to fit $k^2+m$ squares? The [bounds for extra tiles](adding-squares.md#adding-several-squares) hold uniformly over integers $1\le m\le k$.

| Orientations | $s^{(j)}(k^2+m)-k$ |
| --- | --- |
| One | $\Theta(1)$ |
| Two | $\Theta(k^{-1/3}+m/k)$ |
| Three or more | $\Theta(k^{-2/5}+m/k)$ |

At side $k+r$, the exact maximum is $k^2$ throughout $0\le r<c$ with one orientation and $0\le r<c k^{-1/3}$ with two, for an absolute $c>0$. The two-orientation upper bound uses an upright grid and a single chosen tilt. The lower bound allows both angles to vary.

**Why the first extra tile matters.** The signed weight in *Tilt scales and one extra square* gives an obstruction that the waste estimate alone cannot detect. For sufficiently small $r>0$, any packing beating the grid must contain **two distinct signed orientations** within $O(r)$ of upright. It must also have maximum inclination $b$ satisfying $b^2kr\gtrsim1$. With only two orientations, $b=O(r)$, so $kr^3\gtrsim1$. With three or more, the [unrestricted lower bound](adding-squares.md#the-first-extra-square) gives the sharp order. [Proof for one and two orientations](../papers/tilt-scales-and-one-extra-square.pdf#page=12)

**Choosing the angles.** Here the orientations may depend on the grid size. This also applies to the [uniform gap above the area bound](adding-squares.md#the-uniform-additive-gap). For $1\le m\le(2-\eta)k$ with fixed $0<\eta<2$, that gap has order $k^{-1/3}$ with two orientations and $k^{-2/5}$ with three or more.

The [explicit constructions](adding-squares.md#explicit-constructions) give starting grid sizes when we choose the tilt in advance.

- <a id="one-extra-tile-below-the-half-unit-threshold"></a>[One extra tile](adding-squares.md#one-extra-tile-below-the-half-unit-threshold) fits at side $k+0.488224$ for every $k\ge42$ with one fixed tilt alongside upright tiles.
- <a id="tilted-rows-below-three-fifths"></a>[Tilted rows below $k+3/5$](adding-squares.md#tilted-rows-below-three-fifths) add $\lfloor k/4\rfloor$ tiles with opposite tilts at $k=46$. A single tilt alongside the grid suffices from $47$, and different choices add $\lfloor k/2\rfloor$ from $165$ or $k$ from $6187$.
- <a id="one-tilt-for-all-large-grids"></a>[One tilt for all large grids](adding-squares.md#one-tilt-for-all-large-grids) adds $\lfloor\alpha k\rfloor$ tiles below $k+\alpha/2+\Delta$ whenever $2k+\alpha\ge27(1-\alpha/2)/\Delta^3$ when $0<\alpha/2<\alpha/2+\Delta<1$.

### Noninteger optima

**When do two orientations give the exact minimum side?** For [all sufficiently large tile counts](../SquarePacking/WastedSpace/NonintegerOptima/Optimal.lean#L49) $n$,

```math
\boxed{s^{(2)}(n)=s(n)\quad\Longleftrightarrow\quad s(n)\in\mathbb Z}.
```

At an integer optimum the area bound guarantees enough grid cells. Now suppose $L=s(n)$ is noninteger and put $k=\lceil L\rceil$, $r=k-L$. Even counting opposite tilts together, every optimal packing has at least $cU(k,r)$ tiles outside **any two inclinations**, where $c>0$ is absolute and

```math
U(k,r)=\max\lbrace\sqrt k,(k^2r)^{1/3}\rbrace.
```

In particular, every large noninteger optimum uses **at least three inclinations**. The three signed angles $0,\theta,-\theta$ give only two inclinations. The proof gives no numerical cutoff for $n$.

#### A smaller square with more tiles

Take any noninteger side $L=k-r$ with $0<r<1$ and $k$ sufficiently large. Suppose a two-orientation packing holds $N>(k-1)^2$ squares. For an absolute $c>0$, three orientations fit at least $N+cU(k,r)$ tiles at side $L-cU(k,r)/k$. The construction gives a uniform bound for every shortfall $0<u\le 2$,

```math
W^{(3)}(k-u)\le6752\max\lbrace k^{3/7},k^{7/11}u^{4/11}\rbrace
\lesssim k^{-1/33}U(k,u).
```

The [two-orientation packing](../SquarePacking/WastedSpace/NonintegerOptima/Comparison.lean#L47) wastes at least a constant times $U(k,r)$. The third angle [fills rectangles of many widths](../papers/three-orientations-are-necessary-at-large-noninteger-optima.pdf#page=2) at the ends of the bands. The factor $k^{-1/33}$ tends to zero uniformly, so the recovered area pays for both the smaller side and the extra tiles. Allowing $u$ up to $2$ lets the improvement cross an integer.

**Side savings.** If the restricted minimum $L=s^{(2)}(n)$ is itself noninteger, take $k=\lceil L\rceil$ and $r=k-L$ at that side. The third orientation then saves the same order of side length as allowing arbitrary rotations,

```math
s^{(2)}(n)-s^{(3)}(n)\asymp s^{(2)}(n)-s(n)\asymp U(k,r)/k.
```

In the upper bound, [Lean gives](../SquarePacking/WastedSpace/NonintegerOptima/Savings.lean#L63) $s^{(2)}(n)-s(n)\le44U(k,r)/k$ for all sufficiently large such $n$.

[Three orientations are necessary at large noninteger optima](../papers/three-orientations-are-necessary-at-large-noninteger-optima.pdf) · [LaTeX](../papers/three-orientations-are-necessary-at-large-noninteger-optima.tex) · [Counting the exceptions](../papers/three-orientations-are-necessary-at-large-noninteger-optima.pdf#page=8)

#### When four orientations beat three

There are intervals where **every optimum needs at least four inclinations**. For some absolute $c>0$ and all sufficiently large $k$, take any integer $m$ with $18000k^{3/8}\le m\le ck^{2/5}$ and put $n=k^2-m$. Then

```math
k-1<\sqrt n\le s(n)\le s^{(4)}(n)<s^{(3)}(n)=k.
```

The interval lies between the two deletion thresholds, $D^{(4)}(k)\le m<D^{(3)}(k)$. Four orientations allow strict compression, and the upright grid attains the best side possible with three.

Even if we allow both signs, any three inclinations miss at least $ck^{2/5}$ tiles in every packing below side $k$ in this interval. Indeed, discarding all $t$ tiles outside the chosen inclinations leaves a packing with $m+t$ deletions. The three-inclination bound forces $m+t\ge 2ck^{2/5}$ for a sufficiently small choice of $c$.

[Lean proof of the interval](../SquarePacking/WastedSpace/CompressionAngles/Interval.lean#L53) · [Four inclinations in every optimum](../SquarePacking/WastedSpace/CompressionAngles/Interval.lean#L108)

### A fixed set of angles

The results here concern ordinary packings. For weighted tiles with capacity one at every point, see [covering measures and fractional packing](covering-measures.md).

**Fix any finite list $S$ of orientations.** At every sufficiently large noninteger side $L$, any packing using only $S$ admits a strictly smaller square for the same tiles. The replacement uses the upright orientation and at most one freely chosen tilt. The threshold depends on $S$.

If every nonzero inclination is at least $\theta_0>0$, then at $L=k+r$, $0<r<1$, the projection bound limits the measure of heights meeting tilted tiles to $CE/\theta_0$. Almost every other horizontal line loses at least $r$, since its covered length is integral. Hence

```math
E\ge \frac{r\theta_0 L}{\theta_0+Cr}.
```

The key is to make this bound uniform in $r$. If $N\le k^2$, the grid at side $k$ already wins. If $N>k^2$, the [signed grid test](../SquarePacking/WastedSpace/OrientationThreshold/Test.lean#L208) forces some inclination in $(0,Dr]$ for small $r$. A fixed list has a positive gap above zero, so $r$ is bounded away from zero. The displayed estimate now gives $E\ge c_S L$ for a constant $c_S>0$.

In this second case the saving is at least **$c_S/4$** for all sufficiently large $L$. Reducing the side by $c_S/4$ costs at most $c_S L/2$ in area. The new packing wastes only $O(L^{2/3})$, so there is room for all $N$ squares. This covers [upright squares and diamonds](#upright-squares-and-diamonds) without giving a numerical cutoff.

[Proof of Theorem 3](../papers/smaller-squares-for-goebel-packings.pdf#page=6) · [Lean proof](../SquarePacking/WastedSpace/FixedOrientations/Improvement.lean#L55)

#### Upright squares and diamonds

**Partial Lean.** For the fixed pair $0^\circ,45^\circ$, the working manuscript proposes a numerical cutoff. Its geometric estimates are under review. Suppose every tile is upright or turned through $45^\circ$. Write $L=m+x$ with $m=\lfloor L\rfloor$ and $0<x<1$. The proposed estimates are

```math
N>m^2\;\Longrightarrow\;x>1/33,\qquad N>m^2\;\text{ and }\;L\ge32\;\Longrightarrow\;E>L/20.
```

The first estimate concerns every noninteger side. The proof counts transitions from upright tiles to diamonds on horizontal and vertical lines. Short gaps force empty triangles beside a tile. Counting those triangles off periodic strips gives the restriction on $x$ and then the linear waste bound.

These estimates would imply that for **$N\ge10^{12}$ with $s(N)$ noninteger**, every optimum contains a tile with inclination strictly between $0^\circ$ and $45^\circ$. Otherwise $L=s(N)\ge10^6$ and a grid with two tilted bands would fit the tiles at side $L-1/2000$.

Independently, the [variable-height construction](goebel-packings.md#bounds-for-every-tile-count) gives $m<s(m^2+j)\le s^{(2)}(m^2+j)<m+1/33$ for integers $m\ge10^6$ and $1\le j\le m/100$.

Lean proves the [waste inequality](../SquarePacking/Finite/Diamonds.lean#L34) given the geometric estimates and constructs the [smaller replacement](../SquarePacking/Finite/Diamonds.lean#L88) given the waste and fractional-part bounds. The [near-grid bound](../SquarePacking/Finite/Diamonds.lean#L106) and the [asymptotic theorem for freely chosen pairs](#noninteger-optima) are unconditional. For [Göbel packings](goebel-packings.md), explicit improvements start at much smaller counts.

[Working manuscript](../papers/upright-squares-and-diamonds.pdf) · [LaTeX](../papers/upright-squares-and-diamonds.tex) · [Conditional Lean estimates](../SquarePacking/Finite/Diamonds.lean)

<a id="tilt-counts"></a>

## Part II. How many tiles must tilt, and by how much?

A tile has inclination **at scale** $x$ if $ax<\alpha_Q\le bx$ for suitable fixed constants $0<a<b$. The **tail** $T(x)$ counts every tile with inclination at least $x$. A packing can have the required number of tiles near $x$ and still fall far short of the largest possible tail.

The table assumes waste $E=L^2-N=O(L^{3/5})$ except in the row on strict compression. For $0<\beta\le2/5$, call a threshold $x=L^{-\beta}$ **sharp** if $T(x)\asymp L^{6/5+3\beta/2}$. Away from integers we require $\mathrm{dist}(L,\mathbb Z)\ge\delta$ for a fixed $\delta>0$.

| Question | Result |
| --- | --- |
| [Which tilts are unavoidable?](#how-many-tiles-must-turn) | Away from integer sides, the same packing has $\Omega(L^{9/5})$ tiles at scale $L^{-2/5}$ and $\Omega(L^{6/5})$ at scale $L^{-1/5}$. |
| [Where must the middle tilt occur?](#principal-intervals) | If three orientations approach the sharp coefficient, the middle tilt concentrates on a single interval of length of order $L^{4/5}$ on typical rows and columns. |
| [Where does the largest tilt occur?](#high-intervals) | Under the same hypothesis, paths through two selected principal intervals meet the largest tilt in two separated intervals, up to a small error in length. |
| [How many tiles does a fourth orientation add?](#three-orientation-gap) | At $L=k+r$ with fixed $0<r<1$, the gain is $\Theta_r(L^{3/5})$ tiles. |
| [Which tilts does strict compression require?](#four-simultaneous-tilt-counts) | With $O(k^{3/8})$ deletions, a packing below side $k$ needs four groups, from nearly upright tiles to tiles at scale $k^{-1/8}$. |
| [How many tiles can tilt by at least $x$?](#the-upper-tail) | $T(x)\lesssim L^{6/5}x^{-3/2}$ for $L^{-2/5}\le x\le\pi/4$. For each $x$, at most five orientations suffice to attain this order. |
| [When is a fourth inclination necessary?](#when-a-fourth-inclination-is-necessary) | Away from integers, a sharp count at $L^{-1/5}$ forces another group at scale $L^{-1/10}$. |
| [How many thresholds can be sharp together?](#sharp-counts-at-several-thresholds) | Away from integers, the maximum for $m\ge3$ orientations is $m-2$ fixed exponents. Only the first $m-2$ terms of $2/5,1/5,1/10,\ldots$ attain this maximum. |
| [Which limiting counts can coexist?](#prescribing-the-limiting-counts) | A nonnegative profile of normalized lower limits $c_\beta$ occurs exactly when $\sum_\beta\sqrt{c_\beta}<\infty$. The positive limits can occur on any finite or countably infinite set of exponents. |

### How many tiles must turn?

Suppose $E\le C L^{3/5}$ and $\mathrm{dist}(L,\mathbb Z)\ge\delta>0$. Even with arbitrarily many orientations, [both populations occur in the same packing](../SquarePacking/WastedSpace/TiltScales/Simultaneous.lean#L183). Constants may depend on $C,\delta$.

| Inclination scale | Required count | General upper bound in the interval |
| --- | --- | --- |
| $L^{-2/5}$ | $\Omega(L^{9/5})$ | $O(L^{9/5})$ |
| $L^{-1/5}$ | $\Omega(L^{6/5})$ | $O(L^{3/2})$ |

In particular, at half-integer sides at least a constant times $L^{9/5}$ tiles must turn.

<a id="tilted-tiles-above-a-grid"></a>
The [same two counts hold uniformly above a grid](../SquarePacking/WastedSpace/TiltScales/Near.lean#L63) at $L=k+r$, $0<r\le1/2$, if $N>k^2$ and $E\le C L^{3/5}$. If $r=O(k^{-2/5})$, a packing with [exactly one extra tile](../SquarePacking/WastedSpace/TiltScales/Near.lean#L114) already satisfies the waste bound by area. The condition $N>k^2$ matters because an upright grid can also meet the waste bound for small $r$. [Proof above the grid](../papers/tilt-scales-and-one-extra-square.pdf#page=18)

#### Counts with two or three orientations

Away from integers, order the signed orientations by increasing inclination and let $N_i$ count tiles using orientation $i$. In both cases below the least inclination is $O(L^{-1/2})$ and $N_2\le L^2-N_1\le2N_2$.

| Orientations and waste | Second orientation | Third orientation |
| --- | --- | --- |
| [Two](../SquarePacking/WastedSpace/TiltScales.lean#L189), $E=O(L^{2/3})$ | $\Theta(L^{5/3})$ tiles at scale $L^{-1/3}$ | None |
| [Three](../SquarePacking/WastedSpace/TiltScales/ThreeOrientations.lean#L76), $E=O(L^{3/5})$ | $\Theta(L^{9/5})$ tiles at scale $L^{-2/5}$ | $\Omega(L^{6/5})$ to $O(L^{7/5})$ tiles at scale $L^{-1/5}$ |

<a id="three-tilt-limits"></a>

**Why three orientations fall short.** Fix $0<r<1$, set $L=k+r$ and write $a=(12\sqrt{2}(1-r))^{2/5}$. Suppose for a contradiction that along some sequence $k\to\infty$ packings with at most three orientations satisfy $E/L^{3/5}\to F(r)=10a/3$, the [unrestricted leading coefficient](#a-four-orientation-upper-bound). For large $k$ there must be exactly three distinct inclinations. In increasing order they satisfy

```math
L^{2/5}\alpha_1\to0,\qquad
L^{2/5}\alpha_2\to a,\qquad
L^{1/5}\alpha_3\to\sqrt{2a}.
```

At half-integers the middle and largest limits are $\sqrt[5]{72}$ and $\sqrt[5]{48}$ respectively. The [Lean theorem](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/HighTilt.lean#L26) allows the angles to change with $k$. Keeping either scaled tilt a fixed distance from its limit forces a positive excess in the waste coefficient. The proof uses [equality in two separate variation estimates](wasted-space.md#equality-with-three-orientations).

<a id="principal-intervals"></a>

**Where do the tilted tiles lie?** Suppose three orientations approach the sharp coefficient as above. Pick a horizontal or vertical line uniformly across the board. Write $\alpha(t)$ for the inclination of the tile at position $t$ on the line, taking zero in gaps and on tile boundaries. On a typical line, the middle tilt is concentrated on **one interval** $I\subseteq[0,L]$. In probability as $k\to\infty$,

```math
\frac{|I|}{L^{4/5}}\longrightarrow\frac{2(1-r)}{a^2},
\qquad
\int_0^L\left(\alpha(t)-aL^{-2/5}\mathbf{1}_I(t)\right)^2\,dt
\longrightarrow 0.
```

For each tolerance $\varepsilon>0$, the [Lean theorem](../SquarePacking/WastedSpace/SharpWaste/Typical/Intervals.lean#L103) bounds both errors by $\varepsilon$ outside a set of lines of width at most $\varepsilon L$, once $k$ is large and the waste coefficient is close enough to $F(r)$. Gaps can occur inside the interval, and its endpoints can vary from line to line. The [proof](wasted-space.md#how-a-single-interval-emerges) also controls the energy of the other two inclinations.

One can [choose a row and a column together](../SquarePacking/WastedSpace/SharpWaste/Gap/CutChoice.lean#L37) so that both have these intervals and stay at least four units from every tile of the largest inclination. The column lies at least $L/8$ from the row’s interval. For any fixed $B>0$, the choices can also make the area of those highly tilted tiles within $B L^{2/5}$ of each line arbitrarily small compared with $L^{6/5}$.

<a id="high-intervals"></a>

**Where does the largest tilt occur?** Start at a point in the middle-tilt interval on the selected column. Follow the packing’s smoothed horizontal direction toward each wall. These paths can bend. Measure length by horizontal displacement. For almost every starting point in the limiting sense, the tiles of inclination $\alpha_3$ occupy **one interval on each side** of the column, up to an error of $o(L^{2/5})$. Both intervals stay at least $B L^{2/5}$ from the column. The selected row gives the same conclusion with the axes exchanged.

More precisely, for any fixed $B,\varepsilon>0$, the [two-interval theorem](../SquarePacking/WastedSpace/SharpWaste/Gap/PrincipalRuns.lean#L25) allows at most $\varepsilon L^{4/5}$ of exceptional starting positions on each sample line. On every remaining path the actual high-tilt indicator agrees with the union of the two intervals outside a set of length at most $\varepsilon L^{2/5}$. The [proof](../SquarePacking/WastedSpace/SharpWaste/Gap/Clocks.lean#L55) first compares the high lengths on nearby paths. They change with opposite signs on the two sides, modulo a common period. Each side must then contain a high visit on most paths. A third visit separated by a low reading would cost more variation than the sharp coefficient allows on a positive fraction of paths.

The two intervals also explain a factor of four in the variation estimate. Translating each by a short distance $h$ changes a length $h$ at each end. The [four pieces](../SquarePacking/WastedSpace/SharpWaste/Gap/FourEdges.lean#L49) stay separate on most paths. [Integrating over the paths](../SquarePacking/WastedSpace/SharpWaste/Gap/LongRuns.lean#L39) gives a lower bound in both directions. As the board size grows and then the relative step decreases, the bound approaches the full variation budget for each of the two profiles measured along paths between opposite walls.

The same factor appears when we compare neighboring paths. For a fixed transverse shift, the change in high length has a predicted sign on each side of the sample line. A change against that sign must cover almost a full period or more. This makes it possible to [count both signs](../SquarePacking/WastedSpace/SharpWaste/Gap/SpanTest.lean#L38) without knowing which pairs cross a period. [Reversing one comparison](../SquarePacking/WastedSpace/SharpWaste/Gap/CutSum.lean#L96) counts the variation once, up to a small error from paths crossing the sample line.

The [resulting estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/RestartRuns.lean#L48) controls the two profiles obtained by restarting the flow on shorter strips. For all four profiles, a region where the profile stays close to a constant on a slightly larger neighborhood carries little variation.

**Can we test many paths on the same grid?** On a band with the interval and width estimates above, [one displacement of the grid](../SquarePacking/WastedSpace/SharpWaste/Gap/SampleRuns.lean#L30) controls two counts separately. The first counts blocks containing a failed observation. The second counts blocks that start with a short high interval on the chosen side. A short start can still supply valid observations. If $n$ blocks fail, [absorbing isolated survivors](../SquarePacking/WastedSpace/SharpWaste/Gap/MissingBlocks.lean#L58) leaves at most $2n+1$ missing blocks.

**How much can the intervals change on this grid?** On [a near-sharp board](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledBoards.lean#L24), follow the vertical paths and count the widths that enter or leave the high interval between successive observations. Count each gap in the observations as one transition. The two sides of the column share a bound on the total change. [Reading the other side backwards](../SquarePacking/WastedSpace/SharpWaste/Gap/SpanShare.lean#L41) shows how much of that bound it must use. In units of the return length, with block size $b$ and reference time $T$, [gains and losses on the chosen side](../SquarePacking/WastedSpace/SharpWaste/Gap/BandMesh.lean#L26) are each at most $(1+b^3)T$. These measurements use the flow at the start of each transition.

**What can happen between two observations?** Away from [a small region around wasted space](../SquarePacking/WastedSpace/SharpWaste/Gap/CleanBits.lean#L74), nearby tiles agree on whether they have the largest tilt. A path that changes between two such readings [spends at least half a unit of time](../SquarePacking/WastedSpace/SharpWaste/Gap/CleanPath.lean#L44) in that region. Counting its area once lets us [approximate actual tile occupation](../SquarePacking/WastedSpace/SharpWaste/Gap/HistorySequence.lean#L24) by the intervals at the start of each ordinary step. On blocks without resets we can also [keep every point reached so far](../SquarePacking/WastedSpace/SharpWaste/Gap/UnionHistory.lean#L57). The error from doing so is controlled by the total width withdrawn.

**How does the phase change?** The largest tilt $\gamma$ contributes [exactly $1-\cos\gamma$ turns per unit of travel](../SquarePacking/WastedSpace/SharpWaste/Gap/SlopePhase.lean#L32). This lets us [use time spent in the growing intervals](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshTurns.lean#L60) to predict the phase on paths that pass the span and board tests. The [smaller tilts](../SquarePacking/WastedSpace/SharpWaste/Gap/PhaseBand.lean#L51) can shift the phases of two nearby points together. To compare them, we only need [how much that shift varies across the window](../SquarePacking/WastedSpace/SharpWaste/Gap/TurnBudget.lean#L28). Lean bounds [one change of the clipped mean distance](../SquarePacking/WastedSpace/SharpWaste/Gap/ClippedStep.lean#L34) between two observations. Even across [a long gap in the observations](../SquarePacking/WastedSpace/SharpWaste/Gap/MissingDrift.lean#L45), the bound depends on the total variation inside the strip and the errors at its two ends.

**What happens when we add up these changes?** The terms at intermediate observations cancel. The [resulting inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/GridBalance.lean#L48) counts the clipped distance on windows we stop following. To control the cost of moving the windows, [divide the board into columns](../SquarePacking/WastedSpace/SharpWaste/Gap/GridPaths.lean#L52) and fit a box around each step in each column. Even a long gap uses only one box per column. Trimming a margin at the walls and the cut [keeps each window on its original side](../SquarePacking/WastedSpace/SharpWaste/Gap/GridSpan.lean#L136). Both [the width lost to those margins](../SquarePacking/WastedSpace/SharpWaste/Gap/GridTrim.lean#L72) and [the transport error](../SquarePacking/WastedSpace/SharpWaste/Gap/GridReady.lean#L43) can be made arbitrarily small compared with $L^{4/5}$.

**What if a high interval shrinks abruptly?** Follow a window that [ends entirely outside the high interval](../SquarePacking/WastedSpace/SharpWaste/Gap/Survivors.lean#L140). At any intermediate observation, two points in the window can disagree about membership only if the window meets an endpoint. For a window of width $w$, the [possible starting positions](../SquarePacking/WastedSpace/SharpWaste/Gap/ResetWindow.lean#L53) have total width at most $2w$, even when the interval disappears at the next observation. Errors in travel time matter only for points that entered and later left.

This works whether a window starts outside the high interval or meets it and later leaves. On the sampled grid, the [total mean variation of the predicted phase](../SquarePacking/WastedSpace/SharpWaste/Gap/OrdinaryPrice.lean#L138) on [both groups together](../SquarePacking/WastedSpace/SharpWaste/Gap/OrdinaryWindow.lean#L60) is at most $(2+180S_0)b^3L^{4/5}$ under the stated scale and error bounds. Here $b$ is the normalized block duration and $S_0=2(1-r)/a^2$ is the limiting relative width of the middle-tilt band on the $L^{4/5}$ scale. This estimate covers ordinary blocks, including those with resets.

**What if observations are missing?** Count each gap as [one step](../SquarePacking/WastedSpace/SharpWaste/Gap/CoarseChain.lean#L125). On the side facing away from the band, the [variation across all gaps](../SquarePacking/WastedSpace/SharpWaste/Gap/GapWindows.lean#L40) is at most $3b^3L^{4/5}$ under the strip and scale bounds. This allows a path to enter and leave the high region many times during a gap.

To see which windows contribute, [trace each one backwards](../SquarePacking/WastedSpace/SharpWaste/Gap/ArrivalCover.lean#L50) from the next observation. Some start inside a high interval and finish outside it. On growth blocks, the width that leaves the high interval controls their contribution. At resets and gaps, we can [trim both ends](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnBudget.lean#L38) of the initial interval. The [combined bound](../SquarePacking/WastedSpace/SharpWaste/Gap/SweptBalance.lean#L51) leaves only the initial phase differences in those interiors, plus an error of order $b^3L^{4/5}$ with a constant independent of the mesh.

**How do we control those initial readings?** Work backwards from the start of a reset or a gap. If a whole block immediately precedes it, follow a point deep inside the high interval back through that block. For the path to have been outside at an earlier observation, the interval must have gained at least the distance to the nearer end in the final coordinates. The [backward test](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceGains.lean#L117) includes the distortion along the paths. One unusually large gain requires [extra trimming](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceAllowance.lean#L60) only at that observation.

**What if a reset comes immediately after a gap?** Move the start of the test back to the last observation before the gap. Keep the end of the test fixed. A point can then be high on both sides of the gap and still leave the high interval by the end of the block. The [longer tests use disjoint groups of steps](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossWidth.lean#L34), so their total width stays controlled. For the [comparison across the gap](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossReturns.lean#L36), we pay separately for [new high width](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossGains.lean#L55), [starts near the boundaries](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossLoss.lean#L39) and [phase variation](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossDrift.lean#L54). The proof uses observations before the gap to establish high occupancy.

Under the sampling bounds, the [clipped readings](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceReturns.lean#L43) cost at most $8b^3L^{4/5}$ for each of three families. We test resets with an observed predecessor, gaps alone, and gaps together with the following block. The first observation costs at most $b^2$ times the width of its high interval. [Combining the three estimates](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledSwept.lean#L39) bounds the whole swept integral by $C b^3L^{4/5}$, where $C$ depends only on $a$ and $S_0$.

**What happens at an advancing end?** Look at the final high interval of a whole block. Keep windows that lie well inside it and whose starting points were outside the high interval at the beginning of the block. The [width of this newly high part](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceGains.lean#L71) is bounded by the arrivals during the block, including the distortion of the paths.

Only the [last few observations](../SquarePacking/WastedSpace/SharpWaste/Gap/EndWindows.lean#L37) are needed to fit phases there. This reduces the required margin from order $b$ to order $b^2$ in normalized coordinates. With a margin $50b^2L^{2/5}/a$ on each side, the [sum of the integrals of the full mean pair distances](../SquarePacking/WastedSpace/SharpWaste/Gap/EndTraces.lean#L72) is at most $(7+1024S_0)b^3L^{4/5}$. This estimate uses the final coordinates of each block and excludes the last observation on the grid, where the rectangles can lack room on one side.

**How do the final readings constrain the initial phases?** For each point in a selected window, predict the number $Q$ of turns contributed by the high tilt. Multiply the initial phase by $e^{2\pi i Q}$ and compare two points in the original window. The [change of coordinates](../SquarePacking/WastedSpace/SharpWaste/Gap/EndPullback.lean#L38) accounts for both the change in width and the motion of the two points. The [low-angle contribution](../SquarePacking/WastedSpace/SharpWaste/Gap/OrdinaryPrice.lean#L95) costs only its variation across the window.

Let $E$ be the sum over the selected blocks of the integrated absolute error in $Q$, measured in turns. Within each block, integrate over the union of the original windows, counting each point once. The [swept estimate covers all the selected starts](../SquarePacking/WastedSpace/SharpWaste/Gap/EndPrediction.lean#L37). Under the sampling bounds, the [sum of the integrated mean pair distances for these predictions](../SquarePacking/WastedSpace/SharpWaste/Gap/EndPrediction.lean#L65) is at most

```math
(9+1024S_0+2\pi)b^3 L^{4/5}+4\pi E.
```

**When does a point start accumulating high turns?** From the first observation that contains it, [add the signed turns of every subsequent tick](../SquarePacking/WastedSpace/SharpWaste/Gap/VisitTurns.lean#L23). This uses the physical travel times. If the high interval retreats, the prediction can overcount. Every point affected by such a retreat belongs to a deletion, so the [history and deletion estimates](../SquarePacking/WastedSpace/SharpWaste/Gap/EntryPrice.lean#L38) give $E\le (1+180S_0)b^3 L^{4/5}$ on growth blocks.

**How much width can pass the test?** Suppose the initial high interval is at least one window wide and the [block error](../SquarePacking/WastedSpace/SharpWaste/Gap/FrontSpeed.lean#L40) is at most $b^2/128$. A point survives throughout the block. For points in opposite quarters of a window that starts outside and finishes inside the high interval, [the whole segment between them must arrive](../SquarePacking/WastedSpace/SharpWaste/Gap/FrontDelay.lean#L22) between their first visits, allowing one extra tick. This works at either edge. The [speed bound](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshDelay.lean#L66) then separates their first visits. The predicted high turns differ by [at least $b^2/2048$ and at most half a turn](../SquarePacking/WastedSpace/SharpWaste/Gap/EntryDelay.lean#L77).

Consequently the initial and predicted phases cannot both be nearly constant. For each eligible start their [two mean pair distances](../SquarePacking/WastedSpace/SharpWaste/Gap/DirectWidth.lean#L33), with the initial one clipped at $b^2$, sum to at least $b^2/12288$. Both integrals together cost only $O_r(b^3 L^{4/5})$. Thus the [total width of tested starts](../SquarePacking/WastedSpace/SharpWaste/Gap/TestedWidth.lean#L56), summed over the blocks, is at most $C(a,S_0)b L^{4/5}$ under the common sampling bounds.

**How much width survives the exclusions?** Write $S_0=2(1-r)/a^2$. The [retained growth blocks](../SquarePacking/WastedSpace/SharpWaste/Gap/RegularBlocks.lean#L53) account for at least half the reference time. Each contributes [newly occupied width](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshDelay.lean#L36) of at least $b L^{2/5}/(16a)$ before trimming. Together they give at least $S_0 L^{4/5}/32$. Removing starts near the walls and the cut, windows that cross an edge, and starts with an exceptional final label [leaves at least](../SquarePacking/WastedSpace/SharpWaste/Gap/TestTotal.lean#L103) $S_0 L^{4/5}/64$.

Choose $b$ so small that $C(a,S_0)b<S_0/64$. The [two width estimates](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshConflict.lean#L40) now contradict each other on the same windows. A sequence approaching the sharp coefficient [would supply such a grid](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L29), proving the [strict gap](#three-orientation-gap).

<a id="local-waste"></a>

**How much space can be wasted in such a region?** The [local waste inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/LocalWaste.lean#L68) bounds the uncovered area using the deviations of the four profiles from constants, the error in their variation estimates and the low-tilt variation on the [cells meeting the enlarged region](../SquarePacking/WastedSpace/SharpWaste/Gap/LowProjection.lean#L102). When these errors are small on their respective scales, [the waste there is small](../SquarePacking/WastedSpace/SharpWaste/Gap/SmallWaste.lean#L53) compared with $L^{3/5}$.

The reason is that a packing close to the sharp bound already needs almost all its wasted area to account for changes in tilt. Set aside the uncovered part of the region. A [payment that could use this area](../SquarePacking/WastedSpace/SharpWaste/Gap/WindowCharge.lean#L31) comes from a nearby section of a working strip. If the profiles vary little there and the low-tilt contribution is small, [the remaining charges](../SquarePacking/WastedSpace/SharpWaste/Gap/ReservedCharge.lean#L28) still require nearly the entire waste budget. For a [region covered by finitely many boxes](../SquarePacking/WastedSpace/SharpWaste/Gap/Observation.lean#L59), use one reference value per profile. Overlapping boxes count each uncovered point only once.

<a id="low-tilt-bands"></a>

**How much can the two lower tilts vary across a band?** Under the [same near-equality assumption](#three-tilt-limits), assign each low-tilt tile the tangent of its signed angle, put zero on the highest-tilt tiles and in the holes, and smooth this function with the fixed kernel. Call the result $f_0$. On every horizontal band of height $O(L^{4/5})$, the total horizontal change is small compared with the waste. For fixed $H>0$,

```math
\sup_{c\in\mathbb R}
\int_{|y-c|\le H L^{4/5}} |\partial_x f_0|\,dx\,dy
=o(L^{3/5}).
```

The [uniform band theorem](../SquarePacking/WastedSpace/SharpWaste/Gap/WholeBand.lean#L22) also applies with the axes exchanged. Each trimmed gap between neighboring tiles has [a unique normal direction](../SquarePacking/WastedSpace/SharpWaste/Gap/TestGaps.lean#L30). This lets us test horizontal change while keeping the vertical charges, even when the band spans the entire board.

<a id="full-slope-strips"></a>

**What changes when we keep the highest tilt?** Let $f$ be the smoothed slope with all three tilts included. Take the [selected row and column](#high-intervals). From the column, look toward the wall on the side away from the row’s principal interval. On this span the horizontal change of $f$ is small on thin unions of strips bounded by horizontal flow paths.

Fix a buffer factor $H\ge 0$ and an error $\varepsilon>0$. The [strip theorem](../SquarePacking/WastedSpace/SharpWaste/Gap/StripRuns.lean#L48) gives a tolerance $\theta>0$. For all sufficiently fine meshes and sufficiently large near-sharp boards, one selection works for every such union $Z$ with $n$ strips and total entering width $A$ satisfying

```math
A+2n(H+20)L^{2/5}\le \tfrac12\theta L^{4/5}
\quad\Longrightarrow\quad
\int_Z |\partial_x f|\,dx\,dy\le\varepsilon L^{3/5}.
```

Here $A$ is the sum of the distances between paired paths at entry. Each strip may widen by $H L^{2/5}$ on either side and extend that far past the column. The proof [projects the strips back to their entering labels](../SquarePacking/WastedSpace/SharpWaste/Gap/StripProjection.lean#L29). The paths that miss them already account for nearly all the long variation. For the restarted profiles, [cutting inside the column buffer](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnStrip.lean#L34) puts nearly all the variation on the other side of the column.

<a id="clean-rectangles"></a>

**What do the corners of a rectangle tell us?** Rotate the coordinates so that the tiles with the largest inclination are upright. Call a rectangle clean if its edges meet no other tile interiors. Suppose all four corners lie inside tiles. For each corner record the lower left corner $(u,v)$ of its tile, with each coordinate taken modulo one. Write $\chi(t)=\exp(2\pi i t)$. Compare $\chi(u)$ at the two left corners and $\chi(v)$ at the two bottom corners, calling the absolute differences $D_x$ and $D_y$.

The [clean rectangle inequality](../SquarePacking/WastedSpace/SharpWaste/Gap/CleanRectangle.lean#L24) says that at least one difference must be small when the holes and angular errors are small,

```math
D_xD_y\le 4\pi H_1+(2\pi)^2(H_0+64\alpha^2N).
```

Here $H_0$ is the uncovered area, $H_1$ the total uncovered length along the four edges, and $N$ the number of other tiles inside, at angles of absolute value at most $\alpha$ in the rotated frame. The proof integrates $\chi(X+Y)$. Each complete unit chord contributes zero. For upright tiles [only the four corner contributions remain](../SquarePacking/WastedSpace/SharpWaste/Gap/CornerPieces.lean#L42), and [the edge discrepancies](../SquarePacking/WastedSpace/SharpWaste/Gap/EdgeHoles.lean#L26) are integrals over the holes.

**When do many columns share one phase?** Suppose all high tiles have the same signed angle $\gamma$, with $0<|\gamma|\le 1/20$, and the other tiles have inclination at most $|\gamma|/2$. Choose [two rows](../SquarePacking/WastedSpace/SharpWaste/Gap/FrameRows.lean#L60) in the rotated frame a distance $1/(2|\sin\gamma|)$ apart. This makes the horizontal phase change from the rotation exactly half a turn. Where the original horizontal phase varies little, $D_x$ is therefore close to two. The corner inequality forces $D_y$ to be small for every pair of usable columns on those same rows.

The [summed estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/PatchFamily.lean#L46) gives one unit complex number per rectangle. It bounds the total error in the vertical phase using the uncovered area on enlarged rectangles, the area outside the high tiles and the area where [local horizontal flatness](../SquarePacking/WastedSpace/SharpWaste/PackingRows.lean#L22) fails. Individual rectangles can have large errors.

**Does the agreement persist at a curved end?** [Choose an interior section](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnSections.lean#L19) and follow the vertical flow. After correcting for the rotation, the phase has [zero drift in a high tile](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnRate.lean#L49). In a low tile the drift in turns per unit time is at most $9\gamma^2$. For boxes with sufficient margins and overlap at most $K$, the [total error on transverse flow curves](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnBoxes.lean#L21) is at most the starting error plus

```math
C K\,\mathcal E+36\pi\gamma^2\sum_i |Q_i\setminus H|.
```

Here $\mathcal E$ is the packing's waste, $H$ is the region covered by high tile interiors, $Q_i$ are fixed boxes containing the paths to the ends, and $C$ is absolute.

**What does this say about a pair of points?** Choose two points independently in a window of width $w$ on the end curve, using horizontal coordinates. Compare each phase with the same fitted phase on its rectangle. The horizontal part of the rotation cancels. The remaining change is at most $4\pi|\gamma|^3w$ in the [mean pair distance](../SquarePacking/WastedSpace/SharpWaste/Gap/LeafTrace.lean#L81), in addition to the two fitting errors. After integrating over window starts, [each rectangle can use its own phase](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceCover.lean#L26). The estimate holds before clipping.

**How are the rectangles chosen?** Divide the horizontal axis into cells of width $w/4$. On each observed curve, use one rectangle per cell containing a tested return start. For a reset after a gap, the rectangle is placed at the start of the gap. Many tiny pieces can share that rectangle. For each family, the [total cell width](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceWidth.lean#L77) is at most $(144S_0+1)L^{4/5}$, with $S_0=2(1-r)/a^2$ as above. After enlargement, [at most seven rectangles per family](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceOverlap.lean#L24) cover any point. The [high-area estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceHigh.lean#L37) uses the measured history on the preceding block and charges the thin strip past the curved end separately.

**How do we check flatness and waste together?** Every path through a selected rectangle [meets the sampling column on the board](../SquarePacking/WastedSpace/SharpWaste/Gap/FlatSections.lean#L36). Before choosing the grid, [exclude one set of paths](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceLabels.lean#L44) for both flatness and agreement of the four profiles. [Integrating the excluded width](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceFlat.lean#L38) bounds the area lost on the selected columns. On the rest of the high region, each profile has a [fixed reference value](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceDeviation.lean#L48), up to the small exceptional area in the agreement estimate.

The waste test can [use a longer displacement](../SquarePacking/WastedSpace/SharpWaste/Gap/ClockRetest.lean#L45) than a grid step while keeping the same profiles. The [enlarged patches](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceRegion.lean#L33) still fit in the tubes where we checked the readings. This supplies the [local waste bound](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceWaste.lean#L47) for each family. The [choice of tolerances](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceChoice.lean#L27) allows the grid to be refined after fixing the patch scale and a positive lower bound on the block duration.

<a id="three-orientation-gap"></a>
**How many tiles does a fourth orientation add?** Fix $0<r<1$ and $L=k+r$. Write $P^{(j)}(L)$ for the maximum tile count with at most $j$ orientations, chosen separately for each board. The [strict gap](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L143) proves all three of the following equivalent statements.

1. Three orientations have a strictly larger leading lower bound, $\liminf_{k\to\infty} W^{(3)}(L)/L^{3/5}>F(r)$.
2. Allowing a fourth orientation adds $P^{(4)}(L)-P^{(3)}(L)=\Theta_r(L^{3/5})$ tiles.
3. There is a $c>0$ such that for all sufficiently large $k$, every packing with waste at most $(F(r)+c)L^{3/5}$ has at least $cL^{3/5}$ tiles outside **any** three orientations, even if chosen after seeing the packing.

The first equivalence follows by subtracting the two wastes and using the [four-orientation limit](#a-four-orientation-upper-bound). For the third statement, delete the tiles outside the chosen orientations. Each deletion adds one unit of waste. Conversely, a three-orientation packing has no tiles outside its own three orientations.

In particular, each of the four orientations in a packing attaining the sharp coefficient with at most four orientations must occur $\Omega_r(L^{3/5})$ times. This counts signed orientations modulo a quarter turn. The [tilt counts below](#four-simultaneous-tilt-counts) concern absolute inclinations.

<a id="constructing-the-populations"></a>
**Matching examples.** Choose any $Z$ between $L^{6/5}$ and $L^{7/5}$. For every sufficiently large real $L$, there is a three-orientation packing with $E=O(L^{3/5})$, $N_2\asymp L^{9/5}$ and $Z/12\le N_3\le80Z$. Replacing a rectangle of upright tiles by stacks at the larger tilt changes the count without introducing a new angle.

The [prescribed-count construction](../SquarePacking/WastedSpace/TiltScales/Matching.lean#L173) works whenever $1840L^{3/5}\le L^2-N\le5000L^{3/5}$ for sufficiently large $L$. In particular, it works with [exactly $k^2+1$ tiles](../SquarePacking/WastedSpace/TiltScales/Matching.lean#L210) at $L=k+2000k^{-2/5}$. These examples leave the counts in exact maximizers open.

#### Four simultaneous tilt counts

For [strict compression](#strict-compression), suppose $n$ tiles fit at a side strictly below $k$ and $m=k^2-n\le C_0 k^{3/8}$. Every such packing has all four populations below, regardless of its orientation budget. The constants depend only on $C_0$.

| Absolute inclination | Required tiles | Where they occur in the four-orientation example |
| --- | --- | --- |
| At most $C_1 k^{-11/16}$ | $\Omega(k^2)$ | Upright grid |
| $\asymp k^{-5/8}$ | $\Omega(k^{13/8})$ | Long stacks |
| $\asymp k^{-1/4}$ | $\Omega(k^{9/8})$ | End columns |
| $\asymp k^{-1/8}$ | $\Omega(k^{3/4})$ | Wall blocks |

The intervals are disjoint. Even the best list of one, two or three inclinations therefore misses $\Omega(k^{13/8})$, $\Omega(k^{9/8})$ or $\Omega(k^{3/4})$ tiles, respectively. The construction attains all three orders at once.

[Lean proof of all four counts](../SquarePacking/WastedSpace/CompressionAngles/Populations.lean#L19) · [Matching construction](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33)

### The upper tail

If $L\ge1$ and $E\le C L^{3/5}$, the [upper bound](../SquarePacking/WastedSpace/SharpWaste/AllTilts.lean#L22) holds for **every positive threshold** and every fractional part of $L$.

```math
T(x)\lesssim_C \min\lbrace L^2,L^{6/5}x^{-3/2}\rbrace,
\qquad x>0.
```

The two terms agree at $x=L^{-8/15}$. Above this scale the second term improves on counting every tile. The proof combines [phase oscillation and tilt moments](wasted-space.md#how-much-area-can-a-tilt-band-occupy) with the area bound.

For each chosen $x$ in the range $L^{-2/5}\le x\le\pi/4$, a packing with at most five orientations attains the bound up to a constant factor even counting only tiles of inclination exactly $x$. Choosing $x$ to equal the original staircase tilt $\gamma\asymp L^{-1/5}$ gives $\Theta(L^{3/2})$ such tiles with at most four orientations.

### When a fourth inclination is necessary

At $x=L^{-1/5}$ the upper bound allows $T(x)$ of order $L^{3/2}$. With just three orientations away from integers, the [third orientation](#counts-with-two-or-three-orientations) contributes at most order $L^{7/5}$ tiles, and the other two inclinations are too small to contribute.

The reason involves another scale. If $T(x)$ reaches the upper order for sufficiently small $x\ge L^{-2/5}$, at least order $L^{3/5}x^{-3/2}$ tiles must have inclination comparable to $\sqrt{x}$. At $x=L^{-1/5}$ this forces $\Omega(L^{9/10})$ tiles at scale $L^{-1/10}$, for every fractional part of $L$.

Away from integers, the new group, the two [required populations](#how-many-tiles-must-turn) and a nearly upright tile give **four distinct inclinations**. The same conclusion holds above a grid at $L=k+r$ with $0<r\le1/2$ and $N>k^2$ under the same waste bound.

### Sharp counts at several thresholds

How many orientations suffice to attain the upper tail at several thresholds **in the same packing**? Fix a finite set $\mathcal B\subset(0,2/5]$. Require $E=O(L^{3/5})$ and

```math
T(L^{-\beta})\asymp L^{6/5+3\beta/2}
\qquad(\beta\in\mathcal B).
```

For all sufficiently large sides a fixed positive distance from the integers, the **minimum number of signed orientations** is

```math
1+\left|\lbrace2/5,1/5\rbrace\cup\mathcal B\cup\lbrace\beta/2:\beta\in\mathcal B\rbrace\right|.
```

The same minimum holds with exactly $k^2+1$ tiles at $L=k+Dk^{-2/5}$ for every fixed $D\ge2000$ and sufficiently large $k$. The choice $D=2000$ works for every fixed finite target set. The starting size and the constants in the counts may depend on the set. Angles can vary with the side.

Each target $\beta$ forces inclinations at scales $L^{-\beta}$ and $L^{-\beta/2}$. The two mandatory scales are always present, and one nearly upright tile accounts for the extra orientation. When two exponents coincide, the construction reuses the same signed angle.

| Target exponents | Exponents beyond the mandatory pair | Minimum orientations |
| --- | --- | ---: |
| $2/5$ | None | 3 |
| $1/5$ | $1/10$ | 4 |
| $1/3$ | $1/3,1/6$ | 5 |
| $1/3,1/6$ | $1/3,1/6,1/12$ | 6 |
| $1/3,1/4$ | $1/3,1/6,1/4,1/8$ | 7 |

With $m\ge3$ orientations, the **maximum number of distinct fixed exponents is $m-2$**. The unique maximizing set consists of the first $m-2$ terms of $2/5,1/5,1/10,\ldots$. Each successive halving reuses one scale and costs just one new orientation. [Theorem 12](../papers/tilt-scales-and-one-extra-square.pdf#page=22) · [Corollary 13](../papers/tilt-scales-and-one-extra-square.pdf#page=23) · [Lean formula](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean#L46)

[Tilt scales and one extra square](../papers/tilt-scales-and-one-extra-square.pdf) · [LaTeX](../papers/tilt-scales-and-one-extra-square.tex) · [Signed weight checks](../verification/external/orientations/README.md#signed-tile-margin)

### Prescribing the limiting counts

One family of packings can be sharp at **every rational exponent** in $(0,2/5]$ and have normalized counts tending to zero at every irrational exponent. More generally, the positive limits can occur on any at most countable set. The orientation cap can tend to infinity arbitrarily slowly.

For a family with $E\le C L^{3/5}$, write

```math
c_\beta=\liminf_{L\to\infty}\frac{T(L^{-\beta})}{L^{6/5+3\beta/2}},
\qquad 0<\beta\le 2/5.
```

The [square-root criterion](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L56) characterizes the possible profiles. A nonnegative profile occurs for some finite $C$ **if and only if**

```math
\boxed{K=\sum_{0<\beta\le 2/5}\sqrt{c_\beta}<\infty}.
```

The sum is the supremum over finite subsets. The construction gives ordinary limits at every exponent along all large real sides. If $K\le1/100$, the same limits are possible with exactly $k^2+1$ tiles at $L=k+Dk^{-2/5}$ for any fixed $D\ge2000$.

**Why square roots?** For any finite set of distinct exponents, the thresholds $y=L^{-\beta}$ eventually differ by factors of at least two. The [bound for separated thresholds](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L37) gives

```math
\sum_y y^{3/4}\sqrt{T(y)}\lesssim_C L^{3/5}.
```

Dividing by $L^{3/5}$ gives a sum of square roots of normalized counts. Taking lower limits bounds every finite sum by the same constant. Conversely, the [construction](../SquarePacking/WastedSpace/TailProfiles/Realize.lean#L39) allocates a rectangle to each of a growing finite list of exponents. The sum of square roots controls the total waste.

**An example.** Enumerate the rationals in $(0,2/5]$ as $b_1,b_2,\ldots$ without repetition. Choose $c_{b_j}=4^{-j}/10000$ for $j\ge1$ and zero elsewhere. The square roots sum to $1/100$, so the [rational example](../SquarePacking/WastedSpace/TailProfiles/Examples.lean#L18) works even with one extra tile.

**A common coefficient.** For $q$ prescribed exponents, assigning $(100q)^{-2}$ to each and zero elsewhere works with at most $3+2q$ orientations. For a sufficiently large fixed waste allowance, the best common lower coefficient has order **$q^{-2}$**. For the upper bound, a common coefficient $a$ contributes $q\sqrt a$ to the sum. The [bound on lower limits](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L42) keeps this sum bounded in terms of $C$ alone.

[Which tilt thresholds can be sharp together?](../papers/which-tilt-thresholds-can-be-sharp-together.pdf) · [LaTeX](../papers/which-tilt-thresholds-can-be-sharp-together.tex) · [Estimate for one band](../papers/which-tilt-thresholds-can-be-sharp-together.pdf#page=2) · [Summation and construction](../papers/which-tilt-thresholds-can-be-sharp-together.pdf#page=5)

## Open questions

- For fixed $0<r<1$, does $W^{(3)}(k+r)/(k+r)^{3/5}$ converge? Is the [shared-tilt upper coefficient](#how-close-can-three-orientations-get) sharp?
- Does a fixed number of orientations suffice to attain the exact maximum tile count at every side length if the angles can be chosen anew for each side? This is one of [Evan Daniel’s questions on orientations](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean).
- In the [intervals where four orientations beat three](#when-four-orientations-beat-three), does $s^{(4)}(n)=s(n)$ always hold?
- At half-integer sides, how many tiles have inclination of order $L^{-1/5}$ in an exact maximizer? The [matching examples](#counts-with-two-or-three-orientations) allow a range of counts at the optimal order of waste.

## Verification

| Results | Proofs and checks |
| --- | --- |
| [Three-orientation coefficient](#how-close-can-three-orientations-get) | **Lean** · [Pairs](../SquarePacking/WastedSpace/ThreeAngles/Pair.lean#L61) · [Reset](../SquarePacking/WastedSpace/ThreeAngles/Cycle.lean#L20) · [Wall](../SquarePacking/WastedSpace/ThreeAngles/Wall.lean#L43) · [Explicit bound](../SquarePacking/WastedSpace/ThreeAngles/Upper.lean#L22) · [Half-integer coefficient](../SquarePacking/WastedSpace/ThreeAngles/Coefficient.lean#L51) · [3.46% comparison](../SquarePacking/WastedSpace/ThreeAngles.lean#L38) |
| [Four-orientation bounds](#a-four-orientation-upper-bound) | **Lean** · [Wall](../SquarePacking/WastedSpace/FourAngles/Wall.lean#L40) · [Square](../SquarePacking/WastedSpace/FourAngles/BandHeight.lean#L56) · [Fixed fractional part](../SquarePacking/WastedSpace/FourAngles/Uniform.lean#L52) · [Uniform error](../SquarePacking/WastedSpace/FourAngles/Envelope.lean#L67) · [Sharp coefficient](../SquarePacking/WastedSpace.lean#L105) · [Prescribed count](../SquarePacking/WastedSpace/FourAngles/Inverse.lean#L105) |
| [Finite four-orientation packing](#a-finite-packing-with-four-orientations) | **Computation** · [End walls and assembly](../verification/external/orientations/four-angle/README.md) |
| Waste and minimum side | **Lean** · [Two orientations](../SquarePacking/WastedSpace/TwoOrientationLower.lean#L110) · [Three or more](../SquarePacking/WastedSpace/Orientations.lean#L160) · [Exact optimality](../SquarePacking/WastedSpace/NonintegerOptima/Optimal.lean#L49) · [Fixed lists](../SquarePacking/WastedSpace/FixedOrientations/Improvement.lean#L55) |
| Shrinking and enlarging grids | **Lean** · [Three orientations](../SquarePacking/WastedSpace/CompressionAngles/Three.lean#L56) · [Four](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78) · [Extra tiles](../SquarePacking/WastedSpace/OrientationThreshold.lean) · [Finite starting grids](adding-squares.md#verification) also use external checks. |
| Tilt counts and limiting profiles | **Lean** · [Required scales](../SquarePacking/WastedSpace/TiltScales/Simultaneous.lean#L183) · [Sharp thresholds](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean#L57) · [Square-root criterion](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L56) |
| [Explicit cutoff for upright squares and diamonds](#upright-squares-and-diamonds) | **Partial Lean** · The [numerical deduction](../SquarePacking/Finite/Diamonds.lean#L88) assumes geometric estimates from the working manuscript. |

The [finite checks](../verification/external/orientations/README.md) test examples of staircase blocks, signed margins and compression constructions independently. No Lean theorem depends on those examples.

[Run the checks](verification.md#orientations-and-tilt) · [Lean library](lean.md) · [Unrestricted waste estimates](wasted-space.md)

<a id="waste-and-minimum-side"></a>

<details>
<summary>Waste and minimum side · Lean declarations</summary>

| Result | Lean proofs |
| --- | --- |
| Staircase construction | [Two layers](../SquarePacking/WastedSpace/Staircase/) · [Repeating blocks](../SquarePacking/WastedSpace/Staircase/Ends.lean) · [Assembling bands](../SquarePacking/WastedSpace/Staircase/Bands.lean) |
| Waste upper bounds | [$W^{(2)}(L)\le5L^{2/3}$](../SquarePacking/WastedSpace/TwoOrientations.lean#L42) for $L\ge0$ and [$W^{(3)}(L)\le1800L^{3/5}$](../SquarePacking/WastedSpace/Orientations.lean#L135) for $L\ge2000^5$ |
| [Uniform additive gaps and one fixed tilt](adding-squares.md#verification) | [Prescribed counts](../SquarePacking/Finite/UniformGap.lean#L156) · [Common angle](../SquarePacking/Finite/Goebel/FixedTilt.lean#L37) · [Starting grids](../SquarePacking/Finite/GridCutoffs.lean#L90) |
| Upper bounds for prescribed counts | [Two orientations](../SquarePacking/Finite/Goebel/Upper.lean#L64) · [Above a grid](../SquarePacking/Finite/Goebel/Upper.lean#L70) · [Half-unit bound from 10,000](../SquarePacking/Finite/Goebel/Upper.lean#L90) · [From 1,948](../SquarePacking/Finite/Goebel/HalfUnit.lean#L31) with [certificates](../verification/external/goebel/half-unit/README.md) · [Three orientations](../SquarePacking/Finite/Goebel/Upper.lean#L162) |
| Waste away from integers | [One orientation](../SquarePacking/WastedSpace/Chords.lean#L105) · [Two orientations](../SquarePacking/WastedSpace/TwoOrientationLower.lean#L110) · [Three or more](../SquarePacking/WastedSpace/Orientations.lean#L160) |
| Lower bounds | [Signed chords](../SquarePacking/WastedSpace/Chords/Obstruction.lean#L119) · [Two freely chosen orientations](../SquarePacking/WastedSpace/TwoOrientationLower.lean#L86) · [Gap above zero](../SquarePacking/WastedSpace/FixedOrientations.lean#L74) |
| Fixed finite list | [Fixed fractional part](../SquarePacking/WastedSpace/FixedOrientations.lean#L146) · [Uniform bound above the grid count](../SquarePacking/WastedSpace/FixedOrientations/Improvement.lean#L26) · [Smaller packing with one free tilt](../SquarePacking/WastedSpace/FixedOrientations/Improvement.lean#L55) |
| Two orientations near integers | [Bounds above $k$](../SquarePacking/WastedSpace/TwoOrientationAbove.lean#L79) · [Bounds below $k$](../SquarePacking/WastedSpace/TwoOrientationBelow.lean#L63) · [Construction above](../SquarePacking/WastedSpace/TwoOrientations.lean#L24) · [Construction below](../SquarePacking/WastedSpace/TwoOrientations.lean#L62) |
| Deletions with two orientations | [Explicit compression](../SquarePacking/Finite/Goebel/Compression.lean#L44) · [Prescribed shortfall](../SquarePacking/Finite/Goebel/NearIntegers.lean#L90) · [Prescribed count](../SquarePacking/WastedSpace/TwoOrientations.lean#L103) · [Strict compression](../SquarePacking/WastedSpace/TwoOrientationBelow.lean#L101) · [Prescribed counts for $0\le m\le k$](../SquarePacking/WastedSpace/TwoOrientationBelow.lean#L139) |
| Noninteger optima | [Attainment](../SquarePacking/WastedSpace/NonintegerOptima/Sides.lean#L58) · [Exact criterion](../SquarePacking/WastedSpace/NonintegerOptima/Optimal.lean#L49) · [Three inclinations](../SquarePacking/WastedSpace/NonintegerOptima/Exceptions.lean#L110) · [Tiles outside any pair](../SquarePacking/WastedSpace/NonintegerOptima/Exceptions.lean#L70) |
| Improving a two-orientation packing | [Construction](../SquarePacking/WastedSpace/NonintegerOptima/Upper.lean#L106) · [Relative bound](../SquarePacking/WastedSpace/NonintegerOptima/Upper.lean#L129) · [Gain in count and side](../SquarePacking/WastedSpace/NonintegerOptima/Comparison.lean#L104) · [Side savings](../SquarePacking/WastedSpace/NonintegerOptima/Savings.lean#L63) · [Both signs allowed](../SquarePacking/WastedSpace/NonintegerOptima/Height.lean#L182) |

</details>

<a id="shrinking-and-enlarging-grids"></a>

<details>
<summary>Shrinking and enlarging grids · Lean declarations</summary>

| Result | Lean proofs |
| --- | --- |
| Three orientations | [Both bounds](../SquarePacking/WastedSpace/CompressionAngles/Three.lean#L56) · [Three inclinations](../SquarePacking/WastedSpace/CompressionAngles/Lower.lean#L96) · [Explicit bound for all grids](../SquarePacking/WastedSpace/CompressionAngles/Explicit.lean#L83) · [Tangent bounds](../SquarePacking/WastedSpace/CompressionAngles/Explicit.lean#L28) |
| Four orientations | [Both bounds](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L78) · [$D^{(4)}(k)\le18000 k^{3/8}$](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33) for $k\ge10^{32}$ · [Unrestricted lower bound](../SquarePacking/Deficiency.lean#L23) |
| Counts under compression | [Four populations](../SquarePacking/WastedSpace/CompressionAngles/Populations.lean#L19) · [Tiles outside short lists](../SquarePacking/WastedSpace/CompressionAngles/Populations.lean#L82) · [Nested lists](../SquarePacking/WastedSpace/CompressionAngles/Lists.lean#L48) · [Matching construction](../SquarePacking/WastedSpace/CompressionAngles/Four.lean#L33) |
| When three orientations force side $k$ | [Exact interval](../SquarePacking/WastedSpace/CompressionAngles/Interval.lean#L53) · [Exceptions](../SquarePacking/WastedSpace/CompressionAngles/Populations.lean#L146) · [Four inclinations in every optimum](../SquarePacking/WastedSpace/CompressionAngles/Interval.lean#L108) |
| Adding tiles | One orientation ([lower](../SquarePacking/WastedSpace/OrientationThreshold/Separation.lean#L128), [upper](../SquarePacking/WastedSpace/OrientationThreshold/Separation.lean#L145)) · Two ([lower](../SquarePacking/WastedSpace/OrientationThreshold.lean#L21), [upper](../SquarePacking/WastedSpace/OrientationThreshold.lean#L121)) · Three or more ([lower](../SquarePacking/WastedSpace/GridThreshold.lean#L46), [upper](../SquarePacking/WastedSpace/OrientationThreshold.lean#L159)) |
| [Explicit constructions](adding-squares.md#explicit-constructions) | [Upright borders](../SquarePacking/Finite/Goebel/Upper.lean#L176) · [Tilted rows](../SquarePacking/Finite/TiltedRows/Repeat.lean#L70) · [Initial grids and external checks](adding-squares.md#verification) |
| Beating the grid | [Grid interval for one orientation](../SquarePacking/WastedSpace/OrientationThreshold.lean#L60) · [Grid interval for two](../SquarePacking/WastedSpace/OrientationThreshold.lean#L69) · [Two small orientations](../SquarePacking/WastedSpace/OrientationThreshold/Separation.lean#L80) · [Largest inclination](../SquarePacking/WastedSpace/OrientationThreshold/Cap.lean#L23) |
| Signed weight | [Explicit margin](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L60) for $0<\varepsilon\le1/200$ and $\alpha\le1/100$ under the stated centre conditions. The [summed bounds](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L116) use the weak sign for the remaining placements with $\varepsilon,\alpha\le10^{-12}$. [Tile and packing estimates](adding-squares.md#the-explicit-tile-margin) |

</details>

<a id="tilt-counts-and-limiting-profiles"></a>

<details>
<summary>Tilt counts and limiting profiles · Lean declarations</summary>

| Result | Lean proofs |
| --- | --- |
| Nonupright tiles | [Largest inclination](../SquarePacking/WastedSpace/TiltScales.lean#L31) · [Total count](../SquarePacking/WastedSpace/TiltCounts.lean#L101), giving $p^3\lesssim E^2(p+T_+)$ for $T_+$ nonupright tiles and $`p=L\,\mathrm{dist}(L,\mathbb Z)`$ |
| Required populations | [Two disjoint intervals](../SquarePacking/WastedSpace/TiltScales/Simultaneous.lean#L183) · [Paper, §6](../papers/tilt-scales-and-one-extra-square.pdf#page=6) · [Two orientations](../SquarePacking/WastedSpace/TiltScales.lean#L189) · [Three orientations](../SquarePacking/WastedSpace/TiltScales/ThreeOrientations.lean#L76) |
| Three inclinations at the sharp coefficient | [Separate tests](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Boards.lean#L103) · [Six variation terms](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Charges.lean#L66) · [All three limits](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/HighTilt.lean#L26) · [Maximum alone](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/HighTilt.lean#L107) |
| [Principal intervals on typical rows and columns](#principal-intervals) | [Variation and visits](../SquarePacking/WastedSpace/SharpWaste/Typical/Lines.lean#L30) · [Actual tile inclinations](../SquarePacking/WastedSpace/SharpWaste/Typical/Tiles.lean#L78) · [Interval theorem](../SquarePacking/WastedSpace/SharpWaste/Typical/Intervals.lean#L103) · [The same windows for both directions](../SquarePacking/WastedSpace/SharpWaste/Gap/Shared.lean#L26) · [Two clear sample lines](../SquarePacking/WastedSpace/SharpWaste/Gap/CutChoice.lean#L37) |
| [Two high intervals on a path](#high-intervals) | [Signed width changes](../SquarePacking/WastedSpace/SharpWaste/Gap/Clocks.lean#L55) · [Short spans](../SquarePacking/WastedSpace/SharpWaste/Gap/ShortSpans.lean#L70) · [Both directions](../SquarePacking/WastedSpace/SharpWaste/Gap/PrincipalRuns.lean#L25) · [Prescribed step](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshRuns.lean#L34) · [Integral error](../SquarePacking/WastedSpace/SharpWaste/Gap/RunError.lean#L46) · [Blocks and gaps](../SquarePacking/WastedSpace/SharpWaste/Gap/SweptBalance.lean#L51) |
| [Local waste](#local-waste) | [Four profiles](../SquarePacking/WastedSpace/SharpWaste/Gap/RestartRuns.lean#L48) · [Reserving an uncovered set](../SquarePacking/WastedSpace/SharpWaste/Gap/ReservedCharge.lean#L28) · [Joint estimate](../SquarePacking/WastedSpace/SharpWaste/Gap/LocalWaste.lean#L68) · [Relative error](../SquarePacking/WastedSpace/SharpWaste/Gap/SmallWaste.lean#L53) |
| Directional change | [Low slope on all bands](#low-tilt-bands) · [Band theorem](../SquarePacking/WastedSpace/SharpWaste/Gap/WholeBand.lean#L22) · [Full slope on outward strips](#full-slope-strips) · [Strip theorem](../SquarePacking/WastedSpace/SharpWaste/Gap/StripRuns.lean#L48) |
| [Clean rectangles](#clean-rectangles) | [Clipped unit chords](../SquarePacking/WastedSpace/SharpWaste/Gap/CutChord.lean#L42) · [Four corners](../SquarePacking/WastedSpace/SharpWaste/Gap/CleanRectangle.lean#L24) · [Mean phase error](../SquarePacking/WastedSpace/SharpWaste/Gap/FramePhase.lean#L42) |
| [Common phase and curved ends](#clean-rectangles) | [Families of rectangles](../SquarePacking/WastedSpace/SharpWaste/Gap/PatchFamily.lean#L23) · [Interior sections](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnSections.lean#L19) · [Curved ends](../SquarePacking/WastedSpace/SharpWaste/Gap/ReturnBoxes.lean#L21) · [Pair distances](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceCover.lean#L26) |
| [Returns at resets and gaps](#high-intervals) | [Backward test](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceGains.lean#L117) · [Rectangle cover](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceSpacing.lean#L108) · [High area](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceHigh.lean#L37) · [Transport across a gap](../SquarePacking/WastedSpace/SharpWaste/Gap/AcrossReturns.lean#L36) · [Full swept integral](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledSwept.lean#L39) |
| [Waste and phase at advancing ends](#clean-rectangles) | [Common test](../SquarePacking/WastedSpace/SharpWaste/Gap/TraceChoice.lean#L27) · [Full pair means](../SquarePacking/WastedSpace/SharpWaste/Gap/SampledTraces.lean#L42) · [Advancing windows](../SquarePacking/WastedSpace/SharpWaste/Gap/EndTraces.lean#L72) · [Original windows](../SquarePacking/WastedSpace/SharpWaste/Gap/EndPrediction.lean#L65) |
| [Growth and first entry](#high-intervals) | [New width](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshDelay.lean#L36) · [Timing error](../SquarePacking/WastedSpace/SharpWaste/Gap/EntryPrice.lean#L38) · [Total tested width](../SquarePacking/WastedSpace/SharpWaste/Gap/TestedWidth.lean#L56) |
| [Three-orientation gap](#three-orientation-gap) | [Retained width](../SquarePacking/WastedSpace/SharpWaste/Gap/TestTotal.lean#L103) · [Finite contradiction](../SquarePacking/WastedSpace/SharpWaste/Gap/MeshConflict.lean#L40) · [Strict gap](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L143) · [Count gain](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L147) · [Outside any triple](../SquarePacking/WastedSpace/SharpWaste/Gap/Strict.lean#L151) · [Each orientation](../SquarePacking/WastedSpace/SharpWaste/Gap/Counts.lean#L108) |
| Above a grid | [Both counts](../SquarePacking/WastedSpace/TiltScales/Near.lean#L63) · For small $r$ and $kr^3$, [$\Omega(r^{-4})$ displaced tiles](../SquarePacking/WastedSpace/TiltScales/Obstruction.lean#L186) · [$\Omega(r^{-3/2})$ waste outside the slits](../SquarePacking/WastedSpace/TiltScales/OffSlit.lean#L94) · [One extra tile](../papers/tilt-scales-and-one-extra-square.pdf#page=15) |
| Matching examples | [Three-orientation range](../SquarePacking/WastedSpace/TiltScales/Matching.lean#L189) · [Prescribed totals](../SquarePacking/WastedSpace/TiltScales/Matching.lean#L173) · [Five orientations](../SquarePacking/WastedSpace/TiltScales/TailSharpness.lean#L92) · [Four at the larger tilt](../SquarePacking/WastedSpace/TiltScales/TailSharpness.lean#L110) · [Construction and counts](../papers/three-orientations-suffice-for-optimal-order-square-packing.pdf#page=11) |
| Upper tail | On a [square](../SquarePacking/WastedSpace/SharpWaste/FineTail.lean#L39), $T(s^2)s^3\lesssim R^2$ when $R\ge E$, $s>0$ and $Rs\ge1$. The [area bound](../SquarePacking/WastedSpace/SharpWaste/AllTilts.lean#L22) covers the smaller thresholds when $R=\max(1,C)L^{3/5}$. The [rectangle bound](../SquarePacking/WastedSpace/TiltCounts.lean#L168) assumes $R\ge\max(1,E)$ and $Rs^3\ge1$. |
| Fourth inclination | [Scale $\sqrt{x}$](../SquarePacking/WastedSpace/TiltScales/Fourth.lean#L157) · [Count at $L^{-1/10}$](../SquarePacking/WastedSpace/TiltScales/FourOrientations.lean#L28) · [Away from integers](../SquarePacking/WastedSpace/TiltScales/FourOrientations.lean#L128) · [Above a grid](../SquarePacking/WastedSpace/TiltScales/FourOrientations.lean#L142) · [Fourth scale, p. 20](../papers/tilt-scales-and-one-extra-square.pdf#page=20) |
| Sharp counts at several thresholds | [Minimum away from integers](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean#L57) · [One extra tile](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean#L78) · [Unique maximizing set](../SquarePacking/WastedSpace/TiltScales/SimultaneousTails.lean#L95) |
| Prescribed limits | [Construction](../SquarePacking/WastedSpace/TailProfiles/Realize.lean) · [Countable supports](../SquarePacking/WastedSpace/TailProfiles/Supports.lean) · [Rational exponents](../SquarePacking/WastedSpace/TailProfiles/Examples.lean#L18) · [Common coefficient](../SquarePacking/WastedSpace/TailProfiles/Examples.lean#L45) |
| Necessity and equivalence | [Diagonal estimate](../SquarePacking/WastedSpace/TailProfiles/Diagonal.lean#L28) · [Separated tails](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L37) · [Lower limits](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L42) · [Full criterion](../SquarePacking/WastedSpace/TailProfiles/Criterion.lean#L56) |

</details>

[Back to the comparison](#theorems) · [Square packing](square-packing.md) · [Why waste forces tilt](wasted-space.md#counting-tilted-tiles) · [Paper index](../papers/README.md)
