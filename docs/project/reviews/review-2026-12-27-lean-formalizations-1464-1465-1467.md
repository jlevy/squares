# Kernel-Checked Lean 4 Formalizations (Issues #1464, #1465, #1467 and `ender-bailey` `lean-general` / `lean-42`): Stage 4 Verification

**Date:** 2026-12-27. **Subject:** Five Lean 4.36.0 / Mathlib `fc4f59e577` projects audited and built locally under isolated `elan 4.5.0` on macOS arm64:
1. [jlevy/squares#1467](https://github.com/jlevy/squares/issues/1467) — Ender Bailey, `ender-bailey/square-packing-results` (`50b18cdae2e1` / `7c9f40c7bd9d`, `lean/N072.lean`, MIT): `Packings.N072.packs : Sq26.Packs 72 (8999562863581 / 10^12)` (checking exact `T-532` side internally).
2. [jlevy/squares#1464](https://github.com/jlevy/squares/issues/1464) — Marc Leonard Overbeck (`Kleddamag`), `Kleddamag/seventeen-squares-lean` (`a10c84f6794ab8b398bc09aa08c7849a20bdb4a2`, MIT, narrow exception granted by owner under `think-v5er` / `think-752p` A4 without reopening #557 or lifting `think-x4v4` for other $n = 17$ issues): `goal` ($s(17) =$ Bidwell's degree-18 side) and `allBest` (complete 6-DOF optimal-packing characterization for $n = 17$).
3. [jlevy/squares#1465](https://github.com/jlevy/squares/issues/1465) — Marc Leonard Overbeck (`Kleddamag`), `Kleddamag/nineteen-squares-lean` (`0903f2fdf2b1464f74a7b4130f057431fe030f11`, MIT + Apache-2.0 on `Wainwright/Packing.lean` `z`/`d`): `goal` ($s(19) = 3 + 4\sqrt{2}/3$) and coordinate-free Euclidean isometry equivalence `Own.goal_iff`.
4. `ender-bailey/square-packing-results@7c9f40c7bd9d` `lean-general/` (MIT, `think-els5`): 35 modules, 63 kernel-checked general theorems on squares near a full $k \times k$ grid.
5. `ender-bailey/square-packing-results@7c9f40c7bd9d` `lean-42/` (MIT, `think-qnhe`): checker soundness library `Marks` (`Marks.Board.not_packs`; the 85 CPU-hour `native_decide` case run `Cases.N42.Side` was intentionally skipped under the 1 CPU-hour local cap).

**Verdict: accepted (`V3/C3` for `#1467` Lean, `#1464`, and `#1465`).** All four kernel-checked projects (`N072`, `seventeen-squares-lean`, `nineteen-squares-lean`, `lean-general`) contain **zero** `sorry`, `admit`, user `axiom`, `native_decide`, `decide +native`, `implemented_by`, `@[extern]`, or `unsafe`, depend strictly on Lean's three standard axioms `[propext, Classical.choice, Quot.sound]`, match standard unrestricted Euclidean unit-square packing in $[0, L]^2$ with disjoint interiors, and passed full local `lake build` plus independent `leanchecker` re-checking on `#1467`, `#1464`, and `#1465`.

## Build, `leanchecker`, and Statement Audit Summary

Compact build and `leanchecker` logs are retained in [`packing/resources/web/wave6-lean-formalizations-review-2026-12-27/lean-builds-summary.log`](../../../packing/resources/web/wave6-lean-formalizations-review-2026-12-27/lean-builds-summary.log).

| Target / Issue | Pin | Manifest SHA-256 | `lake build` | `leanchecker` | Escape constructs | Axioms | Rung |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `#1467` `N072` (`ender-bailey/lean`) | `50b18cda` / `7c9f40c7` | OK | PASS (`90.4 s` wall) | PASS (`N072`, `84.7 s`) | 0 (`decide +kernel`) | `[propext, Classical.choice, Quot.sound]` | `V3/C3` (`S3`) |
| `#1464` `seventeen-squares-lean` (`goal`, `allBest`) | `a10c84f6` | 148/148 OK | PASS (6,526 jobs, `239.0 s` wall, `458.5 s` user) | PASS (every `Seventeen/*.lean` module) | 0 (4 `partial` in untrusted `CoreM` loaders only) | `[propext, Classical.choice, Quot.sound]` | `V3/C3` (`S4`) |
| `#1465` `nineteen-squares-lean` (`goal`, `Own.goal_iff`) | `0903f2fd` | 201/201 OK | PASS (6,676 jobs, `617.0 s` wall, `1,251.9 s` user) | PASS (every `Nineteen/*.lean` module) | 0 (6 `partial` in untrusted `CoreM` loaders only) | `[propext, Classical.choice, Quot.sound]` | `V3/C3` (`S4`) |
| `ender-bailey/lean-general` (35 modules, 63 theorems) | `7c9f40c7` | OK | PASS (18,321 jobs) | N/A | 0 | `[propext, Classical.choice, Quot.sound]` | Verified library |
| `ender-bailey/lean-42` (`Marks` soundness only) | `7c9f40c7` | OK | PASS (18,352 jobs, `342.0 s` wall) | N/A | 0 in `Marks`; 365 `native_decide` in unbuilt `Cases` | Standard 3 in `Marks` | Checker soundness only |

## Statement Fidelity Notes

- **`#1467` (`Packings.N072.packs`):** `N072.lean:84-87` checks the exact `T-532` rational side (`diff = 0` against `packing/frontier/n-072.md`) via `decide +kernel`, and `packs` widens it to the 12-decimal ceiling `8999562863581 / 10^12` (`+9.532e-13`) against `Sq26.Packs` (`Sq26Lean/Defs.lean`, standard unit-square packing in $[0, L]^2$ with disjoint open interiors).
- **`#1464` (`Seventeen.Main.goal` and `Seventeen.Main.allBest`):** `Seventeen/Statement.lean:8-22` defines standard closed unit squares in $[0, S]^2$ with disjoint topological interiors and arbitrary real rotations. `Bidwell a b L` isolates Bidwell's degree-18 side (`|P(L)| ≈ 2e-44` to 60 digits). `AllBest` covers $n = 17$ only (`Equiv.Perm (Fin 17)`), characterizing all optimal packings up to $D_4$ box symmetries and relabeling (13 fixed squares, 3 sliding, 1 translating and rotating; the 6-ball homeomorphism of `T-418` is explicitly outside scope).
- **`#1465` (`Nineteen.Main.goal` and `Own.goal_iff`):** `Nineteen/Statement.lean:8-22` is byte-identical to `Seventeen/Statement.lean:8-22` and additionally proves coordinate-free Euclidean isometry equivalence (`Nineteen/OwnStatement.lean:87,108`) for exact Wainwright optimality $s(19) = 3 + 4\sqrt{2}/3$ (formalizing `T-436` / `T-194`). Mixed MIT + Apache-2.0 (`Wainwright/Packing.lean` `z`, `d` adapted from Migael Strydom's `s19-square-packing` v1.1).

## Companion Upstream Statement Audit: `asa20261224/squares-k2-minus-10` (`8c7ba69290`)

Audited read-only during the same sweep (`think-fzru`, MIT licence, credit `asa.jp`, Lean 4.37.1, 248 `native_decide` theorems, zero `sorry`/`axiom`): proves `SqCover.main : ∀ k ≥ 42, IsLeast {L | Packs (k^2 - 10) L} k` (`n = 1,754` first, establishing $c^*(k) \ge 10$ for $k \ge 42$). Independent Python check confirmed `certificates/cover_c10.txt` (`COVER 20 24 1048576`) has exact mass deficit `83902855 / 8388608 ≈ 10.001999736 > 10` (`c = 10`), all symmetries, and all 20/20 strip row equalities and `(C1)` inequalities. GitHub Actions run `52019529546` completed with `conclusion = success` on 2026-12-27 (`README.md:3` still carries its pre-run caveat). Because nothing has been replayed locally here, `asa20261224/squares-k2-minus-10` registers at `V0/C1`, `S4` under owner decision A3.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
