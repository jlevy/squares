# Review Packet: Issue #1198, Packings of 298 and 264 Unit Squares With Exact Rational Certificates (Stage 4 Blind Review, 11 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1198` (import bead
`think-79k7`) for
[`docs/project/reviews/review-2026-12-11-de-winter-1198-n298-n264-upper.md`](../../../../docs/project/reviews/review-2026-12-11-de-winter-1198-n298-n264-upper.md).
The subject is four data files in the folders `n298` and `n264` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `62fed1f2ab4a624ecc4fc4f0db9eb818a98643c7` (MIT by the root `LICENSE` and the
root README).

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `n298/n298_exact.json` | 188,388 | `f8702cee57fc9ada7a8d2e2fd0d711dd85ffe5c2896639de992ed7bd6370d39f` |
| `n298/n298_witness.yaml` | 737,399 | `7b17528e7659474d32466357091ea56bce87c943570c58884518e76893ef53d1` |
| `n264/n264_exact.json` | 190,248 | `aa5e53fd6aead7c101b395070dcd41c4683f13f2a82806290bb2a8189fb79db8` |
| `n264/n264_witness.yaml` | 746,249 | `cdd0f1b330fcc8ca8cf69f9de23849be0792e25bbe8ff3650b55f52fc085aa78` |

`out/source-files.json` gives the digest and size of every file of the two folders and
of `LICENSE`, and the two commits that added the folders.
The packet retains none of the source’s files: only digests, this lane’s programs and
their receipts.

## The Order of Work

Three freezes, each a commit pushed before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-11 06:57 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1198.json` | Anything in the source repository, which had not been fetched |
| `frozen/checker-frozen-digests.txt` | 2026-12-11 07:06 | `r1198_exact.py`, `r1198_check.py`, `r1198_controls.py`, `r1198_selftest.py`, `out/selftest.json` | Every program, README and note of the source; the programs had run on synthetic inputs only |
| `frozen/findings-frozen-digests.txt` | 2026-12-11 07:14 | The receipts of the check, the controls and the register comparison, `r1198_compare.py`, `out/source-files.json` | The same: `verify_exact.py`, `check_area.py`, both `README.md`, both `REGISTRATION.md`, both `SHA256SUMS`, the 250-digit solutions, the figures, `LICENSE` |

The text of the findings is frozen in the message of the third freeze’s commit, not in a
file: this session’s file-writing tool refused a separate findings file.
The digests of the receipts it rests on are in `frozen/findings-frozen-digests.txt`.

Between the first and second freeze the four data files were written out of the clone
with `git cat-file` and looked at as data, for the two readers.
One line of each YAML file, `limitations`, describes what `verify_exact.py` checks; it
was seen then.
The description of import bead `think-79k7`, which the triage lane wrote after the first
freeze, was read after it: it states the pin, the four digests, “MIT” and the two commit
times.

## Programs

All of them use the Python 3.14 standard library, import nothing from the source or from
this repository’s packages, and sit outside the linted tree as archived review programs.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1198_exact.py` | yes, second freeze | Exact scalars; a square as four exact corners; the reader of the centre-direction JSON and a line reader of the one YAML layout; method A (separating edge normals); method B (bounding boxes, Sutherland–Hodgman clipping, shoelace area); the decision of one packing; the exact comparison of two forms |
| `r1198_check.py` | yes, second freeze | One count: both forms decided by both methods, the forms compared, the side against the issue’s decimal |
| `r1198_controls.py` | yes, second freeze | Controls K1 to K8 of `controls-plan.json` on one count |
| `r1198_selftest.py` | yes, second freeze | 62 tests on synthetic inputs, controls K0a to K0e, with two more groups (K0f, K0g) for the formatting helpers and for the check and controls programs end to end |
| `r1198_compare.py` | yes, third freeze; written after the checker ran | A packing against another of the same or another count: nearest centres under 32 placements, in binary64. A measurement; it decides nothing |
| `r1198_post.py` | no | Written after the source’s programs were read: the source’s “close pairs” counted from this lane’s reading; the least margin against the project verifier’s printed gap, as rationals; the mirror image in a diagonal; the decimals the issue quotes |

A variant in `r1198_controls.py` that changes one square shares the other squares, as
objects, with the base packing, and the pair cache is keyed by the identity of the two
squares.
So a pair is recomputed whenever either square changed, and the whole-packing variants
(K2’s contraction, K6) recompute every pair.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory, and `D` a directory of its own holding the four data files, written out of a
`git clone --no-checkout` of the source with `git cat-file blob 62fed1f2:PATH`.

```bash
$PY $P/r1198_selftest.py $W/selftest.json $W/selftest-scratch
$PY $P/r1198_check.py    $D/n298_exact.json $D/n298_witness.yaml 298 17.776880389306 $W/check-n298.json
$PY $P/r1198_check.py    $D/n264_exact.json $D/n264_witness.yaml 264 16.770288527716 $W/check-n264.json
$PY $P/r1198_controls.py $D/n298_exact.json $D/n298_witness.yaml 298 17.776880389306 $W/controls-n298.json
$PY $P/r1198_controls.py $D/n264_exact.json $D/n264_witness.yaml 264 16.770288527716 $W/controls-n264.json
R=packing
$PY $P/r1198_compare.py $W/compare.json \
  issue-1198-n298=cdjson:$D/n298_exact.json issue-1198-n264=cdjson:$D/n264_exact.json \
  T-101=evandcert:$R/resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-298.cert \
  T-355=cbyaml:$R/witnesses/known-best/n-264.yaml T-370=evandcert:$W/T-370-n264.cert \
  T-333=cdjson:$R/resources/web/de-winter-s299-upper-bound-2026-11-18/source/n299/n299_exact.json.gz \
  T-369=cbyaml:$R/witnesses/known-best/n-299.yaml -- \
  issue-1198-n298:issue-1198-n298 T-333:T-369 issue-1198-n298:T-101 issue-1198-n264:T-355 \
  issue-1198-n264:T-370 issue-1198-n298:T-333 issue-1198-n264:issue-1198-n298 issue-1198-n264:T-333
$PY $P/r1198_post.py $D/n298_exact.json $W/sqpack-witness-verify-gmp-n298.json $W/post-n298.json \
  17.776880389306 17.776880389376 17.77817459305202 17.77817459305203
$PY $P/r1198_post.py $D/n264_exact.json $W/sqpack-witness-verify-gmp-n264.json $W/post-n264.json \
  16.770288527716 16.770288527750 16.768613161386 16.7721683022601861
```

`$W/T-370-n264.cert` is
`packing/resources/web/geiserx-exact-1037-2026-11-22/source/rational/n264.cert.gz`
unpacked.
The project’s own tools, from `packing/`:

```bash
.venv/bin/packing-witness verify $D/n298_witness.yaml --rational-backend gmp --json
.venv/bin/packing-witness verify $D/n264_witness.yaml --rational-backend gmp --json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 298 \
  'T-101=evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-298.cert' \
  --against "issue-1198=center-direction-json:$D/n298_exact.json" --out $W/contraction-n298-T101-vs-issue1198.json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 264 \
  'T-355=packet:de-winter-s264-upper-bound-2026-12-02' \
  --against "issue-1198=center-direction-json:$D/n264_exact.json" --out $W/contraction-n264-T355-vs-issue1198.json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 298 \
  "issue-1198=center-direction-json:$D/n298_exact.json" --out $W/contraction-n298-issue1198.json
uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 264 \
  "issue-1198=center-direction-json:$D/n264_exact.json" --out $W/contraction-n264-issue1198.json
uv run --frozen --all-extras --group dev python -m devtools.measure_identity --n 298 \
  "issue-1198=center-direction-json:$D/n298_exact.json" \
  'T-101=evand-cert:resources/web/evand-square-packing-2026-10-05/square-packing/s12/search/exact/batch/certs/n-298.cert' \
  --out $W/identity-n298.json
uv run --frozen --all-extras --group dev python -m devtools.measure_identity --n 264 \
  "issue-1198=center-direction-json:$D/n264_exact.json" \
  'T-355=packet:de-winter-s264-upper-bound-2026-12-02' 'T-346=packet:yim-s264-upper-bound-2026-12-01' \
  'T-343=packet:ozden-s264-upper-bound-2026-11-23' 'T-308=packet:joegun-upper-bounds-2026-11-16' \
  "T-370=evand-cert:$W/T-370-n264.cert" --out $W/identity-n264.json
```

The source’s two checkers ran last, from an empty directory with an empty environment,
each written out of the clone with `git cat-file` into a directory of its own:

```bash
env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp packing/.venv/bin/python3 -I -B SRC/n298/verify_exact.py $D/n298_exact.json
env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp packing/.venv/bin/python3 -I -B SRC/n298/check_area.py   $D/n298_exact.json
```

and the same two for 264. These programs are review-packet checks retained under
`epistemics.md` (“Every Run’s Code Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | 62 of 62 tests pass, before the checker freeze |
| `check-n298.json` | `VALID`, both forms, both methods: 298 exact unit squares; wall slacks 0 negative, 58 zero, 1,134 positive; 44,253 pairs all strict; least margin $10^{-60} - 1.3 \times 10^{-70}$ (squares 112 and 168); the forms are the same packing. Holds the wall contacts and the 731 pairs of margin below $10^{-9}$ |
| `check-n264.json` | `VALID`, both forms, both methods: 264 exact unit squares; wall slacks 0 negative, 52 zero, 1,004 positive; 34,716 pairs all strict; least margin $10^{-60} - 9.8 \times 10^{-71}$ (squares 12 and 44); the forms are the same packing. Holds the wall contacts and the 614 pairs of margin below $10^{-9}$ |
| `controls-n298.json`, `controls-n264.json` | 90 control records each: 66 must-accept or must-refuse, all as stated beforehand, and 24 probes; none unexpected |
| `compare.json` | Nearest-centre placements against T-101, T-355, T-370 and T-333, and of the 264 packing against the 298 packing, with two sanity pairs (a packing against itself; T-333 against T-369) |
| `identity-n298.json`, `identity-n264.json` | `devtools.measure_identity`: no symmetry pairs either packing square for square with a registered one |
| `contraction-n298-T101-vs-issue1198.json` | T-101’s margin $1.778 \times 10^{-19}$; gain $1.294204 \times 10^{-3}$; `within_margin: false` |
| `contraction-n264-T355-vs-issue1198.json` | T-355’s margin $1.677 \times 10^{-57}$; gain $1.879775 \times 10^{-3}$; `within_margin: false` |
| `contraction-n298-issue1198.json`, `contraction-n264-issue1198.json` | The new certificates’ own margins, $1.678 \times 10^{-59}$ and $1.577 \times 10^{-59}$; both maintained exact routes accept each as given and at first contact |
| `sqpack-witness-verify-gmp-n298.json`, `sqpack-witness-verify-gmp-n264.json` | `verification_passed: true`, 44,253 and 34,716 pairs, clearance 0 |
| `post-n298.json`, `post-n264.json` | 726 and 653 pairs with centres closer than $\sqrt 2$; the project verifier’s least gap equals this lane’s least margin as a rational; mirror partners in the diagonal |
| `source-replay.log` | The output of the source’s two checkers on this host, four runs |
| `source-files.json` | Digests, sizes and the two commits |

Four things did not go to plan, and each is kept as it happened.

- **K1 ran on two pairs for each form, not three.** The plan names the first exactly
  touching pair, and no pair touches exactly.
- **The checker’s own $\lambda^*$ is 1 and says nothing.** It contracts about the origin
  together with the box, so a square on the left or bottom wall binds at once.
  `devtools.contraction_margin` contracts the pairs and boxes the result, which is the
  measurement the owner’s rule names, and its figures are the ones reported.
- **Two K4 targets coincide at 298**, where the first square is also the first turned
  square.
- **The findings were frozen as a commit message**, as said above.

Total cost: about 12 CPU-minutes.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
