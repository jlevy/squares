# Huilong Bian / ArabesE’s $W(L) \ge c_\delta L^{5/9}$ Asymptotic Waste Lower Bound in Lean 4 (#1143): Stage 4 Review

**Date:** 2026-12-07 UTC. **Subject:** the claim tracked by maintainer pointer issue
[#1143](https://github.com/jlevy/squares/issues/1143), contributed by Huilong Bian
(`ArabesE`, ORCID `0009-0004-9227-8954`), in the Palomar-registered Lean 4.35 repository
[ArabesE/unit-square-packing-palomar](https://github.com/ArabesE/unit-square-packing-palomar/tree/67a53665dd04ffe0e9756e151dd235ce71fefb92)
at commit `67a53665dd04ffe0e9756e151dd235ce71fefb92` (Palomar registered commit
`b92c5a595de7f10a4e57f6e8cafd817c98ddf707`, `PALOMAR-2026-11-29-000043` v1), with
companion Lean 4.24 review repository
[ArabesE/unit-square-packing-review](https://github.com/ArabesE/unit-square-packing-review/tree/026b89d7a63d4fbf202de13a9eff4ee2aa292a98)
at `026b89d7a63d4fbf202de13a9eff4ee2aa292a98` (tag `v1.0-review` at `480092bf`):

For every fixed $0 < \delta \le 1/2$, there exist $c_\delta, L_\delta > 0$ such that
every packing of unit squares into $[0, L]^2$ with $L \ge L_\delta$ and
$\delta \le \{L\} \le 1 - \delta$ has uncovered area $W(L) \ge c_\delta L^{5/9}$
(`SquarePacking.unrestricted_five_ninths`, `SquarePacking.least_waste_lower_bound`, and
the half-integer corollary `SquarePacking.half_integer_divergence`).

**Reviewed at:** `origin/main` (`87bb5745ba`) and upstream pins `67a53665` (Palomar) and
`026b89d7` (review).

**Reviewer:** Gemini (Google DeepMind), an AI reviewer in a blind Stage 4 review lane
prompted independently of the intake triage lane.
It read the cloned repositories as data, audited licences, attribution disclosures,
geometric definitions, public theorem statements, escape tokens across all 71 Lean
files, and all retained build/axiom/kernel receipts.
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary

**Verdict: definitions, statements, escape-token hygiene, licence, and producer/Palomar
multi-kernel receipts all audit clean; no local Lean 4.35 replay ran on this host.**

| Check | Result |
| --- | --- |
| Primary repository (`unit-square-packing-palomar@67a53665`) | Apache-2.0 (`LICENSE`, 101 files, 511,926 bytes; 71 `.lean` files, 7,504 lines) |
| Companion repository (`unit-square-packing-review@026b89d7`) | No root licence file (all rights reserved; pin by commit/digest only) |
| Lean statements (`Challenge.lean`, `Solution.lean`, `Semantics.lean`) | Faithful to $W(L)$ in `asymptotic-waste-bounds.yaml`; arbitrary index type $\iota$; real exponent `(5/9 : ℝ)` |
| Escape tokens in `Solution.lean` and dependencies | 0 `sorry`, 0 `admit`, 0 `axiom`, 0 `native_decide`, 0 `unsafe`/`implemented_by`/`extern`/`partial` |
| `sorry` count in `Challenge.lean` | 3 deliberate Palomar theorem stubs (`Challenge.lean:49,56,62`), not imported by `Solution.lean` |
| Axioms (from retained `evidence/axioms.log` and `comparator.log`) | `[propext, Classical.choice, Quot.sound]` only for all three public theorems |
| Retained third-party kernel checks | Lean 4.35.0 kernel + Comparator + NanoDa + Palomar `con-ron` (48,131 declarations, exit 0) |
| Local replay here | Not run (`lean`/`lake`/`elan` not installed on this host) |

Key context against the existing record:

- **Strictly stronger than Roth–Vaughan (1978)** ($1/2 \to 5/9 \approx 0.5556$),
  answering Chung and Graham’s Challenge 3 with $c = 1/18$ and refuting Challenge 2 for
  $c > 2/45$.
- **Strictly weaker in exponent than Karakuş’s contemporaneous `#1117`**
  ($3/5 = 0.6000$, uniform in $\delta$, no threshold $L_\delta$; committed the same day,
  2026-11-29, and locally built and recorded in
  [`asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)
  on 2026-12-02).
- **Distinct mathematical and verification value:** unlike Karakuş’s `#1117` (which uses
  compactness by contradiction for local orientation stability and yields an ineffective
  constant), `PhaseIII/Main.lean` uses an explicit compactly supported smooth kernel and
  explicit algebraic parameter selection (`small_error`), making the constant effective
  in principle; and its proof is independently checked by three Lean-ecosystem kernels
  (Lean 4.35, NanoDa, and Palomar’s Rust `con-ron`).

## Scope

**Audited directly from the cloned pins:**

- `arabese-palomar@67a53665`: `LICENSE`, `CITATION.cff`, `lean-toolchain`,
  `lakefile.toml`, `formalization.yaml`, `VERIFICATION.md`, `Challenge.lean`,
  `Solution.lean`, `Semantics.lean`, `PhaseIII/Statement.lean`, `PhaseIII/Main.lean`,
  `PhaseIII/HalfIntegers.lean`, `PhaseIII/Fraction.lean`, `PhaseIII/Budget.lean`, git
  diff `b92c5a59..67a53665`, and all files under `evidence/` (`clean-build.log`,
  `axioms.log`, `comparator.log`, `con-ron.json`, `dependency-pins.txt`,
  `source-inventory.json`, `static-preflight.json`, `challenge-imports.json`,
  `initial-comparator-finding.txt`).
- Automated token audit across all 71 `.lean` files (7,504 lines) of `arabese-palomar`.
- `arabese-review@026b89d7`: `README.md`, `CITATION.cff`,
  `publication/AI-DISCLOSURE.md`, licence inventory, and `lean-toolchain` (`v4.24.0`).

**Not executed here:** `lake build` or Comparator/NanoDa/`con-ron` replay (`lean` and
`elan` are not installed on this host).

## Statements and Definitions

`Challenge.lean` and `Solution.lean` state the same four definitions and three theorems
in namespace `SquarePacking` (matched byte-for-byte in elaborated form by Comparator per
`evidence/initial-comparator-finding.txt` and `evidence/comparator.log`):

- **`tile (c : ℂ) (θ : ℝ) : Set ℂ`** (`Solution.lean:19-21`): image of
  $[-\tfrac12, \tfrac12]^2$ under $t \mapsto c + e^{i\theta}(t_1 + i t_2)$. Because a
  square is reflection-symmetric, all isometric copies of $[0,1]^2$ are covered.
- **`box (L : ℝ) : Set ℂ`** (`Solution.lean:24`):
  $\{z \in \mathbb{C} \mid 0 \le \operatorname{Re} z \le L \land 0 \le \operatorname{Im} z \le L\} = [0, L]^2$.
- **`uncovered L c θ`** (`Solution.lean:27-28`):
  `volume.real (box L \ ⋃ i, tile (c i) (θ i))`, the planar Lebesgue area of $[0, L]^2$
  outside the union of closed tiles.
  In `Semantics.lean:50-56`, `closed_waste` proves that for any finite packing of $n$
  interior-disjoint tiles inside `box L` ($L \ge 0$), this equals $L^2 - n$.
- **`leastWaste L`** (`Solution.lean:31-35`): `sInf` of `uncovered L c θ` over all
  finite packings (`n : ℕ`, `c : Fin n → ℂ`, `θ : Fin n → ℝ`) contained in `box L` with
  pairwise disjoint topological interiors (`interior` from Mathlib).
  Because `n = 0` is included and $n \le L^2$, the set is nonempty and finite, and
  `leastWaste_eq` (`Solution.lean:39-70`) proves
  `leastWaste L = PackingAudit.minimumWaste L`. This is identical to $W(L)$ in
  [`packing/frontier/asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml).

The three public theorems (`Solution.lean:73-103`) are:

1. `SquarePacking.unrestricted_five_ninths`: for every $0 < \delta \le 1/2$, there exist
   $k > 0$ and $T > 0$ such that for all $L \ge T$ with $\delta \le L - \lfloor L\rfloor
   \le 1 - \delta$ and every indexing type `ι` (finiteness is proved from area in
   `Semantics.lean:84-101`), every valid packing satisfies
   $k \cdot L^{(5/9 : \mathbb{R})} \le \mathrm{uncovered}\;L\;c\;\theta$.
2. `SquarePacking.least_waste_lower_bound`: the same bound on `leastWaste L`.
3. `SquarePacking.half_integer_divergence`: for every $C \in \mathbb{R}$, there exists
   $k_0 \in \mathbb{N}$ such that
   $C\sqrt{k + \tfrac12} < \mathrm{leastWaste}(k + \tfrac12)$ for all $k \ge k_0$.

Every exponent carries explicit real ascription `(5/9 : ℝ)`, `L - ⌊L⌋` equals the
fractional part $\{L\}$ for $L \ge T > 0$, and no hypothesis, variable, or custom
notation/instance shadows standard Mathlib meanings.

## Escape-Token Hygiene and Verification Receipts

Scanning all 71 `.lean` files in `arabese-palomar@67a53665` found:

- **Zero** occurrences of `admit`, `axiom`, `native_decide`, `ofReduceBool`,
  `implemented_by`, `extern`, `unsafe`, `opaque`, `csimp`, `skipKernelTC`, `partial`,
  `notation`, `syntax`, `macro`, or `elab`.
- **Three** occurrences of `sorry`, all in `Challenge.lean` (lines 49, 56, 62), which is
  Palomar’s challenge specification file and is not imported by `Solution.lean`.
- **Three** `set_option maxHeartbeats` declarations (`Audit.lean:512`,
  `PhaseIII/Budget.lean:55`, `PhaseIII/GeometricData.lean:44`).

Commit `67a53665` differs from the Palomar-registered commit `b92c5a59` in exactly 5
metadata/documentation files (`CITATION.cff`, `README.md`, `REGISTER.md`,
`VERIFICATION.md`, `formalization.yaml`); zero `.lean` files, `lakefile.toml`,
`lake-manifest.json`, or `lean-toolchain` lines changed.

The `evidence/` directory retains complete producer and third-party verification records
at Lean `4.35.0` (compiler `eb6cafb7`) and Mathlib `56a00585`:

- `evidence/clean-build.log`: fresh build of 2,944 jobs, exit 0 (only benign linter
  warnings on `unusedSimpArgs` and `haveILetI`, plus expected `sorry` warnings on
  `Challenge.lean`).
- `evidence/axioms.log`: confirms `[propext, Classical.choice, Quot.sound]` only for all
  three public theorems.
- `evidence/comparator.log` and `evidence/con-ron.json`: Comparator accepts `Solution`
  against `Challenge`, and all three kernels — Lean’s default kernel, NanoDa, and
  Palomar’s Rust `con-ron` (48,131 declarations, exit 0) — accept the exported proof.
- Public Palomar Registry record `PALOMAR-2026-11-29-000043` v1 (workflow run
  `PalomarSubmission/actions/runs/46227327634`).

## Licences, Attribution, and AI Disclosure

- **Licences:** `ArabesE/unit-square-packing-palomar@67a53665` carries a verified
  **Apache-2.0** root `LICENSE` (SHA-256 `cfc7749b...`) and totals only 511,926 bytes
  across 101 files, so it can be retained in full in a source packet under `OR-18`. By
  contrast, `ArabesE/unit-square-packing-review@026b89d7` has **no root licence file**
  (`audit/phase-iii-independent/lean/LICENSE-Lean` is only a Lean notice); it is all
  rights reserved and must be pinned by commit/digest only, never copied verbatim.
- **Attribution and AI disclosure ([attribution.md](../../../attribution.md)):**
  `CITATION.cff` and `arabese-review/publication/AI-DISCLOSURE.md` list **Huilong Bian**
  (ORCID `0009-0004-9227-8954`, GitHub `ArabesE`) as contributor who initiated and
  directed the project, proposed control-theory/PID starting ideas, and checked part of
  the work, while stating that Hexagon `2611.01326v1` claims **no human author** and
  credits Codex GPT-6.2 Astra with the discoveries, proofs, Lean formalization, and
  manuscript (and a separate Codex session with the audits).
  Under `attribution.md`, AI systems are never credited authors: credit `Bian` /
  `Huilong Bian` (`ArabesE`) as the responsible human contributor, preserve the full
  AI-generation and partial-check disclosure verbatim, and flag the “no human author
  claimed” phrasing for owner confirmation.

## Findings

- **F1 (major, confirmation boundary): no local replay yet.** `lean`, `lake`, and `elan`
  are not installed on this host, so the build and axiom checks rest on the retained
  producer and Palomar receipts in `evidence/`. Because those receipts are complete,
  pinned, and unmodified between `b92c5a59` and `67a53665`, they qualify for producer
  source-build admission to **`V3`** under
  [epistemics.md](../../../epistemics.md#reported-formal-proofs-and-source-builds), with
  confirmation at **`C1`** until replayed here.
- **F2 (minor, custody boundary): companion review repo unlicenced.** Retain only
  `ArabesE/unit-square-packing-palomar@67a53665` (Apache-2.0); pin
  `ArabesE/unit-square-packing-review@026b89d7` by commit and digest only.
- **F3 (note, scope and comparison with `#1117`):** Settles no finite count $n \le 324$,
  so it belongs in
  [`packing/frontier/asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml)
  rather than `results.yaml` (`think-kqi1`). Its exponent $5/9$ is strictly below
  Karakuş’s contemporaneous $3/5$ (`#1117`, committed the same day, 2026-11-29), but its
  proof avoids compactness-by-contradiction in the orientation estimate (making the
  constant effective in principle, though existentially quantified in Lean) and carries
  independent multi-kernel verification (Lean 4.35, NanoDa, `con-ron`).
- **F4 (note, attribution edge case):** Confirm with the owner how `attribution.md`
  displays a contributor (`Huilong Bian`) whose source explicitly disclaims human
  authorship on Hexagon `2611.01326v1`.

## Replay Feasibility, Rungs, and Recommended Import Path

- **Local replay feasibility:** Requires `elan` + Lean `4.35.0` + Mathlib `56a00585`
  cache (the exact same toolchain/Mathlib pin as `T-245`). With only 71 small `.lean`
  files (7,504 lines, 1–6 s per file in `evidence/clean-build.log`), a local
  `lake build` plus `#print axioms` check will take **~2–5 minutes** on any host with
  Lean 4.35.0 installed — trivially within the compute cap.
- **Current rungs supported:** **`V3/C1`** upon retaining the Apache-2.0 Palomar packet
  and recording this audit (complete producer/Palomar `build_receipt`, `axioms_receipt`,
  `comparator.log`, and `con-ron.json` retained at identical Lean source).
- **Target rungs after local replay:** **`V3/C3`** (reproduced with the producer’s Lean
  4.35 source; trusts Lean 4.35 kernel + Mathlib cache; no human expert review or human
  oversight record, so below `V4`/`C4` and rung 5).
- **Recommended next steps and significance:**
  1. Retain `ArabesE/unit-square-packing-palomar@67a53665` (Apache-2.0, 511 KB) in a
     source packet, pinning `unit-square-packing-review@026b89d7` by digest only.
  2. Add a row to `packing/frontier/asymptotic-waste-bounds.yaml` recording the $5/9$
     lower bound alongside Karakuş’s $3/5$ row (marking its contemporaneous date
     2026-11-29, effective-in-principle proof architecture, multi-kernel Palomar checks,
     and AI-generation disclosure).
  3. Queue a fast (~5 min) Lean 4.35 replay on a Lean-equipped host to raise `C1` to
     `C3`.
  4. Significance: **`S3`** (distinct noteworthy independent Lean 4 formalization
     breaking the Roth–Vaughan $1/2$ barrier with multi-kernel checks, while superseded
     in exponent by Karakuş’s contemporaneous $3/5$).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
