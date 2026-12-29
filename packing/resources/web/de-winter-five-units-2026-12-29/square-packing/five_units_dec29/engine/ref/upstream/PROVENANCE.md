# Sources of the square-packing certificates

[Replay instructions](README.md) · [Finite measures](data/finite/) · [Survey inputs](data/survey.csv) · [Notices](licenses/)

The construction uses rectangle measures of [Hiroaki Hosono](https://github.com/wand125/square-packing) and [Joost de Winter](https://github.com/JoostdeWinter/square-packing/tree/b09cd76055950deb581c9c1d03b86df9ed32e38f), building on earlier work of Tokoharu and Joshua Levy. The original measures and the geometric checker can be located in de Winter's [attachments at b09cd76](https://github.com/JoostdeWinter/square-packing/tree/b09cd76055950deb581c9c1d03b86df9ed32e38f/attachments).

The bundled survey is an extract of the [Squares Project](https://squaremath.org/) lower bounds recorded on 12 December 2026. Each of the 32 rows retains the count, lower bound, attribution and case link. The remaining rows of the combined input use local measures. Credit for the survey goes to **Joshua Levy, the squares project (https://github.com/jlevy/squares)**. The [Squares Project notice](licenses/SQUARES_PROJECT_LICENSE.txt) includes CC BY 4.0 for its data. The [Hosono](licenses/HOSONO_LICENSE.txt) and [de Winter](licenses/LICENSE-de-Winter.txt) MIT notices are included as supplied.

## Finite measures

The files contain the **final rational coordinates and weights**. Replay requires no numerical search or upstream downloads. The table records how the witnesses arose, including the changes already applied to the starting fields. Coordinates for the periodic shifts below are measured from the board center.

- **56** refers to `lower-bounds-56.zip`.
- **AB** refers to `baseline.zip` in the combined `lower-bounds-A.zip` and `lower-bounds-B.zip`. The usual proof directory is `baseline/prior/previous_168/previous_164/previous_142/edges/proofs/`.
- **C** refers to `lower-bounds-C.zip`, under `wall-bounds/cases/`.
- **Standalone** refers to `SquareMath-57-93-132-133-standalone.zip`, under `geometry/prior/previous_168/previous_164/previous_142/edges/proofs/`.

| Count | Starting field | Changes incorporated in the witness |
|---:|---|---|
| 37 | 56, `rectangles/evidence/published_n37/measure.json.gz` | Periodic endpoint shift, new weights and one extra orbit |
| 42 | AB, `fbcec85228ce5f0c/measure.gz` | Center Hosono's side-6.8725 field in the larger board |
| 50 | De Winter's `lower_bounds_2026_11_19/followup/lower/n50/k115.json.gz` | Periodic shift from 7.417, new weights and one extra orbit |
| 51 | 56, `rectangles/evidence/published_n51/measure.json.gz` | Scale lengths by 3000/3011 and preserve masses |
| 65 | AB, `6a73036bda5d3ea6/k110.json.gz` | Scale lengths by 1.000468 and normalize mass to 64.9999999 |
| 66 | 56, `heterogeneous/n66_8435_step/k250.json.gz` | Periodic shift from 8.435, new weights and two extra orbits |
| 67 | AB, `756725dd9da5bc58/k110.json.gz` | Scale lengths by 1.000245, normalize mass to 66.9999999 and correct endpoints near depths 2 and 3 |
| 74 | C, `74/core/k106.json.gz` | Scale lengths by 8.8882/8.883 |
| 83 | 56, `heterogeneous/n83_9375_expanded/k225.json.gz` | Scale lengths by 1.000600 and normalize mass to 82.9999999 |
| 84 | AB, `baseline/prior/previous_168/previous_164/edges/source_material/proofs/341d09203dda4ec6/k918.json.gz` | Periodic shift from 9.437, new weights and two extra orbits |
| 85 | AB, `509c2aff8d2df646/k105.json.gz` | Localized periodic shift from 9.493, new weights and two extra orbits |
| 93 | Standalone, `ef19705f8a58cef7/k112.json.gz` | Periodic shift from 9.887 and new weights |
| 104 | AB, `86829896d27eda5f/k450.json.gz` | Periodic shift from 10.434, new weights and two extra orbits |
| 105 | C, `105/core/k160.json.gz` | Center the side-10.4997 field in the larger board |
| 127 | The field for 105 above | Repeat a unit strip in each axis, symmetrize and reoptimize the 1,131 orbit weights |

For 50, 66, 84 and 104, the shift of coordinate $t$ from a field of side $S$ to side $L$ was $(L-S)\sin(2\pi t)/(2\sin(\pi S))$. A linear program adjusted weights subject to constraints from trial placements. Further constraints came from local minimization and unresolved boxes. The measures for 51 and 105 give independent checks at the half integers already covered by earlier bounds. The measures for 37, 67 and 85 serve both the half-integer and grid arguments.

## Periodic fields and verifier

The two arrays implement the periodic-wall method of Hosono and the repeated strips of de Winter. In each search, one wall period had to have mass exactly equal to the strip depth. Linear constraints on the corner and wall densities came from upright and tilted tiles, followed by cuts from difficult placements. [field8.txt](data/field8.txt) uses the resulting coarse array, including the correction in the two transposed corner cells at indices 28 and 12. [field16.txt](data/field16.txt) contains the final fine array after redistribution in the first two units of the corner. Every angular bin is checked directly on this array.

[coverage.cpp](coverage.cpp) adapts de Winter's `gram.cpp` (original SHA-256 `97ba749fb59c0fb967244c6969c7e30fd1746d409a193ce1b8231aff1d37022a`). Changes include nested angular subdivision, inheritance of fully covered rectangles, caching by angular node and center, adaptive spatial splits and checks on the integer ranges. [wall.cpp](wall.cpp) handles both meshes with the same first-moment argument. [geometry.py](geometry.py) builds fresh grids and trees from the rational data on each run.
