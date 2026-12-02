# Drawing runs for the T-346 adoption at 264

The 2 December 2026 intake pass replaced T-343 with
[T-346](../../../frontier/RESULTS.md), Kaelan Yim’s compaction of the packing by Tomáš
Kodaj, JoeGun and Doğa Özden.
The exact side rounds up to $16.7721683050355246$ at 16 decimal places.
These four runs used the T-346 house witness under the
[house drawing rule](../../../campaign/result-import.md#adopt-a-house-then-regularize-it).

| Run | Outcome |
| --- | --- |
| Grid-slack, 0.5° | No view. Every row set is refused as penetrated: 12 to 61 selected separation rows are violated at the house side. |
| Grid-slack, 1° | No view, for the same reason: 13 to 49 rows violated. |
| Grid-slack, 5° | No view, for the same reason: 13 to 49 rows violated. |
| Evan Daniel’s driver at `675a5ea` | No view. The ordinary solve gives `not jammed` in the driver’s smooth-contact solve. Its `force-kkt` and `dps-100` retries report `solve failed`. |
| [Selection](selection-n264.md) | No adoptable view and no register candidate. The axis view of T-346 stays the drawing, at the witness’s exact side. |

The count is settled `decided-no-better` in `default_drawings.SETTLED`.

## What the Drawing Lost

The picture published until this adoption was the grid-slack view of T-343, which lapsed
with its witness. The axis view of T-346 is worse than it on six goals of the
[improvement rule](../../../../docs/project/policies/regularization-policy.md#11-the-improvement-rule):

| Measure | T-343’s grid-slack view | T-346’s axis view |
| --- | ---: | ---: |
| Light squares | 6 | 32 |
| Uneven squares | 28 | 139 |
| Near-axis squares | 0 | 4 |
| Angle classes | 25 | 30 |
| Hues | 19 | 19 |
| Full shared sides, house | 707 | 514 |
| Full shared sides, stage | 741 | 621 |

Why each candidate was held:

- **Grid-slack.** T-346 has no slack: its squares 1 and 6 touch, and its contraction
  margin is exactly 0. The straightened rows the generator selects overlap at that side,
  so no re-solve is feasible.
  T-343 carried $4.39 \times 10^{-12}$ of margin, which was the room its view used.
- **Evan Daniel’s driver.** Its smooth-contact model finds no equilibrium, and both
  retries fail, so it writes no view to decide.
- **The lapsed view.** Its side is T-343’s, $5.02 \times 10^{-12}$ above the new upper
  bound, and a view above the bound is not drawn.

The follow-up is think-5hn7. T-346 keeps every orientation of T-343 and moves 200 of its
squares by at most $1.19 \times 10^{-10}$, so a view with the lapsed view’s rows,
re-solved at or below the new side, is the likely repair.
The flip rule again chooses a quarter-turn clockwise from the quadrants, with no
reflection.

The solver’s status is a report about its smooth-contact model.
Feasibility comes from the
[original exact certificate](../../../resources/web/yim-s264-upper-bound-2026-12-01/README.md).

## Cost and Custody

The grid reports record 51.20, 34.76 and 86.38 elapsed seconds.
The Evan Daniel receipt records 30.66 CPU-seconds and 42.96 wall-seconds with one
worker. The selection took about six seconds.
The project interpreter was CPython 3.14.7.

The grid driver writes a per-count report and no run receipt.
Each grid `run.json` is a derived summary in the maintained
`regularize_grid_slack.run_block` shape.
Its time fields both come from the report’s elapsed time.
The compressed reports retain their uncompressed bytes.
The [selection JSON](selection-n264.json) changes the checkout and run paths to
repository-relative paths.

## Compressed Files

| Path | Origin | Git blob of uncompressed bytes | SHA-256 of uncompressed bytes |
| --- | --- | --- | --- |
| `adopt-2026-12-02-n264-evand/n-264/report.json.gz` | receipt | `8943134acf222e356fe3076bc57a5811efe91c4e` | `5919670a97286b507a3629ed4314e19bd4436ce4dd231c24662abca0b0999ded` |
| `adopt-2026-12-02-n264-grid-0.5/n-264/report.json.gz` | receipt | `6ee7616fda16591228f38aa802e6e063e0bbef54` | `d2b618503ae4d2e5e05590804dca790a6ceee5359610a1e4a1278a31f112b2b6` |
| `adopt-2026-12-02-n264-grid-1/n-264/report.json.gz` | receipt | `abe70fc894bbb3809bfe0c84e6bf5b30459b553e` | `c6398267ff10b832666883c1f57185ef143910c7cdd003f4e4df0cbc5f69a4a9` |
| `adopt-2026-12-02-n264-grid-5/n-264/report.json.gz` | receipt | `606f8b3c150e3b9472642c3afd85fb788dc11a79` | `ecca6766f5e9f14684bdffddad4dfdd52954936da1c9853f6a381421c1bfe102` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
