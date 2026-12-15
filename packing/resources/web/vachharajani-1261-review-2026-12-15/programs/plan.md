# Blind Verification Plan: Issue #1261 (Poojan Vachharajani, `s(190) = 14` in Lean 4.36.0)

**Frozen:** 2026-12-15 UTC, before cloning or inspecting any file of
`pj-mathematician/square-packing-proofs`, Zenodo record `10.5281/zenodo.25241145`,
or any linked Lean module, receipt, or script.

## 1. Sources Read Before This Freeze

- GitHub issue `jlevy/squares#1261` body and owner comment (`programs/issue-1261.json`).
- Repository conventions and case state: `packing/campaign/result-import.md` (Stage 4),
  `packing/frontier/n-190.md`, `epistemics.md`, `packing/devtools/lean_closure.py`, and
  reference review packet `packing/resources/web/evand-1245-review-2026-12-14/`
  (`docs/project/reviews/review-2026-12-14-evand-1245-above-integer-lean.md`).

No file of `pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0`
or Zenodo `10.5281/zenodo.25241145` has been fetched or inspected.

## 2. Claim Under Review

From `pj-mathematician/square-packing-proofs@3a9d064145b0b6581220d46845547bed0fd43ee0`
(`s190/`):

- **Exact optimality:** $s(190) = 14$ (`kind: optimality`), formalized as
  `SqPack.isOptimal_190 : SqPack.IsOptimal 190 14` in
  `s190/lean/SqPack/SqPack/Draft/R20OneTree.lean`.
- **Upper bound half ($s(190) \le 14$):** Trivial $14 \times 14$ grid packing with 6
  squares omitted (already verified in this repository as `E-basic-grid-upper`).
- **Lower bound half ($s(190) \ge 14$):** Weighted-area measure-cover exclusion theorem
  (`SqPack/MeasureCover.lean`) using a fixed nonnegative weight function on $[0, 14]^2$
  with total mass $M = 189{,}851{,}368{,}724$ and guaranteed minimum covered mass
  $T = 999{,}219{,}331$ per closed unit square, giving
  $$190 \times 999{,}219{,}331 - 189{,}851{,}368{,}724 = 304{,}166 > 0,$$
  checked via three finite families of exact natural-number checks (`16,900` large-angle
  roots, `3,825 + 112` small-angle line cells, `252` mixed small-angle cells) across
  `71,813` Lean modules.

## 3. Compute Policy Boundary

Per project compute policy, this review lane will **not** replay the reported 192-core /
`10.7` wall-hour (~2,054 CPU-hour) Lean 4.36.0 `lake build` locally (`elan`/`lake` are
also absent on this host). What IS decided locally vs what Lean kernel replay remains
unrun will be tracked separately and explicitly.

## 4. Verification Procedure

1. **Custody, Zenodo DOI, licence, and attribution:**
   - Shallow-clone `pj-mathematician/square-packing-proofs` at exact commit
     `3a9d064145b0b6581220d46845547bed0fd43ee0` into external scratch space
     `/Volumes/spud-ext3/tmp/review-1261/`. Record disk size and file counts.
   - Verify Apache-2.0 licence, Zenodo DOI `10.5281/zenodo.25241145` metadata/custody,
     vendored attributions (`H. Karakuş`, `chelokot`), and AI disclosure (Anthropic Claude
     Fable 5.2 + OpenAI GPT-6.2 Astra; distinct from Gemini reviewer).
   - Record SHA-256 digests of all core handwritten modules, manifests, and receipts without
     copying any third-party source or Lean module into Git.
2. **Full Lean 4.36.0 Proof, Escape-Token, and Import-Closure Audit:**
   - Run our clean-room Lean static escape-token scanner (committed in Commit 2) across
     ALL `.lean` files in `s190/` (handwritten, generated `Draft/`, and vendored Karakuş
     and `chelokot` libraries). Cross-check with `devtools.lean_closure` on
     `SqPack.Draft.R20OneTree` (and `SqPack.Audit` if distinct).
   - Report exact file/line counts and verify zero `sorry`, `admit`, `axiom`,
     `native_decide`, `+native`, `native := true`, `reduceBool`/`reduceNat`,
     `ofReduceBool`/`ofReduceNat`, `trustCompiler`, `implemented_by`, `extern`, `unsafe`,
     `partial`, `opaque`, `meta`, `sorryAx`, and inspect any `set_option` directives.
   - Audit `SqPack/Basic.lean`, `SqPack/MeasureCover.lean`, `SqPack/Draft/R20OneTree.lean`,
     `SqPack/Audit.lean`, `AUDIT.md`, `VENDORED.md`, and `s190/receipts/`
     (`print_axioms.txt`, `one_tree.txt`, `CALLS.tsv`, SHA-256 manifests) line-by-line.
   - Check every definition and reduction boundary for subtle mismatches:
     * Does `SqPack.IsOptimal 190 14` match standard unrestricted unit-square packing
       ($n = 190$ unit squares with independent rotations, disjoint interiors, contained
       in $[0, L]^2$)?
     * How does the measure-cover exclusion avoid contradicting the valid $14 \times 14$
       grid packing in $[0, 14]^2$? (Specifically, check the rescaling/strict-containment
       from $L < 14$ interior-disjoint squares to pairwise-disjoint closed unit squares in
       $[0, 14]^2$, and whether the measure uses singular/discrete/1D/step support or
       open-vs-closed distinction without any boundary gap.)
     * Check rotation-symmetry reduction (e.g. $\theta \in [0, \pi/4]$ or $[0, \pi/2]$),
       container reflections, boundary contact, real-to-rational/natural-number rounding
       bounds, and completeness of the partition of poses into the three finite cell
       families (`16,900` large-angle roots, `3,825 + 112` small-angle lines, `252` mixed
       small-angle cells).
3. **Independent Clean-Room Geometric / Finite-Certificate Decision (C++17 `__int128`):**
   - Extract the exact mathematical weight function $\mu$ on $[0, 14]^2$ and the exact
     finite cell partition / coverage equations from the mathematical specification in
     `MeasureCover.lean` and the handwritten reduction modules.
   - Decide whether 100% of the weighted-area cover on $[0, 14]^2$ (every pose $(x, y,
     \theta)$ of a closed unit square in $[0, 14]^2$ covers mass $\ge T = 999{,}219{,}331$,
     and total mass of $\mu$ on $[0, 14]^2$ equals $M = 189{,}851{,}368{,}724$) can be
     independently decided in our clean-room exact integer / `__int128` C++17 verifier
     within seconds to a few minutes of local CPU.
   - Run mandatory consistency and negative controls (`K0-6`):
     * Explicit valid $14 \times 14$ grid packing of 190 unit squares in $[0, 14]^2$:
       verify exact total mass captured on open grid squares $\le M$ and minimum open
       grid-square mass $< T$ (proving the measure does not contradict $s(190) \le 14$).
     * Negative controls: (a) raise threshold $T$ or perturb a weight so a pose drops
       below $T$ -> MUST REFUSE with concrete counterexample pose; (b) enlarge container
       side past $14$ (e.g. $14 + \delta$) -> MUST REFUSE with concrete counterexample pose.

## 5. Decision Criteria

- **Mathematical soundness:** Zero blocking gaps in definitions, measure-cover reduction,
  symmetry reductions, real-to-exact-integer bounds, or cell partition completeness, and
  zero kernel escapes across the entire import closure.
- **Independent geometric decision vs unrun Lean replay:**
  - If our clean-room exact C++17 verifier independently decides 100% of the finite
    weighted-area cover (with all negative controls refused) AND the line-by-line
    mathematical and Lean audit finds zero soundness or definition gaps:
    report BOTH (1) complete independent clean-room C++17 geometric proof decision
    supporting `V3/C3` (*independently re-implemented*) for the mathematical theorem
    $s(190) = 14$, and (2) unrun 192-core Lean 4.36.0 kernel replay tracked as an explicit
    follow-up validation bead (and evaluate whether producer receipts in `s190/receipts/`
    satisfy `epistemics.md` source-build admission for the formalization component).
  - If the finite certificate cannot be completely decided clean-room within our local
    compute budget, state that honestly and recommend `V3/C1` (if producer receipts meet
    source-build admission) or `V0/C1` under `epistemics.md`.
  - If any blocking mathematical or definition defect is found, mark `defect-open` /
    `refuted` and hold/reject registration of the lower bound.
- **Significance:** If sound and closing the previously open case $n = 190$ ($s(190) = 14$,
  improving verified lower bound from $13.962837446$ to exact $14$), evaluate at `S5` per
  `epistemics.md`.
