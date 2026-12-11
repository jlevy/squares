# n = 264

264 unit squares in a square of side

    16.77028852771517313623914155889176924025173211369384...

The Squares Project lists 16.7721683022601861 for n = 264 (the packing of Tomáš Kodaj, improved by JoeGun, Doğa Özden and Joost de Winter). The improvement is 0.00188.

## Construction

The search started from an earlier stage of the new 298-square packing of this repository (folder `n298`). One half of it, on one side of a diagonal, was placed in a container about one unit smaller and mirrored across that diagonal. The squares that no longer fit fall away, which gives 264 squares. A local search kept the mirror symmetry, and a second local search without it brought the side below the register's. The result has two arms of tilted squares that reach toward the top left and bottom right corners and meet in the lower left part of the square.

## Local optimum

The packing was optimized with a sequence of linear programs over all 264 squares. The optimization was then restarted 50 times from random changes to groups of 8 or 12 neighbouring squares, in five series of 10 with different random seeds. Restarts in the second and third series found smaller sides, and the fourth and fifth series found none. In those two series, 3 and 9 of the 10 restarts ended within 3e-11 of the final side, 16.7702885277152. A linear program over all 264 squares then found no first-order improvement. The contact equations of the result were solved in 340-digit arithmetic. All 2419 contact equations (a corner of one square on the edge line of another square, or a corner on a wall) are satisfied to 4.66e-316, and the 79 other near contacts stay open by at least 1.0e-5. The side in the rational certificate is 1.58e-59 above this solution.

The certificate proves the upper bound s(264) <= side. The statement on the local optimum rests on the numerical solution described above and has no formal proof.

## Comparison

On the Kaggle per-puzzle leaderboard of "Squares in Squares", bbarclay6 reported 16.768613161386 for n = 264 (as listed on 23 November 2026). That entry gives a side only, without a packing. This packing is 0.0017 above it, so a better packing exists but is not public. Cats and boxes reported 16.770288527750 for n = 264, a value quoted in a registration request on jlevy/squares. This packing is 3.5e-11 below that value, so the two packings are probably the same local optimum.

## Files

- `n264_exact.json`: exact rational coordinates (centre and unit edge direction of each square) and the side.
- `n264_witness.yaml`: the same packing as a Squares Project witness file (Witness/v2, corners, rational). The project's own checker accepts it (`packing-witness verify`, VERIFIED).
- `n264_solution_250_digits.txt`: the solution of the contact equations. The first line is the side. Each further line gives x, y and the angle in radians of one square.
- `n264_record.png`: figure of the packing. Tilted squares are orange.
- `n264_before_after.png`: figure of the Squares Project record and the new packing.
- `verify_exact.py`: exact checker. Run `python3 -B verify_exact.py` (Python 3.10 or later, standard library only).
- `check_area.py`: second exact checker with separate code. It clips each close pair of squares and requires an intersection of area 0. Run `python3 -B check_area.py`.
- `REGISTRATION.md`: the registration request for the Squares Project, in the form of its template.
- `SHA256SUMS`: checksums of the files above.

## Method and AI assistance

The search, optimization, high-precision solution, rational certificate, repository files, checks and figure were produced with Claude Opus 5.5 (Anthropic), under the direction of Joost de Winter.
