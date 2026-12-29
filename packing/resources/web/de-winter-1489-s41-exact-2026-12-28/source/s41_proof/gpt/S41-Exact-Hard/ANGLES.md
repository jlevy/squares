# Angular reduction from the common enclosure

This argument concerns the 15 tilted squares in the labelled input
\(\text{united/E.remain}\). Its hypotheses are that each physical centre
belongs to the polygon recorded for its angle bin, that interiors are
disjoint and that the board is centred with half-side at most
\(H=6.92669309446881/2\). The construction of this enclosure and the final
exclusion or rigidity argument are separate stages.

## Branches and verified directions

Use the fixed grid deductions of coregrid/CAPS.md at the rational H above.
An A in the first position means the point constraint on square 38 at
\((H-4,H-2)\). A B there means that the rightmost vertex has abscissa at
most \(H-4\), which leaves only bins 86 through 91 inclusive.
The second position chooses the separating direction of 29 towards 31.
A means \(k=2\) and B means \(k=1\). These alternatives may overlap.
The AA and AB filtrations use reduce_angles.py. BA and BB require the
separate certificates in coregrid. Neither pair of cases suffices alone.

Write \(J(x,y)=(-y,x)\), \(e=(4/5,3/5)\), \(n=J^k e\),
\(t_i=\tan(\theta_i-\arg e)\), \(s_i=\sqrt{1+t_i^2}\) and \(h_i=s_i/2\).
Here \(\theta_i\) is the angle in the original input grid, so this slope
differs in general from the slope relative to an exact reference packing.
For a centre \(P_i\) let
\(Y_i=Jn\cdot P_i\) and \(D_i=(n+t_i Jn)\cdot P_i\).
At grid cut \(u=\mathrm{CUT}[a]/4096\) the unit normal is
\((c,r)=((1-u^2)/(1+u^2),2u/(1+u^2))\). Hence
\(t=(4r-3c)/(4c+3r)\), \(s=5/(4c+3r)\), all rational.
The input checks ensure \(|t|<1\) and strict ordering of the cuts.

The point inequalities have the form \(D_i+h_i\le(n+t_iJn)\cdot T\).
The wall and line inequalities use the indicated signed coordinate of
the centre plus \((c+r)/2\). The exact premises for these constraints are
the grid and chord checks. For the directed pairs below, the separator
test described in coregrid/PROOF.md excludes all other directions. The normal
from i towards j can be the indicated axis of either square. Equivalently,
the outward normal of j pointing towards i has index \(k+2\bmod 4\).

| k | Directed pairs i to j, common to all branches |
| --- | --- |
| 1 | (26,27), (28,29), (29,30), (30,32), (31,33), (32,34), (33,35), (34,39), (35,40), (34,38), (35,39) |
| 2 | (26,28), (27,29), (27,30), (30,31), (36,37), (38,39), (39,40), (26,29), (32,33), (34,35) |
| 3 | (37,39), (36,38), (36,39), (37,40) |

Add (29,31) with the branch direction. The test is on the full input,
so it persists on every subset. A direction can be discarded only when
the necessary projection inequality fails for every pair of bins. For
overlapping bins the required doubled separation is at least 2. Otherwise
the support of the other square has fixed corner throughout, with minimum
over its angle at an endpoint by concavity. For the varying axis itself,
any interior unit direction is a positive combination of endpoint unit
directions with coefficient sum at most \(\sec(w/2)\), where the bin width
\(w\le68/4096\). The threshold \(0.9999<\cos(w/2)\) is therefore conservative
for a unit right side after subtracting the other corner term.

## The two facing edges

At transverse position \(y=Jn\cdot X\), the two supporting lines have
axial coordinates \(D_i+h_i-t_i y\) and \(D_j-h_j-t_j y\). Their
respective finite edges have lower and upper transverse endpoints

\[
 b_i=Y_i+(t_i-1)/(2s_i),\quad u_i=Y_i+(t_i+1)/(2s_i),
 \qquad b_j=Y_j-(t_j+1)/(2s_j),\quad u_j=Y_j-(t_j-1)/(2s_j).
\]

All four endpoint extrema over a bin follow from the two angle endpoints
and polygon vertices. Indeed the derivative of
\((a t+b)/(2\sqrt{1+t^2})\) is \((a-bt)/(2(1+t^2)^{3/2})\), of constant
sign here for \(a,b\in\{-1,1\}\).

Put \(d=t_i-t_j\) and \(F=D_i-D_j+h_i+h_j\). With an i-axis separator,
the two j vertices give \(F\le d b_j\) and \(F\le d u_j\). With a j-axis
separator use \(b_i,u_i\) instead. Define
\(B_i=\sup b_i,\ B_j=\sup b_j,\ C=\max(B_i,B_j)\) and
\(R=\min(\inf u_i,\inf u_j)\) in the current enclosure. Then

\[
 F\le Cd\quad(d\ge0),\qquad F\le Rd\quad(d\le0).
\]

This conclusion also holds for \(C>R\). In that event, if the possible
range \([x,y]\) of d straddles zero, the upper bound is convex, hence
below the secant with slope \((Cy-Rx)/(y-x)\) and intercept \((R-m)x\)
where m is this slope. For a known sign the corresponding single
linear inequality suffices.

For (34,39) and (35,40) the additional strip test uses \(k=1\) and proves
\(\sup b_i<\inf b_j\le\sup b_j<\inf u_i\). The j vertex at \(b_j\)
is corner 1, with offset \((e_j-Je_j)/2\) for the actual unit direction
\(e_j=(\cos\theta_j,\sin\theta_j)\). Even when the separator belongs to j,
the i edge has a point at that same transverse coordinate. Evaluating the
j separator on that point gives the required axial ordering there.
Consequently \(F\le d b_j\) in both cases. This is precisely the corner
comparison against the actual face of i, independent of the coordinate
frame chosen in the later rigidity argument.

## Admissible interval adjustments

Only the case \(C\le R\) needs adjustments. The base inequality is
\(L=F-Cd\le0\). Partition the span of both labels' remaining slopes at
the two extreme endpoints. The certificates in this release use a single interval per pair. The argument below permits subdivisions at bin endpoints as well. For an interval \([l,r]\) write
\(a(t)=\min(r-l,\max(0,t-l))\), \(p(t)=r-l-a(t)\). Two choices are

\[
 I=(R-C)(a(t_j)-a(t_i)),\qquad
 G=\min(\gamma,C-b_j)p(t_j)-\gamma p(t_i),
 \qquad 0\le\gamma\le C-B_i .
\]

The certificates use one G choice where applicable, with the largest allowed value of gamma. If the multiplier of L is
\(\lambda\), the sum of all nonnegative I and G multipliers on **each**
interval must be at most \(\lambda\). This permits a different mixture
on each interval. In general an adjustment alone need not be nonpositive.

For \(d\ge0\), put \(m=\min(C-b_i,C-b_j)\). We have \(L\le-md\),
\(I\le0\), and each G is at most
\(m[p(t_j)-p(t_i)]\). The bracket is the length of the portion of
\([t_j,t_i]\) in this interval. Summing the weighted adjustments over
the partition costs at most \(\lambda m d\). For \(d<0\), every G is
nonpositive and I equals \(R-C\) times the corresponding length in
\([t_i,t_j]\). Their weighted sum is at most \(\lambda(R-C)(-d)\),
cancelled by \(\lambda L\le\lambda(R-C)d\). This proves the combined
inequality for every permitted set of multipliers.

## Why endpoints, vertices and downward rounding suffice

Fix the centre in one bin and write its t interval as \([a,b]\).
Each occurrence of \(h(t)\) has nonnegative coefficient. Since
\(0\le h''(t)\le1/2\), the chord of h minus \((b-a)^2/16\) is a lower
bound. The wall support \((7+t)/(10\sqrt{1+t^2})\) is concave in the
checked range because its second derivative is
\((-7-3t+14t^2)/(10(1+t^2)^{5/2})\). Its chord suffices on \([-1/2,1/2]\). For bins outside this interval the code uses the smaller endpoint support, valid since cosine plus sine is concave in the first quadrant. All partition
knots are grid boundaries, so neither a clip nor a p changes its affine
piece in a bin interior.

For the j part of a G term, put \(q(t)=C-Y_j+(1+t)/(2\sqrt{1+t^2})\).
The code permits G only when the slopes lie in \([-1/4,0.29]\). Then

\[
 q'(t)=\frac{1-t}{2(1+t^2)^{3/2}}\ge0,\qquad
 q''(t)=\frac{-1-3t+2t^2}{2(1+t^2)^{5/2}}\le0 .
\]

Below l the product \(p q\) is a nonnegative constant times q. Inside
\([l,r]\) its second derivative is \(p q''-2q'\le0\). Above r it
vanishes. Thus on each bin the j term \(\min(\gamma p,p q)\) is
concave as the minimum of two concave functions. At fixed t it is also
concave in the centre, being the minimum of affine functions. The i term
is affine within each bin. No extra interpolation cost is needed for G.

After the chord replacements, the weighted expression minus a signed
target slope is bounded below by the smaller of its two endpoint values
at the same centre. At either endpoint its minimum over the polygon is
attained at a vertex. Thus the minimum over these samples is a valid
lower bound. It suffices to have concavity in the two variables successively.

Write \(S=10^{12}\), the nonnegative integer weights as \(w_m\), and the
per-label contribution of row m at a sample as \(v_{mi}\) after the
replacements. The actual row multiplier is \(w_m/S\). Write \(f_i\) for
the signed target slope at its label and zero elsewhere. The integer

\[
 N=\sum_i\min_{\text{samples of }i}
 \left(\lfloor-S^2 f_i\rfloor+
       \sum_m w_m\lfloor S v_{mi}\rfloor\right)
\]

satisfies \(N/S^2\le\sum_m(w_m/S)\,\mathrm{row}_m-f\le-f\) at every
feasible pose, with \(f=\sum_i f_i\). This uses mathematical floor also for
negative inputs. Rounding down individual contributions before weighting
is safe because the weights are nonnegative. It is performed on sample
values after the concavity argument. No concavity of a floor function is
assumed. The interval multiplier limits are checked exactly on the weights.

Use integer labels, target signs, row indices and weights in the JSON
records. In particular a floating-point sign could convert the target
calculation to floating-point arithmetic. Restricting the lookup to the union of listed row indices leaves the weighted sums unchanged.

A bin is deleted only if its minimum signed target slope is strictly
above \(-N/S^2\). A preliminary unary filter similarly deletes a bin
only when the lower bound on a necessary left side is strictly positive.
These operations preserve all physical solutions, including boundary
ties. Each pass may reuse the enclosure from its start for all targets.
The next pass rebuilds the extrema on the retained bins. Solver proposals
are dispensable once the integer certificates are available.

For the next stage the retained bin records are copied from the original
enclosure with unchanged polygons. The endpoint checker must read these
regenerated outputs or files verified to contain them. This note proves
the reduction rule and the interface conditions. Verification of the
actual certificate data and of the subsequent endpoint exclusions is
required separately.
