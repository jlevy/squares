# Stage 4 Review of Yim's 264-Square Certificate: Programs, Frozen Files and Receipts

This directory keeps the programs and receipts of lane r264's stage 4 review of Kaelan
Yim's exact certificate of 264 unit squares, `n264.cert` at
[vitamoon/vitamoon](https://github.com/vitamoon/vitamoon/tree/d8b657429a91d67d3f73ce006f116a3da8ffa328)
commit `d8b6574`:
[`docs/project/reviews/review-2026-12-02-yim-n264.md`](../../../../docs/project/reviews/review-2026-12-02-yim-n264.md).

Nothing of the source is retained here: this directory is review-only, and retaining
the source is the import lane's (bead `think-5wwa`). The review pins it by digest:

| Item | SHA-256 | Bytes |
| --- | --- | ---: |
| `n264.cert` at `d8b6574`, Git blob `639ced80b28264726a157f1a328f1d102abad79b` | `f235010f0811e10fd948b69db6605cda9b0506ff52b2524d7faef6fbceae67ac` | 305,195 |
| the reading copy the frozen checker decided, which `r264_reading_copy.py` remakes | `5bc4beb52d2239b30f3b8950dd78b9c20c886cff04f4c4cc6788c158a3066615` | 305,193 |
| T-343's certificate, uncompressed, from `../ozden-s264-upper-bound-2026-11-23/source/n-264-candidate.yaml.gz` | `e79b705387160903c31dd287575407c6ef8b2b6e89b6374bcd0a2d71b2939e25` | 721,390 |

The reading copy differs from the published file in one character: the em dash of the
comment line, written as a hyphen, because the frozen reader requires ASCII.

## Layout

- `programs/`: the review's programs and the controls plan.
- `frozen/`: the plan's digest, the checker's digests, the findings' digests and the
  frozen review text.
- `out/`: the receipts.

## Programs

Every program is lane r264's own and imports only Python's standard library and the
lane's other programs. None imports this repository or the source. Each ran under
CPython 3.14.7, the project interpreter, as `python -I -B` at `nice -n 19`; an entry
point puts its own directory on the module path, since `-I` leaves it off. The first
eight are the checker, frozen before the certificate was fetched.

| Program | Decides | Reads | Writes |
| --- | --- | --- | --- |
| `r264_reader.py` | the reading: comments, `n S`, rows `x y t`, every scalar `p`, `p/q` or a finite decimal, ASCII only | a certificate file | nothing (a module) |
| `r264_sat.py` | method A: pair margins by separating axes in integers, wall clearances by half-extents, the closing factor of a pair and the contraction $\lambda^*$ | rationals from the reader | nothing (a module) |
| `r264_clip.py` | method B: corners by its own conversion, the area of the intersection by exact clipping, walls on corners | rationals from the reader | nothing (a module) |
| `r264_decide.py` | one packing: every wall and every pair by A and by B, on at most two worker processes, and their agreement | the side and the rows | nothing (a module) |
| `r264_check.py` | a certificate file, with the count and digest stated beside it | a certificate file | `out/check-n264-as-published.json`, `out/check-n264.json` |
| `r264_selftest.py` | the reader, both methods and the decision against 166 checks with hand-derived answers and random pairs | nothing | `out/selftest.json` |
| `r264_controls.py` | the 43 controls of the plan | the certificate, the plan | `out/controls-n264.json` |
| `r264_synthetic.py` | nothing: a 13-square certificate with hand-placed contacts, for running the controls before the freeze | nothing | a scratch file |
| `r264_reading_copy.py` | nothing about the packing: that the reading copy differs from the published bytes only in non-ASCII characters of comment lines (after the checker's freeze) | the published file | the copy, `out/reading-copy.json` |
| `r264_describe.py` | nothing: tilts, margins and clearances by decade, the contact graph, the side's prints (after the checker's freeze) | the certificate | `out/describe-n264.json` |
| `r264_against.py` | T-343 by the frozen checker, through a corner reader of its own; then arithmetic only: the option D figures, the identity and the contact graphs (after the findings' freeze) | the certificate, T-343's file | `out/against-T343.json` |
| `r264_agree.py` | nothing of its own: whether the maintained receipts and `against-T343.json` state the same exact rationals (after the findings' freeze) | three receipts and both certificates | `out/option-d-agreement.json` |

`programs/controls-plan.json` is the plan, written and hashed before any program
existed; its outcomes are rules over the certificate's exact facts.

Three receipts are not this lane's programs' but this repository's tools', run after
the findings' freeze from `packing/` with the project environment:
`out/contraction-T343-vs-yim.json` and `out/contraction-yim.json` from
`devtools.contraction_margin`, with both maintained routes, and
`out/identity-maintained.json` from `devtools.measure_identity`.

## How to Run

From `packing/` of this repository, with `C` the published `n264.cert`, `W` a scratch
directory and `R` this directory:

```bash
PY="nice -n 19 .venv/bin/python3 -I -B"
SHA=f235010f0811e10fd948b69db6605cda9b0506ff52b2524d7faef6fbceae67ac
COPY=5bc4beb52d2239b30f3b8950dd78b9c20c886cff04f4c4cc6788c158a3066615
T343=resources/web/ozden-s264-upper-bound-2026-11-23/source/n-264-candidate.yaml.gz
$PY $R/programs/r264_selftest.py $R/out/selftest.json
$PY $R/programs/r264_check.py $C 264 $SHA $R/out/check-n264-as-published.json
$PY $R/programs/r264_reading_copy.py $C $SHA $W/n264.reading-copy.cert \
  $R/out/reading-copy.json
$PY $R/programs/r264_check.py $W/n264.reading-copy.cert 264 $COPY $R/out/check-n264.json
$PY $R/programs/r264_controls.py $W/n264.reading-copy.cert \
  $R/programs/controls-plan.json 264 $COPY $R/out/controls-n264.json
$PY $R/programs/r264_describe.py $W/n264.reading-copy.cert $R/out/describe-n264.json
# after the findings' freeze
$PY $R/programs/r264_against.py $W/n264.reading-copy.cert $T343 \
  e79b705387160903c31dd287575407c6ef8b2b6e89b6374bcd0a2d71b2939e25 \
  $R/out/against-T343.json
.venv/bin/python3 -m devtools.contraction_margin --n 264 \
  'T-343=packet:ozden-s264-upper-bound-2026-11-23' \
  --against "yim-d8b6574=evand-cert:$C" --out $R/out/contraction-T343-vs-yim.json
.venv/bin/python3 -m devtools.contraction_margin --n 264 \
  "yim-d8b6574=evand-cert:$C" --out $R/out/contraction-yim.json
.venv/bin/python3 -m devtools.measure_identity --n 264 "yim-d8b6574=evand-cert:$C" \
  'T-343=packet:ozden-s264-upper-bound-2026-11-23' --out $R/out/identity-maintained.json
$PY $R/programs/r264_agree.py $W/n264.reading-copy.cert $T343 \
  $R/out/contraction-T343-vs-yim.json $R/out/contraction-yim.json \
  $R/out/against-T343.json $R/out/option-d-agreement.json
```

What they printed:

| Program | Printed | Time |
| --- | --- | ---: |
| `r264_selftest.py` | `PASSED 166 of 166` | 3 s |
| `r264_check.py`, the published file | `REFUSE H1: the reader refuses the file: not ASCII` | under 1 s |
| `r264_reading_copy.py` | `COPY_DIFFERS_ONLY_IN_COMMENT_CHARACTERS 1 replacements` | under 1 s |
| `r264_check.py`, the reading copy | `ACCEPT 264 squares, side 16.772168305035524525520904469595044, 34716 pairs, 1 touching, 0 overlapping by A, 0 by B, 0 wall crossings by A, 0 by B, least margin 0 [1, 6], 0 problems` | 28 s of wall time on two workers |
| `r264_controls.py` | each control `as stated`, then `EVERY_CONTROL_AS_STATED 43 of 43` | 851 s of wall time on two workers |
| `r264_describe.py` | the counts by decade | 4 s |
| `r264_against.py` | T-343 accepted; the certificate's side $6.301 \times 10^{-13}$ below T-343 contracted to first contact; 264 of 264 tangents equal | 73 s of wall time on two workers |
| `devtools.contraction_margin`, twice | margin `4.391756e-12`, `gain_over_margin` 1.1435, `within_margin` false; the certificate's own margin 0; both routes passed each time | 71 and 89 CPU-s |
| `devtools.measure_identity` | one to one; largest displacement 0.25; none turned | 2 s |
| `r264_agree.py` | twelve comparisons `agree`, then `ALL_AGREE` | under 1 s |

The check receipts' `cpu_seconds_parent` leave out the two worker processes; the wall
time bounds them. The lane's compute in all is under one CPU-hour.

## The Freezes

- `frozen/plan-frozen-digests.txt`, written at 07:29:06Z on 2 December 2026 and pushed
  (commit `b63b77b`), before any program of this lane existed: the plan's digest, and
  what had been read.
- `frozen/checker-frozen-digests.txt`, written at 07:43:16Z and pushed (commit
  `f30e978`), before the source was cloned (07:44:00Z) and the certificate written out
  (07:44:11Z): the eight programs' and the plan's digests and the self-test receipt's,
  and what the mutations changed.
- `frozen/findings-frozen-digests.txt`, written at 08:02:59Z and pushed (commit
  `7cabf35`), before T-343's packet, the source's other files and this repository's
  tools were opened: the frozen review text, the two programs written after the
  checker's freeze, the five receipts the text cites, and the digests of the
  certificate and of the reading copy.
- `frozen/review-2026-12-02-yim-n264.frozen.md`: the review as it stood at the third
  freeze.

To check them, from this directory: `sha256sum -c` on the lines of each list, with the
paths read under `programs/`, `out/` and `frozen/` as each heading says.
All three lists were checked that way against this directory at 08:58Z on 2 December,
after the last program and receipt were added, and every line passes.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
