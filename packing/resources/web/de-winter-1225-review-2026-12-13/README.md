# Review Packet: Issue #1225, a Lower Bound for 38 Squares (Stage 4 Blind Review, 13 December 2026)

Plan and receipts of blind Stage 4 review lane `r1224` (import bead `think-hret`) for
[`docs/project/reviews/review-2026-12-13-de-winter-1225-n38-lower.md`](../../../../docs/project/reviews/review-2026-12-13-de-winter-1225-n38-lower.md).
The subject is `attachments/SquareMath-s38-6.58.zip` (1,259,238 bytes, SHA-256
`c29fa4b54c77ddd6ef582d5da0db40a2cba9858efceec24b1d2cddef5b604547`) in
[JoostdeWinter/square-packing](https://github.com/JoostdeWinter/square-packing) at
commit `97eaa74bf7f18730136682ca3f39b1ca7aecb27d`.

The lane reviewed issue #1224 with the same programs, which live in
[`../de-winter-1224-review-2026-12-13/programs/`](../de-winter-1224-review-2026-12-13/README.md);
its plan, `programs/plan.md` there, covers both issues, and `programs/plan.md` here
points to it.
The order of work, the three freezes and the way to run each program are in
that packet’s README; the freezes of this packet are the same commits.

| Freeze | Commit, UTC | Files of this packet |
| --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `a73be93caf`, 2026-12-13 04:39 | `programs/plan.md`, `programs/issue-1225.json` |
| `frozen/findings-frozen-digests.txt` | `1930f5fe6b`, 2026-12-13 05:33 | the receipts below, except `out/source-quick.log` and `programs/run-source-quick.sh`, which came after it |

The packet retains none of the source’s files and nothing derived from them beyond the
receipts of the programs run here.

## How to Run

As for #1224, with `F` the field `s38/field.json.gz` (side `329/50`) or
`s38/baseline/field.json.gz` (side `131577/20000`), `n = 38`, and the author’s receipt
`s38/record.json` or `s38/baseline/record.json` in place of `checks/direct-N.json.gz`.
Control K7, added after the checker freeze:

```bash
$PY $R/r1185_decide.py PKG/s38/field.json.gz --sigma none --levels 8 --mass-factor 999999999/1000000000 --lowest 0 --workers 2 --workdir $W/wk7 --out $W/k7.json
```

After the findings freeze, `programs/run-source-quick.sh` ran the package’s six quick
checks once each, from a copy of the package with an empty environment.

## Receipts

| File in `out/` | Result |
| --- | --- |
| `decide-38main.json.gz`, `decide-38base.json.gz`, with `.log` and `.time` | The r1185 replays: 144 of 144 cells `DECIDED` each; compacted |
| `compare-*.json` | Each replay equals the author’s `record.json` in every field but CPU |
| `leaves-*.json`, `cover-*.json` | Leaf digests and the bin rule; every cell covered, no gap |
| `exact-*.json.gz`, `check-*.json` | K5 (120 of 120 equal) and K6 (432 cores, never below the estimate) |
| `premises-*.json` | Premises of both fields, true |
| `search-*.json.gz`, `search2-*.json.gz`, `corner-exact-*.json` | The two float searches and the corner square, every minimum evaluated exactly; none below 1 |
| `plan-*.json`, `k1-*`, `k1b-r1185-38main.*`, `k2-*` | K1 and K2: r1185’s verdict and the exact square under the mutated field; K1b, K1 rerun at two levels on the main field |
| `k3-*.json`, `k4-*.json` | K3 and K4: refused |
| `k7-r1185-38main.json.gz`, `k7-r1185-38main.log` | K7: `DECIDED`, 144 of 144 cells, 79,577,431 boxes, least accepted bound $1 + 2.0 \times 10^{-11}$ |
| `source-quick.log` | The package’s six quick checks, after the findings freeze: all pass |
| `summary-38.json` | One row per field, from the receipts above |

`*` stands for `38main` (the field at `329/50`) and `38base` (the baseline at
`131577/20000`). The logs of the runs of both issues are in the #1224 packet’s `out/`.

Total cost: about 1,820 CPU-seconds (0.51 CPU-hours): 965 for the two replays, 492 for
K7, about 300 for K1, K1b and K2, about 55 for the exact checks and searches, and 13 for
the package’s quick checks after the freeze.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
