# Plan of the Stage 4 Review of Issue 1357, Frozen Before the Source Was Cloned

**Lane:** `lane-r1357`, bead `think-9s5t`, 23 December 2026 UTC. **Subject:** issue 1357
of `jlevy/squares` by `FFMeat`, as stored beside this file (`issue-1357.json`, no
comments when read).
**Claim:** $s(28) = (7 + 6t - t^2)/(1 + 2t - t^2)$ with $t$ the root in $(0.27, 0.28)$
of $t^6 + 8t^5 - 13t^4 - 4t^3 + 3t^2 - 4t + 1$, for arbitrary rotations and translations
of closed unit squares; uniqueness of the minimizer up to board symmetry and relabeling;
a stability bound through side 5.82445. The record’s verified bounds at 28 are
$5.74678933893 < s(28) \le 5.82444461667406$, so the claim closes an open case and is
read as an extraordinary one.

## What Was Read Before This Plan

- The issue text and nothing it links to.
- This repository’s case record `packing/frontier/n-028.md`, the standing witness
  `packing/witnesses/known-best/n-028.yaml`, and the `claim` fields of register entries
  T-192, T-423, T-440, T-446, T-447 and T-448.
- The first sixty lines of `r1260_local_verify.py` in the packet of the review of issue
  1260, which show that the same sextic and the closed form
  $2(t^4 + 3t^3 - 4t^2 - t + 3)/(1 - t^2)^2$ were used there for Ellsworth’s packing.
- The review of issue 1306 and its packet, as the pattern for a large Lean proof.
- Not read: the reviews of issues 1260 and 1314, issue 780, and any file of the source.
- The lane’s programs were written and tried against this repository’s witness and case
  files before this freeze, so K1 to K3 were known to pass when the plan was frozen.
  Their receipts are produced after it, from the frozen programs.

## Order of Work

1. This plan, the controls, the lane’s exact programs and its Lean statement of the
   claim are frozen by digest and pushed.
   The source is not cloned before that.
2. The source is cloned without checkout and pinned.
   Its prose is read first: the proof guide, the exposition, the finite-computation note
   and the results note.
3. Any checker of the source’s data is written from that prose alone, frozen and pushed
   before a program of the source (Lean, C++ or Python) is opened.
4. The Lean sources are read from the top theorem down; the build scripts are read
   before anything is run; a partial replay runs under the limits below.
5. Findings are frozen, then the reviews of issues 1260 and 1314 are read for a
   comparison, then the review is written.

## Hypotheses

- **H1, the pin.** Commit `d0f86062a086592834b87d587424d96d3a505299` exists in
  `FFMeat/packing-28-unit-squares`; the later documentation revision `701037a9…` differs
  from it in no proof source and no run log; the licence permits retention of what a
  packet would keep.
- **H2, the statement.** `Sq28.squares_in_squares_28` states, for every real side, that
  28 closed unit squares under arbitrary rotations and translations with pairwise
  disjoint interiors fit in the closed square of that side exactly when the side is at
  least the claimed value.
  No restricted configuration space, no hidden hypothesis.
- **H3, the trust base.** The issue itself says the theorem depends on 27 generated
  assertions from `decide +native` besides the three standard axioms.
  The review reads for anything beyond that: `sorry`, a declared axiom, `native_decide`,
  `Lean.ofReduceBool`, `Lean.trustCompiler`, `implemented_by`, `extern`, `unsafe`,
  custom elaborators or macros, files read at elaboration time.
- **H4, the upper side.** Ellsworth’s packing is a packing at exactly the claimed side.
- **H5, the lower side.** The case analysis is complete, each case is excluded by a
  checked certificate, and the one surviving class is closed by the local argument.
  What is checked by Lean’s kernel, what by compiled code, and what outside Lean is
  mapped module by module.
- **H6, uniqueness and stability** are stated as theorems of the same development and do
  not contradict the record on `main`.
- **H7, lineage.** What the source takes from earlier work at 26, 27 and 28 squares.

## Controls

Self-tests K0a to K0f of the lane’s programs run first (`r1357_selftest.py`).

| Control | What it decides | Program | Refuses when |
| --- | --- | --- | --- |
| K1 | The algebra of the side: the sextic is irreducible with one root in the bracket; the closed form is a root of the record’s minimal polynomial; it equals the closed form of the review of issue 1260; its digits match the witness, the case record and the issue | `r1357_algebra.py` | any of thirteen checks fails |
| K2 | Ellsworth’s packing at exactly the claimed side, in $\mathbb{Q}(t)$: 28 squares in the board, 378 pairs with disjoint interiors, exact contacts counted | `r1357_packing.py` | a square is outside or a pair overlaps |
| K3 | The claim against every case file by monotonicity of $s(n)$ | `r1357_register.py` | a verified lower bound at $n \le 28$ exceeds the side, or a verified upper bound at $n \ge 28$ is below it |
| K4 | The statement: a bridge in Lean from the source’s predicate to `R1357Reference.lean`, if the source’s definitions allow one in a few hours; otherwise by reading, point by point | `R1357Bridge.lean` | the bridge does not type-check |
| K5 | The predicate is not empty or trivial: one square fits at side 1, two squares do not; a neighbouring wrong statement is refused | Lean, against the source’s definitions | a wrong statement type-checks |
| K6 | The axiom report is live: this setup prints `sorryAx` for `sorry` and the compiler axioms for `decide +native` | Lean | the report misses either |
| K7 | Stability against the record: the source’s stability statement at side 5.82445 against T-447 (centre-only stability on the 7/16 box, escape barrier above side $L_* + 0.0002$) and T-448 (at least 4 tiles tilted beyond $\arctan(73/5000)$ at any side up to 5.82445), and against the translates of Ellsworth’s packing, which are packings at every larger side | by hand, after the statement is read | the statement contradicts either result or excludes a translate |
| K8 | Counts of the case analysis from its definition alone: 35,960 omitted-label sets and 9,094 classes under the reflections | a program written from the prose in step 3 | either count differs |
| K9 | The source’s shipped ledgers and certificates as data, as far as their format is documented: totals, the one local case, and an exact recheck of a sample of rational certificates | programs written from the prose in step 3 | a sampled certificate fails |
| K10 | Contact counts: K2’s exact contacts against the 116 inequalities and 168 combinations the issue names | by comparison, after reading | the local argument uses a contact K2 does not find |

K8 to K10 depend on what the prose documents.
A control that cannot be written from the prose is recorded as not run, with the reason.

## The Replay and Its Limits

- At most 4 CPU-hours for the whole lane and 30 minutes for any one computation.
- Lean’s memory per module is watched; a module that passes 6 GiB is stopped and
  recorded as not replayed.
- The issue prices the producer’s full run at about 7.4 CPU-hours on one worker, above
  this lane’s limit, so a full replay is not planned.
  The order of the partial replay: the definitions and the top theorem’s statement; the
  geometry and soundness modules, which the issue says use the three standard axioms
  only; then as many of the 27 native evaluations as fit, smallest first.
- Lean 4.36.0 from an earlier lane’s toolchain and a Mathlib already built at the pinned
  commit `fc4f59e577fe`, used read-only.
  Every Lean run under `env -i` with `PATH` and `HOME` set, no credentials, and no
  script of the source before it is read.
- The source’s C++ checkers are not planned to run: they are not premises of the Lean
  theorem, by the issue’s own account.

## What This Review Will Not Decide

Credit, priority, evidence class and significance.
They are listed as owner questions.
