# Stage 4 Review of #1113’s 6,257: Programs, Frozen Files and Receipts

This directory keeps the programs and receipts of lane r1113’s stage 4 review of
Alexander Urim’s packing of 6,257 unit squares in side
$80762438441087814445293794/1015177724318994542508641$, issue
[#1113](https://github.com/jlevy/squares/issues/1113):
[`docs/project/reviews/review-2026-12-02-urim-1113-n6257.md`](../../../../docs/project/reviews/review-2026-12-02-urim-1113-n6257.md).

The source is the issue’s body, which carries a generator and two checkers inline; there
is no certificate file. Nothing of the source is retained here: this directory is
review-only, and retaining the source is the import lane’s. The review pins it by
digest:

| Item | SHA-256 |
| --- | --- |
| the issue’s body, as the REST API returned it at 05:17:39Z on 2 December 2026 | `9f568c6fed93b65b57cf82b7dba8c301f5d1fef6ac1462f9b6ee1524b31903b8` |
| `generate.py`, its first fenced block | `7576a754b36e1dafac82c669d7917cc0ddcdefa134929b42c1ae4efc15460c44` |
| `6257.cert`, the file `generate.py` writes, 428,713 bytes | `f8ac0db13f7e767dd3ffcf104c10a76ff569b6625ec92d25d55da64cf277ea50` |

The last is the digest the issue states. `frozen/findings-frozen-digests.txt` lists the
rest: the two checkers, and the comparison data read from two sources this repository
does not keep in Git.

The review is not blind to the source’s programs: the issue’s body printed them before
the plan was written. The review’s Scope section says what the order of the freezes
still gives.

## Layout

- `programs/`: the review’s programs and the controls plan.
- `frozen/`: the plan’s digest, the checker’s digests, the findings’ digests and the
  frozen review text.
- `out/`: the receipts.

## Programs

Every program is lane r1113’s own. The first eight are the checker, written from the
plan and frozen before the certificate was written out; they import Python’s standard
library and nothing else. Their author had read the source’s programs in the issue’s
body, so the checker is independently implemented and not clean-room in the strict
sense. Each was run with CPython 3.14.7 (the project interpreter) as
`python -I -B` under `nice -n 19`; an entry point puts its own directory on the module
path, since `-I` leaves it off.

| Program | Decides | Reads | Writes |
| --- | --- | --- | --- |
| `r1113_reader.py` | the reading: comments, `n S`, rows `x y t`, every scalar `p` or `p/q` in ASCII digits; the direction $(c, s)$ of a tilt; canonical form recorded | a certificate file | nothing (a module) |
| `r1113_geometry.py` | wall clearances by half-extents; method A, pair margins by separating axes on centres; method B, the hull of the intersection’s candidate points, with a witness; the grid filter, every pair with $d^2 \le 2$ | rationals from the reader | nothing (a module) |
| `r1113_exhaustive.py` | route E: every pair by separating axes in integers over common denominators, no filter, on at most two worker processes | rationals from the reader | nothing (a module) |
| `r1113_decide.py` | one packing: walls, route G by A and B, route E, and their agreement | the side and the squares | nothing (a module) |
| `r1113_check.py` | a certificate file, with the count, side and digest a claim states beside it | a certificate file | `out/check-n6257.json`, `out/check-de-winter-1019-n6257.json` |
| `r1113_selftest.py` | the reader, both methods, both routes and the decision against 389 checks with hand-derived answers and random packings | nothing | `out/selftest.json` |
| `r1113_controls.py` | the 31 controls of the plan | the certificate, the plan | `out/controls-n6257.json` |
| `r1113_synthetic.py` | nothing: a 14-square certificate with hand-placed contacts, for running the controls before the freeze | nothing | a scratch file |
| `r1113_describe.py` | nothing: a certificate read as a two-band L packing, in the terms of the filled-end lemma (after the checker’s freeze) | a certificate file, $K$, $b_V$, $b_H$ | `out/describe-n6257.json`, `out/describe-de-winter-1019-n6257.json` |
| `r1113_boxes.py` | nothing: the pairs whose bounding boxes overlap in their interiors, a count the issue states (after the checker’s freeze) | the certificate | `out/boxes-n6257.json` |
| `r1113_expand_row.py` | nothing: the row at 6,257 of #1019’s `bands/bounds.csv` written out as a certificate, from the row format and the source’s `bands/verify_refined.py` read as a specification (after the checker’s freeze) | the table | a scratch file |
| `r1113_compare.py` | arithmetic only: the stated bounds at 6,257 and their closure under deletion, upright borders and tilings (after the checker’s freeze) | Karimi’s and Couzo’s tables on `main`; de Winter’s and Polkovskyi’s at their pins | `out/comparison-n6257.json` |
| `r1113_limit.py` | nothing: the largest tilt at which the top band’s arrangement fits, by bisection on exact rationals (after the checker’s freeze) | nothing | `out/limit-top-band.json` |
| `r1113_maintained.py` | nothing of its own: the certificate through `devtools.filled_end_checker` and the two maintained exact routes (after the findings’ freeze); the one program that imports this repository | the certificate, `out/describe-n6257.json` | `out/maintained-filled-end.json` |

`programs/controls-plan.json` is the plan, written and hashed before any program
existed; its outcomes are rules over the certificate’s exact facts.

From `packing/` of this repository, with `B` the issue’s body saved as fetched, `G` its
first fenced block saved as `generate.py`, `W` a scratch directory, `D` de Winter’s
`above1000/` at `cc20a26`, `M` Polkovskyi’s `certified_bounds.json` at `17cc220`, and
`R` this directory:

```bash
PY="nice -n 19 .venv/bin/python3 -I -B"
SIDE=80762438441087814445293794/1015177724318994542508641
SHA=f8ac0db13f7e767dd3ffcf104c10a76ff569b6625ec92d25d55da64cf277ea50
$PY $R/programs/r1113_selftest.py $R/out/selftest.json
# the source's generator, run once, from an empty directory, after the checker's freeze
$PY $G $W/6257.cert
$PY $R/programs/r1113_check.py $W/6257.cert 6257 $SIDE $SHA $R/out/check-n6257.json
$PY $R/programs/r1113_controls.py $W/6257.cert $R/programs/controls-plan.json 6257 \
  $SIDE $SHA $R/out/controls-n6257.json
$PY $R/programs/r1113_describe.py $W/6257.cert 80 23 9 $R/out/describe-n6257.json
$PY $R/programs/r1113_boxes.py $W/6257.cert $R/out/boxes-n6257.json
# issue 1019's row at 6257
$PY $R/programs/r1113_expand_row.py $D/bands/bounds.csv 6257 $W/dw6257.cert
$PY $R/programs/r1113_check.py $W/dw6257.cert 6257 \
  522629189907921681355726622/6569409268969785183156881 - \
  $R/out/check-de-winter-1019-n6257.json
$PY $R/programs/r1113_describe.py $W/dw6257.cert 80 23 9 \
  $R/out/describe-de-winter-1019-n6257.json
$PY $R/programs/r1113_compare.py 6257 $SIDE resources/web $D $M \
  $R/out/comparison-n6257.json
$PY $R/programs/r1113_limit.py $R/out/limit-top-band.json
# after the findings' freeze; imports devtools, so the project environment
PYTHONPATH=. uv run --frozen --all-extras --group dev python \
  $R/programs/r1113_maintained.py $W/6257.cert $R/out/describe-n6257.json \
  $R/out/maintained-filled-end.json
```

What they printed:

| Program | Printed | CPU |
| --- | --- | ---: |
| `r1113_selftest.py` | `PASSED 389 of 389` | 11 s |
| `r1113_check.py`, the certificate | `ACCEPT 6257 squares, side 79.554974962896458908822795521521, 22350 candidates, 22229 touching, 0 overlapping, 0 wall crossings, 0 problems` | 11 s of wall time on two workers |
| `r1113_controls.py` | each control `as stated`, then `EVERY_CONTROL_AS_STATED 31 of 31` | 60 s |
| `r1113_describe.py`, the certificate | a two-band packing as read; the end layers the lemma’s most | 1 s |
| `r1113_boxes.py` | 5,912 pairs: 17 upright with tilted, 5,895 tilted with tilted | 1 s |
| `r1113_expand_row.py` | `wrote 6257 of 6257 squares, side 79.55497496198473189586; slack V 7.246213e-4, H 0` | 1 s |
| `r1113_check.py`, #1019’s row | `ACCEPT 6257 squares, side 79.554974961984731895862935100689, 22364 candidates, 22241 touching, 0 overlapping, 0 wall crossings, 0 problems` | 11 s of wall time on two workers |
| `r1113_compare.py` | each source’s side at 6,257 and the closures | 1 s |
| `r1113_limit.py` | the bracket of the top band’s limit | 1 s |
| `r1113_maintained.py` | lemma `decided`; `18 of 18` controls refused; the written-out packing the certificate’s squares in order; both routes verified | 80 s |

The check receipts’ `cpu_seconds` leave out route E’s two worker processes, which a fork
server starts; the wall time bounds them.

`r1113_expand_row.py`’s file for #1019’s row (435,493 bytes, SHA-256 `b6ce45cd…3d25`) is
not retained; the program remakes it from the table.

## The Freezes

- `frozen/plan-frozen-digests.txt`, written at 05:06:22Z on 2 December 2026 and pushed
  (commit `9e47c60`), before any program of this lane existed: the plan’s digest, and
  what had been read.
- `frozen/checker-frozen-digests.txt`, written at 05:17:12Z and pushed (commit
  `ab8ba14`), before the source’s programs were saved to a file (05:17:40Z) and before
  the generator ran (05:17:56Z): the eight programs’ and the plan’s digests and the
  self-test receipt’s, and the mutations tried.
- `frozen/findings-frozen-digests.txt`, written at 05:35:25Z and pushed (commit
  `e8607d2`): the frozen review text, the five programs written after the checker’s
  freeze, the eight receipts the text cites, and the digests of the source and of the
  comparison data.
- `frozen/review-2026-12-02-urim-1113-n6257.frozen.md`: the review as it stood at the
  third freeze.

To check them, from this directory: `sha256sum -c` on the lines of each list, with the
paths read under `programs/`, `out/` and `frozen/` as each heading says.

## 2026-12-20 Dual-Route GMP Confirmation and Disposition Receipts

First-party JSON receipts for the 20 December 2026 dual-route exact GMP (`gmpy2.mpq`)
re-verification (Route 1 `sqpack` Witness/v2 + Route 2 clean-room $H = 3/2$ rational-grid
SAT + 5/5 mutants + `#1019` comparator GMP check) and MIT licence custody record
(`#1113#issuecomment-7362309365`) are retained in `out/gmp-2026-12-20/` (`SUMMARY.json`,
`custody.json`, `replay_receipt.json`, `mutants_receipt.json`,
`route1_sqpack_receipt.json`, `route2_gmp_receipt.json`, `comparison_exact.json`,
`dewinter_1019_n6257_gmp_receipt.json`). All frozen 2 December files under `frozen/` and
`out/` remain untouched. Zero third-party bytes are retained in Git under OR-18.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
