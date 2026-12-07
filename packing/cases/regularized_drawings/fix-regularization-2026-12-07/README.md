# Regularization Bug-Fix Pass (2026-12-07)

Re-regularization pass using `regularize_grid_slack/3` (exact separating-axis normal
selection in `regularize_same_side.tight_rows`, both-anchored pair filtering in
`regularize_grid_slack.settle_variant`, exact non-axis snapping in `choose_snaps`,
high-precision anchored-first re-solve ordering, and near-axis straightening credit in
`improvement_rule.compare`).

## Admitted Views

Six severe counts were regularized at their exact witness sides `s_W` and admitted to
the regularized atlas layer (`packing/atlas/known-best/regularized/`):

- `n = 109` (`fix-2026-12-07-deg0p5`): uneven `4 -> 0`, near-axis `4 -> 0`, classes
  `11 -> 7`, hues `11 -> 7`, house sides `204 -> 216`.
- `n = 232` (`fix-2026-12-07-deg0p5`): uneven `112 -> 24`, near-axis `20 -> 0`, light
  `34 -> 4`, classes `50 -> 34`, house/stage sides `377/601 -> 602/614` (`0` slack, `0`
  misaligned, `0` near-miss).
- `n = 259` (`fix-2026-12-07-deg0p5`): uneven `65 -> 0`, near-axis `22 -> 0`, light
  `19 -> 1`, classes `57 -> 35`, house/stage sides `551/727 -> 751/767` (replaces
  `regularize_local_stencil/2`).
- `n = 264` (`fix-2026-12-07-deg1`): uneven `139 -> 28`, near-axis `4 -> 0`, light
  `32 -> 6`, classes `30 -> 25`, house/stage sides `514/621 -> 707/743`.
- `n = 293` (`fix-2026-12-07-deg0p5`): near-axis `2 -> 0`, classes `13 -> 11`, hues
  `13 -> 11` (unblocked by near-axis straightening credit).
- `n = 306` (`fix-2026-12-07-deg5`): house/stage sides `758/780 -> 766/784`.

## Category B / Bug 3 Follow-Up Pass

Added Policy Row 7 per-square contact retention (`--contact-mode per-square`), two-axis
disjunctive corner separation (`--disjunctive-corners`), trust-scaled L1 move bounds
(`move_bound_for(trust)`), and same-side current-view warm-start (`--from-current`) to
`regularize_grid_slack/3`. Four additional exact-verified, Row-10-admitted views were
admitted (promoting `n = 176` and `n = 307` from `decided-no-better` to `regularized`):

- `n = 176` (`bug3-2026-12-07-persq`): uneven `8 -> 4`, light `4 -> 2`, house/stage
  sides `403/425 -> 419/439` (`decided-no-better -> regularized`).
- `n = 239` (`bug3-2026-12-07-disj`): light `7 -> 6`, house/stage sides
  `603/623 -> 607/625`.
- `n = 295` (`bug3-2026-12-07-persq`): uneven `11 -> 4`, light `5 -> 1`, house/stage
  sides `815/897 -> 825/907`.
- `n = 307` (`bug3-2026-12-07-fromcur`): uneven `19 -> 12`, near-axis `2 -> 0`, light
  `5 -> 4`, classes `27 -> 25`, house/stage sides `709/791 -> 749/805`
  (`decided-no-better -> regularized`).

## Settled Count Retained Here (`n = 305`)

Previously all four settlement runs on `n = 305` timed out (`think-huum-2026-11-23`).
With `regularize_grid_slack/3`, all three thresholds (`0.5`, `1.0`, `5.0` degrees)
completed cleanly in 69–93 s (`row 10 no-change`, exact tie on every goal against the
house drawing; 178 sub-float64-underflow squares straightened to exact `(1, 0)`).
`evand-regularize` still timed out at 180 s (`fix-2026-12-07-n305-evand/receipt.json`).
The completed grid-slack runs decide `n = 305` as `decided-no-better` without relying on
timed-out grid-slack runs.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
