# Verifying the side-28 and side-29 measures on a 1/24 grid

Numerical search, certificates and verification for K = 28 and 29 by GPT-6.3 Astra under the direction of Joost de Winter. These estimates are inherited from the earlier side-30 and side-41 verifier, based on asa.jp’s method.

[`verify.c`](../verify.c) carries forward the earlier side-30 and side-41 checker. The [covering argument for k² − 9](https://github.com/asa20261224/squares-k2-minus-9/blob/fe374ed5898eb224bfd5237345328c46210ced64/PROOF.md) is due to asa.jp. The [upstream checker on the 1/24 grid](https://github.com/asa20261224/squares-k2-minus-10/blob/8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff/exact/verify_exact.c) is from the k² − 10 repository. The source retains the original copyright and license. See [Changes.md](../Changes.md) for a summary, including how to run both arithmetic paths. This note gives the changes to sections 2 and 5 of [the underlying proof](../rigorous/CORE-PROOF.md). This is a computer-assisted argument with hand-checked inequalities. It has no Lean verification.

## Use and interpretation

Run these commands in the directory containing `verify.c` and the tables.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify
OMP_NUM_THREADS=8 ./verify side28.txt
OMP_NUM_THREADS=8 ./verify side29.txt
```

Use GCC with arithmetic right shifts, signed 128-bit support and the indicated overflow traps. A crash, rejection, unresolved box or incomplete run proves nothing. Optional inclusive arguments `i j` restrict start columns to a subset of 0 through 13 for side 28, or 0 through 14 for side 29. Optional `Q24_BUDGET` limits work by failing unresolved starting boxes early. The count of open boxes counts failed **starts**, with one example per failure. Removing the budget permits further subdivision.

The header reads `FINITE K 24 4294967296`, with $K=28$ or $29$ and density denominator $d=2^{32}$. A final line after the numeric rows reads `# GPT-6.3 Astra`. The C parser also permits powers of two from $2^{16}$ to $2^{32}$. Set $h=12K$ and $l=\lfloor K/2\rfloor$. The first $h$ rows form a symmetric $h\times h$ area array. The next $l$ rows form an $l\times h$ line array on $x=1,\ldots,l$ in order of increasing height. Reflect across the two midlines and exchange coordinates to obtain the whole board and both families of lines. All entries lie in $[0,16d]$. Write $A,L$ for the respective integer sums and $Z$ for the last line row sum if $K$ is even, zero otherwise. The total mass equals
$$
M=\frac{4A+4\cdot24(2L-Z)}{576d}.
$$
Each entry of the stored area quadrant occurs in four quadrants. A line segment has two possible heights and is copied to horizontal lines. For a vertical line off the centre there are also two possible abscissae. The axis at $x=14$ on the side-28 board maps to itself under left-right reflection. Counting it twice would give an incorrect mass.

Full acceptance with $M<n$ gives $s(n)=K$ for $(K,n)=(28,775)$ or $(29,832)$. If a smaller packing existed, enlarge it slightly inside the open side-$K$ square. The concentric closed unit squares would then be disjoint, requiring mass at least $n$. The integer grid gives the reverse inequality.

## Changes to the bounds

Use $q=24$ cells per unit. Lengths are measured in cells with resolution $2^{-48}$, and one tick is $1/(576\cdot2^{44})$ of mass. Area density integers use scale $2^{32}$ after exact conversion. Line densities get the additional factor $q$. Derivatives for translations use $C=q\cos\theta,S=q\sin\theta$ and those for angle use products of these lengths and $q^2$. The motion bound is $q h_\theta$. A tilted square spans at most $q\sqrt2<34$ cells. In the paired-line formulas $q\tan(\theta/2)$ is represented by $6U$ because $U$ uses 50 fractional bits. The paired-line method keeps the original trigonometric inequalities. The first-order line method uses shifted affine endpoints and one-sided curvature bounds, as explained in [AllTilts.md](AllTilts.md).

The paired-line upper endpoint is the lesser of a rising branch and a falling branch. The latter is bounded below by $Y_0+C_1$. With $a=q u_0$, $b=q u_1$, $T=Y_0+(S+C)_{\min}-b$ and $t$ an upper bound for $\tan\theta$, the switch therefore occurs at
$$
\max\left(T+\frac{b-a}{1+t^2},\ Y_0+C_1-a\right).
$$
Here $T+a>Y_0+S_0$ since $b-a\le q/64$. The second argument of the maximum handles independently rounded trigonometric bounds at very small tilt. Before $Y_1$ the mass difference is nondecreasing. After the switch it is nonincreasing. Between those positions the code tests both families of cell crossings and the caps of the affine terms.

Reflections put the centre in the lower-left quarter. Swapping coordinates there permits nonnegative tilts through 45 degrees. The only geometric skip is when the centre lies beyond that quarter throughout the box. The search covers all positive tilts through $45^\circ$, since the upper endpoint of $U$ rounds up. At zero tilt use upper semicontinuity of the mass of closed squares under rotation. Every neighbourhood of the limiting square contains all sufficiently close squares. Finiteness of the measure gives the assertion by shrinking neighbourhoods. No argument about periodic strips is needed.

## Rounding allowances

The directed roundings in section 5 apply except as specified in the supplements. The uniform subtraction of $2^{20}$ ticks exceeds the following allowances for other errors. Write $\epsilon=2^{-48}$ cell. The absolute density of the area integrand $g=\rho-1$ and each jump are at most 16, or $2^{48}$ ticks per square cell. All accepted boxes have $h_x,h_y\le1/2$ and $h_\theta<1/63$.

- **Rounded vertices, 2,048 ticks.** Flooring $u^2$ to 62 bits and then $C,S$ to 48 bits changes each length by less than $2\epsilon$. Corresponding vertices move at most $4\sqrt2\epsilon$. Bound the symmetric difference by the outer parallel strips of both polygons, each of perimeter below 97, including the circular corner terms.
- **Cell crossings, 262,144 ticks.** There are at most 25 crossings per coordinate per edge, each displaced by at most 26 units of $2^{-58}$ in edge parameter. The first crossing time uses at most two floors, the others one more per step. The floor of the reciprocal contributes at most one unit to the first crossing because the starting distance is at most one cell. Even counting both coordinates, changing the row primitive by up to twice $984\cdot2^{48}$ ticks per cell over these intervals costs less than $8\cdot25\cdot26\cdot48$ ticks, since $|dy/dt|\le24$. The factor 48 rounds up $2\cdot984\cdot24/1024=46.125$, including the extrapolation of less than $\epsilon$ from a column assignment off by a crossing. The resulting 249,600 ticks fit under this allowance for both boards. Midpoint errors below $2\epsilon$, the primitive shift and the two final shifts of each edge cost fewer than **4,096** more ticks.
- **Area derivatives, 4,096 ticks.** Use as reference the piecewise constant densities assigned along the rounded edges. Each assigned cell is within $26\cdot24\cdot2^{-58}<\epsilon$ of the rounded position. The motion term $m$ includes an additional $8\epsilon$ for vertex and cell assignment errors. See [AllTilts.md](AllTilts.md) for the crossing bounds and [Arithmetic.md](Arithmetic.md) for their rounding. In tick units the reference integrals $I$ lose less than $2^{-8}$ per edge, and the moments $K$ lose less than $2^{-8}+51\cdot2^{-10}$ from the additional floors of $t^2/2$. Coefficient errors in $C,S$ are below $2\epsilon$ and those in their rounded products below $100\epsilon$. Even the angular derivative costs less than $4(100+576(2\cdot2^{-8}+51\cdot2^{-10}))+3$ ticks per radian. Variation terms use upward rounding and the enlarged motion.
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

The area quadrature uses the reference cells assigned by `edge` or `sharp`. The acceptance bound uses one of two estimates for changes of those cells. On the first tilt interval $0\le u\le1/64$, `sharp` handles boxes with a small edge component or a width large relative to that component. It uses [SmallTilt.md](SmallTilt.md). On the remaining boxes `crossings` uses [AllTilts.md](AllTilts.md), including in the first interval if the box is sufficiently narrow. The smooth variation and line modifications in [AllTilts.md](AllTilts.md) apply throughout. [Arithmetic.md](Arithmetic.md) details the fixed-point calculations and the optional eight-lane implementation.

The variable `first_tilt` is thread-local and is set for every initial box. On later tilt intervals the first split may be forced along the angular coordinate. The subdivision order does not change the region covered. The plain verifier reads only the final weight table. The optional [guided build](../Replay.md) also reads subdivision directions. Both recompute the covering test from the integer entries.
