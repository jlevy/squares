# Review Packet: Issue #1261, Poojan Vachharajani’s Lean 4 Proof That $s(190) = 14$ (Stage 4 Blind Review, 15 December 2026)

Plan, clean-room programs, and receipts of the blind Stage 4 review for
[`docs/project/reviews/review-2026-12-15-vachharajani-1261-s190-lean.md`](../../../../docs/project/reviews/review-2026-12-15-vachharajani-1261-s190-lean.md).

The subject is
[pj-mathematician/square-packing-proofs](https://github.com/pj-mathematician/square-packing-proofs/tree/3a9d064145b0b6581220d46845547bed0fd43ee0)
at commit `3a9d064145b0b6581220d46845547bed0fd43ee0` (tag `v1.0.0`, Apache-2.0; Zenodo
concept DOI `10.5281/zenodo.25241145`, v1.0.0 DOI `10.5281/zenodo.25241146`). No file of
the external repository is retained here; only SHA-256 digests, this lane’s clean-room
programs, and their execution receipts are kept.

## The Order of Work

Three freezes, each committed before the next stage ran.
Verify with `shasum -a 256 -c frozen/<file>` from this directory.

| Freeze | Commit | What was frozen | What had not been read |
| --- | --- | --- | --- |
| `frozen/plan-frozen-digests.txt` | `b803e20ccc` | `programs/plan.md`, `programs/controls-plan.json`, `programs/issue-1261.json` | Every file of `pj-mathematician/square-packing-proofs@3a9d0641` |
| `frozen/checker-frozen-digests.txt` | `f5fc8328a0` | `programs/r1261_lean_audit.py`, `programs/r1261_measure_cover.cpp`, `out/selftest-lean-audit.json`, `out/selftest-measure-cover.json` | Same; checkers had run on synthetic controls `K0-1`–`K0-5` only |
| `frozen/findings-frozen-digests.txt` | `893fed58b9` | `frozen/findings.txt`, `programs/r1261_verify_s190.cpp`, `out/audit-s190-lean.json`, `out/closure-and-custody-s190.json`, `out/lean-closure-core-s190.json`, `out/custody-pins-1261.json`, `out/verify-s190-cleanroom.json` | Independent C++17 geometric proof decision and static/closure Lean audit complete; local ~2,000 CPU-hour Lean `lake build` deliberately not run per compute policy |

## Programs

| Program | What it does |
| --- | --- |
| `programs/r1261_lean_audit.py` | Clean-room Lean 4 comment/string lexer, 16-pattern escape-token scanner, and $190 T > M$ arithmetic checker, with synthetic controls `K0-1`, `K0-2`, `K0-3`, `K0-5` |
| `programs/r1261_measure_cover.cpp` | Pre-inspection exact `Fraction`/`__int128` weighted-area measure-cover prototype and self-test harness for controls `K0-4a`–`K0-4d` |
| `programs/r1261_verify_s190.cpp` | Clean-room C++17 exact `__int128` geometric verifier for $s(190) = 14$ reading only the 4,549 integer seed codes of `FundedData.lean` (zero generated Lean modules read) and executing Regimes 1, 2, 3 plus target controls `K0-6a`–`K0-6c` |

## Receipts

| File in `out/` | Result |
| --- | --- |
| `selftest-lean-audit.json` | Controls `K0-1`, `K0-2`, `K0-3`, `K0-5` all pass |
| `selftest-measure-cover.json` | Controls `K0-4a`, `K0-4b`, `K0-4c`, `K0-4d` all pass |
| `custody-pins-1261.json` | Exact byte sizes and SHA-256 digests of 31 core audited files at `3a9d0641` plus live Zenodo `25241146` metadata |
| `audit-s190-lean.json` | Exhaustive scan of all `71,814` `.lean` files (`11,795,885` lines, `1.79 GB`): `0` hard escape tokens |
| `closure-and-custody-s190.json` | All `830,140` `set_option` entries benign; `71,538`-module `R20OneTree` closure clean (`Mathlib` + `Std` only); `71,830/71,832` `ONE_TREE.sha256` exact (+2 documented Lake commit pins) |
| `lean-closure-core-s190.json` | `devtools.lean_closure` cross-check on 70-module handwritten core (`FundedCellFloorsR18`): `leanprover/lean4:v4.36.0`, `0` missing, `0` escapes |
| `verify-s190-cleanroom.json` | `verdict_s190_eq_14_independently_decided = true` in `91.82 s` wall (`629.5 s` user CPU): Regime 3 (`4,225` cells), Regime 2 (`14,365,681` boxes), Regime 1 (`33,489,180` boxes), and `K0-6a`/`K0-6b`/`K0-6c` all PASS |

These programs are archived review-packet checks retained under `epistemics.md` (“Every
Run’s Code Is Kept”) and are not registered in `verifiers.yaml`.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
