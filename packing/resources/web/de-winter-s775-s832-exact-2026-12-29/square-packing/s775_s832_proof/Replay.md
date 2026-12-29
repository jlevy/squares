# Reusing subdivision directions

GPT-6.3 Astra developed and tested this replay under the direction of Joost de Winter. The core covering argument and the original checker are due to asa.jp.

## How it is selected

This folder holds the full proof, both tables and the ordinary verifier. The recorded subdivisions are optional and are not included. They can be made with the last command on this page and belong in a folder named `splits` next to this file.

The launcher selects the guided version only when the folder `splits` exists and the check covers a whole side. Then `--plain` forces the original subdivision search, `--fast` requires recorded subdivisions and `--scalar` disables AVX-512. Partial column checks always run without a guide. The guided version also needs Python’s standard lzma module and about 170 MB of temporary disk space. It unpacks only one side at a time.

## Why this can save work

The ordinary search evaluates a lower bound before deciding whether to split. For every internal node of its final tree, it already decided to split. The faster build uses that split direction immediately. The guide contains no numerical bounds, witnesses of acceptance or stored decisions that any region may be omitted.

The weights are identical. In the two native runs the complete terminal counts, the counts outside the quarter, and the smallest accepted lower bounds agree at both sides. The subdivision order is allowed to be different in the scalar build. It may have to subdivide a terminal box further.

## Partition argument

The [ordinary code](verify.c) constructs each starting box from its own loop counters. The [guided reader](guidance.h) reads one nonempty line of preorder symbols per starting box, with one column loaded at a time.

- For x, y or u, check the width and subdivision limits. Halve the indicated interval by the ordinary integer midpoint routine. Push both closed children. The lower child is pushed first, so the upper child is processed first.
- For 0, run the ordinary verifier on the entire current box, including its outside-quarter check. If the bound fails it may subdivide further. A 0 never asserts an inequality.
- Unknown symbols, impossible splits, a prematurely ended tree, spare symbols, missing lines, extra data and unsuccessful terminal checks all cause rejection.

The invariant is that the active stack together with regions already checked or proven outside covers the starting box. It holds initially. A split preserves coverage because the children's union equals the parent. Popping a terminal region preserves coverage only after its ordinary check succeeds. On completion the stack is empty and the line has been consumed in full. Applying this to every starting box gives exactly the ordinary covering conclusion, for any accepted directions file.

The stack bound of 160 can only reject. Along a path at most 48 strict midpoint splits in either spatial coordinate and 44 in u can occur. The sum is 140. This follows from the integer starting widths at most 2⁴⁸, 2⁴⁸ and 2⁴⁴. The 32 MiB column limit likewise causes a rejection on overflow.

## Complete verification runs

| K | Method and transcript | Bounds | Accepted | Outside | Min ticks | Threads | CPU s | Wall s |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 28 | [Native](logs/plain28.log) | 156,030,296 | 79,386,245 | 305,998 | 22,089 | 8 | 713.58 | 95.12 |
| 28 | [Native with guide](logs/guided28.log) | 79,386,245 | 79,386,245 | 305,998 | 22,089 | 8 | 380.34 | 48.56 |
| 28 | [Scalar](logs/scalar28.log) | 171,663,404 | 87,199,980 | 311,636 | 5,470 | 4 | 951.94 | 263.32 |
| 28 | [Scalar with guide](logs/scalarfast28.log) | 95,878,961 | 87,629,899 | 311,406 | 78,063 | 8 | 621.59 | 88.61 |
| 29 | [Native](logs/plain29.log) | 161,979,626 | 82,461,065 | 556,696 | 10,426 | 8 | 723.74 | 102.60 |
| 29 | [Native with guide](logs/guided29.log) | 82,461,065 | 82,461,065 | 556,696 | 10,426 | 8 | 406.89 | 59.31 |
| 29 | [Scalar](logs/scalar29.log) | 179,453,175 | 91,195,714 | 560,947 | 17,422 | 3 | 1104.53 | 406.15 |
| 29 | [Scalar with guide](logs/scalarfast29.log) | 100,916,278 | 91,686,500 | 561,039 | 17,422 | 8 | 577.49 | 80.07 |

All rows have zero open starting boxes. The two native comparisons use the same eight-thread setting, machine, compiler, flags and input weights. The CPU speed factors for sides 28 and 29 were 1.88× and 1.78×, respectively. Counts include trial bound calls. Each checker time excludes compilation and decompression. CPU time sums user and system time over all threads. The scalar rows are additional correctness checks with different thread counts. Other work was running on the machine, so timings vary.

The native checks in the README are the initial verification runs. The eight-thread native rows here are new full runs. For each side, the two ordinary native runs have exactly the same counts in every column and the same minimum.

## Optional data format

Each .q24 file starts with the ASCII line `# GPT-6.3 Astra` and a line feed, followed by an XZ stream. The files are grouped by their first zero-based starting column. The launcher checks the SHA-256 and uncompressed length of each part against [reference.py](reference.py). The decoded blocks concatenate in column order after one attribution line. The lines were recorded from the native subdivision search. The checker does not trust that origin.

## Recreating the optional data

An AVX-512 machine can regenerate the release choices with the following command. The output folder must be new. Neither guide regeneration nor an AVX-512 CPU is required to verify the theorems.

```sh
python tests/record.py splits-regenerated --threads 8
```

The recorder instruments a temporary copy of the plain verifier. It writes one symbol for each split, acceptance or outside-quarter decision, preserves the root order across worker threads, and checks its transcript. It then compresses the data and compares the SHA-256 values with the release. A scalar build will usually follow a different tree. Differences in the compression library can also change the bytes of a stream.

For this release, both recording runs matched every ordinary native column count and minimum. The included generator compiled to the same executable as the recording program. Re-encoding the two streams reproduced every compressed file byte for byte. Decoding the distributed files restored the original streams, 159,384,502 and 166,035,538 bytes including the attribution lines.

## Attempts to falsify the checks

The [test program](tests/run_tests.py) moves the weight in a 36 × 36 cell corner and the corresponding line segments to diagonal entries away from that corner. For every unit of stored off-centre line weight removed, 48 units are added to diagonal cell entries. This factor accounts for both the doubled multiplicity and the length-to-area ratio of 24. The test preserves symmetry, entry bounds and the exact total. Direct integration confirms a square with zero mass. Both the ordinary and guided searches reject its root, including when a guide supplies a split.

The tests also exercise eleven malformed tables per side, five malformed subdivision files, altered transcripts, 25,000 rational placement checks and 231 difficult cases from the original search. The separate [floating-point search](tests/hunt.cpp) is followed by exact evaluations with [vertical.py](tests/vertical.py). The search and tests supplement the full proof. The mathematical deductions rely on the integer covering bounds.

## Cross-check using the original 1/24 program

The upstream k² − 10 [source](https://github.com/asa20261224/squares-k2-minus-10/blob/8c7ba6929034e6f7e2b7a4ccb26fbc0fff3c0fff/exact/verify_exact.c) has SHA-256 `ca81b3d92b8c005aa6482293e483d1e3d9625cd43789f118fc7c8b29d7505236`. The unmodified source was compiled with the same overflow and shift traps. It accepted [column 13 on side 28](logs/upstream28.log) and [column 14 on side 29](logs/upstream29.log) with no open boxes.

These checks cover only the last column of each board. They do not establish either equality. The complete checks above use the adapted checker. Their two arithmetic paths share code and mathematical estimates. There is no independent full-domain verification by a different algorithm in this package.
