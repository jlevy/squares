# Adding squares to a grid

[All results](../README.md#results) · [Notation](notation.md) · [Main results](#main-results) · [Starting grids](#explicit-constructions) · [One fixed tilt](#one-tilt-for-all-large-grids) · [Open questions](#open-questions) · [Verification](#verification)

**A square of side $k$ holds exactly $k^2$ unit squares. How much must its side grow to fit one more?** We may rearrange every tile and turn it independently. Boundaries may touch, but interiors must be disjoint.

Write $s(n)$ for the least side that holds $n$ tiles. For a positive integer $k$, the area bound alone requires an increase of $\sqrt{k^2+1}-k\sim1/(2k)$. The actual increase is much larger.

```math
\delta_k=s(k^2+1)-k=\Theta(k^{-2/5}).
```

For example, [37 tiles need more than side 6.5](finite-square-packing.md#fifteen-strict-side-bounds). At $k=42$, [1,765 tiles fit at side 42.488224](#one-extra-tile-below-the-half-unit-threshold) using two orientations. The same pair beats the half-unit mark at every larger grid size.

## Main results

| Question | Answer |
| --- | --- |
| [How long does the grid stay optimal?](#the-first-extra-square) | The maximum count stays at $k^2$ for $0\le r<\delta_k$ at side $k+r$. Three orientations attain the sharp order of $\delta_k$. |
| [How much space do $m$ extra tiles need?](#adding-several-squares) | For $1\le m\le k$, the side increase has order $k^{-2/5}+m/k$. The terms balance at $m\asymp k^{3/5}$. |
| [How close can we get to the area bound?](#the-uniform-additive-gap) | For fixed $0<\eta<2$ and $1\le m\le(2-\eta)k$, the gap above $\sqrt{k^2+m}$ has order $k^{-2/5}$, or $k^{-1/3}$ with at most two orientations. |
| [How many extra tiles fit below side $k+3/5$?](#tilted-rows-below-three-fifths) | At least $\lfloor k/4\rfloor$ from $k=46$, $\lfloor k/2\rfloor$ from $165$ and $k$ from $6095$. |
| [Can we choose the tilt before the grid size?](#one-tilt-for-all-large-grids) | Yes. For $\lfloor\alpha k\rfloor$ extra tiles with fixed $0<\alpha<2$, one tilt and the upright direction suffice below $k+\alpha/2+\Delta$ from a grid size of order $\Delta^{-3}$. |

## The first extra square

At side $k+\varepsilon$, a packing of more than $k^2$ tiles leaves uncovered area $E$ satisfying

```math
c_0\varepsilon^{-3/2}\le E
\le (k+\varepsilon)^2-(k^2+1)\le 2k\varepsilon
```

for sufficiently small $\varepsilon>0$. The right side follows by counting tiles. The left side is the geometric obstruction in Hakan Karakuş’s [One more square above a grid](../papers/one-more-square-above-a-grid.pdf). A [periodic weight](../papers/one-more-square-above-a-grid.pdf#page=2) vanishes on a narrow slit in each coordinate period and has total mass $k^2$ on the board. If more than $k^2$ tiles fit, some must capture less than one unit of mass. A [correction to the weight](../SquarePacking/WastedSpace/GridThreshold/Weight.lean#L24) ensures that a nearly upright tile can lose mass only when its center lies away from the grid centers in both coordinates. A [Fourier estimate](../papers/one-more-square-above-a-grid.pdf#page=8) then relates their tilts to the uncovered area.

Comparing the two sides gives $\varepsilon^{5/2}\ge c_0/(2k)$. Thus the maximum count is exactly $k^2$ for $0\le\varepsilon<c k^{-2/5}$. Throughout this interval the minimum waste is $W(k+\varepsilon)=2k\varepsilon+\varepsilon^2$.

**Why the exponent is sharp.** Increasing the side by $Ck^{-2/5}$ adds at least $2Ck^{3/5}$ units of area. The [three-orientation construction](orientations.md#how-the-third-orientation-helps) leaves only $O(k^{3/5})$ area unused. Taking $C$ large enough pays for that waste and the extra tile. [Bui](https://arxiv.org/abs/2508.04603v2) and [McClenagan](https://arxiv.org/abs/2602.01484) obtained the general upper order for square waste.

**Earlier bound.** Evan Daniel combined a [signed tile estimate](../vendor/evand/above-int/AboveInt/SignedTileBound.lean#L1869) with stability and Fourier estimates to prove $\delta_k\gtrsim k^{-1/2}$ and, for $1\le m\le k$,

```math
s(k^2+m)-k\gtrsim\max\lbrace k^{-1/2},m^{3/8}k^{-5/8}\rbrace.
```

Section 5 of [Daniel’s note](https://github.com/evand/square-packing/blob/dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532/notes/above-integer-lower-bounds-2026-12-13.md) identifies $k^{-2/5}$ as the target. His [Lean proof](../vendor/evand/above-int/AboveInt/SqrtAboveInteger.lean#L847) builds with this library. [Original discussion](https://github.com/jlevy/squares/issues/1245)

**Verification.** Lean proves the [waste obstruction](../SquarePacking/WastedSpace/GridThreshold.lean#L39), the [one-tile lower bound](../SquarePacking/WastedSpace/GridThreshold.lean#L53), the [interval of grid optimality](../SquarePacking/WastedSpace/GridThreshold.lean#L62) and the [matching upper bound](../SquarePacking/WastedSpace/OrientationThreshold.lean#L179). The [three-orientation construction in Lean](../SquarePacking/WastedSpace/Orientations.lean#L135) supplies the upper bound on waste cited in the paper.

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

Fix a proportion $0<\alpha<2$ and a tolerance $0<\Delta<1-\alpha/2$. We want $\lfloor\alpha k\rfloor$ extra tiles and a side increase below $\alpha/2+\Delta$. **Choose a tilt $\theta$ and an offset $h$ before choosing $k$.** With the same upright and tilted directions, we can pack

```math
k^2+\lfloor\alpha k\rfloor\quad\text{tiles at side}\quad
k+h<k+\alpha/2+\Delta
\qquad\left(k\ge\left\lceil\frac{27}{2\Delta^3}\right\rceil\right).
```

For example, take $\alpha=1/2$ and $\Delta=1/10$. The theorem gives $h=242173/691924<0.35$ for every $k\ge13500$. This fits the same $\lfloor k/2\rfloor$ extra tiles as the [construction from 165](#explicit-constructions) with a smaller side increase. The [two tilted bands](goebel-packings.md#bounds-for-every-tile-count) keep their stack limit of 451 and the same angle as the central grid grows. For rational inputs one square root suffices to compute both coordinates of the tilt.

**How large must the starting grid be?** Let $K$ be the least starting grid that works for every $k\ge K$ under the specified rule. For fixed $\alpha$ as $\Delta$ tends to zero, the [uniform additive gap](#the-uniform-additive-gap) gives matching lower bounds for the orders below.

| Rule for choosing orientations | Order of $K$ |
| --- | --- |
| Upright and one tilt shared by all grids | $\Theta_\alpha(\Delta^{-3})$ |
| At most two orientations, chosen anew for each grid | $\Theta_\alpha(\Delta^{-3})$ |
| At most three orientations, chosen anew for each grid | $\Theta_\alpha(\Delta^{-5/2})$ |
| Unrestricted | $\Theta_\alpha(\Delta^{-5/2})$ |

The two-orientation gap is of order $k^{-1/3}$. To bring it below $\Delta$ requires a grid of order $\Delta^{-3}$. The common-tilt construction attains this order even with a single choice of angle. With a third orientation the gap drops to order $k^{-2/5}$, giving the exponent $5/2$.

**Verification.** Lean proves the [common-tilt construction](../SquarePacking/Finite/Goebel/FixedTilt.lean#L55) and the [starting-grid bounds](../SquarePacking/Finite/GridCutoffs.lean#L88). The [parameter calculator](../verification/external/orientations/README.md#one-common-tilt) evaluates examples independently. [Paper, p. 3](../papers/extra-squares-and-a-fixed-tilt.pdf#page=3)

## Open questions

- Does $k^{2/5}\delta_k$ converge? What are the best constants in the first-tile estimate?
- How early can two orientations fit an extra tile strictly below $k+1/2$ for every subsequent grid? The construction gives 42 as an upper bound.
- For a fixed $\alpha$, how far can the factor $27/2$ in the common-tilt starting grid be reduced?

## Verification

| Claim | Proof and inputs |
| --- | --- |
| First extra tile and $1\le m\le k$ | **Lean** · [Lower bounds](../SquarePacking/WastedSpace/GridThreshold.lean#L46) · [Three-orientation upper bound](../SquarePacking/WastedSpace/OrientationThreshold.lean#L159) · [One and two orientations](orientations.md#shrinking-and-enlarging-grids) |
| Uniform additive gaps | **Lean** · [Waste above the grid](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) · [Both baselines](../SquarePacking/Finite/UniformGap.lean#L156) |
| One extra tile from 42 | **Lean + computation** · [Initial packing](../verification/external/goebel/README.md#one-extra-square) · [Upright borders](../SquarePacking/Finite/Goebel/Composition.lean#L111) |
| 2,127 tiles at $k=46$ | **Computation** · [Exact coordinates and separation](../verification/external/tilted-rows/README.md#exact-coordinates) |
| Tilted rows and fixed slopes | **Lean + computation** · [Quarter from 47](../SquarePacking/Finite/TiltedRows/Repeat.lean#L89) · [Half from 165](../SquarePacking/Finite/TiltedRows/Repeat.lean#L104) · [Initial periods](../verification/external/tilted-rows/README.md#from-a-strip-to-a-whole-family) |
| Waste at $k+3/5$ | **Lean + computation** · [Averaging](../SquarePacking/Finite/TiltedRows/Average.lean#L79) · [Closed bound](../SquarePacking/Finite/TiltedRows/Envelope.lean#L129) · [Waste](../SquarePacking/Finite/TiltedRows/Envelope.lean#L146) · [Arithmetic and small grids](../verification/external/tilted-rows/README.md#averaging-and-waste) |
| Common tilt and starting grids | **Lean** · [Stack parameters](../SquarePacking/Finite/Goebel/Variable.lean#L70) · [Fixed angle](../SquarePacking/Finite/Goebel/FixedTilt.lean#L55) · [Necessary and sufficient orders](../SquarePacking/Finite/GridCutoffs.lean#L88) |

[Proof coverage](verification.md#proof-coverage) · [Lean library](lean.md) · [Finite square packings](finite-square-packing.md) · [Grid deficiency](grid-deficiency.md)
