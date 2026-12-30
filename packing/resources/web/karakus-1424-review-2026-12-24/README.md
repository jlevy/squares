# Issue #1424, the Claim That s(353) = 19, s(392) = 20 and s(433) = 21 by Covering Certificates on a Finer Mesh (Stage 4 Blind Review, 24 and 30 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-30-karakus-1424-s353-s392-s433-exact.md`](../../../../docs/project/reviews/review-2026-12-30-karakus-1424-s353-s392-s433-exact.md).

Subject: issue [#1424](https://github.com/jlevy/squares/issues/1424) by `Hakkush-07`,
which reports the three exact values on tables of mesh $1/48$ and $1/24$ checked by the
reporter’s own C verifier.

**The material is public and was read.** The folder’s driver, unmodified, was run here
over all three tables and both subdivisions and ends in `PASS: s(353) = 19`,
`PASS: s(392) = 20` and `PASS: s(433) = 21` with the reporter’s counts.
The verifier was read line by line and tested; the Lean deduction was built.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `Hakkush-07/square-packing` at `182e923753df4b49286f67a5726b23400e8812ce`, tree `6ed5a5bc6a6cb1f149fb387afcb28343ca5a6055`; folder `verification/external/eight-deletions`, tree `2d30df8f144257af979f15645f97c16f3aa53660`, 13 files |
| `cover_k19.txt` | SHA-256 `f2fd1c1bed682773db83b279fa4e107ca5d8b8949c2ce12384c2b5df85cabf58` |
| `cover_k20.txt` | SHA-256 `49e035fd26a5aed6b96421d79c6671b73d11fbcbfb4bc140f6820af75f326616` |
| `cover_k21.txt` | SHA-256 `97b49e87619689de6b9cfce2bae725a2488dbd318c16880e75588c4d99fd7365` |
| `cover.h`, `verify.c` | SHA-256 `871c0e65318ecde680754ed06edf27d444303205397885163c4d746e9a059d07`, `3a190a018e7921c38c81af1b1c03fd66c74408476bd33f6c83c4d315828462a0` |
| de Winter’s table for side 22 | `s476_proof/original/certificates/cover_k22.txt` of `JoostdeWinter/square-packing` at `97b89e9a519832ac046898290b77a35e8565c92a`, SHA-256 `55854bd30375177610b2dcba338ffd6f64c43f125777fafbb15df06a0dc578ed` |
| asa.jp’s audited checker | `exact/verify_exact.c` of `asa20261224/squares-k2-minus-8` at `c393827610a703c1f017c534c4a9905e49971070`, SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc` |
| Lean | `leanprover/lean4:v4.36.0`; Mathlib at `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |
| Standing witnesses | `corpus/n-325-1024/witnesses/v1/manifest.json`, as `out/register.json` records |

`out/identity.txt` has every other digest, what changed at the repository’s head since
the pin, and the binaries built.

**This packet keeps none of the source’s files** (`OR-18`), apart from thirteen diffs of
one to four lines each, `programs/mutation-01.diff` to `mutation-13.diff`, which say how
the mutated copies of `cover.h` differ from it.
`programs/issue-1424.json` and `programs/issue-1424-comments.json` are the issue as read
on 24 December, when it had no comment; the two comments it has now are described in the
review. The planted tables and the corpora of exact values are not kept:
`out/planted.txt` and `out/diff/corpora.txt` have their SHA-256, and the programs below
rebuild them.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, what must hold, controls and the register comparison, before the source was cloned (24 December) | `1f15cdbcd9` | `frozen/plan-frozen-digests.txt` |
| The lane’s table program and exact evaluator, before any program, proof text or log of the folder was opened (24 December) | `94de4aa6e9` | `frozen/checker-frozen-digests.txt` |
| Findings and every receipt, before the review was finished (30 December) | `dc15736790` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |

The header of `frozen/checker-frozen-digests.txt` says what had been done before that
freeze. The lane stopped after it and was resumed six days later; the review says what
it had seen of the record by then.
`programs/plan.md` carries the limits of the first brief (5 CPU-hours); the second brief
set 20.

## Programs

Frozen before the source was cloned:

- `programs/plan.md`, `programs/controls-plan.json`: what must hold (B1 to B12),
  controls E0 to E10, the limits, the disclosure.
- `programs/r1424_register.py`: the claim against the standing witnesses and
  `results.yaml`.

Frozen before the folder’s programs were opened:

- `programs/r1424_spot.py`: reads a `FINITE` table of any mesh as data; shape, range,
  symmetry, exact mass; every upright square; exact measure of squares at points; the
  comparison of two tables. It is the evaluator of the 1405 packet with the mesh read
  from the header. Modes `shape`, `upright`, `spot`, `same`, `relate`.
- `programs/r1424_run_c.sh`: one run of compiled source code with an empty environment,
  no network interface and a limit of CPU-seconds.

Written after `PROOF.md`, `cover.h`, `verify.c` and the driver were read:

- `programs/r1424_limit.py`: the limit of tilt to zero at every start of the mesh
  (`scan`); exact tilted squares that approach it (`approach`); one square (`pose`).
- `programs/r1424_plant.py`, `programs/r1424_planted.sh`: the damaged, cut, coarsened and
  synthetic tables, and one script that rebuilds all of them.
- `programs/r1424_shim.c`: includes the folder’s `verify.c` unchanged and exports its
  loader and its bound functions.
- `programs/r1424_shim_asa.c`: the same names over asa.jp’s `verify_exact.c`, unchanged.
- `programs/r1424_diff.py`: the bounds against exact values. Modes `corpus`, `pinhole`,
  `curve` (boxes with exact values, kept so that every copy of the verifier is judged on
  the same ones), `run`, `between`, `deep`, `pairmin`, `versus`.
- `programs/r1424_mutate.py`, `programs/mutation-NN.diff`: thirteen copies of `cover.h`
  with one planted error each.
- `programs/r1424_matrix.sh`, `programs/r1424_tally.py`: every copy on one corpus; the
  table of violations.
- `programs/r1424_axioms.lean`: prints the statements and the axioms of the theorems.

Used unchanged from an earlier packet:

- `../asa-1399-review-2026-12-23/programs/r1399_words.py`: the word search over Lean
  files.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `identity.txt` | commits, trees, digests, the head against the pin, the ancestors, binaries |
| `register.json` | the claim against `main` (24 December) |
| `table/shape-k*.json`, `table/upright-k*.json`, `table/spot-k*.json` | shape, range, symmetry and mass; every upright square; 31,301 exact squares: none below 1 |
| `table/limit-k*.json`, `table/approach-k*.json`, `table/poses.json` | the least small-tilt limit on the mesh; tilted squares that reach it; the exact values `PROOF.md` states |
| `table/relate-*.json`, `table/same-k22.json` | each table against the cut of the one above; the evaluator against the 1405 packet’s on side 22 |
| `run/driver-all.log` | **the complete run of the unmodified driver: six subdivisions, three `PASS` lines** |
| `run/E0-asan-primary-k20.log`, `run/E0-asan-primary-k19.log` | the primary verifier under the address sanitizer |
| `planted.txt` | every planted table: name, SHA-256, exact mass |
| `damaged/limit-*.json`, `damaged/upright-*.json`, `damaged/shape-*.json`, `damaged/spot-cut21-m12.json` | exact least values of the damaged tables, of the cut of side 22 to side 21, and of the greatest tables of mesh 12 below the certificates |
| `controls/E2-*.log` | damaged tables the search refuses, and the one it accepts |
| `controls/E6-*.log` | damaged files refused on reading; the driver’s refusal of a changed file |
| `diff/corpora.txt` | SHA-256 of the corpora of exact values |
| `diff/run-*.json` | the unchanged verifier on each corpus |
| `diff/mutations.txt`, `diff/mutations.json` | violations of every copy on every corpus, with the first violation of each |
| `diff/between-M09-*.json` | how far the copy without time padding differs from the unchanged verifier |
| `diff/deep-k*.json` | the boxes nearest a violation, at 59 points each |
| `diff/pairmin-k*.json`, `diff/pairmin-k*-M05.json` | `pairmin` against the least of its integrand |
| `diff/versus-k19.json`, `diff/versus-k20.json` | this verifier against asa.jp’s on one measure at two meshes |
| `lean/build.log`, `lean/axioms.log`, `lean/check.log`, `lean/words.json` | the Lean build, the statements and axioms, the masses by `Check.lean`, the word search |

Each log under `controls/` and the two sanitizer logs begin with the time, the binary,
the file and its SHA-256, and end with the CPU time and the exit code.
`SCRATCH/` in a log stands for the lane’s scratch directory.

## To Repeat

All Python is 3.14, standard library only, under `python3 -I`. `SRC` is the folder
`verification/external/eight-deletions` written out of Git at the pin, in a directory of
its own; `T` is a directory with the three tables and de Winter’s `cover_k22.txt`; `ASA`
is asa.jp’s `exact/` at its pin; `B` is a build directory.
Run nothing from `SRC` with credentials or a network.

```bash
# the tables, without the verifier
python3 -I r1424_spot.py shape T/cover_k20.txt                 # also upright
python3 -I r1424_spot.py spot T/cover_k20.txt 1424 OUT.json
python3 -I r1424_spot.py relate T/cover_k19.txt T/cover_k20.txt
python3 -I r1424_limit.py scan T/cover_k20.txt
python3 -I r1424_limit.py approach T/cover_k20.txt 5 3         # the place scan reports
python3 -I r1424_limit.py pose T/cover_k20.txt 7/10 18/5 1/3

# the complete run, as the folder's README gives it
env -i PATH=/usr/bin:/bin unshare -n python3 -IBu SRC/verify.py --all --jobs 1

# one verifier, and the damaged tables
gcc -std=gnu11 -O3 -DBOARD=20 -DALTERNATE=0 -fsanitize=signed-integer-overflow,shift \
  -fsanitize-undefined-trap-on-error SRC/verify.c -o B/primary_k20
PY=python3 ./r1424_planted.sh T PLANTED > planted.txt
OUT=DIR LIMIT=1500 ./r1424_run_c.sh NAME B/primary_k20 PLANTED/block44-30ppm-k20.txt
gcc -std=gnu11 -O2 -g -DBOARD=20 -DALTERNATE=0 -fsanitize=address,undefined,bounds \
  -fno-sanitize-recover=all SRC/verify.c -o B/asan_primary_k20
ASAN_OPTIONS=detect_leaks=0 B/asan_primary_k20 T/cover_k20.txt

# the bounds against exact values; K is 19, 20 or 21
gcc -O2 -DBOARD=K -DALTERNATE=0 -fsanitize=signed-integer-overflow,shift \
  -fsanitize-undefined-trap-on-error -shared -fPIC -I SRC r1424_shim.c -o B/shim_kK.so
python3 -I r1424_mutate.py SRC MUT DIFFS
gcc ... -I MUT/M03 r1424_shim.c -o B/shim_kK_M03.so             # and M01 to M13
python3 -I r1424_diff.py corpus T/cover_k20.txt B/shim_k20.so 1424 corpus-k20.json \
  3000 3000 1500 3000
python3 -I r1424_diff.py pinhole PLANTED/pinhole-k20.txt B/shim_k20.so 1424 \
  pinhole-k20.json 300                                          # side 19: 200
python3 -I r1424_diff.py corpus PLANTED/rough-k20.txt B/shim_k20.so 1424 rough-k20.json \
  1000 3000 500 0                                               # side 19: 300 1500 200 0
python3 -I r1424_diff.py curve PLANTED/flat-k20.txt B/shim_k20.so 1424 \
  curve-flat-k20.json 1500                                      # also level, and T
python3 -I r1424_diff.py curve PLANTED/stripe-k20.txt B/shim_k20.so 1424 \
  curve-stripe-k20.json 3000 3                                  # side 19: 1500 3
PY=python3 ./r1424_matrix.sh B corpus-k20.json T/cover_k20.txt 20 RUNS
python3 -I r1424_tally.py RUNS mutations.json k20 pinhole-k20 rough-k20
python3 -I r1424_diff.py between corpus-k20.json B/shim_k20.so B/shim_k20_M09.so \
  T/cover_k20.txt OUT.json
python3 -I r1424_diff.py deep corpus-k20.json B/shim_k20.so T/cover_k20.txt OUT.json \
  150 1424
python3 -I r1424_diff.py pairmin B/shim_k20.so T/cover_k20.txt 1424 20000 OUT.json

# against the audited checker, on the cut of side 22
gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  -shared -fPIC -I ASA r1424_shim_asa.c -o B/shim_asa.so
python3 -I r1424_diff.py corpus PLANTED/cut20-m24.txt B/shim_k20.so 1424 \
  corpus-cut20.json 1000 1000 500 1000                          # side 19: 600 600 300 600
python3 -I r1424_diff.py versus corpus-cut20.json B/shim_k20.so PLANTED/cut20-m24.txt \
  B/shim_asa.so PLANTED/cut20-m12.txt OUT.json

# Lean, in the repository written out of Git at the pin, after `lake exe cache get`
lake build SquarePacking.Finite.EightDeletions
lake env lean r1424_axioms.lean
lake env lean --run verification/external/eight-deletions/Check.lean
```

Timings seen here are in the review, under “What I Ran”.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
