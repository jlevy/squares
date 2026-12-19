# Poojan Vachharajani’s $s(k^2 - 7) = k$ for Every $k \ge 22$ and Lean 4 Cells for $k = 19, 20, 21$ (#1331): Stage 4 Mathematical Review

**Date:** 2026-12-19 UTC. **Subject:** issue
[#1331](https://github.com/jlevy/squares/issues/1331) (“`s(k^2-7)=k for all k >= 22, and
s(354)=19, s(393)=20, s(434)=21 (Lean 4): registration request`”, filed
2026-12-19T09:47:11Z by Poojan Vachharajani, `@pj-mathematician`; one comment by
`@Hakkush-07` at 14:00:19Z noting complementary results for $11 \le k \le 14$ in #1333).
Also cross-referenced by `@pj-mathematician` (09:54:47Z) and `@JoostdeWinter`
(09:58:56Z) on issue [#1330](https://github.com/jlevy/squares/issues/1330), which was
filed 48 seconds earlier (09:46:23Z) and independently establishes $s(k^2 - 7) = k$ for
$19 \le k \le 33$.

| Pinned object | Identity |
| --- | --- |
| Repository | [pj-mathematician/square-packing-proofs@e544dcb0c196](https://github.com/pj-mathematician/square-packing-proofs/tree/e544dcb0c1961ddb24a6e4e19b081b34cacaec2d), commit `e544dcb0c1961ddb24a6e4e19b081b34cacaec2d`, root tree `e5dd9173f55cfe84ba1466fd09a01938d83dd4bc`, authored 2026-12-19T09:16:13Z, Apache-2.0 (`LICENSE` SHA-256 `b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1`) |
| Release tag `v1.3.0` | annotated tag `693cb73224f5301ee54f4c76be55e25c4af4de86` → commit `e544dcb0c1961ddb24a6e4e19b081b34cacaec2d` |
| Later `main` commit | `73854e69e6e9d2e7784ed4a92890548ac06ecb8d` (2026-12-19T09:42:42Z, “update zenodo doi”): modifies only root `README.md` (`+1/-1`); neither `k2minus7-family/` nor `k2minus7-cells/` changed |
| Folder `k2minus7-family/` | Git tree `6110cb5cbfe3a4805ba54dfff64609b4de09db5b`, 51 files; `MANIFEST.sha256` 50/50 OK |
| Certificate archive | `k2minus7-family/certificate/FAMILY66P_c22518d8f2f4b052.tar.gz`, 4,870,147 bytes, SHA-256 `c22518d8f2f4b052e729caa9f2618a6e341820dc83304d3319a56f893463de47`, 84 members; `ALL_SOURCES.sha256` 83/83 OK |
| Board table | `k2minus7-family/board/incumbent.board.json`, SHA-256 `923dac7316257cad3248797fb6646a9b252202c57d8a1011e7e0d46c343fc3e8` |
| Folder `k2minus7-cells/` | Git tree `cb5eee5effebb4b8f3863c12a3c907193edc12ef`; 283,807 `.lean` files per `receipts/RELEASE.json` (only the 35 core spec, reduction, audit, tool, and receipt files were checked out via sparse checkout) |
| Toolchain (pinned) | Lean `v4.36.0`, Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` |
| Zenodo DOI | `10.5281/zenodo.25412240` (not fetched during offline review) |

**Reviewed at:** `main` commit `d20bb6ff6ac50465e5254005d04acd56bcd63550`.

**Reviewer:** Gemini / Antigravity, run as blind Stage 4 review Lane G. The issue
discloses AI assistance from Anthropic Claude Fable 5.2 (prover and lead) and OpenAI
GPT-6.2 Astra (independent reviewer and second prover).
This reviewer belongs to a distinct model family from both producers.
No registry or witness file in `squares` was modified; receipts, clean-room checkers,
and custody digests are retained outside Git under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob).
This is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**No mathematical or implementation defect was found in any part audited or replayed
here.** The two components of issue #1331 have different replay coverage on this host
and therefore receive distinct confirmation rungs:

| Component | Claim | Verdict | Basis |
| --- | --- | --- | --- |
| **A. Uniform family (`k2minus7-family/`)** | $s(k^2 - 7) = k$ for every integer $k \ge 22$ | **`V3/C3`** (producer code replayed in full and clean-room budget, board, transfer, and pose verification) | Complete offline local replay of `FAMILY66P` side-23 certificate under UBSan (`807.68 s` wall, `18.78` CPU-min, exit 0, 10/10 output JSON SHA-256 digests identical to published `receipts/replay/results.sha256`); all 4 C++ verifiers audited line by line and compiled with `-Wall -Wextra -fsanitize=undefined -O2` (0 warnings); 3/3 negative mutants rejected; clean-room Python verifier independently re-derived board parity with `R50Board.lean`, all 9 rectangle integrals ($\sigma = 7.033014941\ldots > 7$), the bad-table witness to 38 digits, 600 exact rational poses at side 23, and 180 transfer-invariance poses for $k \in \{22, 23, 24, 30, 50, 100\}$. Lean reduction `Board49.deficit_of_cover` audited line by line with zero escape constructs (`lake` not installed locally, so Lean compilation rests on reading and producer’s fresh-build receipt). |
| **B. Lean 4 cells (`k2minus7-cells/`)** | $s(354) = 19$, $s(393) = 20$, $s(434) = 21$ | **`V0/C1`** (for the Lean 4 artifacts alone; producer build record and core audited, 283,807-file build not replayed) — **mathematically cross-confirmed to `V3/C3` via [#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md)** | Core spec (`Basic.lean`, byte-identical to `s190`), counting step (`MeasureCover.lean`, `LineBoard.lean`), folding (`BoardFold.lean`, `PositiveLimit.lean`), assembly (`Cell19.lean`, `Cell20.lean`, `Cell21.lean`, `K2Minus7Cells.lean`), and receipts audited with zero escape constructs. The 283,807-file / 51.1M `decide +kernel` build exceeds the host toolchain and compute cap and was not replayed; as in [#1306](review-2026-12-16-vachharajani-1306-k2-minus-6-lean.md) (finding F1), the author’s release job joined separately compiled part products rather than running one cold build from source. The three exact values themselves are independently replayed to `V3/C3` in the companion [review of #1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md). |

## Claims by Status

| Claim | Status | Evidence |
| --- | --- | --- |
| Specification `SqPack.IsOptimal n L` matches unrestricted unit-square packing | audited | `Basic.lean` (SHA-256 `57f3d1491db7ec8d483fce0d0ae1d911e6c5de980a2dde15b02dc64d4dac8a0a`), byte-identical between `k2minus7-family/` and `k2minus7-cells/` and identical to audited `s190` |
| Upper bound $s(k^2 - 7) \le k$ for $k \ge 3$ | proved | Trivial $k \times k$ axis-aligned grid with 7 tiles omitted (`packable_grid`) |
| Strict dilation, disjoint closed squares, and measure monotonicity imply $s(n) \ge k$ | audited | `MeasureCover.lean` (`not_packable_of_measure_cover`, `isOptimal_of_measure_cover`), re-derived by hand |
| Transfer: any unit square in $[0, k]^2$ ($k \ge 22$) translates by an integer lattice vector into $[0, 23]^2$ preserving its `signature` and $\mu$-mass | audited and clean-room tested | `R42RepeatCover.lean` (`coordinate_close`), `R42PaintedFamily.lean` (`coordinate_chart`, `one_window`, `region_mass`, `cover_of_reference`); verified on 180 exact rational poses for $k \in \{22, 23, 24, 30, 50, 100\}$ in `cleanroom_1331.py` |
| Board parity: `incumbent.board.json` decodes to the exact same 529 pixel rates and $53{,}130 \times 2$ rail rates as `R50Board.lean`, is nonnegative, $D_4$-symmetric, and period-1 on $[10, 13]$ | verified clean-room | `cleanroom_1331.py` independently decoded both JSON and hex-packed Lean arrays; 100% exact match |
| Exact 9-rectangle mass budget: $\text{outside} = 2{,}384{,}834{,}925{,}294{,}581{,}678{,}736 < 477 V$, $\text{walls} = 44 V$, $\text{core} = V$ ($V = 5 \cdot 10^{18}$), giving $\sigma = 2197817169088645079 / 312500000000000000 = 7.033014941084\ldots > 7$ | verified clean-room and replayed | `cleanroom_1331.py` and `seed_prices.py` (`SEED_PRICES.json` SHA-256 `b37e4d478391ff14d541af61e7b5c3dd676e26b5d420131a6ca77a0d2e5ddcb6`); gives $\mu_k([0, k]^2) \le k^2 - \sigma < k^2 - 7$ for every $k = 22 + e$ ($e \ge 0$) |
| Reference cover on $[0, 23]^2$ for small turns $0 \le t \le 1/32$ (moving triangulation, 1,152 event signs, 5,649 controls, 67,540,255 fitted pairs, 1,688,506,375 Bernstein ranks, 48,400 upright one-sided limits) | replayed locally and audited | `replay.sh` passed; `NEAR_EXTERNAL.json` SHA-256 `0129c26f5e2b59ccdbf811d4c1d67a298122844e768e52525feed9eed3964f67` and all 7 shard JSONs match `receipts/replay/results.sha256` byte-for-byte |
| Reference cover on $[0, 23]^2$ for larger turns $1/32 \le t \le \sqrt{2} - 1$ (`wide_low`, `direct_sharp`, `wide_high`, and 3 collar meshes `cap_verify`) | replayed locally under UBSan and audited | 61,866,659 boxes across 2,186 angular charts and 21,099,530 exact arrangement vertices in `cap_verify`; zero UBSan traps, zero open leaves remaining, byte-for-byte transcript match |
| Built-in bad-table witness (`wall.json`, vertex 109, $(45, 65)$, $t = 1/1024$) | verified clean-room and replayed | Exact mass $81985274740414119235595654744037108271 / 81985294654230000000000000000000000000 < 1$ reproduced independently by Sutherland–Hodgman rational clipping |
| Lean 4 reduction `Board49.deficit_of_cover` trust base | audited (not locally built) | Zero occurrences of `sorry`, `axiom`, `native_decide`, `unsafe`, `extern`, `implemented_by`, `#eval`, `macro`, `elab`, `syntax` across all `k2minus7-family/lean/` files; producer receipt `receipts/kernel/axioms.txt` records 49/49 axiom lines strictly within `[propext, Classical.choice, Quot.sound]` |
| Lean 4 cells `isOptimal_354`, `isOptimal_393`, `isOptimal_434` (`k2minus7-cells/`) | core audited, not locally built | Core spec, folding (`BoardFold.lean`, `PositiveLimit.lean`), and assembly (`Cell19/20/21.lean`, `K2Minus7Cells.lean`) clean; 283,807-file build not replayed here |

## Mathematical Audit of the Reduction and Reference Certificate

### 1. The Uniform Family Transfer (`k2minus7-family/lean/`)

The reduction rests on two geometric facts proved in `R42RepeatCover.lean`,
`R42PaintedFamily.lean`, and `R42PaintedBudget.lean` for arbitrary depth $d > 0$ (here
$d = 10$, base side $2d + 2 = 22$, reference side $2d + 3 = 23$):

1. **Diameter and chart invariance.** For any point $p$ of a closed unit square $Q$ with
   centre $c$, $\lvert p_i - c_i \rvert \le \sqrt{1/2} < 1$, so the axis projection of
   $Q$ has length strictly less than $2$. On $[0, k]^2$ ($k \ge 22$), define the band
   marker `marker 10 k z` to record $z$ when $z \le 10$, $k - z$ when $z \ge k - 10$,
   and $\{z\}$ otherwise.
   Because the projection has length $< 2$, $Q$ cannot meet both $[0, 10]$ and
   $[k - 10, k]$ on an axis (their separation is $k - 20 \ge 2$). Shifting by $0$ (if
   $Q$ meets $[0, 10]$), by $k - 23$ (if $Q$ meets $[k - 10, k]$), or by
   $\lfloor c_i - 11 \rfloor$ (otherwise, placing the shifted projection inside
   $(10, 13)$) maps $Q$ by an integer translation into $[0, 23]^2$ while preserving
   `signature 10` at every point.
   Note that for $k = 22$ the middle shift is $k - 23 = -1$, so the right boundary strip
   $[12, 22]$ maps onto $[13, 23]$ cleanly; our clean-room transfer check confirmed
   exact $\mu_{22}(Q) = \mu_{23}(Q - s)$ on 30 random valid poses at $k = 22$ as well as
   $k \in \{23, 24, 30, 50, 100\}$.

2. **Partitioned nine-rectangle budget.** Decomposing $[0, 22 + e]$ into $[0, 11]$, $e$
   half-open unit intervals $(11 + j, 12 + j]$, and $(12 + e, 22 + e]$ assigns every
   grid line on an interior cut to the lower interval (`Icc` vs `Ioc`), preventing
   double counting. `R50Wall.lean` (`board_literal`) proves that on measurable subsets of
   $[0, 23]^2$ the infinite lattice sum `Painted42.board` equals the finite sum over the
   $23 \times 23$ interior unit cells plus the phase-0 top and right boundary rails at
   tick $230$ (the corner panel $(23, 23)$ contributes zero measure).
   `R50Price.lean` evaluates all nine rectangle numerators by `decide +kernel`, giving:
   - $\text{outside} = 2{,}384{,}834{,}925{,}294{,}581{,}678{,}736 = (484 - \sigma)\,V < 477 V$,
     where
     $\sigma = 2197817169088645079 / 312500000000000000 \approx 7.033014941084 > 7$;
   - $\text{walls} = 220{,}000{,}000{,}000{,}000{,}000{,}000 = 44 V$;
   - $\text{core} = 5{,}000{,}000{,}000{,}000{,}000{,}000 = 1 \cdot V$.

   Hence for every $k = 22 + e$ ($e \ge 0$),

   $$\mu_k([0, k]^2) \le (484 - \sigma) + 44e + e^2 = k^2 - \sigma < k^2 - 7.$$

3. **Minor hygiene observation (F1, non-blocking).** `R50Board.lean` line 1 has an
   unused `import Lean`. No Lean metaprogramming, macros, tactics, or `unsafe`/`extern`
   constructs appear anywhere in the file, and `receipts/kernel/axioms.txt` reports
   strictly `[propext]` for `outside_lt`, `walls_exact`, and `core_exact`.

### 2. The Side-23 Reference Certificate (`FAMILY66P`)

All 16 source files (1,363 total lines across Python, C++, and Bash) were read in full:

- **Small turns $0 \le t \le 1/32$ (`geometry.py`, `price.py`, `lower.cpp`, `sweep.py`,
  `finish.py`).** Using $t = \tan(\theta/2)$, `geometry.py` checks exact polynomial
  edge-cancellation of 2,746 strictly CCW moving triangles and 152 degenerate boundary
  fillers against the unit phase square frame, and certifies constant strict signs for
  all 1,152 affine grid/tile incidence predicates across the entire interval $(0, 1/32]$
  via backward Horner bounds and exact Bernstein positivity (zero point-sampling sign
  tests). On each triangle, the pixel-area and rail-length mass is quadratic in the
  centre, bounded below by its 3 vertex values and 3 polarized edge brackets
  $4q((v_i + v_j)/2) - q(v_i) - q(v_j)$ (each verified in all 25 degree-24 Bernstein
  ranks after factoring out $t^6$). `lower.cpp` acts only as a sound directed-rounding
  filter (`offset += min(factor, 0)` with range check `< 2^62` in `sweep.py:62`); every
  uncertain rank (2,152,642 ranks) is recomputed in Python arbitrary-precision integers
  (`dtype=object`). Upright squares ($t = 0$) are checked separately via exact bilinear
  corner limits across all 12,100 phase rectangles (48,400 exact evaluations, minimum
  $= V$, 820 ties).
- **Larger turns $1/32 \le t \le \sqrt{2} - 1$ (`chords.cpp`, `outer_chords.cpp`,
  `cap_verify.cpp`, `cap_verify.py`, `direct_verify.py`, `positive.py`).** Covers
  $[1/32, 1/8]$, $[1/8, 167/512]$, and $[167/512, 207106781187/500000000000]$ (noting
  $(1 + 207106781187/500000000000)^2 > 2$). `direct_verify.py` verifies every board
  entry is rounded downward to $2^{-24}$, checks that `outer_chords.cpp` differs from
  `chords.cpp` solely in the cotangent input guard (`17*slopes` vs `8*slopes`),
  validates every chart header’s exact curvature bounds (`bend`, `bend2`, `area_bend`,
  `angle_error`, `fit`, `outer`, `core`, `cap`), and reconstructs each refinement stage
  solely from the previous stage’s `OPEN` origin cells until 0 remain.
  Floating point in `chords.cpp:140–143` is purely a proposal heuristic for segment
  multipliers $\alpha \in [0, 1]$; acceptance uses exact 128-bit integer arithmetic at
  all 8 box-angle vertices (`chords.cpp:144`). `cap_verify.cpp` uses exact 256-bit
  unsigned integer arithmetic (`Product`, 4 `uint64_t` limbs with overflow assertions)
  over every arrangement vertex of the piecewise-linear-minus-quadratic collar deficit.

### 3. The Lean 4 Cells (`k2minus7-cells/`)

Sparse checkout audited all 35 core spec, measure, folding, cell-assembly, tool, and
receipt files (`Basic.lean`, `MeasureCover.lean`, `LineBoard.lean`, `BoardFold.lean`,
`PositiveLimit.lean`, `Cell19.lean`, `Cell20.lean`, `Cell21.lean`, `K2Minus7Cells.lean`,
`Audit.lean`, `AUDIT.md`, `RELEASE.json`, `SOURCE_INVENTORY.json`,
`release_review_{1,2}.json`):

- Zero escape tokens in any audited Lean file.
- `PositiveLimit.extend_positive` closes $t = 0$ from $0 < t \le 7/16$ by downward
  continuity of finite measures (`tendsto_measure_biInter_gt`).
- **Open audit note (F2, inherited from #1306 F1).** Per `k2minus7-cells/AUDIT.md` §5
  and `receipts/RELEASE.json`, the 283,807-module release job assembled separately
  verified `.olean` part outputs (pinned in `PARENT_SELECTION.jsonl.gz`) rather than
  running one cold build from source, and this lane did not run Lean locally.
  Standing alone, the Lean formalization of $k = 19, 20, 21$ therefore remains
  un-replayed here (`V0/C1` for the Lean proofs alone), while the three mathematical
  equalities $s(354) = 19$, $s(393) = 20$, and $s(434) = 21$ are independently replayed
  to `V3/C3` in the companion
  [review of #1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md).

## Replay, Clean-Room Checks, and Mutant Controls

All runs were executed offline on an Apple M1 Pro (10-core arm64, 32 GiB RAM, macOS
26.5.2, Apple Clang 21.0.0, Python 3.14.7 / NumPy 2.5.2).

| Check | Command / Scope | Result | Timing |
| --- | --- | --- | ---: |
| Manifest integrity | `shasum -a 256 -c MANIFEST.sha256` (50 files) and `ALL_SOURCES.sha256` (83 archive members) | 100% OK | < 1 s |
| Strict compiler audit | `clang++ -std=c++17 -O2 -Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all` on `lower.cpp`, `cap_verify.cpp`, `chords.cpp`, `outer_chords.cpp` | 0 warnings, 0 errors | 19 s |
| Full `FAMILY66P` replay | Unmodified `bash work/r63_astra/all_replay.sh` (UBSan enabled on all positive-angle and collar verifiers) | Exit 0; exact expected final line; **10/10** generated JSON files match `receipts/replay/results.sha256` SHA-256 byte-for-byte; built-in bad-table refusal passed | 807.68 s wall, 1,127.07 s CPU (18.78 CPU-min) |
| Clean-room verifier (`cleanroom_1331.py`) | Independent board decode, `R50Board.lean` parity, 9-rectangle integrals, bad-table witness, 600 exact rational side-23 poses, and 180 transfer poses ($k \in \{22,23,24,30,50,100\}$) | 100% PASS; min observed side-23 mass $= 1.000000000000$ at $(539/50, 53/5, 0)$; exact bad witness matched all 38 digits | 14 s |
| Mutant 1 (`chords.cpp`) | Zero first 20,000 rail entries in `direct_sharp.board` | Rejected (`11,370` `OPEN` boxes reported) | < 2 s |
| Mutant 2 (`cap_verify.cpp`) | Inflate collar deficit to $2^{24}$ (full density) | Rejected (`SIGABRT`, exit `-6`) | < 1 s |
| Mutant 3 (`outer_chords.cpp`) | Halve all 529 pixel densities in `wide_high.board` | Rejected (`6,879` `OPEN` boxes reported) | < 2 s |

## Cross-Confirmation With Issue #1330

Issues [#1330](review-2026-12-19-de-winter-1330-k2-minus-7-19-to-33.md) (Joost de
Winter, pushed 09:19:45Z, filed 09:46:23Z) and #1331 (Poojan Vachharajani, tagged
`v1.3.0` 09:16:13Z, filed 09:47:11Z) were developed independently by distinct methods
and mutually acknowledge overlap on all 15 exact values $19 \le k \le 33$:

- **$k = 19, 20, 21$ ($n = 354, 393, 434$):** independent per-side line-charge
  certificates in #1330 (replayed locally to `V3/C3`) vs.
  Lean 4 kernel-checked line-board certificates in #1331 `k2minus7-cells/` (core audited
  here, not locally built in Lean).
- **$22 \le k \le 33$ ($n = 477, 522, 569, 618, 669, 722, 777, 834, 893, 954, 1017,
  1082$):** 12 independent per-side line-charge certificates in #1330 vs.
  one periodic measure on side 23 and uniform transfer in #1331 `k2minus7-family/` (both
  replayed locally in full to `V3/C3`), providing complete two-method confirmation
  across the entire overlap, while #1331 extends uniformly to all $k \ge 34$.

Priority and credit ordering between #1330 and #1331 are owner decisions not decided by
this review.

## What Was Not Checked

- Local Lean 4 compilation of `SqPack.Family7.R50Price` (`lake` is not installed on this
  host; author receipt reports ~6 min on Lean 4.36.0).
- Local Lean 4 compilation or blob-level scan of the 283,807 generated cell modules in
  `k2minus7-cells/` (outside the 35 audited core and receipt files).
- The Zenodo archive (`10.5281/zenodo.25412240`) and the author’s second-prover
  independent subdivision code (summarized in `receipts/independent/REPORT.md` and not
  shipped inside `FAMILY66P`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
