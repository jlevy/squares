# Motion of the area density and line endpoints

Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter. These estimates are inherited from the earlier side-30 and side-41 verifier, based on asa.jp’s method.

This supplement to [CHECK24.md](CHECK24.md) derives the lower bounds used in [verify.c](../verify.c). [Arithmetic.md](Arithmetic.md) gives the integer rounding rules. The two estimates for area crossings share a reference quadrature, a smooth motion bound and the same treatment of the line masses.

## Reference square and motion

Use cells as length units. Write $q=24$, $\epsilon=2^{-48}$ cell and $\tau=2^{-58}$ in the edge parameter. The box radii in position and angle are $h_x,h_y,h_\theta$. From the starting widths we have $h_x,h_y\le 1/2$ and $h_\theta\le1/64$. Write
$$
m=\epsilon\lceil qh_\theta/\epsilon\rceil+8\epsilon,\qquad
r_x=h_x+m,\qquad r_y=h_y+m.
$$
Thus $m<0.376$ and $r_x,r_y<0.876$.

Join the box centre to an arbitrary test position in the box by a straight segment in the two lower-left coordinates **and the angle**, with parameter $0\le\lambda\le1$ and total displacement $\Delta=(\Delta_x,\Delta_y,\Delta_\theta)$. Only positive tilts through $\pi/4$ are needed. The zero-tilt case follows by the limit argument in [CHECK24.md](CHECK24.md). Put $C=q\cos\theta$ and $S=q\sin\theta$. Each vertex coordinate relative to the bounding box is one of $0,C,S,C+S$. Its first two angular derivatives are bounded in magnitude by $q$ and $\sqrt2q$. These bounds carry over to any fixed affine parameter $t\in[0,1]$ on an edge.

A hat denotes a rounded value at the centre. The rounded vertex error in either coordinate is below $4\epsilon$. For an affine reference coordinate $X(t)$ evaluated on the rounded vertices, and the corresponding exact moving coordinate $X_\lambda(t)$,
$$
 |X_\lambda(t)-X(t)|\le \lambda(r_X-8\epsilon)+4\epsilon .
$$
Here $X$ denotes either coordinate, with the appropriate position radius. Assign a reference cell at every $t$ by the program's grid traversal. Each computed crossing differs from its rounded-edge geometric crossing by at most $26\tau$, or less than $\epsilon$ in the crossed coordinate. This also covers a missed crossing within that distance of an endpoint.

## From density changes to a lower bound

Let $g$ be area density minus one, and let $\bar g_i(t)$ be the assigned reference density on edge $i$, numbered from zero in program order. Write $I_i=\int_0^1\bar g_i(t)\,dt$ and
$$
 (A_0,A_1,A_2,A_3)=(S^2,SC,C^2,q^2-SC).
$$
The area-gradient identity in the [underlying proof](../rigorous/CORE-PROOF.md) gives these components at the reference, with the indicated assigned density,
$$
\begin{aligned}
 G_x&=C(I_2-I_0)+S(I_1-I_3),\\
 G_y&=S(I_2-I_0)+C(I_3-I_1),\\
 G_\theta&=\sum_i\int_0^1(A_i-q^2t)\bar g_i(t)\,dt.
\end{aligned}
$$
In particular, on a moving counterclockwise edge with tangent $(d_{x,\lambda},d_{y,\lambda})$ the coefficient of density in the directional derivative is
$$
 D_\lambda(t)=d_{y,\lambda}\dot x_\lambda(t)-d_{x,\lambda}\dot y_\lambda(t).
$$
Dots denote $\lambda$ derivatives. Positive tilt gives transverse intersections with each grid line. Boundary hits on the finitely many grid vertices do not change the edge integrals. The area integral is Lipschitz along the path, so integration of its derivative suffices.

Expand each moving integrand into its coefficient times the reference density and the same coefficient times the density change. The first part depends on just two differences of reference integrals. Each pair of opposite $A_i$ sums to $q^2$, and the $-q^2t$ terms are unchanged. Since $|C'|,|S'|\le q$ and $|A_i'|\le q^2$, the smooth parts of the averaged coefficient changes in the three gradient components are bounded by $B,B,qB$, respectively, where
$$
 B=\frac{qh_\theta}{2}\bigl(|I_2-I_0|+|I_1-I_3|\bigr).
$$
The factor $1/2$ is $\int_0^1\lambda\,d\lambda$. Rounding of the reference coefficients adds at most $3\epsilon\sum_i|I_i|$ for each translation and $101\epsilon\sum_i|I_i|$ for angle.

For edge $i$, ordinary crossing estimates supply $J_i$ for the integrated absolute density change and $W_i$ for that change weighted by $|A_i(\theta_\lambda)-q^2t|$. The total loss allowed for all density changes is
$$
\sum_i\left[\bigl((|\widehat d_{y,i}|+m)h_x+(|\widehat d_{x,i}|+m)h_y\bigr)J_i+h_\theta W_i\right].
\tag{1}
$$
The optional signed refinement below bounds this **sum** directly. Having separate absolute bounds on the three terms is unnecessary. The verifier adds the smooth allowances to (1), stores their combined contribution as $\sum_jh_jV_j$, and subtracts it from the reference area plus $G\cdot\Delta$. The remaining quadrature errors are covered by `SLACK`. The linear part can be minimized jointly with contributions from the line densities.

## Width of a crossing

The routine `sharp` handles the smallest tilts as described in [SmallTilt.md](SmallTilt.md). The following argument applies to `crossings`. Use $X$ for the coordinate that crosses a line and $Y$ for the other. Write $d=|\widehat d_X|$ and $a=|\widehat d_Y|$. Here $d\ge1/8$ and $d-m\ge1/16$. Reverse the edge if necessary so that $X(t)=X(0)+dt$. Replace $A$ by $q^2-A$ on reversal to preserve the absolute angular coefficient.

For each internal integer line $X=k$ between the rounded endpoint coordinates expanded by $r_X$, define
$$
 t_*=\operatorname{clamp}((k-X(0))/d,0,1).
$$
A line outside that range cannot be crossed in the density comparison, by the displacement and traversal guards. At each $\lambda$, the assigned reference side and exact moving side are monotone in $t$ in the same direction. They can differ only on a single interval adjoining the assigned reference crossing. This includes crossings clipped to $0$ or $1$.

For a first bound on the interval length, the reference coordinate must be within $\lambda(r_X-8\epsilon)+4\epsilon$ of the line, on one side of the geometric crossing, with a possible further $26\tau$ from the assigned crossing time. This gives
$$
 \ell_\lambda\le
 \frac{\lambda(r_X-8\epsilon)+4\epsilon}{d}+26\tau.
 \tag{2}
$$

For a second bound, estimate the actual shift of the crossing coordinate **at** $t_*$. Let $v$ be an upper bound on the absolute angular derivative there along the path. This derivative at the centre is affine in $t$ and changes by at most $\sqrt2qh_\theta$ during the motion. The endpoint-clipped crossing can move into the edge only after the shift has overcome the initial distance to the line. Since the new slope is at least $d-m$, we obtain
$$
 \ell_\lambda\le
 \frac{\lambda(h_X+vh_\theta)+4\epsilon}{d-m}+26\tau.
 \tag{3}
$$
The program rounds up a common estimate $w$ for the smaller of the two integrated bounds and $1$. Its corresponding pointwise bound is $H=\min(1,2w)$. In detail, the estimates before rounding can use
$$
 w=\min\left(1,\frac{r_X+8\epsilon}{2d},
              \frac{h_X+16\epsilon+mv/q}{2(d-m)}\right).
 \tag{4}
$$
Both nonconstant terms cover the integral of the corresponding affine function of $\lambda$ in (2) or (3), and their doubles cover its maximum. The rounding margins are detailed in [Arithmetic.md](Arithmetic.md).

## Jumps, angular coefficients and lookup ranges

Change the coordinate with the larger absolute edge slope first, then the other. This gives a telescoping density difference even if both cell indices change. For the first coordinate use the assigned reference index in the other coordinate. For the second use the moved index. At a line $X=k$, let $M$ bound the absolute jump in density over all possible such indices. A lookup centred at $Y(t_*)$ suffices, with radius $aH$ in the first case and $aH+r_Y$ in the second, plus the rounding guards. Indeed, the crossing interval begins within $26\tau$ of $t_*$ and has length at most $H$. Diagonal symmetry gives the same jump table in both coordinate directions.

At fixed $\lambda$, the mean of $|t-t_*|$ over that interval is at most $\ell_\lambda/2+26\tau$. Therefore the mean of the absolute angular coefficient is bounded by
$$
 P=\min\left(q^2,\ |\widehat A-q^2t_*|+q^2H/2+qm\right).
$$
The term $qm$ covers the $q^2h_\theta$ angle change, $100\epsilon$ product error and $q^2\cdot26\tau$ traversal displacement. [Arithmetic.md](Arithmetic.md) also accounts for the computed $t_*$ and the fixed-point evaluation. Bounding the jump first by $M$ makes this mean sufficient even when the jump varies within the interval. Use $Mw$ in $J_i$ and $MwP$ in $W_i$.

## Signed refinement for the eight-lane path

The scalar calculation always uses the preceding estimates. The eight-lane path can lower the loss charged for a jump pointing along the normal. Let $n_X,n_Y$ be the two components of the unnormalized outward normal in crossing-coordinate order. Their magnitudes are the absolute moving slopes in the other and crossed coordinates, respectively. Test the sign of $n_X$ **before** reversing the parameter. For a vertical line it is the sign of $d_y$ and for a horizontal line the sign of $-d_x$. In both cases this is the sign of `-dg` in `crossings`. The code only applies the reduction for $a\ge1$, so $|n_X|\ge a-m>0$ with this same sign along the whole path.

Write $\sigma=+1$ for a change to the higher-index side of the grid line, $-1$ for the reverse. If the increasing-index jump has the sign of $n_X$, its contribution per unit of absolute jump to the directional derivative is
$$
 \sigma |n_X| \dot X_\lambda+
 \sigma\operatorname{sgn}(n_X)n_Y\dot Y_\lambda .
$$
The second term costs at most $(d+m)r_Y$. For the first term discard a strip in $t$ of length at most $8\epsilon/d+64\tau$ from the end of the changing interval adjacent to the assigned crossing. At distance $s\ge0$ into the remainder, the signed displacement from the exact central edge to the moving edge is at least $ds$. Indeed, the assigned crossing is within $26\tau$ of the geometric one, the centre error is below $4\epsilon$, and the signed position on the new side of the line is nonnegative. Clipping a crossing to an endpoint can only increase the distance on the reference side.

The final velocity differs from displacement divided by $\lambda$ by at most $\lambda\sqrt2q h_\theta^2/2$, using the second derivative of an edge coordinate. Thus for $\lambda>0$,
$$
 \sigma\dot X_\lambda\ge ds/\lambda-\lambda qh_\theta^2/\sqrt2 .
$$
Multiplying the error term by $a+m$ costs at most $m^2$, since $(q+m)/\sqrt2\le q$. The adverse part of the directional derivative is consequently at most
$$
 \left[U-\frac{d(a-m)s}{\lambda}\right]_+,\qquad
 U=(d+m)r_Y+m^2 .
$$
Integrating over $0\le s<\infty$ and then $0\le\lambda\le1$ gives $U^2/[4d(a-m)]$. On the discarded strip use $|D_\lambda|\le(a+m)r_X+(d+m)r_Y<50$. Its extra cost is at most $50(8\epsilon/d+64\tau)<4096\epsilon$.

Let $D_0=(a+m)h_X+(d+m)h_Y$. If $D_0>0$ and an upward estimate $b$ of
$$
 \frac{U^2/[4d(a-m)]+4096\epsilon}{D_0}
$$
is smaller than $w$, we may charge $b$ in $J_i$ and zero in $W_i$ per unit of matching jump. This pays the complete directional loss in (1). Otherwise keep the ordinary estimate.

The lookup returns separate upper bounds for positive and negative jumps. Let $M$ be the larger bound and $M_o$ the bound for jumps opposite to the normal. The first $M_o$ units of jump size are always covered by the ordinary estimate. Any excess must have matching sign and is at most $M-M_o$. This excess alone is eligible for the reduction. Both estimates bound integrals of nonnegative loss envelopes, so they also apply when the relevant jump is present on only part of the crossing interval.

## One-sided line remainders

The line primitive $\Phi$ is nondecreasing. To bound $\eta\Phi(z)$ from below with $\eta=+1$ at the upper end or $\eta=-1$ at the lower end, it suffices to find an affine approximation $z_{\rm aff}$ and $R\ge0$ with
$$
 \eta z\ge \eta z_{\rm aff}-R .
$$
Apply the existing piecewise-linear support bound in `addend` to $z_{\rm aff}-\eta R$. This point is within the tested radius about the reference endpoint, whether or not the true endpoint is in that radius. The local line density $D$ is nonnegative, so the cost from the shift in the linear term is $DR$. The cell-by-cell bound for the deviation from that linear term is unchanged. The alternatives for which side determines each endpoint, and the treatment of optional lines, are also unchanged.

Let $d$ now denote the signed distance from the lower-left box origin to the tested line at the centre, in the perpendicular coordinate. Write $S_-=q\sin\theta_{\min}$ and
$$
 D_- =(-d)_+,\qquad D_+=(d-q)_+,\qquad D_t=(d-S_-)_+ .
$$
For each branch $f(\theta,d)$ the endpoint is the parallel origin coordinate plus $f$. At fixed $d$, bound the adverse curvature $-\eta f_{\theta\theta}$ by $B_f$. The angular Taylor cost is $B_f h_\theta^2/2$. The dependence on $d$ is affine, so the remaining mixed cost is bounded by $h_\perp h_\theta/\sin^2\theta_{\min}$ for cotangent and $2h_\perp h_\theta$ for tangent. Here $h_\perp$ is the position radius normal to the line. These are the terms `mix` and `mixt`. Keep the centre and derivative rounding guard `grad` from [CHECK24.md](CHECK24.md).

For the cotangent branches put $u=\tan(\theta/2)=\csc\theta-\cot\theta$. Since $u''\ge0$ and $\cot''\theta=2\cos\theta/\sin^3\theta$, valid upper bounds are

| Line | Endpoint | $f$ | $B_f$ |
|---|---|---|---|
| Vertical | Lower | $C-d\cot\theta$ | $q+2D_-/\sin^3\theta_{\min}$ |
| Horizontal | Upper | $S+d\cot\theta$ | $q+2D_-/\sin^3\theta_{\min}$ |
| Vertical | Upper | $C+(q-d)\cot\theta+qu$ | $q+2D_+/\sin^3\theta_{\min}$ |
| Horizontal | Lower | $S+(d-q)\cot\theta-qu$ | $q+2D_+/\sin^3\theta_{\min}$ |

For the tangent branches use $0\le 2\sin\theta/\cos^3\theta\le4$ on the allowed angle range.

| Line | Endpoint | $f$ | $B_f$ |
|---|---|---|---|
| Vertical | Upper | $C+d\tan\theta$ | $q+4D_-$ |
| Horizontal | Lower | $S-d\tan\theta$ | $4D_-$ |
| Vertical | Lower | $C+d\tan\theta-q\sec\theta$ | $4(D_t-12)_+$ |
| Horizontal | Upper | $S+q\sec\theta-d\tan\theta$ | $4D_t$ |

For the last two rows the second derivatives are respectively
$$
 -C-q\sec\theta+2(d-S)\sin\theta/\cos^3\theta,\qquad
 -S+q\sec\theta-2(d-S)\sin\theta/\cos^3\theta .
$$
Use $C+q\sec\theta\ge2q=48$ and $q\sec\theta\ge S$. The two tables give the constants in `COTREM` and `TANREM`. The code subtracts two length ticks from the rounded lower sine length when calculating $D_t$, rounding the required distance upward.

## Decision and subdivision

Both the first-order method and the paired-line method supply independent lower bounds. The code may omit the latter on later tilt slabs. It accepts a box only on a strictly positive lower bound for mass minus one or when the centre is outside the required quarter throughout the box. Split scores, including those using $V_j$, affect only which axis is bisected. Both closed halves are searched. Failure to resolve a start is reported as an open box and prevents acceptance.
