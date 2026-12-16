# Blind Stage 4 Review Plan: Issue 1293 (Bystrov, Lean 4 Formalization of s(18) = (7 + sqrt 7)/2)

**Lane:** `lane-r1293` (bead `think-hema`). **Frozen:** 2026-12-16 UTC, before cloning
`ViktorBystrov72/math`, before trying the release asset and before opening any file of
either.

## 1. What Was Read Before This Freeze

- Issue 1293's title, body and comment list (zero comments), kept as
  `programs/issue-1293.json` and `programs/issue-1293-comments.json`.
- This repository on `main` at `2c49c014e2`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the review of 15 December 2026 of issue 1261 (a
  Lean submission, for the shape of a Lean audit), the review of 16 December 2026 of
  issue 1287 with its packet's plan, controls plan and README (the same 21-mark method
  family; its frozen hitting checker and orbit counter are reused here), the docstring
  of `packing/devtools/lean_closure.py`, and the bead `think-x05n`.

Disclosed: the review of issue 1287 quotes three things from the review of issue 1050
(Mira Cult's informal proof of the same value, `T-383`): Mira Cult's 21 marks on
`[0, 2000]^2`, that the 1050 review's own checker proved that layout's covering lemma,
and that its clean-room refuter closed none of six sampled cases, so the 428 terminals
rested on one implementation. This lane has seen those three statements and nothing else
of that review.

Not read: any file of `ViktorBystrov72/math`; the paper aiXiv:2612.04117; Mira Cult's
proof text or code; the review of issue 1050 itself; Evan Daniel's Lean check of the
upper bound. The review of issue 1050 is read only after this lane's findings are
frozen, and a comparison section says what it adds.

## 2. Claims Under Review

Model of this repository (`conventions.md`): `n` closed unit squares, each independently
rotated and translated, pairwise disjoint interiors (boundary contact allowed), inside
the closed axis-parallel square `[0, L]^2`; `s(n)` is the least such `L`.

- **Claim U (upper bound).** 18 such squares fit at `L = (7 + sqrt 7)/2`.
- **Claim L (lower bound).** They do not fit at any `L < (7 + sqrt 7)/2`.
- **Claim E (exact value).** For every real `L`: they fit iff `L >= (7 + sqrt 7)/2`.
  E follows from U, L and monotonicity in `L`.
- **Claim F (formal).** `ConjectureLab.Pack18.exact_side` at commit
  `b8287deda6c948f3b35261734ecb865404a672c3` states E, is proved in Lean 4.36.0 with
  Mathlib, and depends only on `propext`, `Classical.choice` and `Quot.sound`.

Stated route, from the issue alone: a 21-point cover (Mira Cult's marks) with a
contraction; 18 squares leave 3 of 21 marks unused, 1,330 triples; reduction to 187
classes; 428 regions; 178 ruled out by shared obstructions; the other 250 by 151 direct
exclusions, 39 chord arguments and 60 face arguments; the upper bound checks 153 pairs
in an exact construction (Hämäläinen, 1980). 276 prepared certificates ship in a release
asset and not in the Git tree; 390 local modules.

## 3. Hypotheses to Decide

- **H1 (custody).** The pinned commit exists and holds the named files; the release
  asset has the stated size and SHA-256; which files the theorem's import closure needs
  are in the commit, and which are only in the asset.
- **H2 (statement fidelity).** The predicate under `exact_side`, unfolded to Mathlib
  primitives, is this repository's packing of 18 squares. Looked for, each by name:
  - a square is the full closed unit square (two-sided inequalities in a rotated frame,
    or an equivalent image of `[-1/2, 1/2]^2`), not a subset or superset of it;
  - the angle ranges over all reals, or over a range with a proof or an evident reason
    that every pose is reached (a unit square has a quarter-turn symmetry, so `[0,
    pi/2)` is complete and `[0, pi/4]` is not);
  - a parametrization by `(cos, sin)` pairs or by slopes that misses the axis-parallel
    pose or the 45-degree pose;
  - the 18 poses are independent (a function from `Fin 18`, not one shared angle);
  - disjointness is of open interiors, so boundary contact is allowed, and containment
    is in the closed `[0, L]^2`; an open/closed slip either way changes neither the
    infimum nor, by compactness, the attained value, but it changes the literal iff at
    `L = (7 + sqrt 7)/2`, so it is checked in both directions;
  - distinct indices only (`i != j`), so the predicate is not trivially false;
  - `L` is a real with no side hypothesis that makes either direction vacuous;
  - the constant is `(7 + Real.sqrt 7)/2`.
- **H3 (trust base).** Every module in the import closure of the theorem, and the
  project's `lakefile`, `lake-manifest.json` and `lean-toolchain`, are scanned for
  `sorry`, `admit`, `axiom`, `native_decide`, `+native`, `Lean.ofReduceBool`,
  `Lean.reduceBool`, `Lean.trustCompiler`, `implemented_by`, `extern`, `unsafe`,
  `partial`, `opaque`, `csimp`, `debug.skipKernelTC`, `run_cmd`, `run_elab`,
  `initialize`, `elab`, `macro`, `syntax`, `declare_syntax_cat`, `open ... in` tricks
  that shadow `Real` or `sqrt`, local notation, and every `set_option`. Custom
  elaborators and macros are read: a tactic cannot make the kernel accept a false
  theorem, but it can add an axiom or skip a check, and the axiom report is the
  author's. The author's `verification.txt` is compared with the scan.
- **H4 (role of the 276 certificates).** Each certificate is either Lean source checked
  by the kernel like any module, data read at elaboration time and checked by
  kernel-verified code, or a trusted result. The third would be a gap. Also: whether the
  kernel proofs are by `decide`, by `Nat`/`Int` reduction (`rfl`), or by
  `norm_num`-style proof terms, since those differ in what is trusted beyond the kernel
  (GMP arithmetic in the kernel for `Nat` literals).
- **H5 (composition).** The top-level theorem is proved from: U; a covering lemma with
  contraction; injectivity of the mark assignment; enumeration of the 1,330 unused
  triples; a symmetry reduction to 187 classes that is proved, not assumed; a partition
  of each class into regions, 428 in all, that is proved exhaustive; and an exclusion of
  every region. Each link is located by declaration name and its statement read. Looked
  for: a hypothesis carried to the top and discharged nowhere; a statement about a
  normalized or discretized configuration with no proved reduction from the general
  one; a symmetry used without proof that it preserves the marks and the predicate; a
  scaling step from the cover's side to sides below the optimum.
- **H6 (upper bound).** The construction in the Lean source is extracted and checked
  with exact arithmetic in `Q(sqrt 7)` by this lane's code: 18 squares, containment in
  `[0, (7 + sqrt 7)/2]^2`, 153 pairs with disjoint interiors. Its identity against the
  packings the record holds at 18 is measured with `devtools.measure_identity`.
- **H7 (clean-room checks).** The frozen `r1287_hitting.py` decides the hitting
  property of the source's 21 points at the source's side and contraction;
  `r1287_orbits.py` counts the classes of unused triples and, if the source lists its
  187 representatives, checks them as a transversal.
- **H8 (replay).** If a Lean toolchain and the Mathlib cache are reachable through the
  session proxy with no workaround and the cost fits, the build and `#print axioms` are
  replayed and reported exactly. If not, that is said and nothing formal is called
  replayed.
- **H9 (against the record).** What `main` holds at 18 (`T-383`, `T-396`, the verified
  upper bound) and how the claim relates. Facts only.

Evidential status is reported per claim as one of: formally proved and replayed here;
formally proved per the author's record and audited by reading; recomputed by this
lane's clean-room code; asserted.

## 4. This Lane's Programs

Frozen before any program or Lean module of the source is opened.

- `r1293_lean_audit.py`: reads Lean modules as Git blobs at the pinned commit (`git
  cat-file`), strips comments and string literals, follows `import` lines from named
  roots through the project's own modules, and reports per module the count of each
  escape token of H3, every `set_option` key, every external import root, and modules
  the closure imports that the commit lacks. A token count is not a parse; every hit is
  then read.
- `r1293_upper.py`: exact arithmetic in `Q(sqrt d)`; reads 18 poses as centre and unit
  direction with coordinates `a + b sqrt d`, checks `cos^2 + sin^2 = 1`, containment in
  the closed box of a given side and, for each of the 153 pairs, a separating axis among
  the eight edge normals with non-strict inequality (contact allowed). Signs in `Q(sqrt
  d)` are decided exactly.
- Reused by digest, unchanged: `r1287_hitting.py`
  (`f668ce4c6231e39aa525c688e4fd9a643c66e4c6ad7f781113f6d51ca3896be3`) and
  `r1287_orbits.py`
  (`e4dcbf2736606b5e64327bcb9b5603434d97662ecb78abc7775808adac26c86f`) of the packet
  `packing/resources/web/gold14526-1287-review-2026-12-16/`.
- `devtools.lean_closure` of this repository as a second reading of the closure.

## 5. Replay of the Author's Programs

`verify.py`, `reject.py` and anything they call are read in full before any run. A run
happens only with a toolchain obtained as H8 allows, under `env -i`, no credentials, and
`unshare -n` once downloads are done. The stated replay cost (13.6 CPU-hours for
`leanchecker` on 390 modules, "many hours" for a first build) is inside the 40 CPU-hour
cap on paper and outside this lane's four-hour wall timebox on four cores unless a
prepared build cache makes it short; a partial replay is reported as partial.

## 6. Controls (`programs/controls-plan.json`)

Frozen here. Synthetic self-tests `K0*` run before the checker freeze; subject controls
`K1`-`K7` after.

## 7. Not Done by Design

- No registry, `result-requests.yaml` or `intake-watch.yaml` is edited; nothing is
  registered. Credit (the formalizer against Mira Cult's informal argument), evidence
  class, what becomes of `T-383` and `T-396`, and licence are owner questions and are
  listed, not decided.
- The paper is read for its statement and its account of the proof, not reviewed as a
  paper.
- Mira Cult's argument is not re-reviewed.

## 8. Budget

Four hours wall. Any single computation stopped at 30 minutes and recorded undecided.
Well under the 40 CPU-hour cap.
