# An exact upper certificate for 41 squares

This proves **s(41) ≤ L\***, where L\* is the side defined by the three equations
in Gemini's `evalEqs` from the handoff. It does not settle global optimality.
The construction and the algebraic parameterization here supersede the
upper-bound acceptance test in `verifyUpperBound`. The reference point
and inequalities of the separate local lower-bound argument are unchanged.

Run with Python 3 and SymPy (tested with 1.14.0). No input files are needed.

    python3 reference.py gaps.csv
    python3 reference.py --mode slide

The first command regenerates all 984 witnesses. The second verifies an
alternative repair. As a negative test, this command **must fail**, with a
strictly negative gap for squares 2 and 35.

    python3 reference.py --mode original

## What broke and how to fix it

Indices start at zero. The original code reconstructs seven scalar coordinates
from binary64 values in the PACKING section of proof41.txt. At the exact root,
for squares 2 and 35 the greatest of the eight directed separating gaps lies
strictly between −1.514 × 10⁻¹⁵ and −1.513 × 10⁻¹⁵. Both the root enclosure
and this negative interval are checked every run. By the separating axis
theorem the two interiors intersect. The original upper check accepted
intervals containing zero with small magnitude, which missed this overlap.

The default repair keeps H, both orientations and the other 34 squares fixed.
Write u, v for the coordinates along a tilted square's first and second axes.
Solve for the following free coordinates by imposing contact, in order.

| Coordinate | Pair |
| --- | --- |
| u35 | 2, 35 |
| u34 | 35, 34 |
| y9 | 34, 9 |
| u32 | 9, 32 |
| u33 | 32, 33 |
| v38 | 9, 38 |
| v36 | 38, 36 |

The explicit formulas are in `geometry`. Each global coordinate changes by
less than 2.6446 × 10⁻¹⁵. This gives 24 exact wall contacts and 84 exact
pair contacts. Of these 108 witnesses, 105 are identities and three follow
from the equations. All other 140 wall tests and 736 pairs have strictly
positive clearance. The 108 witnesses here and the 108 rule specifications
in the local proof are different lists.

The alternative keeps all but two squares at the original coordinates and
increments u34 by 10⁻¹⁵ and u35 by 1.6 × 10⁻¹⁵. The same side suffices,
with 77 pair contacts and 743 strictly separated pairs.

## Why the checks are sufficient

1. Set p = tan(θ₁/2), q = tan(θ₂/2). Each orientation is rational in
   its parameter t, with (c,s) = ((1−t²)/(1+t²), 2t/(1+t²)). The code
   checks the unit-length identity in the rational function field ℚ(H,p,q).
2. Let F be the three numerators after reduction of the three equations.
   The box has radius r = 10⁻⁸⁰ around the rational triple in CENTRE.
   Interval operations use integer endpoints in units of 10⁻¹¹⁵, with
   floor and ceiling at each product and reciprocal. Divisions require
   nonzero denominators throughout the box. R is the exact rational inverse
   of the midpoint matrix of the derivative enclosures. With x₀ the box centre,
   the checker proves m = sup ‖I − R DF‖∞ < 1 and
   ‖R F(x₀)‖∞ + m r < r. Hence x ↦ x − R F(x) is a contraction of the box
   into itself with a unique fixed point, which is a zero because R is
   invertible. The same calculation also succeeds on the larger box in step 3.
3. An alternating-series enclosure for 2 atan(t) puts both angles and H
   within 10⁻¹⁴ of the original binary64 ROOT entries, inside the original
   radius 10⁻¹¹ box. The checker proves uniqueness again on a box of radius 10⁻¹⁰
   in (H,p,q) about the same rational centre. This contains the image of
   the original box because the derivative of tan(θ/2) is at most 1 for
   0 < θ < π/2. Thus the local argument uses the same root. The inequality 2H <
   6.92669309446881 is checked against both that decimal and its binary64
   representation. The gap below the binary64 target exceeds 7.6432 × 10⁻¹⁵.
4. For each of four walls, subtract the centre projection and the square's
   support radius from H. For each pair, in both orders, project the centre
   difference onto each of the first square's four outward face normals
   and subtract both support radii. One nonnegative gap suffices for disjoint
   interiors. Projection signs in the absolute values are certified by
   intervals or by the parallel orientation identity.
5. Every claimed zero is checked symbolically. Either its rational function
   vanishes identically or it equals Eᵢ times a rational function whose
   reduced denominator is certified nonzero on the box. E1, E2 and E3
   correspond to pairs (18,27), (36,25) and (38,24). For a touching pair the
   code also checks every other possible separating direction so that strict
   separation is excluded. No numerical zero tolerance is used.

In gaps.csv, a pair row gives indices i and j and the normal of i pointing
towards j. Normal 0 is its first axis, and 1, 2, 3 rotate this axis by
successive positive quarter turns. Wall normals use the global axes.
Divide the final integer by 10¹¹⁵ for a rigorous lower bound on that gap.
The CSV and run logs are outputs only.

## Regression tests

    python3 test_upper.py

Optionally append the path to the handoff's `exact/gemini/proof41.txt` to
compare the original binary64 free coordinates and ROOT entries. The tests
reject the original overlap, a displaced root and a gap changed by 10⁻¹⁰⁰.
They also check interval division with both signs and with a singular divisor.


## Coordinate enclosures

Run `python3 export.py` to recreate `packing41.csv`. The table gives guaranteed
intervals for each centre and the components of its first unit direction,
rounded outwards to 60 decimal places. The second direction is (−sin, cos).
The board is centred at the origin. Read these columns as decimal strings.
The proof uses the algebraic formulas, since picking a rounded endpoint of
every interval independently can introduce overlap.
