# s(210) ≤ 14.971210632446: smaller certified upper bound than T-370

The packing of 210 unit squares fits in a square of side **14.971210632445025053223527**, rounding the exact rational side upward at 24 decimal places. The 12-place upper bound changes from 14.971210662216 to **14.971210632446**.

| Comparison | Earlier side rounded upward at 24 places | Decrease in side |
|---|---:|---:|
| Adopted T-370 | 14.971210662215690697676429 | 2.977066564445E-8 |
| T-370 after uniform contraction to first contact | 14.971210662215690697676429 | 2.977066564445E-8 |
| Earlier private certificate | 14.971210662215689510765049 | 2.977066445754E-8 |

A numerical search changed the contacts within a tilted band of the existing layout. Subsequent steps applied temporary forces to individual squares, allowed the surrounding rows to move, removed the forces, and refined all coordinates and orientations with high-precision residuals. A further improvement changed the orientation of squares 186, 199 and 201 (numbered from zero in the numerical input), among others. The final refinement moved squares 141, 142 and 176 along a tilted row until 142 reached 173. Solving the resulting contact equations, repositioning three loose squares and adding a small clearance gave the rational certificate. The claimed bound follows from the exact rational packing alone. No claim of a new arrangement or global optimality is made.

## Verification

The file rational/n210.cert gives the side, 210 centre pairs and 210 half-angle tangents. The equivalent file witnesses/n-210.yaml uses the project's centre-basis representation. The check compares the exact sides and the original packing contracted to first contact. The independent polygon verifier checks the closed squares in the open container.

Run `python3 compare.py` in this folder with Python 3.11 or newer. Both geometry checks and the strict comparison use only the standard library. Detailed output is in replay/.

An additional algebraic packing lies slightly below the rational side. Its 201 polynomial equations have degree at most five. Its isolating box and geometric checks are included in the comparison. The independent command `python3 freecheck.py algebraic/n210.json` uses NumPy and SymPy.

For the separate clearance check run `python3 verify_cert.py rational/n210.cert`. The direct decimal approximation in the geometry verifier uses binary floating point. The fraction in the certificate is authoritative. For the optional schema and equality check, run `python3 verify_export.py inputs/witness.schema.yaml` with PyYAML and jsonschema. The helper export.py rebuilds the YAML file. Running `bash replay.sh` regenerates the checks and the YAML export.

The comparison files are [the SquareMath 210 witness](https://github.com/jlevy/squares/blob/main/packing/witnesses/known-best/n-210.yaml), stored as inputs/n210.yaml, and the private certificate inputs/previous.cert. The former is pinned to the hash in inputs/comparison.json. The project [frontier page](https://github.com/jlevy/squares/blob/main/packing/frontier/n-210.md) gives the exact adopted side. The public [GeiserX archive](https://github.com/GeiserX/squares-in-squares) is under CC BY 4.0. Evan Daniel's two rational geometry verifiers are included with their MIT notice.

## Credits and scope

The comparison is [SquareMath T-370](https://squaremath.org/cases/210.html), credited to Sergio Fernández Rubio (GeiserX) and Joost de Winter in [issue 1037](https://github.com/jlevy/squares/issues/1037). The numerical search started from [Alex Chilton’s public packing](https://www.kaggle.com/code/alexchilton/fault-line-dp-basin-hopping-lb-22-2620), refined in earlier work. Please keep those construction credits. The present optimization and verification were carried out by Joost de Winter with GPT-6.3 Astra.

ISSUE.md is draft registration text. No issue has been filed through this search. PROOF.md describes the verification method.
