# Issue #1402, Four Lower Bounds at 1012 to 1015 and a Uniform Comparison (Stage 4 Review, 23 December 2026)

Plan, program, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-23-tessera-1402-lower-bounds-1012-1015.md`](../../../../docs/project/reviews/review-2026-12-23-tessera-1402-lower-bounds-1012-1015.md).

Subject: [jlevy/squares#1402](https://github.com/jlevy/squares/issues/1402). Its material
is one GitHub attachment, `Tessera_Contraction_Proofs.zip` (stated SHA-256
`0fb6767b05113484fa4ed5aedcefc4a341cd2e86eba3517e73343259fe4fdb3c`). The session that
wrote this packet could not fetch it: one attempt, HTTP 403 from the session proxy, no
other route tried. **The packet holds nothing of the source and no file of it was read.**
It holds the issue as read (`programs/issue-as-read.json`) and what the results on `main`
decide about the issue's claims.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any checker was written | `827b89e3a6` | `frozen/plan-frozen-digests.txt` |
| The checker and its six receipts frozen | `85f8cfdcd0` | `frozen/checker-frozen-digests.txt` |
| Findings frozen before the review prose | with the review | `frozen/findings-frozen-digests.txt` |

The first two commits hold the packet under a directory named with 2026-12-24; it was
renamed to the UTC date on which the review was written, and no file changed in the move.
`frozen/findings.txt` lists the findings and the four deviations from the plan.

## Program

`programs/r1402_check.py` holds the contraction inequality as the review of issue 1379
states it (the input of `T-458` and `T-462`), in `Fraction` arithmetic, and does not
import the 1379 packet's program. Its subcommands:

- `standing`: what `main` holds at 1012 to 1015, the issue's comparison figures, the
  upper bounds and monotonicity.
- `reach`: the largest six-place side `main`'s inequality certifies at $k = 32$,
  $d = 9$ to $12$, and an exact proof by box subdivision that no admissible $(w, \beta)$
  certifies a side two units of the sixth place higher, or the claim.
- `derive`: the trapezoid integrals (SymPy) and the inset thresholds.
- `dominance`: the uniform comparison of $(w, \beta) = (8, 0.0061)$ with $(4, 0.0103)$, as
  polynomial inequalities in $k$ with exact real-root isolation, and by direct evaluation
  to $k = 400$.
- `bracket`: the reviewer's reading of two of the issue's three changes, and the ceiling
  with every rotation cost deleted. Floats; exploratory.
- `controls`: the positive and negative controls of `programs/controls-plan.json`.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$C` as
`../cyanseek-1379-review-2026-12-23`, and this directory as the working directory:

```bash
$PY -I programs/r1402_check.py derive out/derive.json
$PY -I programs/r1402_check.py reach $C/out/board-aggregates.json out/reach.json
$PY -I programs/r1402_check.py dominance $C/out/board-aggregates.json out/dominance.json
$PY -I programs/r1402_check.py bracket $C/out/board-aggregates.json out/bracket.json
$PY -I programs/r1402_check.py controls $C/out/board-aggregates.json \
    $C/programs/source-rows.json $C/out/witness.json $C/out/theorem.json \
    out/reach.json out/controls.json
```

`standing` also needs two files this packet does not keep: the output of
`python -m devtools.assemble_n1024_lower_bounds --json-out ASSEMBLE.json` run from
`packing/`, and `manifest.json` of the published partition
`corpus/n-325-1024/witnesses/v1` (SHA-256
`f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5`):

```bash
$PY -I programs/r1402_check.py standing $C/out/board-aggregates.json \
    ASSEMBLE.json MANIFEST.json out/standing.json
```

`reach` takes about 45 seconds and the others under 10 seconds each. Each exits 0 only
when every check passed and every control behaved as planned.

## Receipts

| File | Holds |
| --- | --- |
| `out/standing.json` | each result of `main` at the four counts, the exact gains, the issue's two `T-458` figures recomputed, the upper bounds |
| `out/reach.json` | the certified sides with their exact margins, and the exclusions |
| `out/derive.json` | the integrals of the trapezoid and the inset condition at six parameter triples |
| `out/dominance.json` | the four polynomials, their roots and Taylor coefficients, the direct evaluation, the statement in `T-462`'s form |
| `out/bracket.json` | the five float searches at each count |
| `out/controls.json` | controls P1 to P4 and N1 to N8, with N8 corrected as N8b |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
