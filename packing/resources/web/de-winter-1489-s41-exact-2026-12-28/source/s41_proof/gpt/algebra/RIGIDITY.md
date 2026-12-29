# Independent calculation at the endpoint

Run `python3 -B algebra/rigidity.py` from the main package. This uses the standard Python library, the one-variable algebraic certificate, the two labelled pose files, the integer half-angle cuts and the two lists of multipliers. It does not import the generating endpoint solver or its interval routines.

The geometric inputs are the AA and AB domains and the permitted separating axes and corner inequalities in S41-Exact-Hard/PROOF.md. These premises must first be established from the paired-grid reduction, fixed grid, and angular stages. The new calculation does the following.

1. Recheck all contact identities used in the linearization by polynomial pseudo-division in the variable z. The upright target points are also checked directly.
2. Form displacement and slope bounds from the polygons on both ends of each bin, relative to the algebraic packing. Account for the deviation of a rotating corner from its chord. The permitted error of 35 millionths exceeds (68/4096)²/8.
3. Build the face and corner inequalities and their product bounds. Use the same row ordering as the distributed multipliers. Each coefficient keeps its two integer endpoints at scale 10^36 through the combination itself.
4. For a row a·x+b ≤ 0 and nonnegative weight w, subtract w(a·x+b) from the objective. This gives an upper bound. Add the upper endpoints of the resulting constant and of each product of a residual interval and the current variable interval. All four endpoint products are considered. Round the sum upward. Each round computes all 72 bounds on the old box before any are imposed on the next one.
5. The twentieth AB system bounds zero above by a strictly negative number, less than −0.000007547. For AA normalize the 39 retained displacement and slope variables by their largest absolute value M, provided M is positive. There are two signs to cover for the short contact. In both systems the largest absolute normalized value has an upper bound below one, respectively 0.139754 and 0.568842. This is impossible by definition of M. Hence M=0.

In particular the orientation and both coordinates of square 28 are fixed. Its corner on the bottom wall was checked exactly. That corner cannot lie on a smaller centred board. The six omitted components are not assumed to be zero. All 1,668 AA and 1,369 AB multiplier vectors must be consumed. The weights and the geometric input files are shared with the original calculation.
