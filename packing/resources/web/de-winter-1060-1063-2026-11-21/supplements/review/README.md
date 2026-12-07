# Review Packet for Issue 1063: Clean-Room Verification of All 13 Rational Enclosures

**Finite feasibility passes for all 13 enclosures.** The clean-room standard-library
Python 3.14.7 verifier independently checked all 13 retained rational enclosures from
[issue 1063](https://github.com/jlevy/squares/issues/1063) (`n = 105, 127, 130, 156, 180,
182, 260, 270, 272, 299, 304, 307, 308`):

- 2,900 unit squares constructed in exact `Fraction` arithmetic from centers and
  half-angle tangents (`c^2 + s^2 = 1`, `u . v = 0`), with no floating-point conversion.
- 46,400 exact vertex-wall inequalities in `[0, S] x [0, S]`, all passing with exact
  minimum wall clearance `0` at every count.
- 358,214 unordered square pairs across the 13 packings: 354,300 decided by strict
  axis-aligned bounding-box separation and 3,914 decided by complete four-edge-normal
  separating-axis projection. Each enclosure has exactly one touching pair (`gap = 0`)
  and zero overlapping pairs.
- Every candidate's SHA-256 and byte length matches `acquisition.json`, its embedded
  `input_sha256` matches the retained `input.json.gz`, its exact side is strictly below
  the input side, and its 12-place upward decimal ceiling matches the input ceiling.
- All 78 per-count sharp and gross controls (6 per count at `eps = 10^-30`) and all 4
  synthetic controls (`eps = 10^-80`) returned their expected verdicts and exact margins.

The frozen source [`frozen/verify.py.txt`](frozen/verify.py.txt) (`sha256`
`03b1a0ad461889b072b831b654ae4835e3024911ec93d4985fda17d65710a63b`, recorded in
[`frozen/freeze.json`](frozen/freeze.json)) completed all 13 counts and 82 controls in
137.24 wall seconds under Python 3.14.7 with `-I -B` (isolated mode, zero `sqpack`,
`devtools`, or producer imports). The full mathematical receipt is
[`results/independent-feasibility.json`](results/independent-feasibility.json).

## Replay

From `packing/resources/web/de-winter-1060-1063-2026-11-21/`, with the project
Python 3.14.7 interpreter:

```bash
python3 -I -B supplements/review/tools/verify.py.txt . /path/to/external/replay.json
```

See [`controls.md`](controls.md) for the predeclared control specification and
[`docs/project/reviews/review-2026-12-07-de-winter-1063-enclosures.md`](../../../../../../docs/project/reviews/review-2026-12-07-de-winter-1063-enclosures.md)
for the complete Stage 4 review report, including the exact rational comparison against
current houses (notably `T-341` at `n = 127`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
