# Regularization Runs for T-369 Adoption (Issue 1063, 7 December 2026)

This directory retains the settlement receipts for the mandatory strong-generator runs
on the 11 counts adopted under `T-369`
(`n = 105, 130, 156, 180, 182, 260, 270, 272, 299,
304, 307`, bead `think-3iqa`).

## Summary of Outcomes

- **10 of 11 counts regularized by strong generators** and admitted to the regularized
  drawing layer:
  - `105`: `regularize_grid_slack/3` at `1°`
    (`grid-slack-adopt-2026-12-07-n105-307-grid-1`)
  - `130`, `299`: `regularize_grid_slack/3` at `5°`
    (`grid-slack-adopt-2026-12-07-n105-307-grid-5`)
  - `156`, `182`, `260`, `270`, `272`: `regularize_grid_slack/3` at `0.5°`
    (`grid-slack-adopt-2026-12-07-n105-307-grid-0.5`)
  - `180`: `evand-regularize` same-side
    (`evand-regularize-adopt-2026-12-07-n105-307-evand`)
  - `307`: `regularize_grid_slack/3` at `5°` with
    `--contact-mode per-square --disjunctive-corners --from-current`
    (`grid-slack-adopt-2026-12-07-n307-grid-ps-dc`)
- **1 of 11 counts (`304`) settled `decided-no-better`** on the
  `regularize_axis_components/2` view:
  - `regularize_grid_slack/3` at `0.5°`, `1°`, and `5°` (plus a follow-up
    `--contact-mode per-square --disjunctive-corners` run) produced `no-view`
    (`anchored` / `anchored-tilted` penetrated 30 rows at this side; `witness-contacts`
    / `all-tight` exceeded the 60,000-bit elimination fill-in ceiling at pair
    `(164, 223)`).
  - `evand-regularize` solved to a same-side KKT view refused at row 7 (`refuse`).
  - The retained run blocks (`run.json`), driver receipt (`receipt.json`), and `n-304`
    reports (`n-304/report.json.gz`) are kept in this directory.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
