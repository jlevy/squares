# Issue #1405, the Claim That s(521) = 23 by a Finite Covering Certificate (Stage 4 Blind Review, 24 December 2026)

Plan, programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-24-tessera-1405-s521-exact.md`](../../../../docs/project/reviews/review-2026-12-24-tessera-1405-s521-exact.md).

Subject: issue [#1405](https://github.com/jlevy/squares/issues/1405) by `Tessera868`,
which asks to register s(521) = 23 on a certificate checked with the exact checker of
issue #1399’s source.

**The witness is not here and was not read.** It is in two GitHub attachments that this
session’s proxy refused (`out/attachments.txt`). What this packet holds is the audit of
the checker, which is public, with the certificate for k = 24 of issue #1399 as the
positive case.

| Pinned object | Identity |
| --- | --- |
| Repository commit | `asa20261224/squares-k2-minus-8` at `c393827610a703c1f017c534c4a9905e49971070`, tree `fa5e8ca1f9527329113a8fd8a3e0f0a742734e7b`, MIT |
| `exact/verify_exact.c` | SHA-256 `b6b4fd2e05813b34abff773b9c907656f91541847c5e6ef86c1dc896221a6efc` |
| `exact/test_exact.c` | the source’s harness, compiled unchanged as a shared library for the differential test |
| `k24_k25/verify_finite_b.c` | SHA-256 `b476897d31879dfc99243da28461c0ba05b0f39641e6f98faf1c139f14afea91`; read, not run |
| `PROOF.md` | SHA-256 `c0e3e8a9b899156304c89a30f67b346a5ebc033f0ba761d0763f32ab08ffc6c1` |
| `k24_k25/cover_k24.txt` | SHA-256 `8c2e7c319c57a6a060763c1ffe484814070b20c487d353c2b1818572209935ce` |
| Standing witnesses | `corpus/n-325-1024/witnesses/v1/manifest.json`, SHA-256 `f99bcc1a120e67de873543678e117fe272fc798f47ea6e838733f767820844e5` |

**This packet keeps none of the source’s files** (`OR-18`), apart from four diffs of one
or three lines each, `programs/mutation-1.diff` to `mutation-4.diff`, which say how the
four mutated copies of `verify_exact.c` differ from it.
`programs/issue-1405.json` and `programs/issue-1405-comments.json` are the issue as
read. The planted and synthetic certificates are not kept: `out/plant.jsonl` and
`out/synth.jsonl` have their SHA-256, and the two programs below rebuild them.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and the register comparison, before any file of the pinned tree was opened | `0572a7855c` | `frozen/plan-frozen-digests.txt` |
| The clean-room evaluator and the program that plants errors, before any program of the pinned tree was opened | `2a763101bc` | `frozen/checker-frozen-digests.txt` |
| Findings and every receipt, before the review was finished | `64bb0c1894` | `frozen/findings.txt`, `frozen/findings-frozen-digests.txt` |

The header of `frozen/checker-frozen-digests.txt` says what had been read before that
freeze and which faults were repaired before it.

## Programs

Frozen before the pinned tree was opened:

- `programs/plan.md`, `programs/controls-plan.json`: audit questions A1 to A9, controls
  C0 to C9, the limits, the disclosure.
- `programs/r1405_register.py`: the claim against the standing witnesses and
  `results.yaml`.

Frozen before the source’s programs were opened:

- `programs/r1405_spot.py`: reads a `FINITE` certificate; exact mass; exact measure of a
  unit square; the sample of random and adversarial squares.
  Modes `mass` and `spot`.
- `programs/r1405_plant.py`: the planted certificates of C1 to C7.

Written after `exact/verify_exact.c` was read:

- `programs/r1405_diff.py`: the checker’s bound for a box, through the source’s harness,
  against exact values at five points of the box.
- `programs/r1405_synth.py`: three files of side 23 (`low`, `hollow`, `crop`).
- `programs/mutation-1.diff` to `mutation-4.diff`: the changes that test the
  differential test.
- `programs/r1405_run_c.sh`: one run of the compiled checker with an empty environment,
  no network interface and a limit of 20 CPU-minutes.

## Receipts

| File under `out/` | What it is |
| --- | --- |
| `attachments.txt` | the two refused downloads |
| `register.json` | the claim against `main`: 9 counts, no contradiction |
| `spot-k24.json` | 9,446 squares under the certificate for k = 24, none below 1; the 40 exact rechecks of the 1399 lane reproduced |
| `spot-k24-scale999.json`, `spot-k24-zero-corner.json` | C9: the planted errors are violations (286 and 61 squares below 1) |
| `spot-k23-crop.json` | the file of side 23 cut from k = 24 is not a certificate (104 of 9,296 below 1) |
| `plant.jsonl`, `synth.jsonl`, `synth-mass.jsonl` | digests and masses of the planted and synthetic files |
| `c/k24-col0.log`, `c/k24-col0-notrap.log` | C0, C8 |
| `c/k24-mass-569-col0.log`, `c/k24-mass-576.log` | C1, C2 |
| `c/k24-scale999-col0.log`, `c/k24-zero-corner-col0.log` | C3 (killed at the limit), C4 |
| `c/k24-asymmetric.log`, `c/k24-too-large.log`, `c/k24-negative.log`, `c/k24-header-23.log` | C5, C6, C7 |
| `c/k23-low-col0.log`, `c/k23-hollow-col0.log` | S1 (cut to 20 of its 42,384 `open:` lines; the file says so and gives the digest of the whole), S2 |
| `diff/diff-k24.*`, `diff/diff-k23-crop.*` | the differential test |
| `diff/diff-k24-mutation-*.{json,log}` | the same on the four mutated copies |

Each log under `c/` begins with the time, the binary, the certificate and its SHA-256,
and ends with the CPU time and the exit code.
`diff/diff-k24.json` was written by the version of `r1405_diff.py` before the count of
start boxes left out was added; that count is 0 there.

## To Repeat

All Python is 3.14, standard library only; the programs that read source files run under
`python3 -I`. `SRC` is the source written out of Git at the pin, in a directory of its
own; `K24` is `SRC/k24_k25/cover_k24.txt`.

```bash
python3 r1405_register.py MANIFEST.json packing/frontier/results.yaml out/register.json
python3 -I r1405_spot.py mass K24
python3 -I r1405_spot.py spot K24 1405 OUT.json LANE_1399_SAMPLE.json
python3 -I r1405_plant.py MODE K24 PLANTED.txt      # scale999, zero-corner, asymmetric,
                                                     # too-large, negative, header-23,
                                                     # mass-569, mass-576
python3 -I r1405_synth.py MODE SIDE23.txt K24       # low, hollow, crop

gcc -O3 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  SRC/exact/verify_exact.c -o verify_exact
OUT=DIR ./r1405_run_c.sh NAME verify_exact CERT 0 0  # start column 0 only

# in a copy of SRC/exact:
gcc -O2 -fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error \
  -shared -fPIC test_exact.c -o test_exact.so
python3 -I r1405_diff.py test_exact.so K24 1405 2500 OUT.json
patch verify_exact.c mutation-1.diff                 # then build and run again, 400 boxes
```

Timings seen here are in the review, under “What I Ran”.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
