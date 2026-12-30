# A lower bound for packing 316 unit squares

**Computer-assisted proof for review · 24 December 2026**

Let $s(n)$ be the minimum side of a square containing $n$ unit squares with disjoint interiors. Rotations are unrestricted and independent. This note gives a certificate for

$$
\boxed{17.9945068359375=\frac{147411}{8192}<s(316)\le18.}
$$

The upper bound follows by removing eight cells from the ordinary $18$ by $18$ grid. Equality at 18 remains open. See [README.md](README.md) for reproduction and [NOTICE.md](NOTICE.md) for sources. The proof extends the area and line method in [Karakuş, issue 1424](https://github.com/jlevy/squares/issues/1424) to a rational grid of spacing slightly less than a tile. The new small-angle test in Section 5 uses individual chords. The upright computation in Section 2 excludes the boundary of each tile. Both choices depend on the shorter spacing.

## 1. Reduction and integer mass

Write $D=32768$, $N=D-10=32758$, $\rho=N/D$, $L=18\rho$, $q=48$, and $S=2^{32}$. On $[0,L]^2$ define a finite nonnegative measure $\mu$ with the following parts.

- The area part has constant density on each cell of a grid of $864$ by $864$ cells, each of side $\rho/q$.
- There is length density on the 17 vertical lines $x=j\rho$ and the 17 horizontal lines $y=j\rho$ for $1\le j\le17$. The density is constant on segments of length $\rho/q$. Intersections have zero mass.

Divide the data integers in cover_316.txt by $S$. The first 432 rows after the header are area densities in the lower left quarter, indexed first by increasing $x$, then by increasing $y$. The next nine rows give vertical line densities on the lower halves of lines 1 through 9. Reflect in the two midlines and transpose the line array for the horizontal direction. Both checkers test diagonal symmetry of the area table. Each integer is in $[0,8S]$.

With $A$ the sum of stored area entries, $R$ the sum on lines 1 through 8, and $M$ the sum on line 9, reflection gives

$$
\mu([0,L]^2)=\frac{4N^2 A+qND(8R+4M)}{S(qD)^2}
=\frac{3357602261179859233327072}{10625324586456701730816}
=315.999970999431028\ldots<316.
$$

Line 9 has half the multiplicity because it lies on the midline. The C program uses this formula. The Python program expands the entire board and sums the resulting integers. The margin below 316 is $9629389328550337/332041393326771929088$.

It suffices to show $\mu(\operatorname{int}Q)\ge1$ for every unit square $Q$ in the board. The interiors in a packing are disjoint, so 316 such tiles would use more mass than exists. For a tilted tile, no edge lies on a charged line, and its boundary is null for both parts of the measure. For upright tiles use Section 2. Thus a packing at side $L$ itself is excluded. The feasible minimum is attained. Indeed, take a sequence of packings with side tending to the infimum, bounded above by 19, and take a converging subsequence of their labeled centers and directions in a compact set. Containment passes to the limit. An intersection of interiors would contain a point strictly in both tiles, hence in both interiors along the subsequence for all sufficiently late terms. This contradiction proves the strict lower bound.

## 2. The upright calculation

Use integer lengths in units of $1/(qD)$. A fine cell has width $N$, a unit tile has width $H=qD$, and reflecting an upright tile lets each start coordinate range over $[0,(864N-H)/2]$. Form the sorted set $X$ of both endpoints and all numbers $kN$ and $kN-H$ in this interval. There are 817 distinct coordinates.

Within any product of consecutive open intervals between these knots, each clipped cell makes a bilinear contribution. A line segment either contributes zero or contributes an affine function of the orthogonal start, because every charged line is also a grid line. A bilinear function lies above the least of its four limiting corner values by interpolation. At a knot the open tile drops any line exactly on its boundary. Nonnegativity makes the actual value at a corner no greater than either one-sided limit. On each one-dimensional stratum with a coordinate fixed at a knot the same argument gives the minimum at an endpoint, including this drop. This also covers boundary starts.

The Python function upright integrates strips using integer prefix sums. It includes a vertical line only when $x<jqN<x+H$, and analogously for a horizontal line. It tests all $817\cdot818/2=334153$ unordered pairs by transposition. The least excess above one is

$$
\frac{2146620241723567}{221360928884514619392}>0
$$

at starts $x=16379/16384, y=0$ in ordinary tile units. This calculation is needed for the strict inequality in this note. A non-strict bound also follows from tilted coverage alone by enlarging a putative packing from a smaller board and taking slightly rotated closed unit squares inside the enlarged tiles.

## 3. Tilted tiles and boxes

For the C checker the length unit is one twelfth of a tile. Use $c=\cos\theta$, $s=\sin\theta$, $C=12c$, $B=12s$ and $u=\tan(\theta/2)$. The code names the component $B$ as S. Relative to the lower left corner $(x,y)$ of the bounding box, the counterclockwise vertices are

$$
(0,C),\quad (B,0),\quad (C+B,B),\quad(C,C+B).
$$

Reflection in the board midlines brings the center into the lower left quarter. Interchanging coordinates if necessary, and using the rotational symmetry of a tile, gives $0<\theta\le\pi/4$. Both coordinate orders are searched. A required start is nonnegative and at most $108\rho-6<102$ in both coordinates. The primary roots cover $[0,108]^2$ in unit intervals. For $u$, the first 26 intervals have length $1/64$ and the last ends at the upward rounding of $\sqrt2-1$ on the $2^{-50}$ grid. This endpoint is computed by integer squaring. There are $108^2\cdot27=314928$ roots. The upper rounding extends the search. The estimates need hold only for actual angles in the specified range.

A center beyond $108\rho$ in either coordinate may be excluded. The outside test uses the lowest starts and a downward estimate of the half-span at the lowest angle since $C+B$ is nondecreasing through $\pi/4$. Each internal node bisects a coordinate at an integer midpoint, retaining both closed children. Each surviving leaf must have a strictly positive lower bound for the excess $\mu(Q)-1$. For the alternate partition, the start square is $[0,103]^2$ with 108 intervals per axis and there are 31 intervals in $u$, giving 361584 roots. The alternate partition uses different splitting scores and a larger rounding allowance.

## 4. Area and its variation

Put $g=$ area density minus one. Its integral on a unit tile is the excess area mass. We detail the inherited estimates to specify how changing the grid affects them. Let $G(X,Y)=\int_0^X g(z,Y)\,dz$. Integration on horizontal slices, equivalently Green's formula, gives the area term as $\oint G\,dY$ with the coordinate scale accounted for. The checker splits each of the four edges at fine grid crossings. Between crossings $G$ is affine along the edge, so its midpoint value integrates it exactly before rounding. A row prefix is multiplied by the actual cell width, then the partial cell is added.

Parameterize each edge by $t\in[0,1]$ in the displayed order. In tile units define $I_i=\int g_i(t)\,dt$, $K_i=\int t g_i(t)\,dt$ over that interval and $a=(s^2,sc,c^2,1-sc)$. The outward normal speed for rotation of the bounding-box parameterization is $a_i-t$ on edge $i$, as follows by differentiating its two endpoints and linearly interpolating. Integrating normal velocities against the density gives the gradient

$$
\left(c(I_3-I_1)+s(I_2-I_4),\quad s(I_3-I_1)+c(I_4-I_2),
\quad\sum_i(a_i I_i-K_i)\right).
$$

The formula follows first away from vertices meeting grid lines by differentiation on each cell. Along a segment of parameter space one may integrate these derivatives, since the area function is Lipschitz, the edge intersections with the grid have length zero at positive tilt, and limits of the edge integrals at changes of crossing order agree. The translation and angle coefficients acquire factors 12 and 144 respectively for the scaled area in twelfths.

For a box use reference values at its rounded middle. Write $h_x,h_y,h_\theta$ for half widths enlarged for rounding. The last is bounded by $2h_u/(1+u_-^2)$ using the derivative of $2\arctan u$ and the low endpoint $u_-$. Interpolate linearly in translation and angle by $\lambda\in[0,1]$. For a single edge component and a fixed grid line, the segment parameter $t$ is monotone in that coordinate with the same orientation throughout the motion. If the rounded reference edge has absolute component $d$, the displacement is at most $\epsilon+\lambda H$, and the numerical crossing time error is at most $\delta$, the part whose label changes across this line has mean length at most

$$
\min(1,(\epsilon+H/2)/d+\delta).
$$

Indeed the two threshold sets are nested subintervals with a common end. A changed label can lie only next to the reference threshold, on one side at a time. Clipping the parameter range to the unit interval cannot increase that length. This proves the integrated crossing estimate of de Winter. Vertex speeds in twelfths are $(0,-B),(C,0),(C-B,C),(-B,C-B)$. The maximum endpoint speed per component, with its variation allowance, bounds the speed of the whole affine edge.

The movement plus the rounding radius must stay below one fine cell. For each boundary the checker takes the largest eligible direct density jump or half of the jump to a possible diagonal neighbor, rounded up. Both crossed boundaries contribute to a diagonal change. Their two half payments cover that change. The two sides of one crossing contribute to the same maximum. Multiplying by the preceding mean length and summing gives $J_i$ for the integrated absolute density variation. Using separate maxima of the jumps weighted by an upper bound on $|a_i-t|$ gives $A_i$. In tile units put $b=h_\theta\sum_i |I_i|$. The derivative variations integrated over the motion are bounded by

$$
\begin{aligned}
V_x&=(c+h_\theta)(J_1+J_3)+(s+h_\theta)(J_2+J_4)+b,\\
V_y&=(s+h_\theta)(J_1+J_3)+(c+h_\theta)(J_2+J_4)+b,\\
V_\theta&=\sum_i A_i+b .
\end{aligned}
$$

To see this, add and subtract each moving coefficient times the reference density. The coefficient derivatives have magnitude at most one. Thus the affine approximation to the area has loss bounded by $\sum_j h_j V_j$. The same numerical reference labels are used for computing the moments and the changes. Section 6 accounts for rounding.

## 5. Two valid ways to add the line mass

Work in tile units for the formulas. For a vertical charged line put $d=j\rho-x$ and measure its endpoints relative to $y$. For a horizontal one put $d=j\rho-y$ and measure relative to $x$. Intersecting the four supporting half-planes of the tile gives the following intervals, with $t=\tan\theta$ and $v=\cot\theta$.

| Line | Lower endpoint | Upper endpoint |
| --- | --- | --- |
| Vertical | $\max(c-dv,(d-s)t)$ | $\min(c+dt,s+c-(d-c)v)$ |
| Horizontal | $\max((c-d)t,(d-c)v)$ | $\min(s+dv,s+c-(d-s)t)$ |

A reversed interval contributes zero. Let $\Phi_j$ be the cumulative length mass on a line, continued constantly beyond both ends. It is nondecreasing. All products in the checker use the corresponding lengths in twelfths. In particular it uses $12j\rho$ to find a line but retains the actual tile length 12 in the identity $(d-C)\cot\theta=(d-12)\cot\theta+Cu$ for $d$ in twelfths. This distinction matters when adapting the integer board.

### Direct test for a box

Let $d\in[d_0,d_1]$ for a fixed line. Only use lines with $d_0>0$ and $d_1<W$, where $W$ bounds $s+c$ from below. Omitting any other line is safe. Write $c_l,c_h,s_l$ for bounds on the indicated components, $t_l,t_h$ for the extremes of the tangent and $v_l,v_h$ for the extremes of the cotangent. Put

$$
p=d_0v_l,\quad r=(d_1-c_l)_+v_h,\quad a=(d_1-s_l)_+t_h,\quad b=(c_h-d_0)_+t_h.
$$

Here $z_+=\max(0,z)$. When $u_-=0$, take $r=0$ if its multiplier vanishes and otherwise discard the chord. By monotonicity of the factors, a vertical chord contains the interval from $\max(c_h-p,a)$ to $\min(c_l+d_0t_l,W-r)$, and a horizontal chord contains the interval from $\max(b,r)$ to $\min(s_l+p,W-a)$. Add the largest possible base coordinate to the lower endpoint and the smallest to the upper endpoint. Discard empty intervals. The remaining intervals lie within every corresponding chord in the box. Evaluate $\Phi_j$ downward at their upper ends and upward at their lower ends. Their summed mass is a valid lower bound, even arbitrarily close to zero tilt. This procedure is implemented by chord_sum and direct. Combine it with $F_0-\sum h_j(|G_j|+V_j)$ for the area, where $F_0,G$ are its value and gradient.

### First-order test

When the smallest angle is sufficiently positive, a tighter test combines area and line gradients before taking absolute values. For each endpoint, keep every branch that could occur, using the possible positions of $d$ relative to $s$ or $c$. The first vertical maximum switches at $d=s$, the vertical minimum at $d=c$. The two horizontal switches occur at $d=c$ and $d=s$ respectively. On a given line the cumulative difference is the minimum over the branch combinations. For optional lines the checker can either omit all of them or include them, since a line outside the span has a nonpositive continued difference. Either test gives a lower bound. If a necessary estimate fails the program drops this test for that box.

For completeness let $h$ bound the perpendicular translation, $\sigma=\sin\theta_-$, $D_0=|d|+h$, $D_c=|d-c|+h+h_\theta$ and $D_s=|d-s|+h+h_\theta$ at the reference. The absolute endpoint remainder is bounded by $h_\theta^2 A/2+h_\theta h B$ with the following derivative bounds in tile units, slightly rounded upward in some entries. These are the estimates of asa.jp, Section 5.5, with the constants used by the C implementation.

| Branch | $A$ for the angular second derivative | $B$ for the mixed derivative |
| --- | --- | --- |
| $c-dv$, $s+dv$ | $1+2D_0/\sigma^3$ | $1/\sigma^2$ |
| $(d-s)t$ | $5.25+4D_0$ | $2$ |
| $c+dt$ | $1+4D_0$ | $2$ |
| $s+c-(d-c)v$, $(d-c)v$ | $1+1/\sigma+2D_c/\sigma^3$ | $1/\sigma^2$ |
| $(c-d)t$ | $44/12+4D_c$ | $2$ |
| $s+c-(d-s)t$ | $30/12+4D_s$ | $2$ |

To check these, differentiate $t'=1/c^2$, $v'=-1/s^2$ and use $0<t\le1$, $c^{-2}\le2$. The terms with $d-c$ simplify by $c\cot\theta=\csc\theta-s$. Their second derivatives are bounded by $1+1/s+2|d-c|c/s^3$. For $(d-s)t=dt-\sec\theta+c$, the constant term is bounded by $\sqrt2\cdot3+1<5.25$. For $(c-d)t=s-dt$ the corresponding term after centering at $d=c$ is bounded by $s(1+2/c^2)\le5/\sqrt2$. For the last branch write $s+\sec\theta-dt$ and center at $d=s$ to get the constant $\sec\theta-s$. Each expression is affine in the perpendicular translation and has unit derivative in the parallel translation.

For one endpoint take the slope of $\Phi_j$ on its reference segment. Bound the total excursion by the absolute affine displacement plus the remainder. For each direction of travel, integrate the adverse part of the signed slope change up to that distance. The larger of those two losses, plus the reference slope times the remainder, bounds the loss in using the signed affine endpoint approximation. This follows by the fundamental theorem of calculus for the continuous piecewise linear primitive. The code uses the overlap length with each segment. It rejects excursions exceeding four twelfths and checks padding before every such walk. Add the signed gradients to the area gradient, subtract the resulting absolute affine changes over the box and all losses, then take the least bound over the branch combinations.

## 6. Scales and enclosures

All certificate checks use integers. The compiler must support signed 128-bit products, arithmetic right shift and fatal traps for signed overflow and invalid shifts. Conversions of large intermediates are checked or saturated in the direction described by the test. See the exact compiler flags in verify.py. The following rounding analysis spells out the changes to the estimates of asa.jp, de Winter and Karakuş listed in NOTICE.md.

| Quantity | Grid or unit |
| --- | --- |
| Position | $2^{-48}$ of a twelfth |
| Fine cell width in position ticks | $N2^{31}$ |
| Charged line spacing in position ticks | $12N2^{33}$ |
| $u$, angle, edge parameter | $2^{-50},2^{-52},2^{-58}$ |
| Stored density | $2^{-32}$ |
| One mass tick for a box | $1/(144\cdot 2^{44})$ |

**Trigonometry.** Compute $C,B$ using $(1-u^2)/(1+u^2)$ and $2u/(1+u^2)$, rounding $u^2$ down to 62 fractional bits. Each component errs by less than two position ticks, so vertices err by at most four per coordinate. The center of a box whose midpoint rounds to $u=0$ is moved to the first positive tick and its radius is enlarged accordingly. For the direct chord products, the stored numerator $1-u^2$ exceeds its true value by less than $2^{-62}$ and is larger than $0.82$ on the angular domain. Thus the product error before integer division is less than one position tick at magnitudes up to $2^{61}$ ticks. Dropping or adding two ticks covers integer division too. A cotangent product capped at $2^{61}$ as a lower estimate is safe. In an upper estimate, saturation makes the interval empty since this exceeds the whole board width. The span lower bound loses five ticks. Full line primitives are evaluated as an integer sum of slopes times cell width plus a partial product, with just one outward division.

**Grid crossings.** Write $T=2^{58}$, $w=N2^{31}$, and $d>0$ for an absolute edge component in position ticks. A step takes $\lfloor wT/d\rfloor$ time ticks. For initial distance $z\le w$, multiplying this rounded step by $z/w$ and rounding down loses at most one compared to $\lfloor zT/d\rfloor$. The subsequent comparison restores the exact integer. The saturated branch directly divides for the first crossing. Later steps round downward. There are fewer than 49 cell widths per component because $48/\rho<49$. Allow 50 crossings per coordinate and 64 time ticks of error. A full step saturated at $8T$ cannot be traversed during the unit interval.

**Which jumps count.** The spatial radius $r$ includes at least 16 position ticks beyond the displacement from translation and angular speed. Both tested radii must be below $w$. The error $64\cdot 12/1024<1$ extra position tick from traversal does not exhaust this margin. With an unsaturated step, the time radius is the rounded product of the step by $r/w$, enlarged by 256 ticks. Two downward roundings lose less than two. The initial preceding crossing is obtained by subtracting one step. At a saturated step the first proximity intervals use direct distances. The code charges at most the entire interval, or otherwise the time radius halved and rounded up. This covers $(4+H/2)T/d+64$ for a component displacement bound $H$ in position ticks. It keeps both sides of the same line in one maximum. For angular weights it rounds $256a_i$ and $256t$ down and adds $3+\lfloor256 h_\theta\rfloor$ to the larger signed distance at the segment endpoints, capped at 256. The derivative of each $a_i$ has magnitude at most one. This covers endpoint and coefficient rounding. For first-order line primitives the excursion limit spans at most $\lceil16/\rho\rceil=17$ fine cells in each direction, which explains the clearance of 17.

**Absolute budget.** The primary test subtracts 2,097,152 mass ticks from every bound. Here is a deliberately loose account. Stored area deviations have magnitude at most $2^{35}$, and the line slopes before the positional scale factor are at most $12\cdot2^{35}$.

- Moving the rounded vertices by at most $4\sqrt2\,2^{-48}$ in twelfths costs less than 512 ticks by the boundary strips of the two polygons.
- For a possible wrong cell label at a crossing, bound the two horizontal primitives in magnitude by $218\cdot2^{35}$ each. With at most 100 crossings per edge the cost is at most $4\cdot100\cdot(64/T)\cdot12\cdot2\cdot218\cdot2^{35}\cdot2^{12}=65400$ ticks.
- Within a segment the midpoint is off by at most two position ticks. The row prefix and partial product each lose less than one primitive tick. The four edge integrals thus lose at most $48(2+2\cdot2^{-48}2^{35}2^{12})$ from these terms. Allow 4,096 ticks including the final products, component rounding and shifts.
- For the area gradient the first moment $t^2/2$ loses less than one time tick per endpoint on at most 101 segments per edge. Even $4\cdot202\cdot2^{35}\cdot144\cdot2^{12}/T<57$ ticks per radian. The $I_i,K_i$ truncations each lose less than $2^{-20}$ in stored units. The rounded products $B^2,BC,C^2$ have errors at most $(48+1+2^{-44})2^{-48}$ in twelfth units squared. With accepted half widths below one, 4,096 ticks covers these errors. The crossing effects on the gradient were included through $J_i,A_i$.
- The first-order rule uses at most eight endpoints. Its original allowance of eight position ticks per center endpoint costs at most $8\cdot 2^{-48}\cdot12\cdot 2^{35}\cdot2^{12}=48$ mass ticks each. The endpoint remainder includes the additional gradient error allowance of asa.jp Section 5.6. Slope summation uses the exact rational spacing with outward division. Allow another 4,096 ticks including coefficient shifts. The direct rule uses outward chord bounds.

The sum is below 80,000 ticks. The alternate partition subtracts 33,554,432 ticks. Each minimum in the logs is the least accepted box bound after subtraction. The actual minimum tile mass may be higher.

## 7. Computed result and scope

The guide contains 314,928 trees with 138,962,908 splits. The exact integer replay discharges 121,585,758 boxes by the first-order rule and 17,590,792 by the direct chord rule. It excludes 101,286 by their centers. The 139,277,836 terminal boxes are precisely the number of roots plus the number of binary splits. The minimum accepted lower bound on the excess is 5,433 mass ticks after all allowances. No box remains unresolved.

A guide is one preorder tree per root, in canonical order. Symbols x, y and u split the stated coordinate and visit the low half first. Symbols T and P require the first-order or direct bound respectively, and Q requires a successful exclusion. The checker generates the root domain, rejects incomplete or extra trees, and reevaluates each leaf. It accepts no numerical bound from the guide. The full search builds its own partition and can therefore give different counts. Both methods share the integer enclosure code. The optional alternate mode changes both the partition and the rounding allowance.

Independent polygon clipping in Python made 128 comparisons at 107 distinct poses against 64 boxes. The maximum absolute center-area error was below 11 ticks. These and three additional challenge poses are diagnostics. Only complete subdivision or complete guided replay covers all positive tilts. The conclusion depends on the stated mathematics, the implementation and the machine execution. There is no proof-assistant verification or external review claimed.

## 8. Discovery, checks and sources

The search started from a crop of Hakan Karakuş’s side-19 table, followed by new weights and rational spacing. The unmodified crop at spacing one weighs $782395352139851/2473901162496>316$. At the physical bounding-box start $(261/34,24/7)$ and half-angle tangent $3/8$ the new table has a positive excess of about 0.0001983017. This example is recomputed by the audit.

To reach this spacing we grouped cells according to the signs of their residual contributions in weighted placement tests. This allowed densities within the same spatial block to move in opposite directions. We alternated constrained fits, searches for weak poses and full-domain testing. Earlier subdivision trees suggested splits only. Every final inequality was checked with the new weights and spacing.

A certificate on the smaller board does not extend to side 18 by continuity. At integer spacing, lines on the boundary of an upright square can disappear from its interior. In the separate side-18 experiment a table passes the historical tests but fails at an additional rational tilt. That experiment is independent of the lower bound proved here.

**Sources and credit**

- Poojan Vachharajani, [square-packing-proofs, v1.0.0](https://doi.org/10.5281/zenodo.25241146), for the underlying area and line measures.
- asa.jp, [finite cover and endpoint estimates, Sections 5.5 and 5.6](https://github.com/asa20261224/squares-k2-minus-8/blob/c393827610a703c1f017c534c4a9905e49971070/PROOF.md), issue 1399.
- Joost de Winter, [integrated crossing bound and side-22 checker](https://github.com/JoostdeWinter/square-packing/blob/97b89e9a519832ac046898290b77a35e8565c92a/s476_proof/PROOF.md), issue 1416. His [earlier bound for 316](https://squaremath.org/cases/316.html) was $719/40$.
- Hakan Karakuş, [side-19 certificate, fine grid and checker](https://github.com/Hakkush-07/square-packing/tree/182e923753df4b49286f67a5726b23400e8812ce/verification/external/eight-deletions), issue 1424. See NOTICE.md for attribution and changes.

The new table, modifications to the checker, calculations and note were produced with OpenAI ChatGPT and Codex. This package makes no claim of external acceptance or priority.
