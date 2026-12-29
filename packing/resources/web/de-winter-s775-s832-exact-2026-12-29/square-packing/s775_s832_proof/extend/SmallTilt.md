# Area variation at small tilts

Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter. These estimates are inherited from the earlier side-30 and side-41 verifier, based on asa.jp’s method.

The `sharp` routine in [verify.c](../verify.c) handles the smallest tilts. On the slab $0\le u\le1/64$ it is used whenever the smaller unsigned edge slope is below $1/8$ cell or below $2\max(r_x,r_y)$. It is also a fallback if that slope minus the motion allowance $m$ is below $1/16$ cell. On all subsequent slabs $S\ge 24\sin(2\arctan(1/64))-2\epsilon>0.749$ and $m<0.376$, so the fallback cannot occur there. This note uses the same conventions as [AllTilts.md](AllTilts.md) and [CHECK24.md](CHECK24.md).

## Cell changes along a straight path

Write $q=24$, $\epsilon=2^{-48}$ cell, and $\tau=2^{-58}$ for one edge-parameter tick. Join the box centre to a test point by linear interpolation of lower-left coordinates and angle. Let $\lambda$ vary from zero to one along the path. On a given reference edge, use the same normalized parameter $t\in[0,1]$ as in the area quadrature.

For each coordinate let $h$ denote its position radius and set

$$
m=\epsilon\left\lceil qh_\theta/\epsilon\right\rceil+8\epsilon,\qquad r=h+m.
$$

The reference edge is affine with endpoints rounded to 48 fractional bits. Each vertex coordinate relative to the bounding box is one of $0,C,S,C+S$, with $C=q\cos\theta$, $S=q\sin\theta$. Its angular derivative has absolute value at most $q$. The reference endpoint error is below $4\epsilon$, so every moving edge coordinate differs from the affine reference coordinate by at most $\lambda(r-8\epsilon)+4\epsilon$.

The original traversal assigns one reference cell to each subinterval $[a,b]$ of $t$. At most 26 successive crossing-time floors shift a crossing by at most $26\tau$. The corresponding coordinate shift is below $\epsilon$, since $26q\tau<\epsilon$. The direction with a very small step in space can saturate its time-to-next-crossing at eight, which is outside the integration range. Thus the affine reference coordinate lies inside the assigned cell up to an error below $\epsilon$. Since `prepare` requires $r<1$, at any fixed $t,\lambda$ each coordinate can move at most one cell away from its assigned cell.

Use the coordinate with smaller absolute edge slope first. On the first tilt interval the two absolute slopes are the rounded $S,C$, where $C>23$ cells. For a nearly vertical edge change the column first, then the row. For a nearly horizontal edge change the row first, then the column. The triangle inequality bounds the density difference by the sum of those two jumps. The first jump uses the exact adjacent-cell difference at the assigned other coordinate, given by `jump[0]`. The second jump uses `jump[1]`, the largest adjacent-cell difference over the three possible other-coordinate cells. The table is symmetric under exchange of axes. No crossing out of the board is possible in the tested region.

## Integrating the two jump contributions

For a fixed slow-coordinate cell boundary, let $d(t)$ be the signed inward distance of the affine reference coordinate from that boundary. The endpoint values $d_0,d_1$ used by `sharp` are formed after flooring the reference coordinate and differ from the true affine endpoint distances by at most $\epsilon$. The linear interpolation $\tilde d(t)$ of these two computed values has the same error bound. A change across this boundary implies $\tilde d(t)\le\lambda r+8\epsilon$. Consequently the measure of the set of possible $\lambda$ is at most

$$
\min\!\left(1,\frac{(r+8\epsilon-\tilde d(t))_+}{r}\right).
$$

Before the cap, this function is convex in $t$. Its mean is bounded by the endpoint trapezoid, and also the capped mean is at most one. Taking $p=(r+8\epsilon-d_0)_++(r+8\epsilon-d_1)_+$ gives an integrated crossing measure bounded by $(b-a)\min(1,p/(2r))$. In length integers, `inv` is the ceiling of $2^{62}/r$. The code takes the ceiling of $p\,\mathrm{inv}/2^{31}$, which bounds $2^{32}p/(2r)$ from above, caps it at $2^{32}$, and rounds the product with the segment width upward. Opposite boundaries are handled separately.

On the fast coordinate, a change across a fixed boundary can only occur in a segment of parameter length at most $(\lambda r+8\epsilon)/C+26\tau$. This follows by the nonzero affine slope and the fact the assigned subinterval lies on just one side of the crossing up to the traversal error. The endpoint test with $r+8\epsilon$ includes every such change. Averaging over $\lambda$ gives $r/(2C)+8\epsilon/C+26\tau$. In parameter ticks, the part after the first term is at most $8\cdot 2^{10}/23+26<383$. The existing traversal radius is $\lfloor 2^{58}r/C\rfloor+64$ and never saturates on this coordinate. The code halves that integer and adds 4096 ticks, then caps the result at the segment length.

Multiplying each crossing measure by its density jump and summing gives $J_i$ bounding the integral of $|g_{i,\lambda}(t)-\bar g_i(t)|$ over $t,\lambda$ for edge $i$. This is sufficient because gradients are integrated along the same straight path to the test point.

## The angular coefficient

For each edge the angular term uses $(A_i-q^2t)g_i(t)$, where $A_i$ is one of $S^2,SC,C^2,q^2-SC$. Its angular derivative in $A_i$ is bounded by $q^2$. The rounded reference $\widehat A_i$ has error below $100\epsilon$. Thus $q\max(r_x,r_y)$ covers both this error and the variation in $A_i$ along the path, since $8q>100$.

The code bounds $|\widehat A_i-q^2t|$ on a segment by the maximum at its two endpoints. It truncates $\widehat A_i,a,b$ to 16 fractional bits and adds $q^2+2$ units at that scale. It then adds $q(\lfloor2^{16}\max(r_x,r_y)\rfloor+1)$ for angular movement. Multiplication by the segment jump sum and accumulation give the bound on the angular jump term. The jump sum has 32 density and 58 parameter fractional bits. The extra 16 coefficient bits are accounted for by the shift of 28 into `e->W`, followed by the existing shift of 34 into the 44-bit tick scale. Both shifts round up. The movement against the unchanged reference density is handled by the opposing-edge argument in [AllTilts.md](AllTilts.md).
