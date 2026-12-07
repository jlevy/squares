| n | view | side - U | side - drawn | light / uneven / near-axis / classes / hues | house / stage sides | better on |
| --- | --- | --- | --- | --- | --- | --- |
| 209 | evand:adopt-2026-12-07-n209-308-evand:same | 0 | 0 | 5 / 20 / 12 / 14 / 14 -> 0 / 0 / 0 / 2 / 2 | 418 / 512 -> 552 / 552 | light_axis, uneven_axis, near_axis, classes, hues, house_total, stage_total |
| 229 | grid:adopt-2026-12-07-n209-308-grid-0.5 | 0 | 0 | 24 / 79 / 11 / 26 / 19 -> 0 / 0 / 0 / 16 / 16 | 471 / 614 -> 654 / 670 | light_axis, uneven_axis, near_axis, classes, hues, house_total, stage_total |
| 234 | grid:adopt-2026-12-07-n209-308-grid-0.5 | 0 | 0 | 23 / 76 / 14 / 38 / 19 -> 2 / 4 / 0 / 24 / 19 | 335 / 564 -> 554 / 624 | light_axis, uneven_axis, near_axis, classes, house_total, stage_total |
| 240 | evand:adopt-2026-12-07-n209-308-evand:same | 0 | 0 | 0 / 4 / 2 / 14 / 14 -> 0 / 0 / 0 / 6 / 6 | 592 / 692 -> 692 / 716 | uneven_axis, near_axis, classes, hues, house_total, stage_total |
| 261 | grid:adopt-2026-12-07-n209-308-grid-0.5 | 0 | 0 | 36 / 73 / 16 / 38 / 19 -> 4 / 6 / 0 / 22 / 19 | 541 / 720 -> 743 / 765 | light_axis, uneven_axis, near_axis, classes, house_total, stage_total |
| 271 | grid:adopt-2026-12-07-n209-308-grid-0.5 | 0 | 0 | 4 / 12 / 2 / 25 / 19 -> 4 / 8 / 0 / 23 / 19 | 728 / 760 -> 740 / 764 | uneven_axis, near_axis, classes, house_total, stage_total |
| 273 | grid:adopt-2026-12-07-n209-308-grid-0.5 | 0 | 0 | 0 / 0 / 0 / 14 / 14 -> 0 / 0 / 0 / 14 / 14 | 544 / 712 -> 552 / 712 | house_total |

7 counts chosen; 1 with no adoptable view (the JSON report gives each candidate's reasons).

```bash
copies="$(mktemp -d)"
mkdir "$copies/0" && cp -R /Volumes/spud-ext3/squares-intake-2026-12-06/regularize-1135/runs/adopt-2026-12-07-n209-308-evand "$copies/0/adopt-2026-12-07-n209-308-evand"
python -m devtools.regularize_evand reclassify --run-dir "$copies/0/adopt-2026-12-07-n209-308-evand" --refresh-bounds
python -m devtools.regularize_evand layer --run-dir "$copies/0/adopt-2026-12-07-n209-308-evand" --repo-root ..
python -m devtools.regularize_evand layer --run-dir "$(mktemp -d)" --repo-root .. --grid-run /Volumes/spud-ext3/squares-intake-2026-12-06/regularize-1135/runs/adopt-2026-12-07-n209-308-grid-0.5 --grid-counts 229 234 261 271 273
```
