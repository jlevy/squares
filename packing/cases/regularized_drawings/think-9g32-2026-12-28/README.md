# Regularization Runs After the Adoption of Issues 1449 and 1443 (think-9g32, think-764l)

These are the strong generators’ runs on the witnesses that Wave 6 PR 4 adopted at 295
and 304 in the pass of 28 December 2026, under
[the house rule](../../../campaign/result-import.md#the-house-rule), on the accepted
Stage 4 reviews of 27 December 2026
([review-2026-12-27-de-winter-1449-n295-exact-sqrt2.md](../../../../docs/project/reviews/review-2026-12-27-de-winter-1449-n295-exact-sqrt2.md)
and
[review-2026-12-27-upper-bounds-1443-to-1474.md](../../../../docs/project/reviews/review-2026-12-27-upper-bounds-1443-to-1474.md)).

| n | House | Replaces | Adopted |
| ---: | --- | --- | --- |
| 295 | T-574 | T-370 (GeiserX / de Winter rational) | 28 December 2026 |
| 304 | T-575 | T-369 (de Winter rational GMP) | 28 December 2026 |

## How They Were Run

From `packing/`, after `adopt_houses`, `build_known_best_atlas --update --n 295 304`,
`regularize_axis_components --update-atlas --n 295 304`, and
`default_drawings --update`, with dot-free grid-slack run names (`deg05`, `deg1`,
`deg5`) matching the index schema:

```sh
P=adopt-2026-12-28-n295-304
python -m devtools.regularize_grid_slack --n 295 304 --run-dir $RUNS/$P-grid-deg05 --near-axis-degrees 0.5 --escalate
python -m devtools.regularize_grid_slack --n 295 304 --run-dir $RUNS/$P-grid-deg1 --near-axis-degrees 1 --escalate
python -m devtools.regularize_grid_slack --n 295 304 --run-dir $RUNS/$P-grid-deg5 --near-axis-degrees 5 --escalate
python -m devtools.regularize_evand run --run-dir $RUNS/$P-evand --n 295 304 --workers 2
python -m devtools.regularize_select --evand-run $RUNS/$P-evand \
  --grid-run $RUNS/$P-grid-deg05 $RUNS/$P-grid-deg1 $RUNS/$P-grid-deg5 --workers 2 \
  --output $RUNS/selection-$P.json --markdown $RUNS/selection-$P.md
```

Both `layer` commands printed by `regularize_select` were run, followed by
`render_regularized_atlas --update`, `default_drawings --update`,
`flip_regularization --update`, and `regularized_drawings`.

## What They Found

[selection-adopt-2026-12-28-n295-304.md](selection-adopt-2026-12-28-n295-304.md) holds
the selection table, and its gzipped JSON holds the full dual-route verification
report.

| n | View drawn | Goals before → after (`light / uneven / near-axis / classes / hues`) | Shared sides before → after (`house / stage`) | Evan Daniel’s driver |
| ---: | --- | --- | --- | --- |
| 295 | `grid-slack` half-degree (`grid-deg05`), row 10 | `2 / 7 / 0 / 2 / 2` → `2 / 5 / 0 / 2 / 2` | `927 / 927` → `975 / 975` | certified KKT solve over `Q(√2)` held at row 4 (`dilated-side`) |
| 304 | `evand` same-side view (`evand:same`), row 10 | `13 / 40 / 12 / 20 / 19` → `2 / 5 / 0 / 7 / 7` | `710 / 784` → `844 / 846` | certified KKT local minimum, same-side view admitted at row 10 (`0` row-3 candidates) |

## Retained Here

| Directory or file | What |
| --- | --- |
| `adopt-2026-12-28-n295-304-grid-deg05/`, `-grid-deg1/`, `-grid-deg5/` | each run’s `run.json` and per-count `n-{295,304}/report.json.gz` |
| `adopt-2026-12-28-n295-304-evand/` | `receipt.json` and per-count `n-{295,304}/report.json.gz` |
| `selection-adopt-2026-12-28-n295-304.json.gz`, `.md` | the selection report and summary table |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
