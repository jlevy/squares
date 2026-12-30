# Fifty-eight unit squares

**Claim.** The least side of a square that holds 58 unit squares is 8. The squares may rotate freely and touch along their boundaries. An 8 × 8 grid with six squares left out gives the upper bound. The lower bound uses one table of weights and an exact check of every position and every angle.

58 was the last open case of s(k² − 6) = k. This equality now holds for every k ≥ 6.

| k | n | Source |
| ---: | ---: | --- |
| 6 | 30 | [issue 1368](https://github.com/jlevy/squares/issues/1368), Joost de Winter |
| 7 | 43 | [issue 1444](https://github.com/jlevy/squares/issues/1444), Poojan Vachharajani (Lean) |
| 8 | 58 | this folder |
| 9 | 75 | [issue 1309](https://github.com/jlevy/squares/issues/1309), Hakan Karakuş |
| 10 to 31 | 94, 115, … | [issue 1290](https://github.com/jlevy/squares/issues/1290), Joost de Winter, with 190 from [issue 1261](https://github.com/jlevy/squares/issues/1261), Poojan Vachharajani (Lean) |
| 11 and more | 115, 138, … | [issue 1306](https://github.com/jlevy/squares/issues/1306), Poojan Vachharajani (Lean), and [issue 1309](https://github.com/jlevy/squares/issues/1309), Hakan Karakuş |

The earlier lower bounds for 58 were 7.98035 ([issue 1330](https://github.com/jlevy/squares/issues/1330)) and 7.9804 (Hakan Karakuş, [square-packing](https://github.com/Hakkush-07/square-packing), 26 December 2026). Karakuş lists "Can 58 unit squares fit below side eight?" as an open question. The answer is no.

**Idea.** The table puts weight on *directional selectors*. A selector is a rule that names one number for every direction. A unit square claims it if, in every direction, this number lies in the shadow of the square. Two squares that do not touch can never claim the same selector, because some line separates them. The whole table weighs 57.876430. Every tilted unit square inside the 8 × 8 board claims at least 0.998015. So 58 squares would claim at least 57.884870, which is more than there is. [PROOF.md](PROOF.md) gives the full argument in seven steps, with two pictures. The first three steps contain the whole idea.

**What is new.** Earlier tables used one or two forms of selectors for a whole line. Here every piece of every line has its own form, given by 14 numbers. A linear program chooses the forms and the weights together. The second new part is the check. For a box of positions and angles, the program builds a lower bound for the claimed weight. This bound is smallest at one of the 8 corners, which makes the check short.

## Check it

The check takes 18 seconds on one processor core, or 2 seconds on a laptop with 14 threads. Use a 64-bit computer with g++ or clang. Nothing has to be downloaded.

```sh
g++ -O3 -march=native -std=c++17 verify.cpp -o verify -lpthread
./verify data58.txt tree58.bin 8
```

The last number is the number of threads. The last line is `PROVED: 58 unit squares do not fit in a square of side below 8`.

[verify.cpp](verify.cpp) is 360 lines long. All its bounds and comparisons use whole numbers. It reads the table [data58.txt](data58.txt) (843 rows) and the list of boxes [tree58.bin](tree58.bin) (1 MB). PROOF.md says which lines of the program belong to which step.

## Complete runs of 28 December 2026

| Program | Machine | Threads | Boxes | Failed | Time |
| --- | --- | ---: | ---: | ---: | ---: |
| verify.cpp, g++ 13 | Linux cloud machine | 1 | 1,959,237 | 0 | 18 s |
| verify.cpp, clang 18 | Linux cloud machine | 1 | 1,959,237 | 0 | 19 s |
| verify.cpp, clang 22 | Windows laptop | 14 | 1,959,237 | 0 | 2 s |
| verify.cpp, stops at any overflow | Linux cloud machine | 1 | 1,959,237 | 0 | 222 s |
| earlier version with 128-bit numbers | Windows laptop | 14 | 1,959,237 | 0 | 31 s |
| search/find_tree.cpp, floating point | Windows laptop | 14 | 3,910,021 | 0 | 2 s |

## Other tests

These programs use separate code for what a square claims, straight from the definition.

* [tests/packings.py](tests/packings.py) puts the best known packings of 50 to 55 squares on the board. Every square claims more than the threshold, no two claims overlap, and the sums stay below 57.876.
* [tests/pairs.py](tests/pairs.py) takes 60,000 random pairs of touching squares and random selectors. The two claims never overlap.
* [tests/random_tiles.py](tests/random_tiles.py) places tiles at random and moves each one 40 small steps towards a lower claim. The least claim found with 1,000 tiles is 0.998293.
* [tests/boxes.cpp](tests/boxes.cpp) tests the parts of verify.cpp. Tests with 20,000 further directions do not change any claim. 200,000 random positions all lie in one of the boxes. In 6,000 random boxes the bound is never above the claims at 120,000 positions. The check fails for each of 40 tables with one row left out, and for a threshold that is 0.0005 larger.

## Files

| File | Content |
| --- | --- |
| [PROOF.md](PROOF.md), [PROOF.pdf](PROOF.pdf) | the proof, twice the same text |
| [verify.cpp](verify.cpp) | the exact check |
| [data58.txt](data58.txt) | the table: positions, pieces, 14 numbers and a weight per row |
| [tree58.bin](tree58.bin) | how the boxes are divided |
| [figures](figures/) | the two pictures of PROOF.md |
| [tests](tests/) | the four tests above |
| [search](search/) | the programs that found the table and the boxes, not needed for the check |
| [SHA256SUMS](SHA256SUMS) | checksums of all other files |

**Not done.** There is no Lean proof, and no person has reviewed the argument yet.

**Credit.** Joost de Winter. Claude Opus 5.6 (Anthropic) did the work: the free selectors, the search, the check and the text. Directional selectors were used before in [lower_bounds_dec16](../lower_bounds_dec16/) ([issue 1290](https://github.com/jlevy/squares/issues/1290)) and [lower_bounds_dec18](../lower_bounds_dec18/). Hakan Karakuş put them on whole lines ([issue 1333](https://github.com/jlevy/squares/issues/1333)), and Poojan Vachharajani gave a line two forms and used them for 248 squares ([issue 1444](https://github.com/jlevy/squares/issues/1444)).
