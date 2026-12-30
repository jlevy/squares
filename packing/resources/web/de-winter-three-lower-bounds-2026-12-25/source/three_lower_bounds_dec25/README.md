# Lower bounds for 281, 315 and 316 squares

**Claim.** A square that holds n unit squares, each rotated freely, has a side larger than the bound in this table.

| n | New lower bound | Exact value | Registered lower bound | Gain | Smallest known side |
|---:|---:|---:|---:|---:|---:|
| 281 | 16.978210 | 278171/16384 | 16.97 (T-441) | 0.008210 | 17 |
| 315 | 17.936279 | 73467/4096 | 17.92741787 (T-440) | 0.008861 | 18 |
| 316 | 17.994506 | 147411/8192 | 17.975 (T-457) | 0.019507 | 18 |

**Idea.** The board gets a weight, spread over small cells and over grid lines. The spacing of the grid lines is slightly smaller than one. Every open unit square inside the board weighs at least 1, and the whole board weighs less than n. Squares with disjoint interiors therefore cannot number n on this board. A finite computation covers all positions and rotations with boxes and proves the weight of at least 1 on each box in integer arithmetic. [n316/NOTE.md](n316/NOTE.md) gives the full argument.

**What is different for 281 and 315.** The same argument is used with other parameters: side 17 with spacing 1 − 42/32768 for 281, and side 18 with spacing 1 − 116/32768 for 315. For 316 the spacing is 1 − 10/32768.

- *Odd side.* On side 17 the board has 816 fine cells per side, so the reflection in its midlines still maps cells to cells. The midline is not a grid line, so every stored line counts twice. The test for centers beyond the midline uses the exact half side.
- *Wider spacing.* With gaps up to 256/32768 a tile meets fewer than 49 fine cells in each direction. This stays below the 50 crossings allowed in the rounding estimate, which therefore still holds.

**Credit.** The method and the checker go back to Poojan Vachharajani, asa.jp ([issue 1399](https://github.com/jlevy/squares/issues/1399)) and Hakan Karakuş ([issue 1424](https://github.com/jlevy/squares/issues/1424)). The bound for 316 was produced with GPT-6.3 Astra (OpenAI). The bounds for 281 and 315 were produced with Gemini Neon (Google), starting from the package for 316. Claude Opus 5.6 (Anthropic) repeated the complete checks and wrote [second_check](second_check/). All worked under the direction of Joost de Winter. [NOTICE.md](NOTICE.md) lists the sources and licences.

## Check it

You need Python 3.10 or later and 64-bit gcc with OpenMP. No other packages are needed.

```sh
python3 -B verify_all.py guided --threads 8
python3 -B n316/verify.py guided --threads 8
```

The first command proves 281 and 315 and the second proves 316. On two threads, 316 took about five minutes. Each run checks the hashes, the weight of the board, all upright squares and every box for tilted squares. It must end with `PASS  s(n) > ...` for each count. The guides only store how the boxes were divided, and every inequality is computed again. With `full` in place of `guided`, the programs build the division themselves.

`python3 -B verifier/run_tests.py` confirms that 12 damaged inputs for 281 and 315 are refused. `n316/run_tests.py` does the same for 316.

## Second check

```sh
python3 -B second_check/run.py
```

This program computes the weight of a unit square in another way, by cutting the square along the fine cells in ordinary floating point. It compares the box bounds of the checker with these weights at 720,000 positions for each count, and it searches for the lightest square. The [log](second_check/log.txt) shows no violation. This is a test and is not part of the proof.

## Files

| Folder | Contents |
|---|---|
| [proofs](proofs/) | tables of weights and guides for 281 and 315 |
| [verifier](verifier/) | checker for 281 and 315 |
| [n316](n316/) | table, guide, checker, note and licences for 316 |
| [second_check](second_check/) | the separate program and its log |
| [evidence](evidence/) | logs of the complete runs on 25 December 2026 |
