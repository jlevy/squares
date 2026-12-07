# Review Plan for Issue 1117 (Two Asymptotic Lower Bounds in Lean), Frozen Before the Source Was Opened

Lane r1117, bead `think-xmjq`, 2026-12-02. This plan is written from the issue's text
alone: `issue-1117.json` (the REST reply of 09:08Z, body) and `issue-1117-comments.json`
(one comment, the record's acknowledgement, which states no result). Nothing of the
source repository has been opened or cloned: no Lean file, no manuscript, no README, no
workflow. Source pin, by the issue: `Hakkush-07/square-packing` at
`258736fca644fadeb8b562fccb0b3fea76d844e6`.

Read from this repository before writing it, for the definitions and the form only:
`packing/frontier/asymptotic-waste-bounds.yaml`, `packing/campaign/result-import.md`
stage 4, the request entry for issue 1117, the triage bead `think-rdf4` (facts, no
verdict), the docstrings of `devtools/replay_lean_packet.py` and
`devtools/lean_closure.py`, the register entry T-234, and the head of the review of
2 December 2026 of issue 1115 for its shape. I have read no review of this source, and
none exists in the record.

## The Two Claims, in the Record's Definitions

**Packing.** For a real $x > 0$, a packing in the square of side $x$ is a finite family
of closed unit squares, each an arbitrary rigid motion of $[0,1]^2$ (any rotation, any
translation), each contained in $[0,x]^2$, with pairwise disjoint interiors. Contact
between squares and with the walls is allowed. $N(x)$ is the largest size of such a
family. This is the packing of the record's $s(n)$ and of `Spec.lean` in the retained
Lean packets (closed unit squares at any angles in $[0,s]^2$ with pairwise disjoint
interiors).

**$W$.** $W(x) = x^2 - N(x)$, the definition of `asymptotic-waste-bounds.yaml`.

**$s$ and $c^*$.** $s(n) = \min\{x : N(x) \ge n\}$. For an integer $k \ge 1$,
$c^*(k) = \max\{c \in \mathbb{Z}_{\ge 0} : s(k^2 - c) = k\}$, the definition the record
uses in `deficiency_upper_bounds`. Since $s$ is nondecreasing and $s(k^2) = k$, the set
is an initial segment of the integers, and $c^*(k) \ge C$ says exactly that $k^2 - C$
unit squares do not pack in any square of side less than $k$. With $M(k)$ the largest
number of unit squares in $[0,k]^2$ pairwise disjoint as closed sets,
$c^*(k) = k^2 - M(k) - 1$ (Ryu's Lemma 2.1, as the record reads it).

**Claim A (wasted space at half-integers).** There are a real $a > 0$ and an integer $K$
such that for every integer $k \ge K$,
$$W(k + \tfrac12) \ge a\,k^{3/5},$$
that is, every packing in the square of side $k + \tfrac12$ has at most
$(k+\tfrac12)^2 - a k^{3/5}$ squares.

**Claim B (deficiency).** There are a real $a > 0$ and an integer $K$ such that for
every integer $k \ge K$, $c^*(k) \ge a\,k^{3/8}$: for every integer $c$ with
$0 \le c \le a k^{3/8}$, $s(k^2 - c) = k$.

In both, the exponent is a real number ($0.6$ and $0.375$), the constant is positive and
does not depend on $k$, and the quantifier order is $\exists a\, \exists K\, \forall k$.

## What Would Make Each True, and New

**A against the record.** The record's only lower bound at a worst-case side is Roth and
Vaughan's $W(a) \gg (\lVert a \rVert a)^{1/2}$, which at $a = k + \tfrac12$ is
$\gg k^{1/2}$. The upper bounds stand at $O(x^{3/5})$ for every $x$ (Bui 2025,
McClenagan 2026). Claim A is strictly stronger than Roth and Vaughan's at half-integers:
it raises the lower exponent there from $1/2$ to $3/5$, the exponent of the best upper
bound, and with that upper bound gives $W(k+\tfrac12) = \Theta(k^{3/5})$. The record's
`open_problem` says the growth rate "is unknown, even for half-integer side lengths", so
a correct proof settles a question the record holds as open, and shows that no
$O(x^\alpha)$ with $\alpha < 3/5$ can hold for $W$. That is a significant claim. It
bears on no count $n \le 324$.

**B against the record.** The record holds, as reported and unrefereed, Ryu's lower
bounds of order $\log k$, $k^{1/4}$ and $k^{1/3}$ and his upper bounds of order
$k^{3/8}$ from $k = 2.48 \cdot 10^{12}$, so its `open_problem` says the exponent of
$c^*(k)$ "is reported to lie in $[1/3, 3/8]$". Claim B raises the lower exponent from
$1/3$ to $3/8$ and, with Ryu's reported upper bound, gives $c^*(k) = \Theta(k^{3/8})$.
The quantity is one the record defines. The matching upper bound is itself a reported,
unrefereed result that one AI review here re-derived.

**Necessary conditions any correct proof meets** (the review looks for each):

- N1. $W(k+\tfrac12) \le k + \tfrac14$ (the grid) and $W(k) = 0$, and Ryu's reported
  construction gives $\lim_{x \to k^-} W(x) = O(k^{3/8})$. A proof of A must therefore
  use the half-integrality of the side essentially; an argument that would run
  unchanged at integer sides, or just below them, proves a false statement.
- N2. If the Lean theorem of B carries an explicit constant and threshold, they must be
  consistent with every upper bound on $c^*$ the record holds where both apply.
- N3. Both constants are positive and uniform in $k$.

## Checks, in Order

### 1. Statement audit (before any proof is read)

Open only: `lean-toolchain`, `lake-manifest.json`, the lakefile, and the Lean files that
state `SquarePacking.WastedSpace.halfInteger_three_fifths` and
`SquarePacking.Deficiency.cStar_three_eighths` and every definition in their statements'
closure (found by following names from the two statements, not by reading proofs; proof
bodies are skipped). For each theorem record the statement verbatim and decide:

- S1. **What a packing is in Lean.** Unit side; closed or open squares; arbitrary
  rotation or a restricted set of angles; containment in a square of side $x$;
  disjointness of interiors, of closed sets, or something else; finite families;
  whether squares may coincide or be indexed with repetition. The direction that
  matters for a lower bound on waste: **every packing of the record must be a packing
  of the Lean definition**. A Lean definition that admits fewer packings (axis-parallel
  only, closed-disjoint only, a lattice of angles) makes the Lean theorem weaker than
  the claim, in the first case trivially true ($W = k + \tfrac14$; $c^* = 2k - 2$).
- S2. **What $W$ is in Lean**, and how the maximum is taken: over which type, whether
  the supremum is of a nonempty bounded set (in Lean `sSup` of an unbounded or empty
  set of reals or naturals is $0$, and `sInf ∅ = 0`), whether subtraction is in
  $\mathbb{R}$ or truncated in $\mathbb{N}$.
- S3. **The side.** $k + 1/2$ as a real number, with $k$ a natural number cast to
  $\mathbb{R}$; `1/2` not a natural-number division (which is $0$).
- S4. **The exponent.** `3/5` and `3/8` as reals in a real power; a natural-number
  `3/5` is $0$ and would make the statement $W \ge a$, which is trivial
  ($W(k+\tfrac12) \ge \tfrac14$).
- S5. **The asymptotic notation.** The quantifier order; $a > 0$ strictly; the
  threshold; if Mathlib's `IsBigO`, `IsBigOWith` or `IsTheta` is used, which function
  is bounded by which, along which filter, and whether norms on a truncated type hide
  anything.
- S6. **$s$ and $c^*$ in Lean.** Whether $s$ is an infimum over sides and of which set;
  whether $c^*$ is a maximum or a supremum, of which set, in which type; what
  `k^2 - c` is when $c > k^2$ in $\mathbb{N}$; whether the theorem is about $c^*$ or
  about a non-packing statement from which the claim on $c^*$ follows by an argument
  not in Lean. If the latter, the bridge is written out and checked here.
- S7. **Hypotheses.** Any hypothesis in the statement, any `variable` in scope, any
  instance argument, any `Fact`; the fully elaborated statement is printed at the
  build with implicit arguments shown and compared with the reading.
- S8. **Shadowing.** Local notation, local instances, namespaces or definitions that
  rename a standard name (`Real`, `rpow`, `≤`, `Set.ncard`, `interior`), `open ... in`,
  `notation` or `macro` in the closure; `@[simp]`/`@[reducible]` attributes do not
  matter to the kernel and are not findings.
- S9. **Closed versus interior-disjoint at a fixed side.** If the Lean packing is
  disjoint as closed sets or strictly inside the container, then
  $W_{\text{Lean}}(x) = x^2 - N(x^-) \ge W(x)$, and a bound at exactly $x = k+\tfrac12$
  does not give claim A as the record defines $W$ without a further step. Decide which
  it is and whether a step is missing.

Vacuity hunt over the whole Lean tree at the pin, by text search with comments
stripped, each hit read: `sorry`, `admit`, `axiom`, `native_decide`, `decide +native`,
`bv_decide`, `ofReduceBool`, `ofReduceNat`, `trustCompiler`, `implemented_by`, `extern`,
`unsafe`, `opaque`, `partial`, `csimp`, `skipKernelTC`, `addDeclWithoutChecking`,
`run_cmd`, `run_meta`, `elab`, `macro`, `syntax`, `notation`, `local instance`,
`set_option` (each option named), `initialize`, `@[export]`. The count is taken with
this repository's `devtools.lean_closure` (its `ESCAPES`) and with a grep of my own for
the tokens it lacks.

Build pins: the toolchain is an official `leanprover/lean4` release; every package of
`lake-manifest.json` has its upstream URL and a revision that exists in that upstream
repository (asked of the GitHub REST API); Mathlib is `leanprover-community/mathlib4`
and no package is a fork. The lakefile is read for scripts, `extern_lib`, link
arguments, post-update hooks and anything that runs code at build beyond compiling Lean.

The audit is written to `frozen/statement-audit.md` and frozen by digest **before any
proof body or manuscript is read**.

### 2. Build and axiom receipt

- B1. `df -h` first; 15 GB stay free. Elan under a scratch `ELAN_HOME`; the pinned
  toolchain; `lake exe cache get` for Mathlib if the proxy permits; `lake build` of the
  project's default targets, at most two jobs while other lanes compute, at most three
  hours of wall time. Every command's wall and CPU time is recorded. If the cache
  cannot be fetched or the build cannot finish, the receipt says exactly how far it
  got, and no verdict on "builds" is given.
- B2. A probe file of my own, compiled against the built project: `#check` of both
  theorems with `pp.explicit`-level detail sufficient to show implicit arguments and
  coercions, `#print` of each definition in the statements' closure, and
  `#print axioms` of both. **Accepted only if** the axioms are exactly a subset of
  `propext`, `Classical.choice`, `Quot.sound`; `sorryAx`, `Lean.ofReduceBool`,
  `Lean.trustCompiler` or any other name is a blocking finding.
- B3. The source's own axiom audit and kernel replay (the issue names both), read
  before they are run and run only if they execute nothing beyond Lean on the built
  objects; otherwise their checks are run as commands of my own. If the toolchain
  ships `leanchecker`/`lean4checker`, the two theorems' modules are replayed by it.
- B4. **Controls**, each expected to fail for its own reason: (i) the statement with
  the exponent or the side mutated (for example $3/5 \to 2/3$, or
  $k + \tfrac12 \to k$), closed by the theorem's own term, which Lean must refuse as a
  type mismatch; (ii) each statement proved by `sorry`, which Lean accepts and whose
  `#print axioms` must show `sorryAx`, so that the acceptance rule of B2 is shown able
  to refuse. A control that fails for an unknown identifier or a missing module
  refuses nothing and is not counted.
- B5. **Definition probes**, written here against the source's definitions, time-boxed
  to one hour in total and reported whether or not they succeed: that a concrete tilted
  unit square (for example at $45°$ in a container of side $2$) satisfies the Lean
  packing predicate's per-square conditions, so rotation is not excluded by a hidden
  condition; that the axis grid of $k^2$ squares is a Lean packing in side $k$ (and so
  in side $k + \tfrac12$); and, if cheap, $W(k) = 0$ or $W(k) \le 0$ in Lean. A probe I
  cannot prove in the time is "not established", not evidence either way.

### 3. Mathematical read of the two manuscripts

Not a referee report. For each manuscript: the main chain from a packing to the bound;
the key lemma, stated precisely; where each exponent comes from, with the parameter
optimisation redone here; N1 to N3 above; whether the manuscript's theorem is the Lean
theorem; and any step I can show is wrong, with a counterexample or a computation.
What is shared between the two proofs is recorded, since the issue says they share
geometric rigidity, phase transport and Fourier estimates. A step I cannot follow is
reported as a question, not as a defect.

Weight. If the statements are faithful, the build passes and the axioms are the
standard three, the theorems hold whatever the manuscripts say, up to the trust base of
Lean's kernel, the toolchain and Mathlib's definitions. The manuscript read then
decides nothing about truth; it is what lets a human follow the proof, and it is where
a mismatch between the paper's claim and the Lean statement would show.

### 4. Novelty and scope

- A search of the literature the record holds and of the web for a lower bound of
  exponent above $1/2$ on $W$ at any side, and above $1/3$ on $c^*$, dated before
  29 November 2026.
- The two commits after the pin are listed from their messages and file lists only;
  nothing in them is reviewed.

## Verdict Vocabulary, Fixed Now

Per claim, four separate answers: **statement faithful** (yes; yes with a stated
caveat; no; the Lean statement is weaker; the Lean statement is stronger), **builds**
(yes; no; not finished, with how far), **axioms** (the three standard ones only;
others, named), **vacuity** (none found; found, named). No overall "confirmed" is
given without saying which confirmation: a build here with the producer's Lean source
is a reproduction with the producer's code, checked by Lean's kernel. Where asymptotic
theorems sit in the record, and at which rungs, is the owner's question and is not
decided here.

## Budget

At most 40 CPU-hours; the build at most three hours of wall; two build jobs at most
while other lanes compute. No registry record is written.
