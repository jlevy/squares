# Issue #1286, a Lower Bound s(38) > 6.580002039 (Stage 4 Blind Review, 16 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-16-gold14526-1286-n38-lower.md`](../../../../docs/project/reviews/review-2026-12-16-gold14526-1286-n38-lower.md).

Subject: the two lower bounds on $s(38)$ of issue
[#1286](https://github.com/jlevy/squares/issues/1286), at board side
$329000101/50000000$ over the field `fields/38.json.gz` of
`attachments/SquarePacking-LowerBounds.zip` in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/284c9ff0e939c6b0ef180048f1b8eb0e6d02d604)
at commit `284c9ff0e939c6b0ef180048f1b8eb0e6d02d604`. The issue’s own archive and PDF
were not obtained: the session’s proxy answered HTTP 403 to both attachment links.
Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the upstream files: each one read or run is pinned by SHA-256
in `out/custody.json`. `programs/issue-1286.json` is the issue as read, and
`programs/issue-1286-comments.json` its comments, of which there were none.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any download | `08c1cb7fab` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and self-test receipts frozen before any download | `82b05374f4` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `9f93f616e3` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists what did not go to plan.
Two programs, `r1286_upstream_tree.py` and `r1286_extra_controls.py`, were written after
the checker freeze and after upstream’s code was read; their digests are in the findings
freeze.

## Programs

- `programs/r1286_field.py` loads a field into exact `Fraction` rectangles, expands the
  eight images, and decides the premises: row and rectangle counts, total mass below
  $n$, containment in the frame, symmetry.
- `programs/r1286_axis.py` decides, exactly, that every axis-parallel square of a given
  half-width with centre in a given box captures at least one, by evaluating every
  vertex of the arrangement on which the capture is bilinear.
  From that it decides the band of $t = \tan(\theta/2)$ near zero, for the unit square
  and for the square of side $1 - 2^{-28}$, and runs controls `K1` to `K4`, `K6` and
  `K7`. Its docstring derives the binary64 error bound it uses.
- `programs/r1286_shrink.py` evaluates the shrinking lemma’s bound with $\sqrt 2$
  bracketed above, and tests the lemma’s containment step on random rational poses.
- `programs/r1286_probe.py` computes exact captures of rotated squares by `Fraction`
  clipping. It samples; it decides nothing about the whole board.
- `programs/r1286_decide.py` drives the first-party decider of the
  [#1246 packet](../de-winter-1246-review-2026-12-14/README.md), unchanged and checked
  by digest, on the part of the board above the band.
- `programs/r1286_selftest.py` runs the synthetic self-tests `K0a` to `K0f`.
- `programs/r1286_upstream_tree.py` (after the freeze) writes upstream’s inputs for a
  board side with upstream’s own `extension.py` and `geometry.py`, compiles upstream’s
  `coverage.cpp`, optionally with the cap reduced by a number of lattice units, and runs
  it on each root at depths 5 to 8. `--drop-zero-leaf` unlinks the one depth-8 leaf at
  zero from root 0.
- `programs/r1286_extra_controls.py` (after the freeze) runs control `K7b`.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and controls.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$ZIP` the upstream archive, `$UP` its
extracted directory `SquarePacking-LowerBounds/`, and `$L` as `329000101/50000000`:

```bash
"$PY" -I programs/r1286_selftest.py "$OUT/selftest.json"

"$PY" -I programs/r1286_axis.py --zip "$ZIP" \
  --member SquarePacking-LowerBounds/fields/38.json.gz --side "$L" --out "$OUT/axis-band.json"
"$PY" -I programs/r1286_shrink.py --out "$OUT/shrink.json"
"$PY" -I programs/r1286_probe.py --zip "$ZIP" \
  --member SquarePacking-LowerBounds/fields/38.json.gz --side "$L" --out "$OUT/probe.json"
"$PY" -I programs/r1286_extra_controls.py --zip "$ZIP" \
  --member SquarePacking-LowerBounds/fields/38.json.gz --side "$L" --out "$OUT/extra-controls.json"

# upstream's kernel, offline and without the session's environment
env -i PATH=/usr/bin:/bin HOME="$TMPDIR" unshare -n -r "$PY" -I programs/r1286_upstream_tree.py \
  --upstream "$UP" --work "$TMPDIR/ut-unit" --side "$L" --drop-zero-leaf --sanitize \
  --out "$OUT/upstream-unit.json"
env -i PATH=/usr/bin:/bin HOME="$TMPDIR" unshare -n -r "$PY" -I programs/r1286_upstream_tree.py \
  --upstream "$UP" --work "$TMPDIR/ut-tight" --side "$L" --drop-zero-leaf --sanitize --tight \
  --out "$OUT/upstream-tight.json"

# the first-party decider of the 1246 packet, above the band
"$PY" -I programs/r1286_decide.py --packet-1246 ../de-winter-1246-review-2026-12-14 \
  --zip "$ZIP" --member SquarePacking-LowerBounds/fields/38.json.gz --side "$L" \
  --mode unit --build-dir "$TMPDIR/build" --out "$OUT/decider-unit.json"
```

The kernel controls are the same runner with `--mass-factor 99/100`, with another
`--side`, without `--drop-zero-leaf`, or with `--tight --cap-reduction N`, on the roots
`--roots` names.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | The two refused downloads; byte length, blob and SHA-256 of the upstream archive; SHA-256 of each member read or run |
| `selftest.json` | `K0a`-`K0f` pass; worst binary64 error over all vertices of 12 random fields $1.05 \times 10^{-14}$ |
| `selftest-decider-driver.json` | `K0g`: the decider driver on a synthetic field decides, and does not decide, as expected |
| `axis-band.json` | Premises hold; at $t = 0$ the exact least capture is $1 + 3.8535 \times 10^{-5}$ (unit) and $1 + 3.7131 \times 10^{-5}$ (shrunk); band $[0, 4 \times 10^{-7}]$ `PASS` for both; `K1`, `K2`, `K6` refused; `K3` measured; `K4` refused by the premises; `K7` vacuous |
| `shrink.json` | Proved side above $6.580002039244$; the issue’s value below it by $2.44 \times 10^{-10}$; 20,000 containment trials without a violation |
| `probe.json` | 258 exact rotated poses of the shrunk square, none below one |
| `extra-controls.json` | `K7b` refused, exact least $0.775$; no row within $0.423$ of the frame boundary |
| `upstream-unit.json` | `coverage.cpp` unmodified, UBSan: 84 of 84 roots, 2,754,417 nodes, 1,492,864 leaves, least numerator `281474976916303` |
| `upstream-tight.json` | `coverage.cpp` with the cap reduced by 2 units, UBSan: 84 of 84 roots, the same counts at every root |
| `upstream-controls.json` | `K8a`-`K8e`: scaled masses, a larger side, the zero leaf kept, and caps reduced by 3, 4 and $2^{20}$ units do not pass; a cap reduced by 2 passes |
| `decider-1246-unit.json` | The first-party decider above the band: `UNDECIDED` at the 30-minute cap |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
