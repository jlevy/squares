# Adding squares to a grid

[All results](../README.md#results) · [Notation](notation.md) · [Main results](#main-results) · [Starting grids](#explicit-constructions) · [One fixed tilt](#one-tilt-for-all-large-grids) · [Open questions](#open-questions) · [Verification](#verification)

**A square of side $k$ holds exactly $k^2$ unit squares. How much must its side grow to fit one more?** We may rearrange every tile and turn it independently. Boundaries may touch, but interiors must be disjoint.

Write $s(n)$ for the least side that holds $n$ tiles. For a positive integer $k$, the area bound alone requires an increase of $\sqrt{k^2+1}-k\sim1/(2k)$. The [actual increase](../SquarePacking/WastedSpace/Transition.lean#L108) is much larger.

```math
\boxed{\delta_k=s(k^2+1)-k\sim A k^{-2/5}},
\qquad A=\frac{10}{3}3^{2/5}=5.1728185797\ldots
```

For example, [37 tiles need more than side 6.5](finite-square-packing.md#fifteen-strict-side-bounds). At $k=42$, [1,765 tiles fit at side 42.488224](#one-extra-tile-below-the-half-unit-threshold) using two orientations. The same pair beats the half-unit mark at every larger grid size.

## Main results

| Question | Answer |
| --- | --- |
| [How long does the grid stay optimal?](#the-first-extra-square) | For each fixed $0<b<A$, the maximum count is exactly $k^2$ throughout $0\le r\le b k^{-2/5}$ at side $k+r$ for all sufficiently large $k$. |
| [How much space do $m$ extra tiles need?](#adding-several-squares) | For $1\le m\le k$, the increase has order $k^{-2/5}+m/k$. For positive $m=o(k)$, the gap above $\sqrt{k^2+m}$ is asymptotic to $A k^{-2/5}$. |
| [What determines the leading correction for every count?](#one-formula-for-every-count) | The distance $\rho$ from $\sqrt n$ to its ceiling gives $s(n)-\sqrt n=A\rho^{2/5}n^{-1/5}+o(n^{-1/5})$. |
| [When does the correction have vanishing relative error?](#relative-error-near-the-next-grid) | For nonsquare counts with $\sqrt n=k+a$, the formula is sharp to relative precision if $(1-a)k^{3/7}\to\infty$. |
| [Where is the largest jump?](#the-largest-jump) | For all sufficiently large $k$, the first step out of $k^2$ is the unique largest one up to $(k+1)^2$. |
| [How close can we get to the area bound?](#the-uniform-additive-gap) | For fixed $0<\eta<2$ and $1\le m\le(2-\eta)k$, the gap above $\sqrt{k^2+m}$ has order $k^{-2/5}$, or $k^{-1/3}$ with at most two orientations. |
| [How many extra tiles fit below side $k+3/5$?](#tilted-rows-below-three-fifths) | At least $\lfloor k/4\rfloor$ from $k=46$, $\lfloor k/2\rfloor$ from $165$ and $k$ from $6095$. |
| [Can we choose the tilt before the grid size?](#one-tilt-for-all-large-grids) | Yes. For fixed $0<\alpha<2$, one tilt suffices alongside the grid from a starting size of order $\Delta^{-3}$. The [sharp leading coefficient for parallel stacks](#the-limit-of-parallel-stacks) is $27(1-\alpha/2)/2$. |

## The first extra square

At side $k+\varepsilon$, a packing of more than $k^2$ tiles leaves uncovered area $E$ satisfying

```math
c_0\varepsilon^{-3/2}\le E
\le (k+\varepsilon)^2-(k^2+1)\le 2k\varepsilon
```

for sufficiently small $\varepsilon>0$. The right side follows by counting tiles. The left side is the geometric obstruction in Hakan Karakuş’s [One more square above a grid](../papers/one-more-square-above-a-grid.pdf). A [periodic weight](../papers/one-more-square-above-a-grid.pdf#page=2) vanishes on a narrow slit in each coordinate period and has total mass $k^2$ on the board. If more than $k^2$ tiles fit, some must capture less than one unit of mass. A [correction to the weight](../SquarePacking/WastedSpace/GridThreshold/Weight.lean#L24) ensures that a nearly upright tile can lose mass only when its center lies away from the grid centers in both coordinates. A [Fourier estimate](../papers/one-more-square-above-a-grid.pdf#page=8) then relates their tilts to the uncovered area.

Comparing the two sides gives $\varepsilon^{5/2}\ge c_0/(2k)$. Thus the maximum count is exactly $k^2$ for $0\le\varepsilon<c k^{-2/5}$. Throughout this interval the minimum waste is $W(k+\varepsilon)=2k\varepsilon+\varepsilon^2$.

**Why the exponent is sharp.** Increasing the side by $Ck^{-2/5}$ adds at least $2Ck^{3/5}$ units of area. The [three-orientation construction](orientations.md#how-the-third-orientation-helps) leaves only $O(k^{3/5})$ area unused. Taking $C$ large enough pays for that waste and the extra tile. [Bui](https://arxiv.org/abs/2508.04603v2) and [McClenagan](https://arxiv.org/abs/2602.01484) obtained the general upper order for square waste.

**The sharp coefficient.** The [four-orientation construction](orientations.md#upper-bounds-for-every-tile-count) gives $k^{2/5}\delta_k\le A+O(k^{-1/20})$. For $n=k^2+1$ its estimate uses $\sqrt n-k\le 1/(2k)$ and the fact that the distance from $\sqrt n$ to the next integer is less than one. [Corollary 5](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=10) · [Finite bound in Lean](../SquarePacking/WastedSpace/FourAngles/FirstExtra.lean#L44)

[The first extra square and the waste transition, §3](../papers/the-first-extra-square-and-the-waste-transition.pdf#page=4) proves the exact count below the crossover.

**Why one extra tile matters.** For fixed $c\ge0$, put $r=c k^{-2/5}$. Write $P(x)$ for the maximum number of tiles that fit at side $x$. Subtracting the waste from the added area and applying the [critical waste limit](wasted-space.md#just-above-an-integer) gives

```math
\frac{P(k+r)-k^2}{k^{3/5}}
=\frac{2kr+r^2-W(k+r)}{k^{3/5}}
\longrightarrow 2\max(c-A,0).
```

For $c<A$ the limit is zero. Even a gain of one tile would disappear on this scale. To rule it out, look at **where the holes lie**. Draw vertical and horizontal strips of width $r$ starting at each integer coordinate. Let $Y$ be the uncovered area outside their union.

- The [stability estimate](../SquarePacking/WastedSpace/Transition/Stability.lean#L33) forces $Y=o(k^{3/5})$ for packings that match or beat the grid below the crossover.
- The [off-slit obstruction](../SquarePacking/WastedSpace/TiltScales/OffSlit.lean#L94) forces $r^{3/2}Y\ge\eta$ for an absolute $\eta>0$ if even one extra tile fits, provided $r>0$ and both $r$ and $kr^3$ are small.

For any fixed $0<b<A$, throughout $0<r\le b k^{-2/5}$ we have $kr^3\le b^3k^{-1/5}$ and $r^{3/2}k^{3/5}\le b^{3/2}$. The second estimate therefore requires $Y\ge\eta k^{3/5}/b^{3/2}$, contradicting the first for large $k$. The [exact grid count](../SquarePacking/WastedSpace/Transition.lean#L80) follows uniformly on this interval. Letting $b$ increase to $A$ gives the [matching lower bound and the limit](../SquarePacking/WastedSpace/Transition.lean#L102).

**Earlier bound.** Evan Daniel combined a [signed tile estimate](../vendor/evand/above-int/AboveInt/SignedTileBound.lean#L1869) with stability and Fourier estimates to prove $\delta_k\gtrsim k^{-1/2}$ and, for $1\le m\le k$,

```math
s(k^2+m)-k\gtrsim\max\lbrace k^{-1/2},m^{3/8}k^{-5/8}\rbrace.
```

Section 5 of [Daniel’s note](https://github.com/evand/square-packing/blob/dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532/notes/above-integer-lower-bounds-2026-12-13.md) identifies $k^{-2/5}$ as the target. His [Lean proof](../vendor/evand/above-int/AboveInt/SqrtAboveInteger.lean#L847) builds with this library. [Original discussion](https://github.com/jlevy/squares/issues/1245)

**Proof of the order bound.** Lean proves the [waste obstruction](../SquarePacking/WastedSpace/GridThreshold.lean#L39), the [one-tile lower bound](../SquarePacking/WastedSpace/GridThreshold.lean#L53), the [interval of grid optimality](../SquarePacking/WastedSpace/GridThreshold.lean#L62) and the [matching upper bound](../SquarePacking/WastedSpace/OrientationThreshold.lean#L179). The [three-orientation construction in Lean](../SquarePacking/WastedSpace/Orientations.lean#L135) supplies the upper bound on waste cited in the paper.

<a id="the-explicit-tile-margin"></a>
<a id="summing-over-a-packing"></a>

<details>
<summary>The explicit margin for one tile and the cutoff for a whole packing</summary>

For the corrected weight $H$ and slit width $\varepsilon$ in the range below, every [upright tile](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L20) has mass one. Write $\rho_1,\rho_2$ for the distances of the center coordinates from the nearest half-integers. If $\min_i\rho_i\le1/10$ and $\max_i\rho_i\ge1/20$, an inclination $\theta$ gives the [explicit margin](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L60)

```math
\int_Q H\ge1+4\varepsilon\theta^2
\qquad (0<\varepsilon\le1/200,\quad 0\le\theta\le1/100).
```

**From one tile to a packing.** Near a grid center the proof uses a [weaker estimate](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L80). The [sum over all tiles](../SquarePacking/WastedSpace/GridThreshold/StrictSign.lean#L116) therefore assumes both slit width and maximum inclination at most $10^{-12}$. The general [one-tile obstruction](../SquarePacking/WastedSpace/GridThreshold.lean#L39) allows arbitrary rotations.

[Tile estimate in Section 7](../papers/tilt-scales-and-one-extra-square.pdf#page=7) · [Independent examples](../verification/external/orientations/README.md#signed-tile-margin)

</details>

## Adding several squares

Let $n=k^2+m$. Write $s^{(j)}(n)$ for the minimum side with at most $j$ orientations, counting angles modulo a quarter turn. In this table we may choose the angles separately for each packing. The constants are uniform for integers $1\le m\le k$.

| Allowed orientations | Required side increase |
| --- | --- |
| One | $s^{(1)}(n)-k=\Theta(1)$ |
| Two | $s^{(2)}(n)-k=\Theta(k^{-1/3}+m/k)$ |
| Three | $s^{(3)}(n)-k=\Theta(k^{-2/5}+m/k)$ |
| Unrestricted | $s(n)-k=\Theta(k^{-2/5}+m/k)$ |

**Why the transition occurs at $k^{3/5}$.** Fitting even one extra square requires an increase of order $k^{-2/5}$. Area alone requires $\sqrt{k^2+m}-k=m/(\sqrt{k^2+m}+k)$, of order $m/k$. The two costs balance when $m$ is of order $k^{3/5}$. Up to this scale, the first tile already costs as much in order of magnitude as all $m$ together.

With two orientations the corresponding transition occurs at $m\asymp k^{2/3}$. The [orientation argument](orientations.md#adding-tiles-to-a-grid) explains why a third orientation changes the exponent.

For any $k\ge1$ and **any** integer $m\ge0$, [two tilted bands](goebel-packings.md#bounds-for-every-tile-count) give the explicit estimate

```math
s(k^2+m)\le s^{(2)}(k^2+m)\le k+\frac{m}{2k}+\frac{3}{(2k)^{1/3}}.
```

**Verification.** Lean proves the [uniform lower bound](../SquarePacking/WastedSpace/GridThreshold.lean#L46) and constructs a [packing with at most three orientations](../SquarePacking/WastedSpace/OrientationThreshold.lean#L159). The [explicit two-band bound](../SquarePacking/Finite/Goebel/Upper.lean#L70) holds even outside the table’s range. The case $m=1$ gives the [sharp exponents](../SquarePacking/Finite/Goebel/Sharp.lean#L52) for uniform bounds above $\sqrt n$.

### The sharp coefficient for sublinear counts

Suppose $m=m(k)$ is eventually positive and $m=o(k)$. The [first extra tile’s coefficient](../SquarePacking/WastedSpace/Transition.lean#L127) governs the gap above the area bound, even when $m/k^{3/5}$ oscillates or tends to infinity.

```math
\boxed{s(k^2+m)=\sqrt{k^2+m}+(A+o(1))k^{-2/5}}.
```

This also holds for $s^{(4)}$. To measure the increase from the integer side $k$, add the area term $m/(\sqrt{k^2+m}+k)$. If $m/k^{3/5}\to b<\infty$, the [limit above the grid](../SquarePacking/WastedSpace/Transition.lean#L138) is

```math
k^{2/5}\bigl(s(k^2+m)-k\bigr)\to A+\frac b2.
```

For example, adding $\lfloor\sqrt k\rfloor$ tiles costs asymptotically the same side increase as adding one. Setting $m=0$ would give the exact grid $s(k^2)=k$, so positivity matters.

**Why the coefficient persists.** At the optimal side $L=s(k^2+m)$ the shift $r=L-k$ tends to zero. Since we have at least one extra tile, [exact grid optimality](wasted-space.md#just-above-an-integer) forces $rk^{2/5}\ge A-o(1)$. The [waste lower bound](../SquarePacking/WastedSpace/Transition/Beyond.lean#L72) gives $L^2-n\ge(2A-o(1))k^{3/5}$ throughout this range. Divide by $L+\sqrt n\sim2k$ to bound $L-\sqrt n$ from below. The [four-orientation construction](../SquarePacking/WastedSpace/FourAngles/FirstExtra.lean#L22) gives the matching upper bound.

### The uniform additive gap

When $m$ is large, the order of the total increase hides the cost of packing beyond the area constraint. Fix $0<\eta<2$. Uniformly for $1\le m\le(2-\eta)k$ as $k$ grows,

```math
s(k^2+m)=\sqrt{k^2+m}+\Theta_\eta(k^{-2/5})
=k+\frac{m}{2k}+\Theta_\eta(k^{-2/5}).
```

The two baselines differ by only $O(1/k)$, since $(k+m/(2k))^2-(k^2+m)=m^2/(4k^2)\le1$. In particular, if $m$ grows faster than $k^{3/5}$ in the stated range, then $s(k^2+m)-k\sim m/(2k)$.

The same formula holds for $s^{(3)}$. For $s^{(2)}$ both remainders are $\Theta_\eta(k^{-1/3})$.

**Why stop before the next grid?** At $m=2k$ the count is $(k+1)^2-1$. The [one-deletion theorem](square-packing.md#minimum-side-lengths-from-the-strip-measure) gives $s(n)=k+1$, so the remainder above $k+m/(2k)$ vanishes.

**From waste to side length.** Write $W^{(j)}(x)$ for the least uncovered area at side $x$ with at most $j$ orientations and $W(x)$ for unrestricted waste. Uniformly for large $k$ and $0<r\le1/2$,

```math
W(k+r)\asymp W^{(3)}(k+r)\asymp\min\lbrace kr,k^{3/5}\rbrace.
```

The unrestricted order is [Gerko’s Theorem 3(a)](https://hexagonmath.org/pdf/2611.01452v1#page=2). At the optimal side $L=s(n)$ the packing leaves $L^2-n\ge W(L)$. The first extra tile forces $L-k\gtrsim k^{-2/5}$. If $L-k\le1/2$, the displayed bound then forces waste of order at least $k^{3/5}$. Otherwise the restriction on $m$ keeps $L$ away from the next integer for large $k$, and the [bound away from integers](orientations.md#the-cost-of-limiting-orientations) gives the same conclusion. Dividing by $L+\sqrt n$ gives the lower bound for $L-\sqrt n$.

**Verification.** Lean proves the [waste estimate](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) and the [gaps above both baselines](../SquarePacking/Finite/UniformGap.lean#L156), including the two-orientation case. [Waste just above the grid](../papers/extra-squares-and-a-fixed-tilt.pdf#page=2) · [Extra squares and a fixed tilt](../papers/extra-squares-and-a-fixed-tilt.pdf)

## One formula for every count

Let $\rho(n)=\lceil\sqrt n\rceil-\sqrt n$ be the distance from the area side to the next grid, taking $\rho(n)=0$ at perfect squares. As $n\to\infty$, the [minimum side](../SquarePacking/WastedSpace/Row.lean#L39) satisfies

```math
\boxed{s(n)=\sqrt n+A\,\rho(n)^{2/5}n^{-1/5}+o(n^{-1/5})},
\qquad A=\frac{10}{3}3^{2/5}.
```

This holds for $s^{(4)}(n)$ as well. The error is **additive** and uniform across each row $k^2<n\le(k+1)^2$. At the upper end $\rho(n)$ may be so small that the error is larger than the displayed correction. The [proof by inversion](../papers/the-first-extra-square-and-the-waste-transition.pdf#page=5) compares the available waste at the optimal side with the cost of beating the grid.

![The leading coefficient of the normalized side gap is zero at the grid, jumps to a right limit of A and falls back to zero at the next grid.](assets/row-gap.svg)

For example, at $n=k^2+k$ the distance $\rho(n)$ tends to $1/2$. The gap above $\sqrt n$ is then asymptotic to $(A/2^{2/5})k^{-2/5}$. At $n=k^2+1$ the coefficient is $A$, recovering the [first extra square](#the-first-extra-square).

**Proof idea.** Put $L=s(n)$, $x=\sqrt n$ and $r=L-k$. The grid of side $k+1$ gives $x\le L\le k+1$. Since the packing has more than $k^2$ tiles, the [angular lower bound](../SquarePacking/WastedSpace/Row/Uniform.lean#L21) applies even when the grid leaves less waste. Hence

```math
(L-x)(L+x)=L^2-n\ge \bigl(2A(1-r)^{2/5}-o(1)\bigr)k^{3/5}.
```

Here $L+x\sim2k$ uniformly. The [four-orientation upper bound](orientations.md#upper-bounds-for-every-tile-count) gives $L-x=O(k^{-2/5})$, so $1-r$ differs from $\rho(n)$ by $o(1)$. Taking the power $2/5$ preserves this additive error even at zero. This yields the [matching lower estimate](../SquarePacking/WastedSpace/Row/Inverse.lean#L58) at the optimal packing itself.

### Relative error near the next grid

[The relative bounds and their inversion](../papers/the-first-extra-square-and-the-waste-transition.pdf#page=6) use a construction whose number of orientations may grow.

Write $\sqrt n=k+a$ with $0<a<1$. If $(1-a)k^{3/7}\to\infty$, the [relative side theorem](../SquarePacking/WastedSpace/BelowInteger/Side.lean#L26) gives

```math
s(n)-\sqrt n\sim A(1-a)^{2/5}k^{-2/5}.
```

Here the error is small compared with the correction itself. This works even for the first extra tile. At a perfect square the gap is exactly zero.

Equivalently, count down from the next grid. For $n=j^2-m$, assume $1\le m\le 2j-2$ and $m/j^{4/7}\to\infty$. Then the [deletion formula](../SquarePacking/WastedSpace/BelowInteger/Deletions.lean#L26) is

```math
s(j^2-m)-\sqrt{j^2-m}
\sim \frac{10}{3}\left(\frac32\right)^{2/5}m^{2/5}j^{-4/5}.
```

For example, $m=\lfloor j^{3/4}\rfloor$ gives a side correction of order $j^{-1/2}$, smaller than the error scale in the additive theorem. The formula also covers $m=j$. The identity $j-\sqrt n=m/(j+\sqrt n)$ gives $j-\sqrt n\sim m/(2j)$ [throughout the open row](../SquarePacking/WastedSpace/BelowInteger/DeletionRow.lean#L25). The boundary $m\asymp j^{4/7}$ and the [deletion threshold](grid-deficiency.md#the-cost-of-shrinking-a-perfectly-tiled-square) at order $j^{3/8}$ are outside this result.

**Why the inversion works.** Let $d=A(1-a)^{2/5}k^{-2/5}$. The [ratio](../SquarePacking/WastedSpace/BelowInteger/Correction.lean#L58) $d/(1-a)$ tends to zero. For fixed $0<\varepsilon<1$, the two sides $\sqrt n+(1\pm\varepsilon)d$ stay in the same row, with [asymptotically equal waste coefficients](../SquarePacking/WastedSpace/BelowInteger/Trials.lean#L45). Their excess areas above $n$ are asymptotic to $(1\pm\varepsilon)2kd$. The [upper construction](../SquarePacking/WastedSpace/BelowInteger/Bracket.lean#L30) fits $n$ tiles at the larger side. Since $n>k^2$, any packing of $n$ tiles at the smaller side would have to [pay at least](../SquarePacking/WastedSpace/BelowInteger/Bracket.lean#L61) $(1-o(1))2kd$ in waste. This brackets the minimum side using the [relative waste law](wasted-space.md#relative-waste-near-the-next-integer).

### The largest jump

Write $J(n)=s(n+1)-s(n)$. The [first jump](../SquarePacking/WastedSpace/Row.lean#L54) is eventually the unique largest in each row.

```math
J(k^2)\sim A k^{-2/5},\qquad
\max_{k^2<n<(k+1)^2}J(n)=o(k^{-2/5}).
```

After the first step the ceiling of the area side stays at $k+1$ through the next perfect square. Thus the leading correction decreases. Each [later jump](../SquarePacking/WastedSpace/Row.lean#L48) is bounded by the area-side increment, at most $1/k$, and two uniform errors.

### The starting grid for linear additions

Fix $0<\alpha<2$. For $\lfloor\alpha k\rfloor$ extra tiles, the area side is $k+\alpha/2+O(1/k)$. The [first correction](../SquarePacking/WastedSpace/Row.lean#L60) gives

```math
s(k^2+\lfloor\alpha k\rfloor)
=k+\frac{\alpha}{2}
+A(1-\alpha/2)^{2/5}k^{-2/5}+o(k^{-2/5}).
```

Let $K_\alpha(\Delta)$ be the [least starting grid](../SquarePacking/WastedSpace/Row.lean#L67) for which $s(k^2+\lfloor\alpha k\rfloor)<k+\alpha/2+\Delta$ at every $k\ge K_\alpha(\Delta)$. As $\Delta\downarrow0$, the [sharp threshold](../SquarePacking/WastedSpace/Row.lean#L73) is

```math
K_\alpha(\Delta)\sim A^{5/2}(1-\alpha/2)\Delta^{-5/2}.
```

At the least starting grid the target holds. Its immediate predecessor must fail, since every later grid already works. These two inequalities give the constant without assuming that the side excess decreases with $k$.

## Explicit constructions

Each row fits $k^2+m$ tiles at side $k+h$ for **every** integer $k$ from the indicated start onward. These starts are sufficient. A smaller grid may also work. The last column lists the slopes allowed in addition to upright tiles.

| Extra tiles $m$ | Starting grid $k$ | Added side $h$ | Slopes besides upright |
| --- | ---: | --- | --- |
| [One](#one-extra-tile-below-the-half-unit-threshold) | 42 | $0.488224<1/2$ | One fixed tilt |
| $\lfloor k/4\rfloor$ | 46 | $43/\sqrt{10}-13<0.598$ | $1/3$ and $-1/3$ |
| $\lfloor k/4\rfloor$ | 47 | $43/\sqrt{10}-13<0.598$ | $1/3$ |
| $\lfloor k/4\rfloor$ | 68 | $89/\sqrt{17}-21<0.586$ | $1/4$ |
| $\lfloor k/2\rfloor$ | 165 | $(121\sqrt{26}-614)/5<0.597$ | $1/5$ |
| $\lfloor k/2\rfloor$ | 175 | $89/\sqrt{17}-21<0.586$ | $1/4$ |
| $k$ | 6095 | $<3/5$ | At most two of $1/15,1/16,1/17$ |
| $k$ | 6187 | $3166/\sqrt{226}-210<3/5$ | $1/15$ |

### One extra tile below the half-unit threshold

At $k=42$, the [rational certificate `o39`](../verification/external/goebel/README.md#one-extra-square) packs 1,765 tiles in 49 rectangular blocks at side $1327757/31250=42.488224$. Hakan Karakuş adapted the [Hajba–Ellsworth construction](https://kingbird.myphotos.cc/packing/square-1765.svg) using upright squares and one tilt.

To pass from $k$ to $k+1$, add an upright column of $k$ squares on the right and a row of $k+1$ across the top. The [extra $2k+1$ tiles](../SquarePacking/Finite/Goebel/Composition.lean#L79) bring the count to $(k+1)^2+1$ and preserve both the tilt and the offset. Thus

```math
s^{(2)}(k^2+1)\le k+0.488224<k+\frac12\qquad(k\ge42).
```

**Verification.** The [rational checker](../verification/external/goebel/verify.py) checks the initial layout, including containment, separation and orientations. [Lean](../SquarePacking/Finite/Goebel/Upper.lean#L176) proves the induction from that input.

### Tilted rows below three fifths

Place one strip of tilted rows along the left edge of an upright grid and another across the top. At $k=46$ the bounding rectangles overlap. Reflecting one strip lets the two ends interlock, fitting **2,127 squares** with opposite tilts. At $k=47$ the rectangles can be separated. Turning one strip by a quarter turn preserves its orientation and fits **2,220 squares** using just one tilt alongside the upright squares.

![The 46 by 46 grid gains eleven tiles with opposite tilts. The 47 by 47 grid gains eleven with a common tilt. Insets show how the strips meet.](assets/tilted-rows.svg)

**Why 165 works.** A tilted row of 31 squares spans width $6\sqrt{26}$. A little extra room at the ends lets a strip of nominal length 136 fit a 127th row. At $k=165$ the two strips give 27,308 tiles, a gain of 83, one more than the guarantee $\lfloor165/2\rfloor=82$. Four short strips cover $165\le k\le174$. Extending both strips by ten adds at least six extra tiles beyond the grid growth, while the target rises by five.

**Verification.** Lean proves the [strip geometry](../SquarePacking/Finite/TiltedRows/Strip.lean#L146), [quarter-turn join](../SquarePacking/Finite/TiltedRows/Join.lean#L43) and [induction from a full period](../SquarePacking/Finite/TiltedRows/Repeat.lean#L70). The [external checks](verification.md#tilted-rows) supply the initial strips, the exceptional corner at 46 and the arithmetic for the waste bound.

[Tilted rows above a square grid](../papers/tilted-rows-above-a-square-grid.pdf) · [All 13 parameter choices](../papers/tilted-rows-above-a-square-grid.pdf#page=4) · [Exact checks and coordinates](../verification/external/tilted-rows/)

### Averaging the ends of tilted rows

If we choose the tilt separately for each grid, we can bound the gain for **every** integer $k\ge1$. Let $G^{(2)}(k)$ be the largest number of extra tiles that fit strictly below side $k+3/5$ with at most two orientations. For $x=(5k)^{1/3}$,

```math
G^{(2)}(k)>\frac65 k-\frac65 x^2-2x+\frac52,
\qquad W^{(2)}(k+3/5)<4k^{2/3}.
```

![A strip with 27 rows of 14 tilted squares and 35 upright squares at each end.](assets/tilted-row-strip.svg)

This strip holds $27\cdot14+2\cdot35=448$ squares. Its gain over the $13\times34$ grid is six. Two strips [joined by a quarter turn](../SquarePacking/Finite/TiltedRows/Join.lean#L43) contribute the sum of their gains without introducing another tilt.

**Why average?** Sliding the tilted rows changes the heights of the upright columns that fit at the two ends. Over a full unit of displacement, $\lfloor a+u\rfloor$ has mean $a$ for $0\le u\le1$. Averaging the two ends together removes the rounding losses from the calculation. Some position achieves at least the mean, and a strict margin in the count lets us [decrease the side](../SquarePacking/Finite/TiltedRows/Envelope.lean#L105).

[Averaging argument](../papers/tilted-rows-above-a-square-grid.pdf#page=5) · [Closed bound](../papers/tilted-rows-above-a-square-grid.pdf#page=6) · [Lean proof](../SquarePacking/Finite/TiltedRows/Average.lean#L36) · [Arithmetic](../verification/external/tilted-rows/arithmetic.py) and [small grids](../verification/external/tilted-rows/certificates.py)

## One tilt for all large grids

Fix $0<\alpha<2$ and write $y=\alpha/2$ and $D=1-y$. For any tolerance $0<\Delta<D$, **choose a single tilt and a single side increase before choosing the grid**. The upright direction and that tilt fit $k^2+\lfloor\alpha k\rfloor$ tiles at side $k+h$ for every integer $k\ge K$, where

```math
K=\left\lceil\frac{27D}{2\Delta^3}-y\right\rceil,
\qquad h=y+\Delta-\frac{\Delta^3}{27D}<y+\Delta.
```

The distance $D$ to the next integer determines the number of levels in the [two bands](goebel-packings.md#bounds-for-every-tile-count). Take $q=\lceil9D/(2\Delta^2)\rceil$ and choose $\theta$ so that $q\cos\theta+\sin\theta=q-1+h$. Only the core size $k+1-q$ and the positions of the stacks need change. The [calculator](../verification/external/orientations/README.md#one-common-tilt) gives both coordinates of the tilt using one square root.

For **$\alpha=1/2$ and $\Delta=1/10$**, stacks of at most 338 tiles give $h=14173/40500<0.35$ for every $k\ge10125$. This fits the same $\lfloor k/2\rfloor$ extra tiles as the [construction from 165](#explicit-constructions) with a smaller side increase.

**How large must the starting grid be?** For each rule, write $K$ for the least grid size from which the target always fits. For fixed $\alpha$ as $\Delta$ tends to zero, the [uniform additive gap](#the-uniform-additive-gap) gives matching lower bounds for the orders below.

| Rule for choosing orientations | Order of $K$ |
| --- | --- |
| Upright and one tilt shared by all grids | $\Theta_\alpha(\Delta^{-3})$ |
| At most two orientations, chosen anew for each grid | $\Theta_\alpha(\Delta^{-3})$ |
| At most three orientations, chosen anew for each grid | $\Theta_\alpha(\Delta^{-5/2})$ |
| Unrestricted | [$\sim A^{5/2}(1-\alpha/2)\Delta^{-5/2}$](#the-starting-grid-for-linear-additions) |

The two-orientation gap is of order $k^{-1/3}$. To bring it below $\Delta$ requires a grid of order $\Delta^{-3}$. The common-tilt construction attains this order even with a single choice of angle. With a third orientation the gap drops to order $k^{-2/5}$, giving the exponent $5/2$.

### The limit of parallel stacks

Can we start earlier by varying the stack positions? Allow a rectangular upright core and unequal bands. In each band use only parallel stacks at the common tilt $0<\theta\le\pi/4$, separated by at least one unit in the rotated coordinate. The longest stack in each band must fit across its width and height. Even if the angle, offset and spacing change with every grid, the least starting grid $K_{\mathrm{stack}}$ satisfies

```math
\left\lceil\frac{27(D-2\Delta)}{2\Delta^3}\right\rceil
\le K_{\mathrm{stack}}\le
\left\lceil\frac{27D}{2\Delta^3}-y\right\rceil
\qquad(64\Delta\le\min(y,D)).
```

Thus **$27D/2$ is the sharp leading coefficient for these two bands**. The allowed starts for successive levels form nested intervals with a common centre. Moving the starts onto one lattice preserves every height, and a bound on the total rounding error limits the extra tiles any shift can gain.

Other constructions can start earlier at a particular tolerance. For $\alpha=1$ and $\Delta=1/10$, [tilted rows with upright end columns](#tilted-rows-below-three-fifths) work from 6,187, while the general formula gives 6,750. The upright end columns lie outside the parallel-stack model.

[Construction](../papers/extra-squares-and-a-fixed-tilt.pdf#page=3) · [Stack bound and diagram](../papers/extra-squares-and-a-fixed-tilt.pdf#page=5) · [Starting grids and examples](../papers/extra-squares-and-a-fixed-tilt.pdf#page=7)

## Open questions

- For $0<\alpha<2$, can three orientations attain the same $k^{-2/5}$ correction for [linear additions](#the-starting-grid-for-linear-additions)? The [strict gap](orientations.md#three-orientation-gap) fixes the fractional part of the side. Here that fractional part varies with $k$.
- At the crossover $r=A k^{-2/5}$, does $P(k+r)=k^2$ hold for all sufficiently large $k$?
- How early can two orientations fit an extra tile strictly below $k+1/2$ for every subsequent grid? The construction gives 42 as an upper bound.
- Can a different construction with one fixed tilt beat the leading coefficient $27(1-\alpha/2)/2$ as $\Delta$ tends to zero?

## Verification

| Claim | Proof and inputs |
| --- | --- |
| First extra tile and $1\le m\le k$ | **Lean** · [Lower bounds](../SquarePacking/WastedSpace/GridThreshold.lean#L46) · [Three-orientation upper bound](../SquarePacking/WastedSpace/OrientationThreshold.lean#L159) · [Exact interval](../SquarePacking/WastedSpace/Transition.lean#L80) · [Sharp coefficient](../SquarePacking/WastedSpace/Transition.lean#L102) · [One and two orientations](orientations.md#shrinking-and-enlarging-grids) |
| Positive $m=o(k)$ | **Lean** · [Gap above the area side](../SquarePacking/WastedSpace/Transition.lean#L127) · [Increase above the grid](../SquarePacking/WastedSpace/Transition.lean#L138) |
| Every tile count | **Lean** · [Inversion](../SquarePacking/WastedSpace/Row/Inverse.lean#L58) · [Both limits](../SquarePacking/WastedSpace/Row.lean#L39) · [Largest jump](../SquarePacking/WastedSpace/Row.lean#L54) |
| Relative error near the next grid | **Lean** · [Both trial sides](../SquarePacking/WastedSpace/BelowInteger/Bracket.lean#L30) · [Relative side correction](../SquarePacking/WastedSpace/BelowInteger/Side.lean#L26) · [Counts below a square](../SquarePacking/WastedSpace/BelowInteger/Deletions.lean#L26) |
| Linear additions | **Lean** · [Side correction](../SquarePacking/WastedSpace/Row.lean#L60) · [Least starting grid](../SquarePacking/WastedSpace/Row.lean#L67) · [Sharp constant](../SquarePacking/WastedSpace/Row.lean#L73) |
| Uniform additive gaps | **Lean** · [Waste above the grid](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) · [Both baselines](../SquarePacking/Finite/UniformGap.lean#L156) |
| One extra tile from 42 | **Lean + computation** · [Initial packing](../verification/external/goebel/README.md#one-extra-square) · [Upright borders](../SquarePacking/Finite/Goebel/Composition.lean#L111) |
| 2,127 tiles at $k=46$ | **Computation** · [Exact coordinates and separation](../verification/external/tilted-rows/README.md#exact-coordinates) |
| Tilted rows and fixed slopes | **Lean + computation** · [Quarter from 47](../SquarePacking/Finite/TiltedRows/Repeat.lean#L89) · [Half from 165](../SquarePacking/Finite/TiltedRows/Repeat.lean#L104) · [Initial periods](../verification/external/tilted-rows/README.md#from-a-strip-to-a-whole-family) |
| Waste at $k+3/5$ | **Lean + computation** · [Averaging](../SquarePacking/Finite/TiltedRows/Average.lean#L79) · [Closed bound](../SquarePacking/Finite/TiltedRows/Envelope.lean#L129) · [Waste](../SquarePacking/Finite/TiltedRows/Envelope.lean#L146) · [Arithmetic and small grids](../verification/external/tilted-rows/README.md#averaging-and-waste) |
| Common tilt and starting grids | **Lean** · [Stack parameters](../SquarePacking/Finite/Goebel/Variable.lean#L149) · [Fixed angle](../SquarePacking/Finite/Goebel/FixedTilt.lean#L37) · [Necessary and sufficient orders](../SquarePacking/Finite/GridCutoffs.lean#L90) |
| Sharp coefficient for parallel stacks | **Lean** · [Moving to a lattice](../SquarePacking/Finite/Goebel/StackLayout.lean#L85) · [Rounding](../SquarePacking/Finite/Goebel/StackRounding.lean#L70) · [Band costs](../SquarePacking/Finite/Goebel/StackCutoff.lean#L91) · [Necessary start](../SquarePacking/Finite/GridCutoffs.lean#L145) |

[Proof coverage](verification.md#proof-coverage) · [Lean library](lean.md) · [Finite square packings](finite-square-packing.md) · [Grid deficiency](grid-deficiency.md)
