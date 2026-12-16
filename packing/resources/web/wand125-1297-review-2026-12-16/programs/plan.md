# Blind Stage 4 Review Plan: Issue 1297 (wand125, Lean 4 Formalization "P1 Clip r9" at n = 11)

**Lane:** `lane-r1297` (bead `think-ngva`). **Frozen:** 2026-12-16 UTC, before cloning
`wand125/square-packing` and before opening any file of it.

## 1. What Was Read Before This Freeze

- Issue 1297's title, body and comment list (zero comments), kept as
  `programs/issue-1297.json` and `programs/issue-1297-comments.json`.
- This repository on `main` at `fd7daf2538`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the register entries `T-060` and `T-112`, the
  evidence entry `E-n011-lean-formalization-report`, the request records of issues 317
  and 775, the witness `W-known-best-n011`, `packing/cases/trump11/packing.py` and
  `verify_exact.py`, the interfaces of `sqpack.field` and `sqpack.verify`, the
  docstring and token list of `devtools.lean_closure`, the review of 15 December 2026 of
  issue 1261 (for the shape of a Lean audit), and the plan and controls shape of the
  packet of issue 1287.

Not read: any file of `wand125/square-packing`, `Queuingtheorydotcom/11SquaresOptimal`
or `Queuingtheorydotcom/11SquaresFormalized` in this lane; the reviews on `main` of
`T-060` and `T-112` and the statement audit of 6 October 2026. Those reviews are read
only after this lane's findings are frozen, and a comparison section says what they add.

## 2. Claims Under Review

Model of this record: `n` closed unit squares, each independently rotated and
translated, with pairwise disjoint interiors (boundary contact allowed), inside a closed
axis-parallel square of side `L`; `s(n)` is the least such `L`. `T-060` holds
`s(11) = T = (6u+4)/(1+2u-u^2)`, `u` the root in `(9/25, 37/100)` of
`5u^8-10u^7-2u^6+14u^5+12u^4-6u^3+2u^2+2u-1`. `T-112` holds that the packings at side
`T` are exactly the eight images of Trump's packing under the symmetries of the box, as
unlabelled configurations.

- **Claim A (optimality, `S11.Single.completed`).** For every `a > 0` and every real
  `L`, eleven closed squares of side `a`, independently rotated, with disjoint interiors,
  fit in the closed box of side `L` if and only if `L >= a T`.
- **Claim B (classification, `exact_pose`, `describe`, `count_eight`).** In the box of
  side `a T` (the issue says "a fixed box"), there are exactly eight packings as
  unlabelled layouts, and they are the rotations and reflections of Trump's packing.

The issue's other statements (sizes of the two developments, two builds with matching
object hashes, 32 axiom queries returning the three standard axioms, a LeanChecker
replay) are the author's record. They are read and compared with the files, not
re-derived, unless a build runs here (section 6).

## 3. Questions the Reading Must Answer

**Statement fidelity (S).**

- S1. What is a tile: is the orientation an arbitrary real angle or unit vector per
  tile, with no restriction (not a finite set, not a common angle, not a bounded range
  that loses generality)? Is a tile the closed square?
- S2. What is disjointness: disjoint open interiors, with boundary contact allowed? A
  stronger hypothesis on packings (disjoint closed squares, a positive gap) would weaken
  the lower bound; a weaker one would strengthen it and is harmless.
- S3. What is containment: every point of every closed tile in `[0, L]^2` (or an
  equivalent box)? Is the box closed?
- S4. Quantifiers of Claim A: one theorem with `forall a > 0, forall L : Real, ... <->
  a * T <= L`, the tiles indexed by `Fin 11` (or equivalent), no extra hypothesis
  (for instance `L > 0`, `L <= C`, labelled or ordered tiles, tiles in general position).
- S5. How `T` is defined: an explicit algebraic number (root of a stated polynomial in a
  stated interval, or a closed form), a real defined as an infimum (`sInf`) or by
  `Classical.choose` from the packing, or the extent of a stated packing. If `T` is
  defined by the packing problem itself, Claim A is close to a tautology and the content
  moves to whichever lemma ties `T` to the number; that lemma is then found and read.
  Clean-room check R1 decides whether the source's `T` is the record's `T`.
- S6. What `exact_pose`, `describe` and `count_eight` state: over which type the
  classification quantifies (every packing at side `a T` in the sense of S1-S3, or a
  parametrized family, or packings already assumed to carry some structure such as a
  mark assignment); what "unlabelled layout" is (a set or multiset of tiles, a quotient
  of labelled tuples by permutation, a set of points); how quarter-turn
  reparametrizations of one tile are identified; whether "exactly eight" is a
  cardinality (`Set.ncard`, `Fintype.card`, a bijection with `Fin 8`) of the set of all
  optimal layouts, or a count of a list the theorem itself supplies; whether the eight
  are stated to be images of one layout under the box's symmetries, and whether that one
  layout is Trump's (clean-room check R2).
- S7. Scale: is the classification stated for every `a > 0` or only `a = 1`; "fixed box"
  means the box is not moved by the symmetries (layouts related by a symmetry count as
  different).
- S8. Notation and shadowing: local notations, instances, `Real` or order relations
  redefined in the project's namespaces, coercions, `Classical` choices in definitions,
  junk values (division by zero, `Real.sqrt` of negatives, `Fin` wraparound, natural
  subtraction) on which a statement could hold vacuously or mean something else.

**Trust base (B).**

- B1. Escape tokens, counted over every project module of the import closure of the
  named theorems with comments removed (`devtools.lean_closure`, a first-party tool, and
  this lane's scanner R3 for the tokens it lacks): `sorry`, `admit`, `axiom`,
  `native_decide`, `+native`, `ofReduceBool`, `reduceBool`, `trustCompiler`,
  `implemented_by`, `extern`, `unsafe`, `partial`, `opaque`, `sorryAx`,
  `debug.skipKernelTC`, and custom `elab`, `macro`, `syntax`, `run_cmd`, `#eval`,
  `initialize`, `set_option` (census of keys).
- B2. Toolchain and pins: `lean-toolchain`, the Lake manifest's packages and revisions,
  Lake options that weaken checking, whether the lakefile runs scripts or fetches code.
- B3. What `Kit/audit/CheckFinal.lean` checks and prints; what the 32 axiom queries
  cover; whether the audit names the theorems the issue names, with their full types.
- B4. The integer witnesses: are they Lean terms whose consequences the kernel checks
  (by `decide`, `norm_num`, `rfl`, `Nat`/`Int` kernel arithmetic), or are they results
  of an outside program taken on trust? Where does generated Lean enter, and what
  generated it (is the generator in the repository)?
- B5. Size: files and lines of the closure, against the issue's 114 files and 6,819
  lines. What is reused from the earlier project (*Steps*, `n11-optimality-lean`,
  `11SquaresFormalized`) and whether the reused code is inside the 114 modules or an
  external dependency outside the count.

**Architecture (A).**

- A1. Reconstruct the chain from the files: the twelve marks and the priority rule, how
  eleven tiles map to twelve marks, how the cases are enumerated, what the integer
  witnesses certify, what the four cross-sections are, how the lower bound at `L < a T`
  and the equality analysis follow.
- A2. Read the top-level composition theorems line by line for gaps: every case of
  every disjunction discharged; the scaling from `a` to 1; `L < 0` and `L = 0`; the
  upper bound (attainment at `T`, and monotonicity in `L` for the "if" direction).
- A3. Against the registered argument (Ahmed's proof as `T-060` and `T-112` describe
  it: 2,184 patterns, 2,180 exclusions, the `D4` reduction to case 438, the capture
  graph, local isolation, the endpoint embedding): what is shared (statement, marks,
  data, code) and what is independent. This lane reads Ahmed's cited sections only
  after its own reconstruction.

## 4. Clean-Room Checks (This Lane's Own Code)

Frozen before any file of the source is opened. Each takes a small JSON transcription
of what the source states, written after the reading and kept with the receipts; the
transcription is the only place the source's data enters.

- **R1 `r1297_endpoint.py` (the number `T`).** From the record's polynomial for `u`
  and `T = (6u+4)/(1+2u-u^2)` alone, recomputes with SymPy the minimal polynomial of
  `T` by a resultant, checks it against `S_MIN_POLY` of `cases/trump11/packing.py`,
  checks irreducibility and that exactly one root lies in the record's interval, and
  prints `T` to 60 digits. Then decides, for the source's definition of `T`
  transcribed as (a) a polynomial with an isolating interval, (b) a rational function of
  a root of a polynomial with an isolating interval, or (c) an expression in `cos`,
  `sin` of the tilt with the tilt's defining equation, whether it is the same real
  number: exact, by polynomial gcd and Sturm root counts, never by digits alone.
- **R2 `r1297_layouts.py` (the eight layouts).** Builds the project's exact Trump
  packing over `Q(u)` (`cases.trump11.packing.build`), verifies it with
  `sqpack.verify.verify_packing` and `exact_sign`, forms its eight images under the
  symmetries of `[0, T]^2`, verifies each, and decides that the eight are pairwise
  different as unlabelled layouts (a layout is the set of its tiles, a tile the set of
  its four corners, so relabelling and quarter-turn reparametrization are quotiented).
  Then reads the source's layouts, transcribed as tiles over `Q(u)`, verifies each with
  the exact verifier, and decides whether the source's set of layouts equals the set of
  eight images exactly. It also places the registered witness `W-known-best-n011`
  (120-digit decimals) against the eight: which image it is within `10^-30` of.
- **R3 `r1297_lean_scan.py` (tokens the first-party tool lacks).** Reads Lean files from
  a directory of blobs written with `git show`, strips comments and string literals,
  counts the B1 tokens per file, takes a census of `set_option` keys and of command
  keywords, and lists every `import`. Decides nothing about soundness: a count is not a
  parse.
- **R4 `r1297_selftest.py`.** The synthetic controls of `controls-plan.json`, run before
  the source is opened.

Whether the Lean proof is correct is not something these decide. R1 and R2 decide that
the formal statement's constants are the record's; R3 and `devtools.lean_closure`
measure the trust base. The proof itself is audited by reading, and replayed only under
section 6.

## 5. What Is Out of Scope

Credit; whether a second formalization is recorded, and as what; evidence class and
rungs; licence; anything else that is the owner's. They are listed, not decided. No
registry, `result-requests.yaml` or `intake-watch.yaml` edit. No comment on the issue.

## 6. Build

No Lean toolchain is on this host's `PATH`. A build runs only if elan, the pinned Lean
release and the Mathlib cache are reachable through the session proxy with no
workaround, the files the build executes (lakefile, manifest, any script) have been
read, and it fits the lane's four-hour wall timebox on four cores. The issue prices one
full build at about 3 h 20 min of recorded time, so a full replay is not expected to
fit; the fallback, in order: the import closure of the statements (definitions and the
types of the named theorems, elaborated and printed), then nothing. Any build runs
under `env -i` with no credentials, in a directory of its own, and the review says
exactly what ran. If the proxy refuses a host, the route stops there and is reported.

## 7. Evidential Status Used in the Verdict

Per claim, one of: formally proved and replayed here; formally proved per the author's
record and audited by reading; asserted. Clean-room agreement of constants (R1, R2) is
reported beside it and is not a proof of either claim.

## 8. Findings

Frozen with digests under `frozen/` before the review document is written; a finding
added later is marked as added after the freeze.
