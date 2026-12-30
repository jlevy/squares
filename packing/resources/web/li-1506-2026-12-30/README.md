# Xingchen Li’s Square-Packing Repository at 4070f3c

This packet retains
[lixc21/square-packing](https://github.com/lixc21/square-packing/tree/4070f3cc76f126a5db341c4f28f7589e13ab83e0)
at `4070f3cc76f126a5db341c4f28f7589e13ab83e0` (committed 2026-12-30T03:15:06Z, “Initial
release: three-phase wasted area for 2D unit-square packing”), the repository’s only
commit. Issue [#1506](https://github.com/jlevy/squares/issues/1506) pins it. Lane
`lane-bo-1230` fetched it on 30 December 2026 at 03:42 UTC, when it was the head, by a
blob-filtered clone, and retained every file but `.gitignore`.

## What the Source Claims

As the issue states them; nothing here has been reviewed or built.
The source writes $W_2(L)$ for what the record calls $W(L)$, the least wasted area of
unit squares at any angle in a square of side $L$; the record’s $W_2$ is two-orientation
waste. Put $G(k,\delta) = \max(k^{3/8}, k^{6/11}\delta^{3/11}, k^{3/5}\delta^{2/5})$.

- **The three-phase theorem (A-051).** For every integer $k \ge 2$ and every
  $0 < \delta \le 1/2$, $c\,G(k,\delta) \le W(k-\delta) \le C\,G(k,\delta)$. The manuscript
  states $c = 10^{-20}$ and $C = 10^6$ (Theorem 1.1 and Corollary A.1). The Lean entry
  theorem `SquarePacking.main_three_phase_theorem` states it with the rationals
  $c_{\mathrm{lb}} \approx 8.2251 \times 10^{-171}$ and $C_{\mathrm{ub}} = 2 \times 10^{24}$,
  and `main_three_phase_packing_theorem` states it per packing.
- **The intermediate phase.** By the theorem, $W(k-\delta) = \Theta(k^{6/11}\delta^{3/11})$
  for $k^{-5/8} \le \delta \le k^{-3/7}$, the band where that term of $G$ is the largest.
  This is the profile Hakan Karakuş proposed in his December notes.
- **Q-004 (A-052).** At $\delta = 1/2$ and $k + 1$ in place of $k$, $W(k + 1/2) \ge
  10^{-20} k^{3/5}$ for every $k \ge 1$ in the manuscript, and
  $W(k + 1/2) \ge 2^{-2/5} c_{\mathrm{lb}} k^{3/5} \approx 6.2335 \times 10^{-171} k^{3/5}$
  from `SquarePacking.minWastedArea_three_fifths_lb`.
- **Q-005 (A-053).** $W(x) \le 10^6 x^{3/5}$ for every real $x \ge 1$ in the manuscript.
  In Lean, $W(k-\delta) \le C_{\mathrm{ub}} k^{3/5}$ for $k \ge 2$ and
  $0 < \delta \le 1/2$ only (`explicit_three_fifths_ub` and
  `minWastedArea_three_fifths_ub`).
- **Q-010 (A-054).** The manuscript states $c^\ast(k) \ge 5 \times 10^{-19} k^{3/8}$ for
  every $k \ge 2$, from Phase I. In Lean, `SquarePacking.phase_I_lower_bound` gives
  $W(k-\delta) \ge c_{\mathrm{phase1}} k^{3/8}$ with
  $c_{\mathrm{phase1}} \approx 2.5248 \times 10^{-93}$. The issue leaves open whether
  $c^\ast(k)/k^{3/8}$ converges.

## Credit and AI Assistance

The issue asks credit for Xingchen Li for the uniform three-phase theorem, the
intermediate phase, both transition boundaries and the explicit constants. It names the
work it builds on: Erdős and Graham, Roth and Vaughan, Chung and Graham, Bui, McClenagan,
Ryu, Karakuş’s $c^\ast(k) = \Omega(k^{3/8})$, Gerko’s preprint and Karakuş’s December
notes. The issue states AI assistance, quoted in its entry in
`packing/campaign/result-requests.yaml`. No file of the repository states any.

## Licence

A dual statement by Xingchen Li (`LICENSE`): CC BY 4.0 for the manuscript and
documentation (`paper/`, `README.md`, `CITATION.cff`), and MIT for the Lean code
(`SquarePacking/`, `lakefile.toml`, `lean-toolchain`, `lake-manifest.json`). The root
`SquarePacking.lean` is not in the path list; it is Lean code, and the statement assigns
its licences “according to content type”. No file retained here is another author’s.

## Retained Here

`devtools.acquire_source` wrote the packet from
[acquisition/declaration.json](acquisition/declaration.json); every file is bound to its
Git blob at the pin. Retained under [square-packing/](square-packing/): 31 files,
3,318,793 bytes, namely

- the README, `CITATION.cff` and `LICENSE`;
- the manuscript `paper/main`, as LaTeX (1,971 lines, SHA-256 `d87ca688…11fa087f`) and
  PDF (679,520 bytes, SHA-256 `06129d4e…7bfe3704`);
- the build pins: `lean-toolchain` (`leanprover/lean4:v4.36.0`), `lakefile.toml` and
  `lake-manifest.json` (Mathlib `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`); and
- the whole Lean library: the root `SquarePacking.lean` and the 22 modules under
  `SquarePacking/`. `Basic.lean` holds the definitions, `Main.lean` the entry theorems,
  `LowerBound.lean` and `UpperBound.lean` the phase bounds and the constants `c_lb` and
  `C_ub`.

[acquisition/upstream-subtree.sha256](acquisition/upstream-subtree.sha256) is the
manifest and [acquisition/sources.json](acquisition/sources.json) the record.
The repository holds no axioms file and no verification script: the axiom report and the
`lake build --wfail` outcome are the issue’s statements. No program of the source ran.

## Checks Made Here

By reading only; nothing of the source was built or run.

**The import closure.** [receipts/lean-closure.json](receipts/lean-closure.json) is
`devtools.lean_closure` run on the clone’s Git objects for the root `SquarePacking`: 23
project modules, 33,798 lines and 2,448,249 bytes, the issue’s count; Mathlib the only
external root; nothing missing; no occurrence of any of the twelve kernel-escape tokens.
A text search of the library also finds no `admit`, `#eval`, `elab`, `macro` or
`opaque`; the only options set are `maxHeartbeats`, at 800,000 to 2,400,000. The
modules form a near-chain: the longest import path holds 26,495 of the 33,798 lines.

**The statements against the issue.** `Packing L` is a finite set of open unit squares
at any centre and angle, each inside $[0,L]^2$ and pairwise disjoint; `wastedArea` is
$L^2$ less their number, and `minWastedArea` its infimum over packings. That is the
record’s $W$. Every statement takes an integer $k \ge 2$ and a real $0 < \delta \le 1/2$,
and `threePhaseEnvelope k δ` is $G(k,\delta)$. Each constant is a rational expression in
named constants; computed exactly here from their definitions, `c_lb` = `c_phase3` =
$8.2251 \times 10^{-171}$, `c_phase1` $= 2.5248 \times 10^{-93}$, `c_phase2`
$= 4.5199 \times 10^{-117}$ and `K0_phase3` $= 3.0697 \times 10^{77}$, the issue’s
values. No Lean statement mentions $c^\ast(k)$, a deficiency or a limit in $\delta$, and
none states the manuscript’s constants $10^{-20}$, $5 \times 10^{-19}$ and $10^6$ or its
bound for every real $x \ge 1$. What follows from the statements is in #1506’s entry.

**A replay, estimated.** The issue reports 774 seconds for a clean build of the 23
modules from a cached Mathlib on 12 logical cores, with two Lean threads a process.
The library is two import chains that meet at `Main`, so at most two modules build at
once. That is between about 13 and 52 CPU-minutes, plus fetching the toolchain and the
Mathlib cache.

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
