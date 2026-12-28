| n | view | side - U | side - drawn | light / uneven / near-axis / classes / hues | house / stage sides | better on |
| --- | --- | --- | --- | --- | --- | --- |
| 295 | grid:adopt-2026-12-28-n295-304-grid-deg05 | 0 | 0 | 2 / 7 / 0 / 2 / 2 -> 2 / 5 / 0 / 2 / 2 | 927 / 927 -> 975 / 975 | uneven_axis, house_total, stage_total |
| 304 | evand:adopt-2026-12-28-n295-304-evand:same | 0 | 0 | 13 / 40 / 12 / 20 / 19 -> 2 / 5 / 0 / 7 / 7 | 710 / 784 -> 844 / 846 | light_axis, uneven_axis, near_axis, classes, hues, house_total, stage_total |

2 counts chosen; 0 with no adoptable view (the JSON report gives each candidate's reasons).

```bash
python -m devtools.regularize_evand layer --run-dir /private/tmp/regularize-w6pr4/adopt-2026-12-28-n295-304-evand --repo-root ..
python -m devtools.regularize_evand layer --run-dir "$(mktemp -d)" --repo-root .. --grid-run /private/tmp/regularize-w6pr4/adopt-2026-12-28-n295-304-grid-deg05 --grid-counts 295
```
