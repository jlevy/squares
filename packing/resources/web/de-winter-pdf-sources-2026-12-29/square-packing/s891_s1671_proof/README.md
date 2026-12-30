# Packing 891 and 1671 unit squares in a square

The two finite covering measures in this directory prove **s(891) = 30** and **s(1671) = 41** by a computer-assisted argument. Rotations and contact are allowed. Monotonicity then gives s(n) = 30 for 891 through 900 and s(n) = 41 for 1671 through 1681.

Start with [Proof.pdf](Proof.pdf). The two cases can be verified separately. Each uses its own table and the same checker. They require no prior record, solver, online lookup or external packing data. The proofs await independent review. There is no Lean formalization of these two cases.

| Side | Tiles | Exact mass | Deficit, rounded down | Initial boxes | Unresolved |
|---:|---:|---:|---:|---:|---:|
| 30 | 891 | 61227824286507 / 68719476736 | 9.0178913654 | 3,499,200 | 0 |
| 41 | 1671 | 344487905059219 / 206158430208 | 10.0137361268 | 6,858,432 | 0 |

## Reproduce the proofs

In this folder run

```sh
python replay.py --threads 8
```

On Linux the Python command may be `python3`. Windows users can run `replay.cmd` in this folder. Use Python 3.9 or later and 64-bit GCC with OpenMP, signed 128-bit integers, 8-bit bytes, 32-bit unsigned integers and arithmetic right shifts on signed integers. On Windows use 64-bit MinGW-w64 and put `gcc` on PATH. The runs recorded here used Linux x86-64. The Windows launcher has not been tested on Windows. The Python code uses the standard library only.

To check one result at a time use

```sh
python replay.py --side 30 --threads 8
python replay.py --side 41 --threads 8
```

The launcher checks the hashes of the table and C source, computes the exact total using Python integers, compiles the checker in a temporary directory, runs every starting column and checks the transcript. A successful full run reports one PASS line per selected side.

```text
PASS. All 3,499,200 starting boxes covered. s(891) = 30.
PASS. All 6,858,432 starting boxes covered. s(1671) = 41.
```

A missing line, rejected input, overflow trap, open box or incomplete run is inconclusive. The geometric test ranges over all positions and angles. The mesh specifies the measure alone.

## Verification details

The AVX-512 build uses an extra bound based on the sign of a density jump. The scalar build uses a two-sided estimate. Each branch has its own full transcript and counts. Use `--scalar` to force the scalar branch even on a processor with AVX-512. Both builds use integer arithmetic throughout. [Changes.md](Changes.md) includes direct GCC commands and describes the implementation. Keep the overflow and shift traps enabled. Use the released tables with the C parser. Its integer conversions assume representable input tokens.

| Replay on Linux with GCC 14.2.0 | Side 30 | Side 41 |
|---|---:|---:|
| AVX-512 bound evaluations | 142,601,987 | 440,820,572 |
| AVX-512 CPU seconds | 512.33 | 1,656.73 |
| AVX-512 elapsed seconds | 489.94 | 1,901.69 |
| Scalar CPU seconds | 785.02 | 2,309.17 |
| Scalar elapsed seconds | 840.64 | 2,935.72 |

CPU seconds are the sum of user and system time for the checker, excluding compilation and the search for weights. Three threads were requested. Concurrent computations shared the machine, so elapsed times vary. The two paths ran on the same host. Full transcripts are in [logs](logs).

The proof uses the following documents together.

- [Proof.pdf](Proof.pdf) gives the packing argument, the measure, the continuous search domain, the verification strategy and the results. Its source is in [pdf_sources](../pdf_sources).
- Sections 2 and 5 of [asa.jp's proof](rigorous/CORE-PROOF.md) give the original covering argument and local inequalities. Its historical statements and formal verification apply to the upstream result.
- [CHECK24.md](extend/CHECK24.md) explains the scaling, the small-angle switch, the final angle interval and the rounding allowances.
- [SmallTilt.md](extend/SmallTilt.md) and [AllTilts.md](extend/AllTilts.md) prove the estimates for changes along moving edges and line segments. [Arithmetic.md](extend/Arithmetic.md) gives the implementation bounds.

## Additional checks with asa.jp's program

[The unmodified upstream checker](https://github.com/asa20261224/squares-k2-minus-10/blob/8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff/exact/verify_exact.c) evaluated the same tables using its original subdivision bounds. The two programs share the underlying covering argument and some of their code. See the [archived source](upstream/verify_exact.c) and its [MIT license](upstream/LICENSE-asa.txt).

The first two runs stopped after columns 11 and 12, respectively, when the compute environment restarted. The remaining columns were run separately. Each set of logs covers every starting column exactly once with zero open boxes. Each single-column run correctly labels its own run as partial. These are supplementary checks. The two full replays per case in the preceding section each ran to completion in a single invocation.

| Side | Combined bound evaluations | First run | Second run | Individual runs |
|---:|---:|---|---|---|
| 30 | 2,990,378,862 | [Columns 0 to 11](logs/upstream30a.log) | [Column 12](logs/upstream30b.log) | [Columns 13 to 14](logs/upstream30c.log) |
| 41 | 9,123,315,302 | [Columns 0 to 11](logs/upstream41a.log) | [Column 12](logs/upstream41b.log) | [Columns 13 to 20](logs/upstream41c.log) |

To repeat the slower check in one run per side, use the commands below in this folder.

```sh
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error upstream/verify_exact.c -o original
OMP_NUM_THREADS=8 ./original side30.txt
OMP_NUM_THREADS=8 ./original side41.txt
```

## Checks by a second AI model

Claude Opus 5.6 (Anthropic) repeated both full calculations on 29 December 2026 with GCC 13.3.0, on one core each. Every row gave the same counts as in [logs/side30.log](logs/side30.log) and [logs/side41.log](logs/side41.log), with zero open boxes. Claude also computed the total masses from the tables with separate code and searched for unit squares with mass below 1 with a separately written program, which clips a square to every cell.

| Side | Searches | Positions | Lowest mass found |
|---:|---:|---:|---:|
| 30 | 29,590 | 8.5 million | 1 + 1.24 · 10⁻⁵ |
| 41 | 38,826 | 11.2 million | 1 + 1.91 · 10⁻⁶ |

These searches use ordinary floating-point numbers. They support the program and are not part of the proof.

## Optional diagnostics

```sh
python replay.py --mass-only
python replay.py --side 41 --column 20 --threads 2
python tests/run_tests.py
```

The first command checks the input and mass. The second runs one column. The third checks altered inputs, transcript rejection and exact integration at 12,500 rational test positions per table. Its Python integration uses a vertical primitive, while the verifier integrates a horizontal primitive. Diagnostics do not replace the exhaustive checks. See [diagnostics.log](logs/diagnostics.log).

[SHA256SUMS](SHA256SUMS) covers every other file in the release. On Linux, run `sha256sum -c SHA256SUMS`.

## Provenance and AI assistance

GPT-6.3 Astra performed the numerical search, adapted the verification program and prepared these files under the direction of Joost de Winter.

- The method and base checker come from [asa.jp's work for k² − 9](https://github.com/asa20261224/squares-k2-minus-9). The [MIT license](rigorous/LICENSE-asa.txt) is retained.
- For side 30, the starting point was the earlier [side-31 work](https://github.com/JoostdeWinter/square-packing/tree/main/s952_proof) for [issue 1490](https://github.com/jlevy/squares/issues/1490), which used asa.jp's side-32 data. The even side requires separate treatment of the central line. The line at x = 15 is counted once in each direction.
- For side 41, the starting profile came from [asa.jp's k² − 10 data](https://github.com/asa20261224/squares-k2-minus-10/tree/8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff). Its header `COVER 20 24 1048576` specifies mesh 1/24. That repository concerns k ≥ 42. The side-41 proof uses only the supplied finite table and is independent of the status of the public checks at larger sides.
- The numerical search adapted parts of [the search for 58 tiles](https://github.com/JoostdeWinter/square-packing/blob/main/s58_proof/search/find_weights.cpp) by Joost de Winter with Claude Opus 5.6. For each new side, numerical optimization identified useful densities. After a search over difficult placements, the weights were adjusted and converted to integers. The complete verification uses only those integers.
- The tables and the changes to the estimates described in [Changes.md](Changes.md) are the contributions for review here. The underlying covering method is due to asa.jp. The tables establish feasible deficits. No assertion about the exact optimum of the associated linear program is required.
