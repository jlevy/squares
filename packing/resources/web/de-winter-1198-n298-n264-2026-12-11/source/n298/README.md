# n = 298

298 unit squares in a square of side

    17.77688038930522116717186223829529150690686652613363...

The Squares Project lists 17.77817459305202 for n = 298 (the Kingbird catalogue packing, a design with a 45° block and side 10 + 11/√2). The improvement is 0.001294.

## Construction

The search started from the 299-square packing of this repository (folder `n299`, T-333). One half of it, on one side of a diagonal, was mirrored across that diagonal, which gives 298 squares. A local search kept the mirror symmetry until the arrangement fitted below the register's side. A second local search without the symmetry then lowered the side further. The result has two arms of tilted squares, close to mirror images of each other across the diagonal. One arm reaches toward the top left corner and the other toward the bottom right corner, and they meet in the upper right part of the square.

## Local optimum

The packing was optimized with a sequence of linear programs over all 298 squares. The optimization was then restarted 16 times from random changes to groups of 8 neighbouring squares, in two series of 8 with different random seeds. No restart found a smaller side. In the two series, 8 and 7 of the 8 restarts ended within 3e-11 of the final side, 17.7768803893053. Two longer searches with other seeds, which move larger groups of squares, also ended at this side after the same optimization. A linear program over all 298 squares then found no first-order improvement beyond its numerical tolerance (largest predicted decrease 1.4e-14). The contact equations of the result were solved in 340-digit arithmetic. All 3171 contact equations (a corner of one square on the edge line of another square, or a corner on a wall) are satisfied to 4.41e-317, and the 57 other near contacts stay open by at least 2.7e-7. The side in the rational certificate is 1.68e-59 above this solution.

The certificate proves the upper bound s(298) <= side. The statement on the local optimum rests on the numerical solution described above and has no formal proof.

## Comparison

On the Kaggle per-puzzle leaderboard of "Squares in Squares", Cats and boxes reported 17.776880389376 for n = 298 (28 October 2026). That entry gives a side only, without a packing. This packing is 7.1e-11 below that value, so the two packings are probably the same local optimum. Their coordinates were not found.

## Files

- `n298_exact.json`: exact rational coordinates (centre and unit edge direction of each square) and the side.
- `n298_witness.yaml`: the same packing as a Squares Project witness file (Witness/v2, corners, rational). The project's own checker accepts it (`packing-witness verify`, VERIFIED).
- `n298_solution_250_digits.txt`: the solution of the contact equations. The first line is the side. Each further line gives x, y and the angle in radians of one square.
- `n298_record.png`: figure of the packing. Tilted squares are orange.
- `n298_before_after.png`: figure of the Squares Project record and the new packing.
- `verify_exact.py`: exact checker. Run `python3 -B verify_exact.py` (Python 3.10 or later, standard library only).
- `check_area.py`: second exact checker with separate code. It clips each close pair of squares and requires an intersection of area 0. Run `python3 -B check_area.py`.
- `REGISTRATION.md`: the registration request for the Squares Project, in the form of its template.
- `SHA256SUMS`: checksums of the files above.

## Method and AI assistance

The search, optimization, high-precision solution, rational certificate, repository files, checks and figure were produced with Claude Opus 5.5 (Anthropic), under the direction of Joost de Winter.
