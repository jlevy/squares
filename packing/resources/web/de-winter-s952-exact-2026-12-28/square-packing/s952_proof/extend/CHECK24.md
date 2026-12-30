# Verifying a side-31 measure on a 1/24 grid

[`verify31.c`](../verify31.c) adapts [asa.jp's MIT-licensed C checker](https://github.com/asa20261224/squares-k2-minus-9) for **FINITE 31 24** tables. The original copyright and license are in the source. This note gives the changes to sections 2 and 5 of [the underlying proof](../rigorous/CORE-PROOF.md). This is a computer-assisted argument with hand-checked inequalities. It has no Lean verification.

## Use and interpretation

Run these commands in the directory containing `verify31.c` and `table.txt`.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify31.c -o verify31
OMP_NUM_THREADS=8 ./verify31 table.txt
```

Use GCC with arithmetic right shifts, signed 128-bit support and the indicated overflow traps. A crash, rejection, unresolved box or incomplete run proves nothing. Optional inclusive arguments `i j` restrict start columns to a subset of 0 through 15. Optional `Q24_BUDGET` limits work by failing unresolved starting boxes early. The count of open boxes counts failed **starts**, with one example per failure. Removing the budget permits further subdivision.

The supplied header is `FINITE 31 24 16777216`, with scale $D=2^{24}$. The C parser also permits powers of two from $2^{16}$ to $2^{32}$. Supply a symmetric $372\times372$ area array, then a $15\times372$ line array on $x=1,\ldots,15$ in order of increasing height. Reflect across the two midlines and exchange coordinates to obtain the whole board and both families of lines. All entries lie in $[0,16D]$. If $A,L$ are the respective sums of the supplied integers, the mass is exactly
$$
M=\frac{4A+8\cdot24L}{576D}.
$$
A full acceptance with $M<952$ (displayed $c\ge9$) yields $s(952)=31$. For if a smaller packing existed, enlarge it slightly inside the open side-31 square. The concentric closed unit squares would then be disjoint, requiring mass at least 952. A grid gives the reverse inequality.

## Changes to the bounds

Use $q=24$ cells per unit. Lengths are measured in cells with resolution $2^{-48}$, and one tick is $1/(576\cdot2^{44})$ of mass. Area density integers use scale $2^{32}$ after exact conversion. Line densities get the additional factor $q$. Derivatives for translations use $C=q\cos\theta,S=q\sin\theta$ and those for angle use products of these lengths and $q^2$. The motion bound is $q h_\theta$. A tilted square spans at most $q\sqrt2<34$ cells. In the paired-line formulas $q\tan(\theta/2)$ is represented by $6U$ because $U$ uses 50 fractional bits. In section 5.5 multiply second-derivative constants by $q$. Thus the tangent cases use $126,24,88,60$ as upper bounds for $q$ times $5.25,1,3.6,2.42$, and the cotangent Taylor remainders use $q/2=12$.

The paired-line upper endpoint is the lesser of a rising branch and a falling branch. The latter is bounded below by $Y_0+C_1$. With $a=q u_0$, $b=q u_1$, $T=Y_0+(S+C)_{\min}-b$ and $t$ an upper bound for $\tan\theta$, the switch therefore occurs at
$$
\max\left(T+\frac{b-a}{1+t^2},\ Y_0+C_1-a\right).
$$
Here $T+a>Y_0+S_0$ since $b-a\le q/64$. The second argument of the maximum handles independently rounded trigonometric bounds at very small tilt. Before $Y_1$ the mass difference is nondecreasing. After the switch it is nonincreasing. Between those positions the code tests both families of cell crossings and the caps of the affine terms.

Reflections put the centre in the lower-left quarter. Swapping coordinates there permits nonnegative tilts through 45 degrees. The only geometric skip is when the centre lies beyond that quarter throughout the box. The search covers all positive tilts, since the upper endpoint of $U$ rounds up. At zero tilt use upper semicontinuity of the mass of closed squares under rotation. Every neighbourhood of the limiting square contains all sufficiently close squares. Finiteness of the measure gives the assertion by shrinking neighbourhoods. No argument about periodic strips is needed.

## Rounding allowances

The directed roundings of section 5 are retained. The uniform subtraction of $2^{20}$ ticks exceeds the following allowances for other errors. Write $\epsilon=2^{-48}$ cell. The absolute density of the area integrand $g=\rho-1$ and each jump are at most 16, or $2^{48}$ ticks per square cell. All accepted boxes have $h_x,h_y\le1/2$ and $h_\theta<1/63$.

- **Rounded vertices, 2,048 ticks.** Flooring $u^2$ to 62 bits and then $C,S$ to 48 bits changes each length by less than $2\epsilon$. Corresponding vertices move at most $4\sqrt2\epsilon$. Bound the symmetric difference by the outer parallel strips of both polygons, each of perimeter at most 96, including the circular corner terms.
- **Cell crossings, 262,144 ticks.** There are at most 25 crossings per coordinate per edge, each displaced by at most 25 units of $2^{-58}$ in edge parameter due to cumulative floors. Even counting both coordinates, changing the row primitive by up to twice $744\cdot2^{48}$ ticks per cell over these intervals costs less than $8\cdot25^2\cdot36$ ticks, since $|dy/dt|\le24$. A column assignment off by a crossing can extrapolate by less than $\epsilon$, covered by the same bound. Midpoint errors below $2\epsilon$, the primitive shift and the two final shifts of each edge cost fewer than **4,096** more ticks.
- **Area derivatives, 4,096 ticks.** Use as reference the piecewise constant densities assigned along the rounded edges. Each assigned cell is within $25\cdot24\cdot2^{-58}<\epsilon$ of the rounded position. The jump windows have $8\epsilon$ extra distance and 64 extra time units, covering the vertex and crossing errors. Their radii are strictly below one cell. The adjacent and diagonal jumps therefore bound the pointwise variation to every position in the box. In tick units the reference integrals $I$ lose less than $2^{-8}$ per edge, and the moments $K$ lose less than $2^{-8}+51\cdot2^{-10}$ from the additional floors of $t^2/2$. Coefficient errors in $C,S$ are below $2\epsilon$ and those in their rounded products below $100\epsilon$. Even the angular derivative costs less than $4(100+576(2\cdot2^{-8}+51\cdot2^{-10}))+3$ ticks per radian. Variation terms use upward rounding and the enlarged motion.
- **Line endpoints and coefficients, 8,192 ticks.** Each of at most eight ends costs at most $8\epsilon\cdot24\cdot2^{48}=192$ ticks of centre displacement. The large cotangent product uses $(d-C)\cot\theta=(d-q)\cot\theta+Cu$, avoiding division of a rounded $C$ by a small sine. Every used cotangent product is bounded by the 64-cell test, and the uncorrected product in that identity by 75 cells. The 62-bit floor of $u^2$ therefore costs less than $\epsilon$ in a product before its final floor. In the first-order bound $u\ge2^{-20}$, so $|\cot\theta|\le2^{19}$. The 42-bit slope error is below $2\cdot2^{-42}$, costing at most $64\epsilon$ after multiplying by the half-width. The angular derivative error is below $2^{-23}$ cell per radian, using $8\epsilon\cdot2^{19}+100\cdot2^{-41}+2\cdot2^{-34}+8\epsilon<2^{-23}$. The extra remainder `grad` covers both and the centre error. The final gradient shifts lose less than one tick per coefficient.
- **Small-tilt minimum, 512 ticks.** The nonintegral breakpoint is tested at both neighbouring length integers. Even a displacement of $\epsilon$ costs at most 49 ticks per term for at most six terms. All remaining endpoint roundings in this bound are outward.

The allowances sum to 281,088 ticks. Integer overflow traps remain necessary. The saturation at 8,192 cells represents large magnitudes only. In particular the denominator ratios used by the cotangent Taylor bound are below this cap whenever the test is used. Indeed $h_\theta/\sin\theta_-\le2$, $h/\sin\theta_-\le64$, and $\sin\theta/\sin\theta_-\le3$. Together with $\cos\theta\ge1/\sqrt2$ and the 64-cell product test this bounds the ratio by $65\cdot3\sqrt2+64+48+1<400$.

## The final half-angle interval

The last allowed $u$ is $\sqrt2-1$. Its rounded upper endpoint in the integer representation is $U_{\max}=466363011288820$. It satisfies
$$
(2^{50}+U_{\max}-1)^2 < 2^{101} \le (2^{50}+U_{\max})^2.
$$
Every midpoint used for a nonempty interval of positive width is taken with a floor and is at most $U_{\max}-1$, so its true angle is at most $\pi/4$. The check only needs to bound angles up to $\pi/4$ in that interval. In the program's length units the rounded difference $S-C$ is $12$ at the upper endpoint and $-2$ at the preceding integer. For the final endpoint the line bound uses the width cap of 34 cells. The horizontal paired expression uses monotonicity of $\sin\theta-\tan(\theta/2)$, whose derivative is $\cos\theta-1/(1+\cos\theta)>0$ on this range. At saturation the relative error from flooring $u^2$ in a cotangent product is at most $2^{-62}/(1-u^2)$. Even at magnitude 8193 its effect is below $2^{-48}$ cell.

## Mapping the bounds to the one-file verifier

The two area estimates appear in [`verify31.c`](../verify31.c). This note covers the original pointwise estimate and [Crossing.md](Crossing.md) covers the integrated estimate. On the starting tilt interval $0\le u\le1/64$, the variable `first_tilt` selects the original pointwise density variation for every descendant, including the original angular bound. The remaining intervals use the combined estimate. The variable is thread-local and is set at the start of every initial box. On those intervals the first split may be forced along the angular coordinate. The subdivision order does not change the region covered. The single-file verifier reads the final weight table and never consumes search data, intermediate tables or previously accepted boxes.
