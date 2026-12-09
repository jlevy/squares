# Review Packet: Issue #1177, $s(31) > 11956481/2000000 = 5.9782405$ (Stage 4 Blind Review, 9 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1177` (bead `think-t6c0`) for
[`docs/project/reviews/review-2026-12-09-de-winter-1177-n31-lower.md`](../../../../docs/project/reviews/review-2026-12-09-de-winter-1177-n31-lower.md).
The subject is `attachments/n31-wall-extension.zip` (133,502 bytes, SHA-256
`c5288abb90b299be802a13c3c109aef72aa23f0681dcb4f912a6caf2020b8769`) in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at commit
`db4638ed694dfc9376e94732127ec80571ec5166`.

The packet retains none of the source’s files.
It retains one thing derived from them: `out/source-results.json.gz`, the list of 4,988
rows the source’s checker builds in memory and does not publish, written out by one
added line in a scratch copy of its `weighted_wall.py`.

## The Order of Work

Three freezes, each a commit pushed before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-09 22:01 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1177.json` | Any program in the source’s package |
| `frozen/checker-frozen-digests.txt` | 2026-12-09 22:10 | The seven clean-room programs and `out/selftest.json` | The source’s `verify.py` and everything under its `core/`; the programs had run on synthetic measures and on T-232 only |
| `frozen/findings-frozen-digests.txt` | 2026-12-09 22:46 | `out/findings.md`, thirteen receipts, eight later programs | `packing/frontier/n-031.md`, the register beyond T-366’s claim, earlier reviews of de Winter’s lower-bound packages |

## Programs

All of them use the Python 3.14 standard library and one C file, import nothing from the
source or from this repository’s packages, and sit outside the linted tree as archived
review programs.
`r1177_common.py`, `r1177_bnb.c` and `r1177_decide.py` are adapted from the clean-room
programs of an earlier lane for T-366’s certificate, on the unmerged branch
`claude/intake-2026-12-02-review-1112`.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1177_common.py` | yes | Format M loader, expansion under the symmetries of the board, the bin premise, the wall strip of a bin, exact capture of a rotated square by polygon clipping in rationals |
| `r1177_cover.py` | yes | Whether closed rational intervals cover a closed target, exactly; lists the gaps |
| `r1177_axis.py` | yes | Bins whose node is the axis direction, by the vertex argument, with exact rationals where the float bound is short |
| `r1177_bnb.c` | yes | Branch and bound on centre boxes for rotated nodes, in outward-rounded binary64 |
| `r1177_decide.py` | yes | Decides the wall strip of each bin; evaluates every candidate the search reports in exact rationals |
| `r1177_controls.py` | yes | Controls K1, K2a, K3a, K3b, K3c, K4, K6 of `controls-plan.json` |
| `r1177_selftest.py` | yes | 31 tests on synthetic measures and T-232 |
| `r1177_refine.py` | no | Cuts each bin the default core cannot decide into 16 with cores $1 - (\text{width})$, and refused pieces into 4 again; only drives the frozen modules |
| `r1177_assemble.py` | no | Collects the decided bins and checks their cover; recomputes the source’s digest from its list, checks the cover of its intervals per axis, runs control K2b, and maps each source interval onto decided bins |
| `r1177_ladder.py` | no | Repeats the whole decision at larger sides |
| `r1177_controls_axis.py` | no | K3b and K3c again with a valid one-node bin at the axis |
| `r1177_corner.py` | no | The exact capture of the corner square, and the first side on a grid of $10^{-9}$ at which it drops below 1 |
| `r1177_source_sample.py` | no | Exact unit-square captures at three centres of a stratified sample of the source’s jobs, against each job’s reported bound |
| `r1177_source_boxes.py` | no | The premises of all 4,988 of the source’s jobs in exact rationals; imports the source’s `boundary.py` and `check.py` to obtain each job’s header |
| `r1177_compact.py` | no | Shrinks a receipt for this packet by replacing long exact rationals with floats; decides nothing |

`r1177_assemble.py` was changed once after its first use, before the findings freeze, to
read gzipped receipts and float poses.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory, `CERT` this repository’s
`packing/resources/web/wlo2-n31-lower-5978-2026-11-26/source/candidate.json.gz`
(byte-identical to the package’s `sources/n31-wlo2.json.gz`), and `T232`
`packing/resources/web/wand125-fine-net-n31-2026-10-11/release/certificates/mixed_n31_L59775/candidate.json.gz`.
`r1177_decide.py` compiles `r1177_bnb.c` with
`gcc -O2 -ffp-contract=off` into its work directory.

```bash
E="--eta 481/4000000 --total 30999999999/1000000000"
$PY $P/r1177_selftest.py $T232 $W/selftest $W/selftest.json
$PY $P/r1177_decide.py $CERT $E --workers 4 --poses 1 --workdir $W/main --out $W/decide-default.json
$PY $P/r1177_refine.py $CERT $E --parents $W/decide-default.json --levels 5 --workers 4 --poses 1 --workdir $W/ref --out $W/refine.json
$PY $P/r1177_controls.py $CERT $E --main $W/decide-default.json --focus 0,1674,2962,5923 --workdir $W/ctl --out $W/controls.json
$PY $P/r1177_controls_axis.py $CERT $E --workdir $W/ctl2 --out $W/controls-axis.json
$PY $P/r1177_corner.py $CERT $E --out $W/corner.json
$PY $P/r1177_ladder.py $CERT $E --factors 101/100,102/100,105/100,11/10,3/2 --workers 3 --workdir $W/ladder --out $W/ladder.json
$PY $P/r1177_ladder.py $CERT --eta 481/4000000 --total none --factors 1 --workers 3 --workdir $W/k5 --out $W/unscaled-summary.json
$PY $P/r1177_assemble.py $W/decide-default.json $W/refine.json --certificate PKG/certificate/n31-shell-11956481-2000000.json --source RESULTS.json --out $W/assemble.json
$PY $P/r1177_source_sample.py $CERT RESULTS.json $E --out $W/source-sample.json
$PY $P/r1177_source_boxes.py PKG RESULTS.json --side 11956481/2000000 --out $W/source-boxes.json
```

`PKG` is an extraction of the archive, in a directory of its own, with the two
executables `batch` and `profile` and the two generated `.cpp` files under
`core/run/runtime-cache/profile-d119…/` removed, so that the source’s checker compiles
what it runs.
`RESULTS.json` is `out/source-results.json.gz` unpacked, or a fresh dump of the `results`
list at the end of `weighted_wall.evaluate`. The source’s own check is
`python3 -I -B core/methods/n31_shell.py 11956481/2000000 --depth 8 --verify certificate/n31-shell-11956481-2000000.json`
from `PKG`; `python3 verify.py` stops on the missing `ISSUE.md`.

These programs are review-packet checks retained under `epistemics.md` (“Every Run’s Code
Is Kept”) and are not registered in `verifiers.yaml`. They decide the wall-crossing unit
squares and nothing about squares inside the old board, which is T-366’s statement.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | 31 of 31 tests pass, before the checker freeze |
| `decide-default.json.gz` | T-366’s net and core at the claimed side: 5,467 bins `DECIDED`, 457 `REFUSED_CORE`, bin 5924 `VACUOUS`; compacted |
| `refine.json.gz` | The 457 refused bins in 7,318 pieces, all `DECIDED`; compacted |
| `assemble.json` | 12,785 decided intervals cover $[0, 41422/100000]$ with no gap; least accepted bound $1.00000000017$; 6,612,068 boxes; the source’s 4,988 rows give its digest, cover each axis exactly, fail the cover under each K2b removal, and all map onto decided intervals |
| `controls.json` | K1, K2a, K3a, K4, K6 as expected; K3b and K3c `PREMISE_FAIL`, a defect of the frozen control’s bin at the axis, kept as run |
| `controls-axis.json` | K3b, K3c and a sharper K3c refuted by exact unit squares; the unmutated field decided at the same bin |
| `k0a-zero-padding.json` | Bins 0, 1, 1674, 2962, 5923 with zero padding and the unraised field: decided |
| `ladder.json` | The whole decision at $\eta$ times $101/100$, $102/100$, $105/100$, $11/10$, $3/2$: each refuted by an exact unit square |
| `corner.json` | Corner square: $1.0000383374$ raised, $1.0000380148$ unraised; first failing side on the grid $5.978240675$ |
| `unscaled-summary.json` | The unraised field over the whole wall region: decided |
| `source-replay.json` | Custody of the archive, the source’s replays and its two larger-side runs, written by hand from the runs’ output |
| `source-results.json.gz` | The source’s 4,988 rows `[axis, k, j, line]` |
| `source-sample.json` | 128 rows, 384 exact poses, no capture below a row’s bound |
| `source-boxes.json` | 4,988 of 4,988 job premises true; least octagon slack $8.5 \times 10^{-10}$ |
| `findings.md` | The findings as frozen; three of its source line references are corrected in the review |

Total cost: about 0.7 CPU-hours on four cores.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
