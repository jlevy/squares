# Don Yin and Shengyuan Cai’s Waste Bounds in Lean and 1,000-Packing Archive at `4dac0f8` (#1552): Stage 4 Review

**Date:** 2027-01-02 UTC. **Subject:** issue
[#1552](https://github.com/jlevy/squares/issues/1552), “Explicit 12.5 x^(3/5) waste
bound, rational two-angle 20 k^(2/3) bound, and 1,000-packing Lean 4 archive:
registration request”, opened 2027-01-02T01:54:36Z from the account `Don-Yin` with the
credit “Don Yin … and Shengyuan Cai …, equal contribution”, and the commit it pins,
[Don-Yin/squares-in-squares@4dac0f86](https://github.com/Don-Yin/squares-in-squares/tree/4dac0f862c094fe36a9da6ce227bb060007c2956)
(tag `v1.0.0`, the repository’s first commit).

**Reviewed at:** `main` at `8ca0098690`, where the issue is entered at triage pending
with seven result keys and nothing registered; and the source at
`4dac0f862c094fe36a9da6ce227bb060007c2956`. One file of a later commit, `00a0cf44` (tag
`v1.0.1`), was also built, because a comment on the issue names it
([below](#the-later-commit-00a0cf4)).

**Reviewer:** Claude (Anthropic), an AI reviewer, review lane `lane-r1552` of the intake
pass of 2 January 2027 (bead `think-ffk2`). The review is not blind: the issue, the
record’s entry and the source’s READMEs were read before the Lean files.
It builds both Lean packages, replays them in the kernel, reads the definitions under
six claims against the issue, and decides packings of the archive exactly with this
repository’s own programs.
**It does not read the proofs**, it did not run the source’s verifier or its audit
scripts, and the manuscript was not read: the repository holds none, the arXiv
submission has no identifier yet, and the Zenodo record answered HTTP 429 to the one
request made. This is not a human oversight record, and it decides no registration,
class, rung, credit, priority or watch-list entry.
Workflow:
[result-import.md, stage 4](../../../packing/campaign/result-import.md#stage-4-validate).
Programs and receipts:
[`packing/resources/web/yin-cai-1552-review-2027-01-02/`](../../../packing/resources/web/yin-cai-1552-review-2027-01-02/README.md).

## Summary for the Authors

**Both Lean packages build here at the pin, every module replays in the kernel, every
constant rests on `propext`, `Classical.choice` and `Quot.sound` or on nothing, and the
Lean statements under six of your claims say what the issue says, in the ranges given
below.** Of the archive, 79 packings were decided exactly by this repository’s two exact
routes and all 79 are valid; 75 of them are below what `main` holds at their count.
I found no error in a Lean statement and no invalid packing.

| Key on `main` | Claim of the issue | Lean at the pin, or the data | Status here |
| --- | --- | --- | --- |
| `waste-three-fifths-explicit-twelve-and-a-half` | $W(x) \le 12.5\,x^{3/5}$ for every real $x \ge 0$; $s(n) \le \sqrt n + 6.26\,n^{-1/5}$ for $n \ge 1$ | `twelve_and_a_half`, `side_bound`: for each such $x$ or $n$ a packing exists with that many squares or in that side | proved in Lean, replayed here, statements read; $W$ and $s$ are not Lean definitions |
| `chained-strip-width-64-obstruction` | chained strips between upright columns “cannot beat the continuous column bound for $H \le 64$”; one strip at $\sigma = 1/33$ gains $455/7442$ | `no_fan_below_64`, `strip_wins`: a count inequality for one parameterized family, and a strict inequality at $\sigma = 1/33$ | proved in Lean, replayed here, statements read; $455/7442$ recomputed here and not in a Lean statement |
| `two-orientation-rational-tilt-twenty-two-thirds` | $W_2(k+\beta) \le 20\,k^{2/3}$ for $k \ge 1$, $\beta \in [0,1]$ with one rational tilt; a negative answer to `FewAnglesWasteLinearly` at $m = 2$ | `rational_two_angle_twenty`, `few_angles_do_not_waste_linearly`, on definitions that match Evan Daniel’s character for character | proved in Lean, replayed here, statements read; weaker than A-048’s $5\,L^{2/3}$ at every $k \ge 1$ |
| `n72-below-nine-lean` | $s(72) < 9$, side $8.9995628636$ | `seventy_two`; 72 tiles accepted by `decide +kernel` | proved in Lean, replayed here; the same tiles computationally verified here by both exact routes; `main`’s side is smaller by $2.0 \times 10^{-11}$ |
| `n308-below-eighteen-lean` | $s(308) < 18$ | `first_board_308`, side $17.9932489569$ | as for 72; `main`’s side is smaller by $7.6 \times 10^{-11}$; your table marks the layout external |
| `k2-minus-k-plus-j-below-k-families` | $s(K^2-K+j) < K$ for $j = 0, 1, 2$ and $K \ge 9, 13, 18$ | `delete_K`, `delete_fewer`, `delete_two_fewer`, from 30 kernel-checked tile lists and a gluing lemma | proved in Lean, replayed here; all 30 lists computationally verified here; `main` already holds a side below $K$ at every count of the three families |
| `archive-1000-packings-upper-bounds` | 1,000 packings “checked numerically at 60-digit precision”, 328 of them your own | `data/packings/`, `data/packings_1_to_1000.csv`, `data/PROVENANCE.csv` | 79 counts computationally verified here, exactly; the other 921 read and measured, not decided; your verifier not run |

- **The three asymptotic theorems are existence statements about packings, and they are
  the claims.** No Lean definition of $W$, $W_2$ or $s$ exists in the package; each
  theorem says that a packing with enough squares, or in a small enough square, exists.
  That is the claim under the usual definitions, and the step from one to the other is
  outside Lean ([the statement audit](#statement-audit)).
- **Below thresholds that arithmetic fixes, the three bounds say nothing the upright
  grid does not.** $12.5\,x^{3/5}$ is at least the grid’s waste for every $x < 97$;
  $\sqrt n + 6.26\,n^{-1/5}$ is at least $\lceil\sqrt n\rceil$ for every
  $n \le 9{,}613$, so for each of the 1,000 counts of the archive; and
  $20\,k^{2/3} \ge 2k + 1$ for every $k \le 998$ ([F1](#findings)).
- **The width obstruction is a statement about a family’s arithmetic, as your own limit
  says.** It bounds the count $\sum f + \sum m_b N_b + \sum f'$ of a `Fan` between
  upright columns by the total length of plain columns, a real number; it is not a bound
  on $W$ or on any $s(n)$, and the sentence “hence to all $n \le 4096$” in the module’s
  header has no Lean statement ([F2](#findings)).
- **Two of the six counts the issue names as below the Atlas are above `main`.** At 295
  the archive’s exact side is $9.98 \times 10^{-10}$ above `main`’s and at 304 it is
  $4.1 \times 10^{-12}$ above.
  Of your 328 rows, 287 are below what `main` holds and 41 are not ([F5](#findings)).
- **The credit at 308 differs between the issue, your table and `main`.** The issue says
  “E. Daniel’s $n = 308$”, `data/PROVENANCE.csv` credits Joost de Winter, and `main`’s
  case record says found by Evan Daniel and improved by Joost de Winter
  ([F6](#findings)).

## Scope and Protocol

A Lean proof that compiles on standard axioms settles the theorem it states.
What it leaves to a reader is whether the theorem is the claim.
A packing file checked in floating point or at 60 decimal digits settles nothing
exactly; this repository decides a packing by turning it into a rational one and testing
every pair in exact arithmetic.
This review does both readings, with a build under the first and exact runs under the
second.

1. **Custody.** The repository was cloned without a checkout and the pinned commit
   exported with `git archive` into an empty directory.
   The two `lakefile.toml`, the manifests, the toolchain files, both `audit.sh` and the
   CI workflow were read before anything ran.
2. **Build.** The pinned toolchain and Mathlib’s cache were fetched under `env -i` with
   the session proxy and no credential.
   Every later Lean step ran under `env -i` inside `unshare -n`, on two cores.
3. **Axioms and escapes.** A text scan of all 45 Lean files, this review’s axiom print
   for 81 named theorems, a sweep of every constant of both packages, and a kernel
   replay of all 45 modules with the toolchain’s `leanchecker`.
4. **Statements.** Each claimed theorem printed, twelve of them again with numeral and
   coercion types shown, 42 definitions printed, and 17 theorems of this review that
   restate a claim in the closed convention or test a definition, and must compile.
5. **The archive.** All 1,000 packings read through the maintained `kaggle-csv` adapter;
   their exact sides compared with `main`; and the counts named in the brief, then your
   own rows below `main` in increasing $n$, decided by
   `devtools.evand_arrangement_reports.run_case` on both exact routes.
6. **The 30 Lean witnesses.** Each tile list read as text from the Lean file and decided
   by the same two routes, with no Lean.
7. **Controls.** Twenty-two altered packings on the exact routes and five altered Lean
   inputs.

The source is untrusted input.
Nothing of it ran except its Lean files inside `lean`. `lean/audit.sh`,
`lean-asymptotic/audit.sh`, `notebooks/verify_submission.py` and `verifier/` were read
or listed and not run; this review’s own programs do what the audit scripts do.
Nothing in the fetched material addressed instructions to a reviewer.
The issue’s checking commands and its request for registration are statements to the
project and are [the owner’s](#questions-for-the-owner).

## Custody

| Item | Value |
| --- | --- |
| Commit | `4dac0f862c094fe36a9da6ce227bb060007c2956`, tree `5fed92b8c09b38cdac655fb311ec565279504c0b`, no parent, authored and committed 2027-01-02T01:30:18Z by Don Yin with a `Co-authored-by` trailer naming Shengyuan Cai, subject “Initial public release v1.0.0: Lean 4 formal proofs, verifier, and 1,000 unit-square packings” |
| Refs when cloned, 2027-01-02T03:50:36Z | `main` and tag `v1.0.1` at `00a0cf44a210dfdc50a3e62af7d01a21b3e70642` (02:41:44Z); tag `v1.0.0` at the pin; one commit between, `d12c1aa5` (01:46:48Z) |
| Files | 1,081, 50 MB; each path with its SHA-256 is `receipts/source-files.sha256.gz`, itself `9d8607f6e0be96da446e259b55de981bc00003e19210f99c7976ffdf6a88d7f7` unpacked; all 1,081 were checked against it again after the last Lean run and are identical |
| Lean | 45 files: `lean/`, 10 files and 3,137 lines, no dependency; `lean-asymptotic/`, 35 files and 11,705 lines, on Mathlib |
| Toolchain | `leanprover/lean4:v4.37.0-rc1` in both packages (commit `0b77e12952ad39077d80d8bd6b66d601f225c321`), a release candidate; Lake 5.0.0, elan 4.5.0 |
| Mathlib | `31ce06eaadf4a200c0e1407c5f10953cf606b8f8` (the manifest’s `inputRev` is `v4.37.0-rc1`), with its prebuilt cache, 9,133 files; eight more packages at the manifest’s revisions, and the manifest unchanged by the fetch |
| Data | `data/packings/0001.json` to `1000.json`; `data/packings_1_to_1000.csv`, 27,164,445 bytes, SHA-256 `e3c810ba6b9036d0203303640faf264fcdd29193ad6652af7beeba1485450ff1`; `data/PROVENANCE.csv`, 312,870 bytes, SHA-256 `e758381082852f5c2af6404ae69a1136cdcfab029bda40481c623887ee0bd844` |
| Licences, as the files state | `LICENSE-CODE`: Apache-2.0 for code and Lean. `LICENSE-DATA`: CC BY 4.0 for data, “except where external baseline rows are explicitly attributed to their original public authors in `data/PROVENANCE.csv`”. `Atlas.lean` carries an MIT notice for the definitions it copies from Evan Daniel |

**No file of the source is retained in the packet**: no packing, no Lean file, no table.
The receipts hold digests, sides and verdicts.
The 672 rows the table marks external are other people’s packings under their own terms,
and retaining the 328 the table marks the authors’ own belongs to stage 2.

## The Build

| Package | Command | Result | Wall | CPU |
| --- | --- | --- | ---: | ---: |
| `lean/` | `lake --wfail build`, offline | exit 0; 23 jobs; 10 modules; no warning | 27 s | 48 s |
| `lean-asymptotic/` | `lake --wfail build`, offline, Mathlib from its cache | exit 0; 7,243 jobs; 35 project modules; no warning | 364 s | 582 s |

Both `lakefile.toml` pass `-DwarningAsError=true`, so a warning would have stopped the
build. Each of the 50 in-file `#print axioms` lines of `lean-asymptotic/` printed the
three standard axioms during the build.

**Kernel replay.** `leanchecker`, which ships with the toolchain, re-checks every
declaration of a module’s compiled file in the kernel.
It was run on each module by name: 35 of 35 in `lean-asymptotic/` and 10 of 10 in
`lean/` exit 0, in 309 s and 14 s. Asked for a module that does not exist it fails, so
the silence of a pass is not vacuous.
`lean4lean`, also in the toolchain, cannot read these compiled files (“incompatible
header”) and was not used.

## Axioms and Escapes

- **Text scan.** No `sorry`, `axiom`, `native_decide`, `implemented_by`, `unsafe`,
  `partial`, `opaque`, `@[extern]`, `csimp`, `#eval`, `run_cmd`, `initialize`, `elab`,
  `macro` or `syntax` occurs in code in any of the 45 files.
  The words `sorry`, `axiom` and `partial` occur in comments only.
  Thirty witness checks set `maxRecDepth` to 100,000 and nothing else is set.
- **`decide +kernel`: 105 uses on 101 lines**, 28 in `lean/` and 73 in
  `lean-asymptotic/`: 30 witness checks, 30 list-length facts, 10 in
  `Layer5_RateCertificates`, 3 in `Layer14_SmallSides`. The tactic asks the kernel to
  evaluate a decidable proposition and adds no axiom.
  Each of the 30 witness theorems `rN_ok` prints “does not depend on any axioms”, where
  `native_decide` would have printed `Lean.ofReduceBool`, and each was re-checked by the
  replay.
- **Named theorems.** `r1552_axioms.lean` prints the axioms of 81 theorems: the headline
  theorems of the six claims, what they rest on, and the 30 witness checks.
  51 print `[propext, Classical.choice, Quot.sound]` and 30 print none.
- **Every constant.** `r1552_all_axioms.lean` walks every constant of every project
  module. `lean-asymptotic/`: 35 modules, 1,400 constants, 1,050 of them theorems, the
  figure its README gives.
  `lean/`: 10 modules, 1,452 constants, 1,134 theorems, again the README’s figure.
  No constant is an axiom or opaque.
  The union of axioms over all of them is the standard three.
  Twenty-six constants are flagged partial or unsafe, all named `_unsafe_rec` or
  `_impl`: Lean’s compiler generates them for recursive definitions, the source writes
  none, and the kernel refuses an unsafe constant in a theorem.
- **Control.** A theorem closed by `sorry` prints `sorryAx`
  (`receipts/control-sorry.txt`).

## The Definitions

Everything under the six claims is stated with four definitions of `OpenSquareGeom.lean`
and read down to Mathlib’s real numbers, sets and finite types.

- **`sq q`**, for $q = (x, y, c, s)$: the set of points $p$ with
  $\lvert (p - (x,y)) \cdot (c, s)\rvert < \tfrac12$ and
  $\lvert (p - (x,y)) \cdot (-s, c)\rvert < \tfrac12$. With $c^2 + s^2 = 1$ this is the
  open unit square centred at $(x, y)$ with a side along $(c, s)$.
- **`Fits n R`**: there are a finite type of $n$ elements and a pose for each, every
  pose with $c^2 + s^2 = 1$, every `sq` inside $R$, and the squares pairwise disjoint.
- **`box x y w h`**: the open box $(x, x+w) \times (y, y+h)$.
- **`Below n K`**: some real $L < K$ has `Fits n (box 0 0 L L)`.

**Open and closed agree.** The repository’s convention, and Evan Daniel’s, is closed
squares in the closed box with disjoint interiors.
The source proves the passage one way, `Fits.to_atlas`: an open packing of the open box
of side $L$ gives closed squares in $[0, L]^2$ with disjoint interiors.
That is the direction every claim needs, since each is the existence of a packing.
`r1552_instances.lean` restates the claims in the closed form and derives each from the
source’s theorem (I1 to I3, I10, I12).

**`Fits` is not satisfied for free.** From the source’s `volume_bound` this review
derives that `Fits n (box 0 0 x x)` forces $n \le x^2$ (I4), so two unit squares do not
fit the unit box (I5). The unit condition on $(c, s)$ is inside `Fits`, so no degenerate
pose can shrink a square.

**Evan Daniel’s definitions.** `Atlas.lean` says it copies `rot`, `unitSq`, `container`,
`PacksWithAngles` and `FewAnglesWasteLinearly` from `lean/Sqpack/Spec.lean` and
`lean/Sqpack/Conjectures.lean` of `evand/square-packing`. Against that repository at
`9f54954265a2` (2026-12-23), where the two files were last changed on 7 and 10 October
2026, the five definitions are the same character for character after whitespace is
collapsed, except that the copy marks `unitSq` `noncomputable`. So the statement refuted
is Daniel’s:

```lean
def FewAnglesWasteLinearly : Prop :=
  ∀ m : ℕ, ∀ β : ℝ, 0 < β → β < 1 → ∃ c : ℝ, 0 < c ∧ ∀ (k n : ℕ), 1 ≤ k →
    PacksWithAngles n (k + β) m → (n : ℝ) ≤ ((k : ℝ) + β) ^ 2 - c * k
```

`PacksWithAngles n s m` is a closed packing of $n$ squares in $[0, s]^2$ whose angles,
reduced modulo $\pi/2$, take at most $m$ values.

**The witness checker.** `IntegerCertificate.lean` defines a tile as three integers
$(x, y, p)$: centre $(x, y)/10^{13}$ and half-angle tangent $p/10^{13}$, so cosine
$(10^{26} - p^2)/(10^{26} + p^2)$ and sine $2 \cdot 10^{13} p/(10^{26} + p^2)$, a unit
vector by construction.
`ok L l` is a Boolean: the list is sorted by $x$, every tile passes four wall tests for
the box of side $L/10^{13}$, and every pair is either $1.4143$ apart in $y$ or separated
along an edge direction of one of the two, in integer arithmetic.
`fits_of_ok` is the soundness theorem: a list of length $n$ with `ok L l = true` gives
`Fits n` of that box.
It is an ordinary Lean proof and was replayed.

## Statement Audit

Each statement below is quoted from the source file, and `receipts/statements.txt`
prints it from the built library.

### Key 1: the Explicit Waste Bound

```lean
theorem twelve_and_a_half {x : ℝ} (hx : 0 ≤ x) :
    ∃ n : ℕ, Fits n (box 0 0 x x) ∧ x ^ 2 - 25 / 2 * x ^ (3 / 5 : ℝ) ≤ n

theorem side_bound {n : ℕ} (hn : 1 ≤ n) :
    Fits n (box 0 0 (√n + 626 / 100 / (n : ℝ) ^ (1 / 5 : ℝ))
                    (√n + 626 / 100 / (n : ℝ) ^ (1 / 5 : ℝ)))
```

Both are in the namespace `SquarePacking.FiniteBridge`, in
`TwelveAndAHalf/Layer16_TwelveAndAHalf.lean`.

- **Ranges.** Every real $x \ge 0$; every natural $n \ge 1$. No “sufficiently large”.
- **Numerals.** With types shown, `3 / 5` and `1 / 5` are real exponents of `Real.rpow`,
  `25 / 2` and `626 / 100` are real, `x ^ 2` is a natural power of a real, and the
  subtraction is real.
- **What has no Lean statement.** $W(x)$ and $s(n)$. With
  $W(x) = x^2 - \max\lbrace n : n \text{ squares pack } [0,x]^2\rbrace$ the first
  theorem gives $W(x) \le 12.5\,x^{3/5}$, and with $s(n)$ the least side the second
  gives the side bound; both steps are one line and neither is in Lean.
  I2 and I3 state the two theorems for closed squares.
- **Where it says something.** `r1552_arithmetic.py`: the upright grid wastes
  $x^2 - \lfloor x\rfloor^2 < 2\lfloor x\rfloor + 1$, and $12.5\,k^{3/5} \ge 2k + 1$ for
  every $k < 97$, so the bound is no better than the grid for $x < 97$.
  $6.26\,n^{-1/5} \ge 1$ for $n \le 9{,}613$, so the side bound is at least
  $\lceil\sqrt n\rceil$ there.
- **Also in the package.** `below_linear`, $x^2 - \varepsilon x \le n$ once
  $x \ge (12.5/\varepsilon)^{5/2}$; an earlier tower with constant 16 and side constant
  $8.01$ (`TowerD.explicit_bound`, `TowerD.side_bound`); and `bridge`, the conjunction
  of the obstruction and the two bounds.
- **Lineage.** The issue says the recursion “builds on Bui (2025) and McClenagan
  (2026)”, and `CurvedStripGluing.lean` credits the strip to Hong Duc Bui.
  The proof was not read, so how much is theirs is not checked.

**Against `main`.** Q-005 records the exponent $3/5$ with constant 1800 for
$L \ge 2000^5$ in Lean, and for every $L > 0$ by a two-line splice (A-048, Hakan
Karakuş, issue 1492), and $10^6$ for every $x \ge 1$ in manuscript (A-053, Xingchen Li,
issue 1506). As stated, $12.5$ for every $x \ge 0$ is a smaller constant on a range at
least as wide, in one Lean theorem.

### Key 2: the Width Obstruction

```lean
theorem no_fan_below_64 {L H c s : ℝ} (unit : c ^ 2 + s ^ 2 = 1) (hc : 0 < c) (hs : 0 < s)
    (cross : L * c + s = H) (le : H ≤ L) (hH : 0 < H) (small : H ≤ 64) (ha : 0 ≤ a) :
    (∀ (B : ℕ) (t D : ℕ → ℝ) (m N : ℕ → ℕ) (J J' : ℕ) (y y' : ℕ → ℝ) (f f' : ℕ → ℕ),
        Fan a (s / c) B t D m N → 0 ≤ D 0 → s / c * t B < 1 →
        D B + t B * span a (s / c) (t B) (D B) ≤ H →
        Columns (sector a (s / c) 0 0 (D 0) (t 0)) J y f →
        Columns (sector a (s / c) (D B) (t B) H 0) J' y' f' →
        ((∑ j ∈ range J, f j + ∑ b ∈ range B, m b * N b + ∑ j ∈ range J', f' j : ℕ) : ℝ)
          ≤ ends a (s / c) H) ∧
      ∃ n : ℕ, Fits n (trap H (s / c) a) ∧ ends a (s / c) H - ⌊a + s / c * H⌋₊ ≤ n
```

What the pieces are, read from their definitions:

- **The region.** `trap H σ a` is the open trapezoid $0 < p_1 < H$,
  $0 < p_2 < a + \sigma p_1$, and `sector` is the part of such a region between two
  lines. The hypotheses on $L, H, c, s$ enter only through `wall_steep`, which gives
  $s/c \ge 2/H$, so $H \le 64$ is used as $\sigma \ge 1/32$ and for nothing else (I13).
- **The family.** `Fan a σ B t D m N` is a chain of $B$ strips, strip $b$ having $m_b$
  columns and $N_b$ rows at slope $t_b$, with seven conditions: the wall, the start,
  $\sigma t_b < 1$, a seating equation, `tall`
  ($m_b(1 - \cos)(1 - \sigma t_b)/\sigma + 1 \le N_b$), and the recurrences `turns` and
  `rises` for the next slope and height.
  `Columns R J y h` says $J$ upright columns of integer heights $h_j$ lie in $R$.
- **The bound.** `ends a σ H` is
  $\sum_{j < \lfloor a + \sigma H\rfloor} \bigl(H - \max(0, (j + 1 - a)/\sigma)\bigr)$:
  the total length of the upright unit-wide columns of the trapezoid, a real number.

So the first conjunct says: columns below the fan, the fan, and columns above it hold
together at most as many squares as the plain columns are long.
The second says plain columns do hold `ends` minus one square per column.
Together: a fan gains less than one square per column over plain columns, and only by
using the length that integer heights leave over.

- **What it is not.** It is not a bound on $W$, on $s(n)$ or on packings of a square.
  The issue says as much: it “applies to upright-flanked chained strips, not to mixed
  caps or arbitrary finite-$n$ packings”.
  The theorem’s own docstring goes further in prose, “A square of side 64 holds `4096`
  squares without any tilt, so this covers all `n ≤ 4096`”, as does the module header;
  no theorem mentions a board or an $n$ ([F2](#findings)).
- **The count is arithmetic.** The theorem does not say the fan is a packing and does
  not need to: it bounds $\sum m_b N_b$ for any parameters that satisfy `Fan`.
  `Fan.fits` is the separate theorem that such a fan is a packing of its sector.
- **“Continuous column bound”** is `ends`. It is larger than the number of squares plain
  columns hold, by up to one per column.

```lean
theorem strip_wins : ∃ a D t : ℝ,
    Fits (37 * 21) (sector a (1 / 33) D t (D + rise (1 / 33) t (21 : ℕ)) (turn (1 / 33) t)) ∧
    upright a (1 / 33) (D + rise (1 / 33) t (21 : ℕ)) (turn (1 / 33) t)
      - upright a (1 / 33) D t < 37 * 21
```

At wall slope $1/33$ one strip of 37 columns and 21 rows, at the slope of the triangle
11, 60, 61, holds more than the `upright` length between its seams.
**The figure $455/7442$ is not in the statement**, which is a strict inequality.
`r1552_arithmetic.py` retypes `co`, `turn`, `rise`, `span`, `stairs` and `upright` in
exact rationals with the proof’s witness, $a = \tfrac{179}{180}\cdot\tfrac{2231}{61}$,
$D = 0$, $t = \tfrac{11}{60}$: the difference of `upright` is $5781979/7442$ and
$777 - 5781979/7442 = 455/7442$, as the issue says.

### Key 3: Two Orientations

```lean
theorem rational_two_angle_twenty {k : ℕ} (hk : 1 ≤ k) {β : ℝ} (h0 : 0 ≤ β) (h1 : β ≤ 1) :
    let h := fareyHeading k
    ∃ n : ℕ, Two h.1 h.2 n (box 0 0 ((k : ℝ) + β) ((k : ℝ) + β)) ∧
      PacksWithAngles n ((k : ℝ) + β) 2 ∧
      ((k : ℝ) + β) ^ 2 - 20 * (k : ℝ) ^ (2 / 3 : ℝ) ≤ n

theorem few_angles_do_not_waste_linearly : ¬FewAnglesWasteLinearly
```

- **Ranges.** Every natural $k \ge 1$ and real $\beta \in [0, 1]$, both ends included.
- **The tilt.** `fareyHeading k` is $(1, 0)$ for $k < 64$ and otherwise
  $\bigl((p^2 - 1)/(p^2 + 1),\; 2p/(p^2 + 1)\bigr)$ with $p = \lfloor k^{1/3}\rfloor$: a
  rational point of the circle from the triple $(p^2 - 1, 2p, p^2 + 1)$. It depends on
  $k$ and not on $\beta$, as the issue says.
  At $k = 64$ it is $(15/17, 8/17)$ (I9). No theorem says “rational”; the definition
  shows it.
- **`Two c s n R`** is a packing of $R$ in which every square has heading $(1, 0)$ or
  $(c, s)$. The theorem gives it and Daniel’s `PacksWithAngles … 2` together.
- **Below 64 there is no tilt.** For $k < 64$ the heading is upright (I8), so the
  packing is the grid, and the inequality holds because $20\,k^{2/3} \ge 2k + 1$. That
  stays true up to $k = 998$: the bound first falls below the grid’s worst waste at
  $k = 999$ ([F1](#findings)).
- **The refutation.** The proof of `few_angles_do_not_waste_linearly` takes $m = 2$ and
  $\beta = 1/2$ and uses `nearly_full`. I6 unfolds the negation: there are $m$ and
  $\beta \in (0, 1)$ such that for every $c > 0$ some packing with at most $m$ angles in
  side $k + \beta$ has more than $(k + \beta)^2 - ck$ squares.
  I7 reads the $20\,k^{2/3}$ bound for Daniel’s predicate alone.
  The package also keeps an earlier constant, 28 (`one_tilt_waste`).
- **What has no Lean statement.** $W_2$; and “independent”, which is not mathematics.

**Against Karakuş’s registered result, as facts.** This review decides no priority.

| Fact | Source |
| --- | --- |
| $W_2(L) \le 36\,L^{2/3}$ for $L \ge 4{,}000{,}000^3$, in Lean, at a commit of 22 December 2026, read by this repository’s watch on 23 December | A-045, now historical |
| The negative answer at $m \ge 2$ has been in `main`’s register since 26 December 2026 | Q-021 |
| $W_2(L) \le 5\,L^{2/3}$ for every $L \ge 0$, in Lean, reported in issue 1492 on 28 December and reviewed here on 30 December | A-048, V3/C1, its local Lean build still queued |
| $20\,k^{2/3}$ for $k \ge 1$, $\beta \in [0, 1]$: first public commit 2027-01-02T01:30:18Z, issue opened 01:54:36Z | this issue; it says nothing of when the proof was made |
| $5\,(k+1)^{2/3} \le 20\,k^{2/3}$ for every $k \ge 1$, so wherever both apply A-048’s inequality implies this one’s | `r1552_arithmetic.py` |
| The issue calls the two “concurrent” and Karakuş’s “tighter”, and says he “independently proved” it | the issue |
| What this theorem states and `main`’s record of A-048 does not: one explicit rational heading for each $k$, the same for every $\beta$ | `main`’s entry for the key; A-048’s Lean was not re-read here |

### Keys 4 and 5: 72 and 308

```lean
theorem seventy_two : Fits 72 (box 0 0 (8.9995628636 : ℝ) (8.9995628636 : ℝ)) ∧
    (8.9995628636 : ℝ) < 9

theorem first_board_308 : Fits 308 (box 0 0 (17.9932489569 : ℝ) (17.9932489569 : ℝ)) ∧
    (17.9932489569 : ℝ) < 18
```

Each is a conjunction: a packing in the stated side, and the side below the integer.
The decimal is a real literal.
I10 restates both for closed squares.
Each rests on one list of tiles and one `decide +kernel`:
`r72_ok : ok 89995628636000 r72 = true`, and the same for 308.

- **The side against `main`.** At 72 `main` holds $8.99956286358001$ exactly (T-532,
  Ender Bailey, issue 1467), $2.0 \times 10^{-11}$ below the Lean side.
  At 308 it holds $17.993248956823999$ (found by Evan Daniel, improved by Joost de
  Winter), $7.6 \times 10^{-11}$ below.
  So each theorem is a Lean proof of a statement `main` verifies with a slightly smaller
  side by exact arithmetic and not in a proof assistant.
- **The Lean side is padded.** By bisection with the source’s own checker, the least
  side at which `ok` accepts the 72 tiles is $8.9995628635886$; at $8.9995628635885$ it
  refuses. The theorem states $8.9995628636$, $1.14 \times 10^{-11}$ more.
- **The lineage the issue gives** is stated and not checked: that the authors obtained
  their 72 “independently” on 24 December 2026 by shrinking Joost de Winter’s layout of
  90, and that Ender Bailey posted the first public certificate on 26 December.
  Nothing public of the source is earlier than 2 January.

### Key 6: the Three Families

```lean
theorem delete_K {K : ℕ} (hK : 9 ≤ K) : Below (K ^ 2 - K) K
theorem delete_fewer {K : ℕ} (hK : 13 ≤ K) : Below (K ^ 2 - K + 1) K
theorem delete_two_fewer {K : ℕ} (hK : 18 ≤ K) : Below (K ^ 2 - K + 2) K
```

- **Ranges.** Every natural $K$ from the threshold on.
  `K ^ 2 - K` is natural-number subtraction, exact for $K \ge 1$. I11 reads the families
  at their thresholds, `Below 72 9`, `Below 157 13` and `Below 308 18`, and I12 turns
  `Below` into a closed packing in a side below $K$.
- **How.** `bank1` and `bank2` list 17 and 13 triples $(k, e, t)$: $k^2 + e$ squares in
  side $k + t/10^{10}$. `records1` and `records2` prove each from its tile list.
  `Gain.add` glues two such boards along a diagonal,
  `Gain a e → Gain b e' → Gain (a + b + 1) (e + e')`, and `gain_shift` carries a window
  of 13 consecutive sides to every larger one by gluing with the board of 157. So
  $j = 1$ holds from $K = 13$ by the 13 witnesses 157 to 601, $j = 2$ from $K = 18$ by
  the 13 witnesses 308 to 872, and $j = 0$ by 72, 90, 110, 132 and by dropping a square.
- **What has no Lean statement.** That the tiles were “quantized directly from the
  archive”. Measured here, each Lean side is between $1.7 \times 10^{-11}$ and
  $1.2 \times 10^{-10}$ above the exact side of the archive’s packing at the same count.

**The 30 witnesses, each decided here without Lean.** `r1552_lean_witnesses.py` reads
each tile list as text and hands it, as centres and half-angle tangents over $10^{13}$,
to the two exact routes at the side the Lean theorem states.
All 30 are accepted by both.

| $n$ | $K$ | $j$ | Lean side | Both routes here | Archive row | Lean minus archive | `main` | Lean minus `main` | `main` holds $< K$ |
| ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | --- |
| 72 | 9 | 0 | 8.9995628636 | accept | own | 1.990e-11 | 8.999562863581 | 1.999e-11 | yes |
| 90 | 10 | 0 | 9.9940387666 | accept | external | 1.711e-11 | 9.994038766583 | 1.713e-11 | yes |
| 110 | 11 | 0 | 10.9945661276 | accept | own | 9.724e-11 | 10.994566127503 | 9.768e-11 | yes |
| 132 | 12 | 0 | 11.9760483837 | accept | external | 9.653e-11 | 11.976048383604 | 9.659e-11 | yes |
| 157 | 13 | 1 | 12.9933026114 | accept | external | 5.670e-11 | 12.993302611344 | 5.678e-11 | yes |
| 183 | 14 | 1 | 13.9995801788 | accept | external | 6.370e-11 | 13.999580178737 | 6.375e-11 | yes |
| 211 | 15 | 1 | 14.9932696845 | accept | external | 1.046e-10 | 14.993269684394 | 1.063e-10 | yes |
| 241 | 16 | 1 | 15.9871170952 | accept | external | 4.967e-11 | 15.987117095151 | 4.976e-11 | yes |
| 273 | 17 | 1 | 16.9781193635 | accept | external | 6.985e-11 | 16.978119363431 | 6.989e-11 | yes |
| 307 | 18 | 1 | 17.9792309605 | accept | external | 1.160e-10 | 17.979230960384 | 1.161e-10 | yes |
| 308 | 18 | 2 | 17.9932489569 | accept | external | 7.430e-11 | 17.993248956824 | 7.600e-11 | yes |
| 343 | 19 | 1 | 18.9733527424 | accept | external | 8.051e-11 | 18.973352742316 | 8.400e-11 | yes |
| 344 | 19 | 2 | 18.9907340345 | accept | external | 8.028e-11 | 18.990734035767 | -1.266e-09 | yes |
| 381 | 20 | 1 | 19.9737635628 | accept | own | 1.146e-10 | 19.974739818808 | -9.763e-04 | yes |
| 382 | 20 | 2 | 19.9832940428 | accept | external | 3.364e-11 | 19.986581714339 | -3.288e-03 | yes |
| 421 | 21 | 1 | 20.967154021 | accept | external | 5.280e-11 | 20.967154020948 | 5.200e-11 | yes |
| 422 | 21 | 2 | 20.9813950372 | accept | own | 2.301e-11 | 20.982567797553 | -1.173e-03 | yes |
| 463 | 22 | 1 | 21.9659090116 | accept | own | 1.135e-10 | 21.967982466462 | -2.073e-03 | yes |
| 464 | 22 | 2 | 21.9768008363 | accept | external | 1.012e-10 | 21.976800836198 | 1.020e-10 | yes |
| 507 | 23 | 1 | 22.9597936863 | accept | own | 1.133e-10 | 22.960231303452 | -4.376e-04 | yes |
| 508 | 23 | 2 | 22.9770140759 | accept | own | 4.596e-11 | 22.978385399192 | -1.371e-03 | yes |
| 553 | 24 | 1 | 23.957096286 | accept | own | 7.201e-11 | 23.957096285922 | 7.800e-11 | yes |
| 554 | 24 | 2 | 23.9710928509 | accept | external | 6.470e-11 | 23.971092852232 | -1.331e-09 | yes |
| 601 | 25 | 1 | 24.9482332602 | accept | own | 2.878e-11 | 24.951055927620 | -2.823e-03 | yes |
| 602 | 25 | 2 | 24.9643243111 | accept | own | 7.496e-11 | 24.964324311014 | 8.600e-11 | yes |
| 652 | 26 | 2 | 25.9599969197 | accept | own | 6.134e-11 | 25.960793178892 | -7.963e-04 | yes |
| 704 | 27 | 2 | 26.9547118743 | accept | own | 5.679e-11 | 26.954730210327 | -1.834e-05 | yes |
| 758 | 28 | 2 | 27.9457915418 | accept | own | 1.134e-10 | 27.953419104906 | -7.628e-03 | yes |
| 814 | 29 | 2 | 28.9421513912 | accept | own | 1.184e-10 | 28.943234136948 | -1.083e-03 | yes |
| 872 | 30 | 2 | 29.9363064312 | accept | external | 8.724e-11 | 29.936306432567 | -1.367e-09 | yes |

- **Sixteen of the 30 are layouts the table marks external**, as the issue says: 90,
  132, 157, 183, 211, 241, 273, 307, 308, 343, 344, 382, 421, 464, 554 and 872.
- **Fourteen Lean sides are below what `main` holds**: 344, 381, 382, 422, 463, 507,
  508, 554, 601, 652, 704, 758, 814 and 872. Four of them, 344, 382, 554 and 872, are
  layouts the table credits to a public Kaggle register or the “public community
  baseline”, not to the authors.
- **$j = 2$ for $K = 19$ to $30$**, which `main`’s entry left unlooked: at each of 344,
  382, 422, 464, 508, 554, 602, 652, 704, 758, 814 and 872 `main` already holds a side
  below $K$, from the published partition’s verified witness or a registered bound (the
  last column). With 308 at $K = 18$ and T-163 for $K \ge 31$, every count of the $j = 2$
  family was below $K$ on `main` before this issue; what no entry of `main` states is
  the family as one theorem from $K = 18$. For $j = 0$ and $j = 1$ `main` has the
  statements from results of others, as its entry sets out.

## The Archive

**How a decimal file becomes an exact certificate.** Each packing is $n$ rows of a
centre and an angle in radians, as binary64 numbers.
The maintained adapter `kaggle-csv` (`devtools.upper_bound_reports`) reads each centre
as the exact dyadic rational the double is, and replaces each rotation by the rational
rotation whose half-angle tangent is $\tan(\theta/2)$ floored at 50 decimal places,
found by an outward-rounded interval enclosure.
It moves the least corner to the origin and takes as side the exact larger span of the
corners.
What is then decided is a rational packing within $10^{-49}$ of the one the file
describes, in its own exact side.
`run_case` gives that certificate to two exact routes that share no code,
`sqpack.witness.exact_verify` and `devtools.check_rational_witness_independent`, with
GMP rationals; each tests containment and every pair.
No tolerance enters.

**All 1,000 were read** (`receipts/archive-read.jsonl.gz`).

- Each `data/packings/NNNN.json` holds the same binary64 values as the rows of its count
  in `data/packings_1_to_1000.csv`, for all 1,000. The aggregate file has CRLF line
  ends; the adapter was given the rows with LF.
- 436 packings have every square upright, and they are exactly the 436 rows whose side
  equals `main`’s. `data/PROVENANCE.csv` marks 328 rows `strictly_own` and 672
  `external_baseline`.
- The exact side of the rational reading is at or below the `L` of the JSON file at 999
  counts and $4.7 \times 10^{-16}$ above it at 538; against the table’s 16-place
  `L_bound` it is above at 14 counts, by at most $5.2 \times 10^{-16}$. The sides are
  binary64, so this is rounding and no more.
- The issue’s $S = 22.0238746187$ is $\sum_n (L_n/\sqrt n - 1)$ over the files’ own `L`,
  recomputed in binary64 as $22.02387461869$.

**Against `main`.** For $n \le 324$ `main`’s side is the case record’s verified upper
bound. For $n \ge 325$ it is the least of the witness of the published partition
`corpus/n-325-1024/witnesses/v1` (manifest SHA-256 `f99bcc1a…44e5`, fetched and matched)
and every upper bound `frontier/results.yaml` registers at the count
(`receipts/against-main.json`).

| Rows | Below `main` | Equal | Above `main` |
| --- | ---: | ---: | ---: |
| `strictly_own`, $n \le 324$ (17) | 13 | 0 | 4 |
| `strictly_own`, $n \ge 325$ (311) | 274 | 0 | 37 |
| `external_baseline`, $n \le 324$ (307) | 2 | 171 | 134 |
| `external_baseline`, $n \ge 325$ (365) | 67 | 265 | 33 |

- **Own rows below `main`, $n \le 324$ (13):** 229, 238, 239, 264, 266, 269, 270, 271,
  272, 298, 303, 305, 306.
- **Own rows not below `main` (41).** 72, 110, 295 and 304 for $n \le 324$, by
  $8.5 \times 10^{-14}$, $4.4 \times 10^{-13}$, $9.98 \times 10^{-10}$ and
  $4.1 \times 10^{-12}$. For $n \ge 325$: 330, 334, 341, 457, 460, 509, 539, 548, 553,
  556, 591, 593, 602, 635, 648, 653, 654, 678, 693, 735, 736, 746, 755, 757, 789, 802,
  817, 847, 862, 907, 925, 929, 932, 934, 982, 984, 992, each above a registered bound
  of `main` (T-556 to T-601), 34 of them by less than $10^{-9}$ and three by more: 539
  by $2.6 \times 10^{-3}$, 635 by $9.5 \times 10^{-4}$ and 736 by $3.8 \times 10^{-3}$.
- **External rows below `main` (69).** 109 and 237, by $2.0 \times 10^{-12}$ and
  $3.3 \times 10^{-12}$; and 67 counts from 329 on, listed with the rest in
  `receipts/below-main.tsv`. They are packings the table credits to others, mostly to a
  “public community baseline”; none was decided here.
- **Own rows below `main`, $n \ge 325$ (274):** listed in `receipts/below-main.tsv` with
  `main`’s side, its holder and the margin.
  The least margin is $1.6 \times 10^{-12}$ and the median $2.4 \times 10^{-3}$; nine
  are under $10^{-6}$.

**Decided exactly here.**

| $n$ | Table’s tier | Exact side, 12 places up | `main` | `main` minus side | Both exact routes | Least pair gap |
| ---: | --- | ---: | ---: | ---: | --- | ---: |
| 229 | strictly own | 15.644747993923 | 15.649818082210 | 5.070e-03 | accept | 6.40e-15 |
| 238 | strictly own | 15.923852494190 | 15.924106785322 | 2.543e-04 | accept | 2.22e-14 |
| 239 | strictly own | 15.946326239088 | 15.948443327301 | 2.117e-03 | accept | 3.20e-12 |
| 264 | strictly own | 16.768613097162 | 16.770288527716 | 1.675e-03 | accept | 2.13e-14 |
| 266 | strictly own | 16.820400878351 | 16.823028750757 | 2.628e-03 | accept | 2.16e-14 |
| 269 | strictly own | 16.889711137408 | 16.889730073596 | 1.894e-05 | accept | 2.24e-14 |
| 270 | strictly own | 16.926919633121 | 16.927314216352 | 3.946e-04 | accept | 8.72e-15 |
| 271 | strictly own | 16.943123906801 | 16.945502780446 | 2.379e-03 | accept | 8.66e-15 |
| 272 | strictly own | 16.964268022064 | 16.965501175831 | 1.233e-03 | accept | 1.10e-14 |
| 298 | strictly own | 17.775197488062 | 17.776880389306 | 1.683e-03 | accept | 8.66e-15 |
| 303 | strictly own | 17.895926158263 | 17.901789273154 | 5.863e-03 | accept | 4.05e-14 |
| 305 | strictly own | 17.942011312667 | 17.945755838742 | 3.745e-03 | accept | 9.80e-15 |
| 306 | strictly own | 17.961020280368 | 17.962897893543 | 1.878e-03 | accept | 1.56e-14 |
| 626 | strictly own | 25.511048764318 | 25.512390874152 | 1.342e-03 | accept | 4.58e-13 |
| 295 | strictly own | 17.692388156424 | 17.692388155426 | -9.979e-10 | accept | 2.00e-11 |
| 304 | strictly own | 17.918005472830 | 17.918005472826 | -4.141e-12 | accept | 2.39e-13 |
| 72 | strictly own | 8.999562863581 | 8.999562863581 | -8.527e-14 | accept | 9.55e-15 |
| 110 | strictly own | 10.994566127503 | 10.994566127503 | -4.426e-13 | accept | 4.11e-14 |

- **The sixteen counts of the brief are all valid packings.** Thirteen are below
  `main`’s verified upper bound; 626 is below the partition’s witness, $25.512390874152$
  (avazaku), by $1.34 \times 10^{-3}$; 295 and 304 are valid and above `main`. 72 and
  110, the authors’ other two rows at $n \le 324$, are valid and above `main` too.
- **The extension.** After those, the authors’ rows below `main` were taken in
  increasing $n$. 62 of the 274 at $n \ge 325$ were decided, every one up to $n = 502$
  and also 504, 506, 508, 530, 537, 540, 542, 546, 551, 555, 626; the least margin below
  `main` among all rows decided is $1.6 \times 10^{-12}$. The run was still going when
  this was written.
- **Every packing decided was accepted by both routes**: 79 of 79. The least pair gap
  among them is $4.0 \times 10^{-16}$, and every one has a corner on a wall, as a side
  measured from the corners must.
  The receipts are `receipts/runs/` and `receipts/exact-checks.tsv`.
- **Not decided:** the 212 own rows below `main` from $n = 503$ to $999$, which are
  listed in `receipts/below-main.tsv` with “not decided”; the 69 external rows below
  `main`; the 37 own rows above `main` at $n \ge 325$; and the rows at `main`’s side or
  above it. Each was read and measured, and none was put through the exact routes.

**Other open reports at these counts.**

- **266.** Issue [#1553](review-2027-01-02-fleck-1553-s266-upper-bound.md), opened 41
  minutes after this one, reports $s(266) \le 16.822244266446$ with an exact
  certificate, verified in its own review.
  The archive’s packing at 266 is valid by both exact routes here, in exact side
  $16.820400878351$ rounded up at 12 places: $1.843 \times 10^{-3}$ below that claim and
  $2.628 \times 10^{-3}$ below `main`’s $16.823028750757$. That review enclosed the same
  file by intervals; this one decides it exactly.
- **909.** A queued result of issue 1488 states $s(909) \le 30.634150925375$, which is
  $3.7 \times 10^{-4}$ below the archive’s side there.
- **Twenty other counts** at which a queued result’s claim text states a side are above
  the archive’s: 303 (issue 1488, $17.899304964225$), 366, 627, 730, 738, 754, 785, 786,
  809, 818, 842, 851, 856, 874, 877, 901, 917, 962, 966 and 990. This reading sees only
  sides written out in a claim’s text.

**The issue’s own count of improvements** is measured against files this review did not
read: 328 over the authors’ baseline of 16 December, 54 of them below a community
snapshot `v106` of 24 December, and 18 below “the current Square Packing Atlas
`index.json`”, which is Evan Daniel’s. Against `main`, the figures are those above.

**The source’s verifier was not run.** The issue describes it as a “standalone 60-digit
decimal Python verifier … not a Lean or interval-arithmetic proof of the decimal-radian
files”, which is accurate: nothing in either Lean package reads a file of `data/`. The
“Lean-verified exact rational $\le 12n$ diagonal-cell verifier” is
`lean/SquarePacking/SpatialVerifier.lean`; that package built and replayed here, and its
statements were not read.
At the pin the CI workflow runs the Python verifier in `--mode float64`, where the
issue’s command is `--mode all --decimal-prec 60`, and builds `lean/` only.

## Credit in the Table

`data/PROVENANCE.csv` names a person or account on 31 of its 672 external rows and
credits the other 641 to `Public community baseline (Dec. 2026 merged archive /
SquareMath & Kaggle)`, which names nobody.
The 31, set beside the holder of `main`’s bound at the same count, as names read and not
as lineage decided:

| Table’s credit | Counts | `main`’s holder at the count |
| --- | --- | --- |
| Joost de Winter (13) | 127, 211, 232, 308, 409, 461, 464, 533, 544, 549, 581, 861, 902 | de Winter’s registered entries at the nine from 409 on; case records at the other four |
| Alessandro Daldossi (6) | 343, 421, 497, 876, 937, 1000 | T-596 and T-593, entries of de Winter’s issues 1278 and 1269 |
| Sargis Khachatryan / avazaku (2) | 373, 737 | T-598 (de Winter, issue 1302); T-595 (Kaggle layouts refined in issue 1271) |
| Cosm0rder / cosmorin (2) | 380, 920 | the partition’s witness (avazaku); T-601 (goodpjw2008’s register, issue 1362) |
| “Public Kaggle community register” (3) | 365, 382, 598 | the partition’s witnesses |
| fhjzwh; Cosm0rder / goodpjw2008; prvsiyan v208; cubres / prvsiyan / jazivxt (1 each) | 592, 731, 810, 812 | T-593 (de Winter); T-599 (de Winter); the partition’s witness (malyshevdanil); T-561 (prvsiyan) |
| “Joshua Levy (The Squares Project / CC BY 4.0, Dec. 2026)” (1) | 489 | the partition’s witness (Sergio Fernández Rubio), $1.98 \times 10^{-3}$ above the table’s side |

- **308.** The issue says “including E. Daniel’s $n = 308$”; the table says
  `Joost de Winter (public GitHub certificate, Dec. 2026)`; `main`’s case record says
  found by Evan Daniel and improved by Joost de Winter (issue 1277, 16 December 2026).
  The archive’s side there is $1.7 \times 10^{-12}$ above `main`’s.
- **Where the names differ** (Daldossi, avazaku, fhjzwh and goodpjw2008 against entries
  of de Winter’s issues), a registered refinement of someone’s public layout would
  produce exactly this, and neither file says which it is.
  Nothing here decides it.
- **The 265 external rows at $n \ge 325$ that equal `main`’s side** are all upright
  grids, credited on `main` to the canonical integer grid.
- **489** is credited to this project and is below the partition’s witness; no
  registered bound of `main` at 489 was found by the comparison.

## Controls

**On the exact routes** (`receipts/exact-checks.tsv`).

| Control | Counts | Both routes |
| --- | --- | --- |
| second square replaced by a copy of the first | 72, 229, 238, 239, 266, 626 | refuse, 6 of 6, with pair gap $-1$ |
| first square moved out of the box by the side and 2 | 72, 229, 238, 239, 266, 626 | refuse, 6 of 6 |
| side lowered to exact wall contact, then $10^{-30}$ further | 72, 229, 238, 239, 266 | accept at contact and refuse past it, 5 of 5 |
| tightest pair closed to exact contact, then $10^{-30}$ further | 72, 229, 238, 239 | accept at contact and refuse past it, 4 of 4 |
| the same | 266 | refuse at contact and past it: not a sharp test here |

Twenty-two altered packings, each refused by both routes.
Nine of the ten sharp ones are refused at a distance of $10^{-30}$ and accepted at
contact, so the routes neither tolerate nor over-refuse.
**The tenth tests nothing sharp.** At 266 the square the control moves lies against a
wall, and closing its pair, a gap of $2.2 \times 10^{-14}$, pushes it
$8.5 \times 10^{-15}$ out of the box; both routes refuse that at contact on containment,
correctly. The control is the maintained one and was not altered to make the case pass.

**In Lean** (`receipts/control-*.txt`).

| Control | Result |
| --- | --- |
| a false theorem closed by `sorry` | the axiom print names `sorryAx` |
| the source’s check of its 72 tiles, restated | compiles |
| the side lowered by $10^{-4}$ | “Tactic `decide` proved that the proposition … is false” |
| the second tile replaced by a copy of the first | the same refusal |
| the first tile moved $10^{-4}$ out of the box | the same refusal |
| the list reversed | the same refusal |

## The Later Commit `00a0cf4`

A comment on the issue of 2027-01-02T03:37Z announces `v1.0.1` at
`00a0cf44a210dfdc50a3e62af7d01a21b3e70642`. This review stays on the pin.
The later commit was read as a diff, and its one changed Lean file was built.

- **The diff.** Eleven files, 137 lines in and 24 out: the CI workflow (which now also
  builds `lean-asymptotic/`), `.zenodo.json`, `CITATION.cff`, three READMEs, three new
  images, one line of `lean-asymptotic/audit.sh`, and
  `TwelveAndAHalf/Layer1_FanObstruction.lean` (73 lines in, 11 out).
  **No file under `data/` changed.**
- **The build.** With that one file replaced, `lake --wfail build` rebuilt 10 modules in
  106 s and exited 0; the changed module and `Layer16_TwelveAndAHalf` replay in the
  kernel; the pin’s file was then restored and rebuilt, and the 1,081 files match their
  digests again.
- **What the obstruction states at each commit.** At the pin, `no_fan_below_64` is the
  statement quoted [above](#key-2-the-width-obstruction), with the hypothesis
  `Fan a (s / c) B t D m N`. At `00a0cf4` that theorem keeps its statement word for
  word, and a second one, `no_free_fan_below_64`, states the same with
  `FreeFan a (s / c) B t D m N` in place of `Fan`. `FreeFan` has six of `Fan`’s seven
  fields: it omits `tall`, $m_b(1 - \cos t_b)(1 - \sigma t_b)/\sigma + 1 \le N_b$, the
  condition that a strip has rows enough to complete its turn.
  `FreeFan.ofFan` shows a `Fan` is a `FreeFan`, so the new theorem implies the old.
- **Reading.** The hypothesis dropped is the one `strip_fits` and `Fan.fits` use to show
  a fan is a packing. So the new theorem bounds the same arithmetic count for more
  parameter families, including families no theorem shows to be packings; for packings
  it says what the old one said.
  At the pin the single-strip inequality, `strip_le_upright`, already had no such
  hypothesis. All of `no_free_fan_below_64`, `free_end_le_upright`,
  `free_fan_le_upright`, `no_fan_below_64`, `twelve_and_a_half` and `bridge` print the
  three standard axioms at `00a0cf4` (`receipts/v101-statements.txt`).

## Findings

None is an error in a Lean statement, and no packing decided here is invalid.

**F1. Each asymptotic bound is vacuous below a threshold, and the archive lies below one
of them.** $12.5\,x^{3/5}$ is at least the upright grid’s waste for $x < 97$;
$\sqrt n + 6.26\,n^{-1/5} \ge \lceil\sqrt n\rceil$ for $n \le 9{,}613$; and
$20\,k^{2/3} \ge 2k + 1$ for $k \le 998$, with no tilted square at all for $k < 64$. The
statements are true as written.
A register row that cites them should not be read as a bound at any count of the
archive.

**F2. Two sentences of prose in the Lean file have no theorem.** The header of
`Layer1_FanObstruction.lean` says the obstruction “applies to every board of side at
most 64, hence to all `n ≤ 4096`”, and the docstring of `no_fan_below_64` says “this
covers all `n ≤ 4096`”. The theorem is about fans and columns in a trapezoid; no
statement mentions a board, a square container or $n$. The issue’s own limit is the
accurate one.

**F3. The gain $455/7442$ is arithmetic outside Lean.** `strip_wins` states a strict
inequality. The figure is right: it was recomputed here in exact rationals.

**F4. $W$, $W_2$ and $s$ are not defined in Lean.** The theorems are the existence
forms. Nothing is lost, and a reader comparing with Daniel’s `minSide` or with Karakuş’s
`minimumWaste` should know the bridge is a line of prose.

**F5. The issue’s “below the Atlas” is not “below `main`”.** Of the six counts it names,
295 and 304 are above `main`’s verified bounds.
Of the 328 `strictly_own` rows, 41 are not below what `main` holds: for 38 the
difference is under $10^{-9}$, and at 539, 635 and 736 a registered bound of `main` is
lower by $10^{-3}$ or so.
At 553 and 602, both among the 30 Lean witnesses and both marked `strictly_own`,
`main`’s T-571 is lower by about $10^{-11}$.

**F6. The credit at 308 is stated three ways** (issue, table, `main`), as
[above](#credit-in-the-table).
The Lean witness at 308 is by the table’s own account an external layout, as are 15 more
of the 30.

**F7. 641 external rows name no author.** The table’s “public community baseline” is a
provenance class and not a credit.
The data licence excepts rows “explicitly attributed to their original public authors”;
whether a row credited to a class falls under CC BY 4.0 or under the exception is not
stated.

**F8. `LICENSE-DATA` carries a placeholder.** Its suggested attribution names Don Yin
alone, a title that is not the repository’s, and “Zenodo Concept DOI:
10.5281/zenodo.[TBD]”. The issue gives `10.5281/zenodo.25873520`, which could not be
read here.

**F9. Two READMEs disagree at the pin.** `lean/README.md` says `lean-asymptotic/` has
“29 modules, 860 audited theorem constants”; `lean-asymptotic/README.md` says 35 and
1,050, which is what the sweep here counts.

**F10. CI at the pin does less than the issue’s commands.** It builds `lean/` only and
runs the Python verifier in `--mode float64`. The later commit adds the second package.

**F11. The MIT notice on the copied definitions is reworded.** `Atlas.lean` reads
“Copyright (c) Evan Daniel and Square Packing Atlas contributors”; the upstream
`LICENSE` reads “Copyright (c) 2026 Evan Daniel”.

**F12. The toolchain is a release candidate**, `v4.37.0-rc1`. The build and the replay
are for that toolchain and Mathlib at `31ce06ea`.

## What Did Not Go to Plan

- **The record’s entry compared 626 with a dated row.** It gave `main`’s side at 626 as
  $25.535533905933$; the published partition holds $25.512390874152$ there.
  The archive is below both.
- **The entry counted five external rows below `main` at $n \le 324$** from the table’s
  `L_bound`: 37, 41, 50, 109 and 237. By exact side only 109 and 237 are.
- **Six first runs of this review’s programs failed and were corrected**: a root check
  that looked for the wrong directory; the CRLF line ends of the aggregate file;
  algebraic sides in 30 case records and then in 9 partition entries (read now at their
  decimal value, with its width; none lies within that width of an archive side); a Lean
  control that used a function the tile type does not support; and a missing import in
  the sweep of `lean/`. The Lean-witness table first took its differences from sides
  rounded at 12 places and was rerun with exact ones.
  The receipts are from the final runs.
- **The first receipts of the sharp controls cut each exact rational at 44 characters.**
  They were rerun at 72, 229 and 266 with the values kept, and added at 238 and 239; the
  verdicts are the same, and the first lines are kept under `receipts/superseded/`. The
  rerun is what showed why the pair control at 266 is refused at contact
  ([Controls](#controls)).
- **The Zenodo record** answered HTTP 429 to one request at 04:23Z and was not asked
  again.
- **The exact checks did not reach every row**; the scope is stated
  [above](#the-archive).

## What Remains

- **The proofs.** Lean checked them; nobody here read them.
- **A second reading of the definitions**, by a reader who is not this one.
- **The manuscript**, once it has an arXiv identifier, and the Zenodo deposit.
- **The rest of the archive**: 212 of the authors’ rows below `main`, at about 0.6 ms of
  CPU per pair, some 11.1 CPU-hours with the same program; and the 69 external rows
  below `main`, if their credit is settled.
- **The `lean/` package’s statements**: $s(5) = 2 + 1/\sqrt 2$ (`exact_five`), the
  blocking-point lower bounds and the verifier’s soundness.
  They built, replayed and rest on the standard axioms; they are not among the seven
  keys and were not read.
- **The quarter-turn theorem** (`quarter_turn_squares`, $n \bmod 4 \le 1$ for a packing
  invariant under a quarter turn), which the release states and the issue does not.
- **The source’s CI runs**, which this session’s network does not serve.

## Cost

| Part | CPU |
| --- | ---: |
| Toolchain, packages and Mathlib’s cache | 120 s |
| The two builds at the pin | 630 s |
| Kernel replay of 45 modules | 323 s |
| Probes, instances and Lean controls | about 120 s |
| The one file of `00a0cf4`, built and restored | 290 s |
| Reading 1,000 packings and comparing with `main` | about 80 s |
| The 30 Lean tile lists on the exact routes, run twice | 372 s |
| The exact checks and controls of the archive | 4,653 s |
| The first runs of the sharp controls, superseded | 306 s |
| **Total** | **6,894 s, 1.9 CPU-hours** |

The budget for the item was 12 CPU-hours and the cap 40. Two cores were used throughout.
This repository’s own validation is not counted.

## Questions for the Owner

This lane decides none of them.

1. **What of the seven keys is registered, and as what?** Three are asymptotic theorems
   in Lean with a local build and replay; three are Lean proofs of statements `main`
   already verifies or holds from others; one is an archive.
2. **Does the $12.5\,x^{3/5}$ bound enter Q-005’s record**, beside A-048 and A-053, and
   at which rung? It has what A-048 still waits for, a local build and kernel replay, and
   it has one AI reviewer’s reading of its definitions and no reading of its proof.
3. **How is the two-orientation bound recorded against A-048?** The dated facts are in
   [the table](#key-3-two-orientations); this review orders nothing.
   Is it a formalization entry, a sentence on A-048 and Q-021, or nothing?
4. **Is the width obstruction a registrable result?** It is a theorem about one
   construction family, and `main` states no other obstruction of the kind.
5. **How does report order read an archive?** The issue names six counts; the archive
   holds 287 rows below `main`. At 266 it precedes issue 1553 by 41 minutes with a
   smaller side; at 303 it is below the queued claim of issue 1488; at 909 that claim is
   below it. Is an unnamed count of an archive a report at that count, and from when?
6. **Which counts are registered from the archive, and on what evidence?** 75 rows below
   `main` are decided exactly here; the rest are not.
   Do the undecided ones wait for a run of the same program?
7. **Do the fourteen Lean sides below `main` count as verified upper bounds?** They are
   proved in Lean and verified here by both exact routes; four are layouts the table
   credits to others.
8. **Credit.** The issue asks for “Don Yin … and Shengyuan Cai …, equal contribution”,
   with AI assistance disclosed and no assistant named.
   How is that recorded, and how are the external rows credited where the table names a
   class and not a person?
9. **Is the source retained**, under which of its two licences and the exception for
   external rows; does `Don-Yin/squares-in-squares` join the watch list; and who answers
   the authors? This lane posted nothing.

## Questions for the Authors

1. Would you state the obstruction’s reach to boards and to $n \le 4096$ as a theorem,
   or take the sentence out of the module header?
2. Is the proof of the $20\,k^{2/3}$ bound dated anywhere public before 2 January?
3. Which public file is each “public community baseline” row taken from, and whose
   packing is it?
4. Which of the three credits at 308 is the one you mean?
5. At 295 and 304, and at 539, 635 and 736, were the smaller public sides known to you
   when the rows were marked `strictly_own`?
6. Is `10.5281/zenodo.25873520` the deposit of `4dac0f8` exactly?

## What I Ran

| Run | Printed | CPU |
| --- | --- | ---: |
| `r1552_setup.sh`: elan, Lean 4.37.0-rc1, nine packages, Mathlib’s cache | exit 0; 9,133 cache files; manifest unchanged | 120 s |
| `r1552_build.sh`, both packages, offline | exit 0 twice; 23 and 7,243 jobs; no warning | 630 s |
| `r1552_probe.sh replay core`: `leanchecker` on each module | 35 of 35 and 10 of 10 | 323 s |
| `r1552_axioms.lean`, `r1552_all_axioms.lean`, `r1552_all_axioms_core.lean` | 81 of 81; 1,400 and 1,452 constants; three axioms | 5 s |
| `r1552_statements.lean` | 40 statements, 12 again with types shown, 42 definitions | 2 s |
| `r1552_instances.lean` | exit 0; 17 theorems | 2 s |
| the Lean controls | `sorryAx` named; 1 accepted and 4 refused; least side by bisection | about 100 s |
| `r1552_v101.sh` | exit 0; 10 modules rebuilt; two replayed; pin restored | 290 s |
| `r1552_archive_read.py`, `r1552_against_main.py` | 1,000 read; the table of four rows above | about 80 s |
| `r1552_lean_witnesses.py … check` | 30 of 30 accepted by both routes | 372 s |
| `r1552_check.py` through `r1552_queue.sh` | 79 of 79 accepted; 22 altered packings refused | 4,653 s |
| `r1552_arithmetic.py` | $455/7442$; thresholds 97, 9,614 and 999 | under 1 s |

## Reproduction

The packet’s
[README](../../../packing/resources/web/yin-cai-1552-review-2027-01-02/README.md) gives
the commands in order, from a clone of the source at `4dac0f8`, and what each printed.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
