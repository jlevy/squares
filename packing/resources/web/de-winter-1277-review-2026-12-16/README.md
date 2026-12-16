# Issue #1277, Six Upper Bounds at 127, 232, 271, 304, 306, and 308 (Stage 4 Blind Review, 16 December 2026)

Plan, checker, controls, and receipts of blind Stage 4 review lane `r1277` for
[`docs/project/reviews/review-2026-12-16-de-winter-1277-six-upper-bounds.md`](../../../../docs/project/reviews/review-2026-12-16-de-winter-1277-six-upper-bounds.md).

Subjects: six `Witness/v2` files under `under325_dec16/witnesses/` of
`https://github.com/JoostdeWinter/square-packing` at commit
`15f6f778e136d1398b9eceb394fc1aceb8857836`, cloned with `--no-checkout` and extracted
with `git archive` outside this repository.
Under `OR-18` this packet retains none of the source's files; their digests and sizes
are in `out/custody.json`.

## Freeze Order

| Manifest | Commit | Files frozen |
| --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `af350faf50` | `programs/issue-1277.json`, `programs/plan.md`, `programs/controls-plan.json` |
| `frozen/checker-frozen-digests.txt` | `d2d55a134d` | `programs/r1277_exact.py`, `programs/r1277_selftest.py`, `programs/r1277_run.py`, `out/selftest.json` |
| `frozen/findings-frozen-digests.txt` | `f07cd48149` | `frozen/findings.txt`, `programs/r1277_summary.py`, and 17 receipts in `out/` |
| `frozen/after-findings-digests.txt` | with the review | `out/contraction-n232.json`, `out/contraction-n304.json`, `programs/issue-1277-comments.json` |

The first two were pushed before the source was cloned.
The author's comment of 2026-12-16T08:04:11Z, which asks that 304 be removed from the
request, was read after the findings freeze and is retained as
`programs/issue-1277-comments.json`.
Check them from this directory:

```bash
sha256sum -c frozen/plan-frozen-digests.txt frozen/checker-frozen-digests.txt \
  frozen/findings-frozen-digests.txt frozen/after-findings-digests.txt
```

## Programs

- `programs/r1277_exact.py` decides a `Witness/v2` packing in `fractions.Fraction`:
  count, unit squares, containment, and pairwise disjoint interiors by two methods
  (edge-direction projections; Sutherland-Hodgman clipping area).
  It read the schema and nothing of the source, and imports nothing of `sqpack`.
  PyYAML parses the text.
- `programs/r1277_selftest.py` runs eight synthetic self-tests, `S1` to `S8`.
  It reads no file.
- `programs/r1277_run.py` runs route 1 (`sqpack.witness.exact_verify`, GMP backend) and
  route 2 on each witness, compares the side with the claim and the register, and runs
  the controls `K1a` to `K4` on both routes.
  Its `routes_agree_on_side` field is wrong (it compares an exact fraction with a
  truncated decimal); `r1277_summary.py` holds the comparison.
- `programs/r1277_summary.py` decides nothing about a packing.
  It writes `out/custody.json` and `out/summary.json` from the receipts and, as data,
  the extracted source folder.

## How to Run

With the six witnesses copied alone into `$SIX`, the extracted folder at `$SRC`, and
`$PY` the project interpreter, from `packing/`:

```bash
D=resources/web/de-winter-1277-review-2026-12-16
"$PY" -I -B $D/programs/r1277_selftest.py
"$PY" -I -B $D/programs/r1277_run.py --packing . --claims $D/programs/controls-plan.json \
  --commit 15f6f778e136d1398b9eceb394fc1aceb8857836 --scratch "$TMP" --out-dir "$OUT" \
  127=$SIX/n127.yaml 232=$SIX/n232.yaml 271=$SIX/n271.yaml \
  304=$SIX/n304.yaml 306=$SIX/n306.yaml 308=$SIX/n308.yaml
```

The contraction and identity receipts come from the maintained tools, one count at a
time, with `packing/` on the module path:

```bash
python -m devtools.contraction_margin --n 306 \
  house=witness-center-basis:witnesses/known-best/n-306.yaml \
  --against issue-1277=witness-center-basis:$SIX/n306.yaml
python -m devtools.measure_identity --n 306 \
  issue-1277=witness-center-basis:$SIX/n306.yaml \
  house=witness-center-basis:witnesses/known-best/n-306.yaml
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | `S1` to `S8`: 8 of 8 passed, no disagreement between the two pair methods on 300 pairs |
| `decisions.json` | both routes accept all six witnesses; exact sides, ceilings, register margins |
| `controls.json` | 42 of 42 controls as planned on both routes |
| `summary.json` | routes agree on side, pair count, wall clearance, and least gap; the source's first-contact sides equal `contraction_margin`'s |
| `custody.json` | pinned commit, digests of the witnesses and of each source file read, `SHA256SUMS` 147 of 147 |
| `contraction-n{127,232,271,304,306,308}.json` | `devtools.contraction_margin` with both routes: `within_margin: false` at all six |
| `contraction-n{232,304}-no-routes.json` | the same measurement without the route decisions, frozen with the findings |
| `identity-n{127,232,271,304,306,308}.json` | `devtools.measure_identity` against each standing house |
| `run.log` | the output of `r1277_run.py` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
