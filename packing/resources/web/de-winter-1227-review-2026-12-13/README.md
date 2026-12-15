# Review Packet: Issue #1227, a Candidate Proof That s(20) = 5

The retained programs, receipts and freeze records of the blind Stage 4 review lane
`r1227`, run on 2026-12-13 for
[the review](../../../../docs/project/reviews/review-2026-12-13-de-winter-1227-s20-optimality.md)
of issue [#1227](https://github.com/jlevy/squares/issues/1227) (import bead
`think-uu1r`). The subject is the folder `s20_proof` of `JoostdeWinter/square-packing`
at `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`. The source itself is not retained here;
its digests are in the review.

## Order of Work

Each freeze is a commit on the lane’s branch; its digests can be checked with
`sha256sum -c` from this directory.

| Step | When (UTC) | Commit | Record |
| --- | --- | --- | --- |
| Plan, controls and issue copy frozen, before any program of the source was read | 04:39:17 | `b7b74bf6df` | `frozen/plan-frozen-digests.txt` |
| Clean-room programs and their receipts frozen, before any program of the source was read | 05:00:39 | `1d094ec9d6` | `frozen/checker-frozen-digests.txt` |
| Findings frozen, before any program, audit note or log of the source was read | 05:01:36 | `cbd8b749cb` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |
| Source programs read; the source’s replay run at two workers | 05:02:13 to 05:18:52, then the quick checks |  | `replay/` |
| Review written |  |  | the review document |

Before the plan, the lane read the proof text and the shape of the data: the README, the
PDF, `Overview.md`, `Geometry.md`, `Paths.md`, `grid/Proof.md` and `corner/Proof.md`,
and the layouts of `data/`, one enclosure, `results/decisions.json` and `certs/`
(`programs/plan.md` lists them).

## Programs

All run under CPython 3.14.7 with `-I`, standard library only, exact
`fractions.Fraction` and integers, importing nothing from the source or from this
repository’s packages.
Pass source files as arguments; run from outside the source’s directory.

| Program | Decides | Usage |
| --- | --- | --- |
| `programs/r1227_orbits.py` | The orbit census of ordered mask pairs (D1) | `r1227_orbits.py OUT.json [--keys DECISIONS.json CASE-INDEX.csv]` |
| `programs/r1227_cover.py` | The base cover at every rotation (D2); a sampled probe of other point sets (M1) | `r1227_cover.py base OUT.json`, `r1227_cover.py sets OUT.json MOVES RACKS...` |
| `programs/r1227_paths.py` | The path-lemma hypotheses for every recorded path step, on the supplied enclosures (D3) | `r1227_paths.py DECISIONS.json ENCLOSURE_DIR OUT.json [--mutate KIND]` |
| `programs/r1227_corner.py` | The corner argument’s numeric inequalities and its untransposed table (D4) | `r1227_corner.py ENCLOSURE OUT.json` |
| `programs/r1227_selftest.py` | The planned controls and unit checks | `r1227_selftest.py SOURCE_DIR OUT.json` |

`programs/plan.md`, `programs/controls-plan.json` and `programs/issue-1227.json` are the
frozen plan, the controls stated before any run, and the issue as fetched.

## Receipts

| File | Program | Summary |
| --- | --- | --- |
| `out/orbits-r1227.json` | `r1227_orbits.py` | 6,787 orbits, Burnside equal; 76 of 76 named pairs least in orbit |
| `out/cover-base-r1227.json` | `r1227_cover.py base` | covered; 64 middle intervals, no bisection |
| `out/cover-sets-r1227.json` | `r1227_cover.py sets` | 141 sets, 257 angles each and quarter-turned, no failure (a sample) |
| `out/paths-r1227.json` | `r1227_paths.py` | 58 of 58 path steps; 41 of 41 path branches |
| `out/corner-r1227.json` | `r1227_corner.py` | 38 of 38 inequalities; untransposed table holds |
| `out/selftest-r1227.json` | `r1227_selftest.py` | 23 rows; K-P1 not as planned (see the review) |
| `replay/` | the source’s `reproduce.py`, `quick.py --dense`, `controls.py`, `grid_digest.py` | `PASS through final`; the stage logs and `audit.json`; the paths in them are the lane’s scratch directories |

## W1–W4 Addendum: Independent Clean-Room Re-Implementation (2026-12-15)

Added on branch `claude/intake-2026-12-15-review-1227-w1` to close Major Finding **F7**
and held work **W1**, **W2**, **W3**, and **W4** without modifying any frozen file
(`shasum -a 256 -c frozen/*-digests.txt` remains `16/16 OK`). Zero third-party source or
data files are stored here.

### W1–W4 Programs

| Program | Decides | Build / Usage |
| --- | --- | --- |
| `programs/w1_covers.cpp` | Exact `__int128` moving-frame polynomial cover prover for base cover, all 28 W1 displaced covers, all 141 auxiliary covers (`s20_proof/data/`), and 25 negative controls (W3) | `clang++ -std=c++17 -O3 -Wall -Wextra programs/w1_covers.cpp -o w1_covers && ./w1_covers --data-dir DATA --out out/w1_covers_receipt.json` |
| `programs/w1b_geom.hpp` | Clean-room C++17 `__int128` 2D convex hull, outward unit-box half-plane union clipping, exact rational uniform/nonuniform angle grids, and mark/exclusion primitives | Header included by `w1a_coverage.cpp` and `w1b_verify.cpp` |
| `programs/w1a_coverage.cpp` | Independent $D_4$ orbit census (6,787 reps, Burnside equal), exhaustive matching enumeration without stabilizer pruning, 5-stage sound filter (`g = 10, 20, 32, 64`, depth-3 bisection), positive & negative controls (W1a) | `clang++ -std=c++17 -O3 -Wall -Wextra -pthread programs/w1a_coverage.cpp -o w1a_coverage && ./w1a_coverage --ref-list ASSIGNMENTS --out-json out/w1a_coverage_receipt.json --threads 8` |
| `programs/w1b_verify.cpp` | Standalone elimination certificate verifier from raw marks alone (`v3`, `37-cases`, `11-cases`), `Q` enclosure exporter, and 10 strict tamper controls `C1`–`C10` (W1b) | `clang++ -std=c++17 -O3 -Wall -Wextra -pthread programs/w1b_verify.cpp -o w1b_verify && ./w1b_verify --mode 11 --review-dir DIR --export-q-dir Q_DIR --out out/w1b_11cases_receipt.json --threads 8` |
| `programs/w1_grid_corner.py` | Pure-Python 3.14.7 (`-I`, stdlib `fractions.Fraction`) verifier for 4 regenerated grid enclosures (1,024 matrices, 76,606 rows, 289 Farkas certs), corner row 6431 in both frames (25 analytic bounds), and 6 tamper controls (W2, W4) | `python3 -I programs/w1_grid_corner.py --q-dir Q_DIR --grid-cert-dir GRID_DIR --out out/w1_grid_corner_receipt.json` |

### W1–W4 Receipts

| File | Produced by | Summary |
| --- | --- | --- |
| `out/w1_covers_receipt.json` | `w1_covers` (`-O3`) | Base red & blue, 28/28 displaced red & blue, 141/141 auxiliary red & blue pass; 25/25 negative controls refused (`0.49 s`) |
| `out/w1a_coverage_receipt.json` | `w1a_coverage` (`-O3`, 8 threads) | 6,787 $D_4$ reps (Burnside equal); `44,108 -> 7,407 -> 1,681 -> 578 -> 161` survivors across 134 reps; `161/161` in $L$ (`0` outside); positive control survived (`79.3 s` wall / `9.45` CPU-min) |
| `out/w1b_controls_receipt.json` | `w1b_verify --mode controls` | `10/10` strict certificate tamper controls (`C1`–`C10`) refused |
| `out/w1b_v3_ours161_receipt.json` | `w1b_verify --mode v3` (125 W1a survivors) | `125/125` eliminated (`120` strict, `3` early-empty, `2` extra-sweep; `51.6 s` wall / `2.16` CPU-min) |
| `out/w1b_v3_priority403_receipt.json` | `w1b_verify --mode v3` (366 priority403) | `366/366` eliminated (`349` strict, `9` early-empty, `8` extra-sweep; `73.9 s` wall / `3.11` CPU-min) |
| `out/w1b_37cases_receipt.json` | `w1b_verify --mode 37` | `26/26` strict pass, zero no-ops (`53.8 s` wall / `3.39` CPU-min) |
| `out/w1b_11cases_receipt.json` | `w1b_verify --mode 11` | `11/11` strict pass, zero no-ops; 5 `Q` enclosures exported (`132.2 s` wall / `8.68` CPU-min) |
| `out/w1_grid_corner_receipt.json` | `w1_grid_corner.py` | 4 grids (`1,024` matrices, `76,606` rows, SHA-256 `0877c690...` exact match, `289/289` Farkas); corner 6431 passes both frames (`Y9_max <= 0.3501`, `25/25` analytic); `6/6` tamper controls refused (`1.9 s`) |
| `out/w1_ubsan_smoke.log` | UBSan + ASan builds (`-fsanitize=undefined,address`) | All 3 C++ binaries tested with zero sanitizer findings (exit 0) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
