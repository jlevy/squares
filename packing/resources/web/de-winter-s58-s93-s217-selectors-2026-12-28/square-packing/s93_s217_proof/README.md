# 93 unit squares need side 10, 217 unit squares need side 15

**Claim.** s(93) = 10 and s(217) = 15. Here s(n) is the side of the smallest square that holds n unit squares, which may be turned freely and may touch.

The 10 × 10 grid with seven squares left out and the 15 × 15 grid with eight squares left out give the upper bounds. The lower bounds use the argument and the program of [s58_proof](../s58_proof/), with one table for each case. Start with [PROOF.md](../s58_proof/PROOF.md) in that folder. Read 10 and 93, or 15 and 217, where it says 8 and 58.

| n | k | Earlier lower bound | Rows in the table | Total weight M | Least claim θ | n θ |
| ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 93 | 10 | 9.975 ([issue 1333](https://github.com/jlevy/squares/issues/1333)) | 5,227 | 92.896720 | 0.998902 | 92.897886 |
| 217 | 15 | 14.96 ([issue 1330](https://github.com/jlevy/squares/issues/1330)) | 7,462 | 216.507803 | 0.997851638 | 216.533805 |

M is rounded up and n θ is rounded down. Every tilted unit square in the board claims at least θ. So n squares would claim n θ, which is more than M.

## What is known now

* **s(k² − 7) = k for every k ≥ 10.** 93 was the missing case. The others are k = 11 to 14 ([issue 1333](https://github.com/jlevy/squares/issues/1333), Hakan Karakuş), 15 to 18 ([issue 1325](https://github.com/jlevy/squares/issues/1325), Joost de Winter), 19 to 33 ([issue 1330](https://github.com/jlevy/squares/issues/1330), Joost de Winter) and every k ≥ 22 ([issue 1331](https://github.com/jlevy/squares/issues/1331), Poojan Vachharajani). 42, 57 and 74 remain open.
* **s(k² − 8) = k for every k ≥ 15.** 217 was the missing case. The others are k = 16 ([issue 1444](https://github.com/jlevy/squares/issues/1444), Poojan Vachharajani, in Lean), 17 and 18 ([issue 1447](https://github.com/jlevy/squares/issues/1447), Hakan Karakuş), 19 to 21 ([issue 1424](https://github.com/jlevy/squares/issues/1424), Hakan Karakuş), 22 ([issue 1416](https://github.com/jlevy/squares/issues/1416), Joost de Winter), 23 ([issue 1405](https://github.com/jlevy/squares/issues/1405), Tessera) and every k ≥ 24 ([issue 1399](https://github.com/jlevy/squares/issues/1399), asa.jp, in Lean).

## Check it

```sh
g++ -O3 -march=native -std=c++17 ../s58_proof/verify.cpp -o verify -lpthread
./verify data93.txt tree93.bin 8
./verify data217.txt tree217.bin 8
```

The last number is the number of threads. A check takes 3 to 5 minutes on one processor core, or less than half a minute on a laptop with 14 threads.

| n | Boxes | Failed | Machine | Time |
| ---: | ---: | ---: | --- | --- |
| 93 | 6,825,024 | 0 | Windows laptop, 14 threads | 25 s |
| 93 | 6,825,024 | 0 | Linux cloud machine, 1 thread | 293 s |
| 217 | 7,524,164 | 0 | Windows laptop, 14 threads | 18 s |
| 217 | 7,524,164 | 0 | Linux cloud machine, 1 thread | 202 s |

An earlier version of the program, which used 128-bit numbers everywhere, gave the same result for both cases. That was before the weights were rounded up to multiples of 2⁻²⁶.

**Other tests.** [packings.py](../s58_proof/tests/packings.py) puts the best known packings of slightly fewer squares on the board and computes the claims with separate code. For 93 these are the packings of 84 to 90 squares, and for 217 those of 205, 210 and 211 squares. Every square claims more than the threshold, no two claims overlap, and the sums stay below the total weight.

**Not done.** There is no Lean proof, and no person has reviewed the argument yet.

**Credit.** Joost de Winter. Claude Opus 5.6 (Anthropic) did the work. The sources of the ideas are listed at the end of [PROOF.md](../s58_proof/PROOF.md).
