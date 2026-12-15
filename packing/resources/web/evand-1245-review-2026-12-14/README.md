# Review Packet: Issue #1245, Evan Daniel’s Just-Above-Integer Lower Bounds in Lean 4 (Stage 4 Blind Review, 14 December 2026)

Plan, clean-room programs, and receipts of the blind Stage 4 review for
[`docs/project/reviews/review-2026-12-14-evand-1245-above-integer-lean.md`](../../../../docs/project/reviews/review-2026-12-14-evand-1245-above-integer-lean.md).

The subject is
[evand/square-packing](https://github.com/evand/square-packing/tree/dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532)
at commit `dcf08a68d1a1e1c7f17a62fa3dfcf3c58391e532` (MIT-licensed; `lean-above-int/`
and `notes/above-integer-lower-bounds-2026-12-13.md`), building on
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/c2dc51229059d76aeb5e8c160b482a58194250c3)
at `c2dc51229059d76aeb5e8c160b482a58194250c3` (Apache-2.0). No file of either external
repository is retained here; only digests, this lane’s clean-room programs, and their
receipts are kept.

## The Order of Work

Three freezes, each committed before the next stage ran.
Verify with `shasum -a 256 -c frozen/<file>` from this directory.

| Freeze | Commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `167bac7d` | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1245.json` | Every file of `evand/square-packing@dcf08a68` and `Hakkush-07/square-packing@c2dc5122` |
| `frozen/checker-frozen-digests.txt` | `c8d950ec` | `programs/r1245_lean_audit.py`, `programs/r1245_analytic_check.py`, `out/selftest-lean-audit.json`, `out/selftest-analytic.json` | Same; checkers had run on synthetic controls only |
| `frozen/findings-frozen-digests.txt` | `b4a91323` | `frozen/findings.txt`, `out/custody-pins-1245.json`, `out/audit-above-int.json`, `out/audit-upstream-c2dc5122.json`, `out/lean-closure-1245.json`, `out/probe-signed-tile-bound.json` | Independent audit complete; no local Lean build ran (`elan`/`lake`/`lean` absent) |

## Programs

| Program | What it does |
| --- | --- |
| `programs/r1245_lean_audit.py` | Clean-room Lean 4 comment/string lexer, escape-token scanner, manifest/toolchain inspector, and quantifier-order signature checker, with synthetic controls `E-CTRL-1`, `E-CTRL-2`, `E-CTRL-3`, `E-CTRL-6` |
| `programs/r1245_analytic_check.py` | Rigorous 50-digit `mpmath.iv` certification of $\sec\theta - 1 \le \theta^2$ on $[0, \pi/4]$, exact `Fraction` exponent-balancing checks, controls `E-CTRL-4a`, `E-CTRL-4b`, `E-CTRL-5`, and exact polygon-clipping integrator for periodic product weights $W_\varepsilon$ |

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-lean-audit.json` | Controls `E-CTRL-1`, `E-CTRL-2`, `E-CTRL-3`, `E-CTRL-6` all pass |
| `selftest-analytic.json` | $\sec\theta - 1 \le \theta^2$ certified on $[0, \pi/4]$ (max ratio $\le 0.6722$); all 5 exponent checks pass; `E-CTRL-4a`, `E-CTRL-4b`, `E-CTRL-5` refuted |
| `custody-pins-1245.json` | Exact byte sizes and SHA-256 digests of all 13 audited files at `dcf08a68` |
| `audit-above-int.json` | 7 Lean files, 7,308 lines, 0 escape tokens; `leanprover/lean4:v4.36.0`; Mathlib `fc4f59e5` |
| `audit-upstream-c2dc5122.json` | Full scan of 560 upstream Lean files at `c2dc5122`: 0 escape tokens in `SquarePacking/WastedSpace/` and `SquarePacking/Geometry/` |
| `lean-closure-1245.json` | `devtools.lean_closure` cross-check: 7 `AboveInt` modules, 0 escapes |
| `probe-signed-tile-bound.json` | 10,848 poses across $\varepsilon \in [0.002, 0.8]$, $\theta \in [0, \pi/4]$: max excess $6.52 \times 10^{-15}$; 31 sharp hits at ratio $1.000000$ |

These programs are archived review-packet checks retained under `epistemics.md` (“Every
Run’s Code Is Kept”) and are not registered in `verifiers.yaml`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
