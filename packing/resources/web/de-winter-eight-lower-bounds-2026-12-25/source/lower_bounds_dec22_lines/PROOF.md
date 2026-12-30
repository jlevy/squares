# Lower bounds from weights on lines

Write s(n) for the least side of a square that holds n unit squares. The unit squares may be rotated and their interiors are disjoint. A result here reads s(n) ≥ L for one count n and one side L.

## 1. The counting argument

**Proposition.** Put a nonnegative weight on finitely many segments inside a board of side L, with total weight C. Suppose every closed unit square inside the board, in every position and at every angle, contains weight at least T. If C < nT, then s(n) ≥ L.

**Proof.** Suppose n unit squares fit in a board of side l < L. Keep their orientations and multiply the coordinates of every centre by L/l, measured from a corner of the board. The distance from a centre to each wall grows by the same factor, so the squares stay inside the board of side L. Two of the original squares have a separating direction, along which their centres differ by at least the sum of their half-widths. After the scaling this inequality is strict, so the closed squares are pairwise disjoint. Each contains weight at least T and no weight is counted twice. The total is then at least nT > C, a contradiction. ∎

The weight lies on segments, which have zero area. Two squares that touch along an edge could both contain a segment on that edge. The scaling step removes such contacts, and it is the reason why the conclusion is s(n) ≥ L.

## 2. A witness file

All numbers are integers. Lengths, weights and T are in units of 1/G with G = 10⁹.

| Line | Content |
|---|---|
| 1 | n, G, side N, threshold T, number of heights h, number of segments k |
| 2 | the h heights Y₁ < … < Y_h, with Y_i + Y_{h+1−i} = N |
| 3 | the k + 1 knots 0 = K₀ < … < K_k = N, with K_j + K_{k−j} = N |
| rest | a table of densities w_ij for the first half of the heights and the first half of the segments |

Reflecting i and j in the middle gives the full table. The horizontal segment from K_{j−1} to K_j at height Y_i carries weight w_ij per unit length. The same table on the vertical lines x = Y_i gives the other half of the weight. The whole arrangement therefore has the eight symmetries of the board.

The total weight is at most

C = 2 Σ_ij ⌈w_ij (K_j − K_{j−1})/G⌉,

and the condition C < nT is checked with exact integers. `verify.py` does this in Python and both C++ programs repeat it.

## 3. Every position and every angle

**Reduction.** By the symmetries it is enough to take the centre (x, y) in the lower left quarter of the board and the slope t = tan θ in [0, 1]. A reflection of the board changes the sign of the angle, and an exchange of the axes restores it while the centre stays in that quarter. With s = √(1 + t²), the centre coordinates are at least R(t) = (1 + t)/(2s).

**Boxes.** The range of t is cut into intervals. For each interval the range [1/2, L/2] of either centre coordinate is cut at finitely many places. Any such partition is valid. The programs cut at Y_i ± 1/2, because the weight of an upright square changes abruptly when an edge passes a line. On an interval [0, b] or [a, b] with small b a piece [p, q] is divided once more at p + t/2 and q − t/2. This gives boxes in which each centre coordinate runs between two linear functions of t.

**Interpolation.** A point of a box is described by three numbers in [0, 1], one for t and one for each centre coordinate. Their products give eight nonnegative factors with sum one, one factor for each corner of the box. For each part of a line the program finds eight numbers whose average with these factors is at most the weight that the unit square receives from that part. The factors are the same for all parts. Hence the smallest of the eight sums is a lower bound for the weight in the whole box. Parts may be left out, because their true contribution is nonnegative. A box whose bound is below T is halved in t or in a centre coordinate, and both halves must pass.

**Reuse.** Eight numbers that are valid for a box also give valid numbers for each half. At a corner of the box the number stays the same, and at a new corner it is the average of the two old ones, rounded down. The first program uses this for lines whose contribution hardly changes when the box becomes smaller. Their sum is passed on to the halves and only the other lines are looked at again. The reuse requires that the halves meet exactly in the middle. If the middle was rounded, or if the box was made smaller at a wall, all lines are computed again.

**Single positions.** The weight in a closed square is at least the limit superior of the weights in squares that converge to it, by Fatou's lemma. It is therefore enough to treat all centres and slopes outside a finite union of sets of measure zero. This covers slope zero, and boxes that touch the possible centres in a single slope or a single coordinate.

**One segment.** Consider the horizontal line at height h and put d = h − y. For t > 0 the right end of the chord, relative to x, is

U(d) = min { s/2 − dt, (s/2 + d)/t },

and the left end is −U(−d). The length of the chord inside a segment [l, r] is at least min(r, x + U(d)) − max(l, x − U(−d)). At a fixed slope this is concave in the centre. Let y = y₀ + βt along one of the linear bounds.

- The first cut is s/2 + (y₀ − h)t + βt². Its second derivative is at most 1/2 + 2β. The straight line through the end values, lowered by max(0, 1/4 + β)(b − a)²/4, lies below it.
- The second cut is −β + (1/2 + h − y₀)/t + t/(2(1 + s)). The last term is concave and its secant lies below it. For the middle term the programs use the tangent of 1/t when the factor is nonnegative and the secant when it is negative. If a = 0 and the factor is negative, the line is left out.

The minimum of two linear lower bounds is concave, so interpolating its end values stays below the true value. Vertical lines are treated in the same way after an exchange of the axes.

**A whole line at once.** Let u be the lower bound for the right end of the chord at the eight corners, with smallest and largest values u₁ and u₂. Let v be the upper bound for the left end, with values between v₁ and v₂. If v₂ < u₁, the part from v₂ to u₁ lies in the square for the whole box, and its weight follows from the cumulative weights of the line. With d the smallest density between u₁ and u₂, the part beyond u₁ contributes at least d(u − u₁). The left end is treated in the same way. Density above d between u₁ and u₂ is split into blocks, and each block gives a further term that may be used or left out. If v₂ ≥ u₁, all weight between v₁ and u₂ is treated as blocks.

**The wall.** For t in [0, b] the lower bound R(t) for a centre coordinate is replaced by 1/2 + ct with c at most (R(b) − 1/2)/b. This quotient equals (1 − b/(1 + s(b)))/(2s(b)) and decreases in b, so no possible centre is lost.

The estimates for the chord and the wall come from the packages of 16 and 18 December 2026 in this repository, made with GPT-6.3 Astra (OpenAI). See `CHARGES.md` in `lower_bounds_dec18`. There the lines form a regular grid. Here the heights and the knots can be any finite symmetric lists, and the argument is unchanged.

## 4. Arithmetic

Slopes have denominator 2²⁴. Square roots are corrected by exact squaring. Lower bounds are rounded down and upper bounds up.

The first program (`src/check.cpp`) keeps lengths and weights in signed 64-bit integers, and 1/t with 30 binary digits after the point. Products that can be larger use 128-bit integers. A unit square fits in a window of side 1.415. The program checks at the start that the lines in any such window carry less than 2⁶³/G², counted for both directions, so no sum overflows. Blocks whose product could overflow are left out. Floating-point numbers only decide which side of a box is halved next, which lines are looked at again and when to stop early on a box that will fail. These choices affect the running time and cannot make a box pass.

The second program (`src/cross.cpp`) uses 128-bit integers for all weights, treats every segment by itself and computes every box from scratch. It is slower and simpler. The programs share the estimates of Section 3 and the places where the first cuts are made.

The programs stop with an error if an assertion fails, if a box reaches the depth limit, or if the number of boxes for one starting region reaches its limit.

`tests/probe.cpp` compares the bound of many boxes with the true weight in random squares from the same box.

## 5. Why lines help

The earlier bounds for these counts used weights spread over thin strips. A unit square whose edge lies halfway a strip loses part of that weight. Putting the weight exactly on the line removes this loss. The lines at whole-number distance from a wall carry most of the weight. A fine set of further heights, spaced 1/24 from either wall, carries the rest. The search added only those segments that lowered the total.
