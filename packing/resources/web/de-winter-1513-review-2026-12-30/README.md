# Issue #1513, the Claim That More Than 5½ Units Stay Empty for k = 7 to 31, With 26 Lower Bounds (Stage 4 Review, 30 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-30-de-winter-1513-five-and-a-half-units.md`](../../../../docs/project/reviews/review-2026-12-30-de-winter-1513-five-and-a-half-units.md).

Subject: issue [#1513](https://github.com/jlevy/squares/issues/1513) by `JoostdeWinter`,
which reports that a square of side at most $\sqrt{k^2 + 13/2}$ holds at most $k^2$ unit
squares for $7 \le k \le 31$, that more than $k^2$ unit squares leave more than 5½ units
empty in those rows, and 26 raised lower bounds from 21 new weight tables.

**The material is public and was read.** The reporter’s check of the 21 new tables, his
twelve capacity proofs and his replay of the earlier tables the proof uses were run here
unmodified and pass with his counts.
The area checker was read in full and tested; the periodic checker was read once.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `JoostdeWinter/square-packing` at `7577cdc91669bc8c8fbb7403019f7b5c915b40e2`, tree `6cf4b53e8fea5d8644fbd894a07c9e71f230916b`; folder `five_and_a_half_dec30`, tree `be715ce5113b6b00400a86c8376f0f52841c2c94`, 288 files, 4,781,096 bytes |
| `SHA256SUMS` | SHA-256 `d598cb93d3a68bab2a862438675036b7b09f5fe1c86e612f66e73513a07eb834`, 287 lines |
| Ancestors of the checkers | the same repository at `9547af042c557afe7f5e7bd24967bef62097a892` (#1290), `d195a28736859a7d4ecf3ee71029f51f2d2808e1` (#1461) and `c94cd7679ba1e71d93152e3f64fc8ed097516d4b` (#1501) |
| Interpreter and compiler | CPython 3.14.7 with `-IB`; GCC 13.3.0 |
| The record | `main` at `57f524a7e9` when the plan was frozen, and at `dd9a1b1275` for the final comparison |

`out/identity.txt` has every other digest, the SHA-256 of the 21 new tables and the
differences of each checker from its ancestors.

**This packet keeps none of the source’s files** (`OR-18`). The damaged tables and the
mutated checkers are rebuilt by the programs from the folder at the pin.
`programs/issue-1513.json` and `programs/issue-1513-comments.json` are the issue as read
on 30 December, when it had no comment.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, what must hold (B1 to B9) and the controls (E0 to E3), after the source was read and before any program was run | `aff079c0cc` | `frozen/plan-frozen-digests.txt` |
| Findings and every receipt, before the review was finished | `def7e285c4` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |

The plan was not blind to the source: `PROOF.md`, the drivers and the checkers had been
read when it was frozen, and it says so.
No program of the source and none of this lane had run.

Three departures from the frozen plan, each also marked in the program concerned:

- **E2e was redesigned.** The plan lowered the pass threshold.
  The checker holds it in three places with two units, so the control instead credits
  1/500 more mass at the two places mass is computed.
- **E2g and E2h were added** to the clip test, after a first run showed that the planned
  mutation of the axis-parallel branch could not be reached by random cases.
- **The tables of #1501 and #1461 that the folder carries were replayed**
  (`r1513_more.sh`), which the plan did not promise.

## Programs

Frozen before any program was run:

- `programs/plan.md`, `programs/controls-plan.json`: what must hold, the controls, the
  limits, the disclosure.

Written after the freeze, all importing nothing of the source unless stated:

- `programs/r1513_identity.sh`: commit, trees, digests, and the differences of the
  checkers and drivers from their ancestors.
- `programs/r1513_tables.py`: the manifest; format and exact total of the 22 area tables
  and 72 periodic tables; the period identities and $C$, $S$, $P$; every row of
  `prices.csv`, `family.csv`, `update-counts.csv`, `improvements.csv` and
  `above1000.csv`; the twelve rows of Theorem 1.
- `programs/r1513_register.py`: the claims against the record on `main`, in a verified
  lane and a registered lane, each closed under `G-006` and `G-007`. Adapted from
  `record_1501.py` of the triage packet of #1501.
- `programs/r1513_render.py`: the three Markdown tables of the review from the two JSON
  receipts.
- `programs/r1513_poses.py`: exact mass of a tilted unit square in an area table or a
  periodic table with inserted periods; a floating-point descent that proposes squares
  and an exact evaluation of the lowest; direct totals of the extended boards.
- `programs/r1513_shim.cpp`, `programs/r1513_clip.py`: the shim includes the source’s
  `split.cpp` unchanged and calls its clipping and enclosure functions; the Python
  compares them with exact geometry and repeats the comparison on five mutated copies.
- `programs/r1513_controls.py`: damaged tables and mutated checkers, run through the
  source’s own `proofcheck` module on chosen roots.
  It imports the source’s code and is run only in the box below.
- `programs/r1513_run.sh`: the reporter’s audit, tests, update mode and `capacity.py`.
- `programs/r1513_rest.py`, `programs/r1513_more.sh`: the three area tables of #1501
  that `capacity.py` does not run, through the source’s `run_area`, and
  `check.py --mode historical`.
- `programs/r1513_logs.py`: every `PASS` line of the replays against the logs the folder
  carries, field by field.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `identity.txt` | commit, trees, digests, ancestry |
| `tables.json`, `tables.txt` | the exact arithmetic of every table and deduction: no problem found |
| `register.json`, `register.txt` | the 26 bounds, claim A for each $k$ and claim B for each of 950 counts, against both lanes of the record |
| `review-tables.md` | the three tables of the review, as rendered |
| `e0-audit.log`, `e0-tests.log`, `e0-capacity-audit.log` | the reporter’s arithmetic audit, his 15 rejection tests and the audit of `capacity.py` |
| `e0-update.log` | **`check.py --mode update --threads 2 --trap`: the 21 new tables, “PASS geometry update 21 tables”** |
| `e0-capacity.log` | **`capacity.py --threads 2 --trap`: twelve area tables, “PASS capacity”** |
| `more-area-1501.log` | the other three area tables of #1501 |
| `more-historical.log` | `check.py --mode historical --threads 2 --trap`: the 60 periodic tables of #1461 the proof uses |
| `e0-summary.txt`, `more-summary.txt`, `*.time` | exit codes, wall and CPU times, the network namespace as seen, the manifest after each run |
| `logs.json` | the replays’ `PASS` lines against the folder’s logs |
| `poses.json`, `poses.txt` | 36 boards, 576 exact squares, none below one; the direct totals of 25 periodic boards |
| `clip.json`, `clip.txt` | 4,000 cases of the checker’s clip and enclosure against exact values, for the unchanged source and five mutants |
| `controls.json`, `controls.txt` | 28 rows: undamaged roots, damaged tables, mutated checkers, the thinned angle tree |

## To Repeat

`SRC` is the folder `five_and_a_half_dec30` written out of Git at the pin, in a directory
of its own; `PY` is a CPython 3.14; `MAIN` is `packing/` of this repository; `IN` is
`packing/resources/web/karakus-1494-1446-intake-2026-12-29/inputs`. Run nothing of `SRC`
with credentials or a network: the scripts below copy it, empty the environment and
enter a network namespace with no interface.

```bash
# identity, and the tables without the checkers
./r1513_identity.sh REPO > identity.txt
$PY -I r1513_tables.py SRC tables.json > tables.txt

# the claims against the record
cd MAIN && .venv/bin/python -I r1513_register.py . \
  IN/de-winter-d195a287-lower_bounds_dec26_walls-bounds.csv \
  IN/de-winter-370c42de-lower_bounds_dec19_area-Public-comparison.csv \
  IN/issue-1494-rows.json SRC tables.json register.json > register.txt
$PY -I r1513_render.py tables.json register.json SRC/baseline/1434-ranges.csv

# the reporter's programs, boxed, two threads
bash r1513_run.sh SRC $PY RUNDIR OUT
bash r1513_more.sh SRC $PY RUNDIR2 OUT PROGRAMS
$PY -I r1513_logs.py SRC logs.json OUT/e0-update.log OUT/e0-capacity.log \
  OUT/more-area-1501.log OUT/more-historical.log

# a light square, if there is one
$PY -I r1513_poses.py SRC tables.json poses.json --starts 60 --keep 10 --budget 500

# the checker's primitives against exact geometry; the controls
$PY -I r1513_clip.py SRC/engine r1513_shim.cpp WORK clip.json --cases 4000 --seed 1513
env -i PATH=/usr/bin:/bin HOME=WORK TMPDIR=WORK LC_ALL=C unshare -n taskset -c 0 \
  $PY -IB r1513_controls.py COPY r1513_poses.py WORK controls.json   # COPY: a copy of SRC
```

Each program states its usage in its docstring or its first comment.
Timings seen here are in the review, under “What I Ran”.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
