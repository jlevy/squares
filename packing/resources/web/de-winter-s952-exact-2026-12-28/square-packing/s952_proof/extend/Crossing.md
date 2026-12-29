# Averaging the area error over a displacement

This note gives an alternative bound for the area term in the side-31 checker. Use cells as length units, $q=24$ cells per tile side and $\epsilon=2^{-48}$ cell. The symbols $h_x,h_y,h_\theta$ are the box radii in position and angle. The area density minus one is $g$. All positive upper bounds below are rounded up.

## One grid line on one edge

Fix a position in the box with positive tilt. Join the centre to this position by linear interpolation of the lower-left coordinates **and the angle**, with parameter $0\le\lambda\le1$. On an edge use $0\le t\le1$ and denote the rounded reference coordinates by
$$
x(t)=x_0+d_xt,\qquad y(t)=y_0+d_yt.
$$
Write $x_\lambda,y_\lambda$ for the exact moving coordinates. Put
$$
m=\epsilon\left\lceil qh_\theta/\epsilon\right\rceil+8\epsilon,\qquad
r_x=h_x+m,\qquad r_y=h_y+m.
$$
The implementation calls $m$ the motion allowance. Each coordinate of a vertex relative to the bounding box is one of $0,C,S,C+S$, with $C=q\cos\theta$ and $S=q\sin\theta$. On $[0,\pi/4]$ the absolute angular derivatives are at most $q$. Each rounded reference vertex coordinate has error below $4\epsilon$. Interpolation along the edge thus gives
$$
|x_\lambda(t)-x(t)|\le\lambda(r_x-8\epsilon)+4\epsilon,
$$
and similarly for $y$.

Consider each internal integer grid line $x=k$ between the two reference endpoint abscissae expanded outwards by $r_x$. Put
$$
t_* = \operatorname{clamp}((k-x_0)/d_x,0,1),\qquad
D_x=\min(1,r_x/|d_x|).
$$
A positive tilt and a nonzero rounded sine give $d_x\ne0$. All moving and reference edges traverse the coordinate in the same direction. At each $\lambda$ the sets of $t$ on a specified side of the line are therefore nested initial intervals or nested final intervals. Their difference lies on one side of the reference crossing, with length at most
$$
\frac{\lambda(r_x-8\epsilon)+4\epsilon}{|d_x|}.
$$
Indeed, a side change requires the reference abscissa to be within the displacement of $k$. The same bound holds when the crossing is outside the edge, with the nearest endpoint used for $t_*$.

The rounded grid traversal can shift a reference crossing by at most $\tau=25\cdot2^{-58}$ in $t$, from at most 25 successive floors. This changes the length estimate by at most $\tau$ and the reference position by less than $q\tau<\epsilon$. The bound thus remains valid for the assigned cell indices on replacing $4\epsilon$ by $8\epsilon$. No grid line outside the expanded range can contribute. Every change has $|t-t_*|\le D_x$. Integrating the length bound over $\lambda$ and using the unit length of the parameter interval gives
$$
W_x=\min\left(1,\frac{r_x+8\epsilon}{2|d_x|}\right).
$$
The cap at one is applied after averaging the linear estimate.

## From changes of cells to changes of density

Use a path of cell indices that changes the column first and the row second. At $x=k$ the relevant jump is
$$
M_k=\max_j |g(k,j)-g(k-1,j)|.
$$
It suffices to take the maximum over valid rows within $B$ of $\lfloor y(\widehat t_*)\rfloor$, where $\widehat t_*$ is the computed clipped crossing and
$$
B=\left\lceil r_y+|d_y|D_x+1024\epsilon\right\rceil.
$$
Indeed, the reference coordinate varies by at most $|d_y|D_x$ between $t_*$ and $t$, and the moving coordinate differs by at most $r_y$. The extra margin covers the reference cell assignment, the crossing-time error and evaluation of the ordinate. Even a further truncation of $\widehat t_*$ by $\epsilon$ changes that ordinate by at most $24\epsilon$. The same argument with coordinates exchanged covers horizontal crossings at the **moved** column. This telescoping path accounts for diagonal cell changes.

Let $\bar g_i(t)$ be the reference density assigned by grid traversal on edge $i$, and $g_{i,\lambda}(t)$ the exact moving density. Summing $M_k W_x$ over vertical lines and its counterpart over horizontal lines gives
$$
J_i\ \ge\ \int_0^1\!\int_0^1 |g_{i,\lambda}(t)-\bar g_i(t)|\,\mathrm dt\,\mathrm d\lambda.
$$

## Angular coefficients and the final bound

For the four edges in checker order write
$$
(A_1,A_2,A_3,A_4)=(S^2,SC,C^2,q^2-SC).
$$
Their values lie in $[0,q^2]$ and their angular derivatives are bounded by $q^2$. The angular derivative of the area term on edge $i$ is the integral of $(A_i-q^2t)g_i(t)$. For a crossing in the $x$ coordinate, use the coefficient
$$
P_{ik}=\min\left(q^2,\,|\widehat A_i-q^2\widehat t_*|+q^2D_x+qm\right).
$$
Here $\widehat A_i$ is evaluated at the rounded reference angle data. The rounded $C,S$ differ from the true lengths by less than $2\epsilon$ because the half-angle formula floors $u^2$ to 62 bits before flooring lengths to 48 bits. Their rounded products differ by less than $100\epsilon$. The expanded range spans fewer than 26 cells, so at most 26 time floors enter the computed crossing. With $|\widehat t_*-t_*|\le26\cdot2^{-58}$, the total coefficient error is below $100\epsilon+q^2\cdot26\cdot2^{-58}<115\epsilon$. The allowance $qm\ge q^2h_\theta+192\epsilon$ covers this error and the variation of $A_i$ along the path. For a crossing time also truncated to 48 bits add $1024\epsilon$ inside the second argument of the minimum. Thus $P_{ik}$ bounds $|A_i(\theta_\lambda)-q^2t|$ wherever this crossing contributes.

Let $J_i^\theta$ be the sum defining $J_i$ with each summand multiplied by its own $P_{ik}$, using $D_y$ for horizontal crossings. Put $I=\sum_i|\int_0^1\bar g_i(t)\,\mathrm dt|$ with an upward rounding allowance. The integrated gradient variations satisfy
$$
\begin{aligned}
V_x&=(\widehat C+m)(J_1+J_3)+(\widehat S+m)(J_2+J_4)+mI,\\
V_y&=(\widehat S+m)(J_1+J_3)+(\widehat C+m)(J_2+J_4)+mI,\\
V_\theta&=\sum_i J_i^\theta+qmI.
\end{aligned}
$$
In each case expand the difference of the moving and reference integrands as the moving coefficient times the density change, plus the coefficient change times the reference density. In the angular term the $-q^2t$ cancels in the coefficient change. This explains both the angle allowance inside $P_{ik}$ and the final $qmI$.

If the displacement is $\Delta$ and $G$ is the reference area gradient, integration of the directional derivative gives the lower bound
$$
F(\text{centre})+G\cdot\Delta-\sum_{j\in\{x,y,\theta\}}h_jV_j.
$$
The centre value and gradient still require their rounding allowances. The linear part can be combined with the line masses before minimization. Averaged variations suffice because this is an integral along a single straight path to each tested position. A pointwise bound on the derivative at the endpoint would require a separate estimate.

## Grid traversal in `verify31.c`

For negative $d_x$ the checker reverses the edge, replacing $t$ by $1-t$ and $A$ by $q^2-A$. This preserves the absolute angular coefficient. Diagonal symmetry of the density table permits the same lookup for the two coordinates. The jump tables take maxima over radii $1,2,4,8,16,32$ by repeatedly extending the preceding interval on both sides. Since $r_y<1$ and $|d_y|\le24$, the largest table suffices. When the ordinate is farther than the full uncertainty from both boundaries of its cell, only that cell is needed.

In the `crossings` routine, reversing an edge makes the relevant component positive. In the case $|d_x|\ge2$, the expanded crossing times lie in $[-1/2,3/2]$ and the step is at most $1/2$. For the smaller components where the routine is also used, the clipping argument below applies.

The angular guard in the code uses $q\max(r_x,r_y)+4096\epsilon$, which dominates $qm+1024\epsilon$. Rounding the angular sum up before multiplying by the averaged width preserves the upper bound. These details concern the variation terms only. The centre quadrature and the line bounds retain the allowances in [CHECK24.md](CHECK24.md).

## Choice of bounds in `edge`

On the first starting interval $0\le u\le1/64$ and its descendants, the checker uses the original pointwise bound throughout, with $J_i^\theta=q^2J_i$. A pointwise bound holds after averaging. The following rules apply to the other starting intervals.

Let $d=\min(|d_x|,|d_y|)$ for the rounded edge. For $d\le1/8$ the code uses the original pointwise bound. For $1/8<d<2$ it computes both estimates and takes the smaller value separately for each edge's $J_i$ and $J_i^\theta$ (stored as `J` and `W` with their respective scales). For $d\ge2$ it uses the crossing estimate alone. Each pair of estimates bounds the same nonnegative integral along the same displacement, so their two minima are simultaneously valid. Both branches use the same reference cell assignments. Wherever crossings are used the step is less than eight, and the initial crossing time exceeds $-8$ because $r_x,r_y<1$. A positive initial time above eight is clipped to the endpoint $1$ both before and after saturation. All later times in that coordinate are larger still. Thus the enlarged range of angles preserves the time estimates. The modified choice of subdivision axis leaves the union of the child boxes unchanged.
