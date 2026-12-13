# Review Packet: Issue #1224, Eight Strict Lower Bounds at 53, 55 to 58, 161, 188 and 217 (Stage 4 Blind Review, 13 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1224` (import bead
`think-n0x7`) for
[`docs/project/reviews/review-2026-12-13-de-winter-1224-eight-lower.md`](../../../../docs/project/reviews/review-2026-12-13-de-winter-1224-eight-lower.md).
The subject is `attachments/eight-lower-bounds.zip` (2,874,872 bytes, SHA-256
`93120484bd110a91fc5e7d7829970f88caa0d0cac57e169b577da1730289cfdb`) in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`. The same lane reviewed issue #1225
with the same programs; its receipts are in
[`../de-winter-1225-review-2026-12-13/`](../de-winter-1225-review-2026-12-13/README.md).

The packet retains none of the source’s files and nothing derived from them beyond the
receipts of the programs run here: the scaled and padded fields of the controls are not
kept, and each control’s program regenerates them.

## The Order of Work

Three freezes, each a commit on the lane’s branch before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each against the files as they
stood then; Git history holds the rest.

| Freeze | Commit, UTC | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `17b5c1a876`, 2026-12-13 04:39 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1224.json` | every program of the package except the four r1185 files; `r1185_common.py`, `r1185_cover.py` and most of `r1185_decide.py` |
| `frozen/checker-frozen-digests.txt` | `edb5de8ee2`, 2026-12-13 04:45 | the six clean-room programs and `out/selftest.json` | the same; the programs had run only on synthetic fields and on the structure of the field files |
| `frozen/findings-frozen-digests.txt` | `dba06250e8`, 2026-12-13 05:33 | the receipts, the three later programs and the runner scripts by digest; both review documents as drafted, by the commit | every program of the package except the four r1185 files, and any earlier review of these results |

Every replay, check and control ran between the second freeze and the third.
After the third, the lane read the package’s programs and ran its quick checks once
(`out/source-quick.log`).

## Programs

All of them use the Python 3.14 standard library and one C file (`r1224_fcap.c`, a float
search kernel that decides nothing), import nothing from the source or from this
repository’s packages, and sit outside the linted tree as archived review programs.
The replays ran this repository’s
[`r1185_decide.py`](../de-winter-n161-n188-1185-review-2026-12-10/programs/r1185_decide.py),
unchanged.

| Program | Frozen before the replays | What it does |
| --- | --- | --- |
| `r1224_field.py` | yes | Strict reader of a field file; the premises in exact rationals; the eight-fold expansion with multiplicity |
| `r1224_exact.py` | yes | Exact capture of a rotated square by polygon clipping in `Fraction`; the tree of tangent bins, $z$, $B = 1 - 2z$ and the bin rule; $\rho(t)$ |
| `r1224_fcap.c` | yes | Float capture of a rotated square, for the search only |
| `r1224_sample.py` | yes | `premises`, `exact` at listed poses, and `search`: float local minima from grids, from given starts and at random, each minimum evaluated exactly |
| `r1224_rebuild.py` | yes | The 161 and 188 fields rebuilt from the lifted fields of the #1185 review and compared row for row |
| `r1224_selftest.py` | yes | Nine self-tests on synthetic fields, K0a to K0h |
| `r1224_receipts.py` | no | `compare` with the author’s receipts; `leaves`, the leaf digests and the bin rule from the leaf lists; `poses` and `check` for K5 and K6; `summary`; `compact`, which shrinks a receipt for this packet and decides nothing |
| `r1224_controls.py` | no | The mutated fields of K1 (`scale`), K2 (`pad`), K3 and K4, the choice of K1’s and K2’s squares (`plan`), and the corner square |
| `r1224_cover.py` | no | The cover of each cell by the replay’s leaves, exactly, by a walk down the tree; `--drop` removes one leaf, as a control |
| `run-*.sh` | no | The runner scripts as run, with this host’s scratch paths |

What did not go to plan is in the review’s
[Things That Did Not Go to Plan](../../../../docs/project/reviews/review-2026-12-13-de-winter-1224-eight-lower.md#things-that-did-not-go-to-plan):
three programs written after the checker freeze, a second, denser float search, and K2
at eight levels stopped after 2 minutes 48 seconds and rerun at two.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `G` this packet’s `programs/`, `R` the #1185
packet’s `programs/`, `W` a scratch directory and `PKG` an extraction of the archive in
a directory of its own.
For each `N` in 53, 55, 56, 57, 58:

```bash
F=PKG/fields/N.json.gz
$PY $G/r1224_selftest.py $W/selftest $W/selftest.json
$PY $R/r1185_decide.py $F --sigma none --levels 8 --lowest 40 --workers 2 --workdir $W/wN --out $W/decide-N.json
$PY $G/r1224_receipts.py compare $W/decide-N.json PKG/checks/direct-N.json.gz --out $W/compare-N.json
$PY $G/r1224_receipts.py leaves $W/decide-N.json $W/wN --out $W/leaves-N.json
$PY $G/r1224_cover.py $W/decide-N.json $W/wN --out $W/cover-N.json
$PY $G/r1224_receipts.py poses $W/decide-N.json --out $W/poses-N.json
$PY $G/r1224_sample.py exact $F --poses $W/poses-N.json --out $W/exact-N.json --workers 2
$PY $G/r1224_receipts.py check $W/exact-N.json --out $W/check-N.json
$PY $G/r1224_sample.py premises $F --n N --side T --out $W/premises-N.json
```

`run-a.sh` to `run-d.sh` give the remaining commands as run: the premises at 161, 188
and 217 and K4 (`run-b.sh`, with `r1224_rebuild.py` for S2), K3 (`run-k3.sh`), the two
searches and the corner square (`run-c.sh`, `run-c2.sh`), and K1 and K2 (`run-d.sh`).
`r1185_decide.py` compiles `r1185_bnb.c` with
`gcc -O2 -std=c11 -ffp-contract=off -fno-fast-math` into its work directory.

The package’s own quick checks ran after the findings freeze, with an empty environment
and a 900-second cap, from `COPY`, a copy of `PKG`, with `REPO` this repository:

```bash
cd COPY && env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp timeout 900 \
  REPO/packing/.venv/bin/python3 -IBu verify.py --quick
```

These programs are review-packet checks retained under `epistemics.md` (“Every Run’s
Code Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | 9 of 9 self-tests, before the checker freeze |
| `decide-N.json.gz`, `decide-N.log`, `decide-N.time` | The r1185 replays at 53, 55, 56, 57, 58: 196 of 196 cells `DECIDED` each; compacted |
| `compare-N.json` | Each replay equals the author’s `checks/direct-N.json.gz` in every field but CPU |
| `leaves-N.json` | Every cell’s leaf digest recomputed; every bin used satisfies the bin rule exactly |
| `cover-N.json`, `cover-drop-55-*.json` | Every cell covered, no gap; one leaf removed, a gap each time (6 of 6) |
| `exact-N.json.gz`, `check-N.json` | K5 (120 of 120 equal) and K6 (588 cores, never below the estimate); exact values compacted to digests |
| `premises-N.json` | Premises of all eight fields, true |
| `rebuild-161.json`, `rebuild-188.json` | The final fields equal the rebuilt ones, row for row |
| `search-N.json.gz`, `search2-N.json.gz`, `corner-exact-N.json` | The two float searches and the corner square, every minimum evaluated exactly; none below 1 |
| `limiting-exact-N.json` | The positions of `checks/limiting-polynomials.json` read as unit squares (F5) |
| `plan-N.json`, `k1-*`, `k2-*` | K1 and K2: r1185’s verdict and the exact square under the mutated field |
| `k3-r1185-N.json`, `k3-premises-N.json`, `k4-N.json` | K3 and K4: refused |
| `summary.json` | One row per count, from the receipts above |
| `run-*.log`, `replay-run.log` | The logs of the runs |
| `source-quick.log` | The package’s `verify.py --quick`, after the findings freeze: exit 0, 51 CPU-seconds |

The per-cell leaf lists (8 to 14 MB a count with the work files) and the exact rationals
of every pose are not retained; each cell’s record carries the SHA-256 of its list, each
pose the SHA-256 of its exact value, and a rerun regenerates both.

Total cost: about 1,075 CPU-seconds (0.30 CPU-hours): 705 for the five replays, about
320 for this review’s checks and controls, and 52 for the package’s quick checks after
the freeze. With #1225’s, the lane spent about 0.8 CPU-hours.

## Validation Addendum (2026-12-13)

Follow-up validation for beads `think-35wp` (217) and `think-u5ps` (161 and 188) ran the
three held whole-board `r1185_decide.py` checks (`--sigma none --levels 8 --lowest 40
--workers 6`) on Apple Silicon (`arm64-apple-darwin25.5.0`, CPython 3.14.7 with `-I`,
Apple clang 21.0.0 `-O2 -std=c11 -ffp-contract=off -fno-fast-math`), followed by this
packet’s unchanged `r1224_receipts.py`, `r1224_cover.py`, `r1224_sample.py` and
`r1224_controls.py` checks. Nothing in `frozen/`, `programs/` or `out/` was modified;
all new compacted receipts and logs sit under `out-validation-2026-12-13/`.

| File in `out-validation-2026-12-13/` | Result |
| --- | --- |
| `decide-N.json.gz`, `decide-N.log` | Whole-board `DECIDED` at 161 (576/576 cells, 174,852 leaves, 1,452.4 CPU-s), 188 (676/676 cells, 211,398 leaves, 1,870.0 CPU-s) and 217 (784/784 cells, 255,192 leaves, 2,236.6 CPU-s) |
| `compare-217.json` | 217 replay equals the author’s `checks/direct-217.json.gz` in every cell and field except CPU (161 and 188 have no author whole-board receipt) |
| `leaves-N.json` | All leaf digests recomputed (0 mismatches); all 864 (161), 1,128 (188) and 1,901 (217) distinct bins pass the exact bin rule ($z \le 7/10000$) |
| `cover-N.json`, `cover-drop-N-*.json` | Exact rational cover with 0 gaps on all three counts; removing one leaf yields 65,536 gaps on each (3 of 3) |
| `exact-N.json.gz`, `check-N.json` | K5 (120/120 exact unit squares equal per count) and K6 (1,728, 2,028 and 2,352 core poses, exact always above estimate by $+1.46 \times 10^{-11}$ to $+2.49 \times 10^{-11}$) |
| `plan-N.json`, `k1-*`, `k2-*`, `k3-*` | Negative controls K1 (`REFUTED` at 161 and 188, `NOT_DECIDED` at 217), K2 (`REFUTED` at all three) and K3 (`PREMISES_FAIL` / `ok=false` at all three) |
| `summary.json` | Consolidated validation summary across 161, 188 and 217 |

Validation branch-and-bound cost: 5,559.0 CPU-seconds (1.54 CPU-hours) across the three
whole-board runs, plus about 10 CPU-minutes for the exact K5/K6 samples, cover checks
and negative controls. Full details are in the review’s
[Validation Addendum (2026-12-13)](../../../../docs/project/reviews/review-2026-12-13-de-winter-1224-eight-lower.md#validation-addendum-2026-12-13).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
