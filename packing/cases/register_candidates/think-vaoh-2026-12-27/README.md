# Exact Regularization at 72 Squares (think-vaoh)

T-533 certifies a packing of 72 unit squares at side
$1799912572716001991838837223701/(2 \times 10^{29}) = 8.99956286358000995919\ldots$,
$3.684 \times 10^{-14}$ below T-532, Ender Bailey’s packing and the case’s house from 27
December 2026. It is T-532’s own packing, regularized by this project with Evan Daniel’s
solver and regularizer: the adoption run of 27 December 2026 solved T-532’s witness to a
certified KKT local minimum, and the regularizer’s view at that side is this
certificate. The selection held it at row 3 of the regularization policy’s decision
table, as a register candidate
([Register Candidates](../../../../docs/project/guides/regularization-process.md#register-candidates)).
The house rule adopts it at 72 in the pass’s next pull request, the adoption of 28
December 2026 (think-vaoh), and `select_houses.PENDING_ADOPTION` stages the count until
then: the adoption of 27 December moved 72 to T-532 (think-307l), and a day’s archive of
prior states holds one state a count, so T-532 stays the house until then.

| File | What | SHA-256 |
| --- | --- | --- |
| [`certificates/n-072.cert`](certificates/n-072.cert) | the run’s `n-072/regularize.cert`, Evan Daniel’s `n S` / `x y t` format | `7a26fd33d0892ef0024fcc32ac170d2403c974a8541537c8cf2e13748d609aaf` |
| [`receipts/exact-certification-n072.json.xz`](receipts/exact-certification-n072.json.xz) | the positive and the two full-certificate mutants on both maintained exact routes | `b2aa4db5d055a9d02a88ea3f664c97c8ea9b370ceced5fc54964f5de6a9ae95d` |
| [`receipts/sharp-controls-n072.json`](receipts/sharp-controls-n072.json) | the six sharp controls at exact contact and $10^{-30}$ past it, both routes | `0244a7e1411f4538c025d69f8756d6551031536c8934079ca0104c7c1e5fa782` |
| [`measure/contraction-n072.json`](measure/contraction-n072.json) | T-532 shrunk to first contact, against this certificate (option D) | `1dc9e4709367968a25dccbf7331e62ac6964b4b8af4bc7a787d76194ebfe894e` |
| [`measure/identity-n072.json`](measure/identity-n072.json) | this certificate against T-532, pose by pose | `ce03e6cac84bfadfe913b250178122adca285e17ffd15e239ab11c03bc752701` |

The run is `adopt-2026-12-27-n72-evand`, retained with its report under
[`cases/regularized_drawings/think-307l-2026-12-27/`](../../regularized_drawings/think-307l-2026-12-27/README.md).
Its receipt’s `solve_outputs` names the certificate’s digest as `regularize.cert`’s, and
its report records the side, the row 3 decision and the three exact routes that accepted
the view: `sqpack.witness.exact_verify`, `devtools.check_rational_witness_independent`
and `devtools.check_half_angle_area`. `devtools.register_candidates` holds the retained
file to that digest and that side wherever it is read.

## What Was Measured

- **Both maintained exact routes accept it** over all 2,556 pairs and every wall, with
  the least wall clearance $5 \times 10^{-21}$ and the least pair gap about $10^{-20}$,
  the certificate’s padding, and refuse the duplicated square and the square moved
  outside the box. The six sharp controls come out as expected on both routes.
- **It is a new result under option D** (think-b0w5). `devtools.contraction_margin`
  shrinks T-532’s certificate until its squares first touch, by
  $6.281246 \times 10^{-40}$ (squares 3 and 15 bind, in the house ids counted from 1,
  which T-532’s certificate and its review number 2 and 14, from 0); this certificate
  gains $3.683730 \times 10^{-14}$ over T-532, about $5.86 \times 10^{25}$ times that
  margin, and `within_margin` is false.
- **It is T-532’s packing.** `devtools.measure_identity` pairs the two one to one under
  the identity: 5 squares move beyond $10^{-9}$, 2 beyond $10^{-3}$ and 1 beyond
  $10^{-1}$, by at most 0.2656; the one square T-532 turns by under $10^{-3}$ degrees is
  axis-aligned here. Its 32 tilted squares turn by at most $1.98 \times 10^{-12}$ degrees
  ($10^{-4}$ is the tool’s threshold), and the 16 distinct angles they take in T-532
  come to 6 here, each shared exactly, as the stage 4 review measured.
- **The bound is new.** The verified upper bound at every larger count lies above this
  side, the least being the $9 \times 9$ grid’s 9 at 73, so no larger count’s
  certificate proves it, and no earlier certificate in the record states this side.
  Every smaller count’s verified upper bound already lies below it, so it lowers none.

All three sides, T-532’s, the KKT minimum’s and this certificate’s, round up to
8.999562863581 at 12 places; at 16 places this side is 8.9995628635800100.

## How to Run It Again

From `packing/`, with the project interpreter, `RUN` holding the run directory with its
`n-072` renamed `n-72`, as `retain` reads it:

```sh
python -m devtools.register_candidates think-vaoh-2026-12-27 retain --run-dir RUN --review-out EMPTY
python -m devtools.register_candidates think-vaoh-2026-12-27 certify --jobs-dir SCRATCH --workers 1
python -m devtools.register_candidates think-vaoh-2026-12-27 controls --n 72
python -m devtools.register_candidates think-vaoh-2026-12-27 check --replay
python -m devtools.contraction_margin --n 72 'T-532=packet:bailey-1467-n72-upper-2026-12-26' \
  --against 'T-533=evand-cert:cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert'
python -m devtools.measure_identity --n 72 \
  'T-533=evand-cert:cases/register_candidates/think-vaoh-2026-12-27/certificates/n-072.cert' \
  'T-532=packet:bailey-1467-n72-upper-2026-12-26'
```

On 27 December 2026 they took about 34 CPU-seconds in all.
The
[stage 4 review](../../../../docs/project/reviews/review-2026-12-27-squares-project-regularized-n72-stage4.md)
decides the bound again with programs of its own, kept with their receipts in
[`stage4-review/`](stage4-review/programs/README.md), and recomputes the comparison with
T-532; the import lane’s
[confirming review](../../../../docs/project/reviews/review-2026-12-27-squares-project-regularized-n72.md)
records the finite claim, the comparison with T-532 and the credit.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
