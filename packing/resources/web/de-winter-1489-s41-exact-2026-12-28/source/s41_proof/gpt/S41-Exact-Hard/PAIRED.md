# A paired-grid reduction for 41 squares

This stage assumes the ordinary exclusions and the nine separate checks. Its inputs are the remaining 28 hard masks. The two grids use independent nearest-mark assignments.

| Stage | Remaining paired orbits | Remaining regions |
| --- | ---: | ---: |
| 99 possible masks in each orientation, modulo board symmetry | 1,268 | |
| Joint geometry and matching | 84 | 335 |
| Ten saved trees and four rational exclusions | 77 | 321 |
| UUU family checked by 777 rational combinations | 70 | 210 |
| Tilted central block with three inputs | 67 | 207 |

The last three regions were handled by conditioning individual angles and positions, projecting the consequences back to their neighbours, then adding a few dozen weighted chord inequalities. A single binary angle division sufficed after the conditioning sweeps. The four final inequalities replay with exact fractions in about 2.4 CPU seconds. See diamond/README.md. The treatment of the UUU family is in uuu/README.md.

Seven of the 28 groups have no surviving partner. They are 108021000, 402080400, a0a0000, 8160000, 802080200, 9120000 and c060000. This reduction is conditional on the ownership lemma, the earlier exclusions and the arithmetic of the geometric engine. All seven are among the twenty that needed a new higher-side proof. Thirteen of those twenty and all eight original open groups still have possible partners.

The 207 rows in remaining.csv feed the additional UUU and unified arguments. The tables open.csv and leaves.csv describe earlier stages. The status column in groups.csv records the status before this proof.

## How to audit

The argument from two assignments to one paired mask orbit is in AUDIT.md and census.py. The input plan gives the comparison mode, source mask, second mask before its quarter turn and sign. The orbit test checks that these represent all 9,801 actual choices exactly once modulo symmetry. For mode 0, joint.cc splits at large gaps between surviving angle bins. Mode 1 also permits a binary split on the partner mark, with full matching support tested again. These splits and their retained children are recorded in trace.log. The directory data contains the 335 bounding rectangles and binary polygon files checked by audit.py. Each text row gives one mark, x and y extremes in units of 1/4,000,000, two angle boundaries, number of polygons and the possible partner marks. An angle bin k starts at twice the arctangent of CUT[k]/4096. Extend the table periodically with a quarter turn added every 192 bins.

The C++ tree reader in replay checks saved split and multiplier sequences on prescribed geometric inputs. The four separate certificates in extensions.json are checked with rational arithmetic by verify.py. Those rows use full chords, projections of points on neighbouring faces, walls, support tangents and bounds on products from taking the products of endpoint differences.

Use bash replay.sh to regenerate the 335 polygon files and their 335 text summaries, the complete trace and the ten SQT1 verdicts. For the later stages use bash hard.sh. The polygon and box arithmetic are covered in AUDIT.md, and replay/INTERVAL.md.
