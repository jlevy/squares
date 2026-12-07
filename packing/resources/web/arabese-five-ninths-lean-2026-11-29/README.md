# Huilong Bian / ArabesE’s $W(L) \ge c_\delta L^{5/9}$ Asymptotic Waste Lower Bound in Lean, Pinned 2026-11-29

This packet retains the Palomar-registered Lean 4.35 formalization contributed by Huilong Bian
(`ArabesE`, ORCID `0009-0004-9227-8954`) and tracked by maintainer pointer issue
[jlevy/squares#1143](https://github.com/jlevy/squares/issues/1143) (bead `think-8n5b`):

- For every fixed $0 < \delta \le 1/2$, there exist $c_\delta, L_\delta > 0$ such that every
  packing of closed unit squares (over an arbitrary indexing type $\iota$) into $[0, L]^2$ with
  $L \ge L_\delta$ and $\delta \le \{L\} \le 1 - \delta$ leaves uncovered area
  $W(L) \ge c_\delta L^{5/9}$ (`SquarePacking.unrestricted_five_ninths` and
  `SquarePacking.least_waste_lower_bound`), with the half-integer corollary
  `SquarePacking.half_integer_divergence` ($W(k + \tfrac{1}{2}) / \sqrt{k + \tfrac{1}{2}} \to \infty$).

Its bibliography key is **[Bian five-ninths Lean 2026]**, and the theorem is recorded in
`packing/frontier/asymptotic-waste-bounds.yaml` (`lower_bounds`) at `V3/C1` (`S3`). It settles no
finite count $n \le 324$, so it does not enter `packing/frontier/results.yaml` (`think-kqi1`).
The blind stage 4 audit
([`docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md`](../../../../docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md))
verified licences, attribution disclosures, geometric definitions (`tile`, `box`, `uncovered`,
`leastWaste`, and `leastWaste_eq`), public theorem statements, escape-token hygiene across all 71
`.lean` files, and all retained producer and Palomar multi-kernel receipts (Lean 4.35.0,
Comparator, NanoDa, and Palomar `con-ron` on 48,131 declarations, exit 0;
`PALOMAR-2026-11-29-000043` v1 at `b92c5a59`). A fast (~2–5 min) local Lean 4.35.0 replay on a
Lean-equipped host remains queued to raise confirmation from `C1` to `C3`.

## Source and Pin

| Field | Value |
| --- | --- |
| Source | <https://github.com/ArabesE/unit-square-packing-palomar> |
| Revision | `67a53665dd04ffe0e9756e151dd235ce71fefb92`, tree `0964c2812c740de7f1a35450fd10d2560675fe3c`: “Link the registered Lean port to Hexagon v1 and its original proof” |
| Palomar registered commit | `b92c5a595de7f10a4e57f6e8cafd817c98ddf707` (`PALOMAR-2026-11-29-000043` v1; diff `b92c5a59..67a53665` touches five metadata/documentation files only, zero `.lean` or build-pin lines) |
| Committed | 2026-11-29T21:07:33Z, contributed by Huilong Bian (`ArabesE`, ORCID `0009-0004-9227-8954`) |
| Licence | Apache-2.0 (`LICENSE`, SHA-256 `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`) |
| Retrieved | 2026-12-07T07:05Z, full clone checked out at the pin |
| Pinned subtree | 101 files, 511,926 bytes, each by SHA-256 in [`acquisition/upstream-subtree.sha256`](acquisition/upstream-subtree.sha256) |
| Retained here | All 101 files, 511,926 bytes, byte-identical under [`source/`](source/) |
| Pinned only | None in `unit-square-packing-palomar` (see companion review repository below) |

### Companion Review Repository (Pinned by Commit and Tree Digest Only)

The companion Lean 4.24 reference and review repository carries **no root licence file** (all
rights reserved by default; `audit/phase-iii-independent/lean/LICENSE-Lean` is only a Lean notice).
Zero files are copied from it; it is pinned here by URL, commit, and Git tree digest only:

| Field | Value |
| --- | --- |
| Repository | <https://github.com/ArabesE/unit-square-packing-review> |
| Revision | `026b89d7a63d4fbf202de13a9eff4ee2aa292a98`, tree `ac76eeee594201a2d08e3217e4c416357086cdab` (2026-11-29T21:07:31Z: “Synchronize the review paper and citations with Hexagon v1 and Palomar”; tag `v1.0-review` at `480092bf18b1402d94a22acd4227b9b73b6828fb`) |
| Companion preprint | Hexagon `2611.01326v1` (<https://hexagonmath.org/2611.01326v1>, published 2026-11-29) |
| Custody | No files copied; pinned by URL, commit, and tree SHA only |

## Credit and AI Assistance, as the Source States Them

Under [`attribution.md`](../../../../attribution.md), AI systems are never credited authors:
the project credits `Bian` / `Huilong Bian` (`ArabesE`, ORCID `0009-0004-9227-8954`) as the
responsible human contributor and maintainer, while preserving the source’s verbatim AI-generation
disclosure from `unit-square-packing-review@026b89d7` (`publication/AI-DISCLOSURE.md`), matched by
`source/CITATION.cff` and `source/formalization.yaml`:

> Hexagon v1 lists Huilong Bian as the contributor and records the paper as primarily AI-generated,
> with no human author claimed. Bian selected the problem, proposed control theory and PID control
> as a starting point, and directed the work with instructions developed using ChatGPT-6.2. Bian
> reports understanding some central ideas and the overall proof structure and having checked only
> part of the contribution.
>
> The published disclosure credits Codex GPT-6.2 Astra with the discoveries, written proofs,
> computational implementations, Lean formalization and manuscript. It credits a separate Codex
> GPT-6.2 session with the mathematical and formal audits. Lean checked the formal proof terms.

Human academic peer review remains outstanding.

## What Is Retained

Retained byte-identical at their upstream paths under `source/`:

- **the Lean 4.35 development**: `Challenge.lean` (64 lines, containing the three deliberate
  Palomar theorem-statement `sorry` stubs, not imported by `Solution.lean`), `Solution.lean`,
  `Semantics.lean`, `Audit.lean`, `PhaseIII.lean`, all 66 modules under `PhaseIII/`,
  `lean-toolchain`, `lakefile.toml`, `lake-manifest.json`, `comparator.json`, `scripts/`, and
  `.github/workflows/palomar-preflight.yml`;
- **the retained producer and Palomar verification receipts**: `evidence/clean-build.log`
  (2,944 jobs, exit 0), `evidence/axioms.log`, `evidence/comparator.log`, `evidence/con-ron.json`
  (48,131 declarations, exit 0), `evidence/challenge-imports.json`, `evidence/source-inventory.json`,
  `evidence/static-preflight.json`, `evidence/dependency-pins.txt`,
  `evidence/initial-comparator-finding.txt`, `evidence/proof-migration.diff`,
  `evidence/redistribution.md`, and `evidence/requirements.md`; and
- **metadata, documentation, and licence**: `README.md`, `VERIFICATION.md`, `MIGRATION.md`,
  `REGISTER.md`, `CITATION.cff`, `formalization.yaml`, `.gitignore`, and `LICENSE` (Apache-2.0).

[`acquisition/sources.json`](acquisition/sources.json) records every file. From `packing/`,
`uv run --frozen --all-extras --group dev python -m devtools.acquire_source arabese-five-ninths-lean-2026-11-29 --check`
re-derives the packet against its declaration without a checkout.

**The import closure.** [`receipts/lean-closure.json`](receipts/lean-closure.json) (SHA-256
`fefce40278d5197c35ffab2d5bbfe35b0ed9ef1c432ec5fad7d59dd9da80cfb9`) records the complete import
closure of `Solution`: 70 project modules (7,440 lines, excluding `Challenge.lean`), `Mathlib`
the only external import (20 import lines), nothing missing, and zero occurrences of all twelve
kernel-escape tokens (`sorry`, `axiom`, `native_decide`, `ofReduceBool`, `implemented_by`,
`@[extern`, `debug.skipKernelTC`, `unsafe`, `+native`, `native := true`,
`reduceBool`/`reduceNat`, `trustCompiler`). Build pins: `leanprover/lean4:v4.35.0` and Mathlib
`56a005855ea17e0b0958f73ec801ae140b0a1679`.

## Stage 4 Audit

The blind stage 4 audit of 7 December 2026 (`think-8n5b`,
[`docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md`](../../../../docs/project/reviews/review-2026-12-07-arabese-1143-five-ninths.md))
audited the licences, attribution disclosures, geometric definitions, public theorem statements,
escape-token hygiene, and all retained multi-kernel receipts in `source/evidence/`, establishing
`V3/C1` upon retention with target `V3/C3` after a local Lean 4.35.0 replay.
