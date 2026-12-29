# 58 unit squares need a square of side 8

Let s(n) be the side of the smallest square that holds n unit squares. The unit squares may be turned freely, and they may touch.

**Theorem.** s(58) = 8.

The 8 × 8 grid with six squares left out shows s(58) ≤ 8. This note shows that 58 unit squares do not fit in a square of side below 8.

**The idea.** We spread a total weight of 57.876430 over objects called selectors. Every unit square in the board claims some of them, and two squares that are apart never claim the same one. A computation shows that every square claims a weight of at least 0.998015. So 58 squares would claim at least 57.884870, which is more than there is.

| Step | Content | Kind |
| ---: | --- | --- |
| 1 | make a little room between the squares | argument |
| 2 | what a selector is, and why two squares never share one | argument |
| 3 | the table of weights, and the count that ends the proof | argument |
| 4 | which part of a line a square claims | formulas |
| 5 | one bound for a whole box of positions | argument |
| 6 | squares that are almost parallel to the board | argument |
| 7 | 1,959,237 boxes that cover every position and every angle | computation, 18 CPU seconds |

Steps 1 to 3 contain the whole idea. Steps 4 to 7 show that every square claims enough.

## Step 1. A little room

Suppose 58 unit squares fit in a square of side x < 8. Enlarge the picture by the factor 8/x. Inside every enlarged square, take the unit square with the same centre and the same direction. The 58 new squares are disjoint and lie in the open square (0,8)². There is a little space around each of them, so each one can be turned by a very small angle. Do this with the squares that are parallel to the board.

A **tile** is a closed unit square in (0,8)² that is not parallel to the board. We have found 58 disjoint tiles. The next steps show that they do not exist.

## Step 2. Selectors

For a vector v, the **shadow** of a tile T is the interval of all numbers p·v with p in T.

![Two tiles, a line between them, and their shadows](figures/shadows.svg)

A **selector** is a rule q that gives a number q(v) for every vector v, with q(cv) = c q(v) for every real number c. A tile **claims** the selector if q(v) lies in its shadow for every v.

**Lemma 1.** Two disjoint tiles never claim the same selector.

*Proof.* There is a line between the two tiles. Let v be perpendicular to it. Then the two shadows are disjoint, and q(v) cannot lie in both. ∎

The simplest selector is a point P, with q(v) = P·v. A tile claims it exactly if it contains P. The selectors of this proof are points with a shift. Such a selector has a point (X,h) and a shift f:

    q(v) = X v₁ + h v₂ + f(v),     f(−v) = −f(v).

The shift is given by 14 numbers, its values at the 14 vectors

    (±8,1), (±4,1), (±2,1), (±1,1), (±1,2), (±1,4), (±1,8).

It is 0 on both axes, and it is linear between neighbouring directions. With f = 0 the selector is the point itself.

## Step 3. The weights and the count

The table [data58.txt](data58.txt) has 843 rows. A row consists of a height h, an interval [a,b], a shift f and a weight w > 0. It puts weight on the selectors with the point (X,h), a ≤ X ≤ b, and the shift f: a part of [a,b] of length L gets the weight w L. The mirror images of the row under the 8 symmetries of the board belong to the table as well. The total weight is

    M = 8 Σ w (b − a) = 57.876430 (rounded up).

![The table on the board](figures/table.svg)

*The table on the board, all shifts of a piece added up. Pieces with less than 0.02 per unit of length are not drawn. They weigh 0.33 together.*

Let A(T) be the weight of all selectors that the tile T claims. By Lemma 1, disjoint tiles claim disjoint sets of selectors. So 58 disjoint tiles satisfy

    A(T₁) + … + A(T₅₈) ≤ M.

Steps 4 to 7 show

    A(T) ≥ θ = 0.998015276 for every tile T.

Then the sum on the left is at least 58 θ = 57.884886. This is more than M, so 58 disjoint tiles do not exist, and s(58) = 8. ∎

## Step 4. What a tile claims on one line

Let (x,y) be the centre of the tile and t = tan(angle) the slope of a side. The mirror images of the board bring the centre to x ≤ 4, y ≤ 4. The mirror image in the diagonal keeps this quarter and turns the slope t into 1/t. So it is enough to consider 0 < t ≤ 1. The rows of the table have mirror images too. It is easier to keep the rows and to mirror the tile: A(T) is the sum of what the 8 mirror images of T claim in the 843 rows.

**Lemma 2.** A tile claims q if q(v) lies in its shadow for the two axes, the 14 vectors of Step 2 and the two normals of its sides.

*Proof.* Put these directions in order of their angle. Between two neighbours q(v) is linear in v. The ends of the shadow are linear too, because the corner of the tile that lies furthest in the direction v stays the same. An inequality between linear functions that holds for two neighbours holds for every direction in between. The opposite directions follow from q(−v) = −q(v). ∎

Let one of the images have the centre (X₀,Y₀). Put d = h − Y₀ and r = √(1+t²). For a direction (a,b) or (−a,b) with a > 0, let H be half the length of the shadow. The condition is

    |(X − X₀) a + d b + f| ≤ H     or     |−(X − X₀) a + d b + f| ≤ H.

So the claimed numbers X form an interval [lo, hi]. The table gives one bound for each direction. An image has only two side normals: (1,t) and (−t,1) after an even number of mirrors, (−1,t) and (t,1) after an odd number. The other two of these four rows do not count for it. The right end hi is the smallest of the remaining numbers in the middle column, and the left end lo is the largest in the last column.

| Direction | Right end minus X₀ | Left end minus X₀ |
| --- | --- | --- |
| (1,0) | R | −R |
| (1,t) | r/2 − d t − f(1,t) | −r/2 − d t − f(1,t) |
| (−1,t) | r/2 + d t + f(−1,t) | −r/2 + d t + f(−1,t) |
| (t,1) | (r/2 − d − f(t,1))/t | (−r/2 − d − f(t,1))/t |
| (−t,1) | (r/2 + d + f(−t,1))/t | (−r/2 + d + f(−t,1))/t |
| (a,b) of the 14 vectors | (H − d b − f)/a | (−H − d b − f)/a |
| (−a,b) of the 14 vectors | (H + d b + f)/a | (−H + d b + f)/a |

Here R = (1+t)/(2r) is half the width of the tile. After an even number of mirrors H = (|a+bt| + |b−at|)/(2r) for (a,b) and H = (|b+at| + |a−bt|)/(2r) for (−a,b). After an odd number the two are exchanged. The direction (0,1) gives one more condition, |d| ≤ R. It says that the line meets the tile. Without it nothing is claimed.

The tile claims the length max(0, ℓ) of the piece [a,b], with ℓ = min(hi, b) − max(lo, a).

## Step 5. A whole box of positions at once

The positions (x,y,t) are divided into boxes. A box has a range for t, and a coordinate is written as

    x = (1−λ)(α₀+β₀t) + λ(α₁+β₁t),

with a range for λ. The coordinate y is written in the same way with μ. The two lines α₀+β₀t and α₁+β₁t are the same for many boxes. They follow the wall and the lines of the table when t changes.

**Lemma 3.** Let F(λ,μ,t) be concave in each variable when the other two are fixed. Then its smallest value on a box is taken at one of the 8 corners.

*Proof.* A concave function on an interval is smallest at an end. Use this for λ, then for μ, then for t. ∎

As functions of one variable, the right ends of Step 4 are concave and the left ends are convex, apart from the small corrections below. The minimum of concave functions is concave. So ℓ is concave in each variable, and so is a sum of such functions with positive weights.

For every piece and every image the program uses either ℓ or 0, the same choice for the whole box. It uses 0 if the values of ℓ at the 8 corners do not add up to more than 0. Both are at most max(0, ℓ). So the sum F of the chosen functions satisfies A(T) ≥ F, and by Lemma 3 its values at the 8 corners give a lower bound for every tile in the box.

**The condition |d| ≤ R.** For f = 0 a line that misses the tile gives ℓ < 0, so nothing has to be done. Let f ≠ 0. The function R − |d| is concave in each variable. If it is at least 0 at the 8 corners, it is so in the whole box. Otherwise ℓ is replaced by min(ℓ, C(R − |d|)) with a large constant C. This function is concave too. It is at most ℓ, and it is negative where |d| > R.

**Corrections.** Let δ be the length of the range of t, and m its middle. Everything is linear in λ and μ. In t some right ends g bend slightly the wrong way. Let c ≥ 0 be an upper bound for the second derivative of g on the range. Replace g(t) by g(t) − c(t−m)²/2. This function is concave, and it is at most g. At the two ends of the range it equals g − cδ²/8. So the program takes cδ²/8 off the right ends at the corners. In the same way it adds cδ²/8 to the left ends, which must be convex. With these replacements ℓ is concave in each variable, and it is at most the true ℓ. The numbers c are:

* Directions (±1,t): the second derivative of r/2 is at most 1/2. The product d t adds at most 2|β|, where β is the slope of the line that Y₀ follows.
* The 14 vectors: H/a has a second derivative of at most √((a²+b²)/2)/a · 2t/(1+t²)², and 2t/(1+t²)² ≤ min(2t₁, 0.65) on a range that ends at t₁. The ranges are cut at t = 1/8, 1/4, 1/2 and 1, so that a+bt, b−at, b+at and a−bt keep their signs.
* Directions (±t,1): the right end has the form (A + Bt + r/2)/t. Its second derivative is at most 2(A + r/2)/t³. If A + r/2 is negative, no correction is needed.
* R is concave in t, because R″ = −(1+3t−2t²)/(2r⁵).

## Step 6. Tiles that are almost parallel to the board

For t ≤ 1/128 the ends in the directions (±t,1) change quickly, because of the division by t. The ranges of x and y are cut accordingly. Call a number a in [1/2, 4] critical if a − 1/2 or a + 1/2 is a height or an end of a piece in the table or one of their mirror images, or if a = 1/2 or a = 4. Two critical numbers differ by at least 1/32. A coordinate lies in [a−2t, a+2t] around a critical number a, or in [a+2t, a′−2t] between two neighbours. Next to the wall the first range starts on a line that lies slightly below R. There the slopes up to 1/128 are divided into 21 ranges, and those that do not start at 0 are treated as in Step 5.

On a range (0,t₁] of slopes there are three kinds of lines.

* **The line has distance exactly 1/2 from a, and the coordinate is near a.** Write Y₀ = a + ηt. Then one end becomes ±η ∓ f(±t,1)/t + (r−1)/(2t) if it is a right end, and the same with −(r−1)/(2t) if it is a left end. Here f(±t,1)/t is constant, and (r−1)/(2t) ≥ (1−2⁻¹⁶)t/4. The end on the other side is larger than 100 in absolute value and plays no role. The condition |d| ≤ R is divided by t, and (R−1/2)/t ≥ 1/2 − 65t/256 is used.
* **The line has a distance of at most 1/2 from all Y₀ at t = 0.** In the term (1/2 ∓ d₀)/t, with d₀ the value of d at t = 0, the slope t is replaced by t₁. This makes the claimed interval smaller. The line meets the tile for every t in the range, so |d| ≤ R holds. There are two cases. Near a critical number a, the distance between the line and a is at most 9/20, because all positions are multiples of 1/20, and Y₀ differs from a by at most 2/128. Between two neighbours a and a′ there is no other critical number, so a and a′ both have a distance of at most 1/2 from the line, and Y₀ lies between them. In both cases |d| ≤ 1/2 ≤ R.
* **All other lines** are left out. This makes the sum smaller.

All these bounds are linear in t, λ and μ, so Lemma 3 applies.

## Step 7. The computation

The program [verify.cpp](verify.cpp) makes 8,453 starting boxes that cover all positions and all slopes in (0,1]. The file [tree58.bin](tree58.bin) says how each of them is halved: every mark is x, y, t or "done". So the last boxes cover the starting boxes by construction. For every last box the program computes the sum F at the 8 corners and compares it with θ. If a box fails by a hair, it is halved further, at most 12 times.

Rows with the same height and the same shift are combined first. Their weights are written as a sum of constant weights on longer intervals. This does not change what a tile claims, and it makes the bound better.

All bounds and all comparisons use whole numbers. Floating-point numbers appear in three places only: the first guess of a square root, which is then corrected with whole numbers, the choice of the slopes where the ranges are cut, which are stored as whole numbers and checked to increase, and the printed values.

* **Rounding.** Lengths are multiples of 2⁻⁴⁰. Square roots and quotients are rounded in the safe direction. The coordinates of the corners have an error below 4 units. An allowance of at least 8 units is taken off every right end and added to every left end. It is 16/t + 64 units in the directions (±t,1). The weights are multiples of 2⁻²⁶, and a claimed length is rounded down to such a multiple. M is computed exactly from the table. No side of a box is shorter than 2⁻²⁸, so rounding cannot put a line on the wrong side of an edge in Step 6.
* **No overflow.** The sums are 64-bit integers in units of 2⁻⁵². The table weighs less than 256, so no sum exceeds 2⁶⁰. A piece counts in a box only if its values at the 8 corners add up to more than 0. So the 8 sums together are not below 0, up to rounding, and a single one is not below −7·2⁶⁰. This is above −2⁶³. Larger products are computed with 128 bits.

The output is

    side 8, 843 rows, total weight 57.876429343, threshold 0.998015276, quotient 57.991526518 is below 58
    8453 starting boxes, 1959237 last boxes
    1959237 boxes tested, 442 more after halving, 0 failed, 18 s
    PROVED: 58 unit squares do not fit in a square of side below 8

So A(T) ≥ θ for every tile, and the proof is complete. ∎

## Where to find the steps in verify.cpp

| Step | Lines | Function |
| ---: | --- | --- |
| 3 | 233–274 | `readTable` reads the table and adds up M |
| 4 | 133–147, 159–183, 188–202 | in `enough`: the loop over the 8 images, the ends `right` and `left`, then `lo` and `hi` |
| 5 | 86–131, 184–194, 203–213 | in `enough`: signs, corrections (`flatLoss`, `listLoss`, `loss`), the cap for \|d\| ≤ R, the sums at the corners |
| 6 | 151–157, 168–179, 276–322 | in `enough`: the cases `INSIDE`, `TOP` and `BOTTOM`. `wall` and `makeStart` make the boxes |
| 7 | 216–230, 324–360 | `halve`, `enoughOrHalve`, `main` |

The program treats the 8 corners together: `Eight` is a list of eight numbers, one per corner (lines 58–78).

## What the result rests on

The result rests on the argument above, on the 360 lines of verify.cpp, and on the compiler and the machine. The search programs and the file tree58.bin need no trust: a wrong table or a wrong tree makes the check fail. There is no formal proof in Lean.

The check was repeated with two compilers (g++ and clang), on Linux and Windows, and in a version that stops at any overflow. An earlier version, which used 128-bit numbers everywhere, accepts the same table.

The folder [tests](tests/) contains four tests with separate code. The first two compare the table with real packings and with random tiles. The third takes random pairs of tiles for Lemma 1. The fourth, [boxes.cpp](tests/boxes.cpp), tests Lemma 2 with 20,000 further directions, looks for gaps between the boxes, compares the bound of Step 5 with the real claims at random positions in random boxes, and damages the table to see that the check fails.

## Where the ideas come from

Weights on selectors that are not points were used before in [lower_bounds_dec16](../lower_bounds_dec16/) ([issue 1290](https://github.com/jlevy/squares/issues/1290)) and [lower_bounds_dec18](../lower_bounds_dec18/). Hakan Karakuş put them on whole lines ([issue 1333](https://github.com/jlevy/squares/issues/1333)). Poojan Vachharajani gave a line two different shifts ([issue 1444](https://github.com/jlevy/squares/issues/1444)). In this proof every piece of a line has its own shifts, which a linear program chooses together with the weights. The other new part is the use of Lemma 3, which keeps the computation short.
