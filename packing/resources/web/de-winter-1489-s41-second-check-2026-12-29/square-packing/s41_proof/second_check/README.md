# A second check of 21 of the 37 exceptional cases

The proof in this folder splits the 41 squares into 37,526 cases. The programs in `../gpt/` exclude 37 of them, the exceptional cases. This folder checks 21 of these 37 again with another program.

    python3 check.py

It takes less than a minute and needs Python 3.10 or newer and g++ or clang++. The last line must start with `PASSED`.

**What it does.** The program in `../checker/` was written for the 37,489 ordinary cases, separately from the programs in `../gpt/`. Here it runs on a board of side 6.9266931, which is slightly larger than the exact side L* = 6.92669309446880… A case that is impossible on this board is also impossible on every side up to L*. The angles are divided into 320 steps.

**Which cases.** `trees.txt` lists the 21 cases with the way each one is divided. They include all nine cases that `../gpt/S41-Exact-Hard/nine/` treats with one set of marks, and 12 of the 28 cases that need the marks turned by 90° there.

**What is left.** For the other 16 cases this program found no proof on this board. The known packing belongs to some of them, so those cannot be excluded on a board larger than L*. These 16 cases, and the exact side itself, still rest on the programs in `../gpt/` alone.

Claude Opus 5.6 made this check on 29 December 2026, directed by Joost de Winter.
