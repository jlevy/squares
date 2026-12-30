# Hakan Karakuş’s Square-Packing Repository at fb09846

This packet retains part of
[Hakkush-07/square-packing](https://github.com/Hakkush-07/square-packing/tree/fb098468dd0c894b28db1ca261bce46affb1d104)
at `fb098468dd0c894b28db1ca261bce46affb1d104` (committed 2026-12-29T22:41:36Z, “lim
c*(k)/k^(3/8) result, and reorganization of the papers and documents”, one commit past
`67b915f`). Issue [#1505](https://github.com/jlevy/squares/issues/1505) pins this commit.
Lane `lane-bk-1230` fetched it on 30 December 2026 at 02:37 UTC, when it was the head,
by a blob-filtered clone with a sparse checkout of the 26 files below.

## What the Source Claims

As the issue states them; nothing here has been reviewed or built.

- **The sharp lower bound (A-049).** With no hypothesis,
  $\liminf_{k\to\infty} D(k)/k^{3/8} \ge 64/18^{3/8} = 21.649744958\ldots$, where
  $D(k) = c^\ast(k) + 1$ is the fewest deletions from a $k \times k$ grid that let the
  rest fit in a strictly smaller square, and the same bound for $c^\ast(k)$.
  `SquarePacking.Deficiency.WallSequence.critical_le_liminf` and
  `SquarePacking.Deficiency.SharpLimit.grid_liminf`. Its consequence
  $s(k^2 - \lfloor 21k^{3/8}\rfloor) = k$ for all sufficiently large $k$ is
  `SharpLimit.below`.
- **The limit (A-050).** $\lim_{k\to\infty} c^\ast(k)/k^{3/8} = 64/18^{3/8}$
  (`SharpLimit.grid_limit`, and `deficiency_limit` for $D(k)$), under the explicit
  hypothesis $\limsup c^\ast(k)/k^{3/8} \le 64/18^{3/8}$.
  `SharpLimit.grid_limsup_of_hosono` derives that hypothesis from Hiroaki Hosono’s
  Theorem 2 of [#1249](https://github.com/jlevy/squares/issues/1249), taken as the
  eventual inequality
  $c^\ast(k) \le 64(\sqrt2/6)^{3/4}k^{3/8} + Ck^{7/20}$ for some constant $C$; the record
  holds that theorem as A-024. Under the same hypothesis,
  $s(k^2 - \lfloor 22k^{3/8}\rfloor) < k$ for all sufficiently large $k$
  (`SharpLimit.above`).

The issue says the argument gives no explicit starting value of $k$. The same module
also states consequences the issue does not mention: $\limsup K(d)/d^{8/3} \le 9/32768$
for the fixed-deletion thresholds $K(d)$, with no hypothesis, and under the hypothesis
$K(d) \sim (9/32768)d^{8/3}$, $K(d+1)/K(d) \to 1$ and a Cesàro mean of the gaps.

The commit changes 412 files (+38,663/−1,247), 333 of them new and 318 of those under
`SquarePacking/Deficiency/`.

## Credit and AI Assistance

The issue asks credit for Hakan Karakuş for the lower bound and for Hiroaki Hosono
(wand125) for the upper bound, and says: “I used ChatGPT and Codex in developing the
argument and formalizing it in Lean.” The README says: “ChatGPT assisted in developing
the mathematical arguments. Codex assisted with the Lean formalization.”
The manuscript says “AI assistance was used in developing and revising this manuscript
and its Lean formalization”, cites Hosono’s Theorem 2 and §10 at `b4ed31570159` and
Sungjoon Ryu’s upper exponent, and adapts Karakuş’s own manuscript at `67b915fc4a47`.

## Licence

Apache-2.0 for the original Lean source, scripts and build configuration (`LICENSE`); CC
BY 4.0 for the manuscripts and their sources, the README, the original Markdown and the
original figures (`LICENSE-CC-BY-4.0`), by Hakan Karakuş. No file retained here is
another author’s.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Retained under [square-packing/](square-packing/): 26 files,
2,071,350 bytes, namely

- the README, both licences, the build pins (`lean-toolchain`, `lakefile.toml`,
  `lake-manifest.json`) and the CI workflow `.github/workflows/verify.yml`;
- the manuscript `papers/the-limiting-grid-deficiency-in-square-packing`, as LaTeX
  (SHA-256 `9a48f7eb…d688a7`) and PDF (575,806 bytes, SHA-256 `416ab8c0…7946bd`);
- the proof outline `docs/grid-deficiency.md` and `docs/verification.md`, whose section
  “The limiting grid deficiency” tabulates each claim’s inputs;
- the 12 Lean files under `SquarePacking/` that state the linked theorems and the
  definitions they use: `Geometry/Basic.lean` (the packing model),
  `Deficiency/Basic.lean` (`minimumSide`, `strictPackingNumber`, `packingDeficiency`,
  `cStar`), `Deficiency/WallSequence.lean`, `Deficiency/SharpLimit.lean`,
  `Deficiency/SharpLimit/Bounds.lean`, `Deficiency/Wall.lean` (`critical`),
  `Deficiency/Coefficients/Limits.lean`, `Deficiency/Asymptotics.lean`, and
  `Thresholds/Basic.lean`, `Growth.lean`, `Endpoints.lean` and `Numerical.lean`; and
- `verification/Signatures.lean` (SHA-256 `4e5fd4ad…dd8507`; lines 5899 to 5957 are the
  statements with their exact hypotheses), `verification/Axioms.lean` and
  `verification/Imports.lean`.

[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) is the
manifest and [acquisition/sources.json](acquisition/sources.json) the record.
The rest of the tree, 3,235 files and 2,578 of them Lean, is pinned by the commit.
No program of the source ran.

## Checks Made Here

By reading only; nothing of the source was built or run.

**The import closure.** [receipts/lean-closure.json.gz](receipts/lean-closure.json.gz) is
`devtools.lean_closure` run on the clone’s Git objects for
`SquarePacking.Deficiency.SharpLimit`: 1,168 project modules (1,164 under
`SquarePacking/` and four of Evan Daniel’s vendored `AboveInt` modules), 128,118 lines,
5,977,227 bytes, Mathlib the only external root, nothing missing, and no occurrence of
any of the twelve kernel-escape tokens. Build pins: `leanprover/lean4:v4.36.0` and
Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`. The closure holds none of
`Deficiency.Coefficients.Paths`, `Charging`, `Middle` or `Blocks`, as
`verification/Imports.lean` says. The whole library’s root, `SquarePacking`, has 2,559
modules and 289,291 lines with no escape token, by the same tool; that run’s output is
not retained.

**The statements against the issue.** `cStar k` is the greatest $c \le k^2$ with
`minimumSide (k ^ 2 - c) = k`, and `packingDeficiency k` is $k^2$ less the greatest
count that fits below side $k$; `packingDeficiency_eq_cStar_add_one` gives
$D(k) = c^\ast(k) + 1$ for $k \ge 1$. `minimumSide n` is the least side of a square
holding $n$ closed unit squares at any centre and angle with disjoint open interiors.
These are the issue’s definitions. “For all sufficiently large $k$” is `∀ᶠ k in atTop`,
with no threshold named. The lower bounds take no hypothesis; every limit statement
takes `upper`, and the only route to it in the source is the inequality above, which
is the one-sided form of the estimate A-024 records for Hosono’s Theorem 2, with the
same coefficient (`hosono_coefficient` equates $64(\sqrt2/6)^{3/4}$ and
$64/18^{3/8}$). The axiom audit, as written and not run here, expects `propext`, `Classical.choice`
and `Quot.sound` for each of the 149 `SharpLimit` and `WallSequence` theorems it names.

## Compressed Files

| Stored File | Origin | Git Blob of Original | SHA-256 of Original |
| --- | --- | --- | --- |
| `receipts/lean-closure.json.gz` | receipt | `3e70f371d7571f8bf81411e3fe84795525e26a7b` | `89d3799d04e6caa0c6ba0e40894d546ec77070cfb1cde73848f1ca1d2104952c` |

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
