# Regularization Settlement of Issue #1135 (`think-kfx0`, 2026-12-07)

This directory retains the regularization selection and per-count settlement evidence
for the 7 December 2026 adoption of Evan Daniel’s eight certificates of issue
[#1135](https://github.com/jlevy/squares/issues/1135) (`T-347` to `T-354` at
`n = 209, 229, 234, 240, 261, 271, 273, 308`).

## Outcomes

All four mandatory strong generator runs completed across all eight adopted witnesses
with zero timeouts:

- **`adopt-2026-12-07-n209-308-evand`** (`devtools.regularize_evand run`, 2 workers):
  admitted at `209` and `240` (row 10); refused at `234` (row 7, `stage_total` drops);
  sent to review at `271` and `273` (row 7, per-square regressions); `no-view` at `229`
  (timeout) and `261` (not jammed, non-KKT); `no-change` at `308` (row 10, rigid).
- **`adopt-2026-12-07-n209-308-grid-0.5`**, **`-grid-1`**, **`-grid-5`**
  (`devtools.regularize_grid_slack` at 0.5°, 1°, and 5°): admitted at `229`, `234`,
  `261`, `271`, and `273` (improving drawing regularity with zero contact drops); at
  `308`, all three thresholds produce a rigid same-side view with max move `2.47e-19`
  tying the house drawing on all seven goals.

`devtools.regularize_select` ([selection-n209-308.md](selection-n209-308.md),
[selection-n209-308.json](selection-n209-308.json)) admitted seven strong views:

- **Regularized by `evand-regularize`:** `209`, `240`.
- **Regularized by `regularize_grid_slack/2` (0.5°):** `229`, `234`, `261`, `271`,
  `273`.
- **Settled `decided-no-better`:** `308` (`T-354` is rigid and already `0` light, `0`
  uneven, `0` near-axis, `7` classes, `7` hues, `836` house / `836` stage full shared
  sides; every strong view ties on all seven goals, so the house drawing stays drawn).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
