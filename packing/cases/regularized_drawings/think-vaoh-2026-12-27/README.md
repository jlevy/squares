# Regularization Runs After the Adoption of T-533 at 72 (think-vaoh)

These are the strong generators’ runs on the witness that the adoption of T-533 writes
at 72, under [the house rule](../../../campaign/result-import.md#the-house-rule).
They ran on 27 December 2026 on the witness of an adoption drafted that day; the
adoption itself waited for 28 December 2026, since one day’s archive holds one prior
state a count, and was rebuilt then on `main`, where it writes the same witness byte for
byte (`packing/witnesses/known-best/n-072.yaml`, SHA-256
`19eb5fd5180fb6af0f71e6a5a22bdb84e70172c42b1f44da79b96b1f864ac0d8`), so the runs were
not repeated. T-533 is the project’s regularization of Ender Bailey’s packing (T-532),
the regularized view at the side of Evan Daniel’s certified KKT solve of T-532’s
witness, which the adoption runs of the same day held at row 3
([think-307l](../think-307l-2026-12-27/README.md)); it is retained and decided in
[its packet](../../register_candidates/think-vaoh-2026-12-27/README.md).

| n | House | Replaces | Adopted |
| ---: | --- | --- | --- |
| 72 | T-533 | T-532, Ender Bailey’s packing, the house since 27 December 2026 | 28 December 2026 |

## How They Were Run

In the branch `lane-ac-1227` on 27 December 2026, after `adopt_houses` had written the
count, and after `build_known_best_atlas --update`,
`regularize_axis_components --update-atlas --n 72` and `default_drawings --update`. From
`packing/`, one process at a time, in run directories no earlier run had named, since
T-532’s runs used the names `adopt_houses` printed for that day and the count:

```sh
P=adopt-2026-12-27-n72-t533
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg05 --near-axis-degrees 0.5 --escalate
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg1 --near-axis-degrees 1 --escalate
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg5 --near-axis-degrees 5 --escalate
python -m devtools.regularize_evand run --run-dir $RUNS/$P-evand --n 72 --workers 2
python -m devtools.regularize_select --evand-run $RUNS/$P-evand \
  --grid-run $RUNS/$P-grid-deg05 $RUNS/$P-grid-deg1 $RUNS/$P-grid-deg5 --workers 2 \
  --output $RUNS/$P-selection.json --markdown $RUNS/$P-selection.md
```

The selection printed no `layer` command, so the count is settled in
`default_drawings.SETTLED`, followed by the guide’s render-and-record step.

## What They Found

[selection-adopt-2026-12-27-n72-t533.md](selection-adopt-2026-12-27-n72-t533.md) is the
selection’s table, empty, and its JSON beside it gives each candidate’s reasons.
The figures are light, uneven and near-axis squares, angle classes and hues, then full
shared sides (house and stage):

| n | Drawn | Goals | Shared sides | Outcome |
| ---: | --- | --- | --- | --- |
| 72 | the house drawing | 1, 3, 0, 7, 7 | 134, 138 | decided no better |

- **The driver** solves the witness to its own KKT point again, at the same side, strict
  modulo 15 exact flat motions: its solved view is the witness’s pose (row 5, no
  change), and its same-side view changes nothing visible (row 10, no change).
  No view lies below the house, so nothing is held at row 3.
- **Grid-slack** draws the same view at 0.5, 1 and 5 degrees, one to one with the
  witness and moving no square beyond $10^{-19}$, and row 10 reports no change.
- So every view ties the house drawing on every goal of the improvement rule, and 72 is
  settled `decided-no-better` on T-533’s witness, its house drawing drawn.
- **Against the drawing it replaces** (`default_drawings --compare` against
  `origin/main`’s record at 06f89ccb1a, 28 December 2026): grid-slack’s half-degree view
  of T-532 (2 uneven squares, no near-axis square, 134 full shared sides) gives way to
  T-533’s house drawing (3 uneven, none near-axis, 134), worse by one uneven square.
  That view was drawn at T-532’s side, above the new house, so no selection can draw it
  again. Against the 9 × 9 grid that 72 drew before 27 December, regular as published (0
  uneven, 279 full shared sides), 72 now draws 3 uneven squares and 134 full shared
  sides. Every strong generator has run on the new witness, so no run is owed; the
  drawing follow-up is think-6efc.
- The flip record decides the picture’s pose (`flip_regularization --n 72`): the same
  turn and mirror as before, by quadrants, whose weights the new witness leaves
  unchanged.

## Retained Here

| Directory or file | What |
| --- | --- |
| `adopt-2026-12-27-n72-t533-grid-deg05/`, `-grid-deg1/`, `-grid-deg5/` | each run’s block, `run.json`, written by `regularize_grid_slack.run_block` from its report, and the report, `n-072/report.json.gz` |
| `adopt-2026-12-27-n72-t533-evand/` | the driver’s `receipt.json` and its report, `n-072/report.json.gz` |
| `selection-adopt-2026-12-27-n72-t533.json.gz`, `.md` | the selection’s report and table |

The runs cost about 5.4 CPU-seconds for grid-slack’s three runs by their reports, 12.1
CPU-seconds for the driver by its receipt, and about 1.9 CPU-seconds for the selection:
under half a CPU-minute in all.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
