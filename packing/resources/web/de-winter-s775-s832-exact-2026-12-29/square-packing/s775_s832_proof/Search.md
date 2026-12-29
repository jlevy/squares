# Finding the two finite measures

GPT-6.3 Astra performed this numerical search under the direction of Joost de Winter. The covering method, initial family of data and original integer checker are due to asa.jp. This note describes how the weights were obtained. The proof starts with the two supplied integer tables.

## Objective

For each side K put q = 24. Give every cell an area density and each interval of length 1/q along every internal integer grid line a length density. For any one placement of a unit square, the coefficients of these variables are its intersection areas and chord lengths. A feasible vector of densities is nonnegative and gives every placement mass at least 1.

Write M for the mass of the whole open board. We sought a feasible deficit K² − M of at least 9.01. This is a feasibility question. A proof of optimality or a tight dual bound is unnecessary.

Averaging a feasible measure over the eight board symmetries preserves feasibility and total mass. After this reduction, h = 12K and the number of independent entries is h(h+1)/2 for area and h floor(K/2) for lines. All density profiles on the grid are permitted subject to these symmetries. No separable approximation or repeating central profile is required.

| K | Area entries | Line entries | Total variables |
|---:|---:|---:|---:|
| 28 | 56,616 | 4,704 | 61,320 |
| 29 | 60,726 | 4,872 | 65,598 |

## Starting point and search

The starting point was the earlier side-30 LP search table with deficit 2880464791529 / 309237645312 from SquareMath-LP-30-41.zip. Its SHA-256 was `daf9525fe49d2809ddbfb90949bae74d5a5afcf13b7e671c3664e91f00a59936`. The faster replay table for the registration of 891 tiles has different weights. Neither earlier table is needed for verification.

Copying a smaller corner of each array and reflecting it can leave an underweight square near a new midline. We searched for such placements over the two translations and the tilt, including small tilts near weighted lines. For a finite collection of underweight placements, a linear program minimized the cost of nonnegative increments to restore coverage. Repeated searches with these corrections sufficed on side 29.

On side 28 the first corrected vector gave a feasible deficit of 8.996. A second solution reached 9.0076808784, still below the requested cutoff. To redistribute the mass, the search used weighted quadratic penalties on changes from a reference vector and iterated the dual coordinate updates for finite sets of placements. Low-mass placements from local minimization and failed interval checks were fed back into the next iteration. This permits decreases in some densities as well as increases elsewhere.

## Feasibility before conversion

For an intermediate vector w, put T = 576 × 2⁴⁴. Round each density down to a multiple of 2⁻³² and apply the interval bounds to the condition that the mass of each square exceeds 1 − e/T. The numerical search chose a nonnegative integer e. In ticks this requires a lower bound strictly greater than −e. If a box needed more work, we increased selected entries or the checking budget and retried each unresolved starting box in full. An entrywise increase preserves every previously certified covering inequality.

After every starting box has been covered, the original vector multiplied by T/(T−e) is feasible. For the selected solutions the following figures were obtained before creating the final integer tables.

| K | e | Unresolved starts after each pass | Feasible deficit, rounded down |
|---:|---:|---|---:|
| 28 | 657648834486 | 148, 8, 0 | 9.033572999601 |
| 29 | 872221545096 | 75, 0 | 9.075000000000 |

Finally, multiply the scaled densities by 2³² and take integer ceilings. For each coefficient the mass increase is bounded by the coefficient’s geometric weight times 2⁻³². Summing over the board bounds the total increase by (K² + 2K(K − 1)) / 2³². Here the actual increases were each below 0.0000003.

The release checker starts again at the first box with the final integers and requires a strictly positive bound for mass minus 1. It uses no relaxation, cached decisions, numerical solver or placement list. Its verified deficits are 9.0335727441 for side 28 and 9.0749997283 for side 29, rounded down. These final values alone suffice to check the cutoff and the two theorems.
