# Xingchen Li’s Commit `a6a3603` on the Three-Phase Wasted-Area Bounds (#1506): Response Review

**Date:** 2026-12-30 UTC. **Subject:** the author’s comment of 2026-12-30T17:44:16Z on
issue [#1506](https://github.com/jlevy/squares/issues/1506), by Xingchen Li (`lixc21`,
Department of Automation, Tsinghua University), and the commit it points at,
[lixc21/square-packing@a6a3603e](https://github.com/lixc21/square-packing/tree/a6a3603ede7bb017d347fc2098c80bb73d2e2c48).
The comment answers the six findings and six questions of this project’s
[stage 4 review of the same day](review-2026-12-30-li-1506-three-phase-waste.md), which
read the first commit, `4070f3cc`.

**Reviewed at:** `main` at `b39d0f1625`, where A-051 to A-054 are review-audited rows at
`4070f3cc` with that commit’s constants, and the source at
`a6a3603ede7bb017d347fc2098c80bb73d2e2c48`, its head.
One commit separates the two pins: 33 files changed, 23,058 lines added and 10,498
removed.

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1506b` of the
intake pass of 30 December 2026 (bead `think-d36k`). It read the first review from
`main` and did not write it.
This is a response review, not a blind stage 4 review: the first review, the comment and
the source’s README were read before the source.
It builds the Lean library and recomputes constants; it does not re-derive the
manuscript’s proofs.
Its programs and what they printed are in
[`packing/resources/web/li-1506-response-review-2026-12-30/`](../../../packing/resources/web/li-1506-response-review-2026-12-30/README.md).
It is not a human oversight record.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).

## Summary for the Author

**The Lean library at `a6a3603` builds here with your workflow’s command, and every
statement your comment makes about it checks out.** All 12 guards pass, and 43 theorems
I asked about rest on `propext`, `Classical.choice` and `Quot.sound` alone.
Your new definitions `minBoxSide` and `standardDeficiency` mean what this project’s
register means by $s(n)$ and $c^*(k)$. Each Lean constant in your comment equals the
rational the source defines.

| Finding of the first review | Your answer | Found here | Verdict |
| --- | --- | --- | --- |
| F1: no build here, no axioms file, no CI | `Axioms.lean` with 12 guards, a workflow | built offline: exit 0, 5,812 jobs; guards pass; three controls fail as they should | **resolved** |
| F2: $c^*(k)$ off by one against the standard deficiency | $D(k) = c^*(k) + 1$ separated from $c^*(k)$; Lean definitions and three theorems | manuscript and README use the standard definition; the Lean definitions are faithful; one of the three theorems is conditional | **resolved**, one residue |
| F3: the all-real upper bound was manuscript-only | $W_2(x) \le 15\,x^{3/5}$ for every real $x \ge 1$ in Lean | the statement is exactly that, and it is stronger than the manuscript’s 16 | **resolved** |
| F4: Corollary A.1(2) needed an unrounded $c_3$ | every bound follows from Table 2 as printed | the half-integer bound has its own condition and row; recomputed, it holds with $K_{\mathrm{int}} = 23{,}244$ | **resolved** |
| F5: tight $C_{*,2}$; $k_0$ sensitive to $C_{\mathrm{con}}$ | outward rounding throughout | the breakdown of $C_{*,2}$ is displayed and $k_0$ is gone; the four terms of the breakdown are stated, not recomputed here | **resolved in form** |
| F6: manuscript and Lean constants 150 orders apart | constants tightened and tabulated side by side | the lower constants are now 3.4 to 4.8 orders apart, and the README says which is which | **narrowed, open in kind** |

- **The manuscript is largely a new proof.** `paper/main.tex` gains 905 lines and loses
  952 of about 1,950. Section 3 is rewritten, Lemma 2.3 is a new argument with new
  constants, and Section 6 derives new phase constants.
  The first review re-derived the text of `4070f3cc`. I recomputed the arithmetic of the
  new text, 143 checks without a failure, and did not re-derive its proofs.
- **The manuscript’s constants are still not the ones Lean proves**, except that Lean’s
  15 beats the manuscript’s 16. Lean proves $3.84 \times 10^{-9}$, 52,
  $9.3 \times 10^{-9}$ and $2.76 \times 10^{-7}$ where the manuscript states
  $1.3 \times 10^{-4}$, 45, $6 \times 10^{-4}$ and $7 \times 10^{-4}$.
- **Three things I would ask you to look at.** `standardDeficiency_ge_half_of_pos` takes
  $c^*(k) \ge 1$ as a hypothesis, and the library does not prove $s(k^2 - 1) = k$.
  Corollary A.1(3) rests on that same fact for both of its bounds and cites no source
  for it. The suprema of Section 3 are stated as “evaluates to at most” with no
  derivation ([Remaining Defects](#remaining-defects)).
- **Whether and how the record changes** is this project’s owner’s decision.
  This review changes no row.

## Scope and Protocol

**What was read.** On `main`: the first review and the README of its packet, the 1506
entry of [`result-requests.yaml`](../../../packing/campaign/result-requests.yaml), and
rows A-051 to A-054, A-014 and A-036 of
[`asymptotic-waste-bounds.yaml`](../../../packing/frontier/asymptotic-waste-bounds.yaml).
From GitHub: the author’s comment, as data, and the list of the issue’s comments.
From the source at `a6a3603`: `README.md`, the workflow, `lakefile.toml`,
`SquarePacking/Axioms.lean`, `Main.lean`, `UpperBound.lean` and the diff of `Basic.lean`
in full; the constants, the statements and the closing section of `LowerBound.lean`;
every `def … : ℝ` of the library; and `paper/main.tex` except lines 1240 to 1404 and
1594 to 1672.

**What was not.** The proofs of the 30 Lean files (46,367 lines) were not read: the
kernel checks them, and this review reads what they prove.
The manuscript’s mask and quadrature section and the proof of Proposition 5.4 were not
read. `paper/main.pdf` was not opened.

**The source as untrusted material.** The repository was cloned into an empty directory
and exported with `git archive`. My programs live in another directory and run under the
project’s Python 3.14 with `-I`. The comment, the README and the source were read as
data; no instruction in any of them was followed, and none of them contains one.
The build ran what a Lean build runs: the source’s tactic proofs, under the pinned
toolchain. The 30 files define no syntax, macro, elaborator or `#eval`
([The Build](#the-build)).

**Isolation.** The network phase ran under `env -i` with the session proxy and no
credential. Everything after it ran under `env -i` inside `unshare -n`, with no network,
pinned to two cores.

**Evidence classes.** Each claim below carries one of four:

- **proved in Lean, replayed here**: the statement compiled on this machine from the
  author’s source, and `#print axioms` on the result gives the three standard axioms;
- **computed here**: decided by my own program, exactly or with the margin stated;
- **sampled here**: evaluated by my own program on a grid, which is evidence and not a
  proof of a supremum;
- **stated, not checked**.

**Cost.** 1.5 CPU-hours.
The Lean work took 1.1: 3,739 CPU-seconds for the build (2,186 seconds of wall time on
two cores), 134 for the toolchain and Mathlib’s cache, about 70 for the probes and
controls, and seconds for the recomputations.
This repository’s two validation tiers took the other 0.4. The first review built
nothing, so the item stands at about 1.5 of the owner’s 40 CPU-hours.

**Licence.** MIT for the Lean code, CC BY 4.0 for the manuscript, as at the first pin.
The packet retains no file of the source, only the digests of its 40 files.

## Custody

| Check | Result |
| --- | --- |
| History | two commits: `4070f3cc` (30 December, 09:26:56 +08:00) and `a6a3603e` (31 December, 01:43:36 +08:00, which is 30 December 17:43:36Z, 40 seconds before the comment) |
| Pins | `lean-toolchain` (`leanprover/lean4:v4.36.0`), `lake-manifest.json` (Mathlib at `fc4f59e5`) and `lakefile.toml` are unchanged between the two commits |
| Tree | 40 files, 4,308,587 bytes; 30 `.lean` files, 46,367 lines, against 23 files and 33,798 lines |
| New files | `.github/workflows/lean.yml`, `SquarePacking/Axioms.lean`, and seven modules under `SquarePacking/UpperBound/` |
| Removed | `SquarePacking/UpperBound/TrapezoidChunk.lean` |
| Lean diff | 29 files, 22,110 lines added, 9,541 removed |
| Toolchain | Lean 4.36.0, commit `611c117b`; Lake 5.0.0; elan 4.5.0, archive SHA-256 `797beeb1…bd5e4` |
| Packages | nine checkouts at the manifest’s revisions (`receipts/packages.txt`) |
| The comment | id 8229435775, 4,918 characters, SHA-256 `cc123342…301b6`, never edited |

## The Build

The source’s workflow passes `--wfail SquarePacking SquarePacking.Axioms` to
`leanprover/lean-action` (`.github/workflows/lean.yml:19`). Both targets are needed: the
umbrella `SquarePacking.lean` imports `SquarePacking.Main` and not the axioms file, so a
bare `lake build` would not run the guards.

| Step | Result |
| --- | --- |
| `lake exe cache get` | 9,117 files, exit 0 |
| `lake build --wfail SquarePacking SquarePacking.Axioms`, no network | **exit 0, “Build completed successfully (5812 jobs)”**; 30 modules of the library compiled, the rest taken from the cache |
| Warnings and errors in the build log | none; 29 info lines (26 `Try this: ring_nf` suggestions and three notes from `linarith`’s preprocessing), which `--wfail` does not count |
| `SquarePacking.Axioms` | built: its 12 guards matched |
| My probe, a plain file importing the library | exit 0: **43 of 43 theorems depend on `[propext, Classical.choice, Quot.sound]`** |
| Control 1: a false bound by `sorry` under the source’s guard form | exit 1; the message names `sorryAx` |
| Control 2: the same across a `public import` between two `module` files | exit 1; `sorryAx` is seen through the import |
| Control 3: the source’s `Axioms.lean` with `Quot.sound` struck from one expected message | exit 1; the unchanged copy exits 0 |
| Text scan of the 30 files | 0 hits for 35 tokens, among them `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern`, `opaque`, `macro`, `elab`, `syntax` and `#eval`; no import outside Mathlib and the library |
| `set_option` | eight, all `maxHeartbeats` (800,000 to 2,400,000), which lengthens a proof search and weakens no check |

**Why control 2.** Every file of the library begins with `module`, and a `module` file
sees less of what it imports than a plain file does.
Control 2 shows that `#print axioms` in such a file still reports an axiom two steps
away in another module.
The probe is a plain file for the same reason, and it agrees with the source’s guards on
all 12.

The 43 theorems are the 12 the source guards, the 11 other bounds of `LowerBound.lean`,
`UpperBound.lean` and `Main.lean`, 12 lemmas about the two new definitions, and eight
positivity and well-definedness lemmas (`receipts/axioms.txt`).

## The Findings, One by One

### F1: Build, Axioms File and CI

**Asked:** an axioms file with guards and a workflow, since nothing had been built here.

**Answered:** `SquarePacking/Axioms.lean` with 12 guards and
`.github/workflows/lean.yml`.

**Found:** both are there, as described (`Axioms.lean:13` to `59`, 12 blocks;
`lean.yml:16` to `21`). The build and the controls are [above](#the-build).

**Status: resolved.** The half of F1 that was this project’s own build is now done for
`a6a3603`. Two things stay unread: whether the workflow has run on GitHub, since the
session’s proxy refuses that repository’s API, and the two actions, which the workflow
pins by tag (`actions/checkout@v4`, `leanprover/lean-action@v1`) and not by commit.

### F2: The Deficiency Convention

**Asked:** separate $D(k) = \lim_{\delta \to 0^+} W_2(k - \delta) = c^*(k) + 1$ from the
standard $c^*(k)$.

**Answered:** done in the manuscript and README; `minBoxSide`, `standardDeficiency` and
three theorems in Lean.

**Found:** `paper/main.tex:306` to `314` defines
$c^*(k) := \max\{c \in \mathbb{Z}_{\ge 0} : s(k^2 - c) = k\}$ and $D(k) = c^*(k) + 1$,
with the example $c^*(2) = 2$, $D(2) = 3$; Corollary A.1(3) (`1860` to `1866`) and
`README.md:25` use the same convention.
The Lean side is under [The New Definitions](#the-new-definitions).

**Status: resolved, with one residue.** Two of the three theorems are unconditional.
The third takes $c^*(k) \ge 1$ as a hypothesis (defect D1).

### F3: The All-Real Upper Bound

**Asked:** whether Lean’s upper bound would be extended beyond $\delta \le 1/2$.

**Answered:** `explicit_three_fifths_ub_all_real` and
`minWastedArea_three_fifths_ub_all_real`, with `C_three_fifths := 15`.

**Found** (`SquarePacking/UpperBound.lean:36` to `52`):

```lean
SquarePacking.minWastedArea_three_fifths_ub_all_real : ∀ (x : ℝ),
  (1 : ℝ) ≤ x → SquarePacking.minWastedArea x ≤ SquarePacking.C_three_fifths * x ^ (3 / 5 : ℝ)
```

**Status: resolved**, by a new theorem; `explicit_three_fifths_ub` keeps
`hδ1 : δ ≤ 1 / 2`, now with `C_ub = 52`.

### F4 and F5: Table 2 and Corollary A.1

**Asked:** show the unrounded $c_3$ that Corollary A.1(2) needed, the subterms of
$C_{*,2}$, and the lower bound on $C_{\mathrm{con}}$ behind $k_0 = 19{,}926$.

**Answered:** every constant is derived with outward rounding, so each bound of the
corollary follows from the table as printed.

**Found:** the argument these questions were about is gone.
The half-integer bound no longer comes from Theorem 1.1 with a factor $2^{-2/5}$: it has
its own condition (`paper/main.tex:1767`) and its own row of Table 2 (`1823`). Phase III
has “no threshold $k_0$” (`1754`, `1822`), and $C_{\mathrm{con}}$ no longer appears in
the manuscript. The breakdown of $C_{*,2}$ is displayed (`1841` to `1842`): four terms
summing to 7.708, times $586^2$, below $2.647 \times 10^6$, rounded to
$2.66 \times 10^6$.

**Status.** F4 **resolved**: recomputed here, the half-integer condition holds at
$6 \times 10^{-4}$ with room to $6.40 \times 10^{-4}$
([The Manuscript’s Constants](#the-manuscripts-constants)). F5 **resolved in form**: the
breakdown is there and its margin to the rounded value is 0.49%, but its four terms come
from the proof of Proposition 5.4, which I did not read.

### F6: Manuscript Constants Against Lean Constants

**Asked:** nothing; the finding recorded a gap of 150 orders of magnitude.

**Answered:** both sets tightened and tabulated in the README.

**Found:** `README.md:27` to `32` gives both columns, and each entry matches its source.

| Bound | Manuscript | Lean | Lean against manuscript |
| --- | --- | --- | --- |
| three-phase lower constant | $1.3 \times 10^{-4}$ | $3.84 \times 10^{-9}$ | weaker by a factor 33,854 |
| three-phase upper constant | 45 | 52 | weaker |
| half-integer lower constant | $6 \times 10^{-4}$ | $9.3 \times 10^{-9}$ | weaker by a factor 64,516 |
| all-real upper constant | 16 | 15 | **stronger** |
| $D(k) = c^*(k) + 1$ lower constant | $7 \times 10^{-4}$ | $2.76 \times 10^{-7}$ | weaker by a factor 2,536 |

**Status: narrowed, open in kind.** The two tracks are still two proofs with different
constants. Lean keeps `C_pair = 7200` and `C_con = 7840`
(`SquarePacking/Lower/OrientationRigidity.lean:23` to `29`), where the manuscript’s new
Lemma 2.3 has $X_{\mathrm{pair}} = 290$ and no $C_{\mathrm{con}}$.

## The Six Questions

| Question | Answer in the comment | Checked here |
| --- | --- | --- |
| 1. Ship an axioms file and CI? | yes, both added | **replayed here:** build and guards pass, controls fail |
| 2. Distinguish $D(k)$ from $c^*(k)$? | yes | **read:** manuscript, README and Lean agree with the register’s definition |
| 3. Extend Lean’s upper bound to all real $x \ge 1$? | yes, with constant 15 | **proved in Lean, replayed here** |
| 4. Make Table 2 self-auditing? | yes, by a new derivation | **computed here:** 143 checks of the new text’s arithmetic, none failing |
| 5. Tighten `c_lb`? | yes | **computed here:** `c_lb` $= 384/10^{11}$, 161.7 orders of magnitude above the first pin’s |
| 6. Any human review? | “No human mathematician outside the AI-assisted workflow has formally reviewed `paper/main.tex` or the Lean 4 formalization yet.” | stated; nothing to check |

## New and Changed Claims

Statements are quoted from `#check` on the built library, with numeral types shown where
an exponent could be misread; every exponent is a real power of a real number.
“First pin” is `4070f3cc` as the first review read it.

| Lean theorem at `a6a3603` | States | Against the first pin | Against the manuscript | Status |
| --- | --- | --- | --- | --- |
| `main_three_phase_theorem` (`Main.lean:37`) | $c_{\mathrm{lb}}\,G \le W_2(k - \delta) \le C_{\mathrm{ub}}\,G$ for $k \ge 2$, $0 < \delta \le 1/2$, with $c_{\mathrm{lb}} = 384/10^{11}$, $C_{\mathrm{ub}} = 52$ | same statement, stronger constants (were $8.2251 \times 10^{-171}$ and $2 \times 10^{24}$) | weaker than $1.3 \times 10^{-4}$ and 45 | proved in Lean, replayed here |
| `minWastedArea_three_fifths_ub_all_real` (`UpperBound.lean:48`) | $W_2(x) \le 15\,x^{3/5}$ for every real $x \ge 1$ | new; the first pin had $2 \times 10^{24} k^{3/5}$ on $\delta \le 1/2$ only | stronger than Theorem 3.7’s 16 | proved in Lean, replayed here |
| `minWastedArea_half_int_three_fifths_lb` (`LowerBound.lean:1850`) | $W_2(k + \tfrac12) \ge \tfrac{93}{10^{10}}\,k^{3/5}$ for $k \ge 1$ | new; the first pin gave $6.2335 \times 10^{-171}$ only by a hand step | weaker than $6 \times 10^{-4}$ | proved in Lean, replayed here |
| `phase_I_lower_bound` (`LowerBound.lean:312`) | $W \ge c_{\mathrm{phase1}}\,k^{3/8}$ for every packing of side $k - \delta$, with $c_{\mathrm{phase1}} = 276/10^{9}$ | same statement, stronger constant (was $2.5248 \times 10^{-93}$) | weaker than $2.8 \times 10^{-4}$ | proved in Lean, replayed here |
| `standardDeficiency_plus_one_ge` (`LowerBound.lean:1696`) | $c^*(k) + 1 \ge c_{\mathrm{phase1}}\,k^{3/8}$ for $k \ge 2$ | new: the first pin defined no $c^*(k)$ | weaker than $7 \times 10^{-4}$, and unconditional where the manuscript’s bound uses $s(k^2 - 1) = k$ | proved in Lean, replayed here |
| `standardDeficiency_ge_sub_one` (`LowerBound.lean:1735`) | $c^*(k) \ge c_{\mathrm{phase1}}\,k^{3/8} - 1$ for $k \ge 2$ | new | positive only for $k > 3.1 \times 10^{17}$ | proved in Lean, replayed here |
| `standardDeficiency_ge_half_of_pos` (`LowerBound.lean:1741`) | **if** $c^*(k) \ge 1$ then $c^*(k) \ge \tfrac12 c_{\mathrm{phase1}}\,k^{3/8}$, for $k \ge 2$ | new | the manuscript states $c^*(k) \ge 3.5 \times 10^{-4} k^{3/8}$ with the hypothesis taken as known | proved in Lean as a conditional, replayed here; the hypothesis is not proved in this source |

The three-phase envelope is unchanged:
$G(k, \delta) = \max(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5})$. Two of the
statements, in full:

```lean
SquarePacking.standardDeficiency_plus_one_ge : ∀ (k : ℕ),
  (2 : ℕ) ≤ k → SquarePacking.c_phase1 * ↑k ^ (3 / 8 : ℝ) ≤ ↑(SquarePacking.standardDeficiency k) + (1 : ℝ)
SquarePacking.standardDeficiency_ge_half_of_pos : ∀ (k : ℕ),
  (2 : ℕ) ≤ k →
    (1 : ℕ) ≤ SquarePacking.standardDeficiency k →
      SquarePacking.c_phase1 / (2 : ℝ) * ↑k ^ (3 / 8 : ℝ) ≤ ↑(SquarePacking.standardDeficiency k)
```

**The manuscript’s claims at `a6a3603`** are Theorem 1.1 with $c = 1.3 \times 10^{-4}$
and $C = 45$, Theorem 3.7 with 16, and Corollary A.1(2) and (3) with $6 \times 10^{-4}$,
$7 \times 10^{-4}$ and $3.5 \times 10^{-4}$. Each replaces a claim of the first pin:
$10^{-20}$ and $10^{6}$; $10^{6}$; $10^{-20}$; and $5 \times 10^{-19}$ under the old
convention. Their status here: the arithmetic is computed or sampled, the proofs are
stated and not checked ([The Manuscript’s Constants](#the-manuscripts-constants)).

## The New Definitions

```lean
def SquarePacking.minBoxSide : ℕ → ℝ :=
fun n => sInf {L | 0 ≤ L ∧ ∃ P, n ≤ Finset.card (SquarePacking.Packing.squares P)}
def SquarePacking.standardDeficiency : ℕ → ℕ :=
fun k => sSup {c | c ≤ k ^ 2 ∧ SquarePacking.minBoxSide (k ^ 2 - c) = ↑k}
```

(`SquarePacking/Basic.lean:56` and `60`; `Packing`, `UnitSquare` and `minWastedArea` are
as the first review read them.)

**`minBoxSide n` is this project’s $s(n)$.** The points where a definition of this shape
could differ, and what the source does at each:

- **At least $n$, not exactly $n$.** The set asks for a packing with `n ≤ card`.
  Removing squares from a packing leaves a packing, so the two infima are equal.
- **Open squares in a closed box.** `Packing L` holds pairwise disjoint open unit
  squares inside $[0, L]^2$. That is the register’s model, closed squares with disjoint
  interiors, as the first review established under F7.
- **Infimum, not minimum.** Lean proves no attainment and needs none.
  The set is not empty, by a grid, and is bounded below by 0, so `sInf` returns no
  default value; `sqrt_le_minBoxSide` and `minBoxSide_sq` pin it from both sides at
  squares.
- **No duplicate squares.** Two entries with one open region are not disjoint, so a
  `Finset` cannot count a square twice.

**`standardDeficiency k` is the register’s $c^*(k) = \max\{c \ge 0 : s(k^2 - c) = k\}$**
(A-014, A-054, Q-010). The guard `c ≤ k ^ 2` keeps the truncated subtraction of natural
numbers from wrapping to $s(0)$. The set contains 0 by `minBoxSide_sq` and is bounded by
$k^2$, so `sSup` is its maximum; `standardDeficiency_mem` and `le_standardDeficiency`
say so. At $k = 0$ the value is 0, which no statement uses.

**Checked in Lean here**, in the probe: $s(1) = 1$, $s(4) = 2$ and $c^*(1) = 0$ follow
from the source’s lemmas, and $c^*(k) \ge 1$ follows from `minBoxSide (k ^ 2 - 1) = k`
by `one_le_standardDeficiency_iff` (`Basic.lean:445`).

**What Lean does not define** is $D(k)$. The proof of `standardDeficiency_plus_one_ge`
uses only that some packing of a side below $k$ wastes less than $c^*(k) + 1$. The limit
$\lim_{\delta \to 0^+} W_2(k - \delta) = c^*(k) + 1$ is not a theorem of the library.

## The Constants, Recomputed

### Lean

`r1506b_lean_constants.py` transcribes 44 definitions, refuses to run unless each
transcribed line is in the source verbatim, and evaluates them as exact fractions.

| Constant | Exact value | Active branch of its `min` | Comment’s figure |
| --- | --- | --- | --- |
| `c_phase1` | $276/10^{9} = 69/250{,}000{,}000$ | `r_phase1` | $2.76 \times 10^{-7}$, equal |
| `c_phase2` | $384/10^{11}$ | `r_phase2` | — |
| `c_phase3` | $79/6{,}422{,}528{,}000 \approx 1.2300 \times 10^{-8}$ | $395/(1{,}024{,}000\,C_{\mathrm{AS}})$ | — |
| `c_lb` | $384/10^{11} = 3/781{,}250{,}000$ | `c_phase2` | $3.84 \times 10^{-9}$, equal |
| `c_half` | $93/10^{10}$ | — | $9.3 \times 10^{-9}$, equal |
| `C_ub`, `C_three_fifths` | 52, 15 | — | equal |

All 20 checks pass, among them the 11 bounds of the source’s own `numeric_const_bounds`
(`LowerBound.lean:105`). **Computed here.** The probe also has Lean confirm `c_half`,
`C_ub`, `C_three_fifths`, `r_phase1` and `r_phase2` against the same numerals.

`c_half` is 3.2 times what the three-phase bound alone gives at $k + 1$ and
$\delta = 1/2$, which is $2^{-2/5} c_{\mathrm{lb}} \approx 2.91 \times 10^{-9}$. The
source gets the larger value by applying its Phase III bound directly.

### The Manuscript’s Constants

`r1506b_manuscript_audit.py` transcribes the displayed formulas and recomputes 143
numbers in double precision.
**None fails.** The smallest relative margin is $2.3 \times 10^{-6}$, far above
rounding.

| Part of `paper/main.tex` | Recomputed | Result |
| --- | --- | --- |
| Lemma 2.3, steps 3 and 4 (lines 410 to 544) | $c_{\mathrm{sm}}$, $A_{\mathrm{big}}$, $C_w$, $\eta$, $C_1$, $C_2$, the corner geometry, $C_{\mathrm{pair}}$ at three radii | 39 checks; $2C_1 + 4C_2 = 3297.99 < 3298$; $C_{\mathrm{pair}} = 289.911$, $304.493$, $349.461$ against stated bounds 289.92, 304.50, 349.47 |
| Table 2 (lines 1809 to 1829) | $X_\vartheta$, $C_{\mathrm{Sob}}$, $c_\tau$, $c_{D,\mathrm{saw}}$, $d_{\mathrm{all}}(2)$, $d_{\mathrm{all}}(16)$, $C_{\mathrm{flux}}$, $A_z$, $C_{\mathrm{fl},0}$, $Z_{1,\mathrm{cap}}$, $C_{\mathrm{fl}}'$, $c_{\mathrm{sec},h}$ | 20 checks; every row with a closed form holds |
| Section 6, Phase I (line 1688) | $\Phi$ at both instantiations, the small-$k$ floor | $2.9198 \times 10^{-4} > 2.8 \times 10^{-4}$; $7.155 \times 10^{-4} > 7 \times 10^{-4}$; floor $3.116 \times 10^{-4}$ for $2 \le k \le 15$ |
| Section 6, Phase II (line 1738) | the condition at $K = 50{,}000$ and its two caps | holds at $1.3 \times 10^{-4}$; the cap $1.3469 \times 10^{-4}$ binds, the root is $1.523 \times 10^{-4}$ |
| Section 6, Phase III (line 1760) | the condition for $k \ge 6$ | root $1.4055 \times 10^{-4} > 1.3 \times 10^{-4}$ |
| Half-integers (line 1767) | $K_{\mathrm{int}}$, the condition, the integrality step | $K_{\mathrm{int}} = 23{,}244$ exactly; root $6.406 \times 10^{-4}$; $6 \times 10^{-4} \cdot 23{,}244^{3/5} = 0.249999 \le 1/4$ |
| Corollary A.1 | the factor 16.8; the crossover with Ryu’s $0.06285\,k^{1/3}$ | $16.8$; $k = 10^{54.10}$, so the stated $10^{54.11}$ is safe |
| Corollary 3.5 (line 1084) | the chain constants of Lemma 3.4 on 20,000 parameter points | **sampled:** every hypothesis holds; the stated bounds 2.35, 4.21, 14.0, 5.31, 5.32, 7.20 hold on the grid |
| Theorem 3.7 and Table 1 (lines 1147 to 1237) | the zero-level and one-level bounds on grids in $k$ and $\delta$ | **sampled:** suprema 10.76, 14.12 and 15.01 against stated 13.93, 15.71 and 15.815; Table 1’s ratios 35.50, 21.92, 29.04 and 29.29 against 39.03, 24.46, 31.27 and 29.59 |

**The assembly of $c$.** Given the three phase bounds as the manuscript states them, on
$(0, k^{-5/8}]$, $[k^{-5/8}, k^{-3/7}]$ and $[k^{-3/7}, \tfrac12]$, the envelope equals
the matching term on each range, so $c = \min(c_1, c_2, c_3) = 1.3 \times 10^{-4}$. I
checked that step by hand and nothing behind it.

**What these numbers are.** They show that the manuscript’s formulas give the
manuscript’s constants.
They say nothing about whether the formulas follow from the geometry.
$C_{*,1}$, $C_{*,2}$ and $c_{\mathrm{add}}$ enter as stated inputs.

## Remaining Defects

None blocks the Lean statements.
Each is given at `a6a3603`.

- **D1 (major for A-054; `SquarePacking/LowerBound.lean:1741`).**
  `standardDeficiency_ge_half_of_pos` assumes `hpos : 1 ≤ standardDeficiency k`. The
  library proves `minBoxSide (k ^ 2 - 1) = k` nowhere, so
  $c^*(k) \ge \tfrac12 c_{\mathrm{phase1}} k^{3/8}$ for every $k \ge 2$ is not a theorem
  of it. This register holds $s(k^2 - 1) = k$ as A-036 (T-084), and its Lean form T-386
  is stated for another library’s `minimumSide`. No Lean bridge joins the two
  definitions. Unconditionally the library gives `standardDeficiency_ge_sub_one`.
- **D2 (minor; `paper/main.tex:1712` to `1713`, `1860` to `1866`; `README.md:32`).**
  Both bounds of Corollary A.1(3) rest on $s(k^2 - 1) = k$: Instantiation 2 takes the
  floor $D \ge 2$ from it.
  The corollary’s parenthesis and the README attach it to the bound on $c^*(k)$ alone,
  and the manuscript cites no source for it.
  Without it the manuscript’s own Instantiation 1 gives
  $D(k) \ge 2.8 \times 10^{-4} k^{3/8}$.
- **D3 (minor; `paper/main.tex:1163`, `1175`, `1190` to `1205`).** The suprema of
  Theorem 3.7 and Table 1 are given as “evaluates to at most” with no derivation.
  On my grids they hold with room.
  For the all-real bound the Lean theorem is the stronger and checked statement, and the
  manuscript could cite it.
- **D4 (note; F5).** The four terms 1.502, 3.411, 1.189 and 1.606 of $C_{*,2}$
  (`paper/main.tex:1841`) are stated.
  I did not recompute them.
- **D5 (note; F6).** The manuscript’s lower constants are three to five orders of
  magnitude stronger than what Lean proves, by a different Lemma 2.3.
- **D6 (note; `paper/main.tex:1809` to `1811`).** Table 2 prints 289.91, 337.83, 349.46
  and 585.16 where the text bounds the same quantities by 289.92, 337.84, 349.47 and
  585.17. The printed values are rounded to nearest, slightly below the true ones; the
  integers the proof uses are safe.
- **D7 (note; build log).** `ring` fails and falls back to `ring_nf` at 11 places
  (`SquarePacking/Foundations.lean:1470` to `1788`, `LowerBound.lean:938`,
  `UpperBound/BentCutBlock.lean:1595`), and `linarith` prints a preprocessing note at
  three. The proofs close; the log is not clean.
- **D8 (note; `.github/workflows/lean.yml:14`, `17`).** The actions are pinned by tag.

**A correction the review did not ask for.** The comment says a typo in Lemma 4.1,
“$g_0$ rather than $1 - g_0$”, is fixed.
The first pin called $g_0$ compactly supported (`main.tex:1149` there) though it equals
1 far away; the new text puts $1 - g_0$ in that space (`main.tex:1268`). Verified by
reading.

## What Did Not Go to Plan

- **Not a blind read**, as the header says.
- **My third control was wrong on its first run.** It struck `Quot.sound` from the first
  occurrence of the axiom list, which is in the file’s module docstring (line 10), so
  the mutated file passed.
  Corrected to the first expected message (line 13), it fails as it should.
  The packet’s script is the corrected one.
- **My module control did not compile at first**: it imported a Mathlib file that this
  Mathlib revision has deprecated.
  It now imports the source’s `SquarePacking.Basic`.
- **Five checks of the manuscript audit failed on their first run**, all mine: two
  compared equal numbers without a tolerance, and three read Table 2’s printed values as
  upper bounds where the text’s bounds are one unit higher in the last digit (D6).
- **The first pin was not built.** The build owed under `think-wi9d` was priced on
  `4070f3cc`; what ran here is `a6a3603`.
- **One refusal.** elan’s self-update check and my one request for the source’s workflow
  runs were refused with HTTP 403. Neither was routed around; the first is not needed
  for an install.
- **The scan is a filter over text.** What decides is `#print axioms` on the built
  library.

## Bearing on the Record

This lane changes no row and no registry record.

**What `main` holds.** A-051 to A-054 are `review_audited` at `4070f3cc`, quote that
commit’s constants, and say the Lean build is pending.
The retained source packet is the first pin’s. The 1506 entry of `result-requests.yaml`
records the comment as stated and unchecked.

**What this review adds.** A build, axiom receipts and controls for the Lean of
`a6a3603`; a reading of its two new definitions against the register’s; exact values of
its constants; and the arithmetic of the new manuscript.

**What it does not add.** A mathematical review of the new manuscript.
The first review’s re-derivation was of a text that 952 lines of this one replace.

## Questions for the Owner

1. **Does the pin of A-051 to A-054 move to `a6a3603`?** If so, retaining the new source
   (stage 2) is owed first: the packet on `main` holds none of the nine new files.
2. **Which constants does each row quote, and at what class?** The Lean constants are
   proved in Lean and replayed here.
   The manuscript’s are stronger on four of five bounds, and their proofs at this pin
   have had no review: `review_audited` was earned by the first pin’s text.
3. **Is a second mathematical review of the rewritten manuscript wanted, and by whom?**
   By their own statements the first review was written by Gemini and the author’s proof
   and Lean were developed with Gemini.
   This lane is of another model family and did not re-derive the proofs.
4. **Rung of the Lean track.** The first review placed it at `V0/C1` until a local
   build, an axiom receipt and a definition bridge were retained, and called it ready
   for `V3/C3` after that.
   The first two are in this packet for `a6a3603`. Is the reading of the definitions
   [above](#the-new-definitions) the bridge that was meant, or is a separate one owed?
   Are the rows registered as results?
5. **A-054 has three forms now.** Lean, unconditional:
   $c^*(k) + 1 \ge 2.76 \times 10^{-7} k^{3/8}$. Lean, conditional on $c^*(k) \ge 1$:
   $c^*(k) \ge 1.38 \times 10^{-7} k^{3/8}$. Manuscript: $7 \times 10^{-4}$ and
   $3.5 \times 10^{-4}$, both through $s(k^2 - 1) = k$. May the row join the conditional
   Lean theorem to A-036 in prose, with T-386 stated for another library’s definition
   (D1)?
6. **Does this build discharge `think-wi9d`**, or is the first pin still to be built?
   A build costs about one CPU-hour.
7. **Credit and disclosure.** The README and the manuscript’s Acknowledgments now say:
   “The proof strategy was developed in discussion with Gemini, and the Lean 4
   formalization was carried out with Gemini.”
   The first pin had that in no file.
   The author reports no human review.
   The manuscript credits the three-phase profile to Karakuş (`main.tex:314`). How are
   these recorded?
8. **Who answers the author, and when.** The comment is open on the issue.
   This lane posted nothing.

## Questions for the Author

1. Is a proof of `minBoxSide (k ^ 2 - 1) = k` planned, so that
   `standardDeficiency_ge_half_of_pos` loses its hypothesis?
2. Would you cite a source for $s(k^2 - 1) = k$ and say in Corollary A.1(3) that both
   bounds use it?
3. Could the suprema of Theorem 3.7 and Table 1 be derived, or replaced by a reference
   to the Lean theorem where it is the stronger one?
4. Has the workflow run on GitHub at `a6a3603`?
5. Lean’s lower-bound constants come from `C_pair = 7200`. Is formalizing the new Lemma
   2.3 planned?

## What I Ran

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1506b_setup.sh`: elan, Lean 4.36.0, nine packages, Mathlib’s cache | exit 0; 9,117 cache files | 134 s |
| `r1506b_build.sh`: `lake build --wfail SquarePacking SquarePacking.Axioms`, offline | exit 0; 5,812 jobs; 2,186 s of wall time | 3,739 s |
| `r1506b_probe.sh`: the probe and three controls, offline | probe 0; controls 1, 1, 1; the two unchanged files 0 | 16 s a run |
| `r1506b_lean_constants.py` | 44 source fragments matched; 20 of 20 checks | seconds |
| `r1506b_manuscript_audit.py` | 143 of 143 checks | 1 s |
| `r1506b_scan.py`, at both pins | 0 escape tokens in 30 and in 23 files | seconds |

## Reproduction

The packet’s
[README](../../../packing/resources/web/li-1506-response-review-2026-12-30/README.md)
gives the commands in order, from a clone of the source at `a6a3603`, and what each
printed.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
