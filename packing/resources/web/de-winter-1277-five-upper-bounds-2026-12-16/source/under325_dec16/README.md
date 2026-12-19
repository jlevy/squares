# Packing unit squares · Six improved upper bounds

**GPT 6.3 Astra · 16 December 2026 · Search range 1 ≤ n ≤ 324**

Each row gives a feasible packing in a smaller square than the standing SquareMath witness. The new side is rounded **up** to 15 decimal places. The gains compare exact fractions before rounding. Each new side also beats the previous packing after uniformly contracting its centers to first contact.

| n | SquareMath display | New upper bound | Side saved, approx. | Exact answer |
|---:|---:|---:|---:|---|
| [127](https://squaremath.org/cases/127.html) | 11.80079372661496224 | **11.798204264378543** | 0.00258946223642 | [127.cert](certificates/127.cert) |
| [232](https://squaremath.org/cases/232.html) | 15.7595316235401260 | **15.758852775262988** | 0.00067884827714 | [232.cert](certificates/232.cert) |
| [271](https://squaremath.org/cases/271.html) | 16.9477868911635437 | **16.945502780445283** | 0.00228411071826 | [271.cert](certificates/271.cert) |
| [304](https://squaremath.org/cases/304.html) | 17.92094409334024207 | **17.920671785175600** | 0.00027230816464 | [304.cert](certificates/304.cert) |
| [306](https://squaremath.org/cases/306.html) | 17.9628979606481889 | **17.962897893542099** | 0.00000006710609 | [306.cert](certificates/306.cert) |
| [308](https://squaremath.org/cases/308.html) | 17.9934158933360046 | **17.993248956823999** | 0.00016693651201 | [308.cert](certificates/308.cert) |

[View the six layouts beside their predecessors](gallery.html) · [Printable comparisons](layouts.pdf) · [Machine-readable comparisons](records.csv) · [Short review note](REVIEW.md)

## Verify from the extracted folder

Python 3.10 or later with the standard library suffices. These commands require no network access.

```sh
python3 verify.py
python3 priorcheck/first_contact.py
```

The first command checks all **1,548 squares, 211,381 pairs and 6,192 wall inequalities**. It also matches the witness conversions and saved project receipts. The second recomputes the reference sides after first contact from the six original project files. To focus on one answer, run `python3 verify.py 304`. The complete [verification notes](verification/README.md) explain the mathematics, regression tests and optional upstream replay.

## Choose the right files

- [certificates](certificates/) contains the exact answers. The header is `n L`. The next n rows are `x y t` as fractions, where the center is (x, y) and t is the tangent of half the angle. The box has lower-left corner (0, 0). All square sides are 1.
- [witnesses](witnesses/) contains the same six answers as Squares Project Witness/v2 files. Use these for project review. Each has a rational center and a unit basis vector for each square.
- [metric](metric/README.md) contains the six groups of decimal coordinates and angles in radians. Preserve the full decimals as text. For a normal pandas import, use [float-safe.csv](metric/float-safe.csv). Each CSV contains just the six groups.
- [methods](methods/README.md) explains where the improvements came from. [replay](replay/README.md) repeats the numerical refinement from saved search positions. The shorter `python3 checkpoints/regenerate.py` rebuilds the certificates from the final high-precision positions using the same Python dependencies.

## What the comparisons establish

The references are [the Squares Project witnesses](https://github.com/jlevy/squares/tree/1c4de7575c94e742b00987fd520b6d0f168201d4/packing/witnesses/known-best) checked on 16 December. The certificates establish upper bounds. Optimality, first discovery and adoption by a public record site remain open.

Against [inversion’s 15 December per-puzzle snapshot](https://www.kaggle.com/code/inversion/squares-in-squares-per-puzzle-leaderboard?scriptVersionId=383219173), the full-decimal 127 result is shorter by about 3.02 × 10⁻¹⁴. The 232 result agrees to all 50 displayed decimal places. At 308 the difference of about 1.70 × 10⁻³⁹ in our favor is too small to distinguish the constructions in practice. The snapshot still has shorter sides at 271, 304 and 306. No submission was made to either site.

[Source credits and terms](credits/SOURCES.md) accompany the answers. Keep the earlier constructors’ names and source notices with any reused material.
