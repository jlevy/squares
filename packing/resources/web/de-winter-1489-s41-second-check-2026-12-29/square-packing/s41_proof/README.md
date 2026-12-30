# Forty-one unit squares: a candidate proof of the exact side

The smallest square containing 41 unit squares has side

L* = 6.926693094468802231581…

This folder holds a candidate computer-assisted proof of this, and one command checks all of it. L* is a root of a polynomial of degree 42 (7 − L* is the root near 0.0733 of the polynomial in `gpt/S41-Exact-Hard/coefficients.txt`).

## Run it

You need Python 3.10 or newer with sympy (`python -m pip install sympy`).

Windows (uses the compiled programs in `windows/`):

    python run.py

Linux, WSL or macOS on an Intel or AMD processor, with g++ or clang++ installed:

    python3 run.py

The last line must start with `PROVED`. If any part fails, the program stops with a message and an error code. Options:

- `--jobs 4` uses 4 processes. The default is all processors.
- `--only exceptional` or `--only ordinary` runs one of the two large parts.
- `--sample 200` tries 200 random trees of the ordinary part. This is a quick trial and proves nothing.
- `--tests` tests the checker of the ordinary part (about 5 minutes, needs a compiler, on Windows use WSL).
- `--compile` compiles the programs on Windows with clang++. This has not been tried yet.

The processor needs AVX2 and FMA for the exceptional part. Everything has been tried on Intel processors only.

## The proof in short

Every unit square on the board contains at least one of 45 fixed marks. So 41 squares leave exactly 4 marks empty. Up to mirror images there are 37,526 ways to choose these 4 marks.

1. The packing with side L* exists (`packing.py`, and exactly in `gpt/`).
2. The 45 marks meet every unit square (`cover.py`), and the cases are complete (`cases.py`).
3. 37,489 ordinary cases are impossible on a board of side 6.9267, which is larger than L* (`checker/`, `trees.txt`).
4. The other 37 exceptional cases are impossible on every side below L* (`exceptional.py`, `gpt/`).
   - 9 of them are excluded in the same way as the ordinary cases, on side 6.92669309446881.
   - For the other 28 the marks are also used turned by 90°. Then both sets of marks leave one of these 28 cases, which gives 1,268 pairs. Four regions remain in the end, and exact arithmetic excludes them for every side below L*.

`ARGUMENT.md` explains steps 2 and 3. `gpt/S41-Exact-Hard/PROOF.md`, `PAIRED.md` and `gpt/algebra/RIGIDITY.md` explain step 4.

## What has been checked, and by whom

| Part | Checked by |
|---|---|
| the packing | two programs: exact (GPT) and with 80 decimals (Claude) |
| marks and list of cases | separate programs by GPT and Claude |
| 37,489 ordinary cases | separate programs by GPT and Claude. This package contains Claude's |
| 21 of the 37 exceptional cases | separate programs by GPT and Claude (`second_check/`) |
| the other 16 exceptional cases and the exact side | the programs in GPT's archive only |

For 16 exceptional cases and the exact side there is no second, separately written program yet. There is no Lean proof, and no person has reviewed the argument yet.

The text in `gpt/S41-Exact-Hard/README.md` is of 27 December 2026 and calls the ordinary cases still open. They have been checked since then.

## Times

| Machine | Exceptional part | Ordinary part | Everything |
|---|---:|---:|---:|
| Laptop, Intel Core Ultra 9 285H, Windows 11, 16 processes | 56 s | about 215 s | 273 s |
| Cloud, Intel Xeon with AVX-512, Linux, g++ 13.3, 2 processes | 110 s | 1,610 s | not run in one go |

Both on 28 December 2026. In the exceptional part, the regions left over from the pairs, the logs and the polygons of the further cuts were the same, byte for byte, on Windows and Linux. For the nine single cases the program checks that each one reports PASS.

We also damaged files on purpose. A missing tree, a missing case, a missing pair, a moved mark, a changed polynomial and a changed region were all noticed. In one of the nine cases, weights that differ by at most 0.1% already make the check fail. Changing a single weight can still pass. That is correct, because the program works out for itself what follows from the weights it reads, and any positive weights give a valid conclusion.

## Files

- `run.py`: runs everything
- `packing.py`, `cover.py`, `cases.py`, `checker/`, `trees.txt`: the packing, the marks and the ordinary cases
- `exceptional.py`: starts the programs in `gpt/` in parallel. It compares what they write for the pairs and the further cuts with the stored files, byte for byte, and checks that all nine single cases pass
- `exceptional.txt`: the 37 exceptional cases (one set of empty marks per case, hexadecimal)
- `second_check/`: a second check of 21 of the 37 exceptional cases, added on 29 December 2026. `run.py` does not use it
- `gpt/`: the exceptional part of the archive `S41-Replay-Optimized`, unchanged. Its folder `ordinary/` is left out, because the ordinary cases are checked here with other programs
- `windows/`: the same programs, compiled for Windows. `build.sh` shows how the programs of the exceptional part were made
- `SHA256SUMS`: checksums of all other files
- `tests/`, `search/`: tests of the checker of the ordinary part, and the search for its trees

## Who did what

**Earlier work by others**

- The packing: found by Thomas Schadt (December 2025), found again, refined and optimized by David Ellsworth (December 2025 to January 2026). See https://kingbird.myphotos.cc/packing/squares_in_squares.html, which already gives the side as a root of a polynomial of degree 42. Exact upper bounds in the Squares Project: T-101 (Evan Daniel and others) and T-155 (Levy after Daniel).
- The approach with marks, empty marks and excluded cases: FFMeat's proofs for 29 and 40 squares ([issue 1463](https://github.com/jlevy/squares/issues/1463) and [issue 1462](https://github.com/jlevy/squares/issues/1462)) came first and were studied before this work.

**This proof** (all of it by AI models, directed by Joost de Winter)

- Claude Opus 5.6 (Anthropic): the 45 marks, the first program for the cases, the original trees of the ordinary cases, and two of the nine trees for single exceptional cases. For this package: the new checker of the ordinary cases, the shorter trees, the tests and the program that runs everything.
- Gemini Neon (Google): the three equations for the exact side as used here, a first proof that nothing smaller exists close to the packing (replaced later), and the trees for seven of the nine single exceptional cases, with the program from which their checker descends.
- GPT-6.3 Astra (OpenAI): found and corrected an error in the first program, closed the exceptional cases that were still open, wrote the exact proof for the final regions and the exact check of the packing, and completed the proof.
