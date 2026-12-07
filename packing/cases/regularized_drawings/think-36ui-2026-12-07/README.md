# Strong Drawing Runs for T-370 at 204, 210, 295 and 297

The selector admitted Evan Daniel’s same-side view at 204 and the half-degree grid-slack
views at 295 and 297. Each admitted view has exactly the side of its rational house
witness and improves six or all seven drawing measures.

| Count | Selected view | Light axis | Uneven axis | Near-axis | Classes | Hues | House sides | Stage sides |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 204 | Evan Daniel (`same`) | 11 → 1 | 33 → 2 | 6 → 0 | 27 → 8 | 19 → 8 | 350 → 503 | 434 → 519 |
| 210 | Axis view kept (`decided-no-better`) | 2 | 6 | 1 | 25 | 19 | 492 | 526 |
| 295 | Grid-slack (0.5 deg) | 29 → 3 | 59 → 53 | 137 → 11 | 174 → 50 | 19 → 19 | 200 → 767 | 749 → 861 |
| 297 | Grid-slack (0.5 deg) | 2 → 1 | 7 → 0 | 5 → 0 | 19 → 14 | 19 → 14 | 723 → 789 | 887 → 927 |

At 210, Evan Daniel’s driver returned row 1 (`no-view`: upstream’s checker refused the
certificate), and `regularize_grid_slack/3` at 0.5, 1 and 5 degrees each produced the
same exact same-side view (`light 0, uneven 5, near-axis 0, classes 24, hues 19, house
sides 510, stage sides 546`) held at row 7 for owner review because four per-square
contact counts fell while neither total did.
Without an owner review record, 210 settles as `decided-no-better` and keeps the axis
tool’s view as its default drawing.

At 204, all three grid-slack thresholds also produced exact row-10 views, while Evan
Daniel’s same-side view improved further on uneven squares, angle classes, hues and both
shared-side totals; Evan Daniel’s solved view was held at row 4 (`+1.48e-19` above the
bound). At 295 and 297, Evan Daniel’s driver returned row 1 (`no-view`) and all three
grid-slack thresholds produced identical exact row-10 views.

The [204-square case](../../../frontier/n-204.md),
[210-square case](../../../frontier/n-210.md),
[295-square case](../../../frontier/n-295.md) and
[297-square case](../../../frontier/n-297.md) credit Sergio Fernández Rubio (GeiserX)
for the packings and Joost de Winter for the refinements and exact certificates.
The selected drawings keep those credits and the upper bounds.

## Retained Runs

The four run directories hold the receipt or run block and the gzipped per-count reports
for Evan Daniel’s driver and `regularize_grid_slack/3` at 0.5, 1 and 5 degrees.
The [selection](selection-2026-12-07-n204-297.md) shows the chosen views, and
`adopt-2026-12-07-n204-297-selection.json.gz` records the full per-candidate verdict for
all four counts, including the row-7 review candidate at 210.

Historical absolute paths in the run records describe the execution environment.
The adopted sources and all four figures are part of the repository’s atlas.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
