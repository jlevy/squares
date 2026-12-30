# Finite verifier for sides 30 and 41

[verify.c](verify.c) is a standalone adaptation of [asa.jp's original checker](https://github.com/asa20261224/squares-k2-minus-9). It retains the original MIT license. It takes one finite table per invocation and uses integer arithmetic for all verification decisions. The default executable supports both board sizes.

## Changes to the original checker

- The finite board has 24 cells per unit. The input permits sides 30 and 41. The program checks the sign and range of all entries, diagonal symmetry of the area quadrant, exact total mass, and trailing data. On an even board the central line is counted once in each direction. The mass deficit must strictly exceed 9 or 10, respectively.
- The verifier uses the quarter-board symmetry reduction for cell and line lookup. It searches all 27 half-angle intervals through $45^\circ$. There is no periodic continuation or extrapolation to other board sizes.
- The angular, length, mass and error scales are given in [CHECK24.md](extend/CHECK24.md). The small-tilt method integrates the crossing envelopes along each segment. [SmallTilt.md](extend/SmallTilt.md) gives its estimates. The rounded centre area and the coupled line calculation use the original primitives at the new scale.

## All-tilt improvements

- For each edge, bound the shift at each grid crossing using the smaller of a global displacement estimate and a local angle derivative estimate. Use the resulting interval length to restrict the jump lookup and bound the mean angular coefficient. Opposite edges cancel part of the change in the smooth reference term.
- The optional AVX-512 path gathers eight entries at once. For the part of a jump with known sign along the normal, a separate estimate bounds the total loss in the displacement direction. The scalar path keeps the ordinary two-sided estimate. [AllTilts.md](extend/AllTilts.md) derives both, and [Arithmetic.md](extend/Arithmetic.md) gives the product ranges and rounding rules.
- The first-order line estimate uses one-sided curvature bounds. Monotonicity of the line primitive justifies shifting the affine endpoint in the adverse direction. Split scores include these remainders. In some cases only the first-order estimate is tested before subdivision. Each split still covers both children.
- Precomputed row primitives and jump tables are reconstructed from the input table alone. The code uses no search history, floating-point optimization result, or hardware-specific numerical tolerance.

## Reproducing the two code paths

Use GCC with arithmetic right shifts, signed 128-bit integers and the indicated traps. Compile on the machine that runs the native executable.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify
gcc -O3 -DQ24_SCALAR -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify-scalar
```

When both `__AVX512DQ__` and `__AVX512CD__` are defined by GCC, the native program uses the eight-lane path for groups of at least six candidate lines. Otherwise it uses the scalar path. The second command selects the scalar path on any supported machine. The following short checks exercise a column on each side.

```sh
OMP_NUM_THREADS=1 ./verify side30.txt 14 14
OMP_NUM_THREADS=1 ./verify-scalar side30.txt 14 14
OMP_NUM_THREADS=1 ./verify side41.txt 20 20
OMP_NUM_THREADS=1 ./verify-scalar side41.txt 20 20
```

A column check reports `PARTIAL RUN` and makes no full-board claim. For a full verification run these commands with no column restriction and no work budget.

```sh
unset Q24_BUDGET
OMP_NUM_THREADS=8 ./verify side30.txt
OMP_NUM_THREADS=8 ./verify side41.txt
```

Substitute `./verify-scalar` for `./verify` to check both tables without the signed-jump reduction. The path chosen can affect subdivision counts and the smallest accepted lower bound. A successful full check requires zero open boxes and a final `PROVED` line. An incomplete run, a trap or an explicit rejection proves nothing.
