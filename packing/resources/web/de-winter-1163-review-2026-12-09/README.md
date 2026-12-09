# Stage 4 Review Packet: De Winter’s Exact Sides at 146, 293 and 227 (Issue 1163)

This directory holds the frozen plan, the clean-room programs and the receipts behind
[`docs/project/reviews/review-2026-12-09-de-winter-1163-n146-n293.md`](../../../../docs/project/reviews/review-2026-12-09-de-winter-1163-n146-n293.md),
the review of GitHub issue [1163](https://github.com/jlevy/squares/issues/1163) (bead
`think-d3vt`).

The source archives are not retained here. They are pinned at
`JoostdeWinter/square-packing` commit `ea30ecbcba55d850a79e73ada272201b958922dc`:

| Archive | Bytes | SHA-256 |
| --- | ---: | --- |
| `attachments/exact-146.zip` | 6,049,573 | `99ceb1fd81f842cd3e59fe9c3c8f4bc2c3ec13350c40a354c98da32b10051878` |
| `attachments/exact-293.zip` | 5,282,187 | `dab6c8098e630c8d0d0387a6ac6d34b0ef419028a62ec92d19f80e5d35122d07` |
| `attachments/exact-227-polynomial.zip` | 193,286 | `cb1b45685b2be1baaa7646089b7857b5d639ee928acacb8cc532577135145100` |

## Order of Work

The review was blind. Each stage was committed and pushed before the next began.

| Commit | Stage |
| --- | --- |
| `8a12933c48` | plan and negative controls frozen, before any source program, log or transcript was opened |
| `aab8c9cdb9` | addendum 1: the 227 case, `n293-local`, the contraction measurement |
| `6822029d3b` | clean-room checkers frozen |
| `d34a36845a` | `run_all.sh` gains a section selector; digests refreshed; still before unblinding |
| `04f09f60f3` | receipts of the official run, checker amendment 1, findings frozen |

The source’s programs were opened between the fourth and fifth commits.

## Frozen Files

- [`frozen/plan.txt`](frozen/plan.txt), [`frozen/controls-plan.json`](frozen/controls-plan.json),
  [`frozen/plan-addendum-1.txt`](frozen/plan-addendum-1.txt): methods M1 to M6, the stop
  rule, the evidence words, the decision rules and controls K1 to K18.
- [`frozen/checker-frozen-digests.txt`](frozen/checker-frozen-digests.txt): SHA-256 of
  every program as frozen.
- [`frozen/checker-amendment-1.txt`](frozen/checker-amendment-1.txt): the one change made
  to a frozen program afterwards (a reporting line in `r1163_controls.py`), the control
  K1c added after the freeze, and the receipts `run_all.sh` does not write.
- [`frozen/findings.txt`](frozen/findings.txt), with
  [`frozen/findings-frozen-digests.txt`](frozen/findings-frozen-digests.txt) and
  [`frozen/receipts-digests.txt`](frozen/receipts-digests.txt): the findings as frozen
  before the review document was written.
  One erratum: `findings.txt` says “80 trials each” for the modular sampling; the
  receipts show 80 in all, 20 per prime.

## Programs

All run under the project’s CPython 3.14 with `-I`. None imports `sqpack`, `devtools` or
anything from the source.

| Program | Method | What it does |
| --- | --- | --- |
| [`programs/r1163_poly.py`](programs/r1163_poly.py) | M1, M2 | content, exact sign change on a $10^{-1000}$ bracket, Taylor bound on the derivative over a $10^{-30}$ window, comparison with the stated digits and the register side; modular degree lists and the stop rule |
| [`programs/r1163_modp.py`](programs/r1163_modp.py) | M2 | distinct-degree factorisation over $\mathbb{F}_p$ through the Frobenius matrix, with its own gcd |
| [`programs/r1163_bridge.py`](programs/r1163_bridge.py) | M3 | exact division of $\mathrm{Den}^d P_{\text{side}}(\mathrm{Num}/\mathrm{Den})$ by the angle polynomial in $\mathbb{Z}[x]$ |
| [`programs/r1163_geom.py`](programs/r1163_geom.py) | M4, M6 | every wall and pair by interval arithmetic; symbolic matching of touching items; the listed signed contacts |
| [`programs/r1163_reduce.py`](programs/r1163_reduce.py) | M4, M6 | exact elimination of the slides; comparison with the source’s reduced polynomials; Krawczyk test; back-substitution |
| [`programs/r1163_projection.py`](programs/r1163_projection.py) | M5, M6 | interval Euclid at the isolated root; exact real-root scan of the projection; lifts modulo primes |
| [`programs/r1163_realroots.py`](programs/r1163_realroots.py) | M1 | global real-root count and the index of the stated root, capped at 30 minutes |
| [`programs/r1163_controls.py`](programs/r1163_controls.py) | controls | K1 to K9 on the polynomials |
| [`programs/run_all.sh`](programs/run_all.sh) | all | every check and control, in order |

`r1163_projection.py` and `r1163_realroots.py` import the exact Descartes root isolation
of the earlier review packet
[`de-winter-1128-1129-review-2026-12-06`](../de-winter-1128-1129-review-2026-12-06/README.md).

## Receipts

Everything is under [`out/`](out/).

| Files | Content |
| --- | --- |
| `n146-side.json`, `n293-side.json`, `n227-side.json`, `n*-angle.json` | root isolation and Galois evidence at this review’s primes |
| `n*-side-source-primes.json`, `n146-angle-source-primes.json` | degree lists at the source’s primes, by this review’s program |
| `n*-realroots.json` | real-root counts and indices |
| `n*-bridge.json` | the exact bridge |
| `n146-geometry.json`, `n293-geometry.json` | walls, pairs, symbolic matching, contact sets |
| `n146-reduce.json`, `n293-reduce.json`, `n293-reduce-reduced-json.json` | elimination, Krawczyk, back-substitution |
| `n146-rows-contact-set.json`, `n293-rows-contact-set-A.json`, `n293-rows-contact-set-B.json` | the rows this review derived from the contact sets |
| `n146-projection.json`, `n293-projection.json`, `n*-lift-contacts*.json` | interval Euclid, real-root scans, lifts modulo primes |
| `controls-*.json` | the negative controls |
| `contraction-*.json` | `devtools.contraction_margin` receipts and their summary |
| `source-replay.txt` | exit codes, times and last output lines of the source’s own programs |

## Replay

The archives must be extracted first, each into its own directory. From the repository
root:

```bash
X146=/path/to/exact-146 X293=/path/to/exact-293 X227=/path/to/exact-227-polynomial \
OUT=/path/to/receipts PY=packing/.venv/bin/python3 JOBS=3 \
bash packing/resources/web/de-winter-1163-review-2026-12-09/programs/run_all.sh
```

`ONLY='^poly'` (or `bridge`, `geom`, `reduce`, `proj`, `lift`, `realroots`, `controls`,
`K`) restricts the run to the steps whose tag matches. The whole run takes about three
CPU-hours.

<!-- This document follows common-doc-guidelines.md. See github.com/jlevy/practical-prose and review guidelines before editing. -->
