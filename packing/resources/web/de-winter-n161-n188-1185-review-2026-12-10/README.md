# Review Packet: Issue #1185, $s(161) > 12.8646284261$ and $s(188) > 13.86450228$ (Stage 4 Blind Review, 10 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1185` (import bead
`think-kv87`) for
[`docs/project/reviews/review-2026-12-10-de-winter-1185-n161-n188-lower.md`](../../../../docs/project/reviews/review-2026-12-10-de-winter-1185-n161-n188-lower.md).
The subject is `attachments/lower-161-188.zip` (1,119,235 bytes, SHA-256
`3e1b9791b54ad713376b4528c0a48df89796b302b0d9f2f5ff63fb0e7cd0308e`) in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at commit
`90dbab52f0b01a1b2755e321c5c380f7a94368ec`.

The packet retains none of the source’s files and nothing derived from them beyond the
receipts of this lane’s own programs.

## The Order of Work

Three freezes, each a commit pushed before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-10 18:04 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1185.json` | `verify.py` and every program in the source’s package |
| `frozen/checker-frozen-digests.txt` | 2026-12-10 18:42 | The six clean-room programs and `out/selftest.json` | The same; the programs had run on synthetic measures, and on six cells of the 161 field to measure cost |
| `frozen/findings-frozen-digests.txt` | 2026-12-10 20:07 | `out/findings.md`, the receipts, three later programs | `packing/frontier/n-161.md` and `n-188.md` beyond their lower-bound blocks, and the open issues at the two counts |

Both decisions ran between the second freeze and the first read of a source program.

## Programs

All of them use the Python 3.14 standard library and one C file, import nothing from the
source or from this repository’s packages, and sit outside the linted tree as archived
review programs.
`r1185_common.py`, `r1185_cover.py`, `r1185_bnb.c` and `r1185_decide.py` are adapted
from the clean-room programs of the review of issue 1177, which are this repository’s
own.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1185_common.py` | yes | Field loader, expansion under the symmetries of the board, the slit transform, the exact premises of a density, the tree of tangent bins and the bin premise, exact capture of a rotated square by polygon clipping in rationals |
| `r1185_cover.py` | yes | Whether the decided leaves of a cell cover every tangent at every centre, exactly; lists the gaps |
| `r1185_bnb.c` | yes | Branch and bound on centre boxes for one core, in outward-rounded binary64, with a Brunn–Minkowski corner bound for a box |
| `r1185_decide.py` | yes | Builds the density, checks its premises, decides each cell of the quadrant, checks the cover, and evaluates exact unit squares where the search’s estimates were lowest |
| `r1185_controls.py` | yes | Controls K1, K2a, K3a to K3d, K4, K5, K6 of `controls-plan.json`; never ran to completion (see below) |
| `r1185_selftest.py` | yes | 40 tests on synthetic measures, including controls K0a to K0d |
| `r1185_controls_bounded.py` | no | The controls with a bounded depth for measures that fail over a whole cell, and K3d’s fitted patches matched in the field’s coordinates |
| `r1185_post.py` | no | The identity of the decided density with the source’s order of construction; control K2b on the source’s tangent intervals; 3,000 exact unit squares a count |
| `r1185_compact.py` | no | Shrinks a receipt for this packet: paths cut to file names, long exact rationals dropped beside their floats, gzip; decides nothing |

Three things did not go to plan, and each is kept as it happened.

- **The box bound was changed before the checker freeze.** The plan describes the
  branch and bound as the 1177 kernel with three changes.
  That kernel’s box bound is first-order, and on these fields it needed boxes the size
  of the margin; a first self-test run was stopped after 10 minutes.
  The Brunn–Minkowski corner bound replaced it, and control K0c became a uniform density
  with a square hole in place of the plan’s periodic checker.
  The freeze commit says both.
- **The frozen controls program stalled.** `r1185_controls.py` runs every control at all
  six levels of the tree.
  Where a measure fails at every tangent of a cell, every bin goes to its four children
  at every level, and K3a was stopped after 14 minutes.
  `r1185_controls_bounded.py` runs K3a, K3c and K4 at one level and the K3d probes at
  three. K1 and K2a had finished in the stopped run with the same outcomes as in the
  bounded one; `out/controls-161-first-run-stopped.log` holds its two lines of output
  and a note where it was stopped.
- **K3d first tried no fitted patch.** The fit certificate lists its patches in the
  coordinates of the inner board, and the field holds them moved by $(T_1 - L)/2$. The
  first bounded run compared without the move and matched no row (`fitted_patch_rows: 0`
  in `out/controls-161.json` and `controls-188.json`). The corrected line is marked in
  the program, and `out/controls-161-k3d.json` and `controls-188-k3d.json` are the
  reruns.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory and `PKG` an extraction of the archive in a directory of its own.
`r1185_decide.py` compiles `r1185_bnb.c` with
`gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math` into its work directory.

```bash
F161=PKG/state/inset-lift-fields/a4cbe5181f0445b6c645.json
F188=PKG/state/inset-lift-fields/5277a2783e54aa9be088.json
A161="--sigma 17/4 --width 1/4000 --total-below 1/1000000000"
A188="--sigma 17/4 --width 3/20000 --total-below 1/1000000000"
$PY $P/r1185_selftest.py $W/selftest $W/selftest.json
$PY $P/r1185_decide.py $F161 $A161 --cells all --levels 6 --workers 4 --lowest 40 --workdir $W/main161 --out $W/main161.json
$PY $P/r1185_decide.py $F188 $A188 --cells all --levels 6 --workers 4 --lowest 40 --workdir $W/main188 --out $W/main188.json
$PY $P/r1185_controls_bounded.py $F161 $A161 --main $W/main161.json --fit PKG/state/inset-fit-proofs/161_128641284261_10000000000_fb8208cb381f5421.json --only K1,K2a,K3a,K3b,K3c,K3d,K4,K6 --workdir $W/ctl161 --out $W/controls161.json
$PY $P/r1185_controls_bounded.py $F188 $A188 --main $W/main188.json --fit PKG/state/inset-fit-proofs/188_346605057_25000000_85e864513216e81c.json --only K1,K2a,K3a,K3b,K3c,K3d,K4,K6 --workdir $W/ctl188 --out $W/controls188.json
$PY $P/r1185_post.py $F161 PKG/state/lower-lift-slit-proofs/n161-6.json --samples 3000 --out $W/post161.json
$PY $P/r1185_post.py $F188 PKG/state/lower-lift-slit-proofs/n188-transfer-2.json --samples 3000 --out $W/post188.json
$PY $P/r1185_decide.py $F161 --sigma none --total-below none --cells all --levels 6 --workers 3 --lowest 12 --workdir $W/lift161 --out $W/lift161.json
$PY $P/r1185_decide.py $F188 --sigma none --total-below none --cells all --levels 6 --workers 3 --lowest 12 --workdir $W/lift188 --out $W/lift188.json
```

The source’s own replay ran on a copy of `PKG`, with an empty environment so that it had
no route to the network:

```bash
env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp packing/.venv/bin/python3 -I PKG/verify.py
```

These programs are review-packet checks retained under `epistemics.md` (“Every Run’s Code
Is Kept”) and are not registered in `verifiers.yaml`. They decide the covering property
of the two final densities over the whole pose space, and of the two lifted fields, and
nothing about the source’s intermediate certificates.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | 40 of 40 tests pass, before the checker freeze |
| `decide-161.json.gz` | $n = 161$ at the claimed side: premises true, 576 of 576 cells `DECIDED`, 174,004 leaves, least accepted bound $1.0000000032$; compacted |
| `decide-188.json.gz` | $n = 188$ at the claimed side: premises true, 676 of 676 cells `DECIDED`, 210,303 leaves, least accepted bound $1.0000000005$; compacted |
| `controls-161.json`, `controls-188.json` | K1, K2a, K3a, K3b, K3c, K3d (markers), K4, K6 from the bounded program; compacted |
| `controls-161-k3d.json`, `controls-188-k3d.json` | K3d again with the fitted patches matched; compacted |
| `controls-161-first-run-stopped.log` | The two lines the frozen controls program printed before it was stopped, and a note |
| `post-161.json.gz`, `post-188.json.gz` | Field identity exact; K2b refused each time; 3,000 exact unit squares, none below 1 |
| `lift-161.json.gz`, `lift-188.json.gz` | The lifted fields on their own boards, unscaled and without strips: 576 of 576 and 676 of 676 cells `DECIDED`; compacted |
| `source-replay.json` | Custody of the archive and the source’s replay, written by hand from the run’s log |
| `source-replay.log` | The log of the source’s `verify.py` on this host |
| `findings.md` | The findings as frozen |

The per-cell leaf lists (24 MB and 29 MB) are not retained; each cell’s record carries
the SHA-256 of its list, and a rerun regenerates them.

Total cost: about 4.8 CPU-hours on four cores.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
