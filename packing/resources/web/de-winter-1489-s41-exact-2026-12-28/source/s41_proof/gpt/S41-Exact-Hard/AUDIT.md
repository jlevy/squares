# Audit of the paired comparison

## Status

Both eng.h headers here contain a conservative replacement for the provisional crossing screen. The earlier diagnostic compared the old and new rules on the paired cases. This code uses only the replacement. The original, unpatched code for unrelated proof stages has not been recertified.

The estimates below apply to the paired comparison. The header covers at most twelve extra subdivisions for mode 0, and eight for mode 1. Mode 1 repeats up to six rounds of 1,000 propagation steps per subdivision. For this longer path the loose position growth estimate of 33 grid units per step gives a coordinate bound below 14,000,000, still below 2²⁴. The projection bounds below can alternatively be checked from actual vertices during replay. Numerical estimates for the separately replayed tree contractions are outside this review.

## The provisional crossing issue

Let a polygon edge be p + t(b−p) for 0 ≤ t ≤ 1, with p rejected and b kept. A half-plane is satisfied when its affine gap is nonnegative. Clipping against the union of half-planes requires the earliest crossing along this edge.

In `send` the original loop screened fine directions by two adjacent coarse directions. A fine direction that passes at a point requires at least one of its coarse neighbours to pass there, except in specially handled angle intervals. The original code required the *same* coarse direction to pass both at b and at the current provisional crossing. The implication at one point does not imply this stronger statement.

For example, consider affine coarse gaps L = 2−3t, R = −3+5t, and a fine gap (L+R)/2. At t = 0.55 only L passes. At t = 1 only R passes. The fine gap passes from t = 0.5. Scaling all gaps and subtracting a small positive margin from the fine gap preserves the issue. This example tests the logic of screening. It does not show that the engine produced those thresholds on a particular packing.

The replacement enumerates **every** coarse direction passing at b. In the 192/48 grid a vector of eight consecutive fine directions covers the coarse ray and the three intervening fine directions on each side. The extra lane can only add tests. Explicitly handled intervals and the cached vector are tested separately. The current provisional crossing is only used to take minima, or to stop once it reaches zero. This removes the need to prove a common passing neighbour at two points.

## Paired mask proof

Use the supplied mark-cover lemma at side 6.9267. A nearest mark in the square's own infinity norm lies strictly inside the square because 0.4944 < 0.5. Hence the assignment is injective even when ties occur. Do this independently on the two grids. Every packing gives a bijection between occupied marks on the two grids by following the physical squares.

The grid has both axis reflections as symmetries. After normalizing the first mask by one common isometry, the other mask is a representative acted on by two independent signs and a quarter-turn. Replacing both signs by their negatives reverses the turn, so one reflection sign and either turn suffice. Interchanging the grids amounts to rotating the whole problem by a right angle. This proves the coverage used by `audit.py`.

Each unpaired root starts with at most one convex polygon per mark and bin. Propagation only replaces or deletes polygons. A quarter-turn preserves the physical angle modulo a right angle, so a packing has one common bin on both sides. A point on a bin boundary is covered by the closed inequalities for either adjacent bin. The rotation preserves integer coordinates and counterclockwise order. In `compat`, an edge can separate only if all vertices of the other convex polygon lie strictly outside its closed half-plane. The following clips use the same half-planes. Each intersection polygon carries its second mark as a tag. Propagation can keep several polygons in one bin because the support minima are taken over **all** polygons. A bin-specific hint selects only the first test to try.

Any packing supplies a perfect matching of those tags. Given a perfect matching, contract each matched edge and direct each candidate edge from its matched target to its proposed target. Its use in a second perfect matching requires a directed cycle by the alternating-cycle decomposition. Conversely such a cycle can be flipped. Thus the transitive-closure test drops only impossible edges. After pruning there is no need to iterate to convergence for soundness. Binary splits partition the surviving bin indices. A cap on iteration or depth may keep extra possibilities.

## Geometric inequalities in the inherited kernel

Let H = 2,000,000 be half the side of a unit square in scaled coordinates. Fine direction j has integer vector F and length L. For a fine angle bin of width w with adjacent cuts differing by d, the formula for twice the arctangent gives w ≤ 2d/4096. Thus

    cos(w/2) ≥ 1 − d²/(2·4096²).

The code's `inc` is the floor of H L times the right side. A unit vector within a bin is a nonnegative combination of its endpoint unit vectors with coefficient sum at most sec(w/2). A positive lower bound H on a projection at the actual direction therefore implies a projection at least H cos(w/2) at some endpoint. A homogeneous inequality with zero right side needs no loss factor.

* The nearest-mark distance bound is valid at some endpoint for each directed axis, since the coefficient sum is at least one. For an occupied neighbouring mark, the mark must be outside the current square, so some endpoint reaches the `inc` threshold. For an unused mark, each signed component of the assigned mark's displacement must be bounded by some signed component of the unused mark's displacement. The identical signed axis may be omitted only when its difference is strictly positive at both endpoints. These are the three static rule types in `setup`.
* The square's projection radius in a fixed direction is H times the sum of absolute projections of its two unit axes. On an interval free of changes of supporting corner, its minimum occurs at an endpoint by concavity. Every fine grid direction is either at a bin endpoint or outside the bin's interior modulo a right angle. This justifies the endpoint minima in `ax` and the wall bounds.
* Two squares with disjoint interiors have a separating normal parallel to an axis of one square. If their angles are in different bins, the opposite square has a single supporting corner throughout the first bin, including a possible tie at the endpoints. Apply the projection lemma above to that corner relative to the first centre. For equal bins, separation implies centre displacement at least 2H along a separating normal. Some common bin endpoint reaches at least 2H cos(w/2). The `inc` terms on both sides cover this case.
* In `cap`, the support minimum over centre polygons is bounded below using vertices. The rotating-calipers sweep follows the minimizing vertices counterclockwise. Each group advances the direction by less than π and evaluates all intervening vertices. `C.O` uses only bins for which the fine ray is an endpoint. `C.F` accounts for every bin. Where a side occurs within a coarse interval, the fine values are computed explicitly. Otherwise each fixed square's supporting corner is constant across the interval, so positive linear interpolation of lower bounds at the coarse endpoints gives another lower bound.
* For `C.T` the two coarse values give a linear interpolant below each finite `C.O` in the interval. This follows by shifting both values by the minimum nonpositive residual divided by the minimum sum of interpolation weights, then rounding down with a margin. Taking a further minimum with the neighbouring interval can only weaken the test. For a target bin not changing supporting corner across the interval, the target radius is linear in direction for each fixed angle, so the minimum radius is bounded below by the interpolation of the minima. The spare margin covers the final floor to integer units. Intervals containing the target's own sides are checked separately via `sp`. Thus passing a fine test at b requires some passing coarse direction there, or a separately tested interval.
* For a union of half-planes, a polygon with no passing vertex can be discarded. Each individually clipped polygon is spanned by kept vertices and edge intersections. On an edge from a failed to a kept vertex, taking the earliest crossing encloses the other crossings as well. If both endpoints pass, the retained edge encloses every crossing on it. The outward rounding cells and convex hull therefore enclose the union. Area thresholds decide only whether to keep the larger polygon.

## Numerical bounds and residual obligations

These estimates concern this fixed grid, the iteration caps in `joint.cc`, and binary32/binary64 with round-to-nearest, without unsafe fast-math options. They are an arithmetic review, not a fully independent machine verification.

* The initial wall magnitude is at most 11,853,400. An accepted rounded cut can enlarge each coordinate extreme by at most one grid unit. Per ancestry the stated caps give at most 96 initial static cuts, 16 intersection cuts, and 33 cuts per propagation iteration over at most 4,000 + 6·800 + 12·1,500 iterations. For mode 0, all absolute coordinates are consequently below 13,000,000 and fit exactly in binary32. This bound does not automatically transfer to deeper search programs.
* The integer directions have length at most 2²⁵. Products, sums and differences for the fine half-plane signs, the nearest-mark rules, and the convex hull determinants fit below 2⁵³. The integer divisions for widths use the larger integer type in `flh` and `inc`. For an actual crossing, the endpoint gaps have opposite signs. The division and two coordinate operations have absolute displacement error well below 10⁻⁶ in scaled units, covered by the 10⁻⁴ cell padding.
* Run `python3 -B grid_bounds.py` to check the rational coefficient bounds. The interpolation weights A and B are nonnegative, with 0.99 ≤ A+B ≤ 1.75, including the scale change at the quarter-turn. For distinct ordered interpolation points the determinant is at least 0.23 and the inverse row sums are at most 9.9. The integer determinant numerators are exact before division.
* Each finite own-side value has magnitude below 7.7·10¹⁴. Hence the two extrapolated values have magnitude below 7.7·10¹⁵, allowing for binary64 roundoff. Their accuracy as a solution of a linear system is immaterial because the implementation recomputes all residuals against the actual stored values. With unit roundoff 2⁻⁵³, the weighted products have total absolute error below 5 including the coefficient divisions. The two residual subtractions add less than 5. The factor 1+10⁻⁹ in `GK` covers coefficient-sum rounding. The shift and addition incur less than 8 further absolute error per coarse value. The downward margin 64 exceeds these errors after interpolation, including integer flooring of target widths. Large negative coarse thresholds can exceed 2⁵³ in magnitude. They are used for screening only, and the sign against a projection of magnitude below 10¹⁵ is then unambiguous. For `C.F`, interpolation uses values of magnitude below 7.8·10¹⁴. The analogous total error is below 2 and the downward margin is 8.
* The cover, all paired stages and the individual exceptional exclusions are included here. The ordinary geometry remains to be verified. An independent checker can simplify the propagation audit by enumerating every vertex and every fine direction directly, without rotating calipers, coarse screening or interpolation. It must check that every claimed discarded region is actually impossible. Different conservative bounds can require additional subdivision.

## A proposed cut for near-parallel chains

This inequality is an optional acceleration. The existing logs do not use it.

Suppose interval tests have eliminated all separating normals for neighbours i and j except their two positive x normals in one common coordinate frame. Write tᵢ = tan θᵢ, Xᵢ = xᵢ + tᵢ yᵢ and Δ = tⱼ−tᵢ. Assume |θᵢ−θⱼ| ≤ D ≤ π/2 and both cosines are at least c > 0. Set κ ≤ c(1−tan(D/2))/2. Units in this section are ordinary unit-square units.

If the separator is i's axis, divide the exact gap inequality by cos θᵢ and use (1−cos δ)/|sin δ| = tan(|δ|/2) for the angle difference δ. This yields

    Xⱼ − Xᵢ ≥ sec θᵢ + κ|Δ| + yⱼ Δ.

For j's axis the corresponding right side is sec θⱼ + κ|Δ| + yᵢ Δ. For a chosen reference angle β write a = cos β and b = sin β. The inequality sec θ ≥ a + b tan θ follows by projection onto a unit vector. Take [l,h] containing both Yⱼ−b/2 and Yᵢ+b/2, using the available coordinate intervals. If h−l ≤ 2κ, both of these inequalities are necessary regardless of the choice of separator.

    Xⱼ − Xᵢ ≥ a + b(tᵢ+tⱼ)/2 + (l+κ) Δ
    Xⱼ − Xᵢ ≥ a + b(tᵢ+tⱼ)/2 + (h−κ) Δ

For Δ ≥ 0 the first line is stronger and follows by the lower bound l. For Δ ≤ 0 the second is stronger and follows by the upper bound h. Taking β = 0 gives the simplest cut. When the solver already uses sheared coordinates, these are linear rows with no new products or binary variables. Adjacent rows telescope along a chain. The argument requires independently ruling out the other separating normals and bounding the constants outward.
