# Predeclared Controls for Issue 1063 Clean-Room Verification

Every control below was written into `frozen/verify.py.txt` before execution (`sha256`
`03b1a0ad461889b072b831b654ae4835e3024911ec93d4985fda17d65710a63b`).

## Synthetic Unit Controls (`eps = 10^-80`)

1. `synthetic_axis_touching_zero`: two axis-aligned unit squares sharing an edge in
   `[0, 2] x [0, 2]`. Expected: accepted, `min_wall_clearance = 0`, `min_sat_gap = 0`.
2. `synthetic_axis_inward_1e-80`: second square shifted inward by `10^-80`. Expected:
   refused (`["overlap"]`), `min_sat_gap = -1/10^80`.
3. `synthetic_axis_outward_1e-80`: second square shifted outward by `10^-80` in side
   `2 + 10^-80`. Expected: accepted, `min_wall_clearance = 0`.
4. `synthetic_rotated_touching_and_inward_1e-80`: two unit squares with half-angle
   tangent `t = 1/3` (exact rotation `(4/5, 3/5)`) placed at exact edge contact and
   shifted inward by `10^-80` along `(4/5, 3/5)`. Expected: accepted at `gap = 0`,
   refused (`["overlap"]`) at `gap = -1/10^80`.

## Per-Count Sharp and Gross Controls (`eps = 10^-30`, all 13 counts)

For every count `n` in `{105, 127, 130, 156, 180, 182, 260, 270, 272, 299, 304, 307, 308}`:

1. `side_shrink_past_wall_contact`: reduce the container side by `min_wall + 10^-30`.
   Expected: refused with `["container"]` and exact `min_wall_clearance = -1/10^30`.
2. `square_push_past_wall_contact`: translate the binding wall-contact square outward
   past its binding wall by `min_wall + 10^-30`. Expected: refused with `"container"`
   and exact `min_wall_clearance = -1/10^30`.
3. `tightest_pair_closed_past_contact`: translate the first square of the tightest
   (touching) pair toward its partner along the exact unit separating normal by
   `gap + 10^-30`. Expected: refused with `"overlap"` and exact post-shift pair gap
   `-1/10^30`.
4. `square_enlarged_past_pair_contact`: grow the half-edge of one square in the tightest
   pair from `1/2` to `1/2 + 10^-30`. Expected: refused with both `"shape"` and
   `"overlap"`, with post-shift pair gap at most `-1/10^30`.
5. `duplicate_square`: copy square 0 onto square 1. Expected: refused with `"overlap"`
   and `min_sat_gap = -1`.
6. `outside_container`: translate square 0 to `(S + 1, cy)`. Expected: refused with
   `"container"`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
