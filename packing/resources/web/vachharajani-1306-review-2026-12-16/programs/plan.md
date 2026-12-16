# Blind Stage 4 Review Plan: Issue 1306 (Vachharajani, Lean 4 Proof of s(k^2 - 6) = k for Every k >= 11)

**Lane:** `lane-r1306` (bead `think-tivd`). **Frozen:** 2026-12-16 UTC, before cloning
`pj-mathematician/square-packing-proofs`, before trying the Zenodo record and before
opening any file of either.

## 1. What Was Read Before This Freeze

- Issue 1306's title, body and its one comment (by `JoostdeWinter`), kept as
  `programs/issue-1306.json` and `programs/issue-1306-comments.json`.
- This repository on `main` at `742df2e235`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the review of 16 December 2026 of issue 1293 (a
  Lean submission, read in full as the pattern) with its packet's plan, controls plan
  and README, the file list of the packet of the review of issue 1297, the docstring of
  `packing/devtools/lean_closure.py`, the head of `packing/frontier/n-115.md`, and the
  bead `think-tivd`.

Disclosed: looking for the register's layout, this lane printed the first forty lines
of the `T-421` entry of `packing/frontier/results.yaml`, the same author's `s(190) = 14`.
It has therefore seen that entry's `claim` paragraph: a `D_4`-symmetric weighted-area
measure on `[0, 14]^2` built from integer seed codes, a centre dilation, a clean-room
recheck of the cover in C++, a static audit of about 71,500 generated Lean modules, and
that no Lean build was replayed. It has seen nothing else of `T-421`, and nothing of its
review.

Not read: any file of `pj-mathematician/square-packing-proofs` at any commit; the Zenodo
records; the review of 15 December 2026 of issue 1261 and its packet; the review of 16
December 2026 of issue 1290 and its packet; issue 1290 itself; the two vendored Lean
libraries the issue names. The two reviews are read only after this lane's own reading
of the statement is written down (findings section S of the frozen findings), and a
section of the review says what overlaps.

## 2. Claims Under Review

Model of this repository (`conventions.md`): `n` closed unit squares, each independently
rotated and translated, pairwise disjoint interiors (boundary contact allowed), inside
the closed axis-parallel square `[0, L]^2`; `s(n)` is the least such `L`.

- **Claim U (upper bound).** For every integer `k >= 11`, `k^2 - 6` such squares fit at
  `L = k`.
- **Claim L (lower bound).** For every integer `k >= 11`, they do not fit at any `L < k`.
- **Claim E (exact value).** `s(k^2 - 6) = k` for every integer `k >= 11`.
- **Claim F (formal).** `SqPack.isOptimal_sq_sub_six_from_eleven : 11 <= k -> IsOptimal
  (k^2 - 6) k` at commit `55900d3b29caf27c2defa5cdec1f3649547b29ac` states E, is proved
  in Lean 4 with Mathlib, and depends only on `propext`, `Classical.choice` and
  `Quot.sound`.
- **Claim R (against the record).** Within `n <= 324` the theorem gives exact values at
  `n = 115, 138, 163, 190, 219, 250, 283, 318`, of which 190 is held (`T-421`) and seven
  are open.

Stated route, from the issue alone: the upper bound is the axis-parallel `k` by `k` grid
with six squares left out; the lower bound is a "`D_4`-symmetric weighted-area /
grid-induction framework"; the project vendors two Lean square-packing libraries
(Karakuş, `chelokot`); a full build costs about 11 CPU-hours; receipts hold the axiom
output, per-module exit codes and SHA-256 source manifests.

## 3. Hypotheses to Decide

- **H1 (custody).** The pinned commit exists; the tag `v1.1.0` resolves to it; the tree
  digest is recorded; the Zenodo record `10.5281/zenodo.25303260` resolves and names the
  same release, or was not reachable through the session proxy (no workaround is tried).
  The author's SHA-256 source manifest in `k2minus6/receipts/` is compared with the Git
  blobs at the pin.
- **H2 (statement fidelity).** `IsOptimal` and every definition under it, unfolded to
  Mathlib, say that `k^2 - 6` unit squares fit in a square of side `k` and in no smaller
  one, in this repository's model. Looked for, each by name:
  - the tile is the full closed unit square, an isometric image of `[-1/2, 1/2]^2` or
    `[0, 1]^2`, not a subset or a superset and not an axis-parallel square only;
  - the rotation ranges over every angle, or over a set with a proof that every pose is
    reached; a parametrization by slope or by a `(cos, sin)` pair that misses a pose;
  - the poses are independent, a function of the index, not one shared rotation;
  - containment is in the closed square and disjointness is of open interiors, so that
    boundary contact is allowed; a slip either way is checked for whether it changes
    the truth of `IsOptimal n L` (requiring disjoint closed tiles would make the upper
    bound's grid inadmissible and move the infimum from attained to unattained);
  - only distinct indices are compared (`i != j`), and the index type has exactly
    `k^2 - 6` elements: `Fin (k^2 - 6)`, with no off-by-one such as `Fin (k^2 - 5)` or a
    `Finset.range` bound;
  - `k^2 - 6` is subtraction in the naturals: for `k >= 11` it is true subtraction,
    since `k^2 >= 121`; whether any intermediate lemma is stated for a `k` where it
    truncates (`k <= 2`) and used there;
  - `IsOptimal n L` says both that a packing exists at `L` and that none exists below
    `L` (or that every packing has side at least `L`); whether "below" is over real
    sides, and whether a side hypothesis such as `0 < L` or a cast of `k` to the reals
    makes either half vacuous;
  - the container is `[0, L]^2` or an isometric copy of it, not a rectangle with only
    one side constrained;
  - no declaration of the closure shadows `Real`, `Set`, `Fin`, `Nat.sub`, or a
    notation the statement uses.
- **H3 (trust base).** Every module in the import closure of the theorem, and the
  project's `lakefile`, `lake-manifest.json` and `lean-toolchain`, are scanned for
  `sorry`, `admit`, `axiom`, `native_decide`, `+native`, `Lean.ofReduceBool`,
  `Lean.reduceBool`, `Lean.trustCompiler`, `implemented_by`, `extern`, `unsafe`,
  `partial`, `opaque`, `csimp`, `debug.skipKernelTC`, `run_cmd`, `run_elab`,
  `initialize`, `elab`, `macro`, `syntax`, `declare_syntax_cat`, local notation, and
  every `set_option`. Every nonzero count is read. The vendored libraries are in scope:
  they are part of the closure. The author's axiom receipt is compared with the scan and,
  where a build is reached, with this lane's own `#print axioms`.
- **H4 (the build is plain).** `lakefile`, `lake-manifest.json`, `lean-toolchain` and
  everything under `k2minus6/tools/` are read before anything is built. A plain
  Mathlib-dependent library with vendored sources is built. A lakefile with a script, an
  `extern_lib`, FFI, a custom target, a facet, a post-update hook or a dependency other
  than Mathlib and its own transitive pins is not built: the lane stops and reports.
- **H5 (architecture).** How one theorem covers infinitely many `k`: an induction on
  `k`, a uniform weight construction with `k` as a parameter, or finitely many base
  cases plus a step. Each link is located by declaration name and its statement read.
  Looked for: a hypothesis carried to the top and discharged nowhere; a finite range of
  `k` proved by computation and a general `k` claimed from it without a proved step; a
  step lemma whose hypotheses fail at the first `k` it is applied to; a symmetry used
  without proof; a dilation or scaling step from side `k` to sides below `k` that
  assumes what it proves; where the bound 11 enters and what fails at `k = 10`. The
  source of the mathematics is recorded as the source states it.
- **H6 (cost and generated code).** Whether the modules are written or generated, how
  many there are, which carry the weight, and whether a generator is part of the trust
  base (it is not, if every generated module is kernel-checked).
- **H7 (replay).** If the toolchain and the Mathlib cache are reachable through the
  session proxy with no workaround, the build is replayed as far as the limits of
  section 5 allow, and reported module by module. Nothing formal is called replayed
  that did not type-check here.
- **H8 (against the record).** What `main` holds at each `n = k^2 - 6 <= 324` and at
  the counts between it and `k^2`; which exact values the theorem would add, directly
  and by monotonicity; what `T-421` already holds. Facts only.

Evidential status is reported per claim as one of: formally proved and replayed here;
replayed in part; formally proved per the author's record and audited by reading;
recomputed by this lane's own code; asserted by the author.

## 4. This Lane's Programs

Frozen before any program or Lean module of the source is opened.

- `R1306Reference.lean`: this lane's own Lean statement of the claim over Mathlib alone,
  written from `conventions.md` and the issue text. It defines the closed tile and its
  open interior as images of `|u| <= 1/2, |v| <= 1/2` and of the strict inequalities
  under a rotation by a real angle and a translation, `Fits n L`, and `RefOptimal n L`
  as "fits at `L`, and every side that fits is at least `L`". After the source is read,
  the lane tries to prove in Lean, against the source's definitions module only,
  `(forall k, 11 <= k -> SqPack.IsOptimal (k^2 - 6) k) -> forall k, 11 <= k ->
  R1306.RefOptimal (k^2 - 6) k`. If that type-checks, statement fidelity is decided by
  the kernel against a statement written blind, not by this lane's reading. If it does
  not fit the timebox, that is said and H2 rests on reading.
- `r1306_register.py`: reads the case files `packing/frontier/n-NNN.md` of this
  repository and, for `k = 11 .. 18` and every `n` from `k^2 - 6` to `k^2`, prints the
  status and the verified and reported bounds. It refuses if any of those counts holds
  an upper bound below `k`, which would contradict the theorem by monotonicity.
- Reused by digest, unchanged: `r1293_lean_audit.py`
  (`f06fd6b878c79de8529f250eeb47ada2d606d8a54a3d6bfbf240635b54bf80d1`) of the packet
  `packing/resources/web/bystrov-1293-review-2026-12-16/`, with that packet's self-tests
  K0a to K0c, rerun here.
- `devtools.lean_closure` of this repository as a second reading of the closure.

Written after reading, and said to be so: a comparison of the author's SHA-256 manifest
with the Git blobs (the manifest's format is not known yet), any Lean file that states
controls K2 to K5 against the source's names, and the build driver.

## 5. Replay of the Author's Build

`lakefile`, `lake-manifest.json`, `lean-toolchain` and `k2minus6/tools/` are read in
full first (H4). No script of the source is run. A build happens only in a fresh
directory, under `env -i` with `HOME` set to a scratch home, `PATH`, and the proxy and
CA variables only while the Mathlib cache is fetched; no token is in that environment.
The Lean toolchain of an earlier lane is reused if the pinned version matches.

Hard limits: at most two build jobs, one heavy module at a time, memory watched and the
heavy route stopped before the machine is short (an earlier Lean build in this container
was killed near 10 GiB). Three hours of wall for the whole replay. The stated cost, 11
CPU-hours, is inside the 40 CPU-hour cap and outside this timebox on a shared four-core
machine, so a partial replay is the expected outcome and is reported as partial, with
the modules that compiled and those that did not.

Order: the definitions and the statement first; then the upper bound; then the general
argument for all `k` with whatever it takes as hypotheses; then base cases or heavy
modules, lightest first.

## 6. Controls (`programs/controls-plan.json`)

Frozen here.

## 7. Not Done by Design

- No registry, witness, `result-requests.yaml` or `intake-watch.yaml` is edited; nothing
  is registered. Credit and priority against issue 1290, evidence class, what becomes of
  `T-421`, and licence are owner questions and are listed, not decided.
- The vendored libraries are audited as part of the closure and are not reviewed as
  works of their own.
- The author's generators and build scripts are read where the proof's custody depends
  on them and are not run.
- The case `k = 10` (`n = 94`), which the issue says is not formalized, is not reviewed.

## 8. Budget and Disclosure

Three hours of wall for the replay; any single computation outside the Lean build
stopped at 30 minutes and recorded undecided. Well under the 40 CPU-hour cap.

The issue says the Lean development was written with Anthropic Claude Fable 5.2 as
prover and lead and OpenAI GPT-6.2 Astra as reviewer and second prover. This reviewer is
Claude. Reviewer and lead producer are therefore of the same system family, and the
review says so wherever it reports agreement.
