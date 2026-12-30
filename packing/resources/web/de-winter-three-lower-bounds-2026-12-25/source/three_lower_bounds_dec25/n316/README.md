# Packing 316 unit squares

**Computer-assisted lower bound for review, 24 December 2026**

$$
17.9945068359375=147411/8192 < s(316) \le 18.
$$

The result applies to all rotations and packings with disjoint interiors. The earlier certificate in this investigation yielded 17.993408203125. This improves that lower endpoint by 0.0010986328125 and removes 16.67% of the remaining gap to 18. Equality at 18 remains open. See NOTE.md for the argument and NOTICE.md for attribution. This computer-assisted result is offered for independent review.

## Run the proof

Extract the entire archive before running it. This archive includes guide.xz for faster offline verification. You can also regenerate the subdivision from the weights alone.

- On Windows 10 or 11, install Python 3.10 or later and 64-bit GCC with OpenMP and signed 128-bit integers. A recent MinGW-w64 GCC toolchain such as MSYS2 UCRT64 is suitable. Put the toolchain's bin directory on PATH so gcc and its runtime DLLs are available. Double-click **Verify.cmd** or run the first command below from the extracted folder.
- On Linux use Python 3.10 or later and GCC with OpenMP and signed 128-bit integers. The second command below runs the default check.
- Python uses the standard library only. There are no prebuilt binaries. Python compiles the C source in a temporary directory with fatal integer overflow and shift traps. Use the supplied driver. A build with traps disabled is outside the stated verification protocol.

~~~sh
py -3 -Bu verify.py
python3 -Bu verify.py
~~~

The default selects guided replay when guide.xz is present and full subdivision otherwise. The program checks the table hash, recomputes the whole-board mass, checks all upright tiles, and covers the continuum of positive tilts. Success requires exit code zero and a final line beginning with **PASS  s(316) > 17.9945068359375**. The C program alone covers only the tilted part. A progress count, the table mass or a diagnostic run never substitutes for the full check.

The recorded guided replay on 5 Linux threads took 256.0 seconds including compilation, approximately 0.326 CPU-hours. Times depend on the machine and other jobs. The Windows launcher is provided but was not tested on Windows. The separate search that produced the weights and guide is excluded from that measurement.

## Commands

Use the extracted directory as the working directory. The supplied checker uses only Python's standard library and GCC. On Windows substitute py -3 for python3.

| Command | Scope |
|---|---|
| python3 -Bu verify.py guided | Check every tree and every enclosure. The ordinary default with the guide present. |
| python3 -Bu verify.py full | Independently construct a fresh subdivision. No guide required. |
| python3 -Bu verify.py alternate | Optional alternative partition with a larger rounding allowance. |
| python3 -Bu verify.py audit | Run exact rational spot checks. This is diagnostic only. |
| python3 -Bu verify.py quick | Check only the mass, table and upright positions. |
| python3 -Bu run_tests.py | Check that deliberate mutations are rejected. |

Use --threads 1 for a single-threaded build, --portable to avoid compiling for the local CPU, and --cc to name a specific compiler. The guide stores tree operations only. Its integrity check is over the uncompressed data. The full mode need not reproduce this guide byte for byte. It checks the same theorem with its own subdivision.

## Contents

The certificate is cover_316.txt. The board spacing and hashes are in parameters.py. The main entry point verify.py calls audit.py for exact mass and upright checks. The C sources in src implement enclosures, tree search, guided replay and diagnostic queries. The logs folder contains the search, guided replay, spot checks and rejection results. The generator that found the initial tree used suggestions from an earlier board. All boxes and inequalities are then recomputed by the included guided reader. No earlier board, optimizer or network access is required.
