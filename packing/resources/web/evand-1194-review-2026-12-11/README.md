# Review Packet: Issue #1194, the Exact Degree-8 Form of T-347’s Packing at 209 Squares (Stage 4 Blind Review, 11 December 2026)

Plan, programs and receipts of blind Stage 4 review lane `r1194` (import bead
`think-9u52`) for
[`docs/project/reviews/review-2026-12-11-evand-1194-n209-exact.md`](../../../../docs/project/reviews/review-2026-12-11-evand-1194-n209-exact.md).
The subject is `search/packer/candidates/s209_1204_sym.minpoly.json` (100,544 bytes,
SHA-256 `18c86ffee92bac751300be6705db44450ab178a5f882546b738ee67c797b279c`) in
[evand/square-packing](https://github.com/evand/square-packing) at commit
`412e53061de276471314532b26aeb777939f2f20` (MIT).

The packet retains none of the source’s files and nothing derived from them beyond the
receipts of this lane’s own programs.

## The Order of Work

Three freezes, each a commit pushed before the next thing was read.
`sha256sum -c frozen/<file>` from this directory checks each.

| Freeze | UTC | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | 2026-12-11 03:59 | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1194.json` | Every program of the source |
| `frozen/checker-frozen-digests.txt` | 2026-12-11 04:10 | The five clean-room programs and `out/selftest.json` | The same; the programs had run on synthetic inputs only, never on the subject |
| `frozen/findings-frozen-digests.txt` | 2026-12-11 04:18 | `out/findings.md`, the receipts, two later programs | `packing/frontier/n-209.md` beyond its frontmatter, regularization block and T-347 section; the register entries of T-376 to T-378; the open issues at 209 |

The decision of the subject, the controls and the identity comparison ran between the
second freeze and the first read of a source program.

## Programs

All of them use the Python 3.14 standard library, import nothing from the source or from
this repository’s packages, and sit outside the linted tree as archived review programs.

| Program | Frozen before the source’s programs were read | What it does |
| --- | --- | --- |
| `r1194_exact.py` | yes | Polynomials over $\mathbb{Q}$ and modulo a prime, Sturm chains, distinct-degree factorization, the number field $\mathbb{Q}[t]/f$, signs and enclosures at a real root, and the exact geometry: walls, pairs by separating axes, corner incidences, the quarter turn |
| `r1194_check.py` | yes | Parts (a), (b), (c) and (e) of the plan on the subject: field and side, feasibility, symmetry, classes, Galois group, the rank of the contact equalities |
| `r1194_identity.py` | yes | Part (d): the exact form against rational packings of the same count; stopped on the third file (see below) |
| `r1194_controls.py` | yes | Controls K1 to K6 of `controls-plan.json` |
| `r1194_selftest.py` | yes | 68 tests on synthetic inputs, controls K0a to K0e |
| `r1194_identity_v2.py` | no | `r1194_identity.py` with one line changed: the witness reader takes the first `side` of the file only |
| `r1194_post.py` | no | The source’s three counts rebuilt from this lane’s decisions; its `equations` against this lane’s incidences; the exact side against T-347 shrunk to first contact and against the solver report’s decimals; which squares can translate alone |

Three things did not go to plan, and each is kept as it happened.

- **The determinacy system was changed before the checker freeze.** The plan named
  corner incidences as its equations.
  A corner that sits on another square’s corner lies on two side lines, and the second is
  no contact.
  The checker uses one equation for each touching pair and axis and reports the
  corner-incidence system beside it; the freeze commit says so.
  K0e, the comparison with exact polygon clipping, was added at the same time.
- **The frozen identity program stopped on the project’s witness file.** Its reader
  took a later `side: same`, in the regularization note of
  `n-209-regularized.yaml.gz`, for the witness’s side.
  The two certificate comparisons had already printed.
  `r1194_identity_v2.py` gives the same two results and the third; `out/identity.json`
  is its receipt.
- **K1b asked for less than was there.** The frozen control looks for squares free to
  move right and found five.
  `r1194_post.py` tries eight directions and finds twelve.

## How to Run

Let `PY` be `packing/.venv/bin/python3 -I`, `P` this packet’s `programs/`, `W` a scratch
directory, `SRC` a checkout of the source at the commit in a directory of its own, and
`SUBJ` the file `SRC/search/packer/candidates/s209_1204_sym.minpoly.json`.

```bash
C=packing/resources/web/evand-issue1135-2026-12-05/source/search/packer/candidates
$PY $P/r1194_selftest.py $W/selftest $W/selftest.json
$PY $P/r1194_check.py $SUBJ $W/check.json
$PY $P/r1194_controls.py $SUBJ $W/check.json $W/controls.json
$PY $P/r1194_identity_v2.py $SUBJ $W/identity.json \
  T-347-certificate=$C/s209_1204.cert \
  source-regularized-view=$C/s209_1204_regularized.cert \
  project-regularized-view=packing/atlas/known-best/regularized/n-209-regularized.yaml.gz
(cd packing && uv run --frozen --all-extras --group dev python -m devtools.contraction_margin --n 209 \
  "T-347=evand-cert:resources/web/evand-issue1135-2026-12-05/source/search/packer/candidates/s209_1204.cert" \
  --out $W/contraction-n209-T347.json)
$PY $P/r1194_post.py $SUBJ $W/contraction-n209-T347.json \
  SRC/search/packer/candidates/s209_1204.json $W/post.json \
  SRC/search/packer/candidates/s209_1204.exact.txt
```

The source’s two checkers ran from an empty directory with an empty environment:

```bash
env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp packing/.venv/bin/python3 -I SRC/search/exact/verify_exact.py $SUBJ
env -i PATH=/usr/bin:/bin HOME=$W/home TMPDIR=$W/tmp packing/.venv/bin/python3 -I SRC/search/exact/verify_sym.py $SUBJ
```

These programs are review-packet checks retained under `epistemics.md` (“Every Run’s Code
Is Kept”) and are not registered in `verifiers.yaml`.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | 68 of 68 tests pass, before the checker freeze |
| `check.json` | `VALID`: 56 wall contacts and 780 strict wall conditions; 576 touching pairs and 21,160 strict; symmetric with 52 cycles of four and one fixed square; $f$ and $p$ irreducible, $p$ minimal, Galois group $S_8$; rank 419 of 419. Holds the touching pairs, the wall contacts and the permutation |
| `controls.json` | 26 control records, none unexpected, and two counts |
| `identity.json` | The three comparisons of part (d) |
| `post.json` | The source’s counts rebuilt (21,048; 1,236; 4,860); `equations` equal to the incidences; $S^*$ below T-347’s contracted side by $1.83 \times 10^{-34}$; twelve movable squares |
| `contraction-n209-T347.json` | `devtools.contraction_margin` on T-347’s certificate: margin $1.494132 \times 10^{-19}$, binding pair 12 and 60 |
| `source-replay.log` | The output of the source’s two checkers on this host |
| `findings.md` | The findings as frozen |

Total cost: about 2 CPU-minutes.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
