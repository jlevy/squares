# Plan of the Stage 4 Review of Issue 1399, Frozen Before the Source Was Cloned

**Lane:** `lane-r1399`, bead `think-v1dc`, 23 December 2026 UTC. **Subject:** issue 1399
of `jlevy/squares` by `asa20261224` (credit name “asa.jp”), as stored beside this file
(`issue-1399.json`, no comments when read).
**Claim:** $s(k^2 - 8) = k$ for every integer $k \ge 24$, hence $s(n) = k$ for
$k^2 - 8 \le n \le k^2$; Lean theorems `SqCover.main` and `SqCover.main_range`. The claim
is a new exact value for infinitely many counts and is read as an extraordinary one.

## What Was Read Before This Plan

- The issue text and nothing it links to.
- The register entries T-441, T-442, T-443, T-458 and T-462 in
  `packing/frontier/results.yaml`, and the standing witness manifest of the published
  partition `corpus/n-325-1024/witnesses/v1` (`manifest.json`, SHA-256
  `f99bcc1a…44e5`).
- The reviews of issues 1375, 1357, 1379 and 1306 and their packets, as the pattern for a
  Lean claim and for what `main` holds about the $k^2 - 8$ family.
- Not read: the source repository, its `PROOF.md`, any Lean file or program of it.
- The lane’s reference statement `R1399Reference.lean` was type-checked once before this
  freeze with the kept Lean 4.36.0 and Mathlib `fc4f59e5`, to see that it is well formed.
  It will be checked again with the source’s toolchain.

## Order of Work

1. This plan, the controls, the reference statement and the register program are frozen
   by digest and pushed. The source is not cloned before that.
2. The source is cloned without checkout and pinned. `PROOF.md` and the README are read
   first, and the certificate data as data. No Lean file and no program is opened.
3. A clean-room checker of the certificate is written from that prose and the data
   format alone, with its controls, frozen and pushed before any program of the source
   (Lean, C or other) is opened.
4. The Lean sources are read from the top theorems down; the build files are read before
   anything is run; then the bridge to the reference statement, the trust base, the
   build and the replay, under the limits below.
5. Findings are frozen before the review document is written.

## Hypotheses

- **H1, the pin.** Commit `c393827610a703c1f017c534c4a9905e49971070` exists in
  `asa20261224/squares-k2-minus-8`; `SHA256SUMS` matches the Git blobs; the licence is
  MIT as stated.
- **H2, the statement.** `Packs n L` is this repository’s packing predicate: `n` closed
  unit squares, every rotation, pairwise disjoint interiors with contact permitted,
  inside the closed `[0, L]^2`. `main` and `main_range` state `IsLeast` over all real
  sides with no hypothesis beyond the bounds on `k` and `n`. The subtraction
  `k ^ 2 - 8` on natural numbers is a true subtraction for `k ≥ 24`. Decided by a Lean
  bridge to `R1399Reference.lean` if the build is available, by reading otherwise.
- **H3, consistency with `main`.** No standing result asserts a packing of $k^2 - d$
  squares, $0 \le d \le 8$, at a side below $k$ for any $k \ge 24$; the strict lower
  bounds of T-441, T-458 and T-462 are all below $k$. A standing side below $k$ at any
  count in the claim’s range would be a contradiction and the first finding.
- **H4, the method.** A measure $\mu$ on the container with $\mu(S) \ge 1$ for every
  placed square $S$ bounds the number of squares by the total mass only if the measure
  is not counted twice. Area densities are safe, since interiors are disjoint. Densities
  on lines are not: two squares may share a boundary segment on an integer line, and
  each closed square then holds the whole line mass of that segment. The proof must
  either evaluate line mass on open squares (or half-open ones with a consistent rule),
  or perturb, or otherwise show that the sum over squares of $\mu(S_i)$ is at most the
  total mass. **This is the classic gap and is the first thing read in `PROOF.md`.**
  The same question for the container: the claim says the measure lives on the open
  $k \times k$ container, so mass on the boundary lines $x = 0$, $x = k$ is to be
  checked, as is the passage from a container of side $L < k$ to the container of side
  $k$.
- **H5, the finite reduction.** The statement “every closed unit square has measure at
  least 1” is a statement about a three-parameter family (centre and angle). The
  reduction to finitely many tests must cover every angle, every position including the
  walls and corners, and for $k \ge 26$ every $k$ by one periodic pattern. Read for: the
  symmetries used and whether the measure has them; the treatment of squares of measure
  exactly 1 (`strip_place`); the interval arithmetic and its rounding direction.
- **H6, the trust base.** The issue says: no `sorry`, no declared axiom, 54
  `native_decide` evaluations, conditional theorems on the three standard axioms.
  The review searches for anything beyond that: `sorry`, `axiom`, `native_decide`,
  `decide +native`, `ofReduceBool`, `trustCompiler`, `implemented_by`, `extern`,
  `unsafe`, `opaque`, `partial`, `csimp`, `set_option` lines that change what is checked,
  custom elaborators, macros and files read at elaboration time.
- **H7, the upper side.** $k^2 - 8$ squares fit at side $k$ (the integer grid), proved in
  Lean and trivially true.
- **H8, lineage.** What the source takes from T-443 and from Karakuş, as it says.

## Controls

| Control | What it decides | Program | Refuses when |
| --- | --- | --- | --- |
| K1 | The claim against the record: every count $k^2 - 8 \le n \le k^2$ for $24 \le k \le 32$ against the standing witness manifest and every register entry that names the count | `r1399_register.py` | a standing side at any of the 81 counts is below $k$, or a registered lower bound is above $k$ |
| K2 | The statement: a bridge in Lean between the source’s `Packs` and `R1399Reference.lean` | `R1399Bridge.lean` | the bridge does not type-check |
| K3 | The predicate is not empty or trivial, and neighbouring wrong statements are refused: `main` offered for $k^2 - 9$, for $k \ge 23$, for side $k - 1$ | Lean, against the source’s definitions | a wrong statement type-checks |
| K4 | The axiom report is live on this toolchain: it shows `sorryAx` for `sorry` and the evaluation’s own axiom for `native_decide`, and none for `decide +kernel` | Lean | the report misses either |
| K5 | The word search is live: it finds the `native_decide` uses where the issue says they are before it reports none elsewhere | `r1399_words.py` | no hit on a planted file |
| K6 | The custody check is live: one changed digit in a `SHA256SUMS` line is reported | `r1399_custody.py` | the change passes |
| K7 | The clean-room certificate checker: total mass exactly in rationals for each of the three certificates; the square inequality on its declared coverage | written in step 3 | mass is not below $k^2 - 8$, or a tested square has measure below 1 |
| K8 | The clean-room checker catches a bad certificate: with the densities scaled down so that the mass drops by a stated amount, a square of measure below 1 is found | step 3 | the perturbed certificate passes |
| K9 | The clean-room checker finds a planted bad square: one cell’s density set to zero where a square depends on it | step 3 | the planted square is not found |
| K10 | The double-count question of H4 as a computation: for the source’s measures, two upright unit squares sharing an edge on an integer line, each evaluated as the proof evaluates a square; the sum against the mass of their union | step 3, after `PROOF.md` | the sum of the two exceeds the mass of the union of the two under the proof’s own rule |

K7 to K10 depend on what `PROOF.md` and the data format document. A control that cannot
be written from the prose is recorded as not run, with the reason.

## The Replay and Its Limits

- At most 10 CPU-hours for the whole lane, 60 CPU-minutes for any one computation, and 6
  GiB resident for any one process. One core while the machine’s load is above 2 (a Lean
  replay for issue 1357 is finishing on it), up to three below.
- The source pins Lean 4.37.1 and Mathlib v4.37.1. The kept toolchain here is 4.36.0 with
  a Mathlib built at `fc4f59e5`, which cannot be reused. The Lean 4.37.1 toolchain was
  installed by `elan` from `releases.lean-lang.org` into the lane’s own directory before
  this freeze. Mathlib’s compiled cache is asked for with `lake exe cache get`; if the
  session’s proxy refuses it, the lane reports that, does not route around it, and falls
  back to reading and to the checks that need no Mathlib.
- If the build works: the modules that need no evaluation are built first; the two
  conditional theorems are checked with `#print axioms`; then the 54 evaluations are
  replayed one at a time, cheapest first by the author’s recorded times, with the result
  and CPU seconds of each recorded, until the budget is reached. The issue prices the
  full set at about 7.1 core-hours, so a full replay is not expected to fit beside the
  rest. `nanoda_bin` and `leanexport` ship with the toolchain; they are run on the
  conditional theorems if time permits.
- Every Lean run under `env -i` with `PATH`, `HOME` and `LEAN_NUM_THREADS`, no
  credentials, no network once the cache is in place, and no script of the source before
  it is read.
- The source’s C program is not a premise of the Lean theorem by the issue’s own
  account. It is read; whether it is run is decided after reading, inside the budget.

## What This Review Will Not Decide

Credit, priority, novelty against Karakuş and Ryu, evidence class and significance, and
what to ask the author. They are listed as owner questions, with the replay cost that
remains.

## Disclosure

The issue says every program and proof of the source was written by Claude Opus 5.6
(Anthropic). The reviewer is Claude Fable 5.2 (Anthropic). Reviewer and producer are of
one model family.
