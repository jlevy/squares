# Review Packet: Issue #1228, Half a Unit of Side at Every Half-Integer From 6.5 (Stage 4 Blind Review, 13 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1228` (import bead
`think-rm6v`) for
[`docs/project/reviews/review-2026-12-13-karakus-1228-half-integer.md`](../../../../docs/project/reviews/review-2026-12-13-karakus-1228-half-integer.md).
The same lane reviewed issue #1222, whose packet is
[`../de-winter-1222-review-2026-12-13/`](../de-winter-1222-review-2026-12-13/README.md).

The subject is
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing) at commit
`f87a04859c27c63857464c8253254f3d59316ed0`: the paper
`papers/how-little-can-half-a-unit-cost.tex` and its PDF, the folder
`verification/external/square-packing/` (fifteen measures, two periodic arrays, the
inputs, the survey and the programs), and the Lean files under
`SquarePacking/Finite/`. The Lean source and scripts are under Apache 2.0, the paper and
the Markdown under CC BY 4.0, and the folder carries the MIT notices of Hiroaki Hosono and
Joost de Winter, whose measures and checker it adapts.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `papers/how-little-can-half-a-unit-cost.tex` | 29,674 | `7f73f9a8ace32913addae5c5c0b33b0da25caa08bda5c84361be85fc64605cee` |
| `papers/how-little-can-half-a-unit-cost.pdf` | 285,522 | `00d209b4bbd05809812bcdaf362befb2eda7cc17901cf77f783561d36a573a00` |
| `.../data/field8.txt` | 13,477 | `94e261d43be41abe0e0b2a4c9ee910a6a0574380460f940d651fb60de27248f9` |
| `.../data/field16.txt` | 160,490 | `0d51d5ce17a7559b904197557af0a518a72f648fd5c7bb664f47959f46229ed7` |
| `.../inputs.txt` | 712 | `c04426812458474294a264650db247b5a305903f630f6aef51a193df0ee5f111` |
| `.../data/survey.csv` | 1,905 | `8f3427d44e65e020bbd33aee2140875f4876df439933e31f5814e0945ab4ba89` |
| `.../coverage.cpp` | 14,361 | `d85431b61ec571cdd184acb0949b6fde2c1b874dbfb60a8984d44e20b5b138aa` |
| `.../wall.cpp` | 4,347 | `9c503803063067c622c56dca2f4df4c4fadfb150e791957a738c4f40f0e514a5` |
| `.../periodic.py` | 4,815 | `d227eb0ad5d01ebdc97e34a1cc83d818d219784733ae6f3e6f54e890bbdcadf3` |
| `.../finite.py` | 3,030 | `a6c2bd3d8a24b80a5fc23e41e608fcdaaab8ba6ab583c6b389c2bf0f1bc777e3` |
| `.../geometry.py` | 3,526 | `2ed03d94c400f5f74b9fd0df42f1a1f15ebf49871f9de2c3c6d78767f7f3390e` |
| `.../verify.py` | 1,830 | `b7e8e26c1842001cf713f304ec81ae11f98df96d21f71afcdc7f1b0a52bedb6a` |

`out/custody-pins-1228.json` gives the blob id, size and digest of all 53 files the
triage pinned, the fifteen measures and the Lean files among them, and records that each
matches. The packet retains none of the source’s files: digests, this lane’s programs
and their receipts only.

## The Order of Work

Three freezes, each a commit before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC, by the commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-13 04:41:52 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1228.json` | Every program of the source (`coverage.cpp`, `wall.cpp`, `periodic.py`, `finite.py`, `geometry.py`, `verify.py`, `verify.sh`), its workflow, and the Lean files `plan.md` does not list |
| `frozen/checker-frozen-digests.txt` | 2026-12-13 04:56:31 | The four r1185 programs, `r1228_data.py`, `r1228_assemble.py`, `r1228_r1185_adapt.py`, `r1228_register.py`, `r1228_selftest.py`, `out/selftest-r1228.json` | The same; the programs had run on synthetic data only |
| `frozen/findings-frozen-digests.txt` | 2026-12-13 05:31:49 | `frozen/findings.txt`, every receipt then in `out/`, `r1228_probe_descent.py` and `r1228_survey.py` | The same, and every earlier review of this author’s results |

**What was read before the plan.** The paper in full; the folder’s `README.md`,
`PROVENANCE.md` and `inputs.txt`; the shapes, headers and first rows of the data files;
`verification/Signatures.lean` to line 80 and six of the Lean files under
`SquarePacking/Finite/` (`plan.md` lists them). The paper describes the two programs it
relies on, Section 4 the corner and wall checker and Section 5 the first-moment check,
so the lane knew their method, not their code.

**What was reused.** `r1185_common.py`, `r1185_cover.py`, `r1185_bnb.c` and
`r1185_decide.py` are byte-identical copies from
[`../de-winter-n161-n188-1185-review-2026-12-10/`](../de-winter-n161-n188-1185-review-2026-12-10/README.md)
(verifier `V-de-winter-1185-review-slit-bnb`), frozen there on 10 December at 18:42 UTC
before any of Joost de Winter’s programs was read; their digests equal that packet’s.
The source’s `coverage.cpp` adapts de Winter’s `gram.cpp`, so the copies are clean-room
with respect to it.

**After the findings freeze** the lane read every program of the folder, the workflow,
the remaining Lean files under `SquarePacking/Finite/`, `verification/Signatures.lean`
in full and the axiom guards of `verification/Axioms.lean`; then it replayed the
source’s checks, and only then read the reviews of issues #1116, #1144 and #1185 for the
comparison.

## Programs

All of them use the Python 3.14 standard library, with NumPy in `r1228_assemble.py`,
`r1228_probe_descent.py` and the self-test and PyYAML in `r1228_register.py` and
`r1228_survey.py`, and one C file. They import nothing from the source or from this
repository’s packages, and sit outside the linted tree as archived review programs.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1185_common.py`, `r1185_cover.py`, `r1185_bnb.c`, `r1185_decide.py` | yes, copies frozen on 10 December | The r1185 checker: a measure expanded under the board’s symmetries, its exact premises, a branch and bound over centre boxes and tangent bins with a Brunn–Minkowski corner bound in outward-rounded binary64, an exact check that the decided leaves cover every pose of every cell, and exact captures of the lowest unit squares |
| `r1228_data.py` | yes | Exact facts of the data: the fifteen measures (parse, orbit counts, totals, frames), both arrays (shapes, symmetry, reversal, corner sums, period mass, saving, $E_i$ at every row, the rows at least 1), the envelope $B$ from the paper’s definition, the integrality and Theorem 6 arithmetic, and the issue’s 39 entries from their rules |
| `r1228_assemble.py` | yes | The assembled periodic density on five concrete boards, exactly: the cells tile the board, the total is $ab - \sigma$, the central density is at least 1. Then probes by float quadrature with the lowest evaluated exactly; they decide nothing |
| `r1228_r1185_adapt.py` | yes | A measure written as an r1185 field on its frame; for a frame larger than the board, the measure cropped to the board and r1185’s own decider run on it |
| `r1228_register.py` | yes | The 39 entries, six further consequences by deletion and the two measures below standing bounds, against both lower lanes and the verified upper lane on `main`, in rigorous intervals |
| `r1228_selftest.py` | yes | 85 tests on synthetic data, controls K3, K4 and K7 among them |
| `r1228_probe_descent.py` | written after the checker freeze, before the findings freeze | A stronger probe: sampling and descent on the clipped tile mass in binary64, the best poses evaluated exactly. Decides nothing |
| `r1228_survey.py` | written after the checker freeze, before the findings freeze | The 32 cited bounds of Section 7 against both lower lanes on `main`, and the paper’s margin $L^2 - n$ over all 47 rows. A measurement |

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `R` the
repository root at `main`, `W` a scratch directory, and `D` the folder
`verification/external/square-packing/` written out of a `git clone --no-checkout` of the
source with `git cat-file` into a directory of its own.

```bash
$PY $P/r1228_selftest.py $W/selftest
$PY $P/r1228_data.py $D/data $D/inputs.txt $W/data-1228.json
$PY $P/r1228_register.py $R $W/register-1228.json
$PY $P/r1228_survey.py $D/data/survey.csv $D/inputs.txt $R $W/survey-1228.json
for n in 37 42 50 51 65 66 67 74 83 84 85 93 104 105 127; do
  $PY $P/r1228_r1185_adapt.py convert $D/data/finite/$n.txt $W/field-$n.json; done
$PY $P/r1185_decide.py $W/field-37.json --sigma none --total-below none --cells all \
  --levels 6 --workers 2 --workdir $W/w37 --out $W/decide-37.json
$PY $P/r1228_r1185_adapt.py crop-run $W/field-67.json --board 17/2 --workers 2 \
  --workdir $W/w67 --out $W/decide-67.json
$PY $P/r1185_decide.py $W/field-37.json --sigma none --total-below none --mass-factor 35/37 \
  --cells "10,1" --levels 1 --maxboxes 4000 --workers 1 --workdir $W/k1 --out $W/control-K1-37.json
$PY $P/r1185_decide.py $W/field-37.json --sigma none --total-below none --pad 1/200 \
  --cells "11,1" --levels 2 --workers 1 --workdir $W/k2 --out $W/control-K2-37.json
$PY $P/r1228_assemble.py $D/data/field8.txt 8 25/2 25/2 $W/field8-12.5x12.5.json
$PY $P/r1228_probe_descent.py $D/data/field8.txt 8 25/2 25/2 $W/descent-field8-12.5x12.5.json \
  --samples 8000 --starts 30
```

The 42 run used `--pad 1/5000` and was stopped. The other boards and probes ran with the
arguments their receipts record (`a`, `b`, `--zero-corner`, `--beta-zero`, `--mid-wall`,
`--band-only`, `--near`, `--samples`, `--starts`, the seed).

**The source’s replay** ran after the findings freeze, from a `git archive` export of
the pin in a directory of its own, with an empty environment, the project’s CPython
3.14.7 as `python3` through a one-link shim directory, and g++ 13.3.0:

```bash
cd $X && env -i PATH=$SHIM:/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp \
  bash verification/external/square-packing/verify.sh finite --n 37 --workers 2
cd $X && env -i PATH=$SHIM:/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp \
  bash verification/external/square-packing/verify.sh --workers 2   # stopped at 30 minutes
for part in half rectangles; do cd $X && env -i PATH=$SHIM:/usr/bin:/bin HOME=$W/home \
  TMPDIR=$W/tmp bash verification/external/square-packing/verify.sh $part --workers 2; done
```

The runner, `verify.py`, `geometry.py`, `finite.py`, `periodic.py`, `coverage.cpp` and
`wall.cpp` were read first: they compile the two C++ files into `TMPDIR` and read only
the folder’s files; nothing reaches the network. The Lean build was not run: it needs
`releases.lean-lang.org` and `cache.mathlib.org`, which this session cannot reach.
These programs are review-packet checks retained under `epistemics.md` (“Every Run’s Code
Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody-pins-1228.json` | All 53 pinned files match their blob ids, sizes and digests |
| `selftest-r1228.json` | 85 of 85 tests pass, before the checker freeze |
| `data-1228.json` | The fifteen measures, the two arrays, the envelope, the arithmetic and the 39 entries, all as the paper states; `ok: true` |
| `register-1228.json` | All 39 entries above both lower lanes and below the verified upper bound on `main`; six further consequences above the verified lane only; 51 and 105 below standing bounds |
| `survey-1228.json` | All 32 cited bounds at or below the verified lower bound on `main`; least inner margin 5.000029026404, at 65 |
| `decide-37.json.gz`, `decide-37.log` | r1185 at 37, side 13/2: 121 of 121 cells `DECIDED`, 111,693 leaves, least accepted bound 1.0000000000068 |
| `decide-67.json.gz`, `decide-67.log` | r1185 at 67, cropped to side 17/2: 225 of 225 cells `DECIDED`, 83,761 leaves, least accepted bound 1.0000000008 |
| `decide-42-stopped-journal.jsonl.gz` | r1185 at 42: 9 of 144 cells `DECIDED` before the run was stopped; not a decision |
| `control-K1-37.json`, `control-K2-37.json` | Both `REFUTED`, with exact unit squares of capture 0.9462 and 0.6650 |
| `probes/` | Five assembled boards and the K5, K6 and descent probes: the least exact mass of a tile meeting a band was 1.000301, tiles in the unit-density region have mass exactly 1, and no tile below 1 was found; K5’s broken field gave 0.0007 |
| `source-replay.log` | The source’s `verify.sh`, after the findings freeze: 37 alone; the full run, stopped at 30 minutes after the fifteen measures had passed; then `half` and `rectangles`, every check passing. Least accepted bounds exceed 1 by $7.2 \times 10^{-11}$ to $2.1 \times 10^{-8}$ on the measures and by $2.8 \times 10^{-14}$ to $2.8 \times 10^{-10}$ on the arrays |

Eight things did not go to plan, and each is kept as it happened.

- **The plan’s clock time is approximate.** It says about 04:45 UTC; the commit that
  froze it is dated 04:41:52.
- **The first descent probe had no budget.** Its pattern search ran ten minutes on two
  processes and was stopped, about 0.3 CPU-hours lost; it was rerun with 400
  evaluations a descent.
- **Two programs came between the checker and findings freezes.**
  `r1228_probe_descent.py`, because the frozen probe’s quadrature reads 0.02 to 0.03 low
  near the heavy corner cells, and `r1228_survey.py`; both decide nothing.
- **The run at 42 was stopped** after 9 of 144 cells to stay within about one CPU-hour
  of the lane’s own checks, and the other twelve measures were not run. Control K0 was
  therefore checked for three measures, not fifteen; `r1228_data.py` decides the same
  facts of all fifteen exactly.
- **The bead says the triage pinned 56 files;** its enumeration in the requests record
  lists 53, the number checked here.
- **The source’s full replay ran on a loaded machine**, with a load average between 7
  and 19 from other lanes; its wall times measure the machine as much as the programs.
- **The full replay was stopped by the session’s 30-minute limit** on a background
  command, after all fifteen measures and the first two checks of the coarse array had
  passed. The two periodic parts then ran again in full as `verify.sh half` and
  `verify.sh rectangles`; `source-replay.log` keeps all three runs.
- **One value in the frozen findings was low.** Finding 6 gives 155 at $25/2$, by
  deletion from 151; the closure run after the freeze for issue #1222
  (`../de-winter-1222-review-2026-12-13/out/post-1222.json`) found $25/2 + 1/1386$, by
  the border from 180, and the review uses that.

Total cost: about 0.65 CPU-hours for this lane’s own checks, of which 0.3 was the stopped
probe, and about 0.9 for the source’s replay: 154 CPU-seconds at 37, about 0.45
CPU-hours estimated for the stopped run, then 514 and 966 CPU-seconds for `half` and
`rectangles`.

## Validation Addendum (2026-12-13)

`out-validation-2026-12-13/` holds the follow-up validation receipts for bead
`think-tjm1`: the frozen `programs/r1185_decide.py` and `programs/r1228_r1185_adapt.py`
run unchanged on the thirteen finite measures left unrun in the initial pass (`42, 50,
51, 65, 66, 74, 83, 84, 85, 93, 104, 105, 127`), with exact `--pad (L - F)/2` at 42
(`1/5000`), 65 (`422263/500000000`), 83 (`19/16000`) and 105 (`3/20000`).

| File in `out-validation-2026-12-13/` | Result |
| --- | --- |
| `summary-13-measures.json` | All 13 measures `DECIDED` on every cell (3,532 cells total), 2,763.8 s BnB CPU (2,996.8 s invocation CPU, 1,054.0 s wall); all 4 controls `REFUTED` |
| `decide-42.json.gz` … `decide-127.json.gz` | Per-measure `r1185_decide.py` receipts for 42, 50, 51, 65, 66, 74, 83, 84, 85, 93, 104, 105 and 127; every cell `DECIDED` |
| `control-K1-42.json`, `control-K2-42.json` | Negative controls at 42 (`--mass-factor 40/42`, `--pad 1/200`): both `REFUTED` (exact captures 0.9550 and 0.7117) |
| `control-K1-127.json`, `control-K2-127.json` | Negative controls at 127 (`--mass-factor 125/127`, `--pad 1/200`): both `REFUTED` (exact captures 0.9891 and 0.7653) |

All three `frozen/*-digests.txt` files remain untouched and pass `sha256sum -c`.
For `think-iie2` (Lean 4.36.0 build), `elan`/`lake`/`lean` were not installed on the
validation workstation, so `think-iie2` remains open.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
