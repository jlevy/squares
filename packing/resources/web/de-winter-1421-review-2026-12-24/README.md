# Issue #1421, Seven Lower Bounds Between 775 and 1015 by Strip Contraction (Stage 4 Review, 24 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-24-de-winter-1421-lower-bounds-seven-counts.md`](../../../../docs/project/reviews/review-2026-12-24-de-winter-1421-lower-bounds-seven-counts.md).

Subject: [jlevy/squares#1421](https://github.com/jlevy/squares/issues/1421). Its material
is the folder `seven_lower_bounds_dec24` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/2236f8f613735057a82aeb81a700e8d48ab3f61f/seven_lower_bounds_dec24)
at commit `2236f8f613735057a82aeb81a700e8d48ab3f61f` (MIT).
**The packet keeps no file of the source.** It keeps the issue as read, the reviewer's
programs and their receipts, the seven parameter rows of `strip/cases.tsv` inside
`programs/r1421_check.py`, and the 208 integers of the list `prices` of `strip/turn.py`
(`programs/prices-as-read.json`).

Every bound of the issue is conditional on the covering inequality of issue 1399 for
$k \ge 26$, which this packet uses and does not re-audit.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, blind derivation, controls and issue text frozen before the source was cloned | `ee4b8bf2d2` | `frozen/plan-frozen-digests.txt` |
| Clean-room checkers and their receipts frozen before any program of the source was opened | `60edd8376f` | `frozen/checker-frozen-digests.txt` |
| Custody, the source's programs run, the findings, frozen before the review prose | `dce7608232` | `frozen/findings-frozen-digests.txt` |

Before the second freeze the lane had read, of the source: `README.md`, `SHA256SUMS`,
`Verify.cmd`, `strip/cases.tsv`, `strip/Strip-Contraction.tex`, and the table as data.
Every other file had been hashed, not read. The list `prices` was taken out of
`strip/turn.py` by pattern, without the rest of that file being read.

## Programs

| Program | Does |
| --- | --- |
| `programs/r1421_blind.py` | the blind stage: what `main` holds at the seven counts, what `main`'s contraction inequality reaches there, the reviewer's own centre-only stretch, the ceiling, the general bounds against `T-462` |
| `programs/r1421_check.py` | the clean-room recomputation, in six modes (below); exact `Fraction` or integer arithmetic except where a mode says float |
| `programs/r1421_tiles.py` | the sampling test of the wall lemma and of containment, with the planted-measure control |
| `programs/r1421_custody.sh` | custody facts from Git objects |
| `programs/r1421_slabs.py` | a diagnostic of the tile test's own approximation, written after the source's programs were read |

`r1421_check.py` and `r1421_tiles.py` read asa.jp's table with the clean-room reader of
the 1399 packet, `../asa-1399-review-2026-12-23/programs/r1399_measure.py`, in place.
`r1421_blind.py` imports the 1402 packet's `r1402_check.py`.

The modes of `r1421_check.py`:

- `table`: the mass deficit at sides 28 to 32, the centre, the note's strip measure
  $\eta$ and $R_0$, and $\nu \le \mu$ on all four strips.
- `bounds`: hypotheses (1) and criterion (2) of the note at the seven parameter rows,
  with controls N1 to N3.
- `reach`: a float search for the largest side the criterion certifies, then an exact
  certificate at six places.
- `general`: the two general bounds, by the note's affine inequality and by direct
  evaluation at every pair to $k = 400$; control N4.
- `guards`: the two projection guards, by the reviewer's own intervals.
- `prices`: the integral of the envelope of the cost table, and a float sample of the
  cost inequality.

## How to Run

With `$PY` as `packing/.venv/bin/python3 -I -B`, `$A` as
`../asa-1399-review-2026-12-23/programs`, `$T` as `certificates/cover_c8.txt` written
out of the source's Git objects (SHA-256
`53ee92fa5f79652052f2798d2f90ecc67f8d60701cf9f74be3d6655220ee8ff7`), and this directory
as the working directory:

```bash
for mode in table bounds reach general guards prices; do
  $PY programs/r1421_check.py $mode $A $T programs/prices-as-read.json out/$mode.json
done
$PY programs/r1421_tiles.py $A programs/r1421_check.py $T programs/prices-as-read.json out/tiles.json 1.0
$PY programs/r1421_slabs.py $A programs/r1421_tiles.py programs/r1421_check.py $T out/tiles.json out/slabs.json
programs/r1421_custody.sh SOURCE_CLONE ASA_CLONE > out/custody.txt
```

The six modes take under 10 CPU-seconds each, the tile test 145 CPU-seconds on one core.
`r1421_blind.py` also needs two files this packet does not keep: the output of
`python -m devtools.assemble_n1024_lower_bounds --json-out ASSEMBLE.json` run from
`packing/`, and `manifest.json` of the published partition
`corpus/n-325-1024/witnesses/v1` (SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`):

```bash
$PY programs/r1421_blind.py ../cyanseek-1379-review-2026-12-23/out/board-aggregates.json \
    ../tessera-1402-review-2026-12-23/programs ASSEMBLE.json MANIFEST.json out/blind.json
```

## Receipts

| File | Holds |
| --- | --- |
| `out/blind.json` | the blind stage, per count |
| `out/custody.txt` | commit, trees, digests, the 36 lines of `SHA256SUMS`, blob identity with asa.jp's pin |
| `out/table.json` | deficit, centre, $\eta$, $R_0$, $\nu \le \mu$ at sides 28 to 32 |
| `out/bounds.json` | the seven margins and sides, controls N1 to N3, three sensitivities |
| `out/reach.json` | the largest certified six-place side per count |
| `out/general.json` | the affine inequality, 26,294 pairs, control N4 |
| `out/guards.json` | upper bounds of the two guard expressions |
| `out/prices.json` | the envelope integral; per bin, the price and the largest sampled value |
| `out/tiles.json` | per count: tiles by kind with least slacks, descents, inequality (7), containment; control N5 |
| `out/slabs.json` | the tile test's negative slacks against the number of slabs |
| `out/source-runs.txt` | the source's five programs as run here, and three planted errors (N6) |

`programs/plan.md` is the frozen plan, `programs/blind-derivation.md` the reviewer's own
derivation before the source was seen, `programs/controls-plan.json` the controls, and
`frozen/findings.txt` the findings.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
