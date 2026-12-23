# Blind Stage 4 Review Plan: Issue 1375 (Vachharajani, Lean 4: s(38), s(317), s(477), k^2 - 5 and k^2 - 7 Families)

**Lane:** `lane-r1375` (bead `think-h50i`). **Frozen:** 2026-12-23 UTC, before cloning
`pj-mathematician/square-packing-proofs` at any commit and before opening any file of
it.

## 1. What Was Read Before This Freeze

- Issue 1375's title and body (no comments when read), kept as
  `programs/issue-1375.json` and `programs/issue-1375-comments.json`.
- This repository on `main` at `08087d5372`: `AGENTS.md`, the stage 4 section of
  `packing/campaign/result-import.md`, the review of 19 December 2026 of issue 1331 in
  full, the first 140 lines of the review of 16 December 2026 of issue 1306 with its
  packet's README and the head of its plan (read as the pattern), the head of
  `packing/frontier/n-038.md`, the heads of the entries `T-298`, `T-428` and `T-436` to
  `T-444` of `packing/frontier/results.yaml`, the evidence entry `E-gobel-strip-upper`,
  and the first 60 lines of `r1130_marks.py` in the packet of the review of issue 1130
  (this repository's own clean-room program for the 32-mark cover of `s(27)`).
- The lane brief, which quotes a watch read: the source's README states 12,031 native
  evaluations and about 2,950 core-hours for the proof of `s(38)`.

Not read: any file of the source repository at any pin; the Zenodo record; issue 1363
and J. de Winter's `exclude.cpp`; M. L. Li's repository; the review of issue 1130 beyond
the 60 lines named above.

The reviews of issues 1306 and 1331 are earlier reviews of other results by the same
author in the same framework. They are read as precedent for the statement bridge and
for shape. No earlier review of any claim of issue 1375 exists on `main`.

## 2. Claims Under Review

Model of this repository (`conventions.md`): `n` closed unit squares, each independently
rotated and translated, pairwise disjoint interiors (boundary contact allowed), inside
the closed axis-parallel square `[0, L]^2`; `s(n)` is the least such `L`.

- **Claim 1.** `s(38) = 6 + sqrt(2)/2`. Lean: `SqPack.isOptimal_38 : IsOptimal 38 (6 +
  Real.sqrt 2 / 2)`. On `main` the case `n = 38` is open: verified upper bound `6 +
  sqrt(2)/2` (`E-gobel-strip-upper`), verified lower bound `1316013225591/200000000000
  = 6.580066127955` (`T-441`, issue 1330). The issue names 6.580002039 from issue 1286
  as the best lower bound; that is not the standing value on `main` (to be reported as
  fact).
- **Claim 2.** `s(317) = 18` and `s(477) = 22`. Lean: `SqPack.isOptimal_317`,
  `SqPack.isOptimal_477`.
- **Claim 3.** `s(k^2 - 5) = k` for every integer `k >= 9`. Lean:
  `SqPack.T2.isOptimal_sq_sub_five_from_nine : 9 <= k -> IsOptimal (k^2 - 5) k`.
- **Claim 4.** `s(k^2 - 7) = k` for every integer `k >= 22`, with the side-23 reference
  board proved in Lean. Lean: `SqPack.isOptimal_sq_sub_seven_from_twentytwo : 22 <= k ->
  IsOptimal (k^2 - 7) k`.

Stated trust base, from the issue alone: claim 1 is "`native_decide` grade" with exactly
the three standard axioms and 12,031 listed `native_decide` evaluations (12,007 case
checks, 21 exceptions, 2 angle tables, 1 stock); claims 2, 3 and 4 are Lean kernel only.

Stated route for claim 1, from the issue alone: a board with 45 marks such that every
unit square in a square of side below `6 + sqrt(2)/2` has one near its centre; each
square owns its nearest mark; a case is the set of unowned marks; 45,379,620 sets
(`C(45, 7)`), 11,349,632 orbits under symmetry; each case excluded by a search written
in Lean and proved correct in Lean, floating point choosing what to try and exact
integers and fractions deciding.

## 3. Hypotheses to Decide

Each is reported as verified here (by this lane's program or a Lean check on this
machine), verified by reading, or not checked.

- **H1 (custody).** `v1.4.0` resolves to `aec8b4a3f8841665944851c0e36f079c0c1041b9` and
  `v1.5.0` to `49a0236ef76e743530e7176fc373e141ca311e1f`; the latter contains all four
  folders; tree ids recorded; the licence is Apache-2.0 with the two notices under
  `s38/licenses/`; every manifest the author publishes (`MANIFEST.sha256` or the like)
  is compared with the Git blobs at the pin; the AI-assistance statement of the
  repository is compared with the issue's. Zenodo `10.5281/zenodo.25553525` is tried
  once; a proxy refusal is recorded and not routed around.
- **H2 (statement fidelity).** For each of the four claims, the Lean statement at the
  pin is the one the issue quotes, and `IsOptimal`, `Packable` and every definition
  under them are unchanged from the pins reviewed for issues 1306 (`55900d3b`) and 1331
  (`e544dcb0`). Decided by comparing Git blob ids and SHA-256 of the definition files
  across pins and folders, not by assumption. If a definition file differs, the
  difference is read in full and the 1306 bridge (`isOptimal_iff_refOptimal`) is
  re-proved or reported as not carried over. Looked for by name: `6 + Real.sqrt 2 / 2`
  parses as `6 + (sqrt 2)/2`; `Fin 38`; natural subtraction in `k^2 - 5` and `k^2 - 7`
  true at the stated lower limits of `k` (`81 - 5`, `484 - 7`); hypotheses on `k` only.
- **H3 (overlap with the record).** For every count `n <= 1000` the four claims cover,
  what `main` holds, from whom, under which `T-NNN`. Stated as fact; credit and priority
  are the owner's.
- **H4 (trust base, counted from the source).** For each claim: the number of
  occurrences of `native_decide`, `decide +native`, `Lean.ofReduceBool`,
  `Lean.trustCompiler`, `sorry`, `admit`, `axiom`, `implemented_by`, `extern`,
  `unsafe`, `opaque`, `partial`, `macro`, `elab`, `syntax`, `#eval`, `run_cmd`,
  `set_option` (kernel-affecting), `@[csimp]` and `reduceBool` in the files of its
  closure, comments included, counted by a word search over Git blobs. `@[csimp]`,
  `implemented_by` and `extern` matter in particular for claim 1: under `native_decide`
  they replace the definition that the correctness theorem is about with other compiled
  code. The lakefile, toolchain file, manifest and every script are read before
  anything is run.
- **H5 (architecture of claim 1).** What each of the 12,031 native evaluations decides;
  whether its input is a stored certificate that an independent program can check, or
  the evaluation is itself a search with no stored witness; whether the list of cases
  the evaluations cover is itself proved complete in Lean (kernel or native) or is
  joined outside Lean; whether any step of the proof (generation of the 12,028 files,
  the orbit reduction, the angle tables, the "stock") is outside Lean; whether the
  receipt's 12,034 axiom names can be regenerated from the source.
- **H6 (reduction of claim 1, by hand).** Re-derive at the level of the top-level case
  split: (a) every unit square in the container has a mark "near its centre" in the
  sense the proof uses; (b) two squares with disjoint interiors cannot own the same
  mark; (c) hence 38 squares own 38 distinct marks of 45 and 7 are unowned, giving
  `C(45, 7) = 45,379,620` cases; (d) the symmetry group used and the orbit count
  11,349,632 (Burnside, recomputed); (e) the container side at which the cases are
  excluded and why that implies no packing at any side below `6 + sqrt(2)/2`
  (strictness, closure, limit); (f) how 12,007 + 21 evaluations cover 11,349,632 orbits.
- **H7 (upper side of claim 1).** The Lean packing of 38 squares at side `6 + sqrt(2)/2`
  is Göbel's, compared pose by pose with this repository's construction
  (`cases/gobel_strip/packing.py`, `E-gobel-strip-upper`) up to the box's eight
  symmetries and the strip's translational freedom, and verified exactly over
  `Q(sqrt 2)` by this lane's own checker.
- **H8 (claims 2, 3, 4).** The top theorem's proof chain read from the top down to
  where generated modules begin; for claim 3 the two-line argument (grid with five
  omitted; dropping a square from a packing of `k^2 - 5` at side below `k` gives one of
  `k^2 - 6`, contradicting `s(k^2 - 6) = k` for `k >= 9`) checked against which theorem
  of `v1.1.1` it calls and at which pin; for claim 4 what replaced the exact
  computation outside Lean that `T-443` rests on.
- **H9 (replay).** As much as fits the budget of section 6, in this order: the
  definitions and the upper bounds; the module that states claim 3 against the
  `k2minus6` theorem taken as a hypothesis if its closure cannot be built; the small
  kernel-only reduction modules of claims 2 and 4; a sample of the side-23 band
  modules; a sample of the `s(38)` evaluation files through the author's
  `verify.sh sample` route or directly with `lake build` of the named modules. Every
  replayed theorem's axioms are printed. The cost of a full replay is stated as the
  author gives it.

## 4. Clean-Room Programs (Frozen Before the Source's Programs Are Opened)

After this freeze the source's prose (`README.md`, `PROOF.md`, `AUDIT.md`) and Lean
statements and definitions are read, to learn the marks, the nearness condition, the
symmetry group and the format of a case. The following are then written and frozen
with digests before any search program, generator, script or evaluation file of the
source is opened:

- `r1375_gobel.py`: exact arithmetic in `Q(sqrt 2)`; checks a list of 38 poses (centre
  in `Q(sqrt 2)^2`, direction with `cos` and `sin` in `Q(sqrt 2)`) for containment in
  `[0, 6 + sqrt(2)/2]^2` and pairwise interior-disjointness by exact separating-axis
  signs; compares with `cases/gobel_strip/packing.py`.
- `r1375_marks.py`: exact rational check of the mark-cover statement (a) of H6, by
  branch and bound over centre and angle with rational `tan(theta/2)`, if the statement
  is of the kind the 1130 review checked; otherwise reported as not checked with the
  reason.
- `r1375_orbits.py`: `C(45, 7)` and the orbit count of 7-subsets of the marks under the
  symmetry group the proof uses, by Burnside and, independently, by direct
  canonicalization of all 45,379,620 subsets if that fits 30 CPU-minutes.
- `r1375_sample.py`: **only if the format permits**. If a native evaluation takes a
  stored certificate (a file of numbers that a checker accepts), this program checks a
  declared random sample of them exactly, written from the format's description alone.
  If the evaluations are searches with no stored certificate, the program instead
  re-derives, for the sampled cases, the exact statement each evaluation is meant to
  decide (the case list of the sampled part and its membership in the orbit cover), and
  an independent exclusion of the sampled cases is attempted only if it can be written
  from the prose description within the budget; otherwise it is reported as not
  checked, and the sample is replayed with the source's Lean code only.
- **The sample is declared now.** Seed string
  `lane-r1375|think-h50i|issue-1375|49a0236ef76e743530e7176fc373e141ca311e1f`; its
  SHA-256, read as an integer, seeds Python's `random.Random`; the population is the
  list of native-evaluation names in the author's receipt, sorted bytewise; the sample
  is `random.sample(population, 12)`, taken in that order. The first items of the
  sample are used until the budget is spent, never a chosen subset.

## 5. Controls

Frozen in `programs/controls-plan.json`. Self-controls K0 run before the source is
opened; subject controls K1 to K5 after.

## 6. Budget and Custody

- 2 CPU-hours for the lane, 30 CPU-minutes for one computation, any Lean process
  stopped above 5 GiB; the machine is shared with four lanes. Free disk checked before
  each large step; the lane's tree stays under 4 GB and is deleted at the end.
- The source is cloned with `--no-checkout` (partial clone, blobs on demand) and read as
  Git blobs; files that must exist on disk are checked out into a fresh directory;
  scripts of this lane live elsewhere; Python runs with `-I`; anything of the source
  runs only under `env -i` with `PATH` and `HOME` set and no credentials, after its
  build files are read.
- The Mathlib build kept from the 1306 review is used read-only by copy or symlink if
  the pin's toolchain and Mathlib revision are the same; nothing is built in place.

## 7. Not Decided Here

Evidence class and confirmation rung of any claim; whether unreplayed native
evaluations are acceptable evidence for an exact value; credit and priority against
`T-298`, `T-439`, `T-442`, `T-443` and the reports named in the issue; the closing of
issues 1306 and 1331 that the issue asks for. These are listed as owner questions.
