# Wasted space in square packing

[All results](../README.md#results) · [Notation](notation.md) · [Main results](#main-results) · [Proof idea](#why-the-exponent-is-three-fifths) · [Sharp minimum](#how-little-can-half-a-unit-cost) · [Near integers](#approaching-an-integer-from-below) · [Open questions](#open-questions) · [Verification](#verification)

**How much area must remain uncovered when we enlarge a square by half a unit?** A $k\times k$ grid leaves $k+1/4$ units of area unused at side $k+1/2$. By tilting and rearranging the tiles we can fit extra squares and recover most of that area. The minimum uncovered area $W(x)$ at side $x$ satisfies

```math
\boxed{W(k+\tfrac12)\sim\frac{10}{3}(6\sqrt{2})^{2/5} k^{3/5}}.
```

Let $P(x)$ be the largest number of unit squares that fit at side $x$, and $s(n)$ the least side holding $n$ tiles. Tiles may rotate freely and touch along their boundaries. Their interiors must be disjoint. The waste $W(x)=x^2-P(x)$ grows while the count stays fixed and drops each time another tile fits.

![A yellow square holds navy unit squares as the side increases from 2 to 4. The graph traces the rising waste and the drops when more tiles fit.](assets/packing-sweep.gif)

The moving dot leaves a small yellow square at each half-integer, $2.5$ and $3.5$. The last tilted arrangement is [Walter Trump’s packing of eleven squares](https://trump.de/square-packing/index.htm).

## Main results

Here $k$ is a positive integer. Growth estimates describe large $k$. Writing $f\sim g$ means that $f/g\to1$. The symbols $\lesssim$ and $\gtrsim$ allow constant factors, and $\asymp$ means both bounds hold.

| Question | Answer |
| --- | --- |
| [How much does half a unit cost?](#the-cost-of-half-a-unit-in-square-packing) | The ratio $W(k+1/2)/k^{3/5}$ tends to $7.8405268168\ldots$. |
| [What happens across the whole interval from $k$ to $k+1$?](#one-formula-across-the-row) | Uniformly for $0\le r\le1$, the leading waste at side $k+r$ is the smaller of $2kr$ and $F(r)k^{3/5}$, up to $o(k^{3/5})$. |
| [What is the leading coefficient at other fixed fractions?](#where-does-the-sharp-coefficient-come-from) | For each fixed $0<r<1$ the coefficient is $\frac{10}{3}(12\sqrt{2}(1-r))^{2/5}$. Four orientations attain it. |
| [What forces waste in a rectangle?](#why-the-distance-to-an-integer-appears) | For $p=\max\lbrace a\lVert b\rVert,b\lVert a\rVert\rbrace$, where $\lVert t\rVert$ is distance to the nearest integer, $W(a,b)\gtrsim\min\lbrace p,p^{3/5}\rbrace$. |
| [How small can the waste be at half-integers?](#how-little-can-half-a-unit-cost) | For $k\ge6$ the minimum is $25/4$, attained at $k=6$. The same method gives [bounds for half-integer rectangles](#half-integer-rectangles). |
| [When can the waste be at most five?](#when-can-a-packing-beat-the-grid) | For $6\le x<21$ or $x\ge610$, exactly when $x^2\le\lfloor x\rfloor^2+5$. The grid stays optimal through $x^2=\lfloor x\rfloor^2+6$. |
| [What happens just above an integer?](#just-above-an-integer) | If $r\ge0$, $r\to0$ and $rk^{2/5}\to c$ (possibly infinite), then $W(k+r)/k^{3/5}\to 2\min(c,A)$, where $A=\frac{10}{3}3^{2/5}$. Four orientations suffice. |
| [What happens just below an integer?](#approaching-an-integer-from-below) | $W(k-\delta)\gtrsim k^{3/8}$ uniformly for $0<\delta\le1/2$, even though $W(k)=0$. |
| [How close to the next integer is the leading term sharp?](#relative-waste-near-the-next-integer) | For $(1-r)k^{3/7}\to\infty$, the smaller of $2kr+r^2$ and $F(r)k^{3/5}$ gives $W(k+r)$ to vanishing relative error. |

<a id="why-half-integer-squares-waste-area"></a>

## The cost of half a unit in square packing

[Roth and Vaughan](https://doi.org/10.1016/0097-3165(78)90005-5) proved a lower bound of order $k^{1/2}$ in 1978. [Chung and Graham’s Challenge 3](https://fanchung.ucsd.edu/wp/spacking.pdf#page=12) asked whether the exponent could be raised by a fixed positive amount. Hakan Karakuş’s [lower bound](../papers/the-cost-of-half-a-unit-in-square-packing.pdf) raises it by $1/10$.

[Bui](https://arxiv.org/abs/2508.04603v2) and [McClenagan](https://arxiv.org/abs/2602.01484) obtained the upper bound $W(x)=O(x^{3/5})$ for all sufficiently large real $x$. Thus half-integers attain the worst possible order of waste. The repository proves **both directions in Lean**, using a [three-orientation construction](orientations.md#how-the-third-orientation-helps) for the upper bound.

[Matching bounds in Lean](../SquarePacking/WastedSpace.lean#L81) · [The cost of half a unit in square packing](../papers/the-cost-of-half-a-unit-in-square-packing.pdf) · [Three orientations suffice for optimal-order square packing](../papers/three-orientations-suffice-for-optimal-order-square-packing.pdf#page=7)

The [four-orientation construction](orientations.md#a-four-orientation-upper-bound) and the [matching lower bound](#where-does-the-sharp-coefficient-come-from) give the exact leading term. For every **fixed** $0<r<1$,

```math
W(k+r)\sim W^{(4)}(k+r)\sim F(r)k^{3/5},
\qquad F(r)=\frac{10}{3}\bigl(12\sqrt{2}(1-r)\bigr)^{2/5}.
```

Here $W^{(4)}$ allows at most four orientations, chosen separately at each side length. The [two limits](../SquarePacking/WastedSpace.lean#L127) agree even though the two packing counts may differ at a given size. In particular, the [half-integer limit](../SquarePacking/WastedSpace.lean#L136) is

```math
\lim_{k\to\infty}\frac{W(k+1/2)}{k^{3/5}}
= \frac{10}{3}(6\sqrt{2})^{2/5}=7.8405268168\ldots
```

For each fixed $0<r<1$, **four orientations are necessary and sufficient** for the sharp coefficient. The [strict gap](orientations.md#three-orientation-gap) and the [shared-tilt construction](orientations.md#how-close-can-three-orientations-get) give

```math
F(r)<\liminf_{k\to\infty}\frac{W^{(3)}(k+r)}{(k+r)^{3/5}}
\le\limsup_{k\to\infty}\frac{W^{(3)}(k+r)}{(k+r)^{3/5}}
\le (32/27)^{1/5}F(r).
```

The [uniform upper estimate](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=9) holds for $L=k+r$ with $0\le r\le1$. Writing $\Delta=1-r$ gives

```math
W(L)\le\frac{10}{3}(12\sqrt{2}\,\Delta)^{2/5}L^{3/5}
+O\bigl(\Delta^{9/20}L^{11/20}+\sqrt L\bigr).
```

In particular $W(k+r)=o(k^{3/5})$ whenever $r\to1$. This estimate also gives an [upper bound on the side for every tile count](orientations.md#upper-bounds-for-every-tile-count).

## One formula across the row

The [uniform waste theorem](../SquarePacking/WastedSpace/Row.lean#L20) combines the grid and the four-orientation construction. Set $A=\frac{10}{3}3^{2/5}$, so $F(r)=2A(1-r)^{2/5}$. For **all** $0\le r\le1$,

```math
\boxed{\frac{W(k+r)}{k^{3/5}}
=2\min\lbrace r k^{2/5},A(1-r)^{2/5}\rbrace+o(1)}.
```

The same formula holds for $W^{(4)}$. The error goes to zero uniformly, so $r$ may depend on $k$ in any way. At both endpoints the grid wastes exactly zero. Near $r=1$ the leading term can itself tend to zero. The [relative waste theorem](#relative-waste-near-the-next-integer) controls the error for unrestricted packings when $(1-r)k^{3/7}\to\infty$.

![Normalized waste rises to twice A on the scale just above the grid. At a fixed positive offset it decreases from a right limit of twice A to zero.](assets/waste-profiles.svg)

Both panels show the limit of $W(k+r)/k^{3/5}$. On the left, hold $c=rk^{2/5}$ fixed. On the right, hold $r$ fixed. The plateau on the left and the open circle on the right have the same height. The filled point at $r=0$ is the exact grid. See [The first extra square and the waste transition, §4](../papers/the-first-extra-square-and-the-waste-transition.pdf#page=5) for the uniform argument.

**Why the lower bound is uniform.** A packing of at most $k^2$ tiles wastes at least $2kr+r^2$. Every packing of more tiles [pays the angular cost](../SquarePacking/WastedSpace/Row/Uniform.lean#L21) up to $o(k^{3/5})$. For shifts tending to zero this follows from the [first extra tile](#just-above-an-integer). At an interior limit $c$, pick $a$ just above $c$. Eventually $a/2\le r\le a$, so the [same line-energy estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/LineLower.lean#L31) works throughout the tail. The [four span tests](../SquarePacking/WastedSpace/SharpWaste/Spans/AllSpans.lean#L89) give the coefficient $F(a)$ as a lower bound in the limit. Let $a$ decrease to $c$. At the upper endpoint nonnegativity suffices. Any failure of uniformity would have a subsequence in one of these cases.

**All limiting values.** As real sides $L$ tend to infinity, the [possible limits](../SquarePacking/WastedSpace/Row.lean#L79) of $W(L)/L^{3/5}$ form the closed interval

```math
[0,2A]=[0,10.3456371594\ldots].
```

For any $b$ in this interval, take $L=k+(b/2)k^{-2/5}$. The [critical transition](#just-above-an-integer) gives the limit $b$ for both packing models. In particular the largest limiting coefficient is attained near the start of the row, while the half-integer coefficient is $7.8405268168\ldots$.

[From waste to the minimum side for every tile count](adding-squares.md#one-formula-for-every-count)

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

### How much tilt must a straight line see?

The distance to the nearest integer treats $r=1/4$ and $r=3/4$ alike. Following the **direction** of the phase change distinguishes them. For a packing of side $L=k+r$, fix $0<r<1$ and suppose its waste is at most $M L^{3/5}$. Put $u=L^{-1/20}$.

Measure the inclination in radians, cap it at $L^{-3/10}$ and set it to zero off the tile interiors. Call this field $a$. For all sufficiently large $k$, outside a set of column positions of total length $O_M(L^{19/20})$,

```math
\int_{\mathbb R} a(x,y)^2\,dy > 2(1-r)-3u.
```

The same columns satisfy the inequality for the [smoothed signed angle](../SquarePacking/WastedSpace/SharpWaste/SignedCap.lean#L84) with cap $u$ and smoothing radius $1/200$. [Averaging the kernel with its quarter turn](../SquarePacking/WastedSpace/SharpWaste/TurnKernel.lean#L60) keeps its total mass equal to one and gives the same smoothing rule in both directions. Both estimates also hold for rows, with their own exceptional set. At $r=1/4$, $1/2$ and $3/4$ the thresholds approach $3/2$, $1$ and $1/2$ respectively.

The phase decreases along a moving path by a predicted amount $J\ge0$. The exit condition puts $r+J$ close to an integer. Once the error is smaller than $r$, that integer is at least one, so $J\ge1-r-o(1)$. The [comparison with straight lines](../SquarePacking/WastedSpace/SharpWaste/Straightening.lean#L86) charges the change to the transverse variation of the phase speed. The factor two comes from $\sec\theta-1\sim\theta^2/2$. For fixed $r$, the [comparison of both directions](#where-does-the-sharp-coefficient-come-from) turns this constraint into the sharp lower coefficient for $W(L)$.

**As the next integer approaches, the required energy shrinks.** Put $Q=2(1-r)$. For $L^{-3/7}\le Q\le1$, suppose a packing wastes at most $M Q^{2/5} L^{3/5}$. Fix $0<\sigma<1$ and cap the signed angle at $(Q/L)^{1/15}$ before smoothing. For large $L$ the integral of the squared smoothed field exceeds $(1-\sigma)Q$ on every column except a [fraction of width](../SquarePacking/WastedSpace/BelowInteger/Sections.lean#L39) at most $O_{M,\sigma}((Q/L)^{1/10})$. The same holds for rows. The proof [caps the phase error](../SquarePacking/WastedSpace/BelowInteger/Lines.lean#L53) at the shortfall needed to detect a low-energy line. When $QL^{3/7}\to\infty$, the [two directions together](#relative-waste-near-the-next-integer) give the sharp relative lower bound.

### How closely must nearby tiles agree?

Let $Q$ be an axis-parallel square of side $S$. At each point $p$, measure the uncovered area $w_{10}(p)$ in the disk of radius ten about $p$. Write $`K(Q)=\int_Q w_{10}(p)\,dp`$. Any two unit tiles lying entirely in $Q$ have angular distance at most $C K(Q)$ modulo a quarter turn. **The bound is independent of their separation.**

Suppose $S\ge2$, the center lies on a tile of inclination at most $\pi/16$, and $K$ is sufficiently small on the square obtained by moving each side out by two units. Every tile meeting $Q$ then has a signed angle $\theta$ in $[-\pi/8,\pi/8]$. Write $U$ for the union of tile interiors. One [reference angle](../SquarePacking/WastedSpace/SharpWaste/ReferenceAngle.lean#L56) $\beta$ controls both integrals.

```math
\int_{Q\cap U}|\theta-\beta| \le C S K(Q),
\qquad
\int_{Q\cap U}|\theta-\beta|^2 \le C K(Q).
```

The key is to estimate how far a smooth field is from its mean by travelling along a row and then a column. Reversing the order gives a second bound. [Multiplying the two bounds](../SquarePacking/WastedSpace/SharpWaste/Box.lean#L76) before integrating removes the side length from the squared estimate.

For the angular distance bound, assign each tile its distance from the orientation of the first tile. Set the field to zero on gaps and smooth it. [Local rigidity](../SquarePacking/WastedSpace/SharpWaste/AngleWeights.lean#L71) bounds both the gradient and the error on each tile by a constant times $w_{10}$. Each whole tile has area one, so [testing on the two tiles](../SquarePacking/WastedSpace/SharpWaste/TileMean.lean#L57) compares them to the same mean. For the signed estimates, use distance from $-\pi/8$ minus $\pi/8$ on each tile. This [equals the signed angle](../SquarePacking/WastedSpace/SharpWaste/AngleWeights.lean#L39) on the required arc. The mean of this smoothed field over $Q$ is $\beta$.

### How much can the phase change along a rotated line?

Take a square of half-side $R>0$ rotated through an angle $\beta$, with coordinates $(p,q)$ measured from its center. Inside a tile let $\eta$ run from zero to one along the tile’s own vertical axis. Use $\eta=0$ outside the tile interiors, including at shared edges. The vertical phase is $G(p,q)=\exp(2\pi i(q-\eta))$.

Let $Q$ be the concentric axis-parallel square of half-side $2R+2$. For **any** $\beta$, the [total variation along the rotated lines](../SquarePacking/WastedSpace/SharpWaste/RotatedVariation.lean#L83) satisfies

```math
\int_{-R}^{R}\mathrm{Var}_{[-R,R]}G(p,\cdot)\,dp
\le 2\pi K(Q)+(2\pi+8)\int_{Q\cap U}|\theta-\beta|.
```

The horizontal phase satisfies the same bound with the axes exchanged. At the ends of a tile, $\eta=0$ and $\eta=1$ give the same phase. Only the lateral edges can cause jumps, and their combined projection onto the transverse axis has length at most $2|\theta-\beta|$. The remaining change inside the tile costs $2\pi(1-\cos(\theta-\beta))$ per unit length.

At the reference angle, this gives a [one-dimensional approximation](../SquarePacking/WastedSpace/SharpWaste/RotatedProfiles.lean#L72). Replace the phase on each line by its mean along that line. The error at every point is bounded by the variation on its line.

### When does one affine phase fit every row?

Write $\chi(t)=\exp(2\pi i t)$. In the original coordinates $(x,y)$, the vertical phase is $H_v=\chi(y-\eta)$. Define $H_h$ in the same way using the horizontal coordinate within each tile. Let $Q_s$ have center $z$ and half-side $s$, with sides parallel to the axes.

Take $M\ge10$, a tilt scale $0<u\le1$ and a tolerance $0<\varepsilon\le1/4$. Use the reference angle $\beta$ on $Q_{20M/u}$ and write $K_z=K(Q_{100M/u})$. Suppose the center lies on a tile of inclination at most $\pi/16$, $K_z\le c_0\varepsilon$ for a sufficiently small absolute $c_0>0$, and

```math
|\sin\beta|\ge\varepsilon u,
\qquad
u^2\int_{Q_{10M/u}}|H_h-b|\le\varepsilon M^2
```

for some constant $b$. Then **one** [affine phase](../SquarePacking/WastedSpace/SharpWaste/AffinePhase.lean#L32) fits the entire square and every horizontal section. For some $|c|=1$, put

```math
L(x,y)=c\,\chi\bigl(x\sin\beta+y(1-\cos\beta)\bigr).
```

For every horizontal segment $I$ in $Q_{M/u}$ the [error bounds](../SquarePacking/WastedSpace/SharpWaste/AffineEstimate.lean#L28) are

```math
u\int_I |H_v-L|\,dx \le C M^2 K_z/\varepsilon,
\qquad
u^2\int_{Q_{M/u}} |H_v-L| \le C M^3 K_z/\varepsilon.
```

The key is that **the error falls with the waste even at fixed tolerance**. On one tile at angle $\Delta$ relative to the reference frame, the [diagonal Fourier mode](../SquarePacking/WastedSpace/SharpWaste/DiagonalTile.lean#L28) has two factors that vanish at $\Delta=0$. Subtract the test weight at the center before comparing the tile to its upright copy. The [change](../SquarePacking/WastedSpace/SharpWaste/DiagonalTile.lean#L63) costs only $O_M(u|\Delta|+\Delta^2)$, exactly the two quantities controlled by the local angle estimates.

Summing gives a [product bound](../SquarePacking/WastedSpace/SharpWaste/DiagonalBound.lean#L51) for mean-zero tests of the two rotated profiles. A nearly constant horizontal phase in the original coordinates must oscillate in the rotated coordinates because $|\sin\beta|\ge\varepsilon u$. A [transverse shift](../SquarePacking/WastedSpace/SharpWaste/OffsetSeparation.lean#L49) detects that oscillation. The product bound then forces the [vertical profile close to a unit constant](../SquarePacking/WastedSpace/SharpWaste/ConstantProfile.lean#L97).

For a finite packing of waste $E$, the [tilt band estimate](../SquarePacking/WastedSpace/SharpWaste/PackingAffine.lean#L67) supplies the angle and local waste hypotheses outside an exceptional set of area at most $C M^2 E/(\varepsilon u^2)$. It applies to center tilts between $au$ and $Tu$ with $a\ge3\varepsilon$ and $(T+a/3)u\le\pi/16$. The same estimate works for the magnitude of the [smoothed vector](../SquarePacking/WastedSpace/SharpWaste/VectorField.lean#L29) when its cap $\delta$ satisfies $2(T+a/3)u\le\delta\le\pi/8$. The horizontal phase condition is still needed.

### How much area can a tilt band occupy?

If both phases are close to constants on the two squares above, then [the local waste satisfies](../SquarePacking/WastedSpace/SharpWaste/Flatness.lean#L23) $\varepsilon^2\le C M K_z$. Indeed, translating along a row by $\varepsilon/\sin\beta$ changes the affine phase by a fixed chord, whereas a constant stays fixed.

For a square packing with waste at most $R$, weight each tile by the square of its inclination up to $4u$, then taper the weight to zero at $8u$. The [cost of translating the weight](../SquarePacking/WastedSpace/SharpWaste/TaperShift.lean#L55) by up to $100/u$ is $O(E)$ in $L^1$. A [transport estimate](../SquarePacking/WastedSpace/SharpWaste/TaperPrediction.lean#L50) bounds how much the phases can change under the same shifts. Together these estimates give

```math
\sum_{u\le\theta_i\le4u}\theta_i^2\lesssim R^2\sqrt{u}
\qquad(R\sqrt u\ge1),
```

where $\theta_i$ denotes absolute inclination. For small $u$ this is the [band estimate](../SquarePacking/WastedSpace/SharpWaste/BandBound.lean#L45). At larger inclinations the total angular energy bound suffices. Summing over successive bands gives the [upper tail for tile counts](orientations.md#the-upper-tail).

The same argument gives [two moment estimates](../SquarePacking/WastedSpace/SharpWaste/TiltBudget.lean#L61). Let $g$ be the norm of the smoothed capped angle vector and $f$ the smoothed signed slope, tapered to zero between half the cap and the cap. For $L\ge1$, $E\le C L^{3/5}$ and $0<\eta\le1$,

```math
\int (g+|f|)\lesssim_C L^{22/15},
\qquad
\int \min\lbrace g,\eta L^{-2/5}\rbrace^2
\lesssim_C \sqrt{\eta}\,L+L^{1/5}.
```

Both estimates hold uniformly for caps in $(0,\pi/8]$. The second bounds the energy of all points with $g\le\eta L^{-2/5}$ even as $\eta$ tends to zero.

### How does the phase change along a column?

Write $G_1$ for the signed component of the smoothed tilt and $g$ for the norm of the two components. Fix $0<u\le1$, $0<\varepsilon\le1/4$ and $|h|\le1/u$. At a center $(x,y)$ suppose $u^2\int_{Q_{100/u}}|H_v-b|\le100\varepsilon$ for some constant $b$. If $3\varepsilon u\le g(x,y)\le Tu$ and $2(T+\varepsilon)u\le\delta\le\pi/8$, then outside the exceptions below, **both shifts** satisfy

```math
\left|\frac{H_h(x,y+s)}{H_h(x,y)}-\chi(-sG_1(x,y))\right|
\le \tau+2\pi T^2u,\qquad s\in\lbrace h,-h\rbrace.
```

For a packing of waste $E$, choose any $0<\tau\le1$ and any height allowance $H>0$. The [excluded columns](../SquarePacking/WastedSpace/SharpWaste/ColumnRatio.lean#L38) have total width at most $CE/(H\tau\varepsilon u^2)$. In each remaining column the excluded heights have total length at most $H$.

**Flatness on straight columns.** Suppose $E\le C L^{3/5}$, take $u=L^{-2/5}$ and assume $2L^{-7/30}\le\delta\le\pi/16$. At fixed $\varepsilon$, [vertical flatness holds at every height](../SquarePacking/WastedSpace/SharpWaste/MiddleColumns.lean#L21) outside columns of total width $O_{C,\varepsilon}(L^{29/30})$. The proof bounds how far a moving path can travel from its initial column. This lets a box around the path cover a box centered on the straight line.

For each $|h|\le L^{2/5}$ the [two shifts](../SquarePacking/WastedSpace/SharpWaste/StraightRatio.lean#L22) therefore satisfy the displayed estimate on the indicated tilt band with $\tau=L^{-1/10}$. The same width bound suffices, and on each remaining column a single set of heights of length at most $L^{7/10}$ covers the exceptions for both signs.

**Comparing two rows.** Write $e=L^{-1/5}$. Pair points $z_1,z_2$ with the same horizontal coordinate and vertical separation at most $B/e^2$ for fixed $B\ge1$. Suppose each marginal of the pair measure $\mu$ is at most $D$ times area. Require both points to satisfy $3\varepsilon e\le g\le Te$ and the horizontal flatness condition above at scale $e$. For every $\rho>0$, the [row comparison](../SquarePacking/WastedSpace/SharpWaste/SeparatedPairs.lean#L46) gives

```math
\int |g(z_2)-g(z_1)|\,d\mu \le 2D\rho E/e^2.
```

Here the proof chooses the flatness radius $M$ and a constant $H$ before taking $e$ sufficiently small with $2He\le\delta\le\pi/16$. The pairs may depend on the packing. The proof [averages the waste swept between rows](../SquarePacking/WastedSpace/SharpWaste/SlabAverage.lean#L29) and [detects a slope difference](../SquarePacking/WastedSpace/SharpWaste/ThreeShifts.lean#L70) even when only half the starting interval is usable.

### How long can a phase fit persist?

Move both ends of a horizontal interval with transverse velocity $-f$. The swept region is a window. Take a reference section of width $\ell$ anywhere in its lifetime. Write $B$ for the integral of $w_{200}$ over the window and $I$ for the integral of $g$ along the reference section. Here $w_{200}$ measures uncovered area in a disk of radius 200.

Suppose the window lasts at least two units, has width at least three throughout, and $D=2I+AB\le\delta/2$ for an absolute constant $A$ and cap $0<\delta\le\pi/16$. If $c\chi(sx)$ with $|c|=1$ fits $H_v$ on the reference section with integrated absolute error $Z_0$, then [on every section](../SquarePacking/WastedSpace/SharpWaste/PackingWindow.lean#L25) a fit with the **same slope** and a new unit constant has error

```math
Z\le Z_0+CB\bigl(3+2\pi\ell(D+|s|)\bigr).
```

The bound works forward and backward in time. The constant absorbs all phase drift along one wall. For a [window starting in the exterior grid](../SquarePacking/WastedSpace/SharpWaste/LongWindow.lean#L50) with constant incoming phase, $I=Z_0=s=0$ and the error per unit of reference width is $O(B/\ell+B^2)$, including zero error at $B=0$. The same argument applies with the coordinate directions exchanged.

**Which windows can meet?** Take $E\le C L^{3/5}$ and $2L^{-2/15}\le\delta\le\pi/16$. Start at an integer height in the exterior grid with parallel intervals of width $0<U\le L^{1/15}$. Extend the flow far enough beyond the board to contain the boxes used to test flatness. At fixed flatness parameters, the [retained windows](../SquarePacking/WastedSpace/SharpWaste/LongScale.lean#L104) cover each section of the board except for width $O(L^{23/30})$. Each contains a path with flat phase throughout the interior and has budget at most $L^{-1/10}$.

On a horizontally flat row in the tilt band above, a [short interval](../SquarePacking/WastedSpace/SharpWaste/EligibleRows.lean#L23) of radius $5U$ has an affine fit with slope $G_1$ at its center, outside exceptional area $O(E/(Ue^3))$. A retained vertical window meeting this interval would force both phases to be flat nearby. The separation estimate rules this out. A [vertical piece anchored there](../SquarePacking/WastedSpace/SharpWaste/Spans/Restarted.lean#L23) keeps its original moving walls. Under the [width and time conditions](../SquarePacking/WastedSpace/SharpWaste/Spans/Separate.lean#L24) it stays disjoint from the retained grid throughout its lifetime. A [quarter-turn](../SquarePacking/WastedSpace/SharpWaste/Spans/TurnFlat.lean#L55) gives the horizontal construction. The transverse phase reverses, so the slope changes sign.

**Restarts.** A [restart rule](../SquarePacking/WastedSpace/SharpWaste/PackingRestart.lean#L38) stops a window and a neighbor when the first reaches its budget. If the budget is $NeU$ for nominal width $U$, each restart consumes that much of the total integral of $w_{200}$. The [comparison field at a reset](../SquarePacking/WastedSpace/SharpWaste/ComparisonEnds.lean#L69) is bounded by $2Ke$. After multiplying by the live widths, the total cost is $O(KE/N)$ under the theorem’s width and smallness conditions.

When $U\to\infty$ and $eU\to0$, [two eligible fits on the same piece](../SquarePacking/WastedSpace/SharpWaste/SelectedSlope.lean#L32) agree in slope up to $o(e)$ as the trace tolerance tends to zero after the packing limit. The [piece count](../SquarePacking/WastedSpace/SharpWaste/SelectedCount.lean#L51) controls the loss from trimming the ends. The [comparison field](../SquarePacking/WastedSpace/SharpWaste/ComparisonCost.lean#L51) also has local bounds for its excess over the tilt and its interpolation error.

**What is lost at restarts?** The [schedule](../SquarePacking/WastedSpace/SharpWaste/Spans/BoardSchedule.lean#L40) covers the whole board. [Select each piece in either direction](../SquarePacking/WastedSpace/SharpWaste/Spans/Directions.lean#L28) that lasts at least five units and contains an eligible point. To allow for adjusting its ends, we can lose two units after a birth and three before a stop. Each restart affects at most five pieces of width at most $3U$ while live. Its [exceptional area](../SquarePacking/WastedSpace/SharpWaste/Spans/TrimArea.lean#L31) is at most $5\cdot5\cdot3U=75U$. Summing over restarts gives a [loss of order $E/(Ne)$](../SquarePacking/WastedSpace/SharpWaste/Spans/Survive.lean#L67), including all eligible points missed because their pieces were too short.

### How can both directions share the same waste?

In a staggered pair of rows, one tile faces two neighbors. A change of tilt opens a wedge between facing edges. If a trimmed overlap has length $w$ and the face slopes differ by $d$, its affine gap is nonnegative at both ends, so its [area is at least $w^2 |d|/2$](../SquarePacking/WastedSpace/SharpWaste/Charging/GapArea.lean#L70). This is where the factor two comes from.

A sufficiently small window budget lets us [follow the two rows](../SquarePacking/WastedSpace/SharpWaste/Charging/PackingPersistence.lean#L22) in both directions. Nearby interfaces share a tile, so we can [retain disjoint slabs](../SquarePacking/WastedSpace/SharpWaste/Charging/WindowSlabs.lean#L29) of thickness $1/4$. A point in a trimmed gap [determines the ordered pair and the direction](../SquarePacking/WastedSpace/SharpWaste/Charging/GapUniqueness.lean#L75). A contact used inside a slab is also [excluded from the smooth calculation](../SquarePacking/WastedSpace/SharpWaste/Charging/GapExclusion.lean#L71) under the window margins.

**Between slabs.** On a line normal to a long contact, the signed angle looks like a step. Smoothing a step spreads its jump over a short distance. Integrating [recovers the jump exactly](../SquarePacking/WastedSpace/SharpWaste/Charging/JumpDensity.lean#L107). The [error estimate](../SquarePacking/WastedSpace/SharpWaste/Charging/SmoothPrice.lean#L74) accounts for holes, samples near the ends of contacts and motion of the window walls. Inside a slab, the proof instead uses [the two endpoint averages](../SquarePacking/WastedSpace/SharpWaste/Charging/Endpoint.lean#L36) and [matches the row gaps](../SquarePacking/WastedSpace/SharpWaste/Charging/Assigned.lean#L53) to actual tile pairs.

**One budget.** In a window $Q$, take a weighted average of the smoothed signed angle across each section. Measure its absolute difference from the reference slope, interpolate this difference across the slabs, then subtract a small floor and keep the positive part. A long window uses this profile directly with reference slope zero. A restarted piece uses a [comparison function](../SquarePacking/WastedSpace/SharpWaste/Charging/Continuous.lean#L51) that cannot increase variation. Call the resulting profile $F_Q$ and the integral of the transverse weight $M_Q$.

Take windows with disjoint interiors in each direction and with the [anchor and waste bounds](../SquarePacking/WastedSpace/SharpWaste/Charging/Scale.lean#L27). Given any $u>0$, the [common estimate](../SquarePacking/WastedSpace/SharpWaste/Charging/CommonCharge.lean#L56) with [sufficiently small trims and cap](../SquarePacking/WastedSpace/SharpWaste/Charging/Trims.lean#L49) gives

```math
\sum_Q M_Q\,\mathrm{Var}(F_Q)\le (2+u)E.
```

The sum includes **both directions** and both kinds of windows. On a long window, splitting the profile at a threshold gives [exactly two contributions](../SquarePacking/WastedSpace/SharpWaste/Charging/Exterior.lean#L85) whose variations add to the original one. On a restarted window, the third contribution uses the [actual moving width and both end jumps](../SquarePacking/WastedSpace/SharpWaste/Charging/Physical.lean#L82).

This gives [six terms](../SquarePacking/WastedSpace/SharpWaste/Charging/SixTerms.lean#L24), three in each direction. If the waste $E$ and the total restart cost are both $O(L^{3/5})$, [the sum of the six terms divided by $L^{3/5}$ is at most](../SquarePacking/WastedSpace/SharpWaste/Charging/Limit.lean#L40) $2E/L^{3/5}+o(1)$ as the ratio of weight mass to nominal width tends to one, the relative width error and $u$ vanish, and $K/N\to0$. For a [family in each direction](../SquarePacking/WastedSpace/SharpWaste/Spans/JointBudget.lean#L37), Lean [assigns a distinct restart entry](../SquarePacking/WastedSpace/SharpWaste/Spans/Allocation.lean#L60) to each internal end, even after the endpoints move.

<a id="where-does-the-candidate-coefficient-come-from"></a>

### Where does the sharp coefficient come from?

[Sharp waste at a fixed fractional part](../papers/sharp-waste-at-a-fixed-fractional-part.pdf) derives the coefficient from [six variation costs](../papers/sharp-waste-at-a-fixed-fractional-part.pdf#page=2) and explains why [the two spans of a line](../papers/sharp-waste-at-a-fixed-fractional-part.pdf#page=5) must use the same sample.

Fix $0<r<1$ and put $L=k+r$. Divide each of the six terms by $L^{3/5}$. Write $B$ and $T$ for the variation below and above the threshold on long windows, and $N$ for the variation on restarted pieces. A vertical line uses $B_v,T_h,N_v$. A horizontal line uses the other three terms.

A point on a column has two horizontal spans, one to each side of the board. Compare nearby paths on each span. The sign of the tilt tells us which way to shift. Two [disjoint masks](../SquarePacking/WastedSpace/SharpWaste/Spans/Masks.lean#L77) separate the signs. For a profile that starts and ends at zero, its total decrease is half its variation. The [return estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/PackingReturn.lean#L24) keeps this factor of $1/2$ for moving windows, with explicit errors for the motion and the comparison of the two paths.

**How large can the moving strips be?** Under the [grid hypotheses](../SquarePacking/WastedSpace/SharpWaste/Spans/Cover.lean#L63), a single finite family of long windows covers all but $O(L^{23/30})$ width on every section. In a parallel-disjoint selection containing that family, the active restarted strips fit in the uncovered width plus the exterior padding. With padding $O(L^{1/15})$ and comparison field $O(L^{-1/5})$, their [integrated field on each section](../SquarePacking/WastedSpace/SharpWaste/Spans/Section.lean#L67) is $O(L^{17/30})$. This is smaller than the waste scale $L^{3/5}$ by a factor of $L^{1/30}$.

**Choosing both families.** Write $L=x^{30}$. The [two grids and restart schedules](../SquarePacking/WastedSpace/SharpWaste/Spans/CommonScale.lean#L97) can use the same nominal width $x^2$ and angle cap $L^{-1/20}$. For fixed tolerances and waste $O(x^{18})$, the [combined exceptional area](../SquarePacking/WastedSpace/SharpWaste/Spans/Guaranteed.lean#L58) from anchor selection and trimming is $O(x^{34})$ in each direction. The [multiplier and restart losses](../SquarePacking/WastedSpace/SharpWaste/Spans/StageChoice.lean#L28) can be made small before choosing the board.

**Approximating the tilt.** A [uniform travel bound](../SquarePacking/WastedSpace/SharpWaste/Spans/UniformTravel.lean#L26) follows by comparing a moving wall with a fixed exterior wall. Over the retained windows, the [integrated error](../SquarePacking/WastedSpace/SharpWaste/Spans/TwoApproximations.lean#L38) between the tilt and the interpolated profile before subtracting its floor is $O(x^2 E)$ along the flow. On straight lines the bound is $O(x^2 E+E^2)$. Here $E$ denotes actual waste. The [restarted pieces](../SquarePacking/WastedSpace/SharpWaste/Spans/ShortComparison.lean#L58) have a separate comparison estimate with an integrated error of order $O(x^2 E)$ and additional slope and floor terms at eligible points.

**Choosing a row and a column.** A [positive fraction of the lines](../SquarePacking/WastedSpace/SharpWaste/Spans/CappedSections.lean#L44) have small excess above the first tilt cutoff. From these we can [select a line](../SquarePacking/WastedSpace/SharpWaste/Spans/PhaseLines.lean#L29) in each direction. For fixed fractional part $r$, the integral of the squared signed tilt on the retained heights is at least $2(1-r)-4\sigma$, for arbitrarily small $\sigma>0$. The same heights work for both phase shifts. The [two shifted groups](../SquarePacking/WastedSpace/SharpWaste/Spans/SignShift.lean#L58) together count each height at most once.

**Following the pairs.** [One choice of heights](../SquarePacking/WastedSpace/SharpWaste/Spans/ComparisonPairs.lean#L24) works on both sides of the chosen line. The [phase estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/PairRise.lean#L78) charges possible integer wraps to the absolute difference of the two tilts. When both tilts are large, the [separated-pair estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/JointAngle.lean#L45) applies. The [peak of the second profile](../SquarePacking/WastedSpace/SharpWaste/Spans/PeakIntegral.lean#L69) costs half its variation, up to controlled errors.

**Paying for large jumps.** When the first tilt is small and the second large, the change must be paid for by a drop of the restarted profile. At the high end the [comparison error](../SquarePacking/WastedSpace/SharpWaste/Spans/StripTransfer.lean#L66) includes the exceptional area. At the other end the approximation from above holds everywhere. The [two signs together](../SquarePacking/WastedSpace/SharpWaste/Spans/JumpBudget.lean#L34) charge half the return variation, up to errors. Using a separate return budget for each sign would lose the factor of two.

**Taking the limit.** The [energy estimate](../SquarePacking/WastedSpace/SharpWaste/Spans/EnergyBudget.lean#L38) combines the three cases. For fixed tolerances, divide by the scale of each term and let $x$ grow. Then let the shift fraction tend to zero. The [errors are uniform](../SquarePacking/WastedSpace/SharpWaste/Spans/ScaleLimit.lean#L29) over a bounded range of the three charges, so the charges themselves need not converge. This proves the [two span tests in each direction](../SquarePacking/WastedSpace/SharpWaste/Spans/AllSpans.lean#L83).

Writing $b=B_v/2$ in the limiting calculation, the [two spans](../SquarePacking/WastedSpace/SharpWaste/Spans/TwoSpans.lean#L64) together force the directional cost to satisfy

```math
B_v+T_h+N_v\ge C_r(b)=2b+\frac{16\sqrt{2}(1-r)}{b^{3/2}},\qquad b>0.
```

The [unique minimum](../SquarePacking/WastedSpace/SharpWaste/Spans/Minimum.lean#L54) occurs at $b=(12\sqrt{2}(1-r))^{2/5}$. At that optimizer the minimum equals the four-orientation upper coefficient $F(r)=10b/3$. At $r=1/2$, Lean [bounds this number](../SquarePacking/WastedSpace/SharpWaste/Spans/Minimum.lean#L75) between $7.84052681683115$ and $7.84052681683116$.

The [finite version](../SquarePacking/WastedSpace/SharpWaste/Spans/Balance.lean#L79) uses $b=B_v/2+\varepsilon$ for $\varepsilon>0$, so it also handles $B_v=0$. If both directional tests hold and the six normalized charges sum to at most $2E/L^{3/5}+\varepsilon$, then

```math
\frac{E}{L^{3/5}}\ge F(r)-\frac{7}{2}\varepsilon.
```

Apply the same calculation to the other direction and let $\varepsilon$ tend to zero. This proves the [sharp asymptotics](../SquarePacking/WastedSpace.lean#L105). The compactness arguments give no numerical threshold for the board size at a prescribed error. The proof applies to fixed $r$ in the open interval. At either integer endpoint the grid has zero waste.

#### Equality with three orientations

The [proof of the strict gap](orientations.md#three-orientation-gap) starts by assuming for a contradiction that along a sequence $k\to\infty$, packings with at most three orientations have $E/L^{3/5}\to F(r)$ for fixed $0<r<1$. Put $a=3F(r)/10$. By the [population bounds](orientations.md#counts-with-two-or-three-orientations), only the largest inclination is of order $L^{-1/5}$. This lets us [test the peak and the return separately](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Boards.lean#L103) on the same windows.

For the vertical direction, take subsequential limits of the following four quantities.

```math
b=\frac{B_v}{2a},\qquad t=\frac{3T_h}{2a},\qquad
n=\frac{3N_v}{2a},\qquad s=\frac{L^{1/5}\alpha_{\max}}{\sqrt{2a}}.
```

The two tests give $b^2t\ge s$ and $bsn\ge1$. Hence $b^3tn\ge1$, so the arithmetic–geometric mean inequality gives $3b+t+n\ge5$. The same holds horizontally. The shared budget allows at most $10$ in total, forcing [equality in both directions](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Coefficients.lean#L85). Thus $b=t=n=1$, and the two tests force $s=1$.

Lean [controls all six terms at once](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/Charges.lean#L66) for the selected windows. In each direction $B$ approaches $2a$ and both $T$ and $N$ approach $2a/3$. This fixes the leading constant for the largest inclination.

To recover the middle inclination, discard the heights where nearby holes could distort the smoothed angle. The two tests still hold with the cap $B/2$ reduced, up to a vanishing error, to [an inclination of an actual tile](../SquarePacking/WastedSpace/SharpWaste/ThreeAngles/SampleCap.lean#L44) scaled by $L^{2/5}$. Equality forces this cap to approach $a$ as well. On that scale the smallest inclination tends to zero and the largest diverges, so [only the middle inclination can realize the cap](orientations.md#three-tilt-limits).

#### How a single interval emerges

Under the same three-orientation hypothesis, the [middle inclination concentrates on one interval](orientations.md#principal-intervals) along a typical row or column. Measure heights in units of $L^{-2/5}$. If the profile on a line stayed below $a$ by a fixed amount, its [return test](../SquarePacking/WastedSpace/SharpWaste/Typical/Visit.lean#L39) would need more than the available return variation. Hence almost every profile reaches close to $a$. The mean variation budget then leaves [little room for excess](../SquarePacking/WastedSpace/SharpWaste/Typical/Lines.lean#L30) on any set of lines.

A rise from zero to $a$ and a fall back to zero already cost $2a$ in variation. A [deep dip between two visits](../SquarePacking/WastedSpace/SharpWaste/Spans/PrincipalInterval.lean#L51) would cost extra. This keeps the profile close to $a$ between its first and last high visits. Outside that interval, the [gap between the three inclinations](../SquarePacking/WastedSpace/SharpWaste/Typical/Band.lean#L53) forces either a small tilt or a detectable error in the approximation. The return test also bounds the line energy from above. Its limit $2(1-r)$, divided by the squared height $a^2 L^{-4/5}$, gives the [predicted length](../SquarePacking/WastedSpace/SharpWaste/Typical/Fit.lean#L47).

### Just above an integer

<a id="adding-squares-to-a-grid"></a><a id="the-uniform-additive-gap"></a>
For large $k$ and $0<r\le1/2$, [Gerko’s Theorem 3(a)](https://hexagonmath.org/pdf/2611.01452v1#page=2) gives $W(k+r)\asymp\min\lbrace kr,k^{3/5}\rbrace$. The [Lean proof](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) covers both unrestricted packings and packings with at most three orientations. The terms balance at $r=k^{-2/5}$, the scale of the side increase needed for the [first extra tile](adding-squares.md#the-first-extra-square). This transition also determines the [gap above the area bound](adding-squares.md#the-uniform-additive-gap).

**When the grid still wins.** If $r>0$ and $r=o(k^{-2/5})$, the [exact grid count](../SquarePacking/WastedSpace/GridThreshold.lean#L62) gives $W(k+r)=2kr+r^2$ for all sufficiently large $k$. In particular, even when $kr\to\infty$, the ratio $W(k+r)/((k+r)r)$ tends to $2$. This answers [Gerko’s question about the limit](../papers/one-more-square-above-a-grid.pdf#page=2).

**On the [critical scale](../papers/the-first-extra-square-and-the-waste-transition.pdf#page=2).** Let $r=r_k\ge0$ with $rk^{2/5}\to c<\infty$ and put $A=\frac{10}{3}3^{2/5}$. The [transition theorem](../SquarePacking/WastedSpace/Transition.lean#L70) gives the same limit for unrestricted packings and for packings with at most four orientations.

```math
\lim_{k\to\infty}\frac{W(k+r)}{k^{3/5}}
= \lim_{k\to\infty}\frac{W^{(4)}(k+r)}{k^{3/5}}
= 2\min(c,A).
```

The grid leaves $2kr+r^2$ uncovered, so its leading coefficient is $2c$. The [four-orientation construction](../SquarePacking/WastedSpace/Transition/Upper.lean#L37) gives the competing coefficient $2A$. At $c=A$ the two agree. Above $A$ an optimal packing gains order $k^{3/5}$ tiles over the grid.

**Beyond the critical scale.** If $r\to0$ and $rk^{2/5}\to\infty$, [both limits](../SquarePacking/WastedSpace/Transition.lean#L115) are $2A$. This covers, for example, $r=k^{-1/3}$. It also gives the [sharp gap above the area bound](adding-squares.md#the-sharp-coefficient-for-sublinear-counts) for every positive $m=o(k)$.

**Exact optimality below the crossover.** When $c<A$, the [maximum count](../SquarePacking/WastedSpace/Transition.lean#L91) is eventually $k^2$ and $W(k+r)=2kr+r^2$. This holds [uniformly](../SquarePacking/WastedSpace/Transition.lean#L80) for $0\le r\le b k^{-2/5}$ at every fixed $0<b<A$. The [first extra square](adding-squares.md#the-first-extra-square) therefore requires a side increase asymptotic to $A k^{-2/5}$. The exact count at $r=A k^{-2/5}$ remains open.

**How many lines must tilt?** Call a row or column *wrapped* if the integral of squared inclination along it is at least one. Measure inclination in radians from the nearest axis and assign zero in the holes. Write $p_h,p_v$ for the fractions of wrapped rows and columns. Any packing of $n$ squares at this scale satisfies

```math
n-k^2\le kr(p_h+p_v)+r^2+o(k^{3/5}).
```

The [bound on extra tiles](../SquarePacking/WastedSpace/Transition/ClearedSlits.lean#L82) comes from counting holes in the narrow strips left by the grid. Counting the two strip families together avoids charging a hole twice. A gain of order $k^{3/5}$ therefore forces $p_h+p_v$ to stay bounded away from zero.

**Why a mixture cannot improve the limit.** Each unwrapped line contributes to the slit estimate. Wrapped lines instead force changes in tilt. The [joint estimate](../SquarePacking/WastedSpace/Transition/GeometricSelection.lean#L95) pays for these changes in both directions from the remaining holes, up to a negligible error. With $c_k=rk^{2/5}$, the [resulting lower bound](../SquarePacking/WastedSpace/Transition/Criterion.lean#L48) for a packing with $n>k^2$ is

```math
\frac{(k+r)^2-n}{k^{3/5}}
\ge c_k(2-p_h-p_v)+A(p_h^{3/5}+p_v^{3/5})-o(1).
```

Since $p^{3/5}\ge p$ on $[0,1]$, each direction costs at least $\min(c_k,A)$ up to the error. Packings with $n\le k^2$ already leave at least the grid waste.

**Why the coefficient stays at $2A$.** Suppose $r\to0$, $rk^{2/5}\to\infty$ and the packing wastes only $O(k^{3/5})$. A line with too little tilt to wrap must account for the shift $r$ through holes or an error in the phase estimate. [Capping the error at $r$](../SquarePacking/WastedSpace/Transition/UnwrappedBound.lean#L22) before summing gives an unwrapped fraction of order at most $1/(rk^{2/5})+k^{-1/15}$. Thus [both wrapped fractions tend to one](../SquarePacking/WastedSpace/Transition/FullFraction.lean#L22). The [angular estimate alone](../SquarePacking/WastedSpace/Transition/Beyond.lean#L41) now gives the full coefficient $A$ in each direction.

**From waste to the exact count.** For $c<A$, a packing attaining the grid’s leading cost has only $o(k^{3/5})$ uncovered area [outside the periodic slits](../SquarePacking/WastedSpace/Transition/Stability.lean#L66). Fitting one extra tile would force [a positive multiple of $k^{3/5}$](../SquarePacking/WastedSpace/Transition/ExactGrid.lean#L23) of uncovered area there. This contradiction rules out gains too small to detect in the waste limit.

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

Put $k=\lfloor x\rfloor$. For **$6\le k\le20$ or $k\ge610$**, every packing with more than $k^2$ tiles wastes strictly more than five units of area. This gives two endpoints.

```math
W(x)\le5\quad\Longleftrightarrow\quad x\le\sqrt{k^2+5},
\qquad
x\le\sqrt{k^2+6}\quad\Longrightarrow\quad P(x)=k^2.
```

The grid leaves $x^2-k^2$ units empty. Whenever $W(x)\le5$, no extra tile fits, so the grid realizes that minimum. This proves the equivalence.

**Why does the grid stay optimal for one more unit of area?** Even one extra tile would leave at most $x^2-(k^2+1)\le5$ units empty. Thus the second endpoint is included, with $W(\sqrt{k^2+6})=6$. The grid could stay optimal farther. [Proof and corollary](../papers/five-units-above-the-area-bound.pdf)

The strict waste bound comes from three arguments.

- For $6\le k\le9$ the [original grid comparison](../papers/how-little-can-half-a-unit-cost.pdf#page=7) checks $k^2<n\le(k+1)^2-5$. The last count requires side $k+1$. At each earlier count a lower bound $L_n$ for $s(n)$ gives $L_n^2-n>5$. The closest case is $n=65$, where $8.366602^2-65=5.000029026404$.
- For $10\le k\le20$ and $k^2<n\le(k+1)^2-7$, [de Winter’s T-454 and predecessors](https://squaremath.org/result/t-454.html) give a correction of at least $49/8>5$. [Six deletions](finite-square-packing.md#six-deletions-from-a-square-grid) rule out the last six counts below side $k+1$.
- For $k\ge610$ the [strict five-unit estimate](finite-square-packing.md#five-units-above-the-area-bound) handles every count above $k^2$.

**Inputs.** The [grid argument](../papers/how-little-can-half-a-unit-cost.pdf#page=7) uses [twelve local certificates](../SquarePacking/Finite/Endpoints.lean#L50) and [32 cited side bounds](../verification/external/square-packing/data/survey.csv) from the [original survey](../verification/external/square-packing/PROVENANCE.md). The [finite catalogue](finite-square-packing.md#results-by-count) records later improvements for 43, 58, 75 and 94 tiles. The [original fifteen measures](finite-square-packing.md#fifteen-strict-side-bounds) also include 104, 105 and 127. [All 47 inputs](../verification/external/square-packing/inputs.txt)

## Approaching an integer from below

At every integer $k$ the grid has zero waste. From the left the waste tends to the [first deletion count that permits compression](grid-deficiency.md#the-jump-in-wasted-space), $D(k)=c^\ast(k)+1$. The following bound holds over the **entire half-interval**, with one absolute constant $c>0$ for all sufficiently large $k$.

```math
W(k-\delta)\ge c k^{3/8},\qquad 0<\delta\le\tfrac12.
```

A horizontal section of width $k-\delta$ can contain at most $k-1$ central chords of unit tiles. This leaves at least $1-\delta\ge\tfrac12$ to account for on each tested line. Measuring waste in the actual container preserves this half-unit even when $\delta$ depends on $k$. The proof also gives $W(a,b)\gtrsim\max\lbrace b^{3/8},b/a\rbrace$ for integer heights $b$ sufficiently large and widths $a\ge1$ within half a unit strictly below an integer. [Square and rectangle bounds](../SquarePacking/WastedSpace/BelowInteger.lean#L126) · [Phase estimate on real sections](../SquarePacking/Transport/RealSectionDefect.lean)

<a id="strict-compression"></a><a id="noninteger-optima"></a>
For a packing of $N$ tiles at side $k-\delta$, the deletion count in [strict compression](orientations.md#strict-compression) splits as $k^2-N=E+2k\delta-\delta^2$. Here $E$ is the waste in the smaller square and $2k\delta-\delta^2$ is the area removed. The distinction also enters the [two-orientation criterion for exact optima](orientations.md#noninteger-optima).

<a id="a-relative-upper-bound"></a>

### Relative waste near the next integer

Write $L=k+r$ with $0\le r<1$ and put $\Delta=1-r$. The offset $r$ can vary with $k$. If $\Delta k^{3/7}\to\infty$, the [relative waste theorem](../SquarePacking/WastedSpace/BelowInteger/Relative.lean#L43) gives

```math
W(k+r)=(1+o(1))\min\left\lbrace 2kr+r^2,\; F(r)k^{3/5}\right\rbrace,
\qquad F(r)=\frac{10}{3}(12\sqrt{2}\,\Delta)^{2/5}.
```

The grid term stays exact. For any fixed $\varepsilon>0$, multiplying only the second term inside the minimum by $1-\varepsilon$ gives an eventual [lower bound](../SquarePacking/WastedSpace/BelowInteger/Relative.lean#L26), and multiplying it by $1+\varepsilon$ gives an eventual [upper bound](../SquarePacking/WastedSpace/BelowInteger/Upper.lean#L114). This includes $r=0$, where both bounds vanish.

For example, with $\Delta=k^{-1/3}$ the leading term is $\frac{10}{3}(12\sqrt{2})^{2/5}k^{7/15}$. The $\sqrt L$ error in the earlier [four-orientation estimate](../papers/a-four-orientation-upper-bound-for-square-packing.pdf#page=9) is larger than this entire term.

**Why the lower coefficient survives.** Every packing [beating the grid count](../SquarePacking/WastedSpace/BelowInteger/Extra.lean#L97) pays the angular cost to relative precision. Up to $r=1/2$ this follows from the [additive estimate](../SquarePacking/WastedSpace/Row/Uniform.lean#L21) since $F(r)\ge F(1/2)$. For $r\ge1/2$, put $Q=2\Delta$ and write $L=Qx^{30}$. The [change of scale](../SquarePacking/WastedSpace/BelowInteger/ScaleIdentity.lean#L26) gives

```math
Qx^9=(QL^{3/7})^{7/10},\qquad
F(1/2)\,Qx^{18}=F(r)L^{3/5}.
```

The [energy required on a line](#how-much-tilt-must-a-straight-line-see) is now proportional to $Q$. The [same heights](../SquarePacking/WastedSpace/BelowInteger/ComparisonPairs.lean#L26) work for both shifts and both flatness tests, retaining at least $(1-10\sigma)Q$ in squared tilt for arbitrarily small fixed $\sigma>0$. The two directions [share the cost](../SquarePacking/WastedSpace/BelowInteger/Contacts.lean#L26) of the uncovered area. Dividing by $Q$ reduces [each span](../SquarePacking/WastedSpace/BelowInteger/SpanEnergy.lean#L23) to the half-integer test, giving the [lower coefficient](../SquarePacking/WastedSpace/BelowInteger/AllSpans.lean#L28) on the scale $Qx^{18}$.

**How the upper bound is attained.** The construction leaves an integer grid in the corner and fills [two bands](../SquarePacking/WastedSpace/BelowInteger/Construction.lean#L48) with tilted stacks. Each band has two ends. At each end a chain of [blocks](../SquarePacking/WastedSpace/BelowInteger/Block.lean#L40) combines upright tiles with tiles that lean against the stacks. Each block adjusts its tilt slightly. The [last block](../SquarePacking/WastedSpace/BelowInteger/BlockStep.lean#L77) can stop early, and [both margins](../SquarePacking/WastedSpace/BelowInteger/EndLimit.lean#L86) cost a vanishing fraction of the leading waste. This flexibility lets us round the stack count independently in each band.

**Where does $3/7$ come from?** Set $t=(12\sqrt{2}\Delta/L)^{1/10}$ and give the stacks slope $t^4$. The rounding estimates need $t^3/\Delta\to0$. Raising this ratio to the tenth power gives $(12\sqrt{2})^3/(\Delta^7 L^3)$, which explains the condition on $\Delta$. In units of $Lt^4$, the two stacks cost at most $2+o(1)$ together and the four ends cost at most $4/3+o(1)$ together. This recovers the [factor $10/3$](../SquarePacking/WastedSpace/BelowInteger/Upper.lean#L32).

The number of orientations may grow with $k$. The [inverse theorem for prescribed counts](adding-squares.md#relative-error-near-the-next-grid) uses both bounds. The theorem leaves open the boundary scale $\Delta\asymp k^{-3/7}$.

### Estimates under review

For $0<\delta\le1/2$, the proposed order for $W(k-\delta)$ over the full range is

```math
G(k,\delta)=\max\left\lbrace k^{3/8},\;k^{6/11}\delta^{3/11},\;k^{3/5}\delta^{2/5}\right\rbrace.
```

| Setting | Lower bound proved throughout | Proposed order in the working draft |
| --- | --- | --- |
| Square of side $k-\delta$ | $W(k-\delta)\gtrsim k^{3/8}$ | $G(k,\delta)$ |
| Area excess $s(n)^2-n$ for $n=k^2-m$, $1\le m\le k$ | $\min(m,c k^{3/8})$ for an absolute $c>0$ | $\min(m,\max(k^{3/8},(km)^{3/11},k^{1/5}m^{2/5}))$ |
| Rectangle of large integer height $b$ and width $1\le a=k-\delta\le b$ | $W(a,b)\gtrsim\max(b^{3/8},b/a)$ | $\max(G(b,\delta),b/a,b\sqrt{\delta/a})$ |

The three terms in $G$ exchange dominance at $\delta=k^{-5/8}$ and $\delta=k^{-3/7}$. The argument for the full profile uses a signed periodic test, a diagonal Fourier estimate on selected strips and a construction under sloping roofs. Lean proves the middle column. The full profiles in the last column remain under review. The [prescribed-count bound](../SquarePacking/WastedSpace/BelowInteger.lean#L192) also covers $m=0$.

**Which parts are settled?** For $\delta k^{3/7}\to\infty$, the [relative waste law](#relative-waste-near-the-next-integer) gives the third term of $G$ with its sharp coefficient. Take the grid side to be $k-1$ and the offset to be $1-\delta$. For $m/k^{4/7}\to\infty$, multiplying the [side correction](adding-squares.md#relative-error-near-the-next-grid) by $s(n)+\sqrt n\sim 2k$ likewise gives the $k^{1/5}m^{2/5}$ term for area excess. Both arguments require the indicated ratios to diverge.

For example, at $m=\lfloor\sqrt k\rfloor$ the proposed order for prescribed counts would give $s(n)-\sqrt n\asymp k^{-13/22}$. The left limit in the rectangle prediction would give a deletion cost of order $\max(b^{3/8},b/k)$ to narrow a $k\times b$ grid while keeping the height $b$ fixed, for $2\le k\le b$.

## Open questions

- Can one give an explicit error bound for the approach of $W(k+1/2)/k^{3/5}$ to its limit?
- What is the size of the [strict gap for three orientations](orientations.md#three-orientation-gap) as a function of $r$?
- How far below an integer does the waste stay of order $k^{3/8}$? The proposed profile predicts a transition at a shortfall of order $k^{-5/8}$.

## Verification

| Claim | Proof and inputs |
| --- | --- |
| Half-integer order | **Lean** · [Lower bound](../SquarePacking/WastedSpace.lean#L35) · [Three-orientation construction](../SquarePacking/WastedSpace/Orientations.lean#L135) · [Both bounds together](../SquarePacking/WastedSpace.lean#L81) |
| Upper coefficient throughout each interval | **Lean** · [Fixed fractional part](../SquarePacking/WastedSpace/FourAngles/Uniform.lean#L52) · [Uniform bound through both endpoints](../SquarePacking/WastedSpace/FourAngles/Envelope.lean#L67) |
| Energy on straight lines | **Lean** · [Capped tile inclinations](../SquarePacking/WastedSpace/SharpWaste/LineEnergy.lean#L110) · [Smoothed signed field](../SquarePacking/WastedSpace/SharpWaste.lean#L76) · [Two-scale estimate](../SquarePacking/WastedSpace/SharpWaste/SignedLines.lean#L24) |
| Local agreement of tile angles | **Lean** · [Angular distance](../SquarePacking/WastedSpace/SharpWaste/AngleBranch.lean#L25) · [Two local moments](../SquarePacking/WastedSpace/SharpWaste/LocalAngle.lean#L25) · [Exceptional centers for finite packings](../SquarePacking/WastedSpace/SharpWaste/Centers.lean#L50) |
| Rotated phase profiles | **Lean** · [Variation on each line](../SquarePacking/WastedSpace/SharpWaste/AxialPhase.lean#L104) · [Integrated variation and line averages](../SquarePacking/WastedSpace/SharpWaste/RotatedProfiles.lean#L72) · [Transfer to horizontal sections](../SquarePacking/WastedSpace/SharpWaste/AffineTransfer.lean#L27) |
| Affine phase on a square and its rows | **Lean** · [Diagonal test](../SquarePacking/WastedSpace/SharpWaste/DiagonalBound.lean#L51) · [Unit constant](../SquarePacking/WastedSpace/SharpWaste/ConstantProfile.lean#L97) · [Local estimate](../SquarePacking/WastedSpace/SharpWaste/AffineEstimate.lean#L28) · [Finite packing and exceptional area](../SquarePacking/WastedSpace/SharpWaste/PackingAffine.lean#L67) |
| Tilt bands and moments | **Lean** · [Band energy](../SquarePacking/WastedSpace/SharpWaste/BandBound.lean#L45) · [Smoothed fields](../SquarePacking/WastedSpace/SharpWaste/TiltBudget.lean#L61) |
| Column shifts and pairs of rows | **Lean** · [At vertically flat centers](../SquarePacking/WastedSpace/SharpWaste/ColumnRatio.lean#L38) · [Pairs with controlled marginals and transport](../SquarePacking/WastedSpace/SharpWaste/PackingPairs.lean#L26) |
| Moving windows | **Lean** · [Tilt from one section](../SquarePacking/WastedSpace/SharpWaste/WindowTilt.lean#L25) · [Local phase error](../SquarePacking/WastedSpace/SharpWaste/WindowResidual.lean#L57) · [Propagation](../SquarePacking/WastedSpace/SharpWaste/PackingWindow.lean#L25) · [Restarts](../SquarePacking/WastedSpace/SharpWaste/PackingRestart.lean#L38) |
| Common variation budget | **Lean** · [Slab selection](../SquarePacking/WastedSpace/SharpWaste/Charging/WindowSlabs.lean#L29) · [Smooth variation](../SquarePacking/WastedSpace/SharpWaste/Charging/SmoothPrice.lean#L74) · [Both directions](../SquarePacking/WastedSpace/SharpWaste/Charging/CommonCharge.lean#L56) · [Selected windows and limits](../SquarePacking/WastedSpace/SharpWaste/Charging/Stage.lean#L24) |
| [Sharp coefficient at fixed fractional part](#where-does-the-sharp-coefficient-come-from) | **Lean** · [Both directions](../SquarePacking/WastedSpace/SharpWaste/Spans/AllSpans.lean#L83) · [Asymptotics](../SquarePacking/WastedSpace.lean#L105) · [Half-integer limit](../SquarePacking/WastedSpace.lean#L136) · [Numerical enclosure](../SquarePacking/WastedSpace/SharpWaste/Spans/Minimum.lean#L75) |
| All rectangles and fixed fractional parts | **Lean** · [Rectangle and square lower bounds](../SquarePacking/WastedSpace.lean#L22) · [Fixed fraction](../SquarePacking/WastedSpace.lean#L68) · [General upper bound](../SquarePacking/WastedSpace/Orientations.lean#L154) · [Sharp order away from integers](../SquarePacking/WastedSpace/Orientations.lean#L160) |
| Near integers | **Lean** · [Above](../SquarePacking/WastedSpace/AboveGridWaste.lean#L89) · [Exact grid count](../SquarePacking/WastedSpace/GridThreshold.lean#L62) · [Below](../SquarePacking/WastedSpace/BelowInteger.lean#L126) · [Rectangle height](../SquarePacking/WastedSpace/BelowInteger.lean#L107) and [aspect ratio](../SquarePacking/WastedSpace/BelowInteger.lean#L149) · [Prescribed counts](../SquarePacking/WastedSpace/BelowInteger.lean#L192). The [full proposed profile](#estimates-under-review) remains under review. |
| Relative waste near the next integer | **Lean** · [Finite packing](../SquarePacking/WastedSpace/BelowInteger/Construction.lean#L84) · [Four span tests](../SquarePacking/WastedSpace/BelowInteger/AllSpans.lean#L28) · [Matching bounds](../SquarePacking/WastedSpace/BelowInteger/Relative.lean#L43) |
| Whole row and all limiting values | **Lean** · [Uniform waste](../SquarePacking/WastedSpace/Row.lean#L20) · [Moving fraction](../SquarePacking/WastedSpace/Row.lean#L29) · [Unrestricted envelope](../SquarePacking/WastedSpace/Row.lean#L79) · [Four orientations](../SquarePacking/WastedSpace/Row.lean#L87) |
| Critical scale above an integer | **Lean** · [Finite scaled shift](../SquarePacking/WastedSpace/Transition.lean#L70) · [Diverging scaled shift](../SquarePacking/WastedSpace/Transition.lean#L115) · [Uniform exact interval](../SquarePacking/WastedSpace/Transition.lean#L80) · [First extra square](../SquarePacking/WastedSpace/Transition.lean#L102) · [Slit estimate](../SquarePacking/WastedSpace/Transition/ClearedSlits.lean#L22) · [Joint angular bound](../SquarePacking/WastedSpace/Transition/AngularBoard.lean#L57) |
| Sharp minimum $25/4$ | **Lean + computation** · [Measure bound](../SquarePacking/Finite/Measure.lean#L69) · [Uniform inequality](../SquarePacking/Finite/HalfIntegers.lean#L35) · [Equality](../SquarePacking/Finite/HalfIntegers.lean#L54) · [Minimum](../SquarePacking/Finite/HalfIntegers.lean#L68) · [Six boards and periodic coverage](../verification/external/square-packing/README.md) |
| Rectangles and the extra $1/(84L)$ | **Lean + computation** · [Parity bounds](../SquarePacking/Finite/Rectangles.lean#L40) · [Fine field](../SquarePacking/Finite/Rectangles.lean#L50) · [Wall shifts](../SquarePacking/Finite/FineGrid/Windows.lean#L135) · [Enlargement](../SquarePacking/Finite/Envelope.lean#L72) · [Local coverage checks](verification.md#finite-squares-and-half-integer-rectangles) |
| Grid endpoints for $6\le x<21$ | **Lean + computation** and cited bounds · [Extra tiles](../SquarePacking/Finite/GridIntervals.lean#L28) · [Both endpoints](../SquarePacking/Finite/GridIntervals.lean#L63) · [Finite and cited inputs](verification.md#five-units-above-the-area-bound) |
| Grid endpoints for $x\ge610$ | **Partial Lean + computation** · [Both endpoints](../SquarePacking/Finite/GridIntervals.lean#L87) · [Geometry, weighted tests and cited estimates](verification.md#five-units-above-the-area-bound) |

### The paper and the Lean proof

The [earlier paper on the order of half-integer waste](../papers/the-cost-of-half-a-unit-in-square-packing.pdf#page=10) integrates the phase error over a strip. Lean bounds the [flux across tile edges](../SquarePacking/Transport/PhaseEdgeFlux.lean#L36) separately and obtains [phase predictions](../SquarePacking/Transport/RealPrediction.lean#L197) from the regularized fields of the [earlier proof](https://github.com/Hakkush-07/square-packing/tree/e12e5458523741d8fd8258ff3e1179d971898f19). That proof used Fejér kernels and four copies of the packing. The current proof uses one diagonal mode on any real rectangle.

[Exterior grids](../SquarePacking/Geometry/RealExteriorGrid.lean) · [Boundary estimate](../SquarePacking/WastedSpace/BoundaryCost.lean#L23) · [Tile response](../SquarePacking/Fourier/RotatedFrequency.lean#L183) · [Diagonal moment](../SquarePacking/Fourier/DiagonalMoment.lean#L51) · [Transverse interaction](../SquarePacking/Transport/JointFlow.lean#L109) · [Energy estimate](../SquarePacking/Fourier/DiagonalRigidity.lean#L61) · [Choice of scale](../SquarePacking/Fourier/DiagonalRigidity.lean#L102)

[LaTeX source](../papers/the-cost-of-half-a-unit-in-square-packing.tex) · [Lean library](lean.md) · [Build the proofs](verification.md#lean-proofs) · [Run the finite checks](verification.md#finite-squares-and-half-integer-rectangles)
