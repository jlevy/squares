# Blind Stage 4 Review of jlevy/squares#1491: Programs and Receipts

Lane `lane-r1491-1230` (bead `think-5u5y`). This packet holds the clean-room Python
mathematical checks, static Lean import-closure and escape-token audits, and
`Axioms.lean` / `Signatures.lean` coverage receipts for the blind Stage 4 review of
Hakan Karakuş’s sharp leading-order wasted-space claim in
[jlevy/squares#1491](https://github.com/jlevy/squares/issues/1491) (pending intake
`A-047`), pinned at
[Hakkush-07/square-packing `67b915fc`](https://github.com/Hakkush-07/square-packing/tree/67b915fc4a47e7d2af7c763e2f30c10cb22c62d8).
The full review is
[`docs/project/reviews/review-2026-12-30-karakus-1491-sharp-leading-waste.md`](../../../../docs/project/reviews/review-2026-12-30-karakus-1491-sharp-leading-waste.md).

No upstream code was executed or copied here; the retained upstream subset lives in
[`packing/resources/web/karakus-1491-1494-2026-12-28/`](../karakus-1491-1494-2026-12-28/README.md)
(verified byte-identical across all 136 files against commit `67b915fc4a47`). No local
Lean build ran in this environment (queued on `think-hxer`).

## Programs

| Program | Dependencies | What it checks |
| --- | --- | --- |
| `programs/r1491_math_checks.py` | Python 3.14 standard library only (`decimal`, `fractions`, `math`) | Exact integer fifth-power certificates and 50-digit `Decimal` values for $A$, $2A$, $F(1/2)$, $(32/27)^{1/5}$, $F_3(1/2)$, deletion and starting-grid constants; exact rational target-drop identities (4-angle and 3-angle) and pair drift recurrence; 60-digit `Decimal` verification of ordinary layers and ramp-tent reset at $m = 512^8 = 2^{72}$; polynomial identity for `cost_identity`, span balance, 10,404-point secant grid, 3-angle AM-GM rigidity and mesh-conflict thresholds; 400-point product slit test $H(x,y)$, strict concavity of $p^{3/5}$, stability algebra, all `Transition` and `BelowInteger` exponent windows, and 5 negative controls |
| `programs/r1491_static_audit.py` | `devtools.lean_closure`, `devtools.stage_evand_bentz_lean` | Runs `devtools.lean_closure` on (`SquarePacking.WastedSpace`, `SquarePacking.WastedSpace.Row`) and on all 7 `#1491` entry modules from Git objects at `67b915fc4a47`; scans all 1,468 modules for `admit`, `opaque`, `partial`, `csimp`, `notation`, `syntax`/`macro`/`elab`, `set_option`, and `instance`; parses all 2,420 `#print axioms` blocks in `verification/Axioms.lean` and checks all 35 public `#1491` theorems in both `Axioms.lean` and `Signatures.lean` |

## Receipts

| File | What it records |
| --- | --- |
| `receipts/math-checks.json` | Output of `programs/r1491_math_checks.py` (`all_passed: true`, all 5 negative controls rejected) |
| `receipts/static-audit-summary.json` | Summary of both closures (929 modules / 112,307 lines and 1,468 modules / 163,988 lines, 0 escapes), extra construct scan (0 escapes, 14 `maxHeartbeats` options, 11 benign instances), and `Axioms.lean` / `Signatures.lean` audit (35/35 standard-axiom coverage) |
| `receipts/lean-closure-ws-row.json.gz` | Compressed full `devtools.lean_closure` JSON report for `SquarePacking.WastedSpace` and `SquarePacking.WastedSpace.Row` (25,608 lines uncompressed) |
| `receipts/lean-closure-all-targets.json.gz` | Compressed full `devtools.lean_closure` JSON report for all 7 `#1491` entry modules (40,451 lines uncompressed) |

## Compressed Files

| Path | Origin | Git blob | SHA-256 |
| --- | --- | --- | --- |
| `receipts/lean-closure-ws-row.json.gz` | receipt | `75f7801e4a4931f6fabb9ee22a0bf86d8a33344a` | `e8497194af943966c22a1ff6b024ca247d1407e161324cec4687fdc43bb0be9a` |
| `receipts/lean-closure-all-targets.json.gz` | receipt | `dce52580d31dc81659b185182280c78240e3d336` | `3577daff497f05bd3e33a4ea2adc848a325636275c916c59978c7c9ec26eae0c` |

## Reproduction

From `packing/`, with a local clone of `https://github.com/Hakkush-07/square-packing`
holding commit `67b915fc4a47e7d2af7c763e2f30c10cb22c62d8` at `/tmp/r1491-src`:

```bash
uv run --frozen --all-extras --group dev python \
  resources/web/karakus-1491-review-2026-12-30/programs/r1491_math_checks.py \
  --json resources/web/karakus-1491-review-2026-12-30/receipts/math-checks.json

uv run --frozen --all-extras --group dev python \
  resources/web/karakus-1491-review-2026-12-30/programs/r1491_static_audit.py \
  /tmp/r1491-src \
  --summary-json resources/web/karakus-1491-review-2026-12-30/receipts/static-audit-summary.json \
  --ws-row-closure-json /tmp/lean-closure-ws-row.json \
  --all-closure-json /tmp/lean-closure-all-targets.json

uv run --frozen --all-extras --group dev python -m devtools.retained_data \
  check resources/web/karakus-1491-review-2026-12-30
```

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
