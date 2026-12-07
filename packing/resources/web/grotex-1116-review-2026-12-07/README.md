# Stage 4 Review Packet: Jiahao He’s Eight Derived Lower Bounds (#1116)

Retained program and verification receipt for the blind Stage 4 mathematical review of
[issue #1116](https://github.com/jlevy/squares/issues/1116) by Jiahao He (`Grotex`,
opened `2026-11-28T23:42:24Z`). Review report:
[`review-2026-12-07-grotex-1116-derived-lower.md`](../../../../docs/project/reviews/review-2026-12-07-grotex-1116-derived-lower.md)
(bead `think-2tyt`).

## Host and Toolchain

- Host: Apple Silicon arm64, macOS.
- Python: CPython 3.14.7 (`packing/.venv/bin/python3`), standard library only
  (`argparse`, `base64`, `csv`, `dataclasses`, `decimal`, `fractions`, `hashlib`,
  `json`, `math`, `pathlib`, `re`, `sys`).
- Temporary downloaded issue JSON and attachment CSV (`sm_lower_improvements.csv`, no
  licence stated) were stored outside Git under `/Volumes/spud-ext3/tmp/r1116-src/`
  (`TMPDIR=/Volumes/spud-ext3/tmp`).

## Programs

`programs/verify_1116.py` imports nothing from this repository and passes `ruff check`,
`ruff format --check`, and `basedpyright` at zero findings.

| File | Role | SHA-256 |
| --- | --- | --- |
| [`programs/verify_1116.py`](programs/verify_1116.py) | Custody and CSV audit, exact `Fraction` re-derivation of `T-327` and the L-border geometry (`k = 11`), exact algebraic comparisons against Karakuş (`T-083`), Green’s $G_{11}$, and `T-180`, full `n = 1..324` closure scan, and six negative controls | `e0c28d92acc048f72f0dd408b2e9914f44fc287915aa368a846a868c96de6b05` |

## Receipts

| File | Contents | SHA-256 |
| --- | --- | --- |
| [`out/verify-1116-receipt.json`](out/verify-1116-receipt.json) | Complete custody, exact-arithmetic deduction, corpus closure (`n = 1..324`), and `6/6` negative-control refusal receipt (`overall_pass: true`) | `338ee0d1c1080d2cbdb03c453146cd92b20e35af09f8086af9f68b68e7944ff8` |

## Reproduction Command

With `issue-1116.raw.json` (from `gh issue view 1116 --repo jlevy/squares --json ...`)
and `sm_lower_improvements.csv` placed in `/Volumes/spud-ext3/tmp/r1116-src/`:

```bash
TMPDIR=/Volumes/spud-ext3/tmp packing/.venv/bin/python3 programs/verify_1116.py \
  --repo /path/to/squares \
  --src-dir /Volumes/spud-ext3/tmp/r1116-src \
  --out out/verify-1116-receipt.json
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
