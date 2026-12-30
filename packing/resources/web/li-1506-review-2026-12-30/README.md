# Blind Stage 4 Review of jlevy/squares#1506: Programs and Receipts

Lane `lane-r1506-1230` (bead `think-o8tz`, 30 December 2026). This packet holds the
clean-room verification programs and receipts for the blind Stage 4 mathematical and
Lean-statement review of Xingchen Li’s three-phase wasted-area claims in
[jlevy/squares#1506](https://github.com/jlevy/squares/issues/1506) (pending intake A-051
to A-054). The review document is
[`docs/project/reviews/review-2026-12-30-li-1506-three-phase-waste.md`](../../../../docs/project/reviews/review-2026-12-30-li-1506-three-phase-waste.md).

The upstream source was read as data at
[lixc21/square-packing@4070f3cc](https://github.com/lixc21/square-packing/tree/4070f3cc76f126a5db341c4f28f7589e13ab83e0)
(MIT for Lean 4 code, CC-BY-4.0 for manuscript and documentation). No upstream file is
retained in this review packet; source retention belongs to Stage 2. No upstream script
was executed and no local Lean 4 build ran here (Lean 4 / `elan` is not installed in
this environment).

## Programs

Both programs are self-contained Python 3.14 scripts using only the standard library
(`fractions.Fraction`, `decimal.Decimal`, `math`, `json`, `re`, `pathlib`).

| Program | What It Does | Decides |
| --- | --- | --- |
| `programs/r1506_lean_constants.py` | Recomputes all 26 named explicit rational constants across `SquarePacking/` in exact `Fraction` and 60-digit `Decimal` arithmetic; verifies all 5-significant-digit approximations cited in #1506; checks Lean’s `mol2D_unit` derivative $L^1$ norms numerically; scans all 23 `.lean` files for escape tokens, meta declarations, `set_option`, `instance`, `#print axioms`, and CI files | Exact rational values of all Lean constants and static cleanliness of the 23 Lean files |
| `programs/r1506_manuscript_audit.py` | Recomputes Appendix A.1 mollifier and Poincaré norms, every constant in Appendix A Table 2 (`tab:constants`), Corollary A.1(1)–(4) (including the $2^{-2/5}$ half-integer factor and the $c^*(k)$ off-by-one discrepancy), Lemma 3.1 exact area identity across 180 cases, Section 3.3 across 84 regime points including $\delta \in (1/2, 1)$, Lemma 4.2 moments and four-corner IBP, and 4 negative controls | Arithmetic soundness of `paper/main.tex` Appendix A Table 2 and Corollary A.1, plus elementary geometric/analytic steps |

## Receipts

All receipts are under the 1,000-line compression threshold of `devtools.retained_data`,
so no `.gz` archives are stored in this packet.

| File | What It Is |
| --- | --- |
| `receipts/lean-closure-summary.txt` | Summary of `devtools.lean_closure` on `SquarePacking.Main` at `4070f3cc` (22 modules, 33,795 lines, 0 hits across all 12 escape tokens, Mathlib the sole external import, SHA-256 of the deterministic full JSON report `62acfc09…a89a`, which is omitted from `receipts/` because `tests/test_lean_closure.py` binds committed `lean-import-closure/v1` receipts to `.lean` files retained under `resources/web/`) |
| `receipts/lean-constants-audit.json` | Output of `programs/r1506_lean_constants.py` against the pinned checkout at `4070f3cc` |
| `receipts/manuscript-audit.json` | Output of `programs/r1506_manuscript_audit.py` |
| `receipts/source-tree.txt` | `git ls-tree -r --full-tree` of all 32 tracked files at `4070f3cc` |
| `receipts/source-files.sha256` | SHA-256 digests of all 32 tracked files at `4070f3cc` |

## Reproduction

From `packing/` with `lixc21/square-packing` checked out at
`4070f3cc76f126a5db341c4f28f7589e13ab83e0` in `$SRC`:

```bash
PKT=resources/web/li-1506-review-2026-12-30
uv run --frozen --all-extras --group dev python "$PKT/programs/r1506_lean_constants.py" \
  --src "$SRC" --out "$PKT/receipts/lean-constants-audit.json"
uv run --frozen --all-extras --group dev python "$PKT/programs/r1506_manuscript_audit.py" \
  --out "$PKT/receipts/manuscript-audit.json"
uv run --frozen --all-extras --group dev python -m devtools.lean_closure "$SRC" \
  --commit 4070f3cc76f126a5db341c4f28f7589e13ab83e0 --root . SquarePacking.Main \
  --source-url https://github.com/lixc21/square-packing --json /tmp/r1506-lean-closure.json
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
