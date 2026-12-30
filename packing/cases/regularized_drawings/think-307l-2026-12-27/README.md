# Regularization Runs After the Adoption of Issue 1467 (think-307l)

These are the strong generators’ runs on the witness that the adoption of Ender Bailey’s
issue 1467 wrote at 72 in the pass of 27 December 2026, under
[the house rule](../../../campaign/result-import.md#the-house-rule), on the accepted
verdict of the stage 4 review of 27 December 2026
([review-2026-12-27-bailey-1467-n72-upper.md](../../../../docs/project/reviews/review-2026-12-27-bailey-1467-n72-upper.md)).

| n | House | Replaces | Adopted |
| ---: | --- | --- | --- |
| 72 | T-532 | the case record’s own house, the 9 × 9 grid | 27 December 2026 |

The house is the first packing of 72 squares below the grid on record, which the source
says it made by shrinking Joost de Winter’s packing of 90 (T-338). Whether it is a new
arrangement or one derived from the 90 is the owner’s question (Q2 of the review), and
these runs do not bear on it.

## How They Were Run

In the branch `lane-y-1227`, after `adopt_houses` had written the count, and after
`build_known_best_atlas --update`, `regularize_axis_components --update-atlas --n 72`
and `default_drawings --update`. From `packing/`, one process at a time, in the run
directories `adopt_houses` printed, the grid-slack directories named without a dot, as
at 90 and 110, since the index’s schema refuses one:

```sh
P=adopt-2026-12-27-n72
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg05 --near-axis-degrees 0.5 --escalate
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg1 --near-axis-degrees 1 --escalate
python -m devtools.regularize_grid_slack --n 72 --run-dir $RUNS/$P-grid-deg5 --near-axis-degrees 5 --escalate
python -m devtools.regularize_evand run --run-dir $RUNS/$P-evand --n 72 --workers 2
python -m devtools.regularize_select --evand-run $RUNS/$P-evand \
  --grid-run $RUNS/$P-grid-deg05 $RUNS/$P-grid-deg1 $RUNS/$P-grid-deg5 --workers 2 \
  --output $RUNS/$P-selection.json --markdown $RUNS/$P-selection.md
```

Then the one `layer` command the selection printed, for the half-degree grid-slack run,
and the guide’s render-and-record step.
The axis tool’s refresh drew its view of the new witness first, so the selection was
measured against a drawing of the new witness.

## What They Found

[selection-adopt-2026-12-27-n72.md](selection-adopt-2026-12-27-n72.md) is the
selection’s table, and its JSON beside it the full report.
The figures are light, uneven and near-axis squares, angle classes and hues, then full
shared sides (house and stage), against the axis tool’s view of the new witness:

| n | View drawn | Goals before → after | Shared sides before → after | Evan Daniel’s driver |
| ---: | --- | --- | --- | --- |
| 72 | grid-slack’s half-degree view, admitted at row 10 | 1, 3, 0, 7, 7 → 1, 2, 0, 7, 7 | 134, 138 → 134, 138 | certified KKT local minimum 3.684 × 10⁻¹⁴ below the side, held at row 3, registered as T-533 and adopted as the house on 28 December (think-vaoh) |

- **The views.** Grid-slack’s three runs each drew the same view, admitted at row 10,
  one to one with the witness (2 squares moved, the largest by 0.266), with one uneven
  square fewer than the axis tool’s view and no goal worse.
  The selection draws the half-degree run’s, first in preference order among the three.
  The driver’s same-side view, also admitted at row 10 by its run, ties the axis tool’s
  view on every goal, so it is no improvement and is not drawn.
- **The KKT solve.** The driver certified a KKT local minimum at side
  8.9995628635800099591… (the receipt’s `S_exact`), whose rational view, at side
  $1799912572716001991838837223701/(2 \times 10^{29})$, both exact routes accept.
  The view lies 3.684 × 10⁻¹⁴ below the certificate’s side, far beyond the certificate’s
  own contraction margin (6.281 × 10⁻⁴⁰, finding F5 of the review), and is held at row 3
  as a register candidate and not admitted.
  All three sides print 8.999562863581 at 12 places.
  Under the owner’s option D of 17 November 2026 (think-b0w5) it is a new result, a
  packing of 72 smaller than the house, not a restatement of it.
  These runs registered nothing; the registration followed the same day on think-vaoh,
  as T-533, crediting Ender Bailey’s packing as regularized by the project with Evan
  Daniel’s driver, and the house rule adopted it at 72 in place of T-532 on 28 December
  2026 ([its packet](../../register_candidates/think-vaoh-2026-12-27/README.md)). The
  view and the exact solve’s witness are retained beside the receipt (below).
- The record’s comparison with main (`default_drawings --compare` against
  `origin/main`’s record): the grid was regular as published, its house drawing (no
  uneven or near-axis square, 279 full shared sides); the new witness draws grid-slack’s
  half-degree view, admitted at row 10 (2 uneven squares, no near-axis square, 134 full
  shared sides). So 72 loses two drawing goals against the grid: uneven squares go from 0
  to 2, and full shared sides from 279 to 134. No strong view gave way, and every strong
  generator has run on the new witness, so no run is owed in this pull request; the
  drawing follow-up is think-6efc. It closes when 72’s default drawing meets those goals
  against the grid, or when an owner decision or a settlement says why it cannot.
  The registration of the smaller packing (T-533, think-vaoh) moved the house again in
  the adoption of 28 December 2026, and both strong generators decided that witness no
  better ([its runs](../think-vaoh-2026-12-27/README.md)), so grid-slack’s view drawn
  here lapsed with T-532’s witness.
- The flip record decides the new picture’s pose (`flip_regularization --n 72`): a
  mirror left-right, by quadrants.

## Retained Here

| Directory or file | What |
| --- | --- |
| `adopt-2026-12-27-n72-grid-deg05/`, `-grid-deg1/`, `-grid-deg5/` | each run’s block, `run.json`, summed from its report, and the report, `n-072/report.json.gz` |
| `adopt-2026-12-27-n72-evand/` | the driver’s `receipt.json` and its report, and the row 3 candidate: the solved view, `n-072/view-solved.yaml.gz`, and the exact solve’s witness, `n-072/solve/witness.exact.txt` |
| `selection-adopt-2026-12-27-n72.json.gz`, `.md` | the selection’s report and table |

The row 3 candidate’s two files are the run’s own, unchanged, kept for its registration
(think-vaoh, T-533, whose certificate is the run’s `regularize.cert`); they keep the
driver’s default witness id, `W-known-best-n072-regularized`, and a schema path that
resolves only inside a run directory (review C5 of #1475). The view is stored by
`gzip -9n`. Their SHA-256 digests, the view’s of its uncompressed bytes, are:

| File | SHA-256 |
| --- | --- |
| `n-072/view-solved.yaml` | `4105d2edc1cb18b84dc1ac3d1eca1e4efcfd68fbc8e25e47d02c815f2e01af75` |
| `n-072/solve/witness.exact.txt` | `ad581bb50eb2dc814e749a5c2c46662baf48a4038c1c1c04ff7f0fba0f5d4ab7` |

The receipt’s `solve_outputs` names the witness’s digest too, and that of the driver’s
input, `input.txt` (`69be4d01890773de1a0d52e582c1f8234c27cc1562e0f4aec7b4a8c63b74498f`),
which binds them to T-532’s witness.
To make them again, from `packing/`, while T-532 is the house witness at 72, into a run
directory `RUN` outside the checkout:

```sh
python -m devtools.regularize_evand run --run-dir RUN --n 72 --workers 2
```

It writes `RUN/n-072/view-solved.yaml` and `RUN/n-072/solve/witness.exact.txt`. Lane AB
of the pass (lane-ab-1227) ran it again on 27 December 2026 into an empty directory:
both files came out with these digests, and `input.txt`, `solve/witness.cert` and
`regularize.cert` as the lane’s run wrote them, in about 15 seconds wall.

The runs cost about 3.7 CPU-seconds for grid-slack’s three runs by their reports, 9.8
CPU-seconds for the driver by its receipt, and about 1.5 CPU-seconds for the selection:
under half a CPU-minute in all, against the runbook’s estimate of 5 to 25 CPU-minutes a
count.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
