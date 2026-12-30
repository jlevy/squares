# Verifier for 775 and 832 tiles

GPT-6.3 Astra performed this work under the direction of Joost de Winter. The covering method and original integer checker are by asa.jp. The MIT notice is retained in [verify.c](verify.c) and [LICENSE-asa.txt](rigorous/LICENSE-asa.txt).

## Differences from the earlier side-30 and side-41 proof

The geometric bounds, arithmetic constants, ordinary subdivision and strict positive acceptance test in [the earlier checker](https://github.com/JoostdeWinter/square-packing/blob/main/s891_s1671_proof/verify.c) are unchanged. The source copy used for the adaptation had SHA-256 `d14e0de214b4c6f019802d814ed7ea4fb773ae60a4fb65d913737a7e98f62e3a`.

- The finite side is restricted to 28 or 29. Both cases require the greatest integer strictly below the deficit to equal 9. The Python launcher also checks the stricter search cutoff of 9.01.
- The numeric input format is unchanged. The final line after all the numeric rows must read `# GPT-6.3 Astra`. The C reader checks this attribution and rejects any extra token. Removing only this last line produces a plain FINITE file for use with a reader that expects a numeric file.
- The line at x = 14 on side 28 maps to itself under left-right reflection. Its horizontal image has the same multiplicity. On side 29 the last stored vertical line has a distinct image at x = 15.

The two new tables are finite. The checker uses no extension to a larger board, previous solution or periodicity assumption.

## Differences from asa.jp’s base checker

The accelerated bounds were developed for the previous pair of boards. The [core argument](rigorous/CORE-PROOF.md) is supplied for comparison. The following notes specify the version implemented here.

- [CHECK24.md](extend/CHECK24.md) describes the scales, the line-branch switch, the final angle interval and the rounding allowances.
- [SmallTilt.md](extend/SmallTilt.md) derives the estimate for an edge component near zero. [AllTilts.md](extend/AllTilts.md) bounds grid crossings along the moving edges, includes cancellation between opposite edges, and gives one-sided curvature estimates for line endpoints.
- [Arithmetic.md](extend/Arithmetic.md) covers the fixed-point arithmetic and the eight-lane path. When GCC defines both `__AVX512DQ__` and `__AVX512CD__`, the native build can use a bound based on the sign of a density jump. The scalar build keeps a two-sided estimate. Each mode reconstructs all lookups from the integer entries.

## Direct execution

Use a 64-bit GCC build with OpenMP, signed arithmetic right shifts and signed 128-bit integer support. The signed overflow and shift traps are part of the verification. Compile on the machine that runs the program.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify
gcc -O3 -march=native -DQ24_SCALAR -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify.c -o verify-scalar
unset Q24_BUDGET
OMP_NUM_THREADS=8 ./verify side28.txt
OMP_NUM_THREADS=8 ./verify side29.txt
OMP_NUM_THREADS=8 ./verify-scalar side28.txt
OMP_NUM_THREADS=8 ./verify-scalar side29.txt
```

The Python launcher first checks hashes and exact mass. Use the supplied inputs. The C scanner assumes input integers that fit its declared types. Each optional column range is inclusive. A partial run reports `PARTIAL RUN`. The optional work limit `Q24_BUDGET` can only cause a rejection. A crash, incomplete run or any open box is inconclusive.

A complete run must return success with a positive minimum and the correct final equality. The counts in [reference.py](reference.py) are for transcript checking only. The C verifier reads no reference counts.


## Optional subdivision instructions

The additional code is guarded by `Q24_GUIDED` and uses [guidance.h](guidance.h). The geometry and the ordinary search are unchanged. On the machine used for these tests, both ordinary builds compiled to binaries byte-identical to their counterparts before the optimization. See [Replay.md](Replay.md) for the reasoning and the timing comparison.
