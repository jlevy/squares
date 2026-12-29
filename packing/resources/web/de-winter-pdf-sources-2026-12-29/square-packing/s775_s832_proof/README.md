# Packing 775 and 832 unit squares

**s(775) = 28 and s(832) = 29.** In both cases each unit square may rotate freely and tiles may touch. The computer-assisted lower bounds and the ordinary unit grids imply s(n) = 28 for 775 ≤ n ≤ 784 and s(n) = 29 for 832 ≤ n ≤ 841.

Start with [the five-page proof](SquareMath-775-832.pdf). Its source is in [pdf_sources](../pdf_sources). The two proofs are independent of any previous packing result. All data needed for the checks are included in this folder. Neither case has been formalized in Lean. Independent review is welcome.

| Side | Tiles | Exact total mass | Deficit, rounded down | Initial boxes | Open |
|---:|---:|---:|---:|---:|---:|
| 28 | 775 | 479297586320905 / 618475290624 | 9.0335727441 | 3,048,192 | 0 |
| 29 | 832 | 128631264080093 / 154618822656 | 9.0749997283 | 3,499,200 | 0 |

## Reproduce the proofs

In this folder run

```sh
python replay.py --threads 8
```

Python 3.9 or later and 64-bit GCC with OpenMP are required. The Python launcher uses only the standard library. On Linux the Python command may be `python3`. On Windows use a 64-bit MinGW-w64 installation with `gcc` on PATH. The included [Windows launcher](replay.cmd) runs the same checks and pauses before closing. The recorded runs used Linux x86-64. The Windows launcher has not been tested on Windows.

Each case can also be checked separately.

```sh
python replay.py --side 28 --threads 8
python replay.py --side 29 --threads 8
```

The launcher validates the source and table hashes, checks the symmetry and exact mass using Python integers, compiles in a temporary directory, runs the C verifier and checks every output column. A complete run produces the corresponding line below.

```text
PASS. All 3,048,192 starting boxes covered. s(775) = 28.
PASS. All 3,499,200 starting boxes covered. s(832) = 29.
```

## Mathematical argument

The [side-28 table](side28.txt) and [side-29 table](side29.txt) give a nonnegative measure on the open board of side K. The area densities on square cells and the length densities on internal integer lines have denominator 2³². Their grid spacing is 1/24. Positions and angles of tiles vary continuously.

The total mass is strictly below the number n of tiles. The checker proves that every closed unit square in the open board has mass at least 1. If all n tiles fit in a smaller square, enlarge the whole packing slightly within the open board. Concentric closed unit squares inside the enlarged tiles are pairwise disjoint, requiring mass at least n. This contradicts the exact total. Removing nine tiles from the K × K unit grid supplies the matching upper bound.

The mathematical supplements describe the step implemented in [verify.c](verify.c).

- [Core proof by asa.jp](rigorous/CORE-PROOF.md) gives the underlying argument in sections 2 and 5. Its other cases and Lean discussion concern the earlier theorem.
- [CHECK24.md](extend/CHECK24.md) specifies the finite measures, scaling and rounding allowances.
- [SmallTilt.md](extend/SmallTilt.md) and [AllTilts.md](extend/AllTilts.md) prove the bounds for moving edges and line segments.
- [Arithmetic.md](extend/Arithmetic.md) gives product ranges and rounding rules. [Changes.md](Changes.md) records the source changes and the direct GCC commands.

## Ordinary replay on both code paths

Each row records a single uninterrupted call of the checker with no work limit. Both code paths use signed overflow and shift traps. Every log starts with an attribution line. The subsequent lines are the verifier output. A positive minimum in ticks means every accepted box had a strict lower bound after rounding. One tick is 1/(576 × 2⁴⁴) of mass.

| Side | Log | Bound calls | Accepted | Outside quarter | Min ticks | Threads | CPU s | Wall s |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 28 | [Native](logs/side28.log) | 156,030,296 | 79,386,245 | 305,998 | 22,089 | 4 | 694.91 | 205.97 |
| 28 | [Scalar](logs/scalar28.log) | 171,663,404 | 87,199,980 | 311,636 | 5,470 | 4 | 951.94 | 263.32 |
| 29 | [Native](logs/side29.log) | 161,979,626 | 82,461,065 | 556,696 | 10,426 | 4 | 817.40 | 264.16 |
| 29 | [Scalar](logs/scalar29.log) | 179,453,175 | 91,195,714 | 560,947 | 17,422 | 3 | 1,104.53 | 406.15 |

The native build used AVX-512 on an AMD EPYC 9V74 with GCC 14.2.0. Other CPUs can select the scalar path automatically. Add `--scalar` to force it. The two builds share the geometric argument. The scalar build uses two-sided variation estimates, so its counts can differ. The runs shared the machine with other computations. CPU seconds sum user and system time across threads for the checker alone. Wall times exclude compilation.

A crash, failed hash, incomplete column sequence, nonpositive minimum, rejection or open box proves nothing. The reference counts in [reference.py](reference.py) test reproducibility. The ordinary C verifier reads only the finite table. The guided build additionally reads a sequence of subdivisions. It checks every resulting region from the weights.

## Separate search for low-weight squares

A diagnostic C++ program uses direct vertical integration and chord intersections. It shares no placement optimizer or covering-bound code with the verifier. For each side, 50,000 local searches were followed by exact rational integration of the lowest 512 candidates on a nearby dyadic grid. The lowest observed floating masses were 1.000011018529 on side 28 and 1.000086260414 on side 29. These are sample observations. They provide no global guarantee. See [hunt.log](logs/hunt.log). To repeat this optional search, use `python tests/hunt.py` with a C++17 compiler such as g++.

The ordinary diagnostic suite also checks 231 [targeted placements](tests/near.txt) taken from unresolved boxes in the search. These are midpoints of the reported subboxes, projected onto the dyadic test domain where necessary. All 231 exact margins were positive. Each reported value is the floor of (mass − 1) × 576 × 2⁴⁴.

## Checks by a second AI model

Claude Opus 5.6 (Anthropic) repeated both full calculations on 29 December 2026 with GCC 13.3.0, on one core each and without recorded subdivisions. Every row gave the same counts as in [logs/side28.log](logs/side28.log) and [logs/side29.log](logs/side29.log), with zero open boxes. Claude also computed the total masses from the tables with separate code and ran two tests with a separately written program, which clips a square to every cell.

The first test searched for unit squares with mass below 1 and found none. The second test took a random sample of the regions that the checker had accepted and compared the bound of the checker with the masses of squares inside the region. The bound never exceeded a mass.

| Side | Searches | Lowest mass found | Accepted regions tested | Bounds above a mass |
|---:|---:|---:|---:|---:|
| 28 | 28,407 | 1 + 2.44 · 10⁻⁶ | 140,694 | 0 |
| 29 | 28,908 | 1 + 8.66 · 10⁻⁵ | 140,994 | 0 |

These tests use ordinary floating-point numbers. They support the program and are not part of the proof.

## Optional faster replay

The checker can also follow recorded subdivisions, which roughly halves the processor time. The [explanation and the measured times](Replay.md) describe this. The recorded subdivisions themselves are not in this folder. On a machine with AVX-512 the command `python tests/record.py splits --threads 8` makes them. The proof does not need them.

## Additional tests

```sh
python replay.py --mass-only
python replay.py --side 29 --column 14 --threads 2
python tests/run_tests.py
```

The first command checks the input and mass. The second covers just one starting column. The third rejects altered inputs, transcripts and malformed subdivision guides and compares the bounds with direct rational integration at 12,500 positions per side. The Python integration uses a vertical primitive, while the C checker uses a horizontal one. See [diagnostics.log](logs/diagnostics.log). Only a full covering check gives the equality. In a fresh copy of the folder, `sha256sum -c SHA256SUMS` checks the other files byte for byte.

## Search history and authorship

GPT-6.3 Astra performed the numerical search, produced the two certificates, adapted the verifier and prepared the proof under the direction of Joost de Winter.

The covering method and original starting data are due to [asa.jp’s work for k² − 9](https://github.com/asa20261224/squares-k2-minus-9/blob/fe374ed5898eb224bfd5237345328c46210ced64/PROOF.md). The reference [C checker at resolution 1/24](https://github.com/asa20261224/squares-k2-minus-10/blob/8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff/exact/verify_exact.c) comes from the k² − 10 repository. The [original license](rigorous/LICENSE-asa.txt) is retained. The starting profile descends from the side-32 and [side-31](https://github.com/JoostdeWinter/square-packing/tree/main/s952_proof) work through an earlier full-density side-30 LP search.

The new contributions here are the two finite tables, their complete checks and the optional faster replay. The geometric estimates carry over from [the proofs for 891 and 1671 tiles](https://github.com/JoostdeWinter/square-packing/tree/main/s891_s1671_proof). [Search.md](Search.md) records the feasibility tests before conversion. Reproducing the proof requires no optimization software, search history or network connection.
