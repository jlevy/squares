# Review Packet: de Winter's Candidate Proof of s(30) = 6 and Two Companion Issues

This packet backs the stage 4 review
[review-2026-12-23-de-winter-1368-1360-1364-s30.md](../../../../docs/project/reviews/review-2026-12-23-de-winter-1368-1360-1364-s30.md)
of issues 1368, 1360 and 1364 by Joost de Winter.
It holds the pin, the frozen plan, the review lane's own programs and their receipts.
It holds no file of the reviewed repository and no registry record.

## Order of Work

The review was blind in two steps, each closed by a digest file that was committed and
pushed before the next step began.

| Step | Digest file | What was frozen | What had been read |
| --- | --- | --- | --- |
| 1 | `frozen/plan-frozen-digests.txt` | `programs/plan.md`, `programs/controls-plan.json`, `programs/source-pin.json`, `programs/r1368_pin.py`, the issue snapshots | The three issues and their comments, the top-level README and `paper.tex` of the 1368 folder; no proof note and no program |
| 2 | `frozen/checker-frozen-digests.txt` | The six clean-room programs `r1368_classes.py`, `r1368_cover.py`, `r1368_inequalities.py`, `r1368_rays.py`, `r1368_lemma_opt.py`, `r1368_rankcut.py` | The proof notes (Markdown); no program and no data file of the source |
| 3 | `frozen/findings-frozen-digests.txt` | `frozen/findings.txt` and every receipt under `out/` | Everything used |

Five programs were written after step 2 and are not blind: `r1368_rules.py` (after the
notes, before the headers implementing those rules), `r1368_schedules.py`,
`r1368_replay.py` and `r1368_replay_control.py` (after the source's driver and data
files), and `r1368_summary.py` (after the first replay receipts existed).

## Programs

All run under the project interpreter with `-I` and read the source only through paths
given as arguments.

| Program | What it does | Receipt |
| --- | --- | --- |
| `r1368_pin.py` | Lists every file of the three pinned folders with blob, size and SHA-256 | `programs/source-pin.json` |
| `r1368_classes.py` | Marks, mirror orbits (2,751), the source's class indices, the hash sample S1, the six-row family; exact pose oracle | `out/classes.json`, `out/k5a-check29.json` |
| `r1368_cover.py` | Exact facts for the hand proof of the cover, a lattice test, controls K1 | `out/cover.json` |
| `r1368_inequalities.py` | Numerical scan of about 40 displayed inequalities of the lemma chain and the background proof | `out/inequalities.json` |
| `r1368_rays.py` | Adversarial search on one to five tiles from a wall, control KR | `out/rays.json` |
| `r1368_lemma_opt.py` | Minimiser for an all-narrow packing, controls K3 | `out/lemma-opt.json` |
| `r1368_rankcut.py` | The width-rule interval formula against brute force, control KC | `out/rankcut.json` |
| `r1368_rules.py` | Four rule statements on random poses, control KB | `out/rules.json` |
| `r1368_schedules.py` | The source's schedules and order against the class table | `out/schedules.json` |
| `r1368_replay.py` | Runs the source's unmodified solvers on the sample and compares counters | `out/replay.jsonl` |
| `r1368_replay_control.py` | Control K5b on that comparison | `out/k5b-replay-control.json` |

## Receipts From the Source's Own Programs

| Receipt | Program of the source | Outcome |
| --- | --- | --- |
| `out/controls-log.txt` | `proof/verify.py` up to the start of the class runs: hashes, cover, starting polygons, mesh controls, `count.py`, `ninth.py`, `moving.cpp` | every line PASS |
| `out/second-check.log` | `second_check/check.py` | see the review |
| `out/search-test.log` | `second_check/search_test/run.py` | see the review |
| `out/r1364.log` | the seven scripts of the 1364 folder | all PASS with the published counts |
| `out/r1360-bench.csv`, `out/r1360-partial.csv`, `out/r1360-bench-log.txt` | `replay.py` of the 1360 folder | rows equal to the archived counts |

`out/cpu-ledger.json` lists the CPU time of every computation in the lane.

## Reproducing

```bash
git clone --no-checkout https://github.com/JoostdeWinter/square-packing src.git
git -C src.git archive 1f416463539f3f92fbbd0c2ed602846517ac54ee s30_proof | tar -x -C co1368
P=packing/resources/web/de-winter-1368-review-2026-12-23
PY=packing/.venv/bin/python3
$PY -I $P/programs/r1368_classes.py classes /tmp/classes.json
$PY -I $P/programs/r1368_cover.py /tmp/cover.json
$PY -I $P/programs/r1368_schedules.py co1368/s30_proof/proof $P/out/classes.json /tmp/schedules.json
$PY -I $P/programs/r1368_replay.py co1368/s30_proof/proof build $P/out/sample-order.json \
    $P/out/classes.json /tmp/replay.jsonl 600 2
```

The replay needs `g++` with C++17 and signed 128-bit integers, as the source does.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
