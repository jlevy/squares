# Issue #1399, Replay of All 54 Evaluations (Addendum of 24 December 2026)

Programs and receipts of the addendum “The Replay of All 54 Evaluations” of
[`docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md`](../../../../../docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md).
The review replayed the 14 tests that are not searches and 14 of the 40 searches of the
Lean proof of issue [#1399](https://github.com/jlevy/squares/issues/1399).
The same lane (`lane-r1399`, bead `think-v1dc`) then ran the other 26 and built the
theorem from all of them.
The addendum has the tables; this file says what is here and how it was made.

**No file of the source is retained**, as in the rest of the packet.
The build tree was the review’s: the files of
`asa20261224/squares-k2-minus-8` at commit
`c393827610a703c1f017c534c4a9905e49971070`, checked against its `SHA256SUMS` by the
review, with Lean 4.37.1 and the Mathlib cache the review fetched.
A recursive comparison of the tree’s Lean directory with the files at the pin, made
after the last search, found one difference: the library entry in `lakefile.toml` for
the lane’s own modules, which is [`../programs/lakefile-addition.diff`](../programs/lakefile-addition.diff).

## What Ran

| Run | Program | Result |
| --- | --- | --- |
| 40 searches, one Lake build each | [`../programs/r1399_replay.py`](../programs/r1399_replay.py), queued by [`../programs/r1399_schedule.py`](../programs/r1399_schedule.py) | 40 of 40 exit 0, each run once; 19,817 CPU-seconds against 25,642 s in the author’s log |
| `lake build SqCover.Main` | `programs/replay_final.py` | exit 0; 13.2 CPU-seconds |
| `lake build R1399Final` | the same | exit 0; 3.1 CPU-seconds |
| `lake env lean Axioms.lean` | the same | exit 0; 2.0 CPU-seconds; output equal to the source’s `lean/axioms.txt` |

Every Lean process ran on one pinned core under `unshare -n` and `env -i`, with only
`PATH`, `HOME` and `LEAN_NUM_THREADS=1` set, and at most two searches ran at a time.
The largest search used 760.3 CPU-seconds and no process held more than 672 MB.
The machine has four cores and was shared with other lanes.

## Files

| File | What it is |
| --- | --- |
| `programs/replay_final.py` | the three last steps, with their whole output kept |
| `programs/replay_collect.py` | builds `out/summary.json`; exits 1 if a search is missing or failed, if a theorem has an axiom other than the three standard ones and 54 evaluations, or if the axiom report differs from the source’s |
| `out/replay.jsonl` | the whole replay log, 60 lines: one per build, with exit code, CPU and wall seconds, peak memory, core and finishing time. Its first 34 lines are the review’s [`../out/replay/replay.jsonl`](../out/replay/replay.jsonl) |
| `out/final.jsonl` | the three last steps: exit code, CPU and wall seconds |
| `out/build-main.log`, `out/build-final.log`, `out/axioms.log` | their output; `build-final.log` holds the six `#print axioms` reports |
| `out/summary.json` | totals by certificate, every search with the author’s seconds, the axioms by theorem, and an empty list of problems |
| `SHA256SUMS` | digests of the files above |

The six lines of the log with a nonzero exit are the two planted false statements,
which must fail, and four first attempts of the lane’s own test modules that lacked an
import; the review reports them in F10.

## To Repeat It

With the review’s build tree (see [the packet’s README](../README.md) for how it was
made), its toolchain directory `TOOL` and an empty directory `HOME`:

```bash
python3 -I ../programs/r1399_schedule.py BUILD TOOL/bin HOME out/replay.jsonl QUEUE 26400 STOP
python3 -I programs/replay_final.py BUILD TOOL/bin HOME 2 out
python3 -I programs/replay_collect.py out/replay.jsonl ../programs/author-seconds.json \
    out SOURCE/lean/axioms.txt out/summary.json
```

`QUEUE` is a file of the 40 module names, cheapest first; `STOP` is a path whose
existence halts the scheduler between searches.
By the author’s log the searches cost 7.1 core-hours; here they cost 5.5.
