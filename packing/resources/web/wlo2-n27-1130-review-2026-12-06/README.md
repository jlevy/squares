# Review Packet: Issue 1130, $s(27) = 5+\sqrt2/2$ (Stage 4 Blind Review, 6 December 2026)

The clean-room programs and receipts of review lane `r1130-1206` (bead `think-faql`) for
[`docs/project/reviews/review-2026-12-06-wlo2-1130-n27.md`](../../../../docs/project/reviews/review-2026-12-06-wlo2-1130-n27.md).
The subject is `wlo2`’s repository
[wlo2/s27-exact-proof](https://github.com/wlo2/s27-exact-proof) pinned at commit
`679c718d91e3c7b2df69f1d180cf96c46df082ab` (tag `claim-2026-12-03`). No bulk certificate
archives (`s27_shared_exclusions.zip`, `*.cert.gz`) are retained in this packet
(`OR-18`).

## Programs

All programs in `programs/` use only the Python 3.14 standard library and import nothing
from the source repository or from `sqpack`:

| Program | What it does |
| --- | --- |
| `r1130_inventory.py` | Verifies `HEAD` and tags, computes SHA-256 digests and sizes for all 174 tracked files and all 48 members of `s27_shared_exclusions.zip` |
| `r1130_marks.py` | Clean-room exact rational branch-and-bound proof of the 32-mark rack cover property on $[0, 71339/12500]^2$ with $\rho = 9999/20000$, plus six BFS negative controls |
| `r1130_census.py` | Independently computes the 4-element rack symmetry group, Burnside count, all 201,376 five-mark subsets and 50,449 orbits, 100% coverage by the 7,479 exclusion supports and 92 projection/attained classes, and cross-checks `s27_classes.csv` and `lean27/Sq27/Data.lean` |
| `r1130_audit_records.py` | Cross-checks all 7,479 `s27_lean_replay.jsonl` rows, 7,479 `s27_lean_headers.jsonl` rows, and 92 `s27_lean_projections.jsonl` rows against `recipes_portable/`, the stored archives, and `Data.lean` |
| `r1130_lemma_probe.py` | Checks exact $\mathbb Q(\sqrt2)$ contact at Göbel’s nine-square corner and runs a 200,000-trial adversarial search over valid configurations of `S27Endpoint.lean` |
| `r1130_check.py` | Clean-room exact integer/rational certificate checker (reasons 0, 1, 2, 4, splits, `E` and `G` leaves, and the nine-square Göbel corner test) run on 8 stored zip exclusions, 2 stored attained projection certificates, 16 negative controls, and 5 corner-test controls |

## How to Run

With `PY=/Users/levy/wrk/github/squares/packing/.venv/bin/python3` and
`TMPDIR=/Volumes/spud-ext3/tmp`, and the source cloned at
`/Volumes/spud-ext3/squares-intake-2026-12-06/sources/wlo2-1130`:

```bash
$PY programs/r1130_inventory.py
$PY programs/r1130_marks.py
$PY programs/r1130_census.py
$PY programs/r1130_audit_records.py
$PY programs/r1130_lemma_probe.py
$PY programs/r1130_check.py
```

## Receipts in `out/`

| File | Summary |
| --- | --- |
| `inventory.json` | `HEAD = 679c718d...`, 174 tracked files (116,054,261 bytes), 48 zip members, SHA-256 of every file |
| `marks_cover.json` | `COVERED` (245,714 capture cells, depth 23, 104.9 s); 6/6 controls `UNCOVERED` with exact rational witnesses |
| `census.json` | 4 symmetries, 201,376 sets, 50,449 orbits (Burnside 50,449), 50,357 excluded + 92 remaining, 0 CSV mismatches, `Data.lean` exact match, 2 controls |
| `records_audit.json` | 7,479 `sqcheck` + 7,479 `sqhead` + 92 `sqproj`: 0 SHA-256, count, mask, or leaf mismatches |
| `lemma_probe.json` | Exact Göbel contact tight; 200,000 trials (80,510 valid), min $L - H = 0.0295$, 0 counterexamples |
| `spot_checks.json` | 8/8 zip exclusions (339,263 cuts) + 2/6 attained projections (845,336 cuts, 2 splits, 2 `E`, 2 `G`) `ACCEPT`; 16/16 negative controls `REJECT`; 5/5 corner controls pass |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
