# Review Packet: Issue 1114, $s(26) = (7+3\sqrt2)/2$ (Stage 4 Blind Review, 2 December 2026)

The programs, receipts and freezes of review lane r1114 (bead `think-i6g0`) for
`docs/project/reviews/review-2026-12-02-li-1114-n26.md`.
The subject is Michael Lingzhi Li’s source
[MichaelLLi/packing-26-unit-squares](https://github.com/MichaelLLi/packing-26-unit-squares)
at `62c2534d67872d16757482f12a92a4a87c42ed75` (the issue’s pin) and
`00d2fe1acda53e1fc4da3621fb60673efae3a2f0` (tag `replay-complete-2026-11-27`); the
digests of every file of both are `programs/source-files-pin-62c2534.sha256` and
`programs/source-files-tag-00d2fe1.sha256`.
The source is not retained here; that is the import lane’s work.

## Order of Events

| Time (UTC) | Event | Commit |
| --- | --- | --- |
| 05:11:09 | plan frozen: `programs/review-plan.md`, `frozen/plan-frozen-digest.txt` | `d5279213cb` |
| 06:04:08 | ten clean-room programs frozen: `frozen/checker-frozen-digests.txt` | `9bfcc7c5d0` |
| 06:05 | first program of the source opened | — |
| 06:32:40 to 08:33:15 | sample window, board 28107/5000 | — |
| 06:53 | `programs/plan-amendment-1.md` | `45a785208b` |
| 08:00 | `programs/plan-amendment-2.md` | `9e15cc2d3d` |
| 08:33 to 09:10 | side case (10,12,13,18) through the frozen checker | — |
| 08:53 to 09:54 | sample windows of the three lower boards | — |
| 10:16:20 | findings frozen: `frozen/findings-frozen-digests.txt` | `d361601637` |

## Programs

Frozen before any program of the source was opened (they import nothing from the source
or from this repository; standard library only; run as `python -I` under CPython 3.14.7):

| Program | What it does |
| --- | --- |
| `r1114_check.py` | the certificate checker written from `docs/SPEC.md` and `docs/LEAF_SPEC.md` Section 5: exact integers, reasons 0, 1, 2, 4, three kinds of split, leaf `E`; with `--ext` the lines RHALF, RBINS and the leaf `H`, whose domain it writes and does not verify |
| `r1114_testset.py` | runs it on the source’s 18 test certificates and on folders of mutations |
| `r1114_selftest.py` | 44 synthetic certificates whose truth is derived by hand in its docstring |
| `r1114_mutate.py` | the mutations of controls K6 and K7 |
| `r1114_marks.py` | the mark property by an exact branch and bound |
| `r1114_cases.py` | symmetries, sets, orbits and the case tables |
| `r1114_packing.py` | a packing at angles 0 and 45 degrees, exactly in $\mathbb Q(\sqrt2)$ |
| `r1114_leaf.py` | the eight statements of a containment leaf, with outward-rounded integers |
| `r1114_lemma.py` | the catalogue position exactly, and a floating-point search that decides nothing |
| `r1114_order.py` | the sampling order |

Written after the freeze. They decide nothing; each docstring says what it drives:

| Program | What it does |
| --- | --- |
| `r1114_sample.py` | per sampled case: regenerate with the source’s engine, compare the digest, run `r1114_check.py` and the source’s `e1check` |
| `r1114_sample_summary.py` | counts of its JSON lines |
| `r1114_leaves_run.py` | `r1114_leaf.py` on the source’s published leaf-domain files; rebuilds the six banded grids and admits each only by its recorded digest |
| `r1114_leaves_lean.py` | `r1114_leaf.py` on the leaf domains in the source’s Lean data files |
| `r1114_cover.py` | the cover of the 51 side cases from the source’s tree table |
| `r1114_controls_e1.py`, `r1114_e1wrap.py` | the source’s `e1check` on the test certificates, the mutations and the synthetic certificates |
| `r1114_lean_facts.sh` | rebuilds one Lean exclusion fact as the source’s job script does and compares the `.olean` digest |
| `r1114_check_cpp.cpp` | a C++ transcription of `r1114_check.py`, tried for speed after the source’s checker had been read. It agrees with the Python program on the 44 synthetic certificates and the base test certificate and was 1.7 times faster, which changed nothing; no verdict of the review comes from it |

## How to Run

`SRC` is a clone of the source at the tag, `PY` the project interpreter, `P` this
folder’s `programs/`. The source’s binaries were built with
`g++ -O2 -std=c++17` (13.3.0) and GMP 6.3.0; their digests are
`out/source-binaries.sha256`.

```bash
$PY -I $P/r1114_cases.py --data $SRC/data --out cases.json
$PY -I $P/r1114_packing.py --coords $SRC/search/a1_local/coords_seven_tilt.json --out packing.json
$PY -I $P/r1114_marks.py --boards $SRC/data/boards.json --board 28107_5000 --out marks.json
$PY -I $P/r1114_testset.py table $SRC testset.json
$PY -I $P/r1114_selftest.py selftest.json
$PY -I $P/r1114_leaf.py --selftest
$PY -I $P/r1114_lemma.py --out lemma.json --coords $SRC/search/a1_local --samples 60 --moves 40000
$PY -I $P/r1114_order.py --table $SRC/data/cases_28107_5000.csv --side 28107/5000 --out order.json
$PY -I $P/r1114_sample.py --src $SRC --bin BIN --work WORK --board 28107_5000 --order order.json \
    --worker 1 --minutes 120 --out sample.jsonl --checker $P/r1114_check.py
$PY -I $P/r1114_leaves_run.py --table $SRC/recheck/trees_e1check2.csv --chk-root TREES \
    --grid out/grid-base-270.txt --headers TREES/L0/h1/cert_headers.json \
    TREES/L0/h1/cert_fheaders.json TREES/local/h1/headers.json \
    --status $SRC/data/cases_28107_5000_status.csv --out leaves.json
$PY -I $P/r1114_leaves_lean.py --dir $SRC/lean/Sq26Lean/Leaf/Data/F1 \
    --table $SRC/recheck/trees_e1check2.csv --out leaves-f1.json
$PY -I $P/r1114_cover.py --table $SRC/recheck/trees_e1check2.csv \
    --status $SRC/data/cases_28107_5000_status.csv --grid out/grid-base-270.txt --out cover.json --drop-one
```

`WORK/gen` holds copies of the source’s `exclusion/sqlib.py` and
`exclusion_L0/c5/c5lib.py` with the engines `engine`, `engine_v1`, `engine_v2`,
`engine_c5v1`, `engine_c5v3`; `TREES` is `records/trees_L0.zip` and
`records/trees_L0_local.zip` unpacked as `L0/` and `local/`.

**The side case.** The tree of case (10,12,13,18) was regenerated with the source’s
`independent_check/gen_f1.py`, given a folder with the Python files of `trees_f2/` and
`engine_f1` built from `endgame/engine_f1.cpp`, the problem file
`out/side-10_12_13_18-problem-file.json` assembled here, and the options
`--sel 0,1 --maxtime 3000 --keep`. Then
`r1114_check.py CERT --boards … --board 28107_5000 --unowned 10,12,13,18 --ext --leaves own.chk`
and `r1114_leaf.verify_chk` for the eight statements.

## What Each Receipt Says

| File in `out/` | Printed |
| --- | --- |
| `cases.json`, `cases-control-*.json` | `TABLES_COMPLETE`; the two controls `FAILURES_REPORTED` |
| `packing-*.json` | four times `PACKING_VALID ALL_CONTROLS_REFUSED` |
| `marks-*.prefreeze.json`, `marks-28_5.json` | `COVERED` on four boards with the version before the coarse first pass; `COVERED` on 28/5 with the frozen version, the same counts |
| `marks-control-*.json` | six times `UNCOVERED_POSE_FOUND` |
| `testset.json` | `TESTSET_AS_EXPECTED files=18 wrong=0` |
| `selftest.json`, `selftest-e1check.json`, `selftest-cpp.json` | 44 of 44 by `r1114_check.py`; `e1check` agrees on 36 of the 38 it can read; the C++ transcription on 44 |
| `lemma.json` | `NO_COUNTEREXAMPLE_FOUND` |
| `sample-*.jsonl`, `sample-summary.json` | the sample windows: 76 regenerated, 76 digests equal, 73 decided and accepted, 76 accepted by `e1check` |
| `sample-28107_5000-w2-stopped.jsonl`, `sample-28107_5000-stop.json` | the run stopped for amendment 1; the two certificates in progress at the end of the window |
| `sample-279_50-first-run-driver-error.jsonl`, `sample-1113_200-first-run-driver-error.jsonl` | the first three lines of a first run of these two windows that failed in the driver before any certificate was regenerated: the two record archives have no folder level. The driver was corrected and the windows rerun |
| `mutants-*.json`, `controls-e1check.json` | `ALL_FORCED_REFUSED` twice; `E1CHECK_AS_EXPECTED table_wrong=0 forced_accepted=0 disagreements=0` |
| `leaves-published.json` | `ALL_CHECKED_LEAVES_VERIFIED`: 1,764 leaves in 426 files |
| `leaves-f1-lean.json` | `ALL_LISTED_LEAVES_VERIFIED`: 2,591 leaves in 312 files |
| `cover.json` | `COVER_HOLDS_WHERE_CHECKABLE side_cases=51 covered=51` |
| `grid-base-270.txt` | the base grid, rebuilt with the source’s `make_spec.build_grid`; its digest `f84b50e5…` is the one 176 of the source’s header records carry |
| `side-10_12_13_18*.json`, `*.chk`, `*.jsonl` | the regeneration record, the problem file, both leaf-domain files and the result: digest equal, `ACCEPT`, eight of eight statements |
| `lean-facts.tsv` | two exclusion facts rebuilt with `.olean` digests equal to the source’s records; one stopped |
| `lean-build.log`, `lean-axioms.txt` | the build of the source’s Lean project without the facts (finished after the findings freeze): `Build completed successfully`; eleven theorems on `propext`, `Classical.choice`, `Quot.sound` |
| `source-binaries.sha256` | the digests of the source’s programs as built here |

## Freezes

```bash
sha256sum -c frozen/plan-frozen-digest.txt
sha256sum -c frozen/checker-frozen-digests.txt
sha256sum -c frozen/findings-frozen-digests.txt
```

`frozen/review-2026-12-02-li-1114-n26.frozen.md` is the review as it stood when the
findings were frozen, before the record at $n = 26$ and the earlier outside review were
read.
