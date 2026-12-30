# Sharing intersection areas across translated center boxes

Many witnesses use the same grid knots, translated by whole units, with different densities in each cell. The checker in `group.h` shares the area calculation for geometrically identical cells. Every translation still has its own mass sum and its own pass test. No periodicity of the **density** is assumed.

## Covering the center domain

As in the original area proof, write $G=2^{30}$ for the coordinate scale and $M=2^{48}$ for the mass scale. In either coordinate the root interval $[a,b]$ eligible for this routine has $0\le a\le G$ and $4G\le b\le 12G$. Cover it by the lower edge $[a,G]$ and all whole intervals $[iG,(i+1)G]$ for $1\le i<\lceil b/G\rceil$. If $a=G$, the edge is already covered by its neighbor. The last whole interval can extend past $b$. The Cartesian products cover the closed root. The single-box routine handles other domains, including the thin strip mode.

Group together products of the same two interval types. Subtract the left integer multiple of $G$ on both axes to give every member the same local box. This subtraction is zero on a lower edge. Recursion covers both halves of any spatial split. An angle split visits every child and only clips a lower edge using that angle's existing necessary lower bound. On other axes the unchanged interval is a permissible enlargement.

When a translated box overhangs the root, a successful test on the enlarged box proves the required subset. For an unresolved translation, compare the lower coordinates after translation with the original upper coordinates of the root. Drop the translation only if one lower coordinate strictly exceeds the corresponding root upper limit. Thus every point on the edge remains covered. On switching to individual verification, intersect the translated box with these same upper limits. If there are too few repeated shapes, if a guard fails, or if a group is small, the single-box traversal can cover the unsplit root or the affected part.

In an individual translated box, subtract its translation from each inward-rounded cell. Equal ordered quadruples of endpoints give a shared intersection calculation. A cell used in one box need not exist in another. Missing cells contribute zero. A repeated quadruple **within** a box disables grouping there. Cells more than one unit away in either coordinate may be dropped because tile half-spans are less than one unit. More generally, dropping a nonnegative contribution is safe. Each original row occurs at most once in any given translation.

Each cell carries one bit per translation that has an original row for it. At most 121 translations fit in one group. Every bit index lies between 0 and 120, so a 128-bit unsigned mask suffices. A cell absent from all currently active translations can be skipped. The support sums use the current list order, while original rows, weights and inherited credit use the corresponding translation identifiers. A child receives only unresolved identifiers.

The group stores the original row index for each translation and cell. For an enclosure test the common rectangle extends one lattice tick beyond each inner boundary. The checker verifies that it contains each actually used outward-rounded rectangle. Enclosure credits that translation's original whole-cell mass, rounded down in units of $1/M$, and removes the cell on that branch. Descendants inherit the credit only because the parent test applies to all of their true tiles. A switch back to the single-box traversal adds the translation back to the box, passes the same inherited sum, and passes only remaining original rows. Partial support values are discarded on this switch.

## One bound for a box

Use the original inner polygon for the current angle. For each inward-rounded cell, let $A(p)$ be the area of its intersection with that polygon translated to center $p$, in units of $1/M$. The existing integer clipper is called at **unit density**. The four-position linear cut and paired vertex cache described in [the implementation note](NOTES.md) apply unchanged to this density. At the four corners $p_j$ it returns lower bounds on $A(p_j)$. Let $v_j$ be the floor of the square root of that integer result. If any $v_j=0$, omit this cell from the current bound. Otherwise any representation $p=\sum_j\lambda_jp_j$ with nonnegative weights summing to one satisfies

$$
 A(p)\ge\left(\sum_j\lambda_jv_j\right)^2 .
$$

Indeed, the intersection is convex in the same sense used in the original triangle calculation. The weighted Minkowski sum of the four nonempty corner intersections lies within the intersection at $p$. Apply the planar Brunn–Minkowski inequality. Crucially, one choice of $\lambda$ works for every cell. Each cell has its own integer $q=\lfloor(\sum_jv_j)/4\rfloor$. From the nonnegativity of a square,

$$
 \sum_j\lambda_j T_j\le\left(\sum_j\lambda_jv_j\right)^2,\qquad T_j=q(2v_j-q).
$$

For that translation let $d$ be the original density integer, rounded down in units of $2^{-32}$. Choose a cell shift $s$ as below. The checker multiplies

$$
 w=\left\lfloor d/2^{26-s}\right\rfloor,\qquad
 t_j=\left\lfloor T_j/2^s\right\rfloor .
$$

Some $t_j$ can be negative. Rounding them toward minus infinity and using $w\ge0$ gives

$$
 \sum_j\lambda_j w t_j
 \le \frac{w}{2^s} \sum_j\lambda_j T_j
 \le \frac{w}{2^s} A(p)
 \le \frac{d}{2^{26}} A(p).
$$

The last step uses the nonnegative area. This order matters for signed coefficients. The rightmost expression is the intersection area multiplied by the rounded-down density in units of $2^{-54}$ and is at most the true cell contribution in those units.

Sum the four coefficients separately over the live cells of one translation. A convex combination of the four sums is at least their minimum. A box therefore passes for that translation if the minimum plus $64$ times the inherited mass is at least $2^{54}$. Other translations still require proof. If unresolved, they are subdivided or checked individually. The least successful bound is converted down to the original units for reporting. Counts of traversal nodes and leaves describe the shared computation and generally differ from an independent traversal of each translated box.

## Integer range and reuse

The routine groups cells of side lengths at most $G$ in each coordinate. Let $B\le M$ be the inward cell's unit-density full area rounded down. The code checks the returned area lies in $[0,B]$, so $v_j,q\le2^{24}$ and $-B\le-q^2\le T_j\le v_j^2\le B$. The smallest shift with $\lfloor B/2^s\rfloor<2^{27}$ satisfies $0\le s\le22$. Thus $|t_j|\le\lceil B/2^s\rceil\le2^{27}$. Negative division uses the identity $\lfloor x/2^s\rfloor=-1-\lfloor(-1-x)/2^s\rfloor$ for $x<0$. The density weight must fit a nonnegative signed 32-bit integer.

For each translation a 128-bit guard sums the larger of the absolute coefficient bound $w\lceil B/2^s\rceil$ and the scaled original whole-cell mass for each input row. If this exceeds the maximum signed 64-bit integer, the routine declines to group. A row is either absent, credited whole, or used once for a partial bound. The guard therefore bounds all signed partial sums and the test including inherited credit. Relative coordinates are translated together, preserving the original clipper's displacement bounds. Every retained inner cell intersects $(-G,2G)$ on both axes and has width at most $G$. On a local box in $[0,G]^2$ this gives displacements within $3G$. The clipper uses its wide arithmetic when a displacement exceeds $2G$.

Only integer translations and cell data persist between roots. They depend on the input grid and the ceilings of the two upper limits in tile units. The lower limits and edge lengths are read afresh. Call `periodic_cover::reset()` whenever the input grid changes. A change to either ceiling also invalidates the groups. There is no reuse of vertex values across angles or roots. During spatial bisection the four parent values and two lazy split-line values are valid only for the same cell and direction, as in the original split cache. Any angle change starts without those values.
