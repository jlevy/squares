# Eight raised lower bounds for unit squares in a square

**22 December 2026** · Computer-assisted results for freely rotated unit squares

**Author:** Joost de Winter, independent researcher.

**Credit:** Claude Opus 5.6 (Anthropic) did the work under the direction of Joost de Winter.

Write s(n) for the least side of a square that holds n unit squares. For each n below, no smaller square than the new lower bound holds n unit squares. The earlier lower bound is the value on the Squares Project on 25 December 2026.

| n | Earlier lower bound | New lower bound | Gain | Best packing |
|---:|---:|---:|---:|---:|
| 52 | 7.58754859 | 7.59788518 | 0.0103 | 7.707107 |
| 53 | 7.6519366 | 7.67599426 | 0.0241 | 7.822876 |
| 54 | 7.71552654 | 7.73856132 | 0.0230 | 7.846667 |
| 56 | 7.84593232 | 7.8612148 | 0.0153 | 8.000000 |
| 73 | 8.88943193 | 8.89284678 | 0.0034 | 9.000000 |
| 88 | 9.71029967 | 9.72604364 | 0.0157 | 9.882451 |
| 89 | 9.75631387 | 9.7775365 | 0.0212 | 9.949747 |
| 90 | 9.80944804 | 9.82545282 | 0.0160 | 9.994039 |

The value of s(n) remains open for all eight counts.

## Method

Weights are placed on straight segments inside the board. Every unit square in the board, at any position and angle, contains weight at least T. The total weight is less than nT. Hence n disjoint unit squares do not fit. [PROOF.md](PROOF.md) gives the argument and explains the exact check.

The earlier bounds for most of these counts spread the weight over thin strips. Here it lies exactly on lines, with a finer set of heights.

## Checking the results

You need Python 3.10 or later and a C++17 compiler with 128-bit integers, such as g++. No other packages are needed.

```sh
python3 -B verify.py
```

This checks the file digests, recomputes the weights with exact integers and covers all positions and angles. A complete run took 47 seconds on two cores and 83 seconds of processor time, which is less than 2 CPU minutes. The program uses all cores. The run must end with `COMPLETE`.

| Command | What it does |
|---|---|
| `python3 -B verify.py --n 53` | Checks one count |
| `python3 -B verify.py --audit` | Checks files and weights only. The geometry is skipped. |
| `python3 -B verify.py --cross` | Optional. Also runs the second, simpler program. This takes about 10 minutes more on two cores. |
| `python3 -B tests/damage.py` | Confirms that four damaged certificates are refused |

## Files

- `bounds.csv` lists the results.
- `witnesses/` holds one text file with the weights for each count. PROOF.md describes the format.
- `src/check.cpp` is the main program. It is written for speed.
- `src/cross.cpp` is the second program. It is slower and simpler. It is optional. Both programs passed completely for all eight counts. They share the estimates in PROOF.md, Section 3.
- `tests/probe.cpp` compares the bounds of the main program with the true weight in random squares.
- `credits/` holds the licence texts of the earlier packages on which the second program builds.

## Sources

- The method, the estimates and the second program come from the package of 18 December 2026, [lower_bounds_dec18](../lower_bounds_dec18/) in this repository ([issue 1325](https://github.com/jlevy/squares/issues/1325)). GPT-6.3 Astra (OpenAI) did that work.
- The main program was written for this package.
- The use of weighted sets for these bounds builds on Hiroaki Hosono, Hakan Karakuş and the contributors named on the Squares Project.

The search used floating-point arithmetic. It has no role in the proof.
