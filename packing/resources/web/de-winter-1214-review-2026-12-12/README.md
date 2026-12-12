# Review Packet: Issue #1214, a Refined Packing of 210 Unit Squares With an Exact Rational Certificate (Stage 4 Blind Review, 12 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1214` (import bead
`think-ujbp`) for
[`docs/project/reviews/review-2026-12-12-de-winter-1214-n210-upper.md`](../../../../docs/project/reviews/review-2026-12-12-de-winter-1214-n210-upper.md).
The subject is two data files in the folder `n210` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `4336db053ee766f2c1e9a74cd157ffd6086234d4` (MIT by the root `LICENSE` and the
root README).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n210/rational/n210.cert` | 98,786 | `36f5531767fd32936843854e651a72c6ecc9cf4ea8d78e0d0193c614f87db39e` |
| `n210/witnesses/n-210.yaml` | 151,779 | `5840aec195fa8fe04e7c669d168a337722f687bfc44624e65e43d60d23896a55` |

`out/source-files.json` gives the digest and size of each of the 25 files of the folder
and of `LICENSE`, and the one commit that added the folder.
The packet retains none of the source’s files: only digests, this lane’s programs and
their receipts.

## The Order of Work

Three freezes, each a commit pushed before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC, by the commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-12 04:02:00 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1214.json`, the five programs reused from lane r1198, `out/selftest-r1198.json` | Anything in the source repository at or after the commits reviewed for #1198; the clone had not been made |
| `frozen/checker-frozen-digests.txt` | 2026-12-12 04:07:23 | `r1214_forms.py`, `r1214_check.py`, `r1214_controls.py`, `r1214_selftest.py`, `out/selftest-r1214.json` | Every program, README, note and replay log of the folder `n210`; the programs had run on synthetic inputs only |
| `frozen/findings-frozen-digests.txt` | 2026-12-12 04:14:50 | `frozen/findings.txt`, the receipts of the check, the controls and the register comparison, `r1214_measure.py`, `out/source-files.json` | The same, and `inputs/`, `algebraic/`, `replay/` and both licence files |

**What was reused.** `r1198_exact.py`, `r1198_check.py`, `r1198_controls.py`,
`r1198_selftest.py` and `r1198_compare.py` are byte-identical copies from
[`../de-winter-1198-review-2026-12-11/`](../de-winter-1198-review-2026-12-11/README.md).
The first four were frozen on 11 December at 07:06 UTC, before any program of this
author was read for that review; the fifth at 07:14 UTC, before the same.
Their self-tests were re-run here before the first freeze, and the receipt is
byte-identical to that packet’s `out/selftest.json`.

**What this lane knew of the author’s programs.** Lane r1198 read `verify_exact.py` and
`check_area.py` of the folders `n298` and `n264` after its own findings freeze, and its
review describes them.
The four `r1214` programs of the second freeze were written with that review in the
repository, and before anything of the folder `n210` but the two data files had been
opened.

Between the first and second freeze the two data files were written out of the clone
with `git cat-file` and looked at as data, for the two readers.
The comment line that opens `rational/n210.cert` was seen then; it states the row layout
and says “See README”.
The description of import bead `think-ujbp` was read 25 seconds after the first freeze:
it states the pin, three digests, the commit time, that the source is MIT with Evan
Daniel’s notice for two verifiers, and the issue’s claim.

## Programs

All of them use the Python 3.14 standard library, import nothing from the source or from
this repository’s packages, and sit outside the linted tree as archived review programs.

| Program | Frozen before the source’s programs for 210 were read | What it does |
| --- | --- | --- |
| `r1198_exact.py` | yes, on 11 December; digest in the first freeze | Exact scalars; a square as four exact corners; method A (separating edge normals); method B (bounding boxes, Sutherland–Hodgman clipping, shoelace area); the decision of one packing; the exact comparison of two forms |
| `r1198_check.py`, `r1198_controls.py`, `r1198_selftest.py` | yes, on 11 December; digests in the first freeze | The check and the controls of lane r1198, which the drivers below build on, and its 62 self-tests |
| `r1198_compare.py` | yes, on 11 December; digest in the first freeze | A packing against another: nearest centres under 32 placements, in binary64. A measurement; it decides nothing |
| `r1214_forms.py` | yes, second freeze | Strict readers of the two layouts: the tangent certificate (`x y t` rows under an `n S` header) and the centre-basis YAML with one-line lists; the square a tangent or a basis gives |
| `r1214_check.py` | yes, second freeze | Both forms decided by both methods, the forms compared, each basis against its tangent, the side against the issue’s two decimals |
| `r1214_controls.py` | yes, second freeze | Controls K1 to K10 of `controls-plan.json` on both forms |
| `r1214_selftest.py` | yes, second freeze | 74 tests on synthetic inputs: controls K0h to K0j for the readers and the two forms, K0k for the check and controls programs end to end |
| `r1214_measure.py` | yes, third freeze; written after the checker ran | The shape of the certificate; the least margin against the project verifier’s gap, as rationals; the packing against T-370 square by square. A measurement |
| `r1214_post.py` | no | Written after the source’s programs were read: the source’s “close pairs” counted from this lane’s reading; `inputs/previous.cert` decided by the frozen checker; the source’s stored first contact of T-370 against the maintained tool’s; the squares the issue names |

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory, and `D` a directory of its own holding the files written out of a
`git clone --no-checkout` of the source with `git cat-file blob 4336db05:n210/PATH`:
`rational/n210.cert`, `witnesses/n-210.yaml`, and for the last program
`inputs/previous.cert` and `inputs/comparison.json`. `T370` is
`packing/resources/web/geiserx-exact-1037-2026-11-22/source/rational/n210.cert.gz`.

```bash
$PY $P/r1198_selftest.py $W/selftest-r1198.json $W/st1198
$PY $P/r1214_selftest.py $W/selftest-r1214.json $W/st1214
$PY $P/r1214_check.py    $D/n210.cert $D/n-210.yaml 210 $W/check-n210.json \
  14.971210632445025053223527 14.971210632446
$PY $P/r1214_controls.py $D/n210.cert $D/n-210.yaml 210 $W/controls-n210.json \
  14.971210632446 14.971210632445025053223527 $T370
R=packing/resources/web
$PY $P/r1198_compare.py $W/compare.json \
  issue-1214=evandcert:$D/n210.cert T-370=evandcert:$T370 \
  T-317=evandcert:$R/mishapolk-issue1009-2026-11-16/source/certificates/0000-0999/n210.cert \
  T-098=evandcert:$R/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-210.cert \
  W-known-best-n210=cbyaml:packing/witnesses/known-best/n-210.yaml -- \
  issue-1214:issue-1214 T-370:W-known-best-n210 issue-1214:T-370 issue-1214:T-317 \
  issue-1214:T-098 T-370:T-317
$PY $P/r1214_measure.py $D/n210.cert $T370 $W/sqpack-witness-verify-gmp-n210.json \
  $W/contraction-n210-T370-vs-issue1214.json $W/measure-n210.json
$PY $P/r1214_post.py $D/n210.cert $D/previous.cert $T370 $D/comparison.json \
  $W/contraction-n210-T370-vs-issue1214.json $W/post-n210.json \
  14.9712106324450250532235266384320632392196466008420051943561923630647222794173259 \
  14.9712106324450250532235266384320632392196466008420051943561923630647222794173280
```

The project’s own tools, from `packing/`:

```bash
.venv/bin/packing-witness verify $D/n-210.yaml --rational-backend gmp --json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 210 \
  'T-370=evand-cert:resources/web/geiserx-exact-1037-2026-11-22/source/rational/n210.cert.gz' \
  --against "issue-1214=evand-cert:$D/n210.cert" --out $W/contraction-n210-T370-vs-issue1214.json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 210 \
  "issue-1214=evand-cert:$D/n210.cert" --out $W/contraction-n210-issue1214.json
uv run --frozen --all-extras --group dev python -m devtools.measure_identity --n 210 \
  "issue-1214=evand-cert:$D/n210.cert" \
  'T-370=evand-cert:resources/web/geiserx-exact-1037-2026-11-22/source/rational/n210.cert.gz' \
  'T-317=packet:mishapolk-issue1009-2026-11-16' 'T-174=packet:pingyou-pr574-certificates-2026-10-13' \
  'T-098=evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-210.cert' \
  --out $W/identity-n210.json
uv run --frozen --all-extras --group dev python -m devtools.measure_identity --n 210 \
  "issue-1214=evand-cert:$D/n210.cert" \
  'T-056=witness-corners:witnesses/franciscouzo-2026/n-210-rational.yaml.gz' --out $W/identity-n210-T056.json
```

The source’s six programs ran last, with an empty environment, from a copy `C` of the
folder `n210` written out of the clone with `git cat-file` into a directory of its own.
The copy is the working directory and is appended to the module path, because the
programs open their inputs by relative path and import each other:

```bash
cd $C && env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  packing/.venv/bin/python3 -I -B -c \
  "import sys,runpy; sys.path.append('$C'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" \
  compare.py
```

and the same for `verify_cert.py rational/n210.cert`,
`verify_cert2.py rational/n210.cert`, `freecheck.py algebraic/n210.json`,
`verify_export.py inputs/witness.schema.yaml` and `export.py`. `replay.sh` was not run.
These programs are review-packet checks retained under `epistemics.md` (“Every Run’s
Code Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-r1198.json` | 62 of 62 tests pass, before the first freeze; byte-identical to the receipt of 11 December |
| `selftest-r1214.json` | 74 of 74 tests pass, before the checker freeze |
| `check-n210.json` | `VALID`, both forms, both methods: 210 exact unit squares; wall slacks 0 negative, 0 zero, 840 positive; 21,945 pairs all strict; least margin $10^{-74} + 1.8 \times 10^{-98}$ (squares 160 and 170); the forms are the same packing; both decimals are ceilings. Holds the 508 pairs of margin below $10^{-9}$ |
| `controls-n210.json` | 102 control records: 78 must-accept, must-refuse or arithmetic, all as stated beforehand, and 24 probes; none unexpected |
| `compare.json` | Nearest-centre placements against T-370, T-317 and T-098, with two sanity pairs (the packing against itself; T-370 against `W-known-best-n210`) |
| `identity-n210.json` | `devtools.measure_identity`: one to one with T-370 and with T-317 under the identity; no symmetry pairs it with T-174 or T-098 |
| `identity-n210-T056.json` | The same against T-056, made after the findings freeze: no symmetry pairs them |
| `contraction-n210-T370-vs-issue1214.json` | T-370’s margin $1.497 \times 10^{-67}$; gain $2.977067 \times 10^{-8}$; `within_margin: false` |
| `contraction-n210-issue1214.json` | The new certificate’s own margin, $1.597 \times 10^{-73}$; both maintained exact routes accept it as given and at first contact |
| `sqpack-witness-verify-gmp-n210.json` | `verification_passed: true`, 21,945 pairs, clearance $10^{-74}$ |
| `measure-n210.json` | 508 near contacts here, 483 in T-370, 482 shared; square 162 moved 0.326; the project verifier’s least gap equals this lane’s least margin as a rational |
| `post-n210.json` | 491 pairs with centres at most $\sqrt 2$ apart; `inputs/previous.cert` `VALID`, $1.187 \times 10^{-15}$ below T-370; the source’s first contact of T-370 equals the maintained tool’s |
| `source-replay.log` | The output of the source’s six programs on this host |
| `source-files.json` | Digests, sizes and the commit |

Eight things did not go to plan, and each is kept as it happened.

- **The tangent file opens with a comment line.** The plan said it holds nothing but the
  header and the rows.
  The reader accepts lines starting with `#` before the header and refuses them after
  it; the message of the second freeze’s commit records the change.
- **`r1198_compare.py` does not read the subject’s witness file**, whose lists are
  written on one line, so the comparison used the tangent file alone.
  The frozen checker had compared the two forms exactly.
- **T-056 is not readable by `devtools.measure_identity` as a packet.** It was dropped
  from the frozen receipt and measured after the findings freeze from Couzo’s rational
  witness, in a receipt of its own.
- **The earlier private certificate was in the folder.** The plan had its row of the
  issue’s table as arithmetic only; `r1214_post.py` decided the file after the source
  was read.
- **The plan’s clock time is approximate.** It says about 04:05 UTC; the commit is dated
  04:02:00.
- **One text edit used the wrong interpreter.** Before the checker freeze, one
  substitution in `r1214_controls.py` was made with the `python3` on `PATH`, which this
  repository forbids. It computed nothing; every program ran under CPython 3.14.7.
- **The first commit stopped at the commit hook**, which needs `npm ci`; nothing was
  committed until it had run.
- **The review’s title lost its formula.** The first head of the pull request failed the
  hosted `overview` job: the generated SYNOPSIS row, with the bound set as mathematics,
  put `synopsis/the-program-at-a-glance.html` at 750,022 bytes against a ceiling of
  750,000 (`main`: 748,651). The title was shortened and the ceiling left alone.

Total cost: about 5 CPU-minutes of review compute.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
