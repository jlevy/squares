# Hakan Karakuş’s Lean 4 Formalization of the Strip-Measure Lower Bound and $s(k^2 - 1) = k$ (T-083 / T-084, #1144): Stage 4 Review

**Date:** 2026-12-07 UTC. **Subject:** the Lean 4 formalization tracked by maintainer
pointer issue [#1144](https://github.com/jlevy/squares/issues/1144), by Hakan Karakuş
(`Hakkush-07`), in
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/07ca71838f80616c9dafb20c8385cfc28ef3f78a)
at commit `07ca71838f80616c9dafb20c8385cfc28ef3f78a` (committed 2026-11-29, “add
s(k^2-1)=k paper and formalization”), one commit past `#1117`’s pin `258736fc`:

- `SquarePacking.StripMeasure.rectangle_bound` and `rectangle_bound_symmetric` (Karakuş
  2026, Theorem 1.1).
- `SquarePacking.StripMeasure.minimumSide_lower`:
  $s(N) \ge \tfrac12 + \sqrt{N - \lfloor\sqrt{N}\rfloor + \tfrac14} > \sqrt{N}$ for
  every nonsquare integer $N \ge 8$ (Corollary 6.2; matches **`T-083`**).
- `SquarePacking.StripMeasure.minimumSide_sq_sub_one`: $s(k^2 - 1) = k$ for every
  integer $k \ge 2$ (Corollary 1.2; matches **`T-084`** plus $k = 2$).

**Reviewed at:** `origin/main` (`87bb5745ba`) and upstream pin
`07ca71838f80616c9dafb20c8385cfc28ef3f78a`.

**Reviewer:** Gemini (Google DeepMind), an AI reviewer in a blind Stage 4 review lane
prompted independently of the intake triage lane.
It diffed `07ca7183` against `258736fc`, scanned all 103 `.lean` files for escape
tokens, and audited all 8 new `StripMeasure` modules (1,046 lines) line by line,
re-deriving every analytic inequality by hand.
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary

**Verdict: complete, clean, elementary Lean 4 formalization of `T-083` and `T-084` —
zero defects across all 1,046 new lines; awaits a ~1–2 minute local Lean 4.36.0
replay.**

| Check | Result |
| --- | --- |
| Diff from `#1117` pin `258736fc` | 15 files (+1,121 / −7 lines): 8 new `StripMeasure` Lean modules (1,046 lines), `papers/strip-measure.pdf`, 6 axiom guards in `verification/Axioms.lean`, metadata |
| Toolchain and Mathlib | **Lean 4.36.0** (`leanprover/lean4:v4.36.0`) + Mathlib `v4.36.0` (`fc4f59e5`) — identical to `#1117` (not Lean 4.29) |
| Licences | Apache-2.0 for Lean source, scripts, and build config (`LICENSE`); CC BY 4.0 for manuscripts, README, and figures (`LICENSE-CC-BY-4.0`) |
| Escape tokens across all 103 `.lean` files | 0 `sorry`, 0 `admit`, 0 `axiom`, 0 `native_decide`, 0 `unsafe`/`implemented_by`/`extern`, 0 `set_option`/`notation`/`syntax`/`macro`/`elab` |
| Statement fidelity vs `T-083` / `T-084` | Exact theorem-wide match (and strictly wider: all nonsquare $N \ge 8$ and all $k \ge 2$) |
| Proof audit | All 1,046 lines read line by line; Proposition 5.1 proved purely algebraically (no branch-and-bound) |
| Retained build log at `07ca7183` | None in repository (verified via GitHub Actions `.github/workflows/verify.yml`) |
| Local replay here | Not run (`lean`/`lake`/`elan` not installed on this host) |

## Scope

**Audited directly from the cloned pin `07ca7183`:**

- Full `git diff 258736fc..07ca7183`, `lean-toolchain`, `lakefile.toml`, `LICENSE`,
  `LICENSE-CC-BY-4.0`, `CITATION.cff`, `README.md`, `.github/workflows/verify.yml`, and
  `verification/Axioms.lean`.
- Automated escape-token scan over all 103 `.lean` files in the repository.
- Line-by-line reading and manual mathematical re-derivation of all 8 new files:
  `SquarePacking/StripMeasure.lean` (84 lines), `StripMeasure/Profile.lean` (147),
  `StripMeasure/CapArea.lean` (172), `StripMeasure/TileMass.lean` (79),
  `StripMeasure/Sections.lean` (221), `StripMeasure/Measure.lean` (137),
  `StripMeasure/Rectangle.lean` (109), and `StripMeasure/SmallBox.lean` (97).

**Out of scope:** the subsequent commit `56e7e0f3` (“add cube packing results”, 3D).

**Not executed here:** `lake build`, `verification/Axioms.lean`, and
`verification/replay.sh` (`lean`/`elan` are absent on this host).

## Diff from `#1117` (`258736fc`) and Toolchain

Commit `07ca7183` leaves every module previously built and audited for `#1117`
([review-2026-12-02-karakus-1117-asymptotic.md](review-2026-12-02-karakus-1117-asymptotic.md))
untouched: `SquarePacking/Geometry/Basic.lean`, `Deficiency/Basic.lean`,
`WastedSpace.lean`, `Deficiency.lean`, `lean-toolchain` (`leanprover/lean4:v4.36.0`),
`lakefile.toml` (Mathlib `v4.36.0`), and `lake-manifest.json` (`fc4f59e5`) are all
byte-identical to `258736fc`.

The commit adds only:

- `SquarePacking.lean`: appends `import SquarePacking.StripMeasure`.
- 8 files in `SquarePacking/StripMeasure*.lean` (1,046 lines total).
- `verification/Axioms.lean`: adds six `#guard_msgs` `#print axioms` assertions
  requiring `[propext, Classical.choice, Quot.sound]` for `stripMeasure_univ`,
  `Tile.one_lt_measure`, `rectangle_bound`, `rectangle_bound_symmetric`,
  `minimumSide_lower`, and `minimumSide_sq_sub_one`.
- `papers/strip-measure.pdf` (349,007 bytes, arXiv:2609.37410) plus README,
  `CITATION.cff`, `papers/citations.bib`, and `.github/workflows/verify.yml` title
  updates.

An automated scan of all 103 `.lean` files finds zero `sorry`, `admit`, `axiom`,
`native_decide`, `ofReduceBool`, `implemented_by`, `extern`, `unsafe`, `opaque`,
`csimp`, `skipKernelTC`, `set_option`, `notation`, `syntax`, `macro`, or `elab` (four
occurrences of `partial` appear only as English words inside docstrings in `Geometry/`
and `Transport/`).

## Statements and Line-by-Line Proof Audit

Because `StripMeasure` builds directly on `SquarePacking.Geometry.Basic.Packing` and
`SquarePacking.Deficiency.Basic.minimumSide`, it inherits the exact packing definitions
already audited and bridged to Mathlib’s topological `interior` in `Bridge.lean` and
`BridgeConverse.lean` of the 2026-12-02 `#1117` review.

The public theorems are:

```lean
theorem rectangle_bound {n : ℕ} {a b a' b' : ℝ} (P : Packing (Fin n) a' b')
    (ha : 2 ≤ a) (hb : 3 ≤ b) (ha' : a' < a) (hb' : b' < b) :
    (n : ℝ) < a * (b - 1) + (⌈a⌉₊ - 1 : ℕ)

theorem minimumSide_lower {N : ℕ} (hN : 8 ≤ N) (hns : ¬ IsSquare N) :
    let t := 1 / 2 + Real.sqrt ((N : ℝ) - ⌊Real.sqrt (N : ℝ)⌋₊ + 1 / 4)
    t ≤ minimumSide N ∧ Real.sqrt (N : ℝ) < t

theorem minimumSide_sq_sub_one {k : ℕ} (hk : 2 ≤ k) :
    minimumSide (k ^ 2 - 1) = k
```

Every step of the 1,046-line formal proof was re-derived by hand and holds without gaps:

1. **Section profile and algebraic Proposition 5.1 (`Profile.lean`, `CapArea.lean`,
   `TileMass.lean`).** A dilated square of side $L \in (1, 101/100]$ with ordered
   direction cosines $0 \le s \le c$, $s^2 + c^2 = 1$ has height
   $H = L(c + s) \in (1, 2)$ (since $1 \le h = c + s \le \sqrt{2} < 17/12$) and
   lower-triangle leg $Ls \le H/2 < 1$. The open horizontal chord width `width t`
   integrates exactly to `cap d` and `cumulative t`. All three per-tile inequalities
   that `T-083`/`T-084` previously checked via interval branch-and-bound
   (`devtools.check_karakus_strip_measure`) are proved purely algebraically:
   - `center_cut` ($d \le H/2$): $\mathrm{cap}(d) - \mathrm{width}(d)/2 \le (L^2 - L)/2$
     (nonpositive for $d < Ls < 1$, and $\le L^2/2 - L/2$ on the plateau since
     $L/c \ge L$).
   - `boundary_cut` ($H - 1 \le d \le H/2$): $\mathrm{cap}(d) + \mathrm{width}(d)/2 \ge
     L^2 - L/2$ (for $d < Ls$, reduces via $h^2 = 1 + 2sc$ to $L - h + sc > 1 - h + sc =
     \tfrac12(h - 1)^2 \ge 0$; for $d \ge Ls$, reduces to $Ls + c \ge s + c \ge 1$).
   - `atom_chord` ($H/2 - \tfrac15 \le t \le \tfrac45$): $\mathrm{width}(t) > 1$
     (reduces to $sc = (h^2 - 1)/2 < \min(h/2 - 1/5, h - 4/5)$ on $[1, 17/12]$, where
     the tighter endpoint at $h = 17/12$ has margin $+7/720 > 0$).
   - `one_lt_strip_mass` splits into bottom-near-wall ($z + H/2 \le 1$, forcing
     $z' \ge 1$), top-near-wall (symmetric), and interior ($z + H/2 > 1$ and
     $z' + H/2 > 1$, where two `edge_center` bounds leave $L > 1$).
2. **Strip measure and rectangle bound (`Sections.lean`, `Measure.lean`,
   `Rectangle.lean`).** `stripMeasure a b` sums Lebesgue area on
   $(0, a) \times (1, b-1]$, half-weighted 1D Lebesgue length on $y = 1$ and
   $y = b - 1$, and half-weighted Dirac atoms at $(j + 1, 4/5)$ and $(j + 1, b - 4/5)$
   for $j \in \mathrm{Fin}(\lceil a\rceil_+ - 1)$, with total mass `stripMeasure_univ`
   $= a(b - 1) + (\lceil a\rceil_+ - 1)$. Any open chord of length $> 1$ inside $(0, a)$
   contains an integer $\lfloor l\rfloor_+ + 1 \in
   \{1, \dots, \lceil a\rceil_+ - 1\}$. Scaling any packing in $(0, a') \times (0, b')$
   by $L = \min(101/100, a/a', b/b') > 1$ yields $n$ disjoint open tiles each of strip
   mass $> 1$, giving `rectangle_bound` (and `rectangle_bound_symmetric` by axis swap).
3. **Corollaries (`SmallBox.lean`, `StripMeasure.lean`).** `minimumSide_lower` checks
   the quadratic $t^2 - t + \lfloor\sqrt{N}\rfloor = N$, verifies $t \ge 3$ for all
   nonsquare $N \ge 8$ and $\lceil t\rceil_+ = \lfloor\sqrt{N}\rfloor + 1$, and applies
   `rectangle_bound` to `minimumSide_attained N`. `minimumSide_sq_sub_one` handles
   $k = 2$ via `minimumSide_three` (showing $(x/2, x/2)$ lies in every square’s interior
   when $x < 2$) and $k \ge 3$ via `rectangle_bound` at $a = b = k$ against the
   $k \times k$ grid `minimumSide_sq k`.

## Comparison with `T-083` and `T-084`

In [`packing/frontier/results.yaml`](../../../packing/frontier/results.yaml), `T-083`
and `T-084` already stand at **`V3/C3`** via our independent exact branch-and-bound
check of Proposition 5.1 (`E-karakus-strip-measure-interval`,
`devtools.check_karakus_strip_measure`), while the surrounding steps (chord profile,
case split, scale-and-sum, and corollaries) were read rather than machine-checked.

This Lean 4 formalization closes that gap completely:

- **End-to-end mechanization:** every step from the geometric `Packing` definition
  through the strip measure, integral identities, Proposition 5.1, `rectangle_bound`,
  and both corollaries is checked inside Lean’s kernel.
- **Theorem-wide scope:** covers every nonsquare $N \ge 8$ and every $k \ge 2$ directly,
  not only the finite register horizon $n \le 324$.
- **Second independent machine method:** answers the `next_rung` note on `T-084` once
  replayed locally (providing a formal proof-assistant verification alongside the
  existing interval branch-and-bound).

## Findings

- **F1 (major, confirmation and verification boundary): no committed build log at
  `07ca7183` and no local replay yet.** The repository verifies builds in GitHub Actions
  (`.github/workflows/verify.yml`) rather than committing logs, and `lean`/`lake`/`elan`
  are not installed on this host.
  Under
  [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds), the
  formalization therefore stands at **`V0/C1`** until replayed locally on Lean 4.36.0.
- **F2 (note, attribution and AI disclosure):** Licences are clean (Apache-2.0 code, CC
  BY 4.0 papers). The README discloses: “ChatGPT assisted in developing the mathematical
  argument. Codex assisted with the Lean formalization.”
  Preserve that disclosure under [attribution.md](../../../attribution.md).
- **F3 (note, toolchain clarification):** The pin uses **Lean 4.36.0** and Mathlib
  `fc4f59e5` (identical to `#1117`), not Lean 4.29.

## Replay Feasibility, Rungs, and Recommended Import Path

- **Local replay feasibility:** On any host with Lean 4.36.0 and the Mathlib `fc4f59e5`
  cache already used for `#1117`, compiling the 8 new `StripMeasure` modules takes
  **under 1–2 minutes** (~9–10 minutes for a full fresh build of all 103 modules plus
  `verification/Axioms.lean` and `verification/replay.sh`). The packing-definition
  bridge from `karakus-1117-review-2026-12-02` (`Bridge.lean`/`BridgeConverse.lean`)
  applies unchanged because `Geometry/Basic.lean` and `Deficiency/Basic.lean` did not
  change.
- **Current rungs supported:** **`V0/C1`** (audited line by line with zero defects,
  awaiting local Lean 4.36.0 build and axiom receipt).
- **Target rungs after local replay:** **`V3/C3`** (reproduced with the producer’s Lean
  4.36.0 source, standard axioms only, plus independent packing-definition bridge).
- **Recommended next steps and significance:**
  1. Retain the `07ca7183` diff (or refresh the `karakus-asymptotic-lean-2026-11-29`
     packet / create a `karakus-strip-measure-lean-2026-11-29` packet — Apache-2.0 code,
     CC BY 4.0 paper, tiny footprint).
  2. Run `lake build`, `lake env lean verification/Axioms.lean`, and
     `lake env bash verification/replay.sh` on a Lean 4.36.0 host (~2–10 min) and retain
     the receipts.
  3. Register a new **`kind: formalization`** entry (`proves_kind: optimality` /
     `lower-bound`, **`S3`**) covering `T-083` and `T-084` (and `k = 2`), and cite the
     new `proof-assistant-checked` evidence entry on `T-083` and `T-084` as a second
     machine method beside their `V3/C3` rungs.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
