# Issue #1243, Evan Daniel’s Six Upper Bounds at 155, 206, 271, 292, 306, and 308 (Stage 4 Blind Review, 14 December 2026)

Plan, clean-room checkers, controls, and receipts of blind Stage 4 review lane `r1243`
for
[`docs/project/reviews/review-2026-12-14-evand-1243-six-upper-bounds.md`](../../../../docs/project/reviews/review-2026-12-14-evand-1243-six-upper-bounds.md).

Subjects: twelve exact rational `.cert` files (six primary KKT certificates and six
regularized views) under `search/packer/candidates/` in
`https://github.com/evand/square-packing` at commit
`d9f827b14804c6d5a673d00d898c116389ceb789`, retrieved via `git clone --no-checkout` into
an isolated directory outside this repository. This packet retains none of the
submission’s files; digests and byte sizes are recorded in `out/decisions.json` and the
review document.

## Freeze Order

| Freeze | Commit, UTC | Files frozen |
| --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `290691b67d`, 2026-12-14 22:39:42Z | `programs/issue-1243.json`, `programs/plan.md`, `programs/controls-plan.json` |
| `frozen/checker-frozen-digests.txt` | `abd5982e2d`, 2026-12-14 22:43:32Z | `programs/r1243_exact.py`, `programs/r1243_selftest.py`, `programs/r1243_controls.py`, `out/selftest.json` |
| `frozen/findings-frozen-digests.txt` | `bcdbe20711`, 2026-12-14 23:01:48Z | `frozen/findings.txt`, `programs/r1243_controls_v2.py`, and all 15 receipts/logs in `out/` below |

Verify all three freeze manifests from this directory:

```bash
shasum -a 256 -c frozen/plan-frozen-digests.txt
shasum -a 256 -c frozen/checker-frozen-digests.txt
shasum -a 256 -c frozen/findings-frozen-digests.txt
```

## Programs

All clean-room programs use Python 3.14 standard library only and were written before
cloning `evand/square-packing` or opening any submission file:

- `programs/r1243_exact.py` — strict `.cert` parser, exact unit-square corner verifier,
  exact wall-containment verifier, exact uniform-contraction calculator, and two
  independent exact pairwise interior-disjointness deciders (Method A: separating edge
  normals; Method B: exact bounding-box separation + exact Sutherland–Hodgman polygon
  clipping). Ran unmodified byte for byte from Commit 2.
- `programs/r1243_selftest.py` — synthetic self-tests `K0a`–`K0f` (22/22 passed, including
  400 random/adversarial pairs tested differentially between Method A and Method B).
- `programs/r1243_controls.py` — frozen v1 subject-controls driver (superseded by `v2`
  due to two driver-only bugs: omitted `n` in `_rec(...)` and multi-line YAML
  `exact_form:` in `packing/frontier/n-206.md`).
- `programs/r1243_controls_v2.py` — minimal driver fix importing frozen `r1243_exact.py`
  verbatim; runs `H1`, `H2_H5`, and `K1`–`K9` across all six counts (120/120 passed).

## How to Run

Assuming the twelve `.cert` files from commit `d9f827b14804c6d5a673d00d898c116389ceb789`
are extracted in `$CERTS`, `$REPO` is this repository root, and `$PY` is
`packing/.venv/bin/python3`:

```bash
env -i "$PY" -I -B programs/r1243_selftest.py --out "$TMPDIR/selftest.json"
env -i "$PY" -I -B programs/r1243_controls_v2.py \
  --cert-dir "$CERTS" \
  --frontier-dir "$REPO/packing/frontier" \
  --out-controls "$TMPDIR/controls.json" \
  --out-decisions "$TMPDIR/decisions.json"
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest.json` | Synthetic self-tests `K0a`–`K0f`: `22/22` passed (0.09 s), 0 Method A/B disagreements across 400 pairs |
| `decisions.json` | Clean-room exact decisions for all 12 `.cert` files: `12/12 VALID`, 0 Method A/B disagreements, exact ceilings and register deltas |
| `controls.json` | Subject controls `K1`–`K9` across all 6 counts: `120/120` as expected, `0` unexpected (60.9 s wall / 56.8 s CPU) |
| `identity-n{155,206,271,292,306,308}.json` | Maintained `devtools.measure_identity` receipts: all 6 are new arrangements (`one_to_one: false`, 0 shared tilts, 33–173 squares moved $> 0.1$) |
| `contraction-n{155,206,271,292,306,308}.json` | Maintained `devtools.contraction_margin` receipts: all 6 satisfy `within_margin: false` (full routes on 155, 206, 271, 292; `--no-routes` exact checks on 306, 308) |
| `source-replay.log` | Isolated offline (`env -i`, `-I -B`) replay of `verify_cert.py` and `verify_cert2.py` on all 12 `.cert` files: `24/24 VALID` (81 s wall) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
