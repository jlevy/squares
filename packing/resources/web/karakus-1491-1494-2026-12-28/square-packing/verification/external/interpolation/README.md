# Tapered interpolation and area corrections

[Theorem and example](../../../docs/finite-square-packing.md#tapered-interpolation) · [Paper](../../../papers/tapered-interpolation.pdf) · [Lean statements](../../../SquarePacking/Finite/Interpolation.lean) · [Verification scope](../../../docs/verification.md#tapered-interpolation)

## Calculate a lower bound

Run from the repository root with Python 3.10 or later. Both calculators use the standard library and the [62 wall profiles](profiles.csv). The combined calculator also reads the finite inputs below.

```sh
python3 -IB verification/external/interpolation/lower.py --details 390937 391250 1049600 12848640
```

```text
s(390937) >= 625.2535485704  five-unit correction
s(391250) >= 625.5041312012  iterated interpolation (base 16.5108)
s(1049600) >= 1024.5023187322  growing correction (D=14)
s(12848640) >= 3584.5010810432  growing correction (D=14)
```

[`lower.py`](lower.py) returns the largest of the included lower bounds at ten decimal places, rounding each side down. It compares area, the [three-term formula](#three-term-bound), both interpolation rules, the [five-unit tests](#five-unit-bound), the [growing correction](#growing-correction) and the following finite inputs.

- Individual sides come from the [47 local and cited inputs](../square-packing/inputs.txt), the [shortened boards](../six-deletions/shortened/claims.csv) and the [seven-deletion certificates](../seven-deletions/inputs.txt). A winning strict certificate prints `>`. Other estimates print `>=`.
- The grid tests use [small-grid thresholds](../../../docs/grid-deficiency.md#values-and-bounds-by-grid-size), [fixed deletions through nine](../../../docs/grid-deficiency.md#guarantees-for-larger-grids) and the [effective checker’s cutoffs](../effective/README.md). For $10\le d\le100$ they use the inclusive starting sides from `finite_cutoffs()`. From $d=101$ they test $19^3d^8\le(2K)^3$ for $K=\lceil\sqrt n\rceil$. The calculator also applies [de Winter’s T-458](https://squaremath.org/result/t-458.html).

The output flags [reported equalities](../../../docs/grid-deficiency.md#reported-equalities) at 12, 30, 43 and 248 tiles even without `--details`. Use `--no-reports` to exclude those four inputs. The other cited bounds remain available.

```sh
python3 -IB verification/external/interpolation/lower.py --no-reports --details 42 43 58
```

```text
s(42) > 6.8750000000  seven-deletion certificate
s(43) >= 6.9440000000  shortened board
s(58) >= 7.9804000000  shortened board
```

For $6\le k\le9$ the five-unit term uses the [small-grid theorem](../../../SquarePacking/Finite/Grid.lean#L51). For $9\le k\le20$ and $k^2<n\le(k+1)^2-7$, [de Winter’s T-454 and predecessors](https://squaremath.org/result/t-454.html) give the stronger correction $49/8$. For $21\le k<610$ the calculator runs the finite tests once per requested row. From $610$ it uses the uniform theorem. From $1024$ it skips both interpolation rules by the profile comparison below.

## Three-term bound

```sh
python3 -IB verification/external/interpolation/lower.py --simple 59 442 1040 28901
python3 -IB verification/external/interpolation/simple.py
```

The first command evaluates the [closed formula](../../../docs/finite-square-packing.md#a-three-term-lower-bound) for $n\ge36$ by integer square roots. The combined calculator can skip this term whenever the capped five-unit bound applies, since that bound is at least as large.

[`simple.py`](simple.py) checks the [423 remaining pairs](../../../SquarePacking/Finite/Simple/Flux.lean#L47) using the [cover of side 21.1936](winter/witnesses/21.1936.txt) at depth nine. Extend by $k-21$ periods and take ramp width $(w-1.416)/2$ and contraction $1/25$. The original cover suffices in 193 cases and the chord in 230. Each certified side $y$ satisfies $y>4$ and $(y-4)^2>(k-4)^2+m$.

The comparison uses [Hosono’s T-180](https://squaremath.org/result/t-180.html). [`hosono.tsv`](hosono.tsv) contains `d0`, `d1`, `certified_line.alpha` and `certified_line.beta` in the order of [Hosono’s exact interval data](https://raw.githubusercontent.com/wand125/square-packing/main/problems/closed-form/intervals.json) (release `closed-form-v1`). The checker verifies the table digest, coverage and both endpoints of every affine piece, including both sides of each internal break. It also brackets the four displayed examples between consecutive multiples of $10^{-10}$. The [Lean comparison](../../../SquarePacking/Finite/Simple/Comparison.lean#L29) uses the resulting inequalities for $4S^\ast$.

## Interpolation alone

```sh
python3 -IB verification/external/interpolation/bound.py --details 1040
python3 -IB verification/external/interpolation/bound.py --linear 1040
```

The first command gives $s(1040)\ge32.3482375386$. The affine rule gives $s(1040)\ge32.3482198529$. Supply several counts on one command line to reuse the extended boards. All decisions use fractions, and the displayed side is rounded down to ten decimal places. A result marked `area bound` means no tested trial improved on $\sqrt n$.

For each base side $b$, add $j=\lfloor\sqrt n\rfloor-\lfloor b\rfloor$ whole periods when $j\ge0$. Let $w$ be the resulting core width. The two methods share the same wall estimates.

| Rule | Ramp width divided by $w-1.416$ | Initial contraction | Evaluation |
| --- | --- | --- | --- |
| Affine | $7/16$ | $3/400$ | The chord through the two cost and side pairs |
| Iterative | $17/40$, $7/16$, $9/20$, $19/40$ | $1/100$ | Four updates per admissible trial |

A board whose original cost is below $n$ gives its side directly. A trial must have cost strictly below $n$ to use the recurrence. At equality with the original cost, a strictly cheaper trial justifies the limiting side. The calculator takes the largest available bound. These fixed parameters make the calculation reproducible and carry no claim of optimality.

## Five-unit bound

For $n=k^2+m$ with $1\le m\le2k$, [these ranges](../../../docs/finite-square-packing.md#five-units-above-the-area-bound) satisfy $s(n)^2\ge\min\lbrace(k+1)^2,n+5\rbrace$. Check one row or reproduce the entire sweep from the repository root.

```sh
python3 -IB verification/external/interpolation/layers.py --row 350
python3 -IB verification/external/interpolation/layers.py
```

The row output lists inclusive ranges of offsets $m$. For example, the combined check at $k=350$ covers $10\le m\le700$. The full run tests all 389,580 nonsquare counts for $21\le k\le624$ and checks the constants used in the uniform proof for $k\ge610$.

| Test | Additional counts covered |
| --- | ---: |
| Interpolation using 32,437 trials | 252,990 |
| Deletion bounds | 18,336 |
| Triangular flux | 97,522 |
| Signed flux | 3,623 |
| **Total** | **372,471** |

The 17,109 remaining counts are gaps in these tests. The first is $442$. To inspect interpolation and deletion bounds alone, run [`five.py`](five.py) with the same arguments.

### Interpolation and deletions

1. Use the calculator’s profiles and price with $r=(w-1.416)/2$ when $L^2-5>U$ and $L^2-5\ge k^2+1$. Starting at $t=1/25$, take three secants of $\mathcal S(t)^2-\mathcal C(t)-5$ through the value at zero. Round each proposed $t$ down to a multiple of $10^{-12}$. This only selects a trial.
2. Check the affine ramp condition and put $V=\mathcal C(t)$, $Y=\mathcal S(t)$. When $V<U$, $V+5\le Y^2$ and $U-V\le2Y(L-Y)$, [the interval theorem](../../../SquarePacking/Finite/Interpolation.lean#L82) covers $\lfloor V\rfloor+1$ through $\lfloor L^2-5\rfloor$. All comparisons use exact fractions. A failed inequality stops the check.
3. Set $K=k+1$ and $h=K^2-n$. For $h\le8$ use [eight deletions](../../../docs/finite-square-packing.md#eight-deletions-from-a-square-grid) and monotonicity. For $K\ge32$ and $9\le h\le7+\lfloor(K-14)/6\rfloor$ use [de Winter’s T-458](https://squaremath.org/result/t-458.html) only when the positive side bound squares to at least $n+5$.

For example, the trial at $k=282$ with base $17.2946$ covers $79{,}677$ through $79{,}685$. The margin $Y^2-V-5$ is less than $10^{-9}$. [Tests](test_bound.py) check this trial against the sum of the band minima, both endpoint inequalities and the treatment of integral costs. The [verification guide](../../../docs/verification.md#tapered-interpolation) describes the geometric inputs.

### Perimeter tests

[`layers.py`](layers.py) checks the numerical inequalities of [Five units above the area bound](../../../papers/five-units-above-the-area-bound.pdf). The [proof guide](../../../docs/verification.md#five-units-above-the-area-bound) separates the geometric arguments from the checks. All comparisons use fractions or integers. The script refuses to run with Python assertions disabled.

1. Check the supporting tangents for the disk perimeter by enclosing $\pi$ with Machin’s formula and using alternating Taylor bounds. Check the flux coefficients and both sets of inequalities for the linear weight.
2. For each of eight signed tests, bound the positive kernel and the two envelopes on 384 equal intervals. The factor $s$ in the moment is integrated exactly. Round each contribution **up** to a multiple of $10^{-12}$. Both tests in equation (7) must pass.
3. For a hypothetical packing of side $k+r$ and waste at most five, $2kr\le m+5$. A triangular row $(R,X)$ applies when $m+5\le2kR$ and $k(m-5)\ge X(m+5)$. A signed row applies when $k\ge k_0$, $m\ge m_0$ and $m+5\le2kR$. The script checks these conditions on each count left by `five.py` and verifies all stated ranges.
4. For $k\ge610$ the [uniform proof](../../../SquarePacking/Finite/FiveUnits/Rows.lean#L120) splits at $r=0.02,0.7,0.927$. The small range requires only the signed rows beginning at 610, 500 and 400. The last range uses [cyanseek’s contraction estimate](https://github.com/jlevy/squares/issues/1379).

## Growing correction

[Theorem and comparison](../../../docs/finite-square-packing.md#a-growing-area-correction) · [Paper](../../../papers/a-growing-area-correction-for-square-packing.pdf) · [Lean hypotheses](../../../SquarePacking/Finite/Growth.lean) · [Verification scope](../../../docs/verification.md#a-growing-area-correction)

```sh
dir=verification/external/interpolation
python3 -IB "$dir/growth.py"
python3 -IB "$dir/growth_tail.py"
python3 -IB "$dir/test_bound.py"
```

- [`growth.py`](growth.py) checks the case $5<E\le101$. For the moving cut it uses six fractional intervals and 512 right endpoints each. Near the next integer it bounds the two projection variables on 15,096 terminal cells, choosing the best of six tapered tests at each step. The integer scale is $10^8$. Rates round down and reciprocals round up.
- [`growth_tail.py`](growth_tail.py) checks $E\ge101$ using the lower enclosure $E^{1/3}\ge4.65$. The normalized Fourier bound includes $0.103/E^{5/3}$ for the real side. On 350 cells all three upper bounds for $k/E^{8/3}$ are below 11 under the trial assumption. Four additional rows at larger scales use the same proof on another 2,070 cells. The scripts assume the geometric and Fourier estimates in the paper.
- [`test_bound.py`](test_bound.py) checks $q\le d$ on each profile of depth $d$. Once the core reduction applies, the ceiling $L^2-U$ has constant negative slope in the number of periods. The largest ceiling is below five at $k=1024$ and below zero at $k=3355$. Checking the previous rows locates these transitions for the ceiling, which need not be attained.

For a nonsquare count $n=k^2+m$ the power calculation starts with $D=14$. It applies each row below when $k^3\ge D^3 E_0^8$, using the current denominator $D$. This forces $E>E_0$ in any packing below the next grid. Lean proves the [first switch](../../../SquarePacking/Finite/Growth.lean#L49) and the [successive switches](../../../SquarePacking/Finite/Growth/Refinements.lean#L32) under the stated hypotheses. The last four Fourier estimates are inputs from the paper and script.

| Waste threshold $E_0$ | 101 | 1000 | 8000 | $10^6$ | $10^9$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| New denominator | 11 | $13/2$ | $9/2$ | 3 | 2 |

With $S=10^{10}$ it searches for the largest integer $y\le(k+1)S$ for which

```math
D^3\max(0,y^2-nS^2)^8\le k^3S^{16}.
```

Thus $y/S$ rounds the capped side down using integers alone. The tests include the first row of each coefficient, an exact eighth power, the cap and very large counts.

## Reproduce the inputs

```sh
dir=verification/external/interpolation
python3 -IB "$dir/test_bound.py"
python3 -IB "$dir/verify.py"
python3 -IB "$dir/verify.py" --geometry --jobs 2
python3 -IB "$dir/geometry.py"
```

- [Calculator tests](test_bound.py) compare the implementation with the sum of the band minima in the paper. They check strict and limiting cases, downward rounding, all 47 original inputs, reported equalities and the inclusive deletion cutoffs.
- [Profile reconstruction](verify.py) checks the pinned file digests, symmetries, periodic translations of cells and lines, core density and strip masses. It reconstructs each wall by taking the minimum density along its repeating part and compares all fields with the CSV.
- Adding `--geometry` compiles the [upstream C++ checker](winter/src/check.cpp) and runs it on every base witness. Use a C++17 compiler with 128-bit integer support, for example `--cxx clang++`. The checker must report the expected board side and pass all 62 times.
- The [real-arithmetic tests](geometry.py) require `z3-solver`. CI uses version `4.15.4.0`. These check polynomial implications for the inverse projection, chord geometry, derivatives and midpoint error. Each negation must be unsatisfiable. The geometric construction and the passage from pointwise estimates to wall measures are explained in Sections 2 and 4–6 of the paper.

### Profile format

The columns `base`, `depth`, `C`, `S` and `q` give $b,c,C_0,J,q$ in the paper. The central density before reduction is $16777753/16777216$. Each entry `x/d/h` in `bands` describes a component of a layer of the normal density. Its width is $x/10^9$, its change in jump count is $d$, and its height is $h/2^{24}$. The [Lean band](../../../SquarePacking/Finite/Interpolation/Price.lean#L23) stores the jump count and width after multiplication by the height.

### Source and license

Joost de Winter's [periodic witness distribution](https://github.com/JoostdeWinter/square-packing/tree/d195a28736859a7d4ecf3ee71029f51f2d2808e1/lower_bounds_dec26_walls) supplies the [62 witnesses](winter/witnesses/), C++ checker, [original manifest](winter/SHA256SUMS) and [MIT license](winter/LICENSE). These files are unchanged. The original manifest lists additional files. The local verifier uses only the included subset. See the [original verification argument](https://github.com/JoostdeWinter/square-packing/blob/d195a28736859a7d4ecf3ee71029f51f2d2808e1/lower_bounds_dec26_walls/PROOF.md) for the coverage check. The interpolation rules in [`bound.py`](bound.py) use no table of earlier bounds.
