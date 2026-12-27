# Stronger Contraction Lower Bounds at $n = 1012, 1013, 1014, 1015$ and $k \ge 42$ (Issue #1402): Stage 4 Verification

**Date:** 2026-12-27. **Subject:** [jlevy/squares#1402](https://github.com/jlevy/squares/issues/1402) (Tessera, after Poojan Vachharajani `T-443`, Joost de Winter `T-458`, and cyanseek `T-462`; AI assistance disclosed: OpenAI ChatGPT Dot and GPT-6.2 Astra; MIT licence on new code and notes). **Beads:** `think-kyu0`, `think-35ta`, `think-dx1y`, `think-752p`.

**Verdict: accepted (`V3/C2`, `S3`).** The attached archive `Tessera_Contraction_Proofs.zip` (SHA-256 `0fb6767b05113484fa4ed5aedcefc4a341cd2e86eba3517e73343259fe4fdb3c`, 32/32 `SHA256SUMS` OK) was fetched locally, all three analytic modifications were independently audited line by line against `T-458`, and all eight exact self-contained Python scripts replayed cleanly with every negative control rejected.

## Summary of Checked Bounds & Standing Comparison

Importantly, `#1402` depends **only** on registered `main` results (`T-443`, `T-458`, `T-462`) and does **not** depend on `#1399`. It provides the **only** strong lower bounds at $n = 1012$ and $n = 1013$ (out of range for both `T-462` and `#1421`).

| $n$ | `#1402` strict lower bound | Standing `main` bound | Gain vs `main` | Exact `matched_check.py` mass gap | Relation to `#1421` (conditional on `#1399`) |
| ---: | ---: | --- | ---: | ---: | --- |
| 1012 | `31.863002` | `31.856495` (`T-180`) | `+0.006507` | `6.75058e-5` | `#1402` only (out of range of `#1421`) |
| 1013 | `31.890696` | `31.873240` (`T-180`) | `+0.017456` | `5.34271e-5` | `#1402` only (out of range of `#1421`) |
| 1014 | `31.918333` | `31.918016` (`T-462`) | `+0.000317` | `3.99295e-5` | `#1421` reaches `31.925360` (conditional on `#1399`) |
| 1015 | `31.945913` | `31.945690` (`T-462`) | `+0.000223` | `4.12565e-5` | `#1421` reaches `31.962850` (conditional on `#1399`) |

In addition, `tuned_uniform.py` and `uniform_audit.py` establish that the unmodified `T-458`/`T-462` full budget with $w = 8, \beta = 0.0061$ strictly dominates $w = 4, \beta = 0.0103$ for all $k \ge 42$ and $0 < x \le 0.015(1.0061k - 29.44)$.

## Independent Mathematical Audit

1. **Exact trapezoid integral (`TECHNICAL_NOTE.md`):** Change of variables with $F'(x) = 1 - b - eh(x) > 0$ gives $\int f = (1 - b)W - e(W - w/3)$ exactly; strict convexity on both ramps and downward plateau slope jumps $q = 1/(w(1 - b - e))$ preserve `T-458` Eq. (4).
2. **Widened inset $a_0 = 10.75$ ($e \le 0.05$, $\beta \le 0.014$, `WIDE_CONTRACTION.md`):** Exact assertions $(0.75(1 - b - e))^2 > 1/2$ and $(0.708(1 - b))^2 > 1/2$ guarantee $|v_i - X_i| < 0.75$, slice length $|P_y| < 1.50$, and $|j' - j| \le 15$ across half-open tenth-segments; `WIDE_CONTRACTION.md` also repairs `T-458`'s F1 reversed-side prose slip. Cross-checked against `cyanseek-1379-review-2026-12-23/out/board-aggregates.json` at $k = 32$: `sigma`, `A`, `V`, `S`, and `G0` match identically (`diff = 0`), and `J = 31.06575 + 3*G0` lies strictly below `J_exact(32)` by `8.913e-6`.
3. **Matched-angle rule (`MATCHED_ANGLE.md`):** Intermediate-value existence of $\theta \in [0, \pi/4]$ solving $\theta + \arctan z(\theta) = \phi$, exact Identity (1) $(1 - b)z = ea(s + cz)H$, nonnegative dominant normal, quarter-turn symmetry reduction, exact cancellation on $y = -r < 0$ eliminating `T-458`'s $e(0.13 + 0.208\beta)$ guard overhead, and all downstream turning-area and line-reserve pricing formulas verified sound.

## Local Exact Script Replays

All eight Python scripts ran under CPython 3.14.7 with zero errors (retained in [`packing/resources/web/tessera-1402-review-2026-12-27/scripts-replay.log`](../../../packing/resources/web/tessera-1402-review-2026-12-27/scripts-replay.log)):

- `matched_check.py`: all 4 finite rows pass with positive rational margins; all 8 negative controls rejected.
- `matched_geometry_test.py`: 1,664 exact complete-edge placement checks pass; 2/2 wrong-rotation controls rejected.
- `standalone.py`, `wide_check.py`, `uniform_proof.py`, `tuned_uniform.py`, `audit_finite_lower.py`, and `uniform_audit.py`: all pass with exact rational `Fraction` arithmetic and forward-difference positivity certificates.

## Epistemic Rung

`V3/C2`, `S3` — twin of `T-458` and `T-462` (audited written real-analysis proof with exact rational verification and distinct model family between producer and auditor).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
