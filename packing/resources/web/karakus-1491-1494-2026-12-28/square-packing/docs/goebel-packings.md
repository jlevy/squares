# Smaller squares for Göbel packings

[Square packing](square-packing.md) · [Notation](notation.md) · [Local obstruction](square-packing.md#local-optimality-of-staircase-packings) · [Orientations and tilt](orientations.md) · [Paper](../papers/smaller-squares-for-goebel-packings.pdf) · [Verification](#verification)

Göbel packings use unit squares in two orientations. The pale blue squares are parallel to the walls. Each gold **diamond** is a unit square turned through $45^\circ$. All four examples below use the same scale.

![Six diamonds in a standard strip of 38 tiles, seven in a longer strip of 39, a four-by-four diamond block in a staircase packing of 40, and the same packing extended to 53 tiles.](assets/goebel-families.svg)

* **Standard strip (38).** Two staircases face each other across a diagonal row of six diamonds. Each staircase has rows of 5, 4, 3, 2 and 1 upright squares. Two more upright squares fill the other corners.
* **Longer strip (39).** Keep the same two staircases and corner squares, then enlarge the container just enough to fit a seventh diamond in the row.
* **Four staircases (40).** In a Göbel square, a staircase fills each corner. Here the four staircases surround a $4\times4$ block of diamonds, giving $4(3+2+1)+16=40$ tiles.
* **Upright extension (53).** Increase the side by one. The green row across the top adds seven squares and the column on the right adds six more. Any of the three families can be extended repeatedly.

Notice that **40 squares fit in a smaller container than the longer strip uses for 39**. The staircase has side $4+2\sqrt2$, while the longer strip has side $2+7/\sqrt2$. Removing any one square from the staircase gives a strictly better packing of 39.

## When can these packings be improved?

**Every Göbel staircase, standard Göbel strip and longer Göbel strip with more than 586 tiles admits a strictly smaller packing.** This includes any number of upright extensions. Above 1,311 tiles an upright grid and a single other tilt suffice for all three families.

| Family | Unrestricted orientations | At most three | At most two |
| --- | ---: | ---: | ---: |
| Four staircases | $N>362$ | $N>1309$ | $N>1309$ |
| Standard strip | $N>586$ | $N>1037$ | $N>1311$ |
| Longer strip | All counts | $N>582$ | $N>1309$ |

These are sufficient cutoffs. Without extensions, four staircases admit a strict improvement for $N>265$. Three orientations suffice for an unextended longer strip when $N>202$ and for four staircases with at least one extension when $N>1300$.

At 688, a [smaller packing exists](#changing-the-outer-layer), yet retaining 108 boundary positions of the staircase limits any smaller board to at most 672 tiles.

An unextended staircase can [resist local compression](square-packing.md#local-optimality-of-staircase-packings) even as the gap between its side and the optimum [tends to half a unit](#the-half-unit-saving).

The tilted bands used for large packings also give [upper bounds for every tile count](#bounds-for-every-tile-count), including counts outside the Göbel families.

## Selected constructions

Each board fills its own frame. The numbers above it give its side. Gold marks diamonds in the original packings.

### 1,309 squares in four rectangles

![Göbel's 25 by 25 diamond block and a smaller packing in which two blocks of 237 and 307 tiles meet two upright grids.](assets/goebel-1309.svg)

The four-staircase packing with $a=18$ and $b=25$ uses a central block of 625 diamonds. The replacement gives

```math
s(1309)\le36.651401<19+25/\sqrt2\approx36.67766953.
```

Here the colours on the right distinguish two blocks and two upright grids. Write $f=0.651401$. The two blocks gain six and seven squares over their respective integer grids.

| Part | Width | Height | Tiles |
| --- | ---: | ---: | ---: |
| A, upper left | $21+f$ | $11+f$ | 237 |
| B, lower right | $12+f$ | $25+f$ | 307 |
| Lower left grid | 24 | 25 | 600 |
| Upper right grid | 15 | 11 | 165 |

Both blocks derive from a [972-square layout](../verification/external/goebel/README.md#sources-and-licenses). Extending the sloping band in A by four columns adds 34 squares. Adding 36 upright squares brings the gain to 70, while the corresponding integer grid grows by 69. After adjusting the contacts and reflecting the result, B gains the extra tile that makes the construction work.

The 1,309-square certificate uses 227 distinct orientations, including very small variations in tilt. The one-tilt constructions use a different method. Upright extensions give the full sequence

```math
s(m^2+13)\le m+0.651401\qquad(m\ge36).
```

[Paper and diagram](../papers/smaller-squares-for-goebel-packings.pdf#page=2) · [Exact coordinates](../verification/external/goebel/data/packing.csv) · [Lean assembly](../SquarePacking/Finite/Goebel/Composition.lean) · [Block and vertex checks](../verification/external/goebel/unit_squares.py)

### 1,544 squares with one tilt

![A central 28 by 28 block of diamonds replaced by a 29 by 29 upright grid and two bands with the same tilt.](assets/goebel-1544.svg)

In the remaining figures pale blue marks upright tiles and the other colours distinguish tilts modulo a quarter turn. The side falls from $20+14\sqrt2$ to **39.76389521**. Each band has 25 stacks, with heights 8, 9 and then 11 for the remaining 23. Copying one band by a quarter turn preserves its tile orientation. Thirteen upright columns fill the join. Counting the grid, the two bands and the join gives

```math
29^2+2(270+17)+129=1544.
```

The [worked construction](../papers/smaller-squares-for-goebel-packings.pdf#page=3) specifies all 74 rectangles. The [checker](../verification/external/goebel/verify.py) reconstructs them from that recipe. An upright extension would give 1,623 tiles. A separate layout fits **1,624** at the same increased side of 40.76389521.

### 1,102 squares in place of a strip

![A diagonal strip of 44 diamonds and a smaller packing with an upright core and two bands of different heights.](assets/goebel-1102.svg)

The first standard strip covered by the three-orientation bound has side $33+1/\sqrt2$. The replacement uses a $22\times27$ upright core and has side **33.69959631**.

## Bounds for standard strips

Let $s^{(j)}(N)$ denote the minimum side for $N$ squares when at most $j$ orientations are allowed. For the standard strip at side $m+1/\sqrt2$ the count is

```math
N_m=m^2-m+3+\lfloor(m-2)\sqrt2\rfloor.
```

| Integer part | Upper bound | Orientations allowed |
| ---: | --- | ---: |
| $m\ge33$ | $s^{(3)}(N_m)\le m+0.702259$ | 3 |
| $m\ge37$ | $s^{(2)}(N_m)\le m+0.702259$ | 2 |
| $m\ge52$ | $s^{(2)}(N_m)\le m+2/3$ | 2 |
| $m\ge61$ | $s^{(2)}(N_m)\le m+13/20$ | 2 |

At side $m+x$ the **excess** is $N-m^2$. An upright extension adds $2m+1$ tiles and preserves the excess. For standard strips, increasing $m$ by one raises $\lfloor(m-2)\sqrt2\rfloor$ by at least one. The excess $N_m-m^2$ therefore never decreases. At the same side $m+1/\sqrt2$, a strip extended from $k$ has

```math
N_k+(m^2-k^2)\le N_m\qquad(2\le k\le m).
```

So a replacement for the strip at $m$ also works for every earlier strip extended to $m$. The three count cutoffs come from $N_{24}=586$, $N_{32}=1037$ and $N_{36}=1311$.

For $m\ge100$ the proof averages over a translation of tilted stacks in the two bands around an upright grid. The stacks shorten near the ends. For the last row it suffices to make the mean count strictly greater than $N_m-1$, since every actual count is an integer.

[Extension inequality](../SquarePacking/Finite/Goebel/Families.lean#L200) · [Bound from 100 onward](../SquarePacking/Finite/Goebel/Comparison.lean#L52) · [All four bounds](../SquarePacking/Finite/Goebel/Strips.lean#L41) · [Count cutoffs](../SquarePacking/Finite/Goebel/Strips.lean#L92)

## Bounds for every tile count

Put $X=\sqrt N$ and $d=\lfloor X\rfloor+1-X$, the distance from the area bound to the next larger integer. For every integer $N\ge1$,

```math
s(N)\le s^{(2)}(N)\le X+\min\left\lbrace d,\,3\left(\frac{d}{2X}\right)^{1/3}\right\rbrace
\le X+\frac{3}{(2X)^{1/3}}.
```

**One freely chosen tilt and the upright direction suffice.** Use a grid at integer $X$. Otherwise set $t=(2X/d)^{1/3}$ and $L=X+3/t$. If the next grid fits, use it. In the remaining case take stacks of at most $q=\lceil dt^2/2\rceil$ squares around a grid of side $a=\lfloor X\rfloor+1-q$. The [fixed-tilt construction](adding-squares.md#one-tilt-for-all-large-grids) uses a slightly smaller side $L'=L-1/(2X)$. Choose the tilt so its cosine $c$ and sine $s$ satisfy $qc+s=L'-a$. Averaging the two band counts and adding the grid gives

```math
M=(L'-s)^2-q(2+sc-2s^2)>N.
```

Some pair of shifts therefore fits all $N$ tiles. Taller stacks allow a smaller tilt but lose more squares at the ends of each band. The choice of $q$ balances these costs.

* **[A strict half-unit bound](#less-than-half-a-unit-above-the-area-bound).** For every $N\ge1948$, $s^{(2)}(N)<\sqrt N+1/2$.
* **Adding tiles to a grid.** For $k\ge1$ and $j\ge0$, the inequality $\sqrt{k^2+j}\le k+j/(2k)$ gives $s^{(2)}(k^2+j)\le k+j/(2k)+3/(2k)^{1/3}$. For instance, 1,000,001 tiles fit at side less than $1000.239$.
* **Three orientations.** For every $N\ge1$, $s^{(3)}(N)\le\sqrt N+1000/N^{1/5}$. The [three-orientation waste bound](../SquarePacking/WastedSpace/Orientations.lean#L135) gives this for $\sqrt N\ge2000^5$. The two-band bound covers smaller counts. The error decays faster, with a much larger constant.

**Both powers are sharp.** At $N=k^2+1$ the gaps above $\sqrt N$ have order $N^{-1/6}$ with two orientations and $N^{-1/5}$ even with unrestricted rotations. This follows from the [cost of the first extra tile](orientations.md#upper-bounds-for-every-tile-count). At $N=k^2$ both gaps are zero.

[Distance to the next grid](../papers/extra-squares-and-a-fixed-tilt.pdf#page=4) · [Lean bound](../SquarePacking/Finite/Goebel/Upper.lean#L188) · [Uniform version](../papers/smaller-squares-for-goebel-packings.pdf#page=6) · [A common tilt for all large grids](adding-squares.md#one-tilt-for-all-large-grids) · [Lean side bounds](../SquarePacking/Finite/Goebel/Upper.lean) · [Sharpness](../SquarePacking/Finite/Goebel/Sharp.lean#L52)

### Less than half a unit above the area bound

A stack height of 15 gives the [strict inequality](../SquarePacking/Finite/Goebel/Upper.lean#L90) for $N\ge10000$. For the 8,052 smaller counts down to **1,948**, let $k=\lfloor\sqrt N\rfloor$. At $N=k^2$ or $N\ge k^2+k+1$ an upright grid suffices. The other 3,993 counts are covered by 150 rational packings and their upright extensions.

**At $N=1948$**, two ordinary strips give a side below $44.63615289$. This suffices since $(44.63615289-1/2)^2<1948$.

![Two tilted bands around a square grid, with an enlarged view of the upright tiles filling the lower left corner](assets/goebel-half-unit.svg)

**At $N=1949$**, the two bands shown above fit 1,950 tiles at side $44.64748009$. The upright tiles in gold fill gaps at the ends of the tilted stacks. Discarding one tile suffices because

```math
(44.64748009-1/2)^2=1948.9999982969464081<1949.
```

Each layout with $m^2+e$ tiles at side $m+h$ extends to $k^2+e$ tiles at side $k+h$ for every $k\ge m$. Thus the checker needs only $N\le k^2+e$ and $(k+h-1/2)^2<N$. Of the 150 layouts, 131 use ordinary strips. The other 19 use a bipartite matching to choose between overlapping upright and tilted candidates at the ends. The geometry check uses the chosen tiles directly. The argument leaves $N=1947$ open.

[Certificate data and method](../verification/external/goebel/half-unit/README.md) · [Finite input](../SquarePacking/Finite/Goebel/HalfUnit.lean#L21) · [Lean reduction](../SquarePacking/Finite/Goebel/HalfUnit.lean#L31)

## The half-unit saving

For **unextended four-staircase packings**, the difference between the original side $L$ and the minimum side $s(N)$ tends to **exactly $1/2$** as $L$ grows. To see why, write $t=a-b/\sqrt2$. The staircase formulas give

```math
L=a+1+b/\sqrt2,\qquad N=2a(a+1)+b^2,\qquad L^2-N=L-t(t+1).
```

Since $|t|<1$, the waste lies between $L-2$ and $L+1/4$. The upper end gives $L-s(N)\le1/2+1/L$ by the area bound. The lower end suffices for the estimate below, even when the smaller grid already accommodates all $N$ tiles.

**All three families, including extensions.** Suppose $N>\lfloor L\rfloor^2$. The [count formulas](../SquarePacking/Finite/Goebel/Families.lean#L155) give $L^2-N>L-3/4$. For $L\ge2000^5+1$ this yields

```math
L-s(N)\ge \frac12-1000L^{-2/5}.
```

Indeed, at $T=L-1/2+1000L^{-2/5}$ the [three-orientation construction](orientations.md#the-cost-of-limiting-orientations) fits at least

```math
T^2-1800T^{3/5}\ge L^2-L+200L^{3/5}\ge N
```

squares whenever $L^2-N\ge L-2$. This estimate measures the saving at large sides. The cutoff of 586 uses the separate finite comparisons and tilted bands above.

[Proof in Section 5](../papers/smaller-squares-for-goebel-packings.pdf#page=5) · [Lean bound](../SquarePacking/Finite/Goebel/Savings.lean#L66) · [Lean limit](../SquarePacking/Finite/Goebel/Savings.lean#L101) · [Any fixed finite list of angles](orientations.md#a-fixed-set-of-angles)

## Changing the outer layer

The staircase with $(a,b)=(13,18)$ has $2\cdot13\cdot14+18^2=688$ tiles. It is the only case above 586 left by the other [finite comparisons](#which-counts-remain). A packing credited to sigmaborov and emanuelemiranda, [certified in The Squares Project](https://github.com/jlevy/squares/issues/1432), gives

```math
s(688)\le26.72688784323165700301<14+9\sqrt2\approx26.72792206136.
```

[Exact coordinates and verification](../verification/external/goebel/README.md#the-unrestricted-packing-at-688) · [Source credits](../verification/external/goebel/data/credits688.csv)

**Can we achieve a strict improvement just by rearranging the outer layer?** Remove the last step of each staircase and the outer layer of the tilted array. That frees 120 tiles. Even if we also let the tiles behind the teal cells move, **at most 672 tiles** fit on any strictly smaller board with those cells retained. A construction fits **668**.

![The 688-square staircase and a smaller board with 668 tiles, at the same scale. Teal shows the 108 prescribed cells and gold shows the two ring packings.](assets/goebel-ring.svg)

Measure the 48 staircase cells from the **new walls**. In each corner count rows and columns starting at 1 and keep the cells with $i+j=13$. Also keep the 60 boundary cells of a centred $16\times16$ array tilted by $45^\circ$. The rest of the packing may use arbitrary orientations.

The fronts and rim enclose room for at most 568 tiles, including those on the boundary. The remaining space is the **ring**. After a slight expansion the proof uses 100 marked points, each covered by at most one ring tile. At most one tile per core corner can miss all the marks. This leaves at most $568+100+4=672$ tiles. The example on the right fills the core and puts 100 upright tiles in the ring at side $15+8\sqrt2$.

### Loss for the whole staircase family

Let $a,b$ be positive integers with $b\ge4$ and $a-1<b/\sqrt2<a+1$. The original packing has $N=2a(a+1)+b^2$ tiles at side $L_0=a+1+b/\sqrt2$. Let $M(a,b)$ be the largest count on any smaller board subject to retaining the four fronts $i+j=a$ and the rim of the centred tilted array of side $b-2$. Put $z=(1+b/\sqrt2-a)/2$. Then

```math
4(b-a)-C(z)\le N-M(a,b)\le4(b-a),\qquad
C(z)=\begin{cases}
4 & 0<z\le 3/8,\\
8 & 3/8<z\le 3/4,\\
12 & 3/4<z<1.
\end{cases}
```

The loss is $(4-2\sqrt2)b+O(1)$ and is at least four for every $b\ge9$. For the construction, fill the tilted core and take all corner cells with $i+j\le a+1$, plus those with $i+j=a+2$ and $i,j\ge2$. The side is $\max\lbrace 2a,a+2+(b-2)/\sqrt2\rbrace$.

### What must change in any improvement?

Now allow **all** positions to change while keeping all $N$ tiles. Count a prescribed cell as vacant if no tile occupies it exactly on the proposed board. Let $r$ count vacant noncorner rim cells, $p$ vacant rim corners and $t$ vacant staircase-front cells. The area that tiles can carry across these exposed edges gives

```math
(\sqrt2+\pi)r+(2\sqrt2+3\pi/2)p+(2\sqrt2+3\pi/2-2)t
\ge 4(b-a)-C(z).
```

Since $p\le4$, this gives a linear lower bound for the number of vacancies.

```math
r+p+t\ge\frac{(4-2\sqrt2)b-24}{2\sqrt2+3\pi/2-2}.
```

At **688** the weighted inequality requires an area of 16, so **at least three of the 108 positions must be vacated**. If all four rim corners remain, three vacancies must all be on the staircases. Changes confined to noncorner rim cells require at least four vacancies. These statements give no minimum displacement for a tile.

[Paper](../papers/changing-the-outer-layer-of-a-goebel-square.pdf) · [LaTeX](../papers/changing-the-outer-layer-of-a-goebel-square.tex) · [668 coordinates](../verification/external/goebel/data/centers668.csv) · [Verification status](verification.md#changing-the-outer-layer)

## Which counts remain?

For integer parts below 100 the [finite check](../verification/external/goebel/README.md#coverage) considers 16,254 choices of family, base and extension. The upright grid beats 6,159 and the other certificates beat 10,046. The remaining 49 choices give **38 distinct counts**. The largest is the standard strip at $m=24$, with 586 tiles. Optimality at these counts is a separate question.

| Source | Counts left by the unrestricted comparison |
| --- | --- |
| Four staircases | 5, 40, 65, 89, 124, 148, 233, 265 |
| Standard strips | 5, 10, 27, 38, 52, 67, 104, 125, 149, 174, 201, 231, 296, 331, 369, 408, 493, **586** |
| Longer strips | None |
| Additional counts from upright extensions | 82, 101, 122, 145, 170, 173, 197, 200, 226, 257, 290, 325, 362 |

Deleting squares from a beaten packing preserves its strict improvement at the stated side. For every remaining case the checker tests all smaller positive excesses. Deletions add no further counts.

The 362-square case comes from extending the 65-square staircase eleven times, giving $65+19^2-8^2=362$. Extensions can also supply a smaller packing. For 1,237 tiles, four upright extensions of the [973-square certificate](../verification/external/goebel/data/units.json) give $s(1237)\le35.666638353929<18+25/\sqrt2$.

## Individual upper bounds

The column “Side certified here” gives exact rational upper bounds for $s(N)$. The orientation count describes each of these packings. For instance, 1,384 tiles fit with three orientations at 37.69647602 and with two at 37.70225900.

At 861 tiles the three-orientation packing improves on the Göbel staircase. [SquareMath](https://squaremath.org/cases/861.html) credits Sergio Fernández Rubio (GeiserX) with a smaller verified packing of side 29.79613087702605.

| Tiles | Comparison | Family side, rounded | Other listed value | Side certified here | Orientations |
| ---: | --- | ---: | ---: | ---: | ---: |
| 688 | Staircase | 26.72792206 | — | 26.72688784323165700301 | 380 |
| 861 | Staircase | 29.84924240 | 29.79613087702605 | 29.83608424 | 3 |
| 1,102 | Strip | 33.70710678 | — | 33.69959631 | 3 |
| 1,170 | Strip | 34.70710678 | — | 34.70086004 | 3 |
| 1,239 | Strip | 35.70710678 | — | 35.70086004 | 3 |
| 1,309 | Staircase | 36.67766953 | — | 36.651401 | 227 |
| 1,311 | Strip | 36.70710678 | — | 36.70225805 | 3 |
| 1,384 | Strip | 37.70710678 | — | 37.69647602 | 3 |
| 1,453 | Main list | — | 38.62799971540531 | 38.62577853 | 3 |
| 1,459 | Strip | 38.70710678 | — | 38.68692374 | 2 |
| 1,537 | Strip | 39.70710678 | — | 39.68920999 | 2 |
| 1,544 | Staircase | 39.79898987 | — | 39.76389521 | 2 |
| 1,616 | Strip | 40.70710678 | — | 40.68777000 | 3 |
| 1,624 | Staircase | 40.79898987 | — | 40.76389521 | 2 |
| 1,698 | Strip | 41.70710678 | — | 41.69318004 | 2 |
| 1,781 | Strip | 42.70710678 | — | 42.68604028 | 3 |
| 1,866 | Strip | 43.70710678 | — | 43.67684835 | 3 |
| 1,867 | Longer strip | 43.71930009 | — | 43.68626129 | 3 |
| 1,954 | Strip | 44.70710678 | — | 44.68070006 | 2 |
| 2,043 | Strip | 45.70710678 | 45.69642783940993 | 45.67394671 | 3 |
| 2,135 | Strip | 46.70710678 | 46.69429881401871 | 46.68200206 | 3 |
| 2,938 | Strip | 54.70710678 | — | 54.65877406 | 2 |
| 4,009 | Staircase | 63.81980515 | &lt;63.78564927 | 63.73301104 | 3 |
| 9,465 | Staircase | 97.79036790 | &lt;97.70584 | 97.66269050 | 2 |

The remaining comparison values come from David Ellsworth’s [Göbel squares](https://kingbird.myphotos.cc/packing/squares_in_squares__G%C3%B6bel_squares.html), [Göbel strips](https://kingbird.myphotos.cc/packing/squares_in_squares__G%C3%B6bel_strips.html) and [main catalogue](https://kingbird.myphotos.cc/packing/squares_in_squares.html), as consulted on 23 December 2026. The family comparisons use the exact formulas. The main catalogue gives the separate comparison for 1,453 and credits David Ellsworth and Grigoriy Dyachkov for the other value at 2,043. The strip catalogue credits Ellsworth for 2,135.

An entry marked “&lt;” gives a published upper bound. A smaller certificate improves that stated bound while the exact side of the earlier layout may be smaller still. These comparisons make no claim of priority or optimality. In particular, the 1,765-tile certificate used in the cutoff proof adapts a [Hajba–Ellsworth layout](https://kingbird.myphotos.cc/packing/square-1765.svg). Its side 42.488224 exceeds their listed 42.48797851186022. The rational certificate also gives a [two-orientation bound for one extra tile](adding-squares.md#one-extra-tile-below-the-half-unit-threshold) at every grid size $k\ge42$.

## Verification

For **$L\ge100$**, Lean constructs a [strictly smaller packing](../SquarePacking/Finite/Goebel/Comparison.lean#L24) for all three families and their extensions. This proof uses no finite certificates. For smaller sides, the [combined cutoff theorem](../SquarePacking/Finite/Goebel/Cutoffs.lean#L116) takes the [finite comparisons](../verification/external/goebel/README.md#coverage) as explicit inputs. Together they give the common cutoffs of 586, 1,309 and 1,311 tiles.

* For the [outer layer](#changing-the-outer-layer), Lean proves the [construction](../SquarePacking/Finite/Goebel/Ring/Construction.lean), [slice estimate](../SquarePacking/Finite/Goebel/Ring/Slice.lean) and [counting consequences](../SquarePacking/Finite/Goebel/Ring.lean). The [paper](../papers/changing-the-outer-layer-of-a-goebel-square.pdf) supplies the geometric reduction to the marks and the area estimates. The [coordinate check](../verification/external/goebel/ring.py) covers the two illustrated layouts.
* The [exact checker](../verification/external/goebel/README.md) verifies containment, disjointness, orientation counts, all 24 table rows and the finite cutoff comparisons below integer part 100. The [688-square certificate](../verification/external/goebel/data/n688.pin) uses 380 orientations and enters only the unrestricted comparison.
* For standard strips, the checker supplies [packings at integer parts 25 through 99](../SquarePacking/Finite/Goebel/Strips.lean#L26). Lean proves the quantitative bounds and all three cutoffs for every upright extension.
* Given the two externally checked blocks, [Lean](../SquarePacking/Finite/Goebel/Composition.lean) proves the 1,309-square packing, strict comparison and all its upright extensions.
* [Lean](../SquarePacking/Finite/Goebel/Bands.lean) proves the stack interval criterion, solves the height equation and checks the mean excess formula and large-size inequalities. The [averaging lemma](../SquarePacking/Finite/Goebel/Average.lean) gives one common shift for all stack heights in each band. The [assembly proof](../SquarePacking/Finite/Goebel/Assembly.lean) places the squares, verifies disjoint interiors and fits the two bands around the grid.
* The [general side bounds](../SquarePacking/Finite/Goebel/Upper.lean) and strict half-unit bound from 10,000 are proved entirely in Lean, including the [choice of stack height](../SquarePacking/Finite/Goebel/Variable.lean) and the conversion from a waste estimate to a packing of the requested count. The [extension down to 1,948](#less-than-half-a-unit-above-the-area-bound) uses the finite checker as well.
* Lean proves the [excess and waste bounds](../SquarePacking/Finite/Goebel/Families.lean) and the [half-unit saving](../SquarePacking/Finite/Goebel/Savings.lean) directly from the family formulas. These proofs use no finite packing certificates.

[Proof in Sections 3 and 4](../papers/smaller-squares-for-goebel-packings.pdf#page=4) · [LaTeX](../papers/smaller-squares-for-goebel-packings.tex) · [Run the checks](verification.md#smaller-göbel-packings)

The [upright-and-diamond obstruction](orientations.md#upright-squares-and-diamonds) considers arbitrary arrangements using those two prescribed angles. It has a separate proof and a much larger explicit cutoff.
