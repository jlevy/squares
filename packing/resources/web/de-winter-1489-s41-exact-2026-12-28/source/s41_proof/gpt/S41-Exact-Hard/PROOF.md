**The eight previously open groups have been resolved within the exceptional-case argument. The global equality is still conditional.** The problem is to minimize the side of a square holding 41 unit squares with disjoint interiors. The construction side is L* = 6.92669309446880223158107891356020894868… . The side has algebraic degree 42.

The supplied scripts and certificates were regenerated after a workspace reset. The angular bounds, iteration counts and numerical margins below refer to the regenerated proof. They may differ from earlier notes.

# What the exceptional calculation proves

Assign each square a nearest mark of the fixed 45-mark grid in the square’s own infinity norm. Do this separately on a quarter-turned copy of the grid. A covering radius of 0.4943 ensures injectivity. If a smaller packing exists, **at least one of these two assignments must leave a set of four unused marks in an ordinary class**. This follows from the following reduction.

The 148,995 possible sets of holes give 37,526 reflection classes. The 39 hard labels include one ordinary class and two representatives of one class. Nine of the 37 distinct exceptional classes are excluded on a single grid. The other 28 have 99 orientations in all. Pair the assignments by physical square and reduce the 9,801 ordered pairs by board symmetries.

| Stage | Orbits left | Regions left |
| --- | ---: | ---: |
| Symmetry reduction | 1,268 | |
| Joint geometry and perfect matching | 84 | 335 |
| Ten binary trees and four rational exclusions | 77 | 321 |
| 777 exact combinations of inequalities | 70 | 210 |
| Tilted central block | 67 | 207 |
| One further exclusion, then common labelling | 67 | 206 |
| Convex hull by label and angle bin | | 1 enclosure |

This archive contains the polygon data, the map to a common labelling and the full-side enclosure E.remain. On each angle bin take the convex hull of all possible centres after mapping each region by a board symmetry and a permutation of labels. It suffices to exclude a smaller board in this enlarged domain. The common enclosure uses a board side of 6.9266935. The script united/replay_exact.sh regenerates the common enclosure and compares it byte for byte.

The first case letter concerns square 38 and the second the direction for 29 toward 31. In B at 38 only bins 86–91 remain. The BA and BB cases yield strict rational contradictions with normalized margins exceeding 0.000108331 and 0.000024978, respectively. For AA and AB, 180 weighted bounds on slopes reduce the original 532 tilted bins to 304 and 324 respectively. Each retained polygon is an unchanged polygon of E. The reduction and the final argument use the exact labelled construction in reference.py, with seven coordinates fixed algebraically. Earlier rounded values gave a tiny overlap at squares 2 and 35.

# Why the ordinary part needs another check

The checker in the original handoff could skip the first valid crossing of an edge. On an edge p + t(b − p) with p rejected and b kept, the old filter required one coarse ray passing at both b and the provisional crossing. The two passing neighbours can differ. The corrected routine examines all coarse rays passing at b and checks both adjacent windows of fine directions. The original filter must be removed from every geometric stage.

A reproducible local counterexample uses marks 22 and 23 with the original 192-bin grid. Units below are one four-millionth of the square side. The two polygons for mark 22 are alternatives. Each line gives the mark, bin and four vertices in order.

```text
22  1       1  999999         1 1000001        -1 1000001        -1   999999
22 10  -20932  999999    -20932 1000001    -20934 1000001    -20934   999999
23 24 4356343 -1355250  4349702  244736   4333702  244736   4340343 -1355250
```

For the first witness the centres are (0, 1000000) and (4354477, −915254). For each bin k take the half-angle tangent (CUT[k]+1/1000)/4096. Both squares own their assigned marks strictly, and the separating gap exceeds 0.000031334 unit lengths. The provisional crossing at ray 10 occurs at t ≈ 0.362492005, while ray 1 crosses at t ≈ 0.247253492. At the provisional crossing only coarse ray 0 of the pair 0 and 4 passes. At b only coarse ray 4 passes. The old hull has minimum y equal to −775268 and discards the witness. The corrected minimum is −959648 and the witness is retained.

This refutes the local rule. It does not prove that any specific ordinary exclusion was false. A static audit verified 14,975 complete tree prefixes. Removing 798 redundant rows leaves 14,177 trees with 557,997 terminal dots covering 37,489 ordinary classes. Corrected geometric checks for rows 216 and 2373 passed again. They account for five ordinary classes. No other rows are credited. Without a corrected verification or a different proof of the ordinary exclusions, neither the exact global equality nor the earlier lower bound can be certified from the handoff log alone.

# Exact rigidity of the two remaining angular enclosures

## The claim and its inputs

Use the centred board and the labelling in the combined enclosure. The goal here is to rule out any side below the algebraic value `2H_*` inside the two sets of poses left by the angular proof. The input files are pAA1.remain and pAB1.remain. On each, every listed polygon is a closed outer bound on the centre for the indicated closed angle interval. In AA the allowed separating axes for 29 towards 31 are their two leftward axes, indexed by k=2. In AB the corresponding axes are the upward ones, k=1. These are separate hypotheses on the alternatives. A configuration with both alternatives would be covered twice.

The proof uses the fixed grid bounds, the allowed axes and the two corner comparisons established in the coregrid stage. It also uses the exact contact identities checked by endpoint.identities. It needs no assumption of small motions beyond the given polygons and angle intervals.

Suppose a packing on a board of side at most `2H_*` meets the input conditions. Enlarge its centred board to that exact side. The grid inequalities apply with half-side `H_*`, which lies in their certified range. For the first angular reduction one may relax those inequalities to half-side 6.92669309446881/2. Every direction in a point constraint has positive projection on the outward change of its target. The line constraints relax when the board is enlarged as well. If the alternative B for square 38 held at `H_*`, it would hold at the enlarged rational endpoint and would have been excluded. We can therefore use alternative A at `H_*`. This distinction matters because the last step uses identities at the exact root.

## Reference coordinates and eliminating slides

The construction in reference.py determines the board, the two tilted directions, and all centres. The routine endpoint.identities uses polynomial identities over the rationals, evaluated at the certified root where necessary. Let `P_i` be the nominal centre and `n_{ik}` its outward face normal number k, numbered counterclockwise from the right in local axes. Write J for a positive quarter turn. Let `z_i` be the actual centre displacement in world coordinates and `t_i=tanα_i` for angle change `α_i` from the nominal angle. All cosines of these changes are positive. Denote

```math
 U_i=(n_{i0}+t_i Jn_{i0})\cdot z_i,\qquad
 V_i=(n_{i1}+t_i Jn_{i1})\cdot z_i,\qquad
 h_i=(\sqrt{1+t_i^2}-1)/2.
```

Define `D_{ik}` by the cyclic list `U_i,V_i,-U_i,-V_i` and
`d_{ik}(s)=D_{ik}-s t_i`. At transverse coordinate `s=Jn_{ik}·(X-P_i)`, the actual face equation is

```math
 n_{ik}\cdot(X-P_i)=1/2+d_{ik}(s)+h_i.
```

Only 39 components of `(U_i,V_i,t_i)_{26≤ i≤40}` occur in this argument. The four U coordinates for 32–35 and the two V coordinates for 36 and 38 are absent. They may vary freely in these inequalities. The certificate keeps all 15 h variables and 14 extra corner coordinates for a total of 68 variables.

## Face pairs

The first 15 pairs in endpoint.F have parallel nominal edges with exact nominal normal spacing one. Add 29 towards 31 with k determined as above, and 26 towards 29 with k=2. In AA the short contact of 29 with 31 has exact unit spacing as well. All these pairs have a common nominal frame within the pair. For a pair `(i,j,k)`, write `n=n_{ik}`, `a=n·(P_j-P_i)`, `b=Jn·(P_j-P_i)` and

```math
 F(s)=d_{ik}(s)+d_{j,k+2}(b-s)+h_i+h_j+1-a .
```

Let l bound both lower transverse endpoints of the facing edges from above and u bound both upper endpoints from below. The transverse origin is `P_i`. The checker derives l and u by bounding the actual vertex displacements over all polygons and both ends of each angle bin. Rotation of a corner of radius `1/√ 2` has projected second derivative at most one in magnitude. The interpolation allowance .000035 exceeds `(68/4096)^2/8`. The centre contribution is linear, so its extrema occur at polygon vertices.

For separation on the i-normal, `F(s)≤0` at both endpoints of the facing edge of j. For separation on the j-normal use those of i. The allowed axes have been checked. Write `d=t_i-t_j`. The expression has slope `-d` as a function of s, so `F(l)≤0` for nonnegative d and `F(u)≤0` for nonpositive d. If `l≤ u` both inequalities follow. Otherwise use the known sign of d or, over `x≤ d≤ y` with `x<0<y`, use the chord of the convex upper bound on `F(l)`,

```math
 F(l)\le (u-l)x(y-d)/(y-x).
```

Thus even a short edge whose endpoints cannot initially be put in a definite order gives a valid linear inequality.

## Corners

For the five upright targets of 26, 30, 36 and 38, the nominal corner `W^*` is the target itself. With `n=n_{ik}` and `s=Jn·(W^*-P_i)`, the exact support inequality reduces to `d_{ik}(s)+h_i≤0`.

There are seven other constraints. Two are tilted faces looking at moving corners, 34 towards 39 and 35 towards 40. Two are the fixed lines bounding the highest corner of 27 and lowest corner of 31. Three are board walls at 28, 37 and 40. The normal n points from the observing face toward the moving corner, or inward at a fixed line. At each of these seven contacts let `W^*` and W be the nominal and actual corner of j. Introduce two variables

```math
 N=n\cdot(W-W^*),\qquad R=Jn\cdot(W-W^*).
```

For an observing tilted face put `A=d_{ik}(Jn·(W^*-P_i))+h_i`. At a fixed line put `A=t_i=0`. The appropriate inequality in either case is

```math
 A-N-t_iR\le0. \tag{1}
```

The two nominal outward normals v incident to the moving corner form an orthonormal basis. For each of them let

```math
 L_v=d_{j,k(v)}(Jv\cdot(W^*-P_j))+h_j .
```

The actual corner lies on both of its own faces, so `(v+t_jJv)·(W-W^*)=L_v`. Resolve these two identities along n and Jn to obtain

```math
 N+t_jR=B=\sum_v(n\cdot v)L_v,\qquad
 R-t_jN=C=\sum_v(Jn\cdot v)L_v. \tag{2}
```

Substituting the first equality of (2) into (1) gives a useful additional form,

```math
 A-B+(t_j-t_i)R\le0. \tag{3}
```

The transverse displacement R in this formula is the physical displacement. In particular it is retained also at fixed walls.

## The finite reduction

The initial bounds on `U,V,t` use the bin endpoints and polygon vertices. These expressions are affine in the centre at fixed slope and affine in slope at fixed centre. The bounds on N and R use the corner interpolation estimate above. The initial interval for h uses `0≤ h≤ t^2/4`.

In each round, for two bounded variables x and y, expand the products of their distances from their endpoints. For example, `(x-l)(y-a)≥0` implies `xy≥ ax+ly-la`. The four choices give two lower and two upper bounds, used with the corresponding signs for every product in (1), (2) and (3). For (3) the complete difference of the two slopes is taken as one factor. For `l≤ t≤ u`, add

```math
 (c+st-1)/2\le h\le ((l+u)t-lu)/4 .
```

The left inequality holds by orthogonal projection for every unit pair `(c,s)`. Six rational unit pairs are computed in build. The right inequality follows from `h≤ t^2/4` and the chord of the square function.

In each tightening round take upper and lower bounds on the 15 slopes, the 14 physical corner displacement components and the seven slope differences in (3). These become the next intervals. Each bound uses a separate nonnegative combination of the current linear inequalities. There is no assumption of independence of the physical variables. In AB, after nineteen rounds a combination on the twentieth system bounds the constant zero by a strictly negative number, at most `-7547/10^9`. This excludes AB.

## Exact endpoint

Twenty-one rounds on AA bound the magnitude of every R by at most 1,847 millionths. The following last step rules out movements of every smaller size at once.

Let M be the largest absolute value among the 39 retained components of U, V and t. Assume `M>0`. Keep the 15 face pairs and the short pair of 29 with 31. Their constant terms vanish exactly. Drop the nonnegative h terms. For all but the short pair we have `l≤ u`. For that one short pair allow two systems, one with the l inequality and one with the u inequality. They cover the two signs of the slope difference.

Keep the five upright constraints and (3) at the remaining seven contacts. The h terms in `A-B` have nonnegative coefficients since `n· v<0` for both incident normals in every one of these seven cases. This sign is checked. Drop those terms as well. Divide by M. In (3) the product term in absolute value after division is at most twice the established bound on R for moving observers, and once that bound for fixed lines.

This gives two linear systems in 39 normalized components, each initially in `[-1,1]`. For each system the checker takes 78 nonnegative combinations, bounding every component and its negative. The maximum absolute value is at most 0.139754 in the first system and 0.568842 in the second. Both contradict the defining property of M. Hence all 39 components vanish.

In particular square 28 has zero change of angle and both physical centre coordinates unchanged. Its lower corner lies exactly at the nominal bottom wall, by the algebraic identities. It cannot fit on any strictly smaller centred board. This proves the required lower bound under the stated inputs.

## Integer verification

The root and coefficient intervals use integers in units of `10^{-115}`. For the linear systems, simplify uses scale `S=10^{14}`. It rounds each left coefficient down and adds the interval uncertainty to the right side, checking that every variable has absolute value at most one. Let `Ax≤ b` be the resulting rows and `l≤ x≤ u` the current intervals. Every stored multiplier vector a has nonnegative entries in units of `1/S`. The upper bound on `f x` follows from

```math
 f x\le a^T b+\sum_j\max\{(f-a^TA)_j l_j,(f-a^TA)_j u_j\}.
```

The last division rounds toward positive infinity. The optional weight generators use floating-point optimization only to propose weights. Running endpoint.py verifies all 3,037 combinations and the reference equations. There are 1,668 combinations for AA and 1,369 for AB. Running reference.py separately also verifies the upper construction, including all wall and pair conditions.

# The degree of the construction side

Put p and q equal to the tangents of the half angles. The three contact equations have numerators linear in the half-side H. Eliminating H gives

```math
2H=\frac{3p^4+6p^3-10p^2-2p+7}{(p^2-1)^2}.
```

Take the resultant of the two remaining numerators in q. Exact interval evaluation at the certified root excludes every factor but one of degree 42 in p. A second resultant with the first numerator at H = (7 − z)/2 gives a primitive degree-42 polynomial P with leading coefficient 144. P changes sign and its derivative is positive on (0.073306, 0.073307). Its unique zero there is 7 − L*.

P is irreducible modulo 7. Iteration of the Frobenius map verifies the identity below and verifies that the gcd of P with each of the three indicated lower-degree tests is 1. The proper divisors of 42 all divide 6, 14 or 21.

```math
x^{7^{42}}=x\pmod P,\qquad \gcd(P,x^{7^d}-x)=1\quad(d=6,14,21).
```

The file polynomial.py implements these steps. It checks all 43 stored coefficients. Use reference.py to regenerate all 984 geometric witnesses.
