# Review Packet: Issue #1218, a New Packing of 199 Unit Squares With an Exact Rational Certificate (Stage 4 Blind Review, 13 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1218` (import bead
`think-8u9i`) for
[`docs/project/reviews/review-2026-12-13-de-winter-1218-n199-upper.md`](../../../../docs/project/reviews/review-2026-12-13-de-winter-1218-n199-upper.md).
The subject is two data files in `attachments/upper-199.zip` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d` (MIT by the root `LICENSE`).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `attachments/upper-199.zip` (Git blob `1ef4daa975f0605018375393972e4ab94cae79a9`) | 103,028 | `0b33180f6f05cd8bd71261af43420074743bdf9199e91792da7957ee933f93e8` |
| `upper-199/rational/n199.cert` | 73,957 | `5907f8c6b2a086ddafe7961e67e834c9586885ecba37e26ce42e0ecf7bd63293` |
| `upper-199/witnesses/n-199.yaml` | 107,619 | `0addbdd5707545c6eb18b7692e43aa14cff2ac932329a1a85c9c58c861c864db` |

`out/source-files.json` gives the attachment’s blob, size, digest and member count, the
digest and size of each of its 31 files and of `LICENSE`, and the commit that added it.
The packet retains none of the source’s files: only digests, this lane’s programs and
their receipts.

## The Order of Work

Three freezes, each a commit of the lane’s branch made before the next thing was read.
The lane’s brief forbade a push, so unlike the freezes of lane r1214 these were not
published as they were made, and the times below are those the commits carry.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC, by the commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-13 04:32:49 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1218.json`, the nine programs reused from lanes r1198 and r1214, `out/selftest-r1198.json`, `out/selftest-r1214.json` | Anything of the source but what the triage quotes and the file names of its unpacked copy; the clone had not been made |
| `frozen/checker-frozen-digests.txt` | 2026-12-13 04:35:47 | `r1218_controls.py`, `r1218_selftest.py`, `out/selftest-r1218.json` | Every program, README, note and replay log of the folder `upper-199`; no program of this lane had run on the subject |
| `frozen/findings-frozen-digests.txt` | 2026-12-13 04:50:09 | `frozen/findings.txt`, `r1218_measure.py`, `r1218_poly.py`, the receipts of the check, the controls, the project verifier, the identity measurement, this lane’s measurements and the side polynomial, `out/source-files.json` | The same, and `inputs/`, `replay/`, `ISSUE.md`, `PROOF.md`, `SHA256SUMS` and the keys of `algebraic/n199.json` |

**What was reused.** `r1198_exact.py`, `r1198_check.py`, `r1198_controls.py`,
`r1198_selftest.py` and `r1198_compare.py` are byte-identical copies from
[`../de-winter-1198-review-2026-12-11/`](../de-winter-1198-review-2026-12-11/README.md),
frozen on 11 December before any program of this author was read for that review.
`r1214_forms.py`, `r1214_check.py`, `r1214_controls.py` and `r1214_selftest.py` are
byte-identical copies from
[`../de-winter-1214-review-2026-12-12/`](../de-winter-1214-review-2026-12-12/README.md),
frozen on 12 December before any program of the folder `n210` was read.
Their digests are those of the two packets’ freezes.
Both self-tests were re-run here before the first freeze, and the two receipts are
byte-identical to those packets’.
`r1214_forms.py` read both data files unchanged, so no reader was written for this lane
and the checker is `r1214_check.py` as frozen on 12 December.

**What this lane knew of the author’s programs.** The review of #1214 describes
`verify_cert.py`, `verify_cert2.py`, `compare.py`, `check.py`, `system261.py` and
`freecheck.py` of the folder `n210`, and this lane read it and its packet in full before
the first freeze. The triage said that five of those programs recur in `upper-199` byte
for byte and that `compare.py` does not.
Nothing written in this lane decides a pair, a wall or a shape.

**Between the first and second freeze** the source was cloned without a checkout, its
head compared with the pin, the attachment written out with `git cat-file`, checked
against the pin and unpacked into a directory of its own, and the digests of its files
compared with the triage’s and with #1214’s.
The history of the attachment (one commit, `6cf4004f`, with its date and subject), the
root `LICENSE`, and the layout of the two data files were read then, as data.
**Between the second and third freeze** the checker and the controls ran on the subject,
the register’s files at 199 were read for the comparison, `side-polynomial.json` was
read as data, and the author line and trailers of commit `6cf4004f` were read.

## Programs

All of them use the Python 3.14 standard library, import nothing from the source or from
this repository’s packages, and sit outside the linted tree as archived review programs.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1198_exact.py` | yes, on 11 December; digest in the first freeze | Exact scalars; a square as four exact corners; method A (separating edge normals); method B (bounding boxes, Sutherland–Hodgman clipping, shoelace area); the decision of one packing; the exact comparison of two forms |
| `r1198_check.py`, `r1198_controls.py`, `r1198_selftest.py` | yes, on 11 December; digests in the first freeze | The check and controls of lane r1198, which the drivers build on, and its 62 self-tests |
| `r1198_compare.py` | yes, on 11 December; digest in the first freeze | Nearest centres under 32 placements, in binary64. Not run here: `devtools.measure_identity` made the measurement |
| `r1214_forms.py` | yes, on 12 December; digest in the first freeze | Strict readers of the tangent certificate (`x y t` rows under an `n S` header) and of the centre-basis YAML; the square a tangent or a basis gives |
| `r1214_check.py` | yes, on 12 December; digest in the first freeze | Both forms decided by both methods, the forms compared, each basis against its tangent, the side against the issue’s two decimals |
| `r1214_controls.py`, `r1214_selftest.py` | yes, on 12 December; digests in the first freeze | Controls K1 to K10 of lane r1214 on both forms, whose K1 to K9 this lane runs unchanged, and 74 self-tests |
| `r1218_controls.py` | yes, second freeze | K1 to K9 through `r1214_controls.Run`; K7 and K8 through its functions; a new K10: this issue’s figures against T-285 as `main` holds it and T-285’s two contraction receipts |
| `r1218_selftest.py` | yes, second freeze | 25 tests of the new K10 driver on synthetic inputs (K0l) |
| `r1218_measure.py` | yes, third freeze; written after the checker ran | The margins and wall slacks by band; the orientation classes of the subject and of T-285’s house witness; the project verifier’s least gap and clearance against this lane’s, as rationals. A measurement |
| `r1218_poly.py` | yes, third freeze; written after the checker ran | `convert`: `side-polynomial.json` to the input of `devtools.check_exact_side_minpoly`. `bracket`: the root below the side by exact bisection, to ten digits. A measurement |
| `r1218_post.py` | no | Written after the source’s programs were read: the source’s “close pairs” counted from this lane’s reading; each near contact against $10^{-74}$ times the half-width sum of `PROOF.md`; `inputs/comparison.json` against T-285’s own receipt; `inputs/kaggle199.json` against the record’s copy of Kaggle’s per-puzzle table; the donor bank at 199; the algebraic interval of `check.py` against the bracket |

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory, and `U` the folder `upper-199` unpacked, in a directory of its own, from the
attachment written out of a `git clone --no-checkout` of the source with
`git cat-file blob 97eaa74b:attachments/upper-199.zip`. `T` is
`packing/resources/web/de-winter-s199-upper-bound-2026-11-09/measure`, and `S` the exact
side, `14613209875631443615196638219007088000104479563566299897363871803273392007292884948507/10^84`
written out as a fraction with its denominator in full.

The two older self-tests need their scratch directories to exist:

```bash
mkdir -p $W/st1198 $W/st1214 $W/st1218
$PY $P/r1198_selftest.py $W/selftest-r1198.json $W/st1198
$PY $P/r1214_selftest.py $W/selftest-r1214.json $W/st1214
$PY $P/r1218_selftest.py $W/selftest-r1218.json $W/st1218
$PY $P/r1214_check.py    $U/rational/n199.cert $U/witnesses/n-199.yaml 199 $W/check-n199.json \
  14.613209875631443615196639 14.613209875632
$PY $P/r1218_controls.py $U/rational/n199.cert $U/witnesses/n-199.yaml 199 $W/controls-n199.json \
  14.613209875632 14.613209875631443615196639 \
  packing/frontier/n-199.md packing/witnesses/known-best/n-199.yaml \
  $T/contraction-n199-own.json $T/contraction-n172-base-own.json
$PY $P/r1218_measure.py $U/rational/n199.cert packing/witnesses/known-best/n-199.yaml \
  $W/sqpack-witness-verify-gmp-n199.json $W/measure-n199.json
$PY $P/r1218_poly.py convert $U/side-polynomial.json $W/poly-n199.json
$PY $P/r1218_poly.py bracket $W/poly-n199.json $S 14.61320987563144361 $S 10 \
  $W/minpoly-bracket-n199.json
$PY $P/r1218_post.py $U/rational/n199.cert $U/inputs/comparison.json $U/inputs/kaggle199.json \
  $U/inputs/donors.json $T/contraction-n199-own.json \
  packing/resources/web/ono-issue984-2026-11-14/source/runs/2026-11-11_fable-5.2/evidence/kaggle_per_puzzle_check.md \
  $W/minpoly-bracket-n199.json \
  14.6132098756314436151966382190070880001044795635662998973638718032733920071367518 \
  14.6132098756314436151966382190070880001044795635662998973638718032733920071367539 \
  $W/post-n199.json
```

`r1218_measure.py` reads the receipt of the project’s verifier, which comes first below.
The two decimals given to `r1218_post.py` are the ends of the interval `check.py` prints
for the algebraic side.

The project’s own tools, from `packing/`:

```bash
.venv/bin/packing-witness verify $U/witnesses/n-199.yaml --rational-backend gmp --json \
  > $W/sqpack-witness-verify-gmp-n199.json
.venv/bin/python3 -m devtools.measure_identity --n 199 \
  "issue-1218=evand-cert:$U/rational/n199.cert" \
  'T-285=packet:de-winter-s199-upper-bound-2026-11-09' \
  'T-284=packet:ozden-s199-upper-bound-2026-11-09' \
  'T-285-regularized=witness-center-basis:atlas/known-best/regularized/n-199-regularized.yaml.gz' \
  'T-174=packet:pingyou-pr574-certificates-2026-10-13' \
  'T-127=evand-cert:resources/web/gupta-square-packing-refinements-2026-10-08/source/witnesses/packing-199.cert.gz' \
  'T-116=witness-corners:witnesses/squish-422-second-update-2026/n-199-rational.yaml.gz' \
  'T-098=evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-199.cert' \
  'T-056=witness-corners:witnesses/franciscouzo-2026/n-199-rational.yaml.gz' \
  --out $W/identity-n199.json
.venv/bin/python3 -m devtools.check_exact_side_minpoly irreducible --poly $W/poly-n199.json \
  --out $W/minpoly-irreducible-n199.json
.venv/bin/python3 -m devtools.check_exact_side_minpoly isolate --poly $W/poly-n199.json \
  --lo 14.61320987563144361 --hi 14.61320987563144362 --rational $S \
  --out $W/minpoly-isolate-n199.json
```

`devtools.contraction_margin` was not run: the plan ran it only for a packing that pairs
with T-285’s square for square, and this one does not.

The source’s seven programs ran last, with an empty environment, from a copy `C` of the
folder unpacked in a directory of its own. The copy is the working directory and is
appended to the module path, because the programs open their inputs by relative path and
import each other:

```bash
cd $C && env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  packing/.venv/bin/python3 -I -B -c \
  "import sys,runpy; sys.path.append('$C'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" \
  compare.py
```

and the same for `verify_cert.py rational/n199.cert`,
`verify_cert2.py rational/n199.cert`, `freecheck.py algebraic/n199.json`,
`verify_export.py inputs/witness.schema.yaml`, `export.py`, and `minimal.py` under a cap
of 900 seconds. `replay.sh` and `diagram.py` were not run.
These programs are review-packet checks retained under `epistemics.md` (“Every Run’s
Code Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-r1198.json` | 62 of 62 tests pass, before the first freeze; byte-identical to lane r1214’s copy |
| `selftest-r1214.json` | 74 of 74 tests pass, before the first freeze; byte-identical to lane r1214’s receipt |
| `selftest-r1218.json` | 25 of 25 tests pass, before the checker freeze |
| `check-n199.json` | `VALID`, both forms, both methods: 199 exact unit squares; wall slacks 0 negative, 0 zero, 796 positive; 19,701 pairs all strict; least margin $10^{-74} - 1.5745 \times 10^{-84}$ (squares 14 and 16); the forms are the same packing; both decimals are ceilings |
| `controls-n199.json` | 108 control records: 81 must-accept, must-refuse or arithmetic, as stated beforehand; 26 probes; 1 unexpected, an expectation about T-285’s receipt for its base of 172 squares (below) |
| `sqpack-witness-verify-gmp-n199.json` | `verification_passed: true`, 19,701 pairs, clearance $10^{-74}$ |
| `identity-n199.json` | `devtools.measure_identity` against T-285, T-284, T-285’s regularized view, T-174, T-127, T-116, T-098 and T-056: no symmetry pairs the packing with any of them square for square |
| `measure-n199.json` | Margins by band; 46 wall slacks of exactly $10^{-74}$; 144 axis-parallel and 55 turned squares in 16 directions, against 143 and 56 in 18 for T-285’s house witness; the project verifier’s least gap and clearance equal this lane’s, as rationals |
| `minpoly-irreducible-n199.json` | Degree 88, content 1, irreducible over $\mathbb{Q}$ by a degree-pattern certificate empty after 4 of 12 primes |
| `minpoly-isolate-n199.json` | Exactly one root in $(14.61320987563144361, 14.61320987563144362)$. `root_below_rational` is false because that interval holds $S$ too; the polynomial’s sign at $S$, $-1$, is its sign at the upper isolating point |
| `minpoly-bracket-n199.json` | After 216 exact bisection steps the root lies below $S$, by between $1.561320987312 \times 10^{-73}$ and $1.561320987805 \times 10^{-73}$ |
| `post-n199.json` | 478 pairs with centres at most $\sqrt 2$ apart; 401 near contacts each within $10^{-80}$ of $10^{-74} h$; `inputs/comparison.json` equal to T-285’s own receipt; the Kaggle figure’s first 20 places equal the record’s copy of the table; 6 donors at 199, sides only; the root bracket inside `check.py`’s interval |
| `source-replay.log` | The output of the source’s seven programs on this host, and their comparison with `replay/` |
| `source-files.json` | Digests, sizes, the attachment and the commit that added it |

Seven things did not go to plan, and each is kept as it happened.

- **One expectation of control K10 was wrong.** It expected the contracted side in
  T-285’s receipt for its base of 172 squares to be $\lambda^*$ times that side.
  `devtools.contraction_margin` moves the contracted squares into the corner and boxes
  them at their extent, so it is not. The frozen program was not changed; the record
  stands as the one unexpected outcome.
- **The plan names controls K1 to K11** in one sentence. The controls plan frozen with it
  has K1 to K10 and no K11, and every control it lists ran.
- **The plan’s clock time is approximate.** It says about 04:35 UTC; the commit that
  froze it is dated 04:32:49.
- **Two packets are not read by name.** `devtools.measure_identity` refused
  `packet:gupta-square-packing-refinements-2026-10-08` and
  `packet:squish-422-second-update-2026-10-07`, so T-127 and T-116 were given by file
  path, before the findings freeze. T-193 retains no poses at 199, and T-371 is held in a
  number field the tool does not read; neither was measured.
- **A reader needed a fix before its first receipt.** `r1218_measure.py` first read the
  house witness as seven lines a square to the end of the file and stopped at its claim
  block; it now stops at the end of the squares.
- **The commit that added the attachment was read before the findings freeze.** The
  plan put the commit and its authors after it. Its subject and date were listed with
  the clone, and its author line and trailers were read between the checker and the
  findings freeze.
- **`minimal.py` ran beyond the plan,** which knew of `check.py` and `freecheck.py`
  only. It ran under a cap of 900 seconds and took 3.

Total cost: about 2 CPU-minutes of review compute, and about 4 with every receipt
reproduced once more from its command line.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
