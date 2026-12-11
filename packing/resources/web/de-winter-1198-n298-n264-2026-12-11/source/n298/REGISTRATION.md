# Lowered upper bound for n = 298 (side 17.776880389306): registration request

This file follows the result registration template of the Squares Project (`.github/ISSUE_TEMPLATE/result-registration.md` in jlevy/squares).

**Credit name.** Joost de Winter, Delft University of Technology.

**Claim.** A packing of 298 unit squares in a square of side 17.776880389306 (rounded up at 12 places). The exact rational side is in `n298/n298_exact.json`. The record holds 17.77817459305202 for n = 298 at commit 3fb65d1 of jlevy/squares of 11 December 2026 (case page https://squaremath.org/cases/298.html). The gain is 0.001294.

**Certificate.** Exact rational coordinates of all 298 squares and the side, in the folder `n298` of https://github.com/JoostdeWinter/square-packing.

- `n298/n298_exact.json` (centre and unit edge direction of each square)
- `n298/n298_witness.yaml` (the same packing as a Witness/v2 file, corners, rational)

A figure of the packing is in `n298/n298_record.png`. A figure of the record and the new packing side by side is in `n298/n298_before_after.png`.

**Checking.**

1. `n298/verify_exact.py`. Arithmetic: Python `fractions.Fraction`. It checks that every edge direction is a unit vector, that every square lies in the container, and that every pair of squares with centres closer than sqrt(2) is separated along an edge direction of one of the two squares. It reports 298 squares and 726 close pairs. Command: `python3 -B verify_exact.py` in the folder `n298`. Cost: a few seconds on one core.
2. `n298/check_area.py`. Arithmetic: Python `fractions.Fraction`. It clips one square of each close pair against the other and requires an intersection of area exactly 0. It reports 298 squares and 726 close pairs. Command: `python3 -B check_area.py` in the folder `n298`. Cost: a few seconds on one core.
3. `n298/n298_witness.yaml` with the project's own checker, `packing-witness verify --rational-backend gmp n298/n298_witness.yaml` (sqpack 0.2.0 from jlevy/squares at commit 1da06d1, Python 3.14.6). It reports VERIFIED, method exact-algebraic, 44253 pairs tested. Cost: about 8 seconds on one core.

**What the checkers share.** The two scripts have one author, use Python's `Fraction` type and read the same input file. They share no code. The first uses a separating-axis test and the second uses the area of the clipped intersection. The project's checker reads the witness file, which was written from the same exact coordinates.

**Not done.** A proof of local or global optimality is missing. The statement that the packing is a local optimum of its arrangement rests on numerical work: in 16 random restarts no restart found a smaller side, a linear program over all 298 squares found no first-order improvement, and the rational side is 1.68e-59 above the 340-digit solution of the 3171 contact equations. On the Kaggle per-puzzle leaderboard of "Squares in Squares", Cats and boxes reported 17.776880389376 for n = 298 (28 October 2026), a side without a packing. This packing is 7.1e-11 below that value, so the two packings are probably the same local optimum. Their coordinates were not found.

**Lineage and credit.** The arrangement does not occur in the register. It descends from the 299-square packing of this repository (T-333), which itself was built from public Kaggle packings in Asterios Panoras's compilation (prvsiyan, areebbb, jazivxt, alexchilton). The register's 298 packing (Kingbird catalogue) was not used. On the Kaggle leaderboard, Cats and boxes reported a side 7.1e-11 above this one on 28 October 2026, without coordinates, probably for the same local optimum.

**AI assistance.** The search, optimization, high-precision solution and rational certificate were produced with Claude Opus 5.5 (Anthropic) under my direction.
