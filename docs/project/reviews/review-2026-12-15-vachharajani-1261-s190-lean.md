# Poojan Vachharajani’s Lean 4 Proof That $s(190) = 14$ (#1261): Stage 4 Mathematical Review

**Date:** 2026-12-15 UTC. **Subject:** the claim of issue
[#1261](https://github.com/jlevy/squares/issues/1261) (“`s(190) = 14` (Lean 4 formal
proof): registration request”, filed 2026-12-15T13:51:47Z by `pj-mathematician` / Poojan
Vachharajani), pinned at
[pj-mathematician/square-packing-proofs@3a9d0641](https://github.com/pj-mathematician/square-packing-proofs/tree/3a9d064145b0b6581220d46845547bed0fd43ee0)
(tag `v1.0.0`; Zenodo concept DOI
[10.5281/zenodo.25241145](https://doi.org/10.5281/zenodo.25241145), v1.0.0 record
[10.5281/zenodo.25241146](https://doi.org/10.5281/zenodo.25241146); Apache-2.0 licence):

- **Main theorem (`SqPack.isOptimal_190`):** `SqPack.IsOptimal 190 14` — equivalently,
  $s(190) = 14$ for unrestricted packing of 190 closed unit squares in a square
  container with independent rotations, pairwise disjoint open interiors, and boundary
  contact permitted. This closes the open optimal-packing case $n = 190$ (previously
  bracketed as $13.86450228 < s(190) \le 14$) and establishes the $k = 14$ instance of
  $s(k^2 - 6) = k$.

| File in `pj-mathematician/square-packing-proofs@3a9d0641` | Bytes | SHA-256 |
| --- | ---: | --- |
| `LICENSE` | 11,357 | `b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1` |
| `s190/AUDIT.md` | 6,759 | `ddc172eaacb301922e783d2e361ecbd0012fe12e5d3a857f4c0149d8f081326d` |
| `s190/lean/SqPack/lean-toolchain` | 25 | `582a63f8f9c5128067b688778c1051cf1464c3ca9d57b9325025c051c29b774a` |
| `s190/lean/SqPack/SqPack/Basic.lean` | 7,574 | `57f3d1491db7ec8d483fce0d0ae1d911e6c5de980a2dde15b02dc64d4dac8a0a` |
| `s190/lean/SqPack/SqPack/MeasureCover.lean` | 5,197 | `6a03d7f7c6acfbdc62b87417766dce75fb9ea69e441e3e1bb3b5404df903aaa1` |
| `s190/lean/SqPack/SqPack/Draft/R20OneTree.lean` | 310 | `8e657d5f455245924ea67edef4ba7b02db21ae71c62f2193f33d11643146e3c8` |
| `s190/lean/SqPack/SqPack/Draft/FundedGrid.lean` | 3,600 | `6cc563cef5493dcd474489e3101976ad41f47078022323412b9275ca812b0fad` |
| `s190/lean/SqPack/SqPack/Draft/FundedData.lean` | 66,221 | `3b253964687e9abe2e8d7640263b278ee6fbf7f2d25acdbc24bbd7803b346470` |
| `s190/receipts/print_axioms.txt` | 9,569 | `99b33ea7f5dbbb34274c7f4dc2defe798bb516b61bdb9d51c40fb8c4105cba3f` |
| `s190/receipts/ONE_TREE.sha256` | 8,186,013 | `0396299a7c6c04e923c6f316984be3752f55661a1a710f39ebb8431f7c45fa11` |

Full SHA-256 pins for all 31 core audited files and the live Zenodo `v1.0.0` metadata
(`244,427,608` bytes, `md5:c0295112f7cb481b0e249c150c5538d0`) are retained in
[`out/custody-pins-1261.json`](../../../packing/resources/web/vachharajani-1261-review-2026-12-15/out/custody-pins-1261.json).

**Reviewed at:** `main` at `9571c6cbfa` and
`pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0`.

**Reviewer:** Gemini, strongest tier, high reasoning: an AI reviewer run as a blind
Stage 4 mathematical and computational review lane, prompted independently of any triage
or records lane. Issue #1261 discloses Anthropic Claude Fable 5.2 and OpenAI GPT-6.2
Astra assistance, so the reviewer shares zero AI system families with the producer.
The lane froze its plan and controls (`b803e20ccc`), then its clean-room checkers and
self-tests (`f5fc8328a0`), then its findings (`893fed58b9`), before writing this
document; all digests are retained in
[`packing/resources/web/vachharajani-1261-review-2026-12-15/`](../../../packing/resources/web/vachharajani-1261-review-2026-12-15/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**Verdict: the mathematical theorem $s(190) = 14$ is confirmed (independently
re-implemented) with zero blocking, major, or minor defects.
Our clean-room exact `__int128` C++17 geometric verifier independently decided 100% of
the weighted-area cover on $[0, 14]^2$ in 91.82 s wall (629.5 s user CPU, 0.175
CPU-hours) while reading only the 4,549 integer seed codes of the measure and zero of
the 71,530 generated Lean certificate modules.
Every static Lean hygiene, definition, closure, and custody check passed across all
71,814 Lean files; local replay of the ~2,000 CPU-hour Lean 4.36.0 `lake build` was
deliberately not run per compute policy and is tracked as a separate follow-up bead for
`V4`/`V5` formalization confirmation.**

- **Independent clean-room proof of $s(190) = 14$:** Reading only the 4,549 integer
  codes of `Data.seeds` from `FundedData.lean` plus the central 2D patch $[5.8, 8.2]^2$
  of density $999{,}600{,}000$, our clean-room C++17 verifier (`r1261_verify_s190.cpp`,
  100% exact `__int128` arithmetic with directed rounding, zero floating-point bounds)
  verified exact $D_4$ symmetry, total mass $M = 189{,}851{,}368{,}724$, exclusion
  margin $190 T - M = 304{,}166 > 0$ at $T = 999{,}219{,}331$, and covered 100% of
  feasible poses in $[0.5, 7]^2 \times [0, 7/16]$ across `47,854,861` exact boxes:
  Regime 3 ($t = 0$, 4,225 cells, minimum open-limit mass $999{,}600{,}000 \ge T$),
  Regime 2 ($t \in (0, 1/128]$, 4,225 cells, `14,365,681` boxes, `36.09 s`), and Regime
  1 ($t \in [1/128, 7/16]$, 16,900 roots, `33,489,180` boxes, `55.73 s`). All three
  target-measure negative/consistency controls (`K0-6a`, `K0-6b`, `K0-6c`) passed.
- **Exhaustive Lean 4.36.0 static and closure audit:** Our blind scanner
  (`r1261_lean_audit.py`) scanned all `71,814` `.lean` files (`11,795,885` lines,
  `1,790,361,463` bytes) in `86 s` wall and found **`0` hard escape tokens** (`sorry`,
  `admit`, `axiom`, `native_decide`, `+native`, `native := true`,
  `reduceBool`/`reduceNat`, `ofReduceBool`/`ofReduceNat`, `trustCompiler`,
  `implemented_by`, `extern`, `unsafe`, `partial`, `opaque`, `meta`, `sorryAx`). Every
  one of the `830,140` `set_option` occurrences falls within nine benign resource,
  profiler, async-elaboration, and style-linter keys (zero `debug.*`). The transitive
  import closure of `SqPack.Draft.R20OneTree` contains exact `71,538` local modules (0
  missing), importing only `Mathlib` (71) and `Std` (1). Cross-check with
  `devtools.lean_closure` on the 70-module handwritten core reduction
  (`SqPack.Draft.FundedCellFloorsR18`) confirmed `0` missing modules and `0` escapes.
- **Definition and reduction fidelity:** Line-by-line inspection of `SqPack/Basic.lean`,
  `SqPack/MeasureCover.lean`, `SqPack/ArchiveBridge.lean`,
  `SquarePackingArchive/Geometry.lean`, and the full handwritten reduction through
  `SqPack/Draft/R20OneTree.lean` confirms exact agreement with this repository’s
  unrestricted packing convention (`conventions.md`): closed unit squares in $[0, L]^2$,
  independent real rotations, disjoint open interiors, boundary contact permitted.
- **Producer build receipts and custody:** `s190/receipts/SUMMARY.txt` and `RESULT.txt`
  record a fresh build of all `71,813` project modules in `38,605 s` (~10.72 h on a
  192-core box, `161,876` Lake jobs, all `167` `EXIT_CODES.tsv` entries `0`). All `88`
  declarations in `print_axioms.txt` (including `SqPack.isOptimal_190`) depend strictly
  on `[propext, Classical.choice, Quot.sound]`. Checking `ONE_TREE.sha256` (`71,832`
  entries) against the checkout matches `71,830 / 71,832` files byte-for-byte (including
  all `71,814` `.lean` files); the sole two differences are `lakefile.toml` and
  `lake-manifest.json`, where Mathlib’s `v4.36.0` tag was pinned to commit
  `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` as documented in `AUDIT.md` Section 5.
- **Unrun local Lean replay (F1):** Local `lake build` (~2,000 CPU-hours) was not run
  per compute policy (and `elan`/`lake` are absent on this host).
  The mathematical theorem $s(190) = 14$ is independently decided at **`V3/C3`** by our
  clean-room C++17 verifier, while independent kernel replay of the Lean 4.36.0 artifact
  (`V4`/`V5`) remains open for a cloud/proof-box follow-up bead.

## Claims by Status

| Claim of #1261 | Status | Result |
| --- | --- | --- |
| Upper bound $s(190) \le 14$ (`SqPack.packable_grid`) | confirmed (independently re-implemented) | $14 \times 14$ grid holds $196 \ge 190$ unit squares in $[0, 14]^2$ |
| Measure total mass $M = 189{,}851{,}368{,}724$, exact $D_4$ symmetry, and $190 T - M = 304{,}166 > 0$ | confirmed (independently re-implemented) | 4,549 seeds expand to 16,686 horizontal segments (`half_weight = 92,046,836,362`), vertical transpose, and $[5.8, 8.2]^2$ patch (`5,757,696,000`); `sym_x = sym_y = true` |
| Lower bound $s(190) \ge 14$ via weighted-area cover on $[0, 14]^2$ | confirmed (independently re-implemented) | Clean-room `__int128` C++17 verifier decided 100% of Regimes 1, 2, 3 across `47,854,861` boxes in `91.82 s` wall (`629.5 s` CPU), reading zero generated Lean modules; all `K0-6` controls pass |
| Lean 4.36.0 static hygiene, definition fidelity, and custody (`3a9d0641`) | static scan and line audit decided | `71,814` `.lean` files (`11.80M` lines), `0` hard escape tokens; `71,538`-module closure of `R20OneTree` clean; `71,830/71,832` `ONE_TREE.sha256` exact (+2 documented Lake commit pins) |
| Independent Lean 4.36.0 kernel replay (`lake build` on `R20OneTree`) | not run locally (policy) | ~2,000 CPU-hour build deferred to follow-up bead (F1); producer receipts (`SUMMARY.txt`, `print_axioms.txt`, `EXIT_CODES.tsv`) are internally consistent |

## Scope and Custody

- **Before Commit 1 (`b803e20ccc`):** Read only GitHub issue #1261
  (`programs/issue-1261.json`), `packing/frontier/n-190.md`, `epistemics.md`, and
  `packing/campaign/result-import.md`. Froze `programs/plan.md`,
  `programs/controls-plan.json`, and `programs/issue-1261.json`.
- **Before Commit 2 (`f5fc8328a0`):** Built and self-tested clean-room checkers
  `programs/r1261_lean_audit.py` (`K0-1`, `K0-2`, `K0-3`, `K0-5`) and
  `programs/r1261_measure_cover.cpp` (`K0-4a`–`K0-4d`) on synthetic controls only; froze
  all digests before cloning the external repository.
- **Before Commit 3 (`893fed58b9`):** Shallow-cloned
  `pj-mathematician/square-packing-proofs` at exact commit
  `3a9d064145b0b6581220d46845547bed0fd43ee0` into external scratch space (`2.0 GiB`),
  verified Apache-2.0 licence and live Zenodo v1.0.0 record `25241146`, audited all
  `71,814` Lean files, cross-checked the 70-module handwritten core with
  `devtools.lean_closure`, read the core definitions and reduction files line-by-line,
  and wrote and ran `programs/r1261_verify_s190.cpp` across all three angle regimes and
  controls `K0-6a`–`K0-6c`.
- **Never run:** `lake build` (~2,000 CPU-hours).
  No third-party source file or Lean module is copied into this repository.

## Mathematical and Computational Audit

### 1. Problem Definition and Scaling Reduction (`Basic.lean`, `MeasureCover.lean`)

`SqPack/Basic.lean` defines a closed unit square `USq(x, y, θ)` as
$\{(X, Y) \in \mathbb{R}^2 : \lvert\cos\theta(X-x) + \sin\theta(Y-y)\rvert \le \tfrac12 \text{ and } \lvert -\sin\theta(X-x) + \cos\theta(Y-y)\rvert \le \tfrac12\}$
and `openSet` with strict $< \tfrac12$. `IsPacking L f` requires every closed square to
lie in $[0, L]^2$ and distinct open interiors to be disjoint, permitting arbitrary
independent real rotations and boundary contact.
`IsOptimal n L` states `Packable n L` and
$\forall L' < L,\ \neg\mathrm{Packable}\,n\,L'$. `SqPack/ArchiveBridge.lean` proves
equivalence with chelokot’s `SquarePackingArchive.Geometry` definitions.

`SqPack/MeasureCover.lean` proves `not_packable_of_measure_cover`: given a finite Borel
measure $\mu$ on $\mathbb{R}^2$ supported on $[0, L]^2$ with $\mu(Q) \ge T$ for every
closed unit square $Q \subset [0, L]^2$ and $n T > \mu([0, L]^2)$, no packing of $n$
unit squares fits in $[0, L']^2$ for any $L' < L$. The proof scales every center by
$\lambda = L / L' > 1$ while keeping side length $1$ and orientations fixed.
Because any two unit squares with disjoint open interiors are separated by a supporting
hyperplane with positive support sum $h_1(u) + h_2(-u) \ge 1 > 0$, scaling centers by
$\lambda > 1$ produces $n$ pairwise strictly disjoint closed unit squares inside
$[0, L]^2$. Finite additivity then gives
$n T \le \sum_{i=1}^n \mu(Q_i) = \mu(\bigcup_i Q_i) \le \mu([0, L]^2)$, contradicting
$n T > \mu([0, L]^2)$.

### 2. Structure of the Weight Function (`FundedGrid.lean`, `FundedData.lean`)

The measure $\mu$ on $[0, 14]^2$ is the sum of three nonnegative components:

1. **Horizontal 1D grid segments (`hBoard`):** `4,549` integer seed codes in
   `FundedData.lean` (`chunk0`–`chunk71`), decoded as `(p, start, len, units)` in base
   `141`, expanded over the 4-fold mirror orbit `(x -> 14 - x, y -> 14 - y)` into
   `16,686` horizontal line segments at $y = p/10$,
   $x \in [\text{start}/10, (\text{start}+\text{len})/10]$, with 1D linear density
   $10 \cdot \text{units}$ (total horizontal mass $92{,}046{,}836{,}362$).
2. **Vertical 1D grid segments (`vBoard`):** the exact transpose of `hBoard` (mass
   $92{,}046{,}836{,}362$), making $\mu$ exact $D_4$-symmetric.
3. **Central 2D patch:** the square $[5.8, 8.2]^2$ of area $5.76$ and uniform 2D area
   density $999{,}600{,}000$ (mass $5{,}757{,}696{,}000$).

Summing gives
$M = 2 \times 92{,}046{,}836{,}362 + 5{,}757{,}696{,}000 = 189{,}851{,}368{,}724$. With
threshold $T = 999{,}219{,}331$, we have
$190 T - M = 189{,}851{,}672{,}890 - 189{,}851{,}368{,}724 = 304{,}166 > 0$.

Why this is consistent with the trivial $14 \times 14$ packing of 196 squares (`K0-6a`):
heavy 1D line weights sit on the integer grid lines $x, y \in \{1, \dots, 13\}$, so
adjacent closed grid squares share boundary mass (minimum closed grid-square mass
$999{,}600{,}000 \ge T$), whereas the 196 open grid squares are disjoint from those
lines (`open_196_sum = 101,252,644,360 <= M`, `open_min = 100,282`, 192 of 196 below
$T$). Only when $L' < 14$ does center dilation by $14/L' > 1$ separate every pair of
closed squares.

### 3. Symmetry Reduction and Clean-Room C++17 Verification (`r1261_verify_s190.cpp`)

By exact $D_4$ symmetry of $\mu$ (explicitly checked across all $141 \times 140$ grid
cells: `exact_mirror_sym_x = true`, `exact_mirror_sym_y = true`, plus diagonal
transpose), every feasible pose $(x, y, \theta)$ in $[0, 14]^2$ maps to a pose with
$(x, y) \in [0.5, 7]^2$ and $\theta \in [0, \pi/4]$, hence half-tangent
$t = \tan(\theta/2) \in [0, \sqrt{2} - 1] \subset [0, 7/16]$ (since
$(7/16 + 1)^2 = 529/256 > 2$).

`programs/r1261_verify_s190.cpp` reads only the 4,549 integers of `Data.seeds` from
`FundedData.lean` and zero of the 71,530 generated Lean certificate files.
Every bound uses exact `__int128` arithmetic with directed floor/ceil rounding
(`SCALE = 10^9`, zero floating-point operations in certification):

| Regime | Domain in $[0.5, 7]^2 \times [0, 7/16]$ | Method (exact `__int128`) | Roots / cells | Boxes checked | Wall time | Status |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Regime 3 ($t = 0$) | 4,225 cells, axis-parallel | Exact bilinear corner minimum on strict interior lines + patch | 4,225 | 16,900 corners | $< 0.01\text{ s}$ | PASS (`min = 999,600,000 >= T`) |
| Regime 2 ($t \in (0, 1/128]$) | 4,225 cells, small angles | Singularity-free moving-rail biconcave bounds on 0.2-aligned cones (`RAIL_D = 5 * 2^24`), dynamic wall clip, critical-$y$ trapezoid strips | 4,225 | 14,365,681 | `36.09 s` | PASS (`3,708,792` lines, `3,827,689` mixed) |
| Regime 1 ($t \in [1/128, 7/16]$) | 16,900 roots ($65 \times 65 \times 4$) | Exact arc-enclosure biconcave bounds, corner-cap area shortcut, critical-$y$ trapezoid strips, greedy sound subset selection | 16,900 | 33,489,180 | `55.73 s` | PASS (`1,004` empty, `143,797` area, `12,327,831` lines, `4,280,408` mixed) |
| **Total** | **100% of $[0.5, 7]^2 \times [0, 7/16]$** | **Zero generated Lean modules read** | — | **47,854,861** | **`91.82 s`** | **PASS (`verdict = true`)** |

Total process CPU time for the complete end-to-end verification plus all three `K0-6`
controls was `629.49 s` user + `4.64 s` system (`0.175` CPU-hours on 8 threads).

### 4. Controls and Negative Checks

| Control | Purpose | Result | Receipt |
| --- | --- | --- | --- |
| `K0-1` | Synthetic `sorry` / `admit` detection | PASS (both caught) | `out/selftest-lean-audit.json` |
| `K0-2` | Synthetic 15-token escape suite (`axiom`, `native_decide`, `+native`, `ofReduceBool`, `implemented_by`, `unsafe`, `partial`, `opaque`, `meta`, `sorryAx`, etc.) | PASS (all 15 caught) | `out/selftest-lean-audit.json` |
| `K0-3` | Clean Lean file with decoy tokens inside comments and strings | PASS (0 false positives) | `out/selftest-lean-audit.json` |
| `K0-4a`–`K0-4d` | Pre-inspection exact measure-cover engine positive & mutant self-tests | PASS (all 4) | `out/selftest-measure-cover.json` |
| `K0-5` | $190 T > M$ exact arithmetic check & mutant $T - 1601$ refusal | PASS | `out/selftest-lean-audit.json` |
| `K0-6a` | $14 \times 14$ open vs closed grid packing on actual $s(190)$ measure | PASS (`open_sum = 101.25B <= M`, `192/196 < T`, `closed_min = 999.6M >= T`) | `out/verify-s190-cleanroom.json` |
| `K0-6b` | Mutant threshold $T' = 999{,}700{,}000$ on actual $s(190)$ measure | PASS — REFUSED (`mass = 999,600,000` at `[6.575, 6.575, t = 249/4096]`) | `out/verify-s190-cleanroom.json` |
| `K0-6c` | Mutant container side $L = 14.02$ on actual $s(190)$ measure | PASS — REFUSED (`mass = 484,676,663` at `[13.51, 0.54, t = 253/65536]`) | `out/verify-s190-cleanroom.json` |

## Findings

Zero blocking, major, or minor defects were found.
Two operational notes apply:

- **F1 (note — local Lean 4.36.0 kernel replay deferred per compute policy):** Replaying
  the full `71,813`-module Lean 4.36.0 proof takes ~2,000 CPU-hours (~10.7 h wall on a
  192-core host with $\ge 200\text{ GiB}$ free SSD and `vm.max_map_count >= 262144`) and
  was intentionally not run locally.
  This does not hold back the mathematical theorem $s(190) = 14$, which is independently
  re-implemented and decided at `V3/C3` by our clean-room C++17 verifier, but
  independent formalization replay (`V4`/`V5`) should be tracked as a dedicated
  follow-up bead pinned to `3a9d064145b0b6581220d46845547bed0fd43ee0`.
- **F2 (note — `ONE_TREE.sha256` two-file Lake pin delta):** `71,830` of `71,832`
  entries in `s190/receipts/ONE_TREE.sha256` match byte-for-byte (including all `71,814`
  `.lean` files). The remaining two entries (`lakefile.toml` and `lake-manifest.json`)
  reflect the post-build commit pin of Mathlib `v4.36.0` to
  `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`, explicitly documented with both before-
  and after-hashes in `s190/AUDIT.md` Section 5.

## Recommended Registration Metadata

- **Target record:** `packing/frontier/results.yaml` and `packing/frontier/n-190.md`
  (separate registration pass; not modified by this review).
- **Credit & provenance:** Poojan Vachharajani (`pj-mathematician`), Apache-2.0,
  `pj-mathematician/square-packing-proofs@3a9d0641` (`v1.0.0`, Zenodo DOI
  `10.5281/zenodo.25241145` / `10.5281/zenodo.25241146`), building on vendored
  Apache-2.0 geometry libraries of Hakan Karakuş and chelokot.
- **Recommended rungs for $s(190) = 14$:** **`V3/C3`** (confirmed: independently
  re-implemented clean-room exact `__int128` C++17 verifier decided 100% of the
  weighted-area cover on $[0, 14]^2$ with zero authoring-family overlap, zero generated
  Lean modules read, and all `K0-1`–`K0-6` controls passing).
- **Significance & novelty:** **`S5`**, **`previously-published`** — closes the open
  optimal-packing case $n = 190$ and establishes the $k = 14$ instance of
  $s(k^2 - 6) = k$.
- **Follow-up bead (optional `V4`/`V5` formalization replay):** Fresh Lean 4.36.0 kernel
  build of `SqPack.Draft.R20OneTree` and `SqPack.Audit` at
  `pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0`
  (Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`) on a 64–192 core cloud/proof-box
  host ($\ge 200\text{ GiB}$ free SSD, `vm.max_map_count >= 262144`, ~2,000 CPU-hours),
  confirming `#print axioms SqPack.isOptimal_190` reports strictly
  `[propext, Classical.choice, Quot.sound]`.

## Review Compute Cost

- Clean-room Lean static/closure/custody audit (`71,814` files): `86 s` wall (`377 s`
  CPU).
- Clean-room C++17 full cover verification + `K0-6` controls (`47,854,861` boxes):
  `91.82 s` wall (`629.5 s` user CPU, `4.6 s` sys CPU = `0.175` CPU-hours on 8 threads).
- Total measured verification cost (excluding scratch diagnostics): ~`3 min` wall,
  ~`0.28` CPU-hours.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
