# Issue #1318, Upper Bounds at 544, 581 and 902 (Stage 4 Blind Review, 17 December 2026)

Programs, frozen digests and receipts of the stage 4 review
[`docs/project/reviews/review-2026-12-17-de-winter-1318-n544-n581-n902-upper.md`](../../../../docs/project/reviews/review-2026-12-17-de-winter-1318-n544-n581-n902-upper.md).

Subject: the integer certificates `witnesses/n-NNNN.txt` and the `Witness/v2` files
`witnesses/n-NNNN.yaml` of the three subfolders of `kaggle_level_dec17/` of
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing/tree/94b9193cde3e960b6e10b816790cdbcd50e9e88d)
at commit `94b9193cde3e960b6e10b816790cdbcd50e9e88d`. Under
[OR-18](../../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps none of the source's files: each is pinned by byte length, Git blob and
SHA-256 in `out/custody.json`. The one exception is `out/author-verify-n*.txt`, the
three short texts the author's `verify.py` printed when run here.
`programs/issue-1318.json` is the issue as read.

## Order of Work

| Step | Commit | Digests |
| --- | --- | --- |
| Plan, controls and issue text frozen before any object of the source was fetched | `0b130a0a2d` | `frozen/plan-frozen-digests.txt` |
| The clean-room verifier, the driver, the bookkeeping program and the self-test receipt frozen before any program of the source was opened | `7b920026fa` | `frozen/checker-frozen-digests.txt` |
| Receipts and findings frozen before the review prose | `b390277a36` | `frozen/findings-frozen-digests.txt` |

`frozen/findings.txt` lists the fourteen findings and the seven deviations from the
frozen plan.

## Programs

Frozen before any program of the source was opened:

- `programs/r1318_exact.py` is the clean-room verifier (Route 2). It imports the
  standard library only and decides in `int` and `fractions.Fraction`. It reads the
  integer certificate, or a `Witness/v2` corners file as JSON.
- `programs/r1318_run.py` drives Route 1 (`sqpack.witness.exact_verify`, GMP, all
  pairs), Route 2 on both encodings, the four subject controls and the comparison with
  the standing witness, one document at a time.
- `programs/r1318_bookkeeping.py` pins every extracted file, compares the two
  encodings, describes the number system, compares the issue's and the READMEs' figures
  with the exact sides, counts the tilt classes and reads the manifest for neighbouring
  counts. It decides nothing about validity.
- `programs/plan.md` and `programs/controls-plan.json` are the frozen plan and
  controls.

Written after both routes had decided and after the author's `verify.py` had been read:

- `programs/r1318_count_pairs.py` runs a `verify.py` with a counter on its pair
  predicate.
- `programs/r1318_author_compare.py` compares what `verify.py` printed with the
  receipts. It runs nothing of the source.

Used in place from the
[#1278 packet](../de-winter-1278-review-2026-12-16/README.md) and pinned in
`frozen/findings-frozen-digests.txt`: `r1278_runmod.py`, which runs a `devtools` module
under `python -I`.

## How to Run

With `$PY` as `packing/.venv/bin/python3`, `$SRC` holding `LICENSE` and
`kaggle_level_dec17/` as extracted with `git archive`, `$STANDING` the files
`n-0544.yaml`, `n-0581.yaml`, `n-0902.yaml`, `manifest.json` and `_receipt.json` of
`corpus/n-325-1024/witnesses/v1`, and `$COPY` byte-identical copies of the new and the
standing witnesses, each beside a copy of `packing/witnesses/witness.schema.yaml`:

```bash
"$PY" -I programs/r1318_exact.py --selftest --json-out "$OUT/selftest.json"

"$PY" -I programs/r1318_run.py --src "$SRC/kaggle_level_dec17" --standing-dir "$STANDING" \
  --schema packing/witnesses/witness.schema.yaml --work "$TMPDIR/mutants" --out "$OUT"

"$PY" -I programs/r1318_bookkeeping.py "$SRC" "$STANDING" "$OUT"

K=../de-winter-1278-review-2026-12-16/programs
for n in 0544 0581 0902; do
  "$PY" -I "$K/r1278_runmod.py" packing devtools.contraction_margin --n "${n#0}" \
    "standing=witness-center-basis:$COPY/standing/n-$n.yaml" \
    --against "issue1318=witness-corners:$COPY/new/n-$n.yaml" \
    --no-routes --out "$OUT/contraction-n$n.json"
  "$PY" -I "$K/r1278_runmod.py" packing devtools.measure_identity --n "${n#0}" \
    "issue1318=witness-corners:$COPY/new/n-$n.yaml" \
    "standing=witness-center-basis:$COPY/standing/n-$n.yaml" --out "$OUT/identity-n$n.json"
done
```

The author's program, from a second fresh extraction `$X`, with `$BASE` the
interpreter the virtual environment links to and `$A` an empty directory for the
captured text:

```bash
for n in 544 581 902; do
  (cd "$X/kaggle_level_dec17/n$n" &&
    env -i PATH=/usr/bin:/bin HOME="$EMPTY" unshare -n "$BASE" -I -B verify.py) > "$A/verify-n$n.txt"
  (cd "$X/kaggle_level_dec17/n$n" &&
    env -i PATH=/usr/bin:/bin HOME="$EMPTY" unshare -n "$BASE" -I -B \
      "$PACKET/programs/r1318_count_pairs.py" verify.py) > "$A/pair-calls-n$n.txt"
done
"$PY" -I programs/r1318_author_compare.py "$A" "$OUT" "$OUT/author-verify.json"
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Byte length, Git blob and SHA-256 of the 116 files of the folder and the root `LICENSE`; each subfolder's `SHA256SUMS` matches the files it lists; each `references/n-NNNN.yaml` is the standing witness byte for byte |
| `selftest.json` | 13 of 13 synthetic self-tests pass |
| `route1-sqpack-nNNNN.json` | Route 1: valid over 147,696, 168,490 and 406,351 pairs, 0 touching pairs; the loader accepts each file as submitted |
| `route2-cleanroom-nNNNN.json` | Route 2 on both encodings: valid, 0 Method A/B disagreements, exact agreement with Route 1 on side, least wall clearance and least pair gap |
| `controls-nNNNN.json` | Controls `K1`-`K4`: 12 of 12 refused by both routes, with each reason |
| `standing-comparison-nNNNN.json` | The standing witnesses: receipt digests match, both routes accept, exact sides and exact margins |
| `encodings.json` | The integer certificate and the `Witness/v2` file hold the same packing at each count |
| `number-system.json` | Denominators and rotation data of each certificate |
| `figures.json` | The issue's bounds are the exact 12-place ceilings; its other figures and the READMEs' against the exact values |
| `tilts.json` | The READMEs' tilt-class counts, exact, for the new and the standing packings |
| `neighbours.json` | Holders and sources from the manifest; no neighbouring count moves |
| `contraction-nNNNN.json` | `devtools.contraction_margin --no-routes`: `within_margin: false` at all three counts |
| `identity-nNNNN.json` | `devtools.measure_identity` of each new packing against the standing one |
| `author-verify-nNNN.txt`, `author-verify.json` | What the author's `verify.py` printed, and its comparison with the receipts: every number equal, two full passes of the pair predicate |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
