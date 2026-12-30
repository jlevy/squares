# Issue #1512, the Claim That s(720) = 27 by a Covering Certificate, With Two Statements About Every Packing (Stage 4 Blind Review, 30 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-30-de-winter-1512-s720-exact-and-chains.md`](../../../../docs/project/reviews/review-2026-12-30-de-winter-1512-s720-exact-and-chains.md).

Subject: issue [#1512](https://github.com/jlevy/squares/issues/1512) by `JoostdeWinter`,
which reports $s(720) = 27$ on a table of mesh $1/24$ checked by a C program, a
wall-to-wall chain of 27 unturned squares in every packing of 720 in side 27, and that a
packing in a whole-number rectangle with at most two empty units has no turned square.

**The material is public and was read.** The folder’s driver, unmodified, was run here
in both of its arithmetic paths and ends in `PROVED: s(27^2-9) = s(720) = 27` with the
reporter’s counts.
The checker was read line by line and tested; the two hand proofs were
read step by step and their numbers recomputed.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `JoostdeWinter/square-packing` at `7577cdc91669bc8c8fbb7403019f7b5c915b40e2`, tree `6cf4b53e8fea5d8644fbd894a07c9e71f230916b`; folder `s720_proof`, tree `b92e4e1c3c2823431156ce396c28dbe15e718f8a`, 46 files |
| `side27.txt` | SHA-256 `4377dbe0ab417003666fd1c30e2d3ac9feaa6eea3d8fffe5705269c684c38da9` |
| `verify.c` | SHA-256 `37d5802a65dc63f04120a05d315560998800f28e775b1a694452d07b3ee8dca9` |
| `replay.py` | SHA-256 `d012e3cf06ee6e4e0a06323bd25b16787d2fa9df1dbf28e469418377fd6da2b2` |
| `CHAINS.md`, `ALIGNMENT.md` | SHA-256 `111859b35bde93cba862850a2d4078fa3397ec19cfb01e917a3f10b7d155933d`, `364d5de8700a9ab724b084f0f2f0e8ec6a306120925f0278beb76134973484fe` |
| `rectangle/cover_c9.txt` (asa.jp’s) | SHA-256 `21221da2e7aa658e97f1c7dca6bc50461cf09bc59fa7f1fcd4bf5d085af5d178` |
| asa.jp’s audited checker | `s476_proof/original/certificates/verify_exact.c` of the same repository, SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc` |
| Standing witnesses | `corpus/n-325-1024/witnesses/v1/manifest.json`, as `out/register.json` records |

`out/identity.txt` has every other digest, the checker’s relatives in the repository and
the binaries built.

**This packet keeps none of the source’s files** (`OR-18`), apart from 29 diffs of one
to six lines each, `programs/mutation-01.diff` to `mutation-29.diff`, which say how the
mutated copies of `verify.c` differ from it.
`programs/issue-1512.json` and `programs/issue-1512-comments.json` are the issue as read
on 30 December, when it had no comment.
The planted tables and the corpora of exact values are not kept: `out/planted.txt` and
`out/diff/corpora.txt` have their SHA-256, and the programs below rebuild them.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, what must hold and twelve controls, before any long run and before the proof notes and the table were read | `3464f79df8` | `frozen/plan-frozen-digests.txt` |
| Findings, programs and every receipt, before the review was finished | `bc2503d659` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |

`programs/controls-plan.json` says what of the source had been read before the first
freeze: its README, `Changes.md`, the driver, `verify.c` once, the two full logs and the
diffs of `verify.c` against its siblings.

## Programs

Frozen before the long runs:

- `programs/plan.md`, `programs/controls-plan.json`: what must hold, controls E0 to E11,
  the limits, the disclosure.

Used unchanged from the packet of the review of #1424,
`../karakus-1424-review-2026-12-24/programs/`:

- `r1424_spot.py`: reads a `FINITE` table of any mesh as data; shape, range, symmetry,
  exact mass; every upright square; exact measure of squares at points.
- `r1424_limit.py`: the limit of tilt to zero at every start of the mesh.
- `r1424_plant.py`: damaged and synthetic tables.

Written here, all after `verify.c` and the notes under `extend/` were read, except the
first two:

- `programs/r1512_register.py`: the claim against the standing witnesses and
  `results.yaml`, and the register entries the family statement is assembled from.
- `programs/r1512_facts.py`: every computed fact of `CHAINS.md` and `ALIGNMENT.md` from
  the two tables, written from the two texts before the folder’s own programs for them
  were opened.
- `programs/r1512_functions.py`: which top-level definitions of one C file occur in
  another, the same, changed or absent.
- `programs/r1512_shim.c`: includes the folder’s `verify.c` unchanged with `NO_MAIN` and
  exports its loader, `prepare`, `bound`, the two line bounds, `pairmin` and a walk of
  the search’s own tree.
- `programs/r1512_diff.py`: the bounds against exact values.
  Modes `corpus` and `holes` (boxes with exact values, kept so that every copy of the
  checker is judged on the same ones), `run`, `between`, `pairmin`.
- `programs/r1512_mutate.py`, `programs/mutation-NN.diff`: 29 copies of `verify.c` with
  one planted error each.
- `programs/r1512_matrix.sh`, `programs/r1512_tally.py`: every copy on one corpus in one
  arithmetic path; the table of violations.
- `programs/r1512_plant.py`: the damaged and synthetic tables the 1424 planter does not
  write.
- `programs/r1512_run_c.sh`: one run of compiled source code with an empty environment,
  no network interface and a limit of CPU-seconds.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `identity.txt` | commit, trees, the digests of the 46 files, the checker’s relatives, the binaries built |
| `register.json` | the claims against `main` |
| `table/shape-k27.json`, `table/upright-k27.json`, `table/limit-k27.json`, `table/spot-k27.json` | shape, range, symmetry and mass; every upright square; the least small-tilt limit on the mesh; 10,896 exact squares: none below 1 |
| `identity/functions.json`, `identity/functions-fast476.json` | `verify.c` definition by definition against asa.jp’s checkers and its siblings, and against de Winter’s faster check of #1416 |
| `facts/facts.json` | the numbers of `CHAINS.md` and `ALIGNMENT.md`, recomputed |
| `source/*.log` | the folder’s short programs, run here unmodified |
| `run/E-vector.log`, `run/E-scalar.log` | **the two complete runs of the unmodified driver, each ending in `PROVED` and `PASS`** |
| `planted.txt`, `damaged-scans.json` | every planted table: name, SHA-256, exact mass; the exact least values of the damaged ones |
| `controls/E5-*.log` | damaged tables in the search |
| `controls/E6-*.log` | damaged files refused on reading |
| `sanitize/E9-*.log` | the unchanged checker under sanitizers |
| `diff/corpora.txt` | SHA-256, seeds and sizes of the corpora of exact values |
| `diff/run/run-*.json` | the unchanged checker on each corpus, in each path |
| `diff/mutations.json` | violations of every copy on every corpus, with the first violation of each |
| `diff/between/*.json` | how far the copies M06, M15, M18 and M24 differ from the unchanged checker |
| `diff/pairmin/*.json` | `pairmin` against the least of its integrand |

Each log under `controls/` and `sanitize/` begins with the time, the binary, the file
and its SHA-256, and ends with the CPU time and the exit code.
`SCRATCH/` in a log stands for the lane’s scratch directory.

## To Repeat

All Python is 3.14, standard library only, under `python3 -I`. `SRC` is the folder
`s720_proof` written out of Git at the pin, in a directory of its own; `SPOT` is the
directory of the 1424 packet’s programs; `B` is a build directory; `P` is a directory
for planted tables. Run nothing from `SRC` with credentials or a network.

```bash
# the table, without the checker
python3 -I SPOT/r1424_spot.py shape SRC/side27.txt             # also upright
python3 -I SPOT/r1424_spot.py spot SRC/side27.txt 1512 OUT.json
python3 -I SPOT/r1424_limit.py scan SRC/side27.txt

# the record, the lineage of the checker, the facts of the two notes
python3 -I r1512_register.py MANIFEST.json results.yaml OUT.json
python3 -I r1512_functions.py SRC/verify.c OUT.json k2m8=AUDITED/verify_exact.c
python3 -I r1512_facts.py SPOT SRC/side27.txt SRC/rectangle/cover_c9.txt OUT.json

# the two complete runs, as the folder's README gives them, on one thread
cd SRC && env -i PATH=/usr/bin:/bin unshare -n python3 -IBu replay.py --threads 1
cd SRC && env -i PATH=/usr/bin:/bin unshare -n python3 -IBu replay.py --threads 1 --scalar

# one checker as the driver builds it, the damaged tables, the sanitizers
gcc -O3 -march=native -fopenmp -fsanitize=signed-integer-overflow,shift \
  -fsanitize-undefined-trap-on-error SRC/verify.c -o B/verify-vector   # -DQ24_SCALAR: scalar
python3 -I SPOT/r1424_plant.py block SRC/side27.txt 6 6 3 P/block66-3ppm.txt
python3 -I SPOT/r1424_plant.py line SRC/side27.txt 1 1 P/line1-1permil.txt
python3 -I r1512_plant.py large SRC/side27.txt P/large.txt
OUT=DIR LIMIT=900 ./r1512_run_c.sh NAME B/verify-vector P/block66-3ppm.txt 5 6
python3 -I SPOT/r1424_spot.py upright P/block66-3ppm.txt
python3 -I SPOT/r1424_limit.py scan P/block66-3ppm.txt
gcc -O1 -g -march=native -fsanitize=address,undefined -fno-sanitize-recover=all \
  SRC/verify.c -o B/verify-asan-vector
clang -O1 -g -march=native -DQ24_SCALAR -fsanitize-trap=all \
  -fsanitize=unsigned-integer-overflow,unsigned-shift-base,implicit-conversion,signed-integer-overflow,shift \
  SRC/verify.c -o B/verify-clang-unsigned-scalar
OUT=DIR LIMIT=3600 ./r1512_run_c.sh NAME B/verify-asan-vector SRC/side27.txt 0 0

# the bounds against exact values; BUILD is vector or scalar
gcc -O2 -march=native -fsanitize=signed-integer-overflow,shift \
  -fsanitize-undefined-trap-on-error -shared -fPIC -I SRC r1512_shim.c \
  -o B/shim-vector.so                                           # -DQ24_SCALAR: shim-scalar.so
python3 -I r1512_mutate.py SRC/verify.c MUT DIFFS
gcc ... -I MUT/M03 r1512_shim.c -o B/shim-vector-M03.so         # and M01 to M29, both paths
python3 -I SPOT/r1424_plant.py rough 8 24 5 P/rough-8.txt       # also stripe, level, pinhole
python3 -I r1512_plant.py lattice 8 24 P/lattice-8.txt
python3 -I r1512_diff.py SPOT corpus SRC/side27.txt B/shim-vector.so 1512 corpus-side27.json \
  2500 1500 600 2500 2000 2000 600                              # out/diff/corpora.txt has the others
python3 -I r1512_diff.py SPOT holes P/pinhole-8.txt B/shim-vector.so 1517 corpus-holes.json \
  3000 53 53
PY=python3 SPOT=SPOT ./r1512_matrix.sh B vector corpus-side27.json SRC/side27.txt RUNS
python3 -I r1512_tally.py RUNS mutations.json side27 rough stripe level lattice holes
python3 -I r1512_diff.py SPOT between corpus-side27.json B/shim-vector.so \
  B/shim-vector-M24.so SRC/side27.txt OUT.json
python3 -I r1512_diff.py SPOT pairmin B/shim-scalar.so SRC/side27.txt 1512 20000 OUT.json -30
```

Timings seen here are in the review, under “What I Ran”.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
