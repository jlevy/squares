# From a rectangle list to an exclusion proof

Read pages 2–5 of **SquarePacking.pdf** first. This note connects the geometric argument to the actual integer calculations. A log records a run. The geometric replay starts from the rational witness every time.

## 1. What a certificate must prove

Write $L$ for the proposed endpoint. For each admissible unit tile $Q$, we need

$$
\int_Q f\,dA \ge 1, \qquad \int_{\mathbb R^2}f\,dA < n.
$$

Here $f$ is a sum of nonnegative constant densities on rectangles. Overlapping rectangles contribute additively. Boundaries have area zero, including coincident edges. A packing would therefore give a contradiction. Compactness gives the strict conclusion $s(n)>L$.

The mass computation uses every term. The coverage computation may omit any nonnegative term. For a full grid the file supplies all cells by reflection and transposition. A rectangle list supplies an orbit of eight images, including multiplicity. An entry of mass $m$ contributes $m/8$ on each image, spread uniformly over its area. The total of the orbit is still $m$. The total may include mass outside the board.

The full grid and rectangle lists used here are invariant under reflection in each midline and under transposition. Reflect the centre into the lower-left quadrant, reduce the angle modulo a quarter turn and transpose if necessary. The transpose preserves the quadrant and reverses the reduced angle. Thus one quadrant and angles from zero through 45 degrees suffice. The translated joins in PROOF.md use the symmetries of their original fields before joining.

## 2. Covering a whole angular interval

The direction generator in upstream/geometry.py uses the half-angle parameter $t=\tan(\theta/2)$. Bin $(a,b)$ includes the closed interval from $(2a-1)/(2b)$ to $(2a+1)/(2b)$, restricted to the feasible range $[0,\sqrt 2-1]$. The 84 starting bins use $b=200$ and $0\le a\le83$. Endpoints agree between neighbours and $167/400>\sqrt 2-1$. Trisection is exact. Only children disjoint from the feasible interval are discarded. The fold is irrational.

At the central angle let $C=b^2-a^2, H=2ab, E=b^2+a^2$. The two axes are $(C,H)/E$ and $(-H,C)/E$. The derivative of $2\arctan t$ has absolute value at most two, so a safe angular radius is

$$
\epsilon=\lceil 10^7/b\rceil/10^7.
$$

In these coordinates every true tile contains the **same** centred polygon $P$ satisfying

$$
|u|+\epsilon|v|\le 1/2,\qquad |v|+\epsilon|u|\le 1/2.
$$

The bounds follow from the angle addition formula, $|\cos\delta|\le1$ and $|\sin\delta|\le |\delta|\le\epsilon$. In particular, different cell-area routines may use different subsets of this polygon at different vertices. The interpolation argument always applies to the intersection with the common polygon $P$.

Both coordinate half extents equal $(1+2t-t^2)/(2+2t^2)$, increasing on the required range. Centre boxes use outward rounding. A child may intersect its inherited centre box with a new necessary box. If a restriction on one coordinate is omitted, the test covers a larger set. An empty intersection has no eligible centre. Position splits cover both closed halves. Angle splits cover every surviving angular child. Reaching a limit without a proof returns an inconclusive result.

## 3. One cell at one translation

Let $G=2^{30}$, $D_s=2^{32}$ and $M=2^{48}$. Rectangle endpoints are in units of $1/G$. For a partial intersection use the inward-rounded cell. For complete enclosure use its outward-rounded counterpart. The density integer is $d=\lfloor D_s m/\mathrm{area}(R)\rfloor$ using the original cell. For an integer lower estimate $A_2$ of twice the intersection area in lattice units, the credited mass in units of $1/M$ is

$$
\left\lfloor\frac{A_2d}{2G^2D_s/M}\right\rfloor.
$$

A whole cell that passes the outward test contributes $\lfloor Mm\rfloor$ directly. It is then removed from the remaining list along that branch. A descendant may inherit the contribution because its actual tiles are among the parent's actual tiles. This argument does not require nested inner polygons.

### One cutting line

The function `short_clip` uses coefficients approximating the four axis components with and without the factor $\epsilon$. Each component is rounded to a nearest integer after multiplication by $G$. At a displacement $(x,y)$ in lattice units the error in a signed supporting form is at most $|x|+|y|$. For the tested range it is at most $4G$. Tightening the threshold from $G^2/2$ to $G^2/2-4G$ pays for this error. The rectangle extrema are computed by the signs of the coefficients.

If all sides pass, the whole inward rectangle contributes. For one unresolved side whose absolute term has a fixed sign, its last cut is affine. After reflecting coordinates relative to the minimizing corner, retain $Ax+By\le z$ on $[0,w]\times[0,h]$ with $A,B\ge0$. For $AB>0$ and $0<z<Aw+Bh$, twice the retained area is

$$
\frac{z^2-(z-Aw)_+^2-(z-Bh)_+^2}{AB}.
$$

This follows by subtracting the two disjoint outside triangles. A zero coefficient leaves an axis-parallel cut. The implementation handles zero and full areas first. If a shortcut discards a contribution, the only possible effect on the lower estimate is a decrease.

### Several cutting lines

The function `fill_edges` shrinks the eight vertices of $P$ slightly and truncates their coordinates. It explicitly checks all four absolute-value inequalities, equivalent to all eight supporting half-planes, on every vertex. It checks that the six other vertices lie strictly to the left of each directed edge. This gives a counterclockwise convex polygon inside $P$.

For a rectangle with horizontal range $[l,r]$, integrate $(x-l)_+-(x-r)_+$ with respect to $y$ around that polygon, restricting each edge to the rectangle's vertical range. At almost every retained height the right boundary travels upward and the left boundary travels downward. Their difference is exactly the length of the clipped horizontal section. Horizontal edges contribute zero.

For a nonhorizontal edge, reorder its endpoints by height and retain its original orientation as a sign. Put $d_y>0$ for the full rise and $d_x$ for the horizontal increment. On the clipped height interval $[a,b]$, let $z,w$ be the signed distances of its endpoints from the selected vertical boundary multiplied by $d_y$. Twice the integral of the positive part is

* zero if both distances are nonpositive,
* $(z+w)(b-a)/d_y$ if both are nonnegative,
* $\max(z,w)^2/(d_y|d_x|)$ if the signs differ.

These are respectively the empty section, a trapezoid and a triangle. For a positive summand take its floor. For a negative summand subtract the ceiling of its magnitude. Replace a negative accumulated lower estimate by zero. The function `green_clip` checks that the result never exceeds twice the rectangle area.

The alternate `hull.cpp` proposes vertices numerically, checks each lattice vertex against the exact cell and polygon, and measures their integer convex hull. The unmodified reference is upstream/coverage.cpp. The three traversals share the mathematical reduction and portions of their code.

## 4. Extending a finite calculation to every translation

Fix a cell and a triangle of possible centres $x_i$. Write $A_i=R\cap(x_i+P)$. When all three areas are certified positive, convexity gives

$$
\sum_i\lambda_i A_i\subseteq R\cap\left(\sum_i\lambda_i x_i+P\right)
$$

for nonnegative barycentric coordinates summing to one. The planar Brunn–Minkowski inequality bounds the square root of the right-hand area below by the weighted sum of the three square roots. If any vertex lacks a positive certificate for this cell, omit that cell throughout the triangle.

For a constant density the same reasoning applies to mass. At each vertex round the square root of the credited integer mass down, obtaining the three entries of $v$. An initial floating-point square root is corrected in both directions with integer squares. Accumulate $H=\sum vv^T$ over the included cells. The captured integer mass is bounded below by $\lambda^TH\lambda$, plus inherited whole-cell mass.

For any vector $z$, positivity of $(\lambda-z)^TH(\lambda-z)$ gives

$$
\lambda^TH\lambda\ge 2\min_i (Hz)_i-z^THz.
$$

Candidate vectors use denominator $2^{16}$. The comparison is integral. Both triangles sharing a diagonal must pass, although their trial vectors may differ. Failed proposals lead to subdivision or an inconclusive run. The cache key is checked against the exact rectangle ID, both centre coordinates and the angular node. A hash collision cannot transfer a value to a different key.

## 5. Bounds on intermediate integers

These estimates apply to the checked inputs constructed by the Python drivers. They do not make the C++ binaries general-purpose parsers for arbitrary inputs.

* The dyadic tests use signed 64-bit products with displacements bounded by $2G$ and ordinary coefficients bounded by $G$. The scaled coefficients are bounded by $G/20+1$. A cut across the full $4G$-by-$4G$ displacement box has total increment bounded by $4G(1+1/20)\sqrt2 G+8G<2^{63}$. Its squared slack fits in signed 128-bit arithmetic.
* The grid driver requires positive original masses below four per rectangle and the full rational total below 325. The input test also bounds the outward doubled area times the density by $2^{126}$. Every credited partial area is bounded by the area of the original cell. In the octagon formula, when the signs differ the positive scaled distance is at most $|d_x|d_y\le G^2$, so its square is at most $2^{120}$. The trapezoid numerator uses displacements below $14G$ and a rise at most $G$.
* The exact supporting planes have common factor at most $10^7\cdot10^{13}$ before the position factor. Products and cross products use signed 128-bit integers.
* Each diagonal sum in $H$ is at most $325M$. Off-diagonal entries satisfy the same bound by Cauchy–Schwarz. The integer differences used to propose trial vectors are bounded by $4\cdot325M<2^{63}$. The affine support test uses 128-bit products with two further factors of at most $2^{16}$.
* Floating-point decisions affect which nonnegative contributions are discarded, which trial vectors are tested and the order of subdivision. A successful comparison is an integer lower bound. Changing compiler flags can change the amount of work or cause an inconclusive result.

## 6. What the diagnostics check

The separate rational clipper in local_check.py computes exact areas on 10,075 deterministic cases, including nearly parallel cuts. The controls in controls.py also reject deliberately damaged inputs. They check implementation behaviour on particular examples. The continuum argument above and the complete root traversals establish the claimed domain coverage.
