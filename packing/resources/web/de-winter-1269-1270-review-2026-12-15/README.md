# Issues #1269 and #1270, Joost de Winter’s Upper Bounds at 497, 592, and 636 (Stage 4 Blind Review, 15 December 2026)

Clean-room verifier, synthetic self-tests, Route 1 and tamper-control harness, custody
digests, and machine receipts for
[`docs/project/reviews/review-2026-12-15-de-winter-1269-1270-n497-n592-n636.md`](../../../../docs/project/reviews/review-2026-12-15-de-winter-1269-1270-n497-n592-n636.md).

Subjects: three `Witness/v2` exact rational packings in
`https://github.com/JoostdeWinter/square-packing` at commit
`56662d3998ed55f216c1bca5cd948a8f9b0f4e1a` (`n497_n592/witnesses/n0497.yaml`,
`n497_n592/witnesses/n0592.yaml`, added at `4d72ad16e4610128e13e9ebf230e96402c10b671`,
and `n636/witnesses/n-0636.yaml`, added at `56662d3998ed55f216c1bca5cd948a8f9b0f4e1a`).
Following `OR-18`, this packet retains no third-party witness YAML or source code;
exact SHA-256 digests and byte sizes for all 40 files across `n497_n592/` and `n636/`
are recorded in `out/custody.json`.

## Programs

- `programs/r1269_1270_exact.py`—clean-room exact rational `Witness/v2` verifier
  (supports both `center-basis` and `corners` representations), written and self-tested
  before reading any producer code in `JoostdeWinter/square-packing`. Shares zero code
  with `sqpack` or the submission. Decides unit-square geometry, wall containment,
  pairwise interior disjointness via two independent exact methods (Method A: exact AABB
  filter + exact 4-axis SAT; Method B: exact Sutherland–Hodgman clipping + shoelace
  area), 12-place ceilings, and the exact integer inequality $(L - 13)^2 < 162$ for
  $n = 636$.
- `programs/r1269_1270_selftest.py`—11 synthetic self-tests (`K0a`–`K0k`), including a
  300-pair differential test between Method A and Method B.
- `programs/r1269_1270_controls.py`—runs Route 1 (`sqpack.witness.load_witness` +
  `exact_verify(..., rational_backend="gmp")`), exact standing-bound deltas against the
  published `n = 325..1024` manifest (`corpus/n-325-1024/witnesses/v1`), and paired
  tamper controls (`K1` tightest-pair overlap, `K2` box-wall shrink, `K3` cardinality
  drop) on both Route 1 and Route 2.

## How to Run

Assuming `JoostdeWinter/square-packing` at commit
`56662d3998ed55f216c1bca5cd948a8f9b0f4e1a` is checked out at `$SRC`, the published
`n = 325..1024` manifest and standing witnesses (`n-0497.yaml`, `n-0592.yaml`,
`n-0636.yaml`) are staged at `$STAND`, and `$PY` is `packing/.venv/bin/python3`:

```bash
env -i "$PY" -B programs/r1269_1270_selftest.py
env -i "$PY" -B programs/r1269_1270_exact.py \
  "$SRC/n497_n592/witnesses/n0497.yaml" \
  "$SRC/n497_n592/witnesses/n0592.yaml" \
  "$SRC/n636/witnesses/n-0636.yaml" \
  --json-out out/cleanroom-decisions.json
PYTHONPATH="$REPO/packing/src:$REPO/packing:$PWD/programs" \
  "$PY" -B programs/r1269_1270_controls.py
```

## Receipts

| File in `out/` | Result |
| --- | --- |
| `custody.json` | Exact commit SHAs, MIT `LICENSE` digest, all 40 input file digests across `n497_n592/` and `n636/`, standing `n1024` manifest digests, and $n = 539$ donor side check |
| `selftest.json` | Synthetic self-tests `K0a`–`K0k`: `11/11` passed, 0 Method A/B disagreements across 300 random/adversarial pairs |
| `cleanroom-decisions.json` | Route 2 clean-room exact decisions: `3/3 VALID`, 0 Method A/B disagreements, exact ceilings, and exact integer proof $(L - 13)^2 < 162$ for $n = 636$ |
| `route1-sqpack.json` | Route 1 `sqpack.witness.exact_verify` (GMP backend): `3/3 VALID`, exact pair counts and minimum clearances matching Route 2 bit for bit |
| `controls.json` | Paired tamper controls `K1`–`K3` across all three counts: `9/9` strictly refused by both Route 1 and Route 2 (`ALL_OK=True`) |
| `standing-deltas.json` | Exact improvements against published `n = 325..1024` bounds and standing witness clearance checks for 497 and 592 |
| `identity-n497.json` | `devtools.measure_identity` at 497: `one_to_one: true`, 0 squares moved $> 0.1$, max move $0.0190$, confirming refinement of `prvsiyan` |
| `identity-n592.json` | `devtools.measure_identity` at 592: `one_to_one: false`, 111 squares moved $> 0.1$, 0 shared tilts, confirming a new arrangement |
| `source-replay.log` | Route 3 isolated offline (`env -i`) replay of `n497_n592/check.py`, `n636/verify.py`, `n636/build_636.py`, and `SHA256SUMS`/`WITNESSES.sha256` checks (all exit 0) |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
