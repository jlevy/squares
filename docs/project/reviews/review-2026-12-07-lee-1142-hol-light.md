# Juneyoung Lee’s HOL Light Formalizations of $s(12) = 4$, $s(10) = 3 + \sqrt{2}/2$, and $s(5) = 2 + \sqrt{2}/2$ (#1142): Stage 4 Review

**Date:** 2026-12-07 UTC. **Subject:** the three claims tracked by maintainer pointer
issue [#1142](https://github.com/jlevy/squares/issues/1142), authored by Juneyoung Lee
(`hol-light-family`), in
[hol-light-family/SquarePacking](https://github.com/hol-light-family/SquarePacking/tree/5507e1c4915593ad19f65afc483e48d3a054db5e)
at commit `5507e1c4915593ad19f65afc483e48d3a054db5e` (committed 2026-12-03 UTC):

- `SQUARE_PACKING_SIDE_12` and `PACKS_12`: pure-kernel HOL Light port of Jatloe et al.’s
  $s(12) = 4$ proof (`T-245`) with zero `native_decide`, plus an independent weighted
  point-cover bound `7943/2000 <= s(12) <= 4` in `n12/bounds/`.
- `SQUARE_PACKING_SIDE_10` and `PACKS_10`: pure-kernel HOL Light formalization of
  $s(10) = 3 + \sqrt{2}/2$ following Stromquist (1984, 2003), repairing a gap in Steps 3
  and 4 of the 2003 paper.
- `SQUARE_PACKING_SIDE_5` and `PACKS_5`: pure-kernel HOL Light formalization of
  $s(5) = 2 + \sqrt{2}/2$ via Göbel’s packing and the Göbel–Friedman unavoidable-points
  lower bound.

**Reviewed at:** `origin/main` (`87bb5745ba`) and upstream pin
`5507e1c4915593ad19f65afc483e48d3a054db5e`.

**Reviewer:** Gemini (Google DeepMind), an AI reviewer in a blind Stage 4 review lane
prompted independently of the intake triage lane.
It read the cloned upstream repository as data, audited definitions, statements, and
kernel-escape tokens across all 1,669 `.ml` files, and independently checked the
$n = 10$ Stromquist Step 3/4 counterexample against the retained primary paper.
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary

**Verdict: definitions, statements, kernel hygiene, and the $n = 10$ Step 3/4 repair
audit clean; no local HOL Light replay was run and no licence is granted.**

| Item | $n = 12$ (`n12/`) | $n = 10$ (`n10/`) | $n = 5$ (`n5/`) |
| --- | --- | --- | --- |
| Main theorems | `SQUARE_PACKING_SIDE_12`, `PACKS_12` | `SQUARE_PACKING_SIDE_10`, `PACKS_10` | `SQUARE_PACKING_SIDE_5`, `PACKS_5` |
| Statement faithful | yes (unrestricted $s(12) = 4$, attainment) | yes (unrestricted $s(10) = 3 + \sqrt{2}/2$, attainment) | yes (unrestricted $s(5) = 2 + \sqrt{2}/2$, attainment) |
| Kernel / parser escapes | 0 across 1,669 `.ml` files | 0 | 0 |
| Axiom check in code | `axioms ()` + `check_axioms ()` (`INFINITY_AX`, `SELECT_AX`, `ETA_AX` only) | same | same |
| Retained build log at `5507e1c4` | none (only older `b5d59ef` excerpt in `n12/docs/build_2026-11-14.txt`) | none | none |
| Replayed locally here | no (OCaml 5 / HOL Light not installed) | no | no |
| Licence | none (`all rights reserved`, pin-only) | none | none |

Two findings gate import and rungs:

1. **No licence file (F1, blocking for verbatim retention).** The repository has 1,925
   files (103,180,599 bytes) and zero `LICENSE` or `COPYING` files.
   By default copyright, source files must not be copied verbatim into this repository;
   pin by commit and digest only unless Juneyoung Lee grants an open-source licence.
2. **No retained build log at `5507e1c4` and no local replay (F2, major for `V`/`C`).**
   Neither OCaml 5 nor HOL Light is installed on this host, and the repository does not
   commit `make.log` receipts for the 2026-12-02/03 builds at `5507e1c4` on HOL Light
   `bafe174`. Under
   [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds), all
   three claims stand at **`V0/C1`** until a full HOL Light replay runs here (or on a
   dedicated Linux/macOS compute host with OCaml 5.5.2 and HOL Light `bafe174`).

One genuine mathematical discovery was independently confirmed: the $n = 10$
counterexample to Steps 3 and 4 of Stromquist (2003) holds as claimed, and the repair
using Stromquist’s 1984 Memo II rotated inner pair `(Iv, Jv)` closes it cleanly.

## Scope

**Audited directly from the cloned pin `5507e1c4`:**

- Top-level `README.md`, `shared/squares_defs.ml`, `shared/build.sh`, and
  `shared/tools/par.ml`.
- All three statement-audit files (`n12/statement.ml`, `n10/statement.ml`,
  `n5/statement.ml`) and `n12/bounds/{make_bounds.ml,square12_bounds.ml}`.
- Case READMEs and proof-structure documents (`n5/README.md`, `n10/README.md`,
  `n10/PROOF_STRUCTURE.md`, `n12/README.md`, `n12/assembly.ml`,
  `n12/docs/lean_comparison.md`, `n12/docs/audit.md`, `n12/docs/build_2026-11-14.txt`).
- Automated token audit across all 1,669 `.ml` files (and `.sh`/`.py` scripts) for
  kernel escapes, custom axioms, `Obj`/`Marshal`, and HOL Light parser/interface
  mutations.
- Independent Python verification of the $n = 10$ counterexample square against the
  retained primary paper
  [`stromquist-2003-packing-10-or-11-unit-squares.md`](../../../packing/resources/papers/stromquist-2003-packing-10-or-11-unit-squares.md).

**Not executed here:** HOL Light builds of `n5/make.ml`, `n10/make.ml`, `n12/make.ml`,
or `n12/bounds/make_bounds.ml` (`ocaml` and `hol` are absent on this host).

## Statements and Definitions

Every case imports `shared/squares_defs.ml` (27 lines), which builds directly on HOL
Light’s `Multivariate/convex.ml`:

```ocaml
let unit_square = new_definition
 `unit_square (S:real^2->bool) <=>
    exists f:real^2->real^2. (forall x y. dist(f x,f y) = dist(x,y)) /\
                       S = IMAGE f (interval[vec 0,vec 1])`;;

let packs = new_definition
 `packs n (t:real) <=>
    exists sq:num->real^2->bool.
       (forall i. i < n ==> unit_square(sq i) /\
                      sq i SUBSET interval[vec 0,t % vec 1]) /\
       (forall i j. i < n /\ j < n /\ ~(i = j)
              ==> DISJOINT (interior(sq i)) (interior(sq j)))`;;

let square_packing_side = new_definition
 `square_packing_side n = inf {t | packs n t}`;;
```

This matches the repository’s unrestricted square-packing model without hidden
restrictions:

- `unit_square S` is any isometric image of the closed unit square $[0,1]^2$ in
  $\mathbb{R}^2$ (arbitrary rotations, reflections, and translations).
- `packs n t` requires $n$ indexed unit squares inside the closed square $[0, t]^2$ with
  pairwise disjoint Euclidean topological interiors (`interior` from
  `Multivariate/topology.ml`); boundary contact is permitted and coincident squares are
  excluded by indexing.
- `square_packing_side n` is the real infimum (`inf` from `sets.ml`) of admissible
  sides.
- Each case checks both `SQUARE_PACKING_SIDE_<N>` and the stronger attainment theorem
  `PACKS_<N>`:
  - `n12/statement.ml:27,36`: `square_packing_side 12 = &4` and
    `forall t. packs 12 t <=> &4 <= t`.
  - `n10/statement.ml:27,36`: `square_packing_side 10 = &3 + sqrt(&2) / &2` and
    `forall t. packs 10 t <=> &3 + sqrt(&2) / &2 <= t`.
  - `n5/statement.ml:27,36`: `square_packing_side 5 = &2 + sqrt(&2) / &2` and
    `forall t. packs 5 t <=> &2 + sqrt(&2) / &2 <= t`.
- `n12/bounds/make_bounds.ml` independently proves `S12_BOUNDS`:
  `&7943 / &2000 <= square_packing_side 12 /\ square_packing_side 12 <= &4` (matching
  `T-095`’s $7943/2000$ via Evan Daniel’s box-tree method, replaying a 1.5 GB tree
  generated from `n12/bounds/certs/s12_lower_3.9715.txt` by `n12/scripts/gen_tree.py`).

## Kernel Hygiene, Axioms, and Parallelism

An exhaustive scan of all 1,669 `.ml` files confirmed:

| Check | Hits in `.ml` files | Inspection |
| --- | --- | --- |
| `mk_thm`, `CHEAT_TAC`, `cheat` | 0 | clean |
| `Obj.magic`, `Obj.*`, `Marshal` | 0 | clean |
| `overload_interface`, `override_interface`, `reduce_interface`, `make_overloadable` | 0 | no parser/interface hijacking |
| `parse_as_infix`, `parse_as_prefix`, `parse_as_binder`, `prioritize_*`, `delete_parser`, `install_parser` | 0 | quotation parser untouched |
| `new_axiom` | 1 | `shared/tools/par.ml:362` wraps `new_axiom` to reject calls from worker domains (`par_no_def`) |
| `new_basic_definition` | 1 | `n12/cert/CR_HistData.ml:83` (conservative closed list-term constant definition) |
| `new_type_definition` / `new_basic_type_definition` / `new_constant` / `new_type` / `new_specification` | wrapper-only | all in `shared/tools/par.ml:360-370` guarding worker domains |
| `axioms ()` and `check_axioms ()` | 5 / 6 | invoked at the end of `n5/make.ml`, `n10/make.ml`, `n12/make.ml`, `n12/bounds/make_bounds.ml`, and each `statement.ml` |

Each `statement.ml` checks mechanically that the proved theorems have empty hypothesis
lists (`hyp th = []`), match their stated conclusions up to alpha-conversion (`aconv`),
and pass HOL Light’s `check_axioms ()`, permitting only `[INFINITY_AX; SELECT_AX;
ETA_AX]`. In `n12/assembly.ml:29-68`, `assemble_s12` verifies that all 117 retained rows
in `RETAINED_IDX` are supplied with `EXCLUDED_ROW ri` and zero remaining hypotheses; any
missing row surfaces as an explicit hypothesis and fails the `statement.ml` check.

Parallelism (`shared/tools/par.ml`) distributes independent proof steps across OCaml 5
domains while wrapping every kernel definition/axiom primitive with `par_no_def` so only
the main domain mutates kernel tables.
Because OCaml 5 is memory-safe and HOL Light’s `thm` type is abstract, worker races can
only raise exceptions (caught and retried serially), never forge a theorem.
Note one subtle trust detail documented in the source’s own `README.md`: the author’s
recorded builds compiled HOL Light with `HOLLIGHT_USE_MODULE=1`, which also trusts HOL
Light’s `inline_loads.ml` file inliner; replaying with the default
`HOLLIGHT_USE_MODULE=0` avoids that extra component.

## Independent Check of the $n = 10$ Stromquist (2003) Step 3/4 Repair

In `n10/PROOF_STRUCTURE.md` (lines 75–81), the source reports a gap in Steps 3 and 4 of
Stromquist (2003), *Electronic J. Combin.* 10, R8, Theorem 1: those steps assert that
the point/segment sets omitting the rotated inner pair $(I_v, J_v)$ are unavoidable
(confirmed verbatim in
[`stromquist-2003-packing-10-or-11-unit-squares.md`](../../../packing/resources/papers/stromquist-2003-packing-10-or-11-unit-squares.md#2-ten-squares),
where Step 3 lists $\{A, A'', B', C\text{--}G, I, J, (2,1)\}$ and Step 4 lists segment
$A'A$, $B\text{--}G$, $I$, $J$, and segment $\sigma_H = (2,1)\text{--}(2.12,0.9)$).

We independently evaluated the source’s counterexample unit square — centre
$(1.802, 1.499)$ rotated by $35.2^\circ$ inside $[0, s]^2$ with $s = 3 + \sqrt{2}/2
\approx 3.70710678$:

- **Containment:** half-span is $\tfrac12(\cos 35.2^\circ + \sin 35.2^\circ) \approx
  0.696789$; all four wall margins are at least $0.802211 > 0$, so the square lies well
  inside $[0, s]^2$.
- **Admissible $H$-box:** $L_\infty$ distance in the square’s frame to $H = (s/2, 0.97)$
  is $0.461987 \le 0.5$, so the square contains $H$.
- **Misses every object of Stromquist (2003) Steps 3 and 4:**
  - Nearest missed point is $I = (1.4, s/2)$ at $L_\infty = 0.521447$ (misses by
    $0.021447$).
  - Nearest point on $\sigma_H = (2,1)\text{--}(2.12, 0.9)$ is $H' = (2, 1)$ at
    $L_\infty = 0.521889$ (misses by $0.021889$; Euclidean distance $\lvert I - H'\rvert
    \approx 1.0433$).
  - Every other listed point ($A, A', A'', B, B', C, D, E, F, G, J$) and segment $A'A$
    is missed by at least $0.1171$ ($J$ at $0.617121$).
- **Repair verified:** adding Stromquist’s 1984 Memo II rotated inner pair
  $I_v = (s/2, 1.4)$ and $J_v = (s/2, s - 1.4)$ catches this square cleanly
  ($L_\infty(I_v) = 0.110614 \le 0.5$). Because claim `U1v` (the transpose of `U1`)
  forces $I_v$ and $J_v$ into the $I$- and $J$-boxes, both points are legitimately
  denied to the $H$-box.

This is a genuine repair to the published 2003 presentation of $s(10)$ and warrants a
note in [`packing/frontier/n-010.md`](../../../packing/frontier/n-010.md).

## Comparison of `n12/` with `T-245` (Jatloe et al. Lean 4)

`T-245` (`Queuingtheorydotcom/Jatloe12SquaresFormalized@d0caf45`, Lean 4.35.0) stands at
`V0/C0` in [`packing/frontier/n-012.md`](../../../packing/frontier/n-012.md) for three
reasons: (1) it trusts Lean’s compiler for 1,624 `native_decide` facts; (2) its
accepting run reused cached compiled objects in a non-public repository; and (3) a full
local Lean rebuild was estimated at 17–40 CPU-hours across 5,377 modules and has not run
here.

Juneyoung Lee’s HOL Light port (`n12/`) substantially improves the verification profile:

- **Independent proof assistant and zero `native_decide`:** every finite computation and
  every certificate check is proved inside HOL Light’s small LCF kernel using only
  `INFINITY_AX`, `SELECT_AX`, and `ETA_AX`.
- **Covers uncompiled Lean files:** per `n12/docs/lean_comparison.md`, ~285 Lean files
  bearing “uncompiled” header comments on the path to the final theorem were re-proved
  in HOL Light as stated, with no statement needing correction.
- **Publicly reproducible single-process build:** at commit `af8bd8f3`/`5507e1c4`, the
  source reports 1 h 29 min wall clock (~16.6 CPU-hours, 26.6–30.5 GB peak RAM on 96 Arm
  cores with OCaml 5.5.2, HOL Light `bafe174`, Python 3.12 + SciPy 1.18.1), down from 15
  h 50 min in the earlier 2026-11-14 serial build (`n12/docs/build_2026-11-14.txt`). At
  ~16.6 CPU-hours, a full replay sits comfortably under this project’s 40 CPU-hour
  per-item compute cap.

## Findings

- **F1 (blocking for verbatim retention): no licence file.** Neither a `LICENSE` file
  nor an SPDX header exists in `hol-light-family/SquarePacking@5507e1c4`. The repository
  is all rights reserved by default.
  Do not copy `.ml` sources or `n12/data/` into this repository; pin by commit and
  digest only unless Juneyoung Lee grants an open-source licence.
- **F2 (major, verification and confirmation boundary): no retained build log at
  `5507e1c4` and no local replay.** The only log excerpt in the repository
  (`n12/docs/build_2026-11-14.txt`) records the earlier `b5d59ef` layout before
  parallelization (`af8bd8f3`) and before `n10/` (`5507e1c4`). The 2026-12-02/03 builds
  of `n12`, `n10`, and `n5` are reported only in README tables.
  Because OCaml 5 and HOL Light are not installed on this host, none of the builds was
  replayed here.
- **F3 (note): minor comment typo and `OR-18` footprint.** `n10/statement.ml:111-112`
  comment says “which proves `SQUARE_PACKING_SIDE_5` and `PACKS_5`” (the executable
  check on lines 119–120 checks `SQUARE_PACKING_SIDE_10` and `PACKS_10`). Separately,
  `n12/data/` holds 175 files totaling 86.99 MB; even if a licence is later granted,
  bulk certificate data must remain out of Git (`OR-18`).
- **F4 (note): AI-assistance disclosure not stated.** Unlike #1143 and #1144, the
  repository contains no AI-assistance disclosure or `CITATION.cff` file.
  Credit the author as Juneyoung Lee (`Lee`) after Jatloe, Gurevitch, Lewis, and Ahmed
  (for `n12`), after Stromquist (for `n10`), and after Göbel and Friedman (for `n5`).

## Replay Feasibility, Rungs, and Recommended Import Path

- **Local replay feasibility:** HOL Light (`jrh13/hol-light@bafe174fda3f`, requiring
  OCaml 5.5.2, `camlp5`, `zarith`, and Python 3 + NumPy/SciPy) is not installed on this
  host. On a dedicated Linux or macOS build host with ≥48 GB RAM (or reduced `SQ_DOMAINS`
  to trim per-domain memory):
  - `n5/make.ml`: ~6.5 min wall, ~1.9 GB RAM (no Python needed).
  - `n10/make.ml`: ~15.6 min wall on 96 cores (~20–30 CPU-min total), ~7.2 GB RAM.
  - `n12/make.ml`: ~1.5 h wall on 96 cores (~16.6 CPU-hours total), ~27–31 GB RAM at 96
    domains — well within the 40 CPU-hour per-item cap.
  - `n12/bounds/make_bounds.ml`: independent of `s(12) = 4` (lower bound `7943/2000`
    already verified by `T-095` and surpassed by `T-274`’s `9929/2500`); low priority.
- **Current rungs supported:** **`V0/C1`** for all three claims (`n12`, `n10`, `n5`) —
  no retained `build_receipt`/`axioms_receipt` at `5507e1c4` (so producer source-build
  admission to `V3` is not met) and no local replay yet.
- **Target rungs after replay:** Running `shared/build.sh` on `n5/make.ml`,
  `n10/make.ml`, and `n12/make.ml` with `HOLLIGHT_USE_MODULE=0` (and capturing full logs
  and `axioms()` output) raises all three to **`V3/C3`** (reproduced with the producer’s
  HOL Light source, independent proof-assistant kernel from Lean 4).
- **Recommended next steps and significance:**
  1. Ask Juneyoung Lee for (a) an open-source licence on
     `hol-light-family/SquarePacking`, (b) full `make.log` build receipts at `5507e1c4`,
     and (c) confirmation of any AI assistance used.
  2. Queue a dedicated HOL Light replay bead (priority: `n12/make.ml` first, then
     `n10/make.ml` and `n5/make.ml`) on a host with OCaml 5.5.2 + HOL Light `bafe174`.
  3. Once `n12/make.ml` replays cleanly at `V3/C3`, register it as a new **`S5`**
     optimality / formalization result (closing $s(12) = 4$ on the verified lane without
     `native_decide`, after Jatloe et al.’s `T-245`). Register `n10` as **`S3`**
     (`formalization` + Stromquist 2003 Step 3/4 gap repair, updating `n-010.md`) and
     `n5` as **`S2`** (`formalization`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
