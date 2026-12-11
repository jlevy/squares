# Lowered upper bound for n = 264 (side 16.770288527716): registration request

This file follows the result registration template of the Squares Project (`.github/ISSUE_TEMPLATE/result-registration.md` in jlevy/squares).

**Credit name.** Joost de Winter, Delft University of Technology.

**Claim.** A packing of 264 unit squares in a square of side 16.770288527716 (rounded up at 12 places). The exact rational side is in `n264/n264_exact.json`. The record holds 16.7721683022601861 for n = 264 at commit 3fb65d1 of jlevy/squares of 11 December 2026 (case page https://squaremath.org/cases/264.html). The gain is 0.00188.

**Certificate.** Exact rational coordinates of all 264 squares and the side, in the folder `n264` of https://github.com/JoostdeWinter/square-packing.

- `n264/n264_exact.json` (centre and unit edge direction of each square)
- `n264/n264_witness.yaml` (the same packing as a Witness/v2 file, corners, rational)

A figure of the packing is in `n264/n264_record.png`. A figure of the record and the new packing side by side is in `n264/n264_before_after.png`.

**Checking.**

1. `n264/verify_exact.py`. Arithmetic: Python `fractions.Fraction`. It checks that every edge direction is a unit vector, that every square lies in the container, and that every pair of squares with centres closer than sqrt(2) is separated along an edge direction of one of the two squares. It reports 264 squares and 653 close pairs. Command: `python3 -B verify_exact.py` in the folder `n264`. Cost: a few seconds on one core.
2. `n264/check_area.py`. Arithmetic: Python `fractions.Fraction`. It clips one square of each close pair against the other and requires an intersection of area exactly 0. It reports 264 squares and 653 close pairs. Command: `python3 -B check_area.py` in the folder `n264`. Cost: a few seconds on one core.
3. `n264/n264_witness.yaml` with the project's own checker, `packing-witness verify --rational-backend gmp n264/n264_witness.yaml` (sqpack 0.2.0 from jlevy/squares at commit 1da06d1, Python 3.14.6). It reports VERIFIED, method exact-algebraic, 34716 pairs tested. Cost: about 11 seconds on one core.

**What the checkers share.** The two scripts have one author, use Python's `Fraction` type and read the same input file. They share no code. The first uses a separating-axis test and the second uses the area of the clipped intersection. The project's checker reads the witness file, which was written from the same exact coordinates.

**Not done.** A proof of local or global optimality is missing. The statement that the packing is a local optimum of its arrangement rests on numerical work: in the last two series of random restarts no restart found a smaller side, a linear program over all 264 squares found no first-order improvement, and the rational side is 1.58e-59 above the 340-digit solution of the 2419 contact equations. On the Kaggle per-puzzle leaderboard of "Squares in Squares", bbarclay6 reported 16.768613161386 for n = 264 (as listed on 23 November 2026), a side without a packing. This packing is 0.0017 above that value. Cats and boxes reported 16.770288527750 for n = 264, a value quoted in a registration request on jlevy/squares. This packing is 3.5e-11 below that value, so the two packings are probably the same local optimum.

**Lineage and credit.** The arrangement does not occur in the register. It is the 298-square design of this repository (folder `n298`) one size smaller, and through it descends from the 299-square packing (T-333). The register's 264 packing (Kodaj, JoeGun, Özden, de Winter) was not used. Cats and boxes reported a side 3.5e-11 above this one on the Kaggle leaderboard, without coordinates, probably for the same local optimum.

**AI assistance.** The search, optimization, high-precision solution and rational certificate were produced with Claude Opus 5.5 (Anthropic) under my direction.
