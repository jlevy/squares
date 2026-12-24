# asa.jp’s Lean 4 Proof That $s(k^2 - 8) = k$ for Every $k \ge 24$ (#1399): Stage 4 Mathematical Review

**Date:** 2026-12-23 UTC. **Subject:** issue
[#1399](https://github.com/jlevy/squares/issues/1399), a registration request filed
2026-12-23T21:03:31Z by `asa20261224` (credit name “asa.jp”), with no comments and the
label `intake` when read.
It asks to register one result: $s(k^2 - 8) = k$ for every integer $k \ge 24$, and with
it $s(n) = k$ for $k^2 - 8 \le n \le k^2$, as the Lean 4 theorems `SqCover.main` and
`SqCover.main_range`.

| Pinned object | Identity |
| --- | --- |
| Repository | [asa20261224/squares-k2-minus-8@c3938276](https://github.com/asa20261224/squares-k2-minus-8/tree/c393827610a703c1f017c534c4a9905e49971070), commit `c393827610a703c1f017c534c4a9905e49971070`, tree `fa5e8ca1f9527329113a8fd8a3e0f0a742734e7b`, 2026-12-23T21:00:35Z, MIT; 156 files, 95 of them `.lean` |
| `SHA256SUMS` | SHA-256 `53cf0677…08f5`; 155 of 155 lines equal the files written out of Git at the pin |
| `PROOF.md` | SHA-256 `c0e3e8a9…c6c1` |
| Certificate for $k = 24$ | `k24_k25/cover_k24.txt`, SHA-256 `8c2e7c31…35ce` |
| Certificate for $k = 25$ | `k24_k25/cover_k25.txt`, SHA-256 `8db0e1f9…dec5` |
| Certificate for every $k \ge 26$ | `k26_and_up/cover_c8.txt`, SHA-256 `53ee92fa…8ff7` |
| Definitions | `lean/SqCover/Packing.lean`, SHA-256 `53fe7169…af0a`; `lean/SqCover/Main.lean`, `4a30eece…0987` |
| Toolchain | Lean 4.37.1 (`6be762c4573d`), Mathlib `v4.37.1` at `58f6e1abecd1` |

**Reviewed at:** `main` at `301806fcfb`, merged into the branch before the review was
written.
The branch was merged with `main` again at `22c8bafe75` and at `5092fe2fd3`; the
first brought the intake row of this issue, which this review did not use, and neither
changed `results.yaml`.

**Reviewer:** Claude Fable 5.2, run as the blind Stage 4 review lane `lane-r1399` (bead
`think-v1dc`). The source says that Claude Opus 5.6 chose the target, found the measures
and wrote every proof, program and text in it, so **the reviewer and the producer are of
one model family** (F9). The lane froze its plan, its controls and its own statement of
the claim (`d7b0f11136`) before the source was cloned, its clean-room certificate
checker (`9f9c3ff55e`) before any Lean file or program of the source was opened, and its
findings (`c04f95972b`) before writing this document.
Programs, digests and receipts are in
[`packing/resources/web/asa-1399-review-2026-12-23/`](../../../packing/resources/web/asa-1399-review-2026-12-23/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

This review changes no frontier case, no `results.yaml` or `evidence.yaml` entry and no
`result-requests.yaml` or `intake-watch.yaml` row.
It assigns no evidence class and decides no question of credit or novelty.

**Addendum of 24 December 2026.** The review below was written when 28 of the 54
evaluations had been replayed.
The other 26 were replayed afterwards, and all 54 have now returned `true` here: see the
[addendum](#addendum-2026-12-24-the-replay-of-all-54-evaluations) at the end.
The sections before it are left as the review wrote them, so their counts of what was
and was not replayed are those of the review’s own head.

## Summary for the Author

**Verdict: no defect found.
The statement is the claimed one, the claim contradicts nothing on `main`, and the
passage from the 54 compiled evaluations to the theorem is checked here by Lean’s kernel
and by a second checker.
Of the 54 evaluations, 28 were replayed here and returned `true`: the 14 tests and 14 of
the 40 searches when this document was last changed, at 00:29 UTC on 24 December.
The other 26 searches were not run here.** Thank you for a repository that says in plain
words what it trusts, keeps the certificates out of the trust base, and reports the
error its owner found in the earlier checkers.

- **The claim fits the record.** At every count $k^2 - 8 \le n \le k^2$ for
  $24 \le k \le 32$ the standing side on `main` is exactly $k$, from the integer grid,
  and every registered bound that names one of these counts is a lower bound strictly
  below $k$. Nothing on `main` asserts a packing below $k$ within eight squares of $k^2$
  for $k \ge 24$ (F1).
- **`Packs` is this project’s packing predicate.** This lane wrote the claim in Lean
  before it opened your files, and proved in Lean that your `Packs n L` equals its own
  predicate for every $n$ and $L$, and that the statements of `main` and `main_range`
  are equivalent to its own (F2).
- **Lemma 1 does not have the gap that line densities invite.** Two closed squares that
  share an edge on an integer line would both collect that line’s mass.
  Your proof enlarges the packing first, so the squares it sums are disjoint as closed
  sets (F5).
- **`isLeast_of_tests` and `isLeast_large` type-check here on the three standard
  axioms**, and `nanoda` accepts them with all 39,035 declarations they use.
  This lane’s own conditional theorem takes your 54 evaluations as hypotheses about
  three arbitrary tables and reaches its blind statement on the same three axioms (F3).
- **Your masses are exact as stated, by a program that shares nothing with yours**:
  $k^2$ less the mass is $8.00500950\ldots$, $8.00190158\ldots$ and $8.00400899\ldots$.
  The same program proves the covering inequality for every upright square, exactly, and
  finds no tilted square below 1 among 1.8 million sampled (F6).
- **28 of the 54 evaluations return `true` here**: the 14 tests, in under 2 s each, and
  14 of the 40 searches, in 1.57 CPU-hours when this document was last changed, at 00:29
  UTC on 24 December. None failed.
  The 26 searches not run are priced at 19,174 s, about 5.3 core-hours, by your log
  (F4).
- **What stays open is the kind of evidence**, which is the owner’s question: the lower
  bound is formal modulo 54 evaluations by compiled code, as you say (F4).

## Claims by Status

*Verified here* means decided by this lane’s own program, or type-checked or evaluated
in Lean on this lane’s machine from the pinned source.
*Verified by reading* means read in the source at the pin and checked by no program
here. *Not checked* means stated by the author and not examined beyond that.

| Claim of issue #1399 | Status | Result |
| --- | --- | --- |
| The pin, the checksums, the licence | verified here | the commit exists; 155 of 155 lines; MIT |
| Statement: `main (k) (hk : 24 ≤ k) : IsLeast {L : ℝ \| Packs (k ^ 2 - 8) L} k` and `main_range` | verified here | equivalent in Lean to this lane’s blind statement; no hypothesis beyond the bounds; the subtraction on natural numbers is a true one for $k \ge 24$ |
| `Packs n L`: closed unit squares, any rotation, disjoint interiors, inside $[0, L]^2$ | verified here | equal to the blind predicate for every $n$ and $L$; touching is allowed; one square fits at side 1 and two do not |
| Upper side: $k^2 - 8$ squares fit at side $k$ | verified here | `packs_grid`, the integer grid, three standard axioms |
| Consistency with the register | verified here | 81 counts against the standing witnesses and `results.yaml`: no contradiction |
| Lemma 1: a measure with every unit square at least 1 and mass below $N$ bounds the side | verified by reading; its Lean form verified here | `packing_bound` type-checks; the double count on lines is avoided by enlarging the packing |
| Total masses of the three certificates | verified here | exact rationals equal to `PROOF.md` 3.1, by this lane’s program; `massOK` and `totOK` return true here |
| Every closed unit square in the open container has measure at least 1 | verified here for upright squares; sampled for tilted ones; decided in full only by the 40 search evaluations | see [What This Review Decided With Its Own Programs](#what-this-review-decided-with-its-own-programs) and [The Replay](#the-replay) |
| One pattern serves every $k \ge 26$ | verified by reading; its Lean form verified here | `isLeast_large` type-checks for every $K \ge 26$ from tests on the table for 27; this lane’s program finds the same mass deficit at seven sides from 26 to 100 |
| The edge lemma (Lemma 2) | verified by reading, not re-derived; probed here | least $(\mu - 1)/\tan\theta$ in exact rationals $2.97 \cdot 10^{-3}$, above the proved $1.64 \cdot 10^{-3}$; the Lean route uses `strip_place`, which type-checks |
| No `sorry`, no declared axiom | verified here | word search over 95 files; axiom reports |
| 54 evaluations by `native_decide` | verified here as to number and place | 4 + 4 + 6 in `Main24`, `Main25`, `Main27` and one in each of 40 search modules |
| The 54 evaluations return `true` | verified here for 28; not checked for 26 | the 14 tests and 14 of the 40 searches replayed, one per process, all `true`; two planted false statements refused |
| `isLeast_of_tests`, `isLeast_large` on the three standard axioms | verified here | built from the pin without any evaluation; `#print axioms` |
| `nanoda` accepts the two conditional theorems | verified here | 39,035 declarations, no error, printed statements equal to the author’s log |
| The searches took about 7.1 core-hours | verified here in part | 1.57 CPU-hours here for searches the author’s log prices at 1.80 |
| The exact C checker accepts the certificate for $k = 24$ | verified here as a run; its bounds not audited | compiled and run here: `PROVED`, every count equal to the author’s log. See [The Checkers at the Pin](#the-checkers-at-the-pin-and-whether-they-are-general) |
| The exact C checker on the other two certificates; the double-precision checkers; their logs | not checked |  |
| The partial Coq formalization | not checked |  |
| No file of T-443 or T-458 was used; the measures were computed from scratch | not checked | stated by the author |

## Scope and Order of Work

The order is what makes the clean-room check blind.

1. **Before the source was cloned** the lane read the issue, wrote eight hypotheses and
   ten controls, wrote the claim in Lean in its own words (`R1399Reference.lean`), ran
   the comparison with the register, and pushed all of it (`d7b0f11136`).
2. **Before any Lean file or program of the source was opened** it read `PROOF.md`, the
   READMEs and the three certificate files as data, and wrote one checker from those
   alone: exact masses, exact evaluation of the measure of any polygon, a scan of every
   upright square, a sampler with exact rechecks, and three planted controls
   (`9f9c3ff55e`). The certificate format is not described in prose, so it was inferred
   from the data; the exact masses and the row equalities of `PROOF.md` confirm the
   inference. The digest file of that freeze lists the trial runs made before it and two
   faults of the checker repaired before it.
3. **Then** the Lean sources were read from the top theorems down, the trust base
   counted, the kernel-only modules built, the bridge and the conditional theorem
   written and checked, and the evaluations replayed.
4. **Findings were frozen** (`c04f95972b`) while the replay was running; the freeze
   states the replay’s position at that moment and the rule for what is added after it.

The source was handled as untrusted: a blobless clone without checkout, files written
out of Git objects, Python with `-I`, Lean with an empty environment and no network, and
no script of the source run.
The build copy of the Lean project is the source’s at the pin with one addition, a
library entry in `lakefile.toml` for this lane’s own modules
(`programs/lakefile-addition.diff`).

## Comparison With the Record on `main`

**The claim contradicts nothing on `main`.** This is the comparison the plan put first,
because a standing packing below $k$ at any of these counts would refute the claim
outright.

The table gives every count the claim covers for $24 \le k \le 32$, which is the part of
the claim inside the published partition of 325 to 1024, with the standing side from the
witness manifest of `corpus/n-325-1024/witnesses/v1` (SHA-256 `f99bcc1a…44e5`). All 81
standing sides are exactly $k$, at tier `grid`.

| $k$ | $n = k^2 - 8$ | $k^2 - 7$ to $k^2$ | Standing side at all nine | Registered lower bound at $k^2 - 8$ | Largest count with a standing side below $k$ |
| ---: | ---: | --- | ---: | --- | --- |
| 24 | 568 | 569 to 576 | 24 | 23.9606 (T-441) | 556 $= k^2 - 20$ |
| 25 | 617 | 618 to 625 | 25 | 24.9622 (T-441) | 604 $= k^2 - 21$ |
| 26 | 668 | 669 to 676 | 26 | 25.9637 (T-441) | 655 $= k^2 - 21$ |
| 27 | 721 | 722 to 729 | 27 | 26.965 (T-441) | 707 $= k^2 - 22$ |
| 28 | 776 | 777 to 784 | 28 | 27.9663 (T-441) | 761 $= k^2 - 23$ |
| 29 | 833 | 834 to 841 | 29 | 28.9676771 (T-462) | 818 $= k^2 - 23$ |
| 30 | 892 | 893 to 900 | 30 | 29.9698862 (T-462) | 876 $= k^2 - 24$ |
| 31 | 953 | 954 to 961 | 31 | 30.9717737 (T-462) | 937 $= k^2 - 24$ |
| 32 | 1016 | 1017 to 1024 | 32 | no entry names 1016; the family bound of T-458 gives $32 - 0.95/32 = 31.9703$, and T-462 widens it from $k = 32$ | 999 $= k^2 - 25$ |

What `main` holds about these counts:

- **Upper bounds.** Only the grid.
  No entry of `results.yaml` is an upper bound at any of the 81 counts, and the nearest
  count with a packing below $k$ is twelve or more squares further down.
- **Lower bounds at $k^2 - 8$.** T-441 at six counts, T-458 for the whole family from
  $k = 10$ ($s(k^2 - 8) > k - 0.95/k$), and T-462 at 833, 892 and 953 and over a wider
  range from $k = 32$. Every one is a strict bound below $k$, so each is implied by the
  claim and none conflicts with it.
- **Exact values at $k^2 - 7$.** T-442 and T-443 hold $s(k^2 - 7) = k$, which with the
  grid gives $s(n) = k$ for $k^2 - 7 \le n \le k^2$. For those eight counts in each row
  `main_range` repeats what is registered.
- **What would be new.** The count $n = k^2 - 8$ alone, for every $k \ge 24$: inside the
  partition, 568, 617, 668, 721, 776, 833, 892, 953 and 1016, where the register now has
  a gap between a lower bound below $k$ and the grid.
  T-458 and T-462 would stay as they are for $10 \le k \le 23$.

`r1399_register.py` makes the comparison and refuses if any standing side is below $k$
or any registered lower bound above it; `out/register.json` has the 81 rows.
The same run after each merge of `main` (`301806fcfb`, `22c8bafe75`, `5092fe2fd3`) gives
the same result.

## The Statements

The source’s definitions, in `lean/SqCover/Packing.lean`:

```lean
def unitSquare (c : ℝ × ℝ) (θ : ℝ) : Set (ℝ × ℝ) :=
  {q | |(q.1 - c.1) * Real.cos θ + (q.2 - c.2) * Real.sin θ| ≤ 1 / 2 ∧
       |(q.2 - c.2) * Real.cos θ - (q.1 - c.1) * Real.sin θ| ≤ 1 / 2}

def Packs (n : ℕ) (L : ℝ) : Prop :=
  ∃ (c : Fin n → ℝ × ℝ) (θ : Fin n → ℝ),
    (∀ i, unitSquare (c i) (θ i) ⊆ Icc 0 L ×ˢ Icc 0 L) ∧
    ∀ i j, i ≠ j →
      Disjoint (interior (unitSquare (c i) (θ i))) (interior (unitSquare (c j) (θ j)))
```

and the theorems, in `lean/SqCover/Main.lean`:

```lean
theorem main (k : ℕ) (hk : 24 ≤ k) : IsLeast {L : ℝ | Packs (k ^ 2 - 8) L} k
theorem main_range {k n : ℕ} (hk : 24 ≤ k) (h1 : k ^ 2 - 8 ≤ n) (h2 : n ≤ k ^ 2) :
    IsLeast {L : ℝ | Packs n L} k
```

This lane’s `R1399Reference.lean`, frozen before those files were opened, defines a
square as the image of $[-\tfrac12, \tfrac12]^2$ under a rotation and a translation, the
board by four inequalities, `Fits n L` with disjoint topological interiors, and the
claim without subtraction: `∀ k n, 24 ≤ k → n + 8 = k ^ 2 → IsLeast {L | Fits n L} k`.
`R1399Bridge.lean` proves, in the source’s toolchain and on the three standard axioms:

- `unitSquare c θ = tile c θ` and `Packs n L ↔ Fits n L` for every $n$ and every real
  $L$;
- the interior of a tile is the square written with strict inequalities, so the claim
  over written-out open squares is the same claim;
- the statement of `main` is equivalent to the lane’s `Claim`, and that of `main_range`
  to its `ClaimRange`, in both directions.

The traps the plan listed, each decided:

- **Closed squares in a closed board, open interiors disjoint.** Touching squares and
  squares touching the wall are allowed, as in this project’s definition.
- **The subtraction `k ^ 2 - 8` on natural numbers.** It truncates at zero, which would
  matter only for $k \le 2$. For $k \ge 24$ it is a true subtraction, $576 - 8 = 568$ at
  the lower limit, and the bridge proves the statement equal to one with
  `n + 8 = k ^ 2`.
- **The angle.** Any real `θ`; no restriction to a quarter turn is built into the
  definition.
- **`IsLeast`, not a bound alone.** The side $k$ is attained: `packs_grid` places
  $n \le K^2$ squares on the integer grid.
- **Not vacuous.** `R1399Controls.lean` proves that one square fits at side 1 and two do
  not, for the lane’s predicate and the source’s, and that the source’s statement, taken
  as a hypothesis, refuses side 23 for 568 squares.
  `R1399Reject.lean` offers `main` for $k^2 - 9$, for $k \ge 23$, for side $k - 1$ and
  for $k^2 + 1$: four type mismatches (K3).

The issue writes the result as $s(n) = k$; `Main.lean` also defines
`side n := sInf {L | Packs n L}` and proves `side_eq`, which follows from `main_range`.

## The Trust Base

A whole-token search over the 95 Lean files (6,770 lines), with a planted control (K5):

| Word | Hits | What they are |
| --- | ---: | --- |
| `native_decide` | 56 | 54 uses: 4 in `Main24.lean`, 4 in `Main25.lean`, 6 in `Main27.lean`, one in each of the 40 files under `K24/`, `K25/`, `K27/`; and 2 mentions in comments of `Axioms.lean` |
| `sorry`, `sorryAx`, `admit` | 0 |  |
| `axiom` | 5 | all in `Axioms.lean`, the file that prints the axiom reports; none declares an axiom |
| `unsafe`, `implemented_by`, `extern`, `opaque`, `csimp` | 0 |  |
| `macro`, `syntax`, `elab`, `initialize`, `#eval`, `decide +native`, `ofReduceBool`, `trustCompiler` | 0 |  |
| `partial` | 3 | the English word, in comments |
| `set_option` | 45 | `maxHeartbeats 0` in the 40 search files, `maxHeartbeats 1000000` four times in three proof files, `format.width` once; none changes what is checked |
| `include_str` | 3 | `Data24.lean`, `Data25.lean` and `Data27.lean` read the three certificate files at elaboration |
| `run_cmd` | 5 | in `Axioms.lean`, to print the reports |

So the trust base is what the source says it is.

- **The kernel alone** checks every proof module: the 40 modules of `SqCover` other than
  `Main`, `Main24`, `Main25`, `Main27` and the search files, and with them
  `isLeast_of_tests` and `isLeast_large`.
- **Compiled code** decides 54 Boolean tests.
  `lakefile.toml` builds the checker libraries `SqCheck` and `SqWall` with
  `precompileModules = true`, so an evaluation runs a native build of the source’s
  checker made by the C compiler shipped with Lean.
  Each evaluation enters the theorem as one axiom, named after it.
- **The certificates are not trusted.** `ofFinite` and `ofPattern` turn a file’s digits
  into a table; `tabOK`, `linOK` and the other tests are applied to the finished table,
  and the conditional theorems hold for any table.
  The three copies under `lean/certificates/` are byte-identical to the ones under
  `k24_k25/` and `k26_and_up/`.

The axiom report of this toolchain is live (K4): it prints `sorryAx` for a `sorry`, the
evaluation’s own axiom `…._native.native_decide.ax_1_1` for a `native_decide`, and
neither for a kernel decision.

## The Checkers at the Pin, and Whether They Are General

Written at the coordinator’s request: issue #1405 says it used “the checker and its
proof unmodified” at this pin for another side.
This review does not examine #1405. It states what the pinned tree holds.

There are two checkers in the tree.
They share the certificate files and nothing else.

### The C Checker, `exact/verify_exact.c`

- **What it takes.** `./verify_exact cert.txt [first_column last_column]`, 381 lines,
  integer arithmetic only.
  A file that begins `FINITE K 12 4294967296` is a certificate for one side; the side is
  read from the file and must be between 6 and 30. A file that begins `COVER 12 12 …` is
  the pattern for every $K \ge 26$. Nothing in the program names 24, 25 or 8. The number
  $c$ of removed squares is computed from the certificate as the largest $c$ with mass
  below $K^2 - c$, and the last line printed is `PROVED: s(K^2-c) = s(n) = K`.
- **So a `FINITE` certificate for $K = 23$ runs through it unmodified.** It would have
  $(K + 1)/2 = 12$ start columns.
  With column arguments the program prints `PARTIAL RUN … no claim`.
- **What it does.** It checks the diagonal symmetry of the quarter table and that every
  entry is between 0 and $2^{35}$, adds up the mass exactly in 128-bit integers, and
  then runs a branch and bound over every start box of the lower left quarter: one cell
  by one cell by $1/64$ in $u = \tan(\theta/2)$, up to $\tan 22.5°$. A box is accepted
  when a lower bound for $\mu(Q) - 1$ over the box is positive and halved otherwise; a
  box smaller than $2^{-34}$ of a cell counts as open, and one open box rejects the
  certificate. The boxes include $u = 0$, so upright squares are covered.
- **Overflow.** Every narrowing to 64 bits goes through a function that traps when the
  value does not fit, and the documented compiler flags
  (`-fsanitize=signed-integer-overflow,shift -fsanitize-undefined-trap-on-error`) turn a
  signed overflow or a bad shift into a trap.
- **What its proof is.** `PROOF.md`, Lemma 1 and section 5: a hand proof of the bounds
  for the area part (5.3), for the lines (5.4, 5.5) and of the rounding (5.6). The
  program is not formally verified, and nothing connects it to the Lean theorem.
- **What this review verified about it.** It read `main`, the two loaders, the mass
  report, the table set-up, `search`, `outside` and `settled`, about 110 of the 381
  lines: the program is parametrised as said above, the loops visit every start box, and
  an open box ends in `REJECTED`. It compiled the file here with those flags and without
  OpenMP (gcc 13.3.0) and ran it on the certificate for $k = 24$, on one core with no
  network: `PROVED: s(24^2-8) = s(568) = 24`, with 523,535,910 bounds, 231,761,393
  accepted boxes, no open box and no trap.
  Every count in its output equals the author’s log, line for line.
  A control with one cell of that certificate set to zero, run on the one start column
  that holds the cell, was stopped after 10.5 CPU-minutes without a line of output.
  It shows nothing either way: this review has no evidence of its own that the program
  rejects a bad certificate.
- **What it did not verify.** The bound functions `edge`, `prepare`, `bound` and the
  coupled bounds for the lines, about 200 lines, against `PROOF.md` 5.3 to 5.6; that
  every rounding goes to the safe side; that the traps cover every path.
  The reduction to the quarter and to tilts up to 45° was read in `PROOF.md` only.
  A run of this program is evidence of the kind `PROOF.md` section 6 reports; it is not
  a Lean proof.

### The Lean Checker, `SqCheck/Checker.lean`, and Its Soundness Theorem

- **It is general in the side as well.** `ofFinite` reads $K$ from the same `FINITE`
  file. `isLeast_of_tests` is stated for an arbitrary table `T`, any count `n ≤ T.K ^ 2`
  and any fuel `m`: from `tabOK T`, `linOK T`, `massOK T n` and `checkRow T noSkip m J`
  for every `J < T.K / 2 + 1` it concludes `IsLeast {L | Packs n L} T.K`. Nothing in it
  is specific to 24 or 25.
- **For another side the checker and its proof stay unmodified, and new modules are
  needed.** For $K = 23$: a data module like `Data24.lean` (one `include_str` line), the
  tests `K`, `tabOK`, `linOK`, `massOK` and twelve search rows, each by `native_decide`,
  and a short theorem like `s_568` in `Main24.lean`. Those evaluations would be new
  compiled runs, with the trust that goes with them.
- **What this review verified about it.** The soundness theorem type-checks here on the
  three standard axioms and in `nanoda`, for arbitrary tables (F3), and
  `R1399Bridge.lean` proves `Packs n L ↔ Fits n L` for every `n`, so its conclusion is
  this project’s $s(n) = K$ at any count.
  The search code was not read line by line; the kernel-checked theorem is what vouches
  for it, and the compiler for the compiled run.

### What One Side Costs Here

| Route | Cost for $K = 24$ here | Author’s figure |
| --- | --- | --- |
| C checker, one thread | 1,144 CPU-seconds (19 min 3 s) on a loaded machine; `PROVED`, output equal to the author’s log | 464 s on 2 cores |
| Lean, 4 tests | under 2 CPU-seconds each |  |
| Lean, 13 search rows | 6 of 13 run when this document was last changed, at 00:29 UTC on 24 December: 2,582 CPU-seconds for 2,869 s of the author’s log | 8,357 s on one core |

A side of 23 has 12 start columns in C and 12 rows in Lean, so its cost would be of the
same order. Run alone on one core, a Lean search here took the author’s seconds almost
exactly (490.0 s for a row logged at 490 s).

## The Mathematics

### Lemma 1 and the Double Count

A measure $\mu$ on the open container $C_K = (0, K)^2$ with $\mu(Q) \ge 1$ for every
closed unit square $Q \subset C_K$ and $\mu(C_K) < N$ shows that $N$ unit squares do not
fit at a side $S < K$. The plan read this step first, for one reason.
The measures have densities on the integer lines, and two closed squares that share an
edge on such a line each contain that segment.
A sum over the squares of a packing would then count the segment twice, and the
inequality $N \le \sum_i \mu(Q_i) \le \mu(C_K)$ would fail at its second step.

The lane’s control K10 measures the effect on the certificate for $k = 24$: two upright
unit squares on either side of the line $x = 2$ have measures $1.6033$ and $1.4904$, and
their union has $2.8487$, so the sum exceeds the union by $0.245$.

`PROOF.md`, section 2, does not sum over the squares of the packing.
It scales the packing by a factor $\lambda$ with $1 < \lambda < K/S$, moves it inside
the open container, and takes in each enlarged square the concentric unit square.
Those are closed, pairwise disjoint as sets, and inside $C_K$, so their measures add up
to at most $\mu(C_K)$. Nothing is counted twice, the boundary lines $x = 0$ and $x = K$
carry no mass, and a packing at side exactly $K$ is not excluded, as it must not be.
This is sound.

The Lean form is `packing_bound` in `Lower.lean`. It does one thing more: inside each
enlarged square it picks a square of slope $\sigma \ne 0$ with $-1 \le \sigma \le 1$
(`exists_slope`), so the covering inequality is needed for tilted squares only and the
question how an upright square’s edge meets a line never arises.
`mass_sum_le` is the additivity over disjoint measurable sets inside the open container
`inner K`.

### From Every Square to Finitely Many Tests

| `PROOF.md` | Lean | Read as |
| --- | --- | --- |
| Lemma 1 (section 2) | `packing_bound`, with `exists_slope` and `mass_sum_le` | above |
| Total mass (3.1) | `massOK` with `mass_inner` for one side; `midOK`, `totOK` with `totalK` for every $K \ge 26$ | the mass over the open container is below $n$ units |
| Symmetries | `tabOK`, `linOK` give `TabSym`; `unit_square` | reflections and the diagonal carry every slope in $[-1, 1] \setminus \{0\}$ and every position to slope in $(0, 1]$ and the lower left quarter |
| Branch and bound (section 5) | `checkCell`, `checkRow` with fuel 200; soundness `quarter` in `Unit.lean` | if the search of every start cell of the quarter returns `true`, every tilted square with centre in the quarter has measure at least 1 |
| One pattern for $K \ge 26$ (3.2) | `tabK`, `tabK_sym`, `perOK`, `quarterK` in `Reduce.lean` | the table for $K$ is the table for 27 with the centre repeated; a translation by whole units carries the result |
| The edge lemma (section 4) | `rowOK` gives `StripRow`; `strip_place` in `StripMain.lean`; the skip rule `ruleP` in `wall_of_tests` | where upright squares along a wall have measure exactly 1, small slopes are handled by an inequality proved once, not by the search |

`Quarter T` asks for $\mu \ge 1$ on tilted squares inside the closed container of the
table, which is more than Lemma 1 needs.
The tables extend 24 cells beyond the container with large densities; `Tab.mass` of a
set inside the container never sees them.

Two things were read and not re-derived: the hand proof of Lemma 2 in `PROOF.md`
(sections 4.3 to 4.5, with its constants), and the rounding rules of section 5. Neither
is a premise of the Lean theorem.
Their Lean counterparts are proved in the modules that type-check here.

### The Passage to Every $k \ge 26$

For $K \ge 26$ the measure depends on a row or column of unit cells only through its
distance to the nearer wall, capped at 12, so the 91 blocks of the pattern define a
measure for every such $K$. Two facts are needed for all $K$ at once.

- **The mass.** It is a polynomial of degree at most 2 in $K$. This lane’s program
  computes $K^2$ less the mass exactly as $4950281786640/618475290624$ at
  $K = 26, 27, 28, 29, 30, 40$ and $100$. A quadratic that takes one value at three
  points is constant, so the deficit is that number for every $K \ge 26$. In Lean this
  is `totalK`, from `midOK` and `totOK`.
- **The covering inequality.** A square near a corner or a wall sees the same densities
  for every $K \ge 26$ after a translation by whole units, and a square in the centre
  sees density 1. In Lean this is `quarterK` together with `Wall` and `Mid`.

## What This Review Decided With Its Own Programs

`r1399_measure.py` shares no code and no design with the source’s checkers, which had
not been opened when it was frozen.
It reads a certificate, builds the measure, and evaluates $\mu$ of a closed polygon
exactly in rationals, or in floating point for sampling.

| Check | $k = 24$ | $k = 25$ | Pattern, $k \ge 26$ |
| --- | --- | --- | --- |
| $k^2 - \mu(C_k)$, exact | $4950900578776/618475290624 = 8.00500950\ldots$ | $4948978405404/618475290624 = 8.00190158\ldots$ | $4950281786640/618475290624 = 8.00400899\ldots$ at 26, 27, 28, 29, 30, 40, 100 |
| Symmetry of the measure | diagonal and mirror: true | true | true; the 12 row equalities of `PROOF.md` (1) hold with residual 0 |
| Every upright square, exactly | 304,704 limits, none below 1, least excess $3.32 \cdot 10^{-4}$ | 331,776 limits, none below 1, least excess $3.30 \cdot 10^{-4}$ | 360,000 limits at 26, 389,376 at 27, 419,904 at 28, 876,096 at 40: none below 1; least value exactly 1, at 1,924 to 148,420 limits |
| Random squares, all directions | 400,000; none below 1; least after descent $1 + 2.69 \cdot 10^{-4}$ | 400,000; none below 1; $1 + 1.47 \cdot 10^{-4}$ | 400,000 at 26 and at 27, 200,000 at 40; none below 1 beyond rounding; exact value 1 at the lowest |
| The same outside the centre |  |  | 400,000 each at 26, 27, 40; least value $1 + 1.6 \cdot 10^{-8}$ to $1 + 2.9 \cdot 10^{-10}$, at small tilts |
| Exact rational rechecks | 40, all at least 1 | 40, all at least 1 | 40 per run, all at least 1 |
| Near the tight wall squares: least $(\mu - 1)/\tan\theta$ |  |  | 1,500,000 squares each: $2.9706 \cdot 10^{-3}$ at 27, $3.3020 \cdot 10^{-3}$ at 26, exact |

**The upright scan is a proof for upright squares.** The measure of an upright unit
square is a piecewise bilinear function of its corner between lattice points of spacing
$1/12$, plus line terms that jump only at lattice values, so its infimum over each open
cell and each cell edge is one of the four one-sided limits at a lattice point.
The scan takes all of them in exact integers.

**How much of the configuration space this covers.** The squares form a family of three
parameters, a corner and a tilt.
The upright slice is covered completely and exactly, and it has measure zero in that
family. Tilted squares are covered at sample points only: about 1.8 million in the
uniform samples, 1.2 million outside the centre and 3 million near the walls.
This lane wrote no subdivision of its own for tilted squares.
With the margin of $2.7 \cdot 10^{-4}$ at $k = 24$ a first-order bound would need boxes
of about $10^{-5}$ in each of three directions, some $10^{14}$ of them, and for the
pattern the margin is zero along the walls, where only an argument like the edge lemma
decides. That part of the proof is what the 40 search evaluations settle, and this
review’s evidence for it is the replay below and the kernel’s check of the search’s
soundness.

**The edge lemma, probed.** For the pattern some upright squares resting on an integer
line near a wall have measure exactly 1: the upright scan counts 1,924 such limits at
$k = 26$. `PROOF.md` proves $(\mu(Q) - 1)/\tan\theta > 1.64 \cdot 10^{-3}$ for squares
tilted by a small angle near them, and reports $3.00 \cdot 10^{-3}$ as the least value
in its own sample.
`r1399_edge.py` finds $2.9706 \cdot 10^{-3}$, in exact rationals, at a
tilt of $2.8 \cdot 10^{-6}$ on the line $y = 3$; the next lowest is on $y = 1$. The two
figures agree, and both are above the proved bound.

## Controls

| Control | What it shows | Result |
| --- | --- | --- |
| K1 | the claim against the record, 81 counts | no standing side below $k$, no registered lower bound above $k$ |
| K2 | the bridge between the source’s `Packs` and the blind statement | type-checks; three standard axioms |
| K3 | the predicate is not trivial; neighbouring statements are refused | one square fits at side 1, two do not; four type mismatches in `R1399Reject.lean` |
| K4 | the axiom report is live | `sorryAx` for a `sorry`; `k4_native._native.native_decide.ax_1_1` for an evaluation; `propext` alone for `decide +kernel`. `nanoda` refuses the evaluation’s axiom when it is not permitted |
| K5 | the word search is live | planted words all found; the 54 uses are where the issue says |
| K6 | the custody check is live | one changed digit in a `SHA256SUMS` line is reported |
| K7 | the clean-room checker on the three certificates | masses below $k^2 - 8$; no tested square below 1 |
| K8 | densities scaled by $999/1000$ | caught: 1,064 upright limits below 1 at $k = 24$, 692 at 25, 6,584 for the pattern at 27 |
| K9 | one cell’s density set to zero | caught twice: 96 upright limits below 1 (84 for the pattern), and a tilted descent that reaches the exact value $0.9785$ |
| K10 | two upright squares sharing an edge on a line | the sum of the two closed squares exceeds their union by $0.245$: the double count is real, and Lemma 1 avoids it |
| Replay | a false statement is refused by `native_decide` | `massOK T24 567 = true` and `T24.K = 25` both fail with “is false” |

## The Replay

The Lean toolchain 4.37.1 was installed from `releases.lean-lang.org`. Mathlib’s
compiled cache was fetched from `cache.mathlib.org` for the closure of the 14 Mathlib
modules the source imports, 2,745 files, and nothing of Mathlib was compiled here.
The whole lane’s tree had to stay under 9 GB, so the full cache was not unpacked.
Every Lean run after that had an empty environment and no network.

**Kernel only.** `lake build SqCover.Theorem SqCover.LargeTheorem` built the 40 proof
modules and the 9 checker and data modules from the pin in 6 min 49 s of CPU, with no
error and no warning.
`#print axioms` gives `propext`, `Classical.choice` and `Quot.sound` for
`isLeast_of_tests` and for `isLeast_large`.

**The conditional theorem.** `R1399Conditional.lean` imports those two modules and the
bridge, and no module that runs an evaluation.
`R1399.conditional` takes as hypotheses the 54 tests, stated about three arbitrary
tables `A`, `B`, `C` with `A.K = 24` and `B.K = 25`, and concludes the lane’s `Claim`,
`ClaimRange`, the claim over open squares, and
$s(568) = 24 \wedge s(617) = 25 \wedge s(668) = 26$. It depends on the three standard
axioms. So nothing but the truth of the 54 Booleans stands between the kernel and the
theorem.

**A second checker.** `leanexport` wrote the two source theorems with everything they
use to a file of 270 MB, and `nanoda_bin`, both shipped with the toolchain, checked it
with only the three standard axioms permitted: 39,035 declarations, no error, in 45 s.
Its printed statements of `unitSquare`, `Packs` and the two theorems equal the author’s
`nanoda_conditional.log` line for line.

**The evaluations.** Each was run as its own Lake build of one module on one core, with
its exit code and CPU seconds appended to `out/replay/replay.jsonl`. A build that
succeeds means the compiled test returned `true`: the two planted false statements fail.
The 14 tests that are not searches are restated, character for character, in the lane’s
own modules under `programs/R1399T/`; the 40 searches are the source’s own modules.
The order was cheapest first by the author’s recorded times.

| Test | Result here | CPU s |
| --- | --- | ---: |
| `T24.K = 24` | `true` | 1.4 |
| `tabOK T24 = true` | `true` | 1.0 |
| `linOK T24 = true` | `true` | 1.0 |
| `massOK T24 568 = true` | `true` | 1.1 |
| `T25.K = 25` | `true` | 1.0 |
| `tabOK T25 = true` | `true` | 1.1 |
| `linOK T25 = true` | `true` | 1.3 |
| `massOK T25 617 = true` | `true` | 1.2 |
| `tabOK T27 = true` | `true` | 1.5 |
| `linOK T27 = true` | `true` | 1.4 |
| `perOK T27 = true` | `true` | 1.3 |
| `midOK T27 = true` | `true` | 1.2 |
| `totOK T27 = true` | `true` | 1.3 |
| `∀ j < 12, rowOK T27 j = true` | `true` | 1.3 |
| planted: `massOK T24 567 = true` | refused, as it must be | 1.2 |
| planted: `T24.K = 25` | refused, as it must be | 1.3 |

| Row | $k = 24$: author s | here CPU s | $k = 25$: author s | here CPU s | pattern: author s | here CPU s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 319 | 109, `true` | 304 | 115, `true` | 267 | 120, `true` |
| 1 | 822 | not run | 738 | not run | 658 | not run |
| 2 | 613 | 468, `true` | 569 | 393, `true` | 786 | not run |
| 3 | 473 | 540, `true` | 473 | 476, `true` | 693 | not run |
| 4 | 463 | 538, `true` | 473 | 515, `true` | 623 | not run |
| 5 | 490 | 490, `true` | 490 | 492, `true` | 639 | not run |
| 6 | 511 | 437, `true` | 514 | 449, `true` | 680 | not run |
| 7 | 636 | not run | 722 | not run | 509 | 522, `true` |
| 8 | 823 | not run | 835 | not run | 622 | not run |
| 9 | 689 | not run | 698 | not run | 702 | not run |
| 10 | 706 | not run | 736 | not run | 740 | not run |
| 11 | 911 | not run | 678 | not run | 809 | not run |
| 12 | 901 | not run | 646 | not run | 764 | not run |
| 13 |  |  |  |  | 917 | not run |
| rows run | 2869 | 2582 in 6 | 2823 | 2439 in 6 | 776 | 642 in 2 |

Totals when this document was last changed, at 00:29 UTC on 24 December: 14 of 40
searches returned `true` in 5,664 CPU-seconds, for 6,468 s of the author’s log (ratio
0.876). 0 failed or were stopped.
No search process held more than 700 MB, the longest took under 20 minutes, and every
line of the log together cost 5,688 CPU-seconds.

**What remains.** 26 searches: `K24.Row1`, `K25.Row1`, `K27.Row1`, `K27.Row2`,
`K27.Row3`, `K27.Row4`, `K27.Row5`, `K27.Row6`, `K24.Row7`, `K25.Row7`, `K24.Row8`,
`K25.Row8`, `K27.Row8`, `K24.Row9`, `K25.Row9`, `K27.Row9`, `K24.Row10`, `K25.Row10`,
`K27.Row10`, `K24.Row11`, `K25.Row11`, `K27.Row11`, `K24.Row12`, `K25.Row12`,
`K27.Row12`, `K27.Row13`. By the author’s log they cost 19,174 s, about 5.3 core-hours;
at the ratio seen here, about 4.7 to 6.2. After them, `lake build SqCover.Main` and
`R1399Final.lean` take under a minute.

The replay continues after this document, one or two searches at a time on a shared
machine, inside the lane’s limit of 10 CPU-hours.
Its result is the [addendum](#addendum-2026-12-24-the-replay-of-all-54-evaluations) at
the end of this document, added by a separate pull request (branch
`claude/replay-1399-r1399b`). This sentence first said that the document would not be
changed again; the addendum was appended here instead, as the replay addenda of #1357
and #1373 were, and nothing else above it was changed.

## Findings

No finding is a defect of the proof.
They are ordered by weight for a decision on the claim.

**F1. The claim is consistent with `main` (verified here).** Stated in full in
[Comparison With the Record on `main`](#comparison-with-the-record-on-main).
At all 81 counts the standing side is $k$ and every registered bound is a lower bound
below $k$. The claim would settle $n = k^2 - 8$ for every $k \ge 24$; for the other
eight counts of each range it repeats T-442 and T-443.

**F2. The statement is the claimed one (verified here).** `Packs` equals the lane’s
blind predicate for every count and side, and `main` and `main_range` are equivalent to
the lane’s statements, in Lean, on the three standard axioms.
The natural-number subtraction hides nothing for $k \ge 24$.

**F3. From the 54 evaluations to the theorem, only the kernel is needed (verified
here).** The two conditional theorems type-check here and in `nanoda`; the lane’s own
conditional theorem reaches its blind statement from 54 hypotheses about arbitrary
tables.

**F4. The lower bound rests on 54 evaluations by compiled code (verified here as to
number and place).** Replayed here when this document was last changed, at 00:29 UTC on
24 December: the 14 tests and 14 of the 40 searches, all `true`, none failed.
Not run: 26 searches (7 of $k = 24$, 7 of $k = 25$, 12 of the pattern), priced at 19,174
s by the author’s log.
The kernel has not run the searches, and the source says so.
What that earns is the owner’s question 1.

**F5. Lemma 1 is sound where line densities make it delicate (verified by reading; the
Lean form verified here).** The double count is real (K10) and the proof avoids it by
enlarging the packing.

**F6. The certificates pass a clean-room check as far as it reaches (verified here).**
Exact masses, every upright square, and samples of tilted squares.
The limit is stated in
[What This Review Decided With Its Own Programs](#what-this-review-decided-with-its-own-programs):
tilted squares are covered at sample points only.

**F7. The region of the edge lemma agrees with the source’s own figures (verified here
at sample points).** Least ratio $2.9706 \cdot 10^{-3}$ against a proved
$1.64 \cdot 10^{-3}$.

**F8. Custody is clean (verified here).** 155 of 155 checksum lines; the certificate
copies are identical; the licence is MIT.

**F9. Disclosure.** The source says Claude Opus 5.6 chose the target, found the measures
and wrote every proof, program and text, and that no human has checked them line by
line. Its owner found one error in the earlier double-precision checkers (`PROOF.md`
6.4); the exact route and the Lean proof never contained it.
The reviewer is Claude Fable 5.2, of the same model family.
What this review did against a shared blind spot: it wrote the statement and the
certificate checker before reading the source’s, and it left the proof itself to Lean’s
kernel and to `nanoda`, which are neither.

**F10. This lane’s own slips, none of which changes a result.**

- Four of its restated tests first failed to compile for a missing import of
  `SqWall.PerCheck`. The failures are in the replay log with their cause; the corrected
  modules returned `true`.
- Its frozen sampler starts descents from the lowest sampled values.
  For the pattern those are all in the centre, where every square has measure exactly 1,
  so the descents said nothing about the walls.
  `r1399_wall.py` and `r1399_edge.py`, written after the freeze, cover what it missed.
- The Mathlib cache was fetched in part, as said above; a full fetch was started and
  stopped before any download.
- The plan expected that a full replay would not fit.
  The searches cost 1.57 CPU-hours here for 1.80 hours of the author’s log; the machine
  was shared, and the other lanes’ load held this one to a single stream for most of the
  time.
- A planted control for the C checker cost 10.5 CPU-minutes and was stopped without a
  result.

**F11. Both checkers at the pin are general in the side (added after the findings
freeze, at the coordinator’s request).** Each reads $K$ from a `FINITE` certificate, and
neither names 24, 25 or 8. The C checker accepted the certificate for $k = 24$ here in
19 CPU-minutes with output equal to the author’s log; its bounds were not audited here.
The Lean soundness theorem holds for an arbitrary table and is kernel-checked; another
side needs new data and search modules and new compiled evaluations.
Details are in
[The Checkers at the Pin](#the-checkers-at-the-pin-and-whether-they-are-general).

## Questions for the Author

Recorded for the coordinator; this lane posted nothing on the issue.

1. Would you add a short description of the two certificate formats (`FINITE` and
   `COVER`: the order of rows, which row is which line, the scale) to `PROOF.md`? This
   lane had to infer them from the data.
2. How were the times in `lean/build.log` taken?
   Here the three `Row0` searches took 0.34 to 0.45 of your recorded seconds and the
   other rows 0.69 to 1.16, on a processor of the same description, so the `Row0` times
   in your log seem to include something else.
3. Is a kernel-checked version of even one search row within reach, for instance with
   `decide +kernel` on a smaller start cell, to show the size of the gap between the
   compiled route and the kernel?
4. How should the credit read, given that the README names the idea of a measure of
   period 1 away from the walls as that of T-443?

## Open Questions for the Owner

This review decides none of these.

1. **The evidence class.** The theorem is formal modulo 54 evaluations by compiled code.
   Of these, 28 were replayed here and returned `true`; 26 searches were not, and a full
   replay would take about 5.3 more core-hours on a machine like this one.
   The kernel-checked part, the statement and the bridge to this project’s definition
   are verified here. What class and rung that earns for a new exact value at infinitely
   many counts is the owner’s to say.
   T-443, the nearest precedent, stands at `V3/C3` on a replay outside Lean.
2. **Whether a replay by a second machine is enough for `native_decide`, or whether an
   independent implementation is wanted.** The source has one in C with exact integers
   (`exact/verify_exact.c`; by `PROOF.md` 464 s on 2 cores, 424 s on 2 cores and 861 s
   on 4 cores for the three certificates, about 1.5 core-hours in all), by the same
   author and on the same certificates.
   This review ran it on the certificate for $k = 24$ only, in 19 CPU-minutes, and did
   not audit its bounds.
   A checker written here for tilted squares would be a new program of some weight.
3. **Credit.** The issue asks for “asa.jp”.
   The source says an AI model did all the work at the owner’s request, and that the
   idea of the periodic measure is that of T-443 (Vachharajani, after Karakuş and
   chelokot). Whether the entry reads “asa.jp”, “asa.jp, after Vachharajani”, or
   otherwise, and how the AI authorship is recorded.
4. **Novelty against Karakuş and Ryu.** The source’s own account (`PROOF.md`, section
   9): Karakuş proved in Lean that $s(k^2 - c) = k$ for all sufficiently large $k$ with
   $c$ growing like $k^{3/8}$, without an explicit threshold, and Ryu’s preprint (#414)
   would give $s(k^2 - 8) = k$ for $k \ge 6.4 \cdot 10^9$. The source claims the range
   $24 \le k < 6.4 \cdot 10^9$ as new.
   This review did not check either earlier result or search for others.
5. **What the entry covers.** Only $n = k^2 - 8$ is new against T-442 and T-443; inside
   the partition that is nine counts, 568 to 1016. Whether T-441, T-458 and T-462 are
   marked as surpassed at those counts for $k \ge 24$, and how the cases
   $10 \le k \le 23$ of T-458 are kept.
6. **What to ask the author**, if anything, from the list above.
7. **Whether a reviewer of another system is wanted** (F9).

## What Was Not Checked

- **26 of the 40 search evaluations**: `K24.Row1`, `K25.Row1`, `K27.Row1`, `K27.Row2`,
  `K27.Row3`, `K27.Row4`, `K27.Row5`, `K27.Row6`, `K24.Row7`, `K25.Row7`, `K24.Row8`,
  `K25.Row8`, `K27.Row8`, `K24.Row9`, `K25.Row9`, `K27.Row9`, `K24.Row10`, `K25.Row10`,
  `K27.Row10`, `K24.Row11`, `K25.Row11`, `K27.Row11`, `K24.Row12`, `K25.Row12`,
  `K27.Row12`, `K27.Row13`. For none of the three certificates is the set of searches
  complete here, so no case of the theorem was rebuilt as a whole.
- **Tilted squares by a rigorous method of this lane’s own.** Sampled only.
- **Issue #1405**, which cites this pin for another side.
- **The bounds of the exact C checker**, and its runs on the certificates for $k = 25$
  and for the pattern; the double-precision checkers and their logs;
  `exact/test_exact.py`. None is a premise of the Lean theorem.
  What was read and run of `exact/verify_exact.c` is in
  [The Checkers at the Pin](#the-checkers-at-the-pin-and-whether-they-are-general).
- **The Coq files** under `coq/`.
- **The hand proof of Lemma 2** line by line, and the rounding analysis of `PROOF.md`
  section 5.
- **The soundness proofs of the search**, line by line.
  They type-check here and in `nanoda`; what they say was read at the level of the
  statements named in this review.
- **The source’s second `nanoda` run**, on `main` with the 54 evaluation axioms
  permitted.
- **How the measures were found**, and the statement that no file of T-443 or T-458 was
  used.
- **Priority**: whether the result was published elsewhere was not searched.
- Mathlib, the Lean kernel, the Lean compiler and `nanoda` themselves.

## What I Ran

| Run | Result | CPU |
| --- | --- | ---: |
| `r1399_register.py`, before and after the merge of `main` | 81 counts, no contradiction | 2 s |
| Blobless clone, files written out of Git, `r1399_custody.py`, `r1399_words.py` | 155 of 155 lines; counts as in [The Trust Base](#the-trust-base) | under 1 min |
| Trial runs of `r1399_measure.py` before its freeze | as listed in the digest file | about 6 min |
| `r1399_measure.py`: masses, upright scans, controls | as in the tables above | about 1 min |
| `r1399_measure.py sample`, five runs | no square below 1 | 4.0 min |
| `r1399_wall.py`, three runs; `r1399_edge.py`, two runs | no square below 1; least ratio $2.97 \cdot 10^{-3}$ | 7.3 min |
| Toolchain install, cache fetch for 14 modules and unpacking; `R1399Reference` under Lean 4.36.0 | 2,745 cache files | about 3 min |
| Lean: `SqCover.Theorem`, `SqCover.LargeTheorem`, 49 modules | built, no warning | 6.8 min |
| Lean: `R1399Bridge`, `R1399Conditional`, `R1399Controls`; `R1399Reject` | type-check, reports as stated; refused | 0.5 min |
| `leanexport` and `nanoda_bin`, with the refused control | 39,035 declarations, no error | 1.2 min |
| Lean: the 14 tests, two planted false ones, four first attempts without the import | as in [The Replay](#the-replay) | 0.4 min |
| Lean: 14 searches | all `true` | 1.57 h |
| C: `exact/verify_exact.c` compiled here, on the certificate for $k = 24$; a planted control, stopped | `PROVED`, output equal to the author’s log; the control showed nothing | 19.1 min; 10.5 min |
| `packing-validate --edit`, twice | 71 of 71 steps | 20 min each |

Python 3.14.7, standard library only, for the checkers; the readers of source files run
under `python3 -I`. The lane had used about 4.1 CPU-hours of its 10 when this document
was last changed; the replay that continues after it is accounted in its addendum.
No single computation came near the 60-minute limit, and no process held more than 2 GB.

## Comparison With Earlier Reviews

**Beside the review of #1375** (Vachharajani, $s(38)$ and the $k^2 - 7$ family in Lean),
of the same day. There the exact value rests on 12,031 compiled evaluations priced at
about 2,950 core-hours, and none was replayed.
Here there are 54, priced at 7.1 core-hours, and 28 were replayed.

**Beside the review of #1357** (FFMeat, $s(28)$ in Lean).
By its account that proof rests on 27 compiled evaluations, of which that lane
recomputed 9. The owner’s question about `native_decide` is the same in all three.

**Against the reviews of #1306 and #1331** (the $k^2 - 6$ and $k^2 - 7$ families).
The first was a Lean proof closed by `decide +kernel`, so its trust base was the kernel
alone. The second was replayed in full outside Lean and is registered at `V3/C3`. The
method here is of the same kind, a measure with every unit square at least 1. The
difference is that this measure has line densities and is exactly tight along the walls,
which is why the proof needs the enlargement in Lemma 1 and an edge lemma, and why a
sample cannot decide the region along the walls.

**Against the reviews of #1352 and #1379** (T-458 and T-462). Those established strict
lower bounds for the same family and left open whether the side can be below $k$. This
claim answers that for $k \ge 24$ and leaves $10 \le k \le 23$ where they put it.

## Relation to the Import

Nothing is registered and no record is edited.
The issue’s intake row is entered by a separate triage lane.
Under
[OR-18](../../../operating-rules.md#or-18-keep-bulk-data-out-of-git-and-never-bind-code-or-verdicts-to-a-git-commit-or-blob)
the packet keeps this lane’s programs and receipts and none of the source’s files, apart
from two short diffs.
[The packet’s README](../../../packing/resources/web/asa-1399-review-2026-12-23/README.md)
gives the steps to repeat each check and the timings seen here.
The owner questions are with bead `think-v1dc`.

## Addendum, 2026-12-24: The Replay of All 54 Evaluations

The lane that wrote this review (`lane-r1399`, bead `think-v1dc`) kept its build tree
and let the replay run on after the review was merged, at the coordinator’s direction
and inside the lane’s limit of 10 CPU-hours.
It was the same lane, so it was not blind to the review.
It adds no registry record, assigns no rung and decides no owner question.
Receipts:
[`replay-1399-2026-12-24/`](../../../packing/resources/web/asa-1399-review-2026-12-23/replay-1399-2026-12-24/README.md)
in the packet.

### What Was Replayed

**All 54 evaluations returned `true` here.
None failed and none was stopped.
`SqCover.main` and `SqCover.main_range` were then built here from them.**

| Evaluations | Count | `true` here | Failed | Stopped | Not run | CPU s here | Author’s log, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Searches for $k = 24$ | 13 | 13 | 0 | 0 | 0 | 6,468 | 8,357 |
| Searches for $k = 25$ | 13 | 13 | 0 | 0 | 0 | 6,599 | 7,876 |
| Searches for the pattern, every $k \ge 26$ | 14 | 14 | 0 | 0 | 0 | 6,750 | 9,409 |
| Tests that are not searches | 14 | 14 | 0 | 0 | 0 | 17 | not timed alone |
| All | 54 | 54 | 0 | 0 | 0 | 19,834 | 25,642 for the searches |

- Each search is one Lake build of one module of the source from the pin `c393827610a7`,
  unmodified, on one pinned core, with an empty environment and no network, under a
  limit of 60 minutes.
  A build that succeeds means the compiled search returned `true`; the review’s two
  planted false statements show that a false one fails.
- The build tree’s Lean files equal the files at the pin.
  The one difference is the library entry for the lane’s own modules in `lakefile.toml`,
  which the packet records as `programs/lakefile-addition.diff`.
- The 14 tests that are not searches were evaluated twice: by the review, restated
  character for character in the lane’s own modules, and here again inside the source’s
  own `Main24`, `Main25` and `Main27` when `SqCover.Main` was built.

### Every Search, With the Author’s Seconds

The author’s seconds are those of `lean/build.log` at the pin, measured by the author on
“one core of an Intel Xeon at 2.1 GHz”.
The machine here has four such cores and was shared with other lanes throughout.

| Row | $k = 24$: author s | here CPU s | $k = 25$: author s | here CPU s | pattern: author s | here CPU s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 319 | 109, `true` | 304 | 115, `true` | 267 | 120, `true` |
| 1 | 822 | 303, `true` | 738 | 287, `true` | 658 | 344, `true` |
| 2 | 613 | 468, `true` | 569 | 393, `true` | 786 | 341, `true` |
| 3 | 473 | 540, `true` | 473 | 476, `true` | 693 | 444, `true` |
| 4 | 463 | 538, `true` | 473 | 515, `true` | 623 | 483, `true` |
| 5 | 490 | 490, `true` | 490 | 492, `true` | 639 | 529, `true` |
| 6 | 511 | 437, `true` | 514 | 449, `true` | 680 | 515, `true` |
| 7 | 636 | 601, `true` | 722 | 573, `true` | 509 | 522, `true` |
| 8 | 823 | 579, `true` | 835 | 600, `true` | 622 | 540, `true` |
| 9 | 689 | 666, `true` | 698 | 614, `true` | 702 | 534, `true` |
| 10 | 706 | 528, `true` | 736 | 760, `true` | 740 | 588, `true` |
| 11 | 911 | 595, `true` | 678 | 686, `true` | 809 | 581, `true` |
| 12 | 901 | 616, `true` | 646 | 640, `true` | 764 | 634, `true` |
| 13 |  |  |  |  | 917 | 575, `true` |
| all rows | 8357 | 6468 | 7876 | 6599 | 9409 | 6750 |

- **Each of the 40 searches ran once.** The 14 of the review’s head finished between
  22:34 UTC on 23 December and 00:29 UTC on 24 December, the other 26 between 00:33 and
  03:12 UTC, one at a time while the load of the other lanes was 2 or more and two at a
  time below that.
- **Two searches were paused by the lane and continued in the same process**: `K25.Row5`
  for about 11 minutes during a run of the validation gate, and `K27.Row7` for about 35
  minutes while the C checker of the review’s checker section ran.
  Both returned `true`. No search was killed, restarted or run a second time.
- **The searches took 0.77 of the author’s seconds in all**, from 0.34 (`K24.Row0`) to
  1.16 (`K24.Row4`). Eight of the 40 took longer here than in the author’s log.
  Rows 0 and 1 of the three certificates took 0.34 to 0.52 of the author’s time; this
  addendum did not look for the reason.
- The longest search used 760 CPU-seconds (`K25.Row10`), under the rule of 60 minutes
  for one computation, and no process held more than 672 MB.

### The Theorem as Built Here

After the last search, three steps ran in the same tree, in 18 CPU-seconds together:

| Step | Result |
| --- | --- |
| `lake build SqCover.Main` | built: `Main24`, `Main25`, `Main27` and `Main`, from the 40 search modules compiled here; no error, no warning |
| `lake build R1399Final` | built: the lane’s module that turns `SqCover.main` and `SqCover.main_range` into the review’s blind statement |
| `lake env lean Axioms.lean`, the source’s own axiom report | exit 0; its 239 lines equal the source’s `lean/axioms.txt` line for line |

`#print axioms` in `R1399Final.lean` gives the same set for `SqCover.main`,
`SqCover.main_range` and the lane’s `R1399.claim`, `R1399.claimRange`, `R1399.claimCore`
and `R1399.first`: `propext`, `Classical.choice`, `Quot.sound`, and 54 distinct axioms
made by `native_decide`, one for each evaluation.
No other axiom. `R1399.claim` is the statement this lane wrote before the source was
cloned: $s(k^2 - 8) = k$ for every $k \ge 24$, in this project’s definition of $s$, by
the bridge that the review checked on the three standard axioms.

### What the Replay Is Evidence Of

- **The review’s finding F4 now reads: all 54 replayed.** A second machine compiled the
  same Lean sources with the same toolchain and computed the same 54 Booleans.
  The first bullet of [What Was Not Checked](#what-was-not-checked) and the counts in
  owner question 1 are superseded by this addendum; nothing else in the review changes.
- **Each of the 54 is still an axiom to Lean’s kernel.** A replay does not remove the
  trust in the compiler and in the `native_decide` mechanism that F4 describes.
  What it rules out is that the author’s log reports results that the pinned sources do
  not produce.
- **It is a replay, not a second method.** The searches are the source’s code.
  The independent evidence in this review remains what the review had: the
  kernel-checked soundness theorem, the second checker `nanoda`, the lane’s clean-room
  checks of the three certificates (exact mass, upright squares in full, tilted squares
  by sample), and one run of the source’s C checker.
- The audit of that C checker, which this review did not do, is the subject of the
  review of #1405,
  [review-2026-12-24-tessera-1405-s521-exact.md](review-2026-12-24-tessera-1405-s521-exact.md).
  This addendum neither repeats nor checks it.

### Cost and Departures

- **The lane used about 8.5 of its 10 CPU-hours.** The replay log holds 19,842
  CPU-seconds (5.5 hours): 19,817 for the 40 searches and 25 for the tests, the planted
  statements and four first attempts that lacked an import (F10). The rest is the
  review’s own programs and builds (about 1.2 hours), the C checker and its control
  (0.5), and four runs of the validation gate (about 1.3).
- The review’s scheduler allowed a third stream when the machine was idle.
  From 00:04 UTC it allowed two at most, at the coordinator’s direction, and a row was
  started only if the log’s CPU-seconds plus the author’s price of the rows in flight
  stayed under the cap.
  The third stream never ran.
- The scheduler was started four times; no restart touched a search in flight.
- `leanchecker` and a second kernel over the theorem with its 54 evaluation axioms were
  not run: `nanoda` checked the two conditional theorems only, as in the review.
- The build tree, the toolchain and the copy of the source were removed after this
  addendum; the packet keeps the lane’s programs and receipts and none of the source’s
  files.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
