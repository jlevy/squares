# Lower bounds from weights that repeat along the walls

Write s(n) for the least side of a square that holds n unit squares. The unit squares may be rotated and their interiors are disjoint. A result here reads s(n) ≥ L for one count n and one side L.

## 1. The counting argument

**Proposition.** Put a nonnegative weight on a board of side L, partly as a density on the area and partly as densities on finitely many horizontal and vertical segments. Let C be the total weight. Suppose every closed unit square inside the board, in every position and at every angle, contains weight at least T. If C < nT, then s(n) ≥ L.

**Proof.** Suppose n unit squares fit in a board of side l < L. Keep their orientations and multiply the coordinates of every centre by L/l, measured from a corner of the board. The distance from a centre to each wall grows by the same factor, so the squares stay inside the board of side L. Two of the original squares have a separating direction, along which their centres differ by at least the sum of their half-widths. After the scaling this inequality is strict, so the closed squares are pairwise disjoint. Each contains weight at least T and no weight is counted twice. The total is then at least nT > C, a contradiction. ∎

## 2. One pattern for many boards

A witness describes the weight on one board. For the counts with m = 0 in `bounds.csv` this board is used as it is, and Section 1 is enough. This section is about the witnesses that also serve longer boards.

Such a witness describes the weight on a *base board* of side L₀ = k₀ + f, with k₀ an integer. It has a depth c such that

- L₀ ≥ 2c + 1 + √2, and
- the pattern repeats with period 1 in each coordinate between c and L₀ − c. For x in [c, L₀ − c − 1) the density at (x + 1, y) equals the density at (x, y) for every y. The same holds for the lines, and with x and y exchanged.

For an integer m ≥ 0 the board of side L₀ + m is made by repeating the pattern. Let φ map a coordinate of the large board to a coordinate of the base board:

- φ(x) = x if x ≤ L₀ − c,
- φ(x) = x − m if x ≥ m + c,
- otherwise φ(x) = x − j, with j the integer for which x − j lies in [c, c + 1).

If both of the first two cases apply, the two values differ by an integer and lie in the part that repeats, so the choice does not matter. The weight of the large board at (x, y) is the weight of the base board at (φ(x), φ(y)).

**Lemma.** If every unit square in the base board contains weight at least T, then so does every unit square in the large board.

**Proof.** Let [a, b] be the range of x in a unit square of the large board. Its length is at most √2. We show that an integer p exists such that [a − p, b − p] lies in the base board and the pattern at x in [a, b] is that of the base board at x − p.

- If b ≤ L₀ − c, take p = 0.
- If a ≥ m + c, take p = m.
- Otherwise a > L₀ − c − √2 ≥ c + 1 and b < m + c + √2 ≤ (L₀ + m) − c − 1. So [a, b] lies in the part of the large board that repeats. Take p with a − p in [c, c + 1). Then b − p < c + 1 + √2 ≤ L₀ − c, so the shifted range lies in the part of the base board that repeats.

The same holds for y. The square shifted by both integers lies in the base board and has the same weight. ∎

**Total weight.** Cut the base board at a knot x₀ with c ≤ x₀ ≤ L₀ − c − 1. Let C₀ be the total weight of the base board, S the weight with x in [x₀, x₀ + 1), and Q the weight with both x and y in [x₀, x₀ + 1). The large board has total weight

C_m = C₀ + 2mS + m²Q.

`verify.py` computes these numbers with exact integers. For every pair (n, m) in `bounds.csv` it checks C_m < nT, which gives s(n) ≥ L₀ + m.

In these witnesses the density is constant where both coordinates are deeper than c inside the board. This constant is slightly more than 1, so Q is slightly more than T.

## 3. A witness file

All numbers are integers. Lengths and T are in units of 1/G with G = 10⁹.

| Line | Content |
|---|---|
| 1 | G, side N of the board, threshold T, number k of intervals between knots, number h of line heights |
| 2 | the k + 1 knots 0 = K₀ < … < K_k = N, with K_j + K_{k−j} = N |
| 3 | the h heights Y₁ < … < Y_h, with Y_i + Y_{h+1−i} = N |
| next ⌈k/2⌉ lines | densities of the cells in units of 2⁻²⁴, for cells (i, j) with i ≤ j in the first half |
| last ⌈h/2⌉ lines | densities of the line segments in units of 1/G, for the first half of the heights and of the intervals |

The knots cut the board into cells. Cell (i, j) and cell (j, i) have the same density, and reflecting i or j in the middle does not change it. The horizontal line at height Y_i has the listed density on each interval, and the vertical line x = Y_i has the same. The weight therefore has the eight symmetries of the board.

## 4. Every position and every angle

**Reduction.** By the symmetries it is enough to take the centre (x, y) in the lower left quarter of the board and the slope t = tan θ in [0, 1]. A reflection of the board changes the sign of the angle, and an exchange of the axes restores it while the centre stays in that quarter. With r = √(1 + t²), the centre coordinates are at least R(t) = (1 + t)/(2r).

**Boxes.** The range of t is cut into intervals. For each interval the range [1/2, L₀/2] of either centre coordinate is cut at finitely many places. Any such partition is valid. The program cuts at K_j ± 1/2 and Y_i ± 1/2, where the weight of an upright square changes its slope or its value. For small t a piece [p, q] is divided once more at p + zt and q − zt, with z slightly more than 1/2. This gives boxes in which each centre coordinate runs between two linear functions of t.

**Interpolation.** A point of a box is described by three numbers u₁, u₂, u₃ in [0, 1], for t, x and y. Their products give eight nonnegative factors with sum one, one factor for each corner of the box. For a function g on the box write I[g] for the average of its eight corner values with these factors.

- For each part of a line the program finds eight numbers whose average with these factors is at most the weight that the unit square receives from that part.
- For the area the program uses the true weights A of the cells at the eight corners. It subtracts a number E with A ≥ I[A] − E in the whole box.

The factors are the same everywhere. Hence the smallest of the eight sums, minus E, is a lower bound for the weight in the whole box. Parts of lines may be left out, because their true contribution is nonnegative. A box whose bound is below T is halved in t or in a centre coordinate, and both halves must pass.

**Single positions.** The weight in a closed square is at least the limit superior of the weights in squares that converge to it, by Fatou's lemma. It is therefore enough to treat all centres and slopes outside a finite union of sets of measure zero. This covers slope zero, and boxes that touch the possible centres in a single slope or a single coordinate.

The next two sections find the numbers for the lines and for the area.

### 4.1 Lines

**One segment.** Consider the horizontal line at height h and put d = h − y. For t > 0 the right end of the chord, relative to x, is

U(d) = min { r/2 − dt, (r/2 + d)/t },

and the left end is −U(−d). The length of the chord inside a segment [l, q] is at least min(q, x + U(d)) − max(l, x − U(−d)). At a fixed slope this is concave in the centre. Let y = y₀ + βt along one of the linear bounds.

- The first cut is r/2 + (y₀ − h)t + βt². Its second derivative is at most 1/2 + 2β. The straight line through the end values, lowered by max(0, 1/4 + β)(b − a)²/4 on a slope interval [a, b], lies below it.
- The second cut is −β + (1/2 + h − y₀)/t + t/(2(1 + r)). The last term is concave and its secant lies below it. For the middle term the program uses the tangent of 1/t when the factor is nonnegative and the secant when it is negative. If a = 0 and the factor is negative, the line is left out.

The minimum of two linear lower bounds is concave, so interpolating its end values stays below the true value. Vertical lines are treated in the same way after an exchange of the axes.

**A whole line at once.** Let u be the lower bound for the right end of the chord at the eight corners, with smallest and largest values u₁ and u₂. Let v be the upper bound for the left end, with values between v₁ and v₂. If v₂ < u₁, the part from v₂ to u₁ lies in the square for the whole box, and its weight follows from the cumulative weights of the line. With d the smallest density between u₁ and u₂, the part beyond u₁ contributes at least d(u − u₁). The left end is treated in the same way. Density above d between u₁ and u₂ is split into blocks, and each block gives a further term that may be used or left out. If v₂ ≥ u₁, all weight between v₁ and u₂ is treated as blocks.

**The wall.** For t in [0, b] the lower bound R(t) for a centre coordinate is replaced by 1/2 + γt with γ at most (R(b) − 1/2)/b. This quotient equals (1 − b/(1 + r(b)))/(2r(b)) and decreases in b, so no possible centre is lost.

**Reuse.** Eight numbers that are valid for a box also give valid numbers for each half. At a corner of the box the number stays the same, and at a new corner it is the average of the two old ones, rounded down. The program uses this for lines whose contribution hardly changes when the box becomes smaller. The reuse requires that the halves meet exactly in the middle. If the middle was rounded, or if the box was made smaller at a wall, all lines are computed again.

These estimates for the lines are those of [lower_bounds_dec22_lines](../lower_bounds_dec22_lines/) and [lower_bounds_dec18](../lower_bounds_dec18/).

### 4.2 Area

Let A(x, y, t) be the integral of the cell densities over the unit square. Outside the board the density is continued by that of the nearest cell. This changes nothing for squares inside the board.

**Second derivatives are enough.** Let g be a function on the box whose second derivative along every line in direction u_i is at most a_i, in the sense of distributions. On one such line g is at least its linear interpolation minus a_i⁺/8, because u(1 − u)/2 ≤ 1/8. Applying this in the three directions one after the other gives g ≥ I[g] − (a₁⁺ + a₂⁺ + a₃⁺)/8.

**One edge.** Let n = (cos θ, sin θ) be the outward normal of the right edge and e = (−sin θ, cos θ) its direction. Let the square move with a parameter τ. A point of the edge has velocity with normal part v₁ and tangential part v_e. The right edge contributes ∫ ρ v₁ dσ to dA/dτ, where ρ is the density at the point and σ in [−1/2, 1/2] runs along the edge. The second derivative of A is the sum over the four edges of the following terms. Write J for the jump of the density in the direction of increasing coordinate.

- *Crossing of the edge with a vertical jump line.* The term is J(v₁²/t − v₁v_e).
- *Crossing of the edge with a horizontal jump line.* The term is J(v₁²t + v₁v_e).
- *Change of the normal velocity.* The term is ∫ ρ ∂v₁/∂τ dσ.

The first two follow from ∇ρ, which is J times a delta function on the jump line, divided by the speed sin θ or cos θ with which σ passes the line. The other three edges become right edges after quarter turns of the board, and the pattern does not change under quarter turns.

**Moving x or y.** Let x move by ΔX, so v₁ = ΔX cos θ and v_e = −ΔX sin θ. A vertical jump line gives JΔX²/t and a horizontal line gives 0. If y moves by ΔY, a horizontal line gives JtΔY² and a vertical line gives 0. There is no third term. Only positive J counts. For a vertical line two smaller estimates hold for its share J⁺ΔX²/(8t).

- The line meets the edge only while x runs through an interval of length sin θ. The kernel u(1 − v) for u ≤ v of the interpolation error is at most 1/4. This gives J⁺ΔX sin θ/(4t).
- If the line meets the edge only while x is within a distance m of one end of its range, the same kernel gives J⁺m²/(2t).

**Changing t.** Along such a line of the box x = q + z_x t and y = p + z_y t with fixed z_x and z_y, so dθ/dt = cos²θ. Then

v₁ = z_x cos θ + z_y sin θ − σ cos²θ,  v_e = −z_x sin θ + z_y cos θ + cos²θ/2.

Hence |v₁| ≤ |z_x| + |z_y| sin θ + 1/2 and |v_e| ≤ V := |z_x| sin θ + |z_y| + 1/2. Where the edge meets the vertical line x = κ, substituting σ gives v₁ = z_y sin θ − (q + (cos θ)/2 − κ)(cos θ)/t. Since 1 − cos θ ≤ t²/2,

|v₁| ≤ |q + 1/2 − κ| (cos θ)/t + |z_y| sin θ + t/4.

With the smaller of the two bounds for |v₁|:

- a vertical line gives at most J(v₁²/t + |v₁|V) if J > 0. If J < 0 it gives at most |J|V²t/4, the largest value of |J|(v₁v_e − v₁²/t) over v₁.
- a horizontal line gives at most |J|(v₁²t + |v₁|V).

For the third term, ∂v₁/∂t = cos²θ(z_y cos θ − z_x sin θ) + 2σt cos⁴θ. The first part is constant along the edge. Summed over the four edges, it is at most √2(|z_x| + |z_y|)(ρ_max − ρ_min), with the largest and smallest density that the edges can meet. For the second part, integration by parts with (σ² − 1/4)/2 gives |∫ σρ dσ| ≤ (sum of the jumps along the edge)/8, so it is at most t/4 times that sum for each edge.

All these terms are multiplied by Δt²/8. The program takes the largest jumps among the cells that the edge can reach in the box and rounds the result up.

**The first slope interval.** For t in [0, t₁] with t₁ = 2⁻²⁰ the terms with 1/t are of no use. In this interval no edge of an upright square passes a jump line in the interior of a box, so A at t = 0 is linear in x and in y separately and equals its interpolation. Going from t = 0 to t moves the centre along its line with |z_x|, |z_y| ≤ 0.51. The square then loses an area of at most half of ∫ |v₁| dσ summed over the edges, which is less than 1.6t. So A(t) lies within 1.6ρt of its value at t = 0, with ρ the largest density nearby. The interpolation error is at most 2 · 1.6ρt₁, and the program subtracts 4ρt₁.

**Corner values.** The weight A at a corner is a sum over the boundary of the square. For each edge the program walks through the cells that the edge crosses and adds (weight of the strip to the left of the edge) times (step in height). Where a vertex of the square lies outside the board, the walk stays on the wall and encloses a smaller region. All coordinates are rounded to 1/G. A vertex is then off by at most 3 units in each coordinate, so an edge is off by at most 6 units in the horizontal direction, and rounding along the walk adds at most 2 more. The four edges together have length 4. The error is therefore below 40ρ_max units of 1/G, and the program subtracts 60ρ_max.

## 5. Arithmetic

Slopes have denominator 2²⁴. Square roots are corrected by exact squaring. Lower bounds are rounded down and upper bounds up. Lengths are integers in units of 1/G and the coordinates of boxes have 18 further binary digits. Weights are signed 64-bit integers in units of 1/G², and larger products use 128-bit integers. A unit square fits in a window of side 1.415. The program checks at the start that the weight in any such window is below 2⁶³/G², so no sum overflows.

The number E is computed with floating-point numbers and enlarged by a relative 10⁻⁹ and by 1000 units of 1/G². The formulas contain only sums, products and quotients of numbers of moderate size, so their relative error is below 10⁻¹². Otherwise floating-point numbers only decide which side of a box is halved next, which lines are looked at again and when to stop early on a box that will fail. These choices affect the running time and cannot make a box pass.

The program stops with an error if an assertion fails, if a box reaches the depth limit, or if the number of boxes for one starting region reaches its limit.
