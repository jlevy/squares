# Issue #1416, the Claim That s(476) = 22 by a Finite Covering Certificate (Stage 4 Blind Review, 24 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-24-de-winter-1416-s476-exact.md`](../../../../docs/project/reviews/review-2026-12-24-de-winter-1416-s476-exact.md).

Subject: issue [#1416](https://github.com/jlevy/squares/issues/1416) by `JoostdeWinter`,
which reports s(476) = 22 on a table for side 22 checked with the exact checker of issue
#1399’s source.

**The material is public and was read.** The complete run of the unmodified checker was
made here and ends in `PROVED: s(22^2-8) = s(476) = 22` with the author’s counts.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `JoostdeWinter/square-packing` at `97b89e9a519832ac046898290b77a35e8565c92a`, tree `4ec078cb73824be3ee0890d4bb112636e46cd68d`; folder `s476_proof`, tree `a56346d24ed97a4df2a94b2d212859521044d40b`, MIT |
| `original/certificates/cover_k22.txt` | SHA-256 `55854bd30375177610b2dcba338ffd6f64c43f125777fafbb15df06a0dc578ed` |
| `original/certificates/verify_exact.c` | SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc`; byte for byte `exact/verify_exact.c` of `asa20261224/squares-k2-minus-8` at `c393827610a703c1f017c534c4a9905e49971070` |
| `original/trials/side22-before.txt` | SHA-256 `9feda9d5356688a215b9ebaf40a2615b00db6388752ead496ffec0eaaf70a754`; the folder’s earlier, invalid table |
| `guide.xz`, and unpacked | SHA-256 `842af836b72c2f0ea77e63f58b0ac9ec394b27abe971b4bceb38f921b6e01b37`, `c00e35823dbbeff829bae74f90a85dbf21afacfa886564b2e7d5f5d617a1cc82` |
| asa.jp’s table for side 24 | `k24_k25/cover_k24.txt` at that pin, SHA-256 `8c2e7c319c57a6a060763c1ffe484814070b20c487d353c2b1818572209935ce` |
| Standing witnesses | `corpus/n-325-1024/witnesses/v1/manifest.json`, SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5` |

`out/identity.txt` has every other digest, the byte comparisons and the binaries built.

**This packet keeps none of the source’s files** (`OR-18`), apart from three diffs of
one or two lines each, `programs/fast-mutation-1.diff` to `fast-mutation-3.diff`, which
say how the three mutated copies of `src/cover.h` differ from it.
`programs/issue-1416.json` and `programs/issue-1416-comments.json` are the issue as
read. The planted tables are not kept: `out/plant.jsonl` and `out/crop.json` have their
SHA-256, and the programs below rebuild them.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, what must hold, controls and the register comparison, before the source was cloned | `8352d0756a` | `frozen/plan-frozen-digests.txt` |
| The lane’s table program, before any program, proof text or log of the folder was opened | `de19972786` | `frozen/checker-frozen-digests.txt` |
| Findings and every receipt, before the review was written | `c7b3e35ed3` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |

The header of `frozen/checker-frozen-digests.txt` says what had been done before that
freeze. `programs/r1416_table.py` gained one count after it, `cells_equal_and_not_zero`;
its digest in `frozen/findings-frozen-digests.txt` is of the version that wrote the
receipts.

## Programs

Frozen before the source was cloned:

- `programs/plan.md`, `programs/controls-plan.json`: what must hold (B1 to B8), controls
  D0 to D7, the limits, the disclosure.
- `programs/r1416_register.py`: the claim against the standing witnesses and
  `results.yaml`.

Frozen before the folder’s programs were opened:

- `programs/r1416_table.py`: reads a `FINITE` table as data; shape, range, symmetry,
  exact mass; the cut of a larger table to a smaller side; a cell-by-cell comparison of
  two tables. Modes `shape`, `crop`, `relate`.

Used unchanged from the two earlier packets:

- `../tessera-1405-review-2026-12-24/programs/r1405_spot.py`, `r1405_plant.py`,
  `r1405_diff.py`: the exact evaluator, the planted files, the differential test.
- `../asa-1399-review-2026-12-23/programs/r1399_measure.py`,
  `r1399_words.py`: the exact upright scan and the sampler; the word search.

Written after the freeze of the table program:

- `programs/r1416_wrap1399.py`: runs `r1399_measure.py` on a table with `K // 2` line
  rows; that program’s loader asks for 12.
- `programs/r1416_run_c.sh`: one run of compiled source code with an empty environment,
  no network interface and a limit of CPU-seconds.

Written after the folder’s `PROOF.md` and `src/` were read:

- `programs/r1416_fast_shim.c`: the bounds of the folder’s faster check under the names
  of asa.jp’s test harness, so that `r1405_diff.py` runs on them unchanged.
- `programs/fast-mutation-1.diff` to `fast-mutation-3.diff`: the changes that test that
  differential test.
- `programs/r1416_probe.py`: the exact measure at a position the folder’s search
  reports, with a short descent.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `identity.txt` | commits, trees, digests, byte comparisons, checksum lists, binaries |
| `register.json`, `family-below-22.json` | the claim against `main`; standing bounds at $k^2 - 8$ for $k$ from 4 to 21 |
| `shape-k22.json`, `spot-mass-k22.json`, `mass-k22.json` | the table’s shape, range, symmetry and mass, by three programs |
| `upright-k22.json`, `sample-k22.json`, `spot-k22.json` | every upright square; 400,000 sampled squares; 9,312 exact squares: none below 1 |
| `c/k22-complete.log` | **the complete run of the unmodified checker: `PROVED`** |
| `c/k22-zero-corner-col0.log`, `spot-k22-zero-corner.json` | D1 and D2: `REJECTED: open boxes`; 62 squares below 1 |
| `c/k22-asymmetric.log`, `c/k22-too-large.log`, `c/k22-negative.log` | D3: refused on reading |
| `c/k22-mass-477-col0.log` | D4: the mass line says $c = 7$ |
| `plant.jsonl`, `crop.json` | digests of the planted files and of the cut of side 24 |
| `diff-k22.json`, `diff-k22.log` | D6: the checker’s bounds against exact values |
| `relate-k24.json`, `relate-before.json`, `spot-k22-crop-of-k24.json` | D7: the table against asa.jp’s table for side 24 and against the earlier table |
| `upright-k22-trial-before.json`, `sample-k22-trial-before.json`, `spot-k22-trial-before.json` | the point checks on the earlier table: none below 1 |
| `fast/fast-search-trial-before.log`, `probe-trial-before.json`, `probe-k22-same-place.json` | the earlier table is invalid: the search’s rejection and a square of measure $1 - 1.37 \cdot 10^{-9}$; the final table at the same place |
| `fast/fast-replay.log`, `fast/fast-search.log`, `fast/fast-run-py.log` | the faster check: replay, search with the guide rebuilt, `run.py` as shipped |
| `fast/diff-fast-k22.*`, `fast/diff-fast-mutation-*.{json,log}` | the faster estimate against exact values, and the same on three mutated copies |
| `words.json` | the word search over the folder’s Lean files |

Each log under `c/` and the three C logs under `fast/` begin with the time, the binary,
the file and its SHA-256, and end with the CPU time and the exit code.
`SCRATCH/` in a log stands for the lane’s scratch directory.

## To Repeat

All Python is 3.14, standard library only for what reads source files, under
`python3 -I`. `SRC` is the folder `s476_proof` written out of Git at the pin, in a
directory of its own; `ASA` is asa.jp’s tree at its pin; `T` is
`SRC/original/certificates/cover_k22.txt`; `P5` and `P9` are the `programs/` directories
of the 1405 and 1399 packets.

```bash
python3 r1416_register.py MANIFEST.json packing/frontier/results.yaml out/register.json
python3 -I r1416_table.py shape T
python3 -I P5/r1405_spot.py mass T
python3 -I r1416_wrap1399.py P9/r1399_measure.py mass T 22
python3 -I r1416_wrap1399.py P9/r1399_measure.py upright T 22
python3 -I r1416_wrap1399.py P9/r1399_measure.py sample T 22 400000 1416 SAMPLE.json
python3 -I P5/r1405_spot.py spot T 1416 OUT.json SAMPLE.json

gcc -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  SRC/original/certificates/verify_exact.c -o verify_exact
OUT=DIR LIMIT=4500 ./r1416_run_c.sh k22-complete verify_exact T      # the complete run
python3 -I P5/r1405_plant.py zero-corner T PLANTED.txt               # also asymmetric,
OUT=DIR LIMIT=1200 ./r1416_run_c.sh NAME verify_exact PLANTED.txt 0 0  # too-large,
                                                                     # negative, mass-569

# in a copy of ASA/exact:
gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  -shared -fPIC test_exact.c -o test_exact.so
python3 -I P5/r1405_diff.py test_exact.so T 1416 1000 OUT.json

python3 -I r1416_table.py crop ASA/k24_k25/cover_k24.txt 22 CROP.txt
python3 -I r1416_table.py relate T ASA/k24_k25/cover_k24.txt

# the faster check
xz -dc SRC/guide.xz > guide.txt
gcc -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  SRC/src/replay.c -o replay && ./replay T guide.txt
gcc -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  SRC/src/search.c -o search && ./search T rebuilt.txt && cmp guide.txt rebuilt.txt
gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  -shared -fPIC -I SRC/src r1416_fast_shim.c -o fast_shim.so
R1416_GUIDE=guide.txt python3 -I P5/r1405_diff.py fast_shim.so T 1416 1000 OUT.json
python3 -I r1416_probe.py P5/r1405_spot.py SRC/original/trials/side22-before.txt \
  6727636772446208 20266198323159040 59310339246080 OUT.json
```

Timings seen here are in the review, under “What I Ran”.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
