# Issue #1314, a Lower Bound, Centre-Only Stability and a Near-Axis Restriction at 28 Squares (Stage 4 Blind Review, First Pass, 17 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-17-gold14526-1314-n28-lower-and-stability.md`](../../../../docs/project/reviews/review-2026-12-17-gold14526-1314-n28-lower-and-stability.md).

Subject: issue [#1314](https://github.com/jlevy/squares/issues/1314) by `Gold14526`,
which claims `s(28) > 57467/10000`, a centre-only stability estimate round Ellsworth's
packing with an escape barrier, and a restriction on packings with at least 25 parallel
tiles. It names one attachment, `squares28-574670.zip`, stated SHA-256
`02bf12510e78f57dc7f6cc74910b82fe274e68b2833615809c97be3d125986ad`.

**The attachment was not in hand.** The triage lane's one request for the link was
refused by the session's egress proxy with HTTP 403 (bead `think-785i`); this lane did
not try it. This packet holds no file, digest or receipt of the submission, and nothing
in it decides the lower bound or the stability estimate. `programs/issue-1314.json` and
`programs/issue-1314-comments.json` are the issue as read.

The near-axis claim is decided: the review proves it by hand. The programs here check
the arithmetic of that proof exactly and probe it numerically.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen | `b9cfd84883` | `frozen/plan-frozen-digests.txt` |
| Programs and their receipts frozen | `445bb75fb1` | `frozen/programs-frozen-digests.txt` |
| Findings frozen before the review prose | `4655f77d13` | `frozen/findings-frozen-digests.txt` |

Verify from this directory with `sha256sum -c frozen/<file>`.

The plan says plainly that this lane had worked out its proof of the near-axis claim
from the statement before the plan was frozen. `frozen/findings.txt` lists what was
decided, what was not, and two deviations: the search's first seeding was replaced, and
control K0b was written before its answer at two free squares was known.

## Programs

Neither reads anything of the submission.

- `programs/r1314_text.py` (standard library) decides in `Fraction` arithmetic: the
  issue's side, increase, pad and total mass against the record; the leaf counts of the
  checker table against full binary trees; the constants of the stability claim; the
  consequence of the near-axis claim at 73/5000 and 74/5000; the constants of the
  review's proof; and the parallel tiles and tilts of `W-known-best-n028`.
  `python3 r1314_text.py packing/witnesses/known-best/n-028.yaml out/text.json`.
- `programs/r1314_parallel_probe.py` (numpy, scipy; double precision; evidence only).
  `selftest` runs K0a and K0c. `local --d D...` samples the corner step of the proof:
  a tilted tile with its centre in the window the strip lemma gives, a parallel tile
  with its corner in the box, and whether any disjoint pair is separated only by an edge
  that does not face the tile; `--no-window` is the control. `search --free K` minimizes
  the side of a packing of 25 parallel and K free unit squares by SLSQP from seeded
  starts. `--out FILE` goes before the mode.

## Receipts

- `out/text.json`: every stated figure consistent; 73 is the largest numerator over 5000
  for the consequence at side 5.82445 and plain homothety gives 60; the standing packing
  has 16 parallel tiles and 12 at tilt 30.29 degrees.
- `out/probe-selftest.json`: K0a and K0c pass.
- `out/probe-local.json`: 8,000,000 poses at each of five values of the slack; no
  parallel tile separated only by a non-facing edge. `out/probe-local-control.json`:
  with the window dropped, 152,733 or more per tile.
- `out/probe-search-free1.json`, `out/probe-search-free2.json`: best side 5.707107 in
  both, which is `5 + 1/sqrt 2`.
- `out/probe-search-free3-seed*.json`: best side 5.942809041582 in each of three seeds
  of 400 starts, which is `5 + 2 sqrt 2 / 3`; no feasible end below `5 + 2/sqrt 5`.
  Each file keeps the best configuration found.

## For a Second Pass

Section 8 of `programs/plan.md`. In short: check the zip's digest; run the 1260 review's
clean-room `r1260_premises.py` and `r1260_cover.cpp` (in
`../gold14526-1260-review-2026-12-15/programs/`) on the new `lower/rectangles.txt` with
board `[-17/20000, 114917/20000]`; read the proofs before the programs and the programs
before any replay; then controls K1 to K9 of `programs/controls-plan.json`.
