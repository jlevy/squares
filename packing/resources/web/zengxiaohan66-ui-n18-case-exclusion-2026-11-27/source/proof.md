# A lower bound for an orientation family of 18 unit squares

Draft for mathematical review · 28 November 2026

## Statement

Suppose a square container of side $L$ holds 18 unit squares with pairwise disjoint interiors. Suppose 16 of them have sides parallel to the container, and each of the other two has reduced tilt between $36^\circ$ and $45^\circ$ relative to the container axes. Then $L\ge 603/125=4.824$. Reduced tilt is the least angle between an edge direction of the tile and an edge direction of the container. The two tilts can differ, and boundary contact is allowed.

The known construction with side $(7+\sqrt7)/2\approx4.8228756555$ is smaller than this bound for the specified family. Thus this family can be omitted when looking for a packing that matches or improves that construction. [The Squares Project's 18-square record](https://squaremath.org/cases/18.html)

![Three geometric panels showing the nine possible center regions, the four neighbors of one diamond, and the forced overlap for opposite gaps.](n18-proof-geometry.png)

Figure 1. Geometry at the illustrative side $L=4.82287$. In (a), the shaded diamonds are possible center regions between the parts always covered by the 16 parallel tiles. In (b), the central diamond lies inside a tilted tile and constrains the offsets of its four neighbors. In (c), the two middle tiles are drawn at the upper bound for their separation along each axis. The inset magnifies the resulting overlap.

## Proof

It suffices to disprove the packing for $4.82\le L<4.824$, since a packing in a smaller container can be placed in a container of side $4.82$. Put

$$
d=L-4,\qquad r=0.618,\qquad h=d-r,\qquad k=\frac{1-d}{2}.
$$

These choices give $0<h<r$, $0<d<1$, and $4h<d$.

### Labeling the sixteen parallel squares

Mark the 16 points $(aL/5,bL/5)$ for $a,b\in\{1,2,3,4\}$. Since $L/5<1$, every interval of length one in $[0,L]$ contains an internal grid coordinate in its interior. Taking the product in both coordinates, every parallel unit square contains a marked point in its interior. Disjoint interiors and the count of 16 imply that each of the 16 squares contains exactly one of these points.

Index the squares by their point's column $i$ and row $j$, starting at zero. The four squares assigned to a row all cross the corresponding horizontal line through their interiors. Their horizontal intervals therefore occur in point order and have disjoint interiors. The analogous statement holds vertically. Write the center of square $(i,j)$ as

$$
\bigl(i+\tfrac12+p_{ij},\ j+\tfrac12+q_{ij}\bigr).
$$

The four unit intervals in each row use length four. Consequently $0\le p_{ij}\le d$ and $p_{ij}$ is nondecreasing in $i$ for fixed $j$. Likewise $0\le q_{ij}\le d$ and $q_{ij}$ is nondecreasing in $j$ for fixed $i$. Every square $(i,j)$ contains the common region

$$
[i+d,i+1]\times[j+d,j+1].
$$

These 16 regions have half-width $k$ and center coordinates $B_i=i+(1+d)/2$ in each direction.

### Locating the centers of the tilted squares

Each tilted square contains a concentric diamond with vertices at horizontal and vertical distance $r$ from its center. Indeed the four proposed vertices have body-axis projections of absolute value at most $r\cos\theta$ for $36^\circ\le\theta\le45^\circ$. The identity $1/(2\cos36^\circ)=(\sqrt5-1)/2>0.618$ gives containment. It is therefore enough to rule out the 16 parallel squares together with these two smaller diamonds. A diamond of radius $r$ centered at $(x,y)$ consists of the points $(X,Y)$ with $|X-x|+|Y-y|\le r$.

For a diamond center $(x,y)$, let $\rho_x=\min_i|x-B_i|$ and $\rho_y=\min_j|y-B_j|$. Both are at most $1/2$. Between successive $B_i$ this follows from their unit spacing. Outside their range it follows from $x,y\in[r,L-r]$ and $(1+d)/2-r<1/2$.

The diamond must avoid the interior of the common region with the nearest center in each coordinate. The distance from its center to that region, measured by the sum of horizontal and vertical distances, is $(\rho_x-k)_++(\rho_y-k)_+$, where $z_+=\max(z,0)$. This quantity must be at least $r$. Each term is at most $d/2<r$, so both terms are positive and

$$
\rho_x+\rho_y\ge 1-h.
$$

In particular each of $\rho_x,\rho_y$ is at least $1/2-h$. Outside the extreme center lines the distance is at most $(1+d)/2-r<1/2-h$. Thus the diamond center lies between successive center lines in each direction. There are nine such gaps. In gap $(i,j)$ the center has the form

$$
\bigl(i+1+d/2+u,\ j+1+d/2+v\bigr),\qquad |u|+|v|\le h,
$$

because the distances to the nearest lines in that gap are $1/2-|u|$ and $1/2-|v|$.

### How a diamond constrains its four neighbors

For the southwest square $(i,j)$ adjacent to a gap, the signed center differences from the square to the diamond are

$$
X=\frac{1+d}{2}+u-p_{ij},\qquad Y=\frac{1+d}{2}+v-q_{ij}.
$$

Both belong to $[k-h,(1+d)/2+h]$, with $k-h>-1/2$. If $|X|\le1/2$, the distance from the diamond center to the parallel square is at most $d/2+h<r$, since its horizontal contribution is zero. The same holds if $|Y|\le1/2$. Thus nonoverlap forces $X,Y>1/2$ and $X+Y-1\ge r$. Substitution gives

$$
p_{ij}+q_{ij}\le h+u+v\le2h.
$$

Reflecting gives the other three neighbor inequalities. Both left neighbors have $p\le2h$, both right neighbors have $p\ge d-2h$, both lower neighbors have $q\le2h$, and both upper neighbors have $q\ge d-2h$. The strict inequality $4h<d$ makes these ranges disjoint.

### Excluding every pair of gaps

Two diamond centers in the same gap have distance at most $2h<2r$ in the sum-of-coordinate-distances metric, so the diamonds' interiors intersect.

Consider two gaps $(i,j)$ and $(a,b)$ with $i<a$. If $|j-b|\le1$, they share an adjacent row $m$. The left gap requires $p_{i+1,m}\ge d-2h$. The right gap requires $p_{a,m}\le 2h$. Since $i+1\le a$, this contradicts monotonicity along that row. Exchanging the axes gives the condition $|i-a|\ge2$ for distinct gap rows. Together these conditions leave only the two pairs of opposite corners in the $3\times3$ array of gaps.

By reflection consider gaps $(0,0)$ and $(2,2)$. The first diamond requires both offsets of square $(1,1)$ to be at least $d-2h$. The second requires both offsets of square $(2,2)$ to be at most $2h$. The differences of their center coordinates satisfy

$$
0<1-d\le\Delta x,\ \Delta y\le1+4h-d<1.
$$

These two unit squares have overlapping interiors. This contradiction completes the proof for $L<4.824$.

## Relation to previous work

The use of points to label disjoint squares follows the established unavoidable-point approach. Stromquist used a related restricted-orientation argument for 11 unit squares with tilts fixed to $0^\circ$ and $45^\circ$. [Friedman’s survey, section 5](https://www.combinatorics.org/files/Surveys/ds7/ds7v5-2009/ds7-2009.html) · [Stromquist 2003](https://doi.org/10.37236/1701)

Mira Cult's 18-square manuscript uses a different set of 21 points to study packings with freely varying orientations. That manuscript claims a global lower bound of $(7+\sqrt7)/2$. The statement here gives a larger lower bound for one prescribed family by ordering the 16 parallel squares along rows and columns. [Mira Cult’s proof manuscript](https://github.com/Mira-Cult/math/blob/main/notes/geometry/unit-square-packing-18/proof.md) · [Public review record](https://github.com/jlevy/squares/issues/1050)

## Arithmetic check and disclosure

Run `python verify.py` to check the constants throughout the real interval $4.82\le L<4.824$ and to enumerate the gap pairs. The geometric implications above supply the reasoning connecting those checks to packings. This note was developed in an AI-assisted exploration, with a language model contributing to the proof and arithmetic checker. It is shared as a draft for independent mathematical review.
