# An asymmetric pinwheel for 211 unit squares

**Result, 18 December 2026.** This packing proves
$s(211) \leq 14.9932696843936748$.
The last digit is rounded **up**. The previous [SquareMath bound](https://squaremath.org/cases/211.html),
credited to Ostashev, is 14.993549626299421038935530460882. The decrease is
approximately **0.000279941905746278**. Optimality remains open.

![The 211-square packing](n211.png)

## Checking the result

Run the following commands in the extracted directory with Python 3. No packages, network access or search runs are required.

    python3 check.py
    python3 vertices.py n211.pin

The first command checks the claimed side and all 211 wall tests and 22,155 pairs by exact projection. The second reconstructs all 844 vertices and checks disjointness with bounding boxes and directed edge tests. Both use integers. Each took less than one CPU second on the test machine.

For the Squares Project, **n211-basis.yaml** is the compact Witness/v2 file. **n211-corners.yaml** expresses the same geometry by explicit vertices. The exact upstream results agreed on both representations. The independent project checker also accepted the corners. The CLI output for the basis file is in **n211-basis.json**.

To reproduce the upstream check, place the basis file in the `packing` directory of [the tested revision](https://github.com/jlevy/squares/tree/d20bb6ff6ac50465e5254005d04acd56bcd63550/packing) and run there

    uv run --no-dev --extra symbolic --frozen packing-witness verify --rational-backend gmp n211-basis.yaml --json

## Why this proves the bound

The first row of **n211.pin** gives the count, the side numerator $L$ and the denominator $D=10^{70}$. Each remaining row $(x,y,t)$ places a square at $(x/D,y/D)$. Define

$$
 a=D^2-t^2,\qquad b=2Dt,\qquad q=D^2+t^2.
$$

Since $a^2+b^2=q^2$, the vectors $u=(a,b)/q$ and $v=(-b,a)/q$ form an orthonormal basis. Adding $(\pm u\pm v)/2$ to the center gives the four corners of a unit square. Its half-width in either coordinate is $(|a|+|b|)/(2q)$. Comparing this half-width with the distances of the center to the four walls proves containment.

For each pair, project the displacement of the centers onto each of the four basis directions from the two squares. Let $M$ be the largest absolute projection. Along any of these directions the sum of the two projected half-widths is

$$
 R=\frac{1+|u_i\cdot u_j|+|u_i\cdot v_j|}{2}.
$$

Whenever $M\ge R$, at least one direction separates the interiors. Touching is allowed. **check.py** multiplies this inequality by $2Dq_iq_j$ and checks it with integers for every pair. No tolerance is used. It also checks $L/D\le 14.9932696843936748$ and compares the fraction with the previous exact witness.

## How the pattern was found

A tilted 4 by 4 central block meets four unequal arms. The two longer arms each have rows of 2, 3, 4, 4, 5 and 5 squares. Each shorter arm has rows of 3, 4 and 5. This gives
$16+2(23)+2(12)=86$ tilted squares, leaving 125 aligned squares in the corners. All 86 turn clockwise. Of those, 54 have exactly the same rational direction, about 21.242286° clockwise.

The search varied the arm lengths, the sizes of the corner blocks, the central rectangle and the slope. A 22° starting angle worked. We relaxed overlaps and then repeatedly linearized the active non-overlap and containment constraints while minimizing the side. The final refinements used high precision before conversion to rational coordinates.

The two scripts in **method/** serve different purposes.

- `seed211.py` generates the original geometric pattern. Its output is a list of approximate poses with overlaps, for studying the design.
- `seed211.pin` is the feasible intermediate packing after contact relaxation. Run `python3 method/optimize.py method/seed211.pin refined.pin` and then `python3 vertices.py refined.pin` to repeat and check the final optimization. This reproduced **n211.pin** byte for byte with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and mpmath 1.3.0. Other solver versions may find different feasible coordinates.

## Comparison and credits

The previous [exact witness](https://github.com/jlevy/squares/blob/d20bb6ff6ac50465e5254005d04acd56bcd63550/packing/witnesses/known-best/n-211.yaml) and record data are credited to Joshua Levy, [the squares project](https://github.com/jlevy/squares), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pinwheel idea follows Evan Daniel’s [157](https://squaremath.org/cases/157.html) and [308](https://squaremath.org/cases/308.html) constructions and the [later larger pinwheels](https://github.com/jlevy/squares/issues/1278). The search, construction and checks were produced with GPT-6.3 Astra (OpenAI) under the direction of Joost de Winter.

Nevska’s score for 211 in the [17 December Kaggle per-puzzle snapshot](https://www.kaggle.com/code/inversion/squares-in-squares-per-puzzle-leaderboard?scriptVersionId=384130835) was 14.99354962629942103878…. The new side is also below that value. **scores-2026-12-17.json** lists the three rows used in the comparison. The leaderboard supplies scores only. This archive claims an improvement over the cited references, without a claim about unpublished results.
