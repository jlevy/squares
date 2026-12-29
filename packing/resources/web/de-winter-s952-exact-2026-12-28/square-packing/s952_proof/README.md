# Exact value s(952) = 31

**Candidate computer-assisted proof · 28 December 2026**

A square of side 31 holds 952 unit squares on a grid. This submission addresses the lower bound for freely rotated unit squares, allowing contact. The new case is the one with nine tiles removed from the 31 × 31 grid. Combined with [asa.jp’s result for k ≥ 32](https://github.com/asa20261224/squares-k2-minus-9), it gives s(k² − 9) = k for every integer k ≥ 31.

Start with [the four-page proof](SquareMath-952-Exact.pdf). The side-31 argument combines mathematical estimates with an exhaustive integer computation. It awaits independent review.

## Reproduce the full calculation

In this folder, run

```sh
python replay.py --threads 8
```

Use Python 3.9 or later and 64-bit GCC with OpenMP, signed 128-bit integers and arithmetic right shifts. On Linux, use `python3` if needed. On Windows, install a 64-bit MinGW-w64 GCC with OpenMP, put `gcc` on PATH and run `replay.cmd` or the command above. The recorded runs used Linux. The Windows launcher is provided but has not been tested on Windows.

The script checks the hashes of the released table and C source, calculates the exact mass using Python integers, compiles the verifier in a temporary directory, runs it and checks the output. It needs no network, solver, Python packages or previous results. Adjust the thread count to suit the machine. A successful full run exits with status zero and ends with

```text
PASS. All 3,981,312 starting boxes covered. s(952) = 31.
```

A crash, failed assertion, overflow trap, partial run or unresolved box is inconclusive.

## Run the C checker directly

Only [verify31.c](verify31.c) and [table.txt](table.txt) are needed for the computation. On Linux, keep the overflow and shift traps enabled.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error verify31.c -o verify31
OMP_NUM_THREADS=8 ./verify31 table.txt
```

The last line of a successful complete C run is

```text
PROVED: s(31^2-9) = s(952) = 31
```

## Audit the proof

The argument uses the following documents together.

1. [SquareMath-952-Exact.pdf](SquareMath-952-Exact.pdf) gives the packing argument, measure, continuous domain, error bounds and computation. [LaTeX source](SquareMath-952-Exact.tex) is included.
2. [The upstream proof](rigorous/CORE-PROOF.md) is asa.jp’s original document. Sections 2 and 5 give the covering argument and the base inequalities. References there to other certificates, Lean and tools concern the upstream theorem.
3. [CHECK24.md](extend/CHECK24.md) explains the finer mesh, small-angle correction, final angle interval and integer error allowances for side 31.
4. [Crossing.md](extend/Crossing.md) proves the integrated bounds for changes in density along a moving edge. The verifier uses the pointwise estimate in the first tilt interval and the combined estimates in the others.

The table contains 138,384 area coefficients and 5,580 line coefficients, all nonnegative integers with denominator 2²⁴. Its total mass is 2299914148327 / 2415919104. The difference from 952 is exactly 40838681 / 2415919104. The mesh specifies the weights. The geometric test covers continuous positions and orientations.

## Expected results

| Quantity | Full calculation |
|---|---:|
| Starting columns | 16 |
| Starting boxes | 3,981,312 |
| Bound evaluations, including trial splits | 493,135,696 |
| Terminal boxes with positive lower bound | 154,583,528 |
| Terminal boxes excluded by symmetry | 650,626 |
| Unresolved boxes | 0 |
| Minimum accepted bound after rounding allowances | 87,006 ticks |

Each tick is 1 / (576 × 2⁴⁴) in mass. The [full transcript](logs/full.log) records a 499-second run. A second full replay with the same C source and certificate took 495.19 seconds elapsed and 1,923.18 CPU seconds, including user and system time. Both runs requested nine OpenMP threads on Linux x86-64 with GCC 14.2.0. These timings exclude the search for weights. Both runs used the same implementation.

## Checks by a second AI model

Claude Opus 5.6 (Anthropic) repeated the full calculation on 28 December 2026 with GCC 13.3.0 on one core. It took 1,347 seconds and gave the same counts in every row. Claude also compared `verify31.c` line by line with asa.jp's program, read the new estimate in [Crossing.md](extend/Crossing.md), and made two tests with a separately written program that computes the mass of a square by clipping it to every cell.

- 180,961 searches for the lightest unit square, with 50.6 million positions, found no square with mass below 1. The lowest mass was 1 + 7.9 · 10⁻⁶.
- In 20,000 random boxes the bound of `verify31.c` was never above a mass found in the box (1.43 million positions).

These two tests use ordinary floating-point numbers. They support the program and are not part of the proof.

## Optional diagnostics

```sh
python replay.py --mass-only
python replay.py --column 15 --threads 2
python tests/run_tests.py
```

The first command checks the input and mass. The second runs one column. The third checks rejection of malformed inputs and incomplete transcripts, and compares available local C bounds with exact integration at 12,500 rational test positions. The Python calculation integrates a vertical primitive, whereas the C checker uses a horizontal one. See [diagnostic output](logs/diagnostics.log). Only the complete geometric check establishes coverage.

[SHA256SUMS](SHA256SUMS) lists every other file in the release. On Linux, run `sha256sum -c SHA256SUMS` in this folder.

## Provenance and AI use

GPT-6.3 Astra performed the side-31 search, adapted the checker and prepared the proof under the direction of Joost de Winter.

- [asa.jp, Squares, k² − 9](https://github.com/asa20261224/squares-k2-minus-9) supplied the covering approach, side-32 table and base C checker. The [MIT notice](rigorous/LICENSE-asa.txt) is retained. The source document reports a numerical bound of 8.974 at k = 31 on a 1/12 mesh in section 6.3 and discusses finer cells in section 8.
- The search began with the side-32 table cropped to side 31. The weights were reoptimized, transferred to the 1/24 mesh and refined using additional constraints from difficult placements. The resulting integer table is the only certificate used by the verifier.
- The numerical search adapted parts of [find_weights.cpp](https://github.com/JoostdeWinter/square-packing/blob/main/s58_proof/search/find_weights.cpp) from Joost de Winter’s 58-square work with Claude Opus 5.6 (Anthropic). That search software is separate from the proof and is unnecessary for verification.
- The new case uses a finite board. It requires no assumption that the weights repeat in a strip. The Lean development for the upstream theorem covers k ≥ 32. The side-31 case here relies on the written inequalities and the C program.

The work being submitted concerns k = 31. No claim of priority is made for the general method.
