# Feature: Square Packing Asymptotics, General Theorems, and Dual-Frontier Survey

Date: 2026-12-15 (last updated 2026-12-25)

Author: Joshua Levy, with Antigravity (Gemini) assistance

Status: Implemented in Stack #1339 (move to `docs/project/specs/done/` on merge)

**Owns:** The conceptual framing of the project’s dual knowledge frontier (finite counts
and asymptotic or general theorems), the structured data model for asymptotic bounds,
general theorems, and open questions, the design and build integration of
`asymptotics.html` on `squaremath.org`, the incorporation and attribution of Evan
Daniel’s open-problems catalogue, and the coordinated revisions to the research survey,
tutorials, and learning documentation.

**Does not own:** Finite-count atlas expansion to $n = 1024$ (owned by
[`plan-2026-12-08-expand-coverage-to-1024.md`](plan-2026-12-08-expand-coverage-to-1024.md)),
beyond-horizon finite-count rows above $1024$ (owned by
[`plan-2026-10-24-rows-above-1024.md`](plan-2026-10-24-rows-above-1024.md)), evidential
rating definitions ([`epistemics.md`](../../../../epistemics.md)), or attribution policy
([`attribution.md`](../../../../attribution.md)).

## Overview

Until late 2026, the Squares Project treated “the frontier” as a table of finite counts
$n = 1\ldots324$. Every finite case had a structured record, a rendered case page, a row
on `frontier.html`, and an entry in `results.html`. Asymptotic results, infinite-family
theorems, structural theorems, and open questions had no equivalent home on
`squaremath.org`. Pure asymptotic theorems appeared only as dated announcements on
`news.html` and `changelog.html` that pointed back to raw YAML on GitHub
([`asymptotic-waste-bounds.yaml`](../../../../packing/frontier/asymptotic-waste-bounds.yaml)),
while general theorems on compactness, algebraicity, Galois groups, rigidity, moduli
spaces, continuous LP duality, and piercing were scattered across
[`results.yaml`](../../../../packing/frontier/results.yaml), the archived research
chronicle
([`research-2026-10-01-s-n-program-chronicle.md`](../../research/research-2026-10-01-s-n-program-chronicle.md),
formerly `SYNOPSIS.md`), archived papers, and exploration notes.

Between October and December 2026, the asymptotic and general-theorem record changed
faster than any other part of the problem:

- **Wasted space $W(x)$:** Hakan Karakuş’s Lean 4.36.0 proof (`#1117`, review-audited
  and replayed locally, unregistered) raised the worst-case lower bound from Roth and
  Vaughan’s $1/2$ to $\Omega(k^{3/5})$ (refuting Erdős and Graham’s 1975 $O(x^{1/2})$
  speculation and settling all three Chung–Graham 2020 challenges), alongside Huilong
  Bian’s smooth-kernel $L^{5/9}$ Lean 4.35 proof (`#1143`, review-audited, unregistered)
  and Bui (2025) and McClenagan’s (2026) unformalized $O(x^{3/5})$ upper bounds.
  Karakuş also established the sharp finite-$k$ bound $W(k + \tfrac{1}{2}) \ge
  \tfrac{25}{4}$ for every $k \ge 6$ (`T-395`, `V3/C3`).
- **Deficiency $c^*(k)$:** Sungjoon Ryu’s explicit $\log k$, $k^{1/4}$, and $k^{1/3}$
  lower bounds (review-audited, unregistered) and Karakuş’s Lean 4.36.0
  $\Omega(k^{3/8})$ lower bound (review-audited and replayed locally, unregistered) met
  Hiroaki Hosono’s uniform $\lceil 25 K^{3/8}\rceil - 2$ upper bound for every $K \ge 2$
  (`#1249`, review-audited with clean-room checks, unregistered), determining
  $c^*(k) = \Theta(k^{3/8})$ while advancing the fixed-deficit ladder $s(k^2 - c) = k$
  to `V3/C3` through $c = 7$ (`c = 6` for all $k \ge 9$ via `T-421` and `T-424`–`T-427`,
  closing the $k \ge 9$ tails of $c = 4$ and $c = 5$ by monotonicity alongside small-$k$
  covers including `T-382`/`T-459` at $s(31) = 6$; `c = 7` for all $k \ge 11$ via
  `T-437`, `T-439`, `T-442`, and `T-443`, with `T-428` and `T-444` Lean formalizations
  at `V0/C1`). See `packing/frontier/asymptotic-waste-bounds.yaml` for the live register
  snapshot.
- **Behavior of $s(n)$ just above integers and across rows:** Evan Daniel’s Lean
  formalization (`#1245`, audited math, Lean replay pending) proved
  $\delta_k = s(k^2 + 1) - k \ge c\,k^{-1/2}$ and exact grid optimality on
  $[k, k + c k^{-1/2})$, with a pending comment from Karakuş (`8be3389`, 14 December
  2026, bead `think-unl7`) claiming the matching $\Theta(k^{-2/5})$ order.
- **Structural theorems:** Exact-side Galois computations proved $s(11)$ (`T-060`,
  splitting field of its minimal polynomial has Galois group $S_8$, `X-050`) and $s(17)$
  (`T-420`, splitting field of its minimal polynomial has Galois group $S_{18}$,
  `V3/C3`) are not solvable by radicals, classified all optimal $n = 17$ packings as a
  closed six-ball $D^6$ (`T-418`, `T-419`, `V3/C3`), and settled continuous strong LP
  duality (`X-027`).

This specification plans four coordinated changes:

1. Reframe the project’s **knowledge frontier** as two complementary halves: the
   **finite frontier** ($s(n)$ case by case on `frontier.html` and `atlas.html`) and the
   **asymptotic and general-theorem frontier** on a new page, `asymptotics.html`.
2. Structure `asymptotics.html` around the three mathematical actors—wasted space
   $W(x)$, deficiency $c^*(k)$, and row behavior of $s(n)$—followed by other general
   theorems, an open-problems catalogue informed by and citing Evan Daniel’s Open
   Problems page and `Conjectures.lean`, a verification and peer-review gap ledger, and
   a documented historical errata table.
3. Back the page with schema-enforced YAML records (extending
   `asymptotic-waste-bounds.yaml` without breaking `deficiency_family.py` and adding
   structured general-theorem and open-question registers) so the renderer performs zero
   prose scraping, while keeping a clean path to `think-kqi1` register unification.
4. Revise the research survey (`frontier.html`, `packing/frontier/README.md`,
   `SYNOPSIS.md`, and the historical 2026-08-22 research report) together with the
   tutorials and learning docs (`TUTORIAL.md`, `TUTORIAL-ADVANCED.md`, and site learning
   templates) so every entry point reflects both halves of the frontier.

## Goals

- Present the complete verified and reported state of square packing asymptotics around
  its three natural actors ($W(x)$, $c^*(k)$, and $s(n)$) plus structural, algebraic,
  duality, and adjacent theorems, separating proved, Lean-checked (`V3/C3`),
  audited-unreplayed (`V0/C1` / `V3/C1`), unformalized, ineffective, pending-intake, and
  refuted claims.
- Make `asymptotics.html` a first-class destination under `Results` on `squaremath.org`,
  with four data-driven, theme-aware inline SVG figures and sortable/filterable tables
  reusing the existing browser floor with zero new JavaScript.
- Incorporate, cite, and bring up to date the open-problems taxonomy and concrete
  conjectures from Evan Daniel’s Open Problems page
  ([`evand.github.io/square-packing/problems.html`](https://evand.github.io/square-packing/problems.html))
  and
  [`Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean),
  explicitly noting where the December 2026 verified record updates or settles items
  from his October 2026 snapshot.
- Reframe the research survey (`frontier.html`, `packing/frontier/README.md`,
  `SYNOPSIS.md`, and the historical research report) so “the frontier” names both the
  finite-count frontier and the asymptotic and general-theorem frontier.
- Update `TUTORIAL.md`, `TUTORIAL-ADVANCED.md`, and site learning pages so beginners and
  advanced readers learn the asymptotic actors, proof methods, effective-constant
  distinctions, and open questions alongside finite search and exact certification.
- Preserve every existing `deficiency_family.py` contract, browser-floor rule, colour
  token rule, and CI wall budget (`OR-13`, `OR-14`, `OR-17`).

## Non-Goals

- Do not implement `asymptotics.html`, alter YAML registers, or edit tutorials in this
  planning PR; implementation lands across the phases defined below.
- Do not change finite-count case pages, witness formats, or `n = 1..1024` coverage
  scope.
- Do not claim `V4/C4` (mechanized evidence, two distinct adversarial AI reviews, and
  retained human oversight) or local confirmation (`C3`) for any result that has not
  completed its required replay or oversight record, and distinguish `V4/C4` from
  external journal refereeing.
- Do not promote unreviewed pending intake claims (such as Karakuş’s `#1245` comment 1
  or `79e7a2e`, or third-party reports on Erdős Problem #106) into standing verified
  bounds before running normal intake and Stage 4 verification.
- Do not introduce new frontend frameworks, external scripts, or inline JavaScript in
  Python strings (`devtools.check_no_embedded_js`).

## Background

### 1. Why the Knowledge Frontier Has Two Halves

Every asymptotic theorem about packing unit squares in a square container is a
projection of one counting function:

$$N(x) := \max\bigl\{n \in \mathbb{N} : s(n) \le x\bigr\}.$$

Across a single integer cycle $x \in [k, k + 1]$ (counts $n \in [k^2, (k + 1)^2]$),
three distinct asymptotic regimes appear, each governed by its own actor and exponent:

| Actor | Definition | Regime | Standing order (2026-12-15) | Epistemic caveat |
| --- | --- | --- | --- | --- |
| **Wasted space $W(x)$** | $W(x) := x^2 - N(x)$ | Continuous side $x$ away from integers, worst at half-integers $x = k + \tfrac{1}{2}$ | $W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$ | Lower bound review-audited in Lean (unregistered, ineffective $c$); upper bound $O(x^{3/5})$ unformalized, unrefereed, no explicit constant |
| **Deficiency $c^*(k)$** | $c^*(k) := \max\{c \ge 0 : s(k^2 - c) = k\} = \lim_{x \to k^-} W(x) - 1$ | Left-hand limit $x \to k^-$, where $\lVert x \rVert \to 0$ kills uniform $W(x)$ lower bounds | $c^*(k) = \Theta(k^{3/8})$ | Lower bound review-audited in Lean (unregistered, ineffective $c, K$; best effective lower bound is $0.06285\,k^{1/3}$ from $10^{24}$); uniform upper bound $\lceil 25 K^{3/8}\rceil - 2$ holds for all $K \ge 2$ (review-audited with clean-room checks, unregistered) |
| **Side function $s(n)$** | $s(n) := \inf\{x > 0 : N(x) \ge n\}$ | Discrete counts across a row $n = k^2 + d$: just above integers $\delta_k = s(k^2 + 1) - k$, mid-row $n = k^2 + \lceil c k\rceil$, global envelope $s(n) - \sqrt{n}$, and universal finite-$n$ lower bounds | Global $s(n) - \sqrt{n} = O(n^{-1/5})$, mid-row $\Theta(k^{-2/5})$; just above $k$: $\Omega(k^{-1/2}) \le \delta_k \le O(k^{-2/5})$ *(pending Karakuş `#1245` comment claims $\Theta(k^{-2/5})$)* | Above-integer Lean `#1245` is audited math with Lean unbuilt (unregistered, ineffective $c$); classical fixed-angle families (Göbel, Friedman) are provably transient (`X-049`) |

Uniform waste lower bounds keyed to
$\lVert x \rVert = \operatorname{dist}(x, \mathbb{Z})$ vanish at both endpoints of
$[k, k + 1]$. Approaching $k$ from the left ($x \to k^-$) produces a jump discontinuity
of height $c^*(k) + 1 = \Theta(k^{3/8})$. Approaching $k$ from the right ($x \to k^+$)
produces an exact grid-optimality plateau $N(x) = k^2$ of width $\Omega(k^{-1/2})$
(pending $\Theta(k^{-2/5})$) before the first non-grid packing $s(k^2 + 1)$.
Finite-count optimization (`frontier.html` and `atlas.html`) probes the small-$n$ regime
where exact contact graphs, rational and algebraic sides, and fixed-shape families
dominate; the asymptotic and general-theorem frontier (`asymptotics.html`) governs what
happens as $n, x \to \infty$ and what structural laws hold for all $n$.

### 2. Verified and Reported Inventory (Evidence Cutoff 2026-12-15; 2026-12-19 Addendum)

The inventory below reflects the repository at 85 proved / 239 open finite cases in
[`STATUS.md`](../../../../packing/frontier/STATUS.md), 423 registered results in
[`results.yaml`](../../../../packing/frontier/results.yaml), all 27 rows in
[`asymptotic-waste-bounds.yaml`](../../../../packing/frontier/asymptotic-waste-bounds.yaml),
and pending intake items tracked in
[`intake-watch.yaml`](../../../../packing/campaign/intake-watch.yaml).

> **2026-12-19 Addendum (post-cutoff registrations and Stage 4 reviews on `main`):** On
> 19 December 2026, PR `#1340` registered `T-424`–`T-429` (lifting `STATUS.md` to **110
> proved / 214 open** across $n \le 324$ and 429 results in `results.yaml`): Hakan
> Karakuş’s `T-424` ($s(75) = 9$), Joost de Winter’s `T-425` ($s(94) = 10$) and `T-426`
> ($11 \le k \le 31$), and Karakuş’s `T-427` (uniform rectangle bound
> $\nu(a, b) \le ab - 7$ for all integers $a, b \ge 14$ and $s(k^2 - 6) = k$ for all
> $k \ge 14$) complete $s(k^2 - 6) = k$ at `V3/C3` for every $k \ge 9$—and by
> monotonicity close the $k \ge 9$ tails of $c = 4$ and $c = 5$ at `V3/C3` (joining
> earlier small-$k$ `V3/C3` covers to close $c = 4$ for all $k \ge 5$ and $c = 5$ for
> all $k \ge 7$)—while Poojan Vachharajani’s `T-428` records the Lean 4.36.0 $k \ge 11$
> formalization at `V0/C1` (`think-gyoy`) and Joost de Winter’s `T-429` records the
> strict single-count lower bound $s(106) > 10.58833855$ (`#1290` Class B, `V3/C3`,
> `S2`). Separately, PRs `#1334`, `#1341`, and `#1342` landed Stage 4 `V3/C3` reviews
> awaiting registration for the entire $c = 7$ family $s(k^2 - 7) = k$ for all
> $k \ge 11$ (`#1333` Karakuş $11 \le k \le 14$, `#1325` de Winter $15 \le k \le 18$
> plus 205 lower bounds and unused-area corollaries, `#1330` de Winter
> $19 \le k \le 33$, `#1331` Vachharajani uniform $k \ge 22$ at `V3/C3`, alongside
> `#1331` Component B Lean cells $k = 19\ldots21$ at `V0/C1`, values cross-confirmed via
> `#1330`), Gold14526’s `n = 28` centre-only stability/escape barrier (`#1314`) and
> restricted Göbel staircase theorem (`#1286` C3), Park & de Winter’s `s(30) < 6`
> 13-wall-centre necessary condition (`#1328`), and Strydom’s `s(19)` review (`#1329`,
> closing three checked classes and exhibiting optimal packings in two of them, `W` and
> `A`, without classifying full $\mathcal{M}_{19}$). Earlier on 16 December (PR
> `#1301`), Hiroaki Hosono’s Lean `n = 11` eight-layouts review (`#1297`) landed with
> 72/114 modules rebuilt locally (71/72 `leanchecker`; 42 witness-chain modules pending
> larger-RAM replay; rung registered in Wave 2C as `T-452`, `V0/C1`). Pending intake
> watches also include Karakuş `8be3389` (`think-unl7`), `79e7a2e` (`think-s786`),
> Daniel `ExplicitCoarse.lean` (`think-ubio`), and Fang `wedge/` (`think-0fa1`).
> 
> **2026-12-20 Addendum (Waves 2B–5B on `main`, now superseded by live registers):** PRs
> `#1345`–`#1349` and subsequent registrations (`T-436`–`T-529`, including
> `T-382`/`T-459` closing $s(31) = 6$ at `V3/C3`, `T-456` promoting `T-180` to `V3/C3`,
> `T-458`/`T-462` uniform $c = 8$ shrinkage bounds at `V3/C2`, `T-464` $s(30) = 6$ at
> `V3/C2`, and `T-491`–`T-500` asymptotic waste records) lifted `STATUS.md` to **121
> proved / 203 open**. For current `T-NNN` coverage and rungs, read
> `packing/frontier/asymptotic-waste-bounds.yaml`,
> `packing/frontier/general-theorems.yaml`, and `packing/frontier/results.yaml` directly
> rather than this historical snapshot.

Where this inventory gives a rung to a theorem cited by issue number and no `T-NNN`, it
is the reviewer’s reading at the cutoff.
The registers hold those rows as `review_audited` and unregistered, with no derived
rung.

#### Actor 1: Wasted Space $W(x)$

- **Upper bounds:** Trivial grid $O(x\{x\})$; Erdős and Graham (1975) $O(x^{7/11})$
  (upper bound only, `D-514`); Montgomery (~1977, unpublished, confirmed in Roth and
  Vaughan 1978, Göbel 1979, DS7 2023 correction, McClenagan 2026, `D-515`)
  $O(x^{(3 - \sqrt{3})/2 + \varepsilon})$ ($\approx 0.63397$); Chung and Graham (2009,
  *JCTA* 116) $O(x^{(3 + \sqrt{2})/7}\log x)$ ($\approx 0.63060$); Wang, Dong, and Li
  (2016, arXiv:1603.02368) $W(x) \le (16\sqrt{2} + 38)\,x^{5/8}$
  ($\approx 60.63\,x^{5/8}$, still the best upper bound with an explicit constant);
  Chung and Graham (2020) $O(x^{3/5})$ (**erroneous**, $W_5$ flaw on p. 8 identified by
  Arslanov and Bui 2025 *DCG*); standing best: Bui (2025b, arXiv:2508.04603, Lemmas 3–5
  and integer count checked locally in `H-037`) and McClenagan (2024 thesis / February
  2026 arXiv preprint, §3 inequality-direction contradiction `D-304` locally repaired in
  `H-037`), both $O(x^{3/5})$, unrefereed, unformalized, and without explicit constants.
- **Lower bounds:** Roth and Vaughan (1978, *JCTA* 24)
  $W(a) \gg (a\lVert a\rVert)^{1/2}$ for $a(a - \lfloor a\rfloor) > 1/6$ and exact grid
  $N(a) = \lfloor a\rfloor^2$ for $a(a - \lfloor a\rfloor) \le 1/6$ (Vinogradov $\gg$
  with no explicit constant; the earliest printed source identified for the folklore
  $10^{-100}$ constant is Göbel 1979, `D-092`); Huilong Bian (`ArabesE`, `#1143`, 29
  November 2026, Lean 4.35, `V3/C1`, `S3`, AI-generated via Codex GPT-6.2 Astra under
  Bian’s direction, local replay pending for `C3`) $W(L) \ge c_\delta L^{5/9}$ for fixed
  $\delta \le \{L\} \le 1 - \delta$ via an explicit smooth kernel (effective in
  principle, checked by Lean 4.35, NanoDa, and Palomar `con-ron`); standing best: Hakan
  Karakuş (`#1117`, 29 November 2026, Lean 4.36.0 built and replayed locally across 94
  modules with standard axioms and independent Mathlib `Bridge.lean`, `V3/C3`) proving
  $W(k + \tfrac{1}{2}) \ge c\,k^{3/5}$, uniform $W(x) \ge c\min(p, p^{3/5})$ with
  $p = x\lVert x\rVert$ (plus rectangle version), and fixed-fraction
  $W(k + r) \ge c_r k^{3/5}$ with an ineffective constant via compactness in
  `OrientationStability.lean`.
- **Exact finite-$k$ half-integer bound and pending below-integer bound:** Karakuş
  (`T-395`, `#1228`, `V3/C3`, `S4`, 12 December 2026) proved $W(k + \tfrac{1}{2}) \ge
  \tfrac{25}{4}$ for every $k \ge 6$ (sharp at $k = 6$), with unregistered paper
  corollaries on $L\lVert L\rVert \le E + 400 E^2/\sqrt{3}$, rectangle waste, and
  characterizing $W(x) \le 5$ on $[6, 10)$ (every grid-beating packing wastes $> 5$, so
  $W(x) \le 5 \iff x \le \sqrt{\lfloor x\rfloor^2 + 5}$). Pending intake (`think-s786`):
  Karakuş `79e7a2e` reports uniform below-integer waste $W(k - \delta) \ge c\,k^{3/8}$
  uniformly over $0 < \delta \le \tfrac{1}{2}$ for large $k$ (unregistered, unreviewed).
- **Structural reduction and covering counterpart:** Bui (2025a, arXiv:2504.09489,
  unrefereed) proved the Good-Squares Theorem $W(x) = \Theta(W^*(x))$ for tilts
  $\le 10^{-10}$. For unit-square covering waste $C(x) = N_{\mathrm{cov}}(x) - x^2$
  (where $N_{\mathrm{cov}}(x)$ is the minimum number of unit squares covering a square
  of side $x$), Wang, Dong, and Li (2016, Thm 2) $C(x) \le (16\sqrt{2} + 38)\,x^{5/8}$
  remains the best valid upper bound because Chung and Graham (2020, Thm 2) inherited
  their flawed packing recursion.

#### Actor 2: Deficiency $c^*(k)$

- **Left-limit identity:** $\lim_{x \to k^-} W(x) = k^2 - M(k) = c^*(k) + 1$ for every
  integer $k \ge 2$ (Karakuş Lean `tendsto_minimumWaste_left_cStar`, `V3/C3`; Ryu Lemma
  2.1), where $M(k)$ denotes the largest number of closed unit squares in $[0, k]^2$
  that are pairwise disjoint *as closed sets* (at the boundary $k = 1$, $M(1) = 1$ and
  $c^*(1) = 0$ while $\lim_{x \to 1^-} W(x) = c^*(1) + 1 = 1$, so $k^2 - M(1) = 0$ does
  not equal $c^*(1) + 1$).
- **Lower bounds:** Sungjoon Ryu (`#368`, `#414`, `V3/C1`, Claude-assisted, unrefereed)
  proved explicit lower bounds on $k^2 - M(k) = c^*(k) + 1$: $0.0353\log k$
  ($\forall k \ge 2$), $0.1\,k^{1/4}$ ($k \ge 4.62\times 10^{12}$), $> 10^{-4}\sqrt{k}$
  on $[10^8, 2.5\times 10^{15}]$, and **$0.06285\,k^{1/3}$ from $k \ge 10^{24}$** (still
  the best effective lower bound, with analytic $K_w = 13$ variants); Karakuş (`#1117`,
  Lean 4.36.0, `V3/C3`) proved the standing exponent $c^*(k) \ge c\,k^{3/8}$ with an
  ineffective constant and unnamed threshold.
- **Upper bounds and exact finite-$k$ crossover frontier** (small-$k$ exact upper-bound
  assessment up to `TAIL = 91` maintained in
  [`deficiency_family.py`](../../../../packing/cases/asymptotic/deficiency_family.py),
  paired in Phase 2 with a dedicated curve helper for the $10^1\ldots 10^{27}$ upper and
  lower envelopes): Arslanov, Mustafin, and Shangitbayev (2021, *EJC*)
  $c^*(k) \le k - 1$ ($\forall k \ge 12$); Kevin Fang (`T-163`, `V3/C1`, `S4`; Lean
  `T-236` `V0/C0`) $k - 1 - F(k)$ (strictly smallest theorem-wide on
  $k \in [15, 33] \cup [36, 38]$, plus earlier-report ties at $k = 34, 39$); Ryu Thm 1.3
  and 1.4 (`#471`, `V3/C1`) $8\lceil\sqrt{k - 4}\rceil - 1$; Evan Daniel (`RyuLayers`,
  reported Lean 4.33.1, `think-fqp6`) $4\lceil\sqrt{2k - 7}\rceil - 1$ and Fang Thm A
  (`#797`, `V3/C1`, `S2`) $\lceil\sqrt{32k}\rceil$ (Daniel leads at $k = 35$; Daniel and
  Fang Thm A trade the lead across $40 \le k \le 144{,}453$, with Daniel first undercut
  by Hosono at $k = 143{,}652$ and oscillating with Hosono through $k = 145{,}264$); Ryu
  Thm 1.2 ($20.668\,k^{2/5} + 0.623$), Daniel `13da782` ($18.9\,k^{2/5} + \dots$,
  unregistered `think-pf37`), and Ryu Thm 1.1 (v1.0: $43.06\,k^{3/8}$ for
  $k \ge 4\times 10^{26}$; v1.1: $40.62\text{--}48.76\,k^{3/8}$ across 12 tiers,
  starting with tier C3 at $42.09\,k^{3/8}$ for $k \ge 2.48\times 10^{12}$, `V3/C1`,
  `S4`); standing best: **Hiroaki Hosono (`wand125`, `#1249`, 14 December 2026, `V3/C1`,
  `S4` with `C3`-grade clean-room verification of all 2,778 intervals on $[33, 2^{92}]$,
  the $K > 2^{92}$ rational tail, and 12 SAT packings)** proving the uniform bound
  $c^*(K) \le \lceil 25 K^{3/8}\rceil - 2$ for every $K \ge 2$ (strictly smallest
  theorem-wide bound from $K \ge 145{,}265$, cutting Ryu A5 by 38.5%) and the asymptotic
  bound $64(\sqrt{2}/6)^{3/4} K^{3/8} + O(K^{7/20}) \approx 21.65\,K^{3/8}$. Ryu’s five
  exact Theorem 1.6 point certificates at $10^5, 10^6, 10^7, 3.825\times 10^7,$ and
  $10^8$ (all independently verified clean-room) still undercut $25 K^{3/8}$ at those
  five values.
- **Fixed-deficit exact families $s(k^2 - c) = k$:** $c = 0$ (elementary); $c = 1$
  (`T-084` Karakuş `V3/C3`, Lean `T-386` `V0/C1`, chelokot Lean `think-5i1z`); $c = 2$
  (`T-086` chelokot Lean `V3/C3`); $c = 3$ (`T-064` Daniel `V3/C3`, Hosono Lean `T-250`
  `V0/C0`); $c = 4$ (`T-081` Daniel `V0/C1` for $k \ge 8$, `think-hwpr` 118–435 CPU-h
  independent route / 226 CPU-h `qx2_zm.py` replay pending; individual $k = 5\ldots10$
  all `V3/C3`; $k = 4$, i.e. $s(12) = 4$, reported `T-245`/`T-385`, open); $c = 5$
  (`T-298` Khalili and Gharabaghi `V0/C1` for $k \ge 10$, `think-0h7r` pending; $k = 5$
  `T-397`, $k = 6$ `T-382`/`T-459` `V3/C3`, $k = 7\ldots10$ `V3/C3`, plus monotonicity
  from $c = 6$ for $k \ge 9$, settling every $k \ge 5$ at `V3/C3`); $c = 6$ (`T-421`,
  `T-424`–`T-427` registered `V3/C3`, `S5` for every $k \ge 9$, `T-428` Lean $k \ge 11$
  at `V0/C1`, `T-464` $s(30) = 6$ at `V3/C2`); $c = 7$ (`T-437`, `T-439`, `T-442`,
  `T-443` registered `V3/C3`, `S5` for every $k \ge 11$, with `T-444` Lean cells
  $k = 19\ldots21$ at `V0/C1`). See `packing/frontier/asymptotic-waste-bounds.yaml` for
  the live table.

#### Actor 3: Behavior of $s(n)$ Across Rows

- **Just above integer squares ($\delta_k = s(k^2 + 1) - k$ and $s(k^2 + m) - k$):**
  Upper: Kearney and Shiu (2002, *EJC*) $\delta_k < 3/(2k)^{1/3} + 3/(2k)^{2/3}$ and
  explicit $n_2 \le 43$ ($\delta_{43} \le 0.4888 < \tfrac{1}{2}$); Bui / McClenagan
  corollary $\delta_k = O(k^{-2/5})$ and
  $s(k^2 + m) - k \le \tfrac{m}{2k} + O(k^{-2/5})$. Lower: elementary area and Karakuş
  `T-083` (`V3/C3`); Evan Daniel (`#1245`, Lean 4.36.0, `V0/C1` unbuilt / `V3/C1`
  audited math, `S4`, 14 December 2026) proving $\delta_k \ge c\,k^{-1/2}$, exact grid
  optimality $N(x) = k^2$ on $[k, k + c k^{-1/2})$,
  $s(k^2 + m) - k \ge c\max(k^{-1/2}, m^{3/8} k^{-5/8})$ (ineffective constants), and an
  effective sharp signed tile bound giving $s(k^2 + m) - k \ge c\,m^{1/3} k^{-2/3}$.
  Pending intake: Karakuş `#1245` comment 1 (`8be3389`, 14 December 2026) reports Lean
  proofs of $\delta_k \asymp k^{-2/5}$, $s(k^2 + m) - k \asymp k^{-2/5} + m/k$, exact
  grid optimality on $[k, k + c k^{-2/5})$, and waste $\ge c\,\varepsilon^{-3/2}$ for
  any grid-beating packing at side $k + \varepsilon$ (unregistered, unreviewed).
- **Mid-row and global envelope:** $\lim_{k \to \infty}[s(k^2 + \lceil c k\rceil) - k] =
  c/2$ for $0 < c < 2$
  ([`X-049`](../../../../packing/campaign/explorations/X-049-families-shading-and-the-large-n-limit.md));
  global $s(n) - \sqrt{n} = O(n^{-1/5})$; mid-row $s(k^2 + k) - \sqrt{k^2 + k} =
  \Theta(k^{-2/5})$; finite-$k$ `T-395` ($s(k^2 + k - 5) > k + \tfrac{1}{2}$ for all
  $k \ge 6$, proving $n_2 \ge 7$ via $s(37) > 6.5$, and $> k + \tfrac{1}{2} +
  \tfrac{1}{84(k + 1/2)}$ for $k \ge 16$).
- **Universal closed-form finite-$n$ lower bounds:** El Moumni (1999, Prop.
  3); Karakuş strip measure `T-083` (`V3/C3`, `S3`,
  $s(N) \ge \tfrac{1}{2} + \sqrt{N - \lfloor\sqrt{N}\rfloor + \tfrac{1}{4}}$ for every
  non-square $N \ge 8$; Lean `T-386` `V0/C1`); Hosono 34-interval closed form `T-180`
  (`V3/C3`, `S4`, promoted on 20 December 2026 via Joost de Winter’s fast exact verifier
  `T-456` / `#1350` across all 34 families in 0.11 CPU-h fast / 1.51 CPU-h UBSan,
  retaining Hosono’s 4,294 CPU-h `replay4d` run as an alternate proof path; beats
  `T-083` on 672 of 686 non-square counts in $325\ldots1024$ while raising zero standing
  verified floors within $n \le 324$).
- **Closed-form construction families:** Classical fixed-angle families provably
  transient ($\Omega(k)$ waste per `X-049`): Göbel diagonal strips, corner-touching
  strips, and centered tilted squares (1979); Friedman off-centre square plus column
  (DS7 §3, `T-476`). Separately (not fixed-angle and not in `X-049`): Mohsen Karimi’s
  two-strip and filled-end L-families generalizing Ryu’s Theorem 1.3 with varying
  widths, angles, and phases (`#799`, `#836`, `#847`, 5,601 distinct counts in
  $1182\ldots9946$, held on `think-llit`).
- **Exact structural and transfer laws:** Monotonicity, L-step
  ($s(n + 2\lfloor s(n)\rfloor + 1) \le s(n) + 1$), $t$-layer contrapositive (`T-365`,
  `T-396`, `V3/C3`), $q$-fold tiling ($s(q^2 n) \le q\,s(n)$), and Arslanov
  sub-rectangle squeezability (2021 §2).

#### Other General Theorems and Historical Errata

- **Compactness, algebraicity, and Galois complexity:** Attainment (Martin 2000, Thm 1);
  algebraicity and finite local-minimum spectrum (Tarski–Seidenberg, `X-045`);
  non-solvability in radicals (`T-420`, the splitting field of the minimal polynomial of
  $s(17)$ has Galois group $S_{18}$, `V3/C3`; exact-side polynomials of upper-bound
  packings `T-410`–`T-416` at `V3/C1`–`V3/C2`, reaching irreducible degree $26{,}910$
  with group $S_{26910}$ at $n = 304$).
- **Rigidity, uniqueness, and moduli topology:** Local isolation at $n = 5$ (`T-012`,
  `T-014`, `V3/C3`) and $n = 28$ (`T-423`, `T-447`, `V3/C3`); at $n = 40$, seven known
  first-order flexes are each refused at second order while rigidity remains
  undetermined (`T-013`, `V3/C3`); local minimality via Grade-C Theorem C (`T-261`,
  `V3/C1`) and de Winter (`T-402`, `V3/C3`); global uniqueness of Trump’s $n = 11$
  optimum (`T-112`, `V3/C2`, with Hosono’s partial Lean eight-layouts replay `T-452`,
  `V0/C1`); DrTorkal’s closed six-ball moduli classification $D^6$ for optimal $n = 17$
  packings with $560(S - L)$ steep-tilt stability (`T-418`, `T-419`, `V3/C3`); Dewar
  (2024) contact counts and Alpert et al.
  (2023) hard-square configuration-space homology.
- **Duality and proof obstructions:** Continuous strong LP duality (`X-027`, settling
  Stromquist’s 2026 question); 1-body point-depth ceiling (`X-027`, point covers cannot
  certify any side $\ge 38200/9977 \approx 3.8288 < s(11)$, complementary to Hosono’s
  rectangle-density ceiling `T-058`); cell-decomposition LP (`SYNOPSIS.md` T-2);
  torus-relaxation obstruction (`X-050`); Gardner’s conjecture (Stromquist 2003, Thm 3,
  $s_{0,45}(11) > s(11)$).
- **Adjacent problems (explicitly labeled as adjacent):** Piercing (Bašić and Slivková
  2018, `T-087`); hitting and coloring rotated squares (Caoduro and Sebő 2022,
  $\tau \le 6\nu$ for unit squares, $\chi \le 6\Delta$ for equal-size squares and
  $9(\Delta - 1)$ for varying sizes); Wegner’s conjecture (refuted in 2026 for
  axis-parallel rectangles by Ajwani et al.’s $4m(5m - 2)$-rectangle family with gap
  $5/2 - 1/m$, whose $m = 2$ instance is the 64-rectangle gap-2 construction; still open
  for varying-size axis-parallel squares); higher-dimensional hypercube notes (Karakuş
  `f87a048`, unregistered).
- **Documented historical errata:** Nagamochi (2005) Lemma 1 refuted (`T-085`, `D-516`);
  Chung and Graham (2020) $W_5$ flaw (Arslanov and Bui 2025); phantom $10^{-100}$
  Roth–Vaughan constant with Göbel (1979) as earliest printed source identified
  (`D-092`); Green’s DS7 Theorem 9 Fig.
  34 refuted for $k = 2$ and all $k \ge 4$; Stromquist (2003) Fig.
  14 (`T-010`) and $s(10)$ Steps 3–4 repaired by Lee (`T-385`, `T-470`); Bentz (2010)
  Lemma 10 typo (`T-005`); El Moumni (1999) Thm 1 defects (`D-344`–`D-347`); McClenagan
  §3 inequality-direction contradiction (`D-304`, `H-037`).
- **System-wide epistemic caveat:** None of the asymptotic theorems has this project’s
  `V4/C4` record (mechanized evidence, two distinct adversarial AI reviews, and a
  retained human oversight record); separately, the 2025–2026 asymptotic bounds are
  unrefereed preprints or repositories, and both standing two-sided orders
  ($W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$ and $c^*(k) = \Theta(k^{3/8})$) combine
  review-audited ineffective Lean lower bounds with unrefereed upper bounds
  (unformalized in the case of $W(x)$).

### 3. Review and Citation of Evan Daniel’s Open Problems Page

Evan Daniel maintains an open-problems page at
[`evand.github.io/square-packing/problems.html`](https://evand.github.io/square-packing/problems.html)
(last revised 2026-10-07 with 10 October 2026 edits) backed by machine-readable Lean
propositions in
[`Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean)
(defined as `def … : Prop` over `Sqpack/Spec.lean`, with elementary implications proved
in `Sqpack/ConjecturesProofs.lean`). Reviewing both sources surfaces design patterns and
mathematical problems that our repository had not yet catalogued, alongside several
places where the December 2026 verified record now supersedes his October 2026 snapshot.

**Presentation patterns and problem classes to adopt and cite:**

1. **Explicit problem taxonomy and formal-statement links:** Every open item carries a
   status badge (`conjecture`, `question`, `known`, plus our additions `settled`,
   `disproved`, and `pending-review`), a scope badge (`all n`, `large n`, `all k`,
   `finitely many k`, `one n`), explicit attribution (“stated by …”), and—where a formal
   statement exists—a direct link to its named proposition in `Conjectures.lean`.
2. **Compact $c^*(k)$ finite staircase table:** A side-by-side table for small $k$
   comparing the proved $c^*(k)$ floor against the best-packing ceiling, computed
   dynamically by our site builder from `frontier/` rather than hard-coded.
3. **Staircase step questions (`§1`):** `CStarStepsOfTwo` (known, proved in Lean:
   $c^*(k + 1) \le c^*(k) + 2$ via an L-border) paired with `CStarUnitSteps` (open
   question for $k \ge 2$: $c^*(k + 1) \le c^*(k) + 1$?; false at $k = 1$ since
   $c^*(1) = 0$ and $c^*(2) = 2$), plus the exact last $k \in \{4, \ldots, 10\}$ with
   $s(k^2 - k) = k$ (citing Cantrell 2025 $s(110) \approx 10.99679 < 11$ alongside
   Arslanov et al. 2021 $k \ge 12$).
4. **Non-integer plateau ladder (`§3`):** Six implication-linked propositions
   (`NonIntegerPlateauExists` / `NoNonIntegerPlateau`, `FinitelyManyPlateaus`,
   `PlateausBounded`, `FinitelyManyPlateausPerFract`, `PlateauFractsFinite`,
   `FinitelyManyPerFract`), citing Ellsworth’s observation and Daniel’s Lean
   implications. Instead of copying his October 2026 cutoff ($n < 28$ ruled out), our
   renderer will compute the first open candidate plateau directly from the verified
   bounds in `frontier/`.
5. **Complexity of optimal packings (`§4`):** `DegreeTendsToInfinity`,
   `EventuallyNotTwoPower`, `RationalNonIntegerOptimum` (noting rational records at
   $n = 50, 230, 261, 293$ using Pythagorean angles), `FewAnglesWasteLinearly`
   ($W_m(k + \beta) = \Omega(k)$?), `OptimaNeedManyAngles`, `TilingsNeverOptimal`
   ($s(k^2 n) < k\,s(n)$ for $k \ge 2$ when $s(n) \notin \mathbb{Z}$, proved for
   $k \ge K(n)$ and tested at $k = 2$ for $n = 241, 273, 307$), and `Symmetry`.
6. **Where small $n$ meets large $n$ (`§5`):** Beating Göbel’s strips on purpose
   (explicit fixed-shape family with linear waste coefficient $\kappa < 1$ below
   $n = 2043$, and optimality among 2-angle families), plus the onset and spread of
   many-angle ($\ge 5$ angle classes) packings.
7. **Local optimality and moduli (`§6`):** Daniel’s notion of **plateau-optimality**
   (justified by the semialgebraic curve selection lemma: no non-enlarging continuous
   motion reaches a smaller box), the open question of plateau-optimal non-optimal
   packings with free motion, growth of mutually unreachable alternatives ($n = 149$ has
   $> 470$ in his IP model), distance from the grid to a better packing for
   $c > c^*(k)$, and global stability.
8. **Neighbouring problems (`§8`):** The rectangle staircase $c^*(a, b)$ nondecreasing
   in each side separately; cubes $s_3(k^3 - c) = k$ (cross-referencing Karakuş’s
   December 2026 hypercube Lean notes once triaged); and **Erdős Problem #106** (largest
   sum of sides $f(n)$ of $n$ squares in a unit square, where `problems.html` reports
   $f(k^2 + 1) = k$ disproved in 2026 via Lean-checked $f(17) > 4$ at
   `erdosproblems.com/106`—a discrepancy against row 3 of `related_results` in our
   current `asymptotic-waste-bounds.yaml` that Phase 1 must verify against primary
   sources before updating).

**Currency updates where our December 2026 record supersedes `problems.html`
(2026-10-07/10):**

- `SqrtWaste` ($W(s) = O(s^{1/2})$) is now **disproved** by Karakuş (`#1117`,
  $\Omega(k^{3/5})$) and Bian (`#1143`, $\Omega_\delta(L^{5/9})$), both review-audited
  and unregistered.
- `CStarUnbounded` ($c^*(k) \to \infty$) has moved from a single unverified $\log k$
  preprint to Ryu’s audited $0.06285\,k^{1/3}$ and Karakuş’s locally replayed Lean
  $\Omega(k^{3/8})$, matched above by Hosono’s uniform $\lceil 25 K^{3/8}\rceil - 2$
  (`#1249`).
- `problems.html` still repeats Göbel’s folklore $10^{-100}$ constant for Roth and
  Vaughan (1978), which we proved absent from the primary paper (`D-092`).
- Fixed-deficit proofs have advanced past Daniel’s October $c \le 4$ snapshot to `V3/C3`
  through $c = 7$ ($c = 5$ for all $k \ge 5$ via `T-382`/`T-459` + monotonicity, `T-298`
  `V0/C1`; $c = 6$ for every $k \ge 9$ via `T-421`, `T-424`–`T-427`, `T-464` $s(30) = 6$
  `V3/C2`, `T-428` `V0/C1`; $c = 7$ for all $k \ge 11$ via
  `T-437`/`T-439`/`T-442`/`T-443`, `T-444` `V0/C1`), plus `T-395`
  ($W(k + \tfrac{1}{2}) \ge \tfrac{25}{4}$ for $k \ge 6$, `V3/C3`).
- `s(11)` and `s(17)` exact algebraic degrees and Galois groups (`T-410`–`T-420`) now
  extend his §4 complexity data points directly (`s(17)` has degree 18 and group
  $S_{18}$, not solvable by radicals).

## Design

### 1. Dual-Frontier Framing Across `squaremath.org`

Reframe “the frontier” consistently across the site and repository prose as two linked
views of one problem:

- **Finite Frontier** (`frontier.html`, `atlas.html`, `results.html`): exact values,
  verified bounds, gaps, and witnesses for individual counts $n = 1\ldots324$ (scaling
  to $1024$).
- **Asymptotic and General-Theorem Frontier** (`asymptotics.html`): large-$n$ /
  large-$x$ laws for $W(x)$, $c^*(k)$, and $s(n)$, infinite families, universal and
  structural theorems, open conjectures, verification gaps, and historical errata.

In
[`packing/devtools/site_navigation.py`](../../../../packing/devtools/site_navigation.py),
add `NavigationItem("asymptotics", "Asymptotic Frontier", "asymptotics.html")` inside
the `Results` menu right before `Results Table`, bringing `Results` to six items
(matching `Learn`), with breadcrumb `Results → Asymptotic Frontier`
(`_PARENTS["asymptotics.html"] = ("results",)`).

### 2. Page Architecture for `asymptotics.html`

The page follows `squaremath.org`’s existing typography and layout system: 35em serif
prose measure, `.site-wide` track for tables and figures, build-time KaTeX math via
[`site_math.py`](../../../../packing/devtools/site_math.py), declared CSS colour tokens
only (light and dark `:root`), full no-JS rendering, and automatic `V`/`C`/`S` chips via
`rating-tooltips.js`.

1. **Header and Executive Frontier Strip:**
   - Plain-English introduction linking the finite frontier (`frontier.html`) and the
     asymptotic frontier through $N(x)$, explaining why one integer cycle $[k, k + 1]$
     forces three distinct actors.
   - **3-card Frontier Summary** (`.site-cards`), one card per actor ($W$, $c^*$, $s$),
     stating the standing order, best effective bound, and epistemic caveat at a glance.
   - **Figure 1 (Hero inline `<svg>`): One-Cycle Phase Diagram** (schematic) over
     $x \in [k, k + 1]$, marking exact grid $W(k) = 0$, the just-above-integer
     grid-optimality shelf $\delta_k = s(k^2 + 1) - k$, the half-integer sample
     attaining the worst-case order $W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$, and the
     left-hand jump $\lim_{x \to (k + 1)^-} W(x) = c^*(k + 1) + 1 = \Theta(k^{3/8})$.
2. **Section 1 — Wasted Space $W(x)$:**
   - **Figure 2 (inline `<svg>`): 51-Year Exponent Squeeze (1975–2026)** plotting upper
     exponents descending from $7/11$ to $3/5$ (with Chung–Graham 2020 marked erroneous)
     against lower exponents climbing from $1/2$ through $5/9$ to $3/5$.
   - **Sortable/filterable table** (`table.js` native `<select data-filter>` controls)
     of all $W(x)$ upper, lower, finite-$k$, structural, and covering bounds with
     columns: Direction, Bound and Regime, Exponent, Constant / Effectiveness
     (`Explicit`, `Effective in principle`, `Ineffective`, `None`), `V`/`C`/`S` chips,
     Authors and Year, Standing (`Current`, `Historical`, `Erroneous`, `Pending`), and
     expandable `<details>` carrying proof method, threshold, review link, and
     AI-assistance / peer-review disclosure.
   - Compact callouts on **Good Squares** ($W = \Theta(W^*)$) and **Covering Waste**
     ($C(x) = O(x^{5/8})$ still standing).
3. **Section 2 — Deficiency $c^*(k)$ (Just Below Integers):**
   - Left-limit identity $\lim_{x \to k^-} W(x) = c^*(k) + 1$ and why uniform $W(x)$
     lower bounds vanish as $x \to k^-$.
   - **Figure 3 (inline `<svg>`, verified against `deficiency_family.py`):** **Log-Log
     Crossover Map of $c^*(k)$** over $k = 10^1\ldots10^{27}$, plotting the active
     upper-bound winners (`Grid/Atlas` → `Fang T-163` → `Daniel / Fang Thm A` →
     `Hosono 25 K^{3/8}`, plus Ryu Thm 1.6 point certificates) against the active
     lower-bound winners (`c = 1..6` → `Ryu log k, k^{1/4}, \sqrt{k}, k^{1/3}` plus
     Karakuş’s ineffective $\Omega(k^{3/8})$ slope ray), making the effective-constant
     gap immediately visible.
   - **Three structured tables:** (a) compact dynamically computed small-$k$ $c^*(k)$
     proved-vs-best-packing staircase table (adopting Evan Daniel’s layout, kept live
     from `frontier/`); (b) asymptotic and uniform $c^*(k)$ bounds (filterable by
     direction and effectiveness); (c) fixed-deficit exact families $s(k^2 - c) = k$
     ($c = 0\ldots7+$), linking directly to `result/t-NNN.html`.
4. **Section 3 — Behavior of $s(n)$ Across Rows:**
   - **Figure 4 (inline `<svg>`): Anatomy of a Row $s(k^2 + d) - k$** comparing finite
     atlas excess (at $k = 18$, or the active corpus horizon) against the proved
     asymptotic curve $c/2$, highlighting the $k^2 + 1$ plateau ($5/\sqrt{2} - 3 \approx
     0.53553$), Göbel strip excess ($0.707 \to 0.207$), and integer-grid run.
   - **Grouped tables:** (a) just above integers ($\delta_k$ and $s(k^2 + m) - k$, plus
     the refereed $4 \le n_2 \le 43$ bracket, unrefereed `T-395` $n_2 \ge 7$, retained
     `n1765.cert` $n_2 \le 42$, and any badged pending-intake claim); (b) mid-row
     limits, universal closed-form lower bounds (`T-083`, `T-180`, `T-395`, El Moumni),
     and classical exact construction families (noting `X-049` transience); (c) exact
     transfer laws (monotonicity, L-step, $t$-layer contrapositive `T-365`/ `T-396`,
     $q$-fold tiling, Arslanov squeezability).
5. **Section 4 — Other General Theorems:**
   - Categorized table (filterable by theme) covering Compactness and Algebraicity
     (Martin 2000, Tarski–Seidenberg, Galois non-solvability `T-420` and
     `T-410`–`T-416`), Rigidity and Optimal Moduli (`T-012`–`T-014`, `T-112`,
     `T-418`/`T-419` $D^6$, `T-423`, `T-261`, `T-402`, Dewar 2024, Alpert et al.
     2023), Duality and Proof Obstructions (`X-027`, `X-050`, cell-decomposition LP,
     Gardner’s conjecture), and Adjacent Problems (piercing `T-087`, Caoduro–Sebő,
     Wegner for rectangles vs.
     squares, higher-dimensional note).
6. **Section 5 — Open Problems, Verification Gaps, and Historical Errata:**
   - **Open Problems and Conjectures Register** (filterable by actor `W` / `c*` / `s` /
     `Structural` / `Adjacent` and status `Open Conjecture` / `Open Question` /
     `Pending Review` / `Recently Settled` / `Disproved`). Includes all classical
     questions (Erdős–Graham, Chung–Graham challenges, Friedman DS7, Kearney–Shiu, Bui,
     Bašić–Slivková, Caoduro–Sebő, Wegner) and every adopted item from Evan Daniel’s
     `problems.html` and `Conjectures.lean` with attribution, scope badge, Lean
     proposition link, and dynamically computed finite-frontier cutoffs (such as the
     first open non-integer plateau candidate).
   - **Verification and Oversight Frontier:** Summarizes the short-wall Lean replays
     pending (`#1143`, `#1245`, `T-386`, `think-iie2`), multi-hundred-CPU-hour replays
     (`T-081`, `T-298`; `T-180` was promoted to `V3/C3` via `T-456`, keeping the 4,294
     CPU-hour route as an alternate path), and the system-wide `V4/C4` oversight record
     gap (distinct from external journal refereeing).
   - **Retracted Proofs and Historical Errata:** Dedicated compact table documenting
     Nagamochi Lemma 1 (`T-085`), Chung–Graham 2020 $W_5$, Göbel’s phantom $10^{-100}$
     (`D-092`), Green’s DS7 Fig.
     34, Stromquist 2003 repairs (`T-010`, `T-385`, `T-470`), Bentz Lemma 10 (`T-005`),
     El Moumni Thm 1 (`D-344`–`D-347`), and McClenagan §3 (`D-304`, `H-037`).

### 3. Data Model, Schemas, and Staged `think-kqi1` Path

A strict invariant exists in
[`packing/cases/asymptotic/deficiency_family.py`](../../../../packing/cases/asymptotic/deficiency_family.py):
`statement_for()` asserts exact whitespace-collapsed string equality on `bound` and
`constant` for every row in `deficiency_upper_bounds`, and `assess()` forbids adding a
`constant` key to `upper_bounds`. The data design respects both constraints without
breaking existing tests:

1. **Enrich `packing/frontier/asymptotic-waste-bounds.yaml` and its schema
   (`asymptotic-waste-bounds.schema.yaml`) with optional structured fields:**
   - Add stable row identifiers (`id: A-001`, …), `actor` (`W` | `c_star` | `s`),
     `regime`, `exponent` (numeric/symbolic on `lower_bounds` as well as
     `upper_bounds`), `effectiveness` (`explicit` | `effective_in_principle` |
     `ineffective` | `none`), `standing` (`current` | `historical` | `erroneous` |
     `pending_intake`), `evidence_class` (for unregistered rows; `V/C/S` rungs are
     derived from load-bearing `result_ids` rather than hand-typed), `review_artifact`,
     `issue`, `lean_ref`, `result_ids` (linking to finite-projection `T-NNN` entries),
     `alternate_result_ids`, and `contributors` (canonical contributor keys).
   - Keep `bound` and `constant` strings on `deficiency_upper_bounds` untouched and keep
     `constant` absent from `upper_bounds`.
   - Extend with an `above_integer_bounds` list (for Kearney–Shiu, Bui/McClenagan
     corollary, Daniel `#1245`, and pending Karakuş `#1245` comment) and a
     `fixed_deficit_families` list (joining $c = 0\ldots7+$ to `results.yaml`).
2. **Add two schema-enforced companion registers under `packing/frontier/`:**
   - `packing/frontier/general-theorems.yaml` + `general-theorems.schema.yaml`
     (`packing.squares:GeneralTheorems/v1`, stable IDs `G-001`, …): structured records
     for universal $s(n)$ lower bounds, exact transfer laws, construction families (with
     `X-049` transience note), compactness/algebraicity/Galois, rigidity/moduli,
     duality/obstructions, adjacent theorems, and historical errata (`E-001`, …), each
     cross-linked to `results.yaml` (`T-NNN`), archived papers, and review artifacts.
   - `packing/frontier/open-questions.yaml` + `open-questions.schema.yaml`
     (`packing.squares:OpenQuestions/v1`, stable IDs `Q-001`, …): structured catalogue
     of open conjectures, open questions, pending-review claims, recently settled
     landmarks, and disproved conjectures, with `actor`, `status`, `scope`,
     `attributed_to`, `primary_sources`, `lean_conjecture_ref` (e.g.
     `Sqpack/Conjectures.lean` symbol), and `dynamic_metric` hook (for live computations
     like first open plateau or $n_2$ bracket).
3. **Staged path to `think-kqi1`:**
   - Phases 1–2 ship cleanly on enriched `asymptotic-waste-bounds.yaml` +
     `general-theorems.yaml` + `open-questions.yaml` with stable `A-NNN`/`G-NNN`/`Q-NNN`
     URL anchors (`asymptotics.html#A-001`) and zero disruption to `results.yaml`’s
     finite-count pipeline.
   - Phase 4 resolves `think-kqi1` by deciding whether pure asymptotic theorems graduate
     into `results.yaml` under `scope: {kind: asymptotic}` (earning `T-NNN` IDs) or
     remain in `asymptotic-waste-bounds.yaml` with first-class ingestion into
     Contributor Profiles and `all-results` cross-indexes.

### 4. Site Integration, Styling, and Browser Floor

- **Zero new JavaScript for v1:** Reuse `TABLE_SCRIPT` (`table.js`, using its native
  `<select data-filter="...">` controls), `POPOVER_SCRIPT` (`popover.js`), and
  `rating-tooltips.js`. Do not pair `filter-menu.js` with `table.js` (because
  `filter-menu.js` requires caller-owned selection state and `squares:filterschange`
  wiring that `table.js` does not consume).
  No additions to `check_site_scripts.FAMILIES` or `tsconfig.overview.json` are
  required, and every figure and table renders cleanly with JavaScript disabled.
- **Colour tokens and SVG discipline:** Document any new semantic plot tokens in
  `packing/devtools/templates/paper-design.md` first and declare them in both light and
  dark `:root` blocks of `packing/devtools/templates/site.css` (or reuse existing
  declared tokens there) so `devtools.check_colour_tokens` passes with zero raw colours.
  All four SVGs are deterministic build-time inline `<svg>` generated in Python
  (`render_asymptotics.py`), with no titles or prose sentences inside `<svg>` (captions
  live in `<figcaption>`), fitting cleanly down to 320px viewports.
- **Exact site build touchpoints:**
  - New renderer and template: `packing/devtools/render_asymptotics.py` and
    `packing/devtools/templates/asymptotics-article.md`.
  - Navigation and homepage: `packing/devtools/site_navigation.py` (add
    `Asymptotic Frontier` under `Results`), `packing/devtools/render_overview.py` (call
    `render_asymptotics` in the site build and register all new template/data inputs in
    `render_overview.inputs()` / `RENDER_INPUTS`).
  - URL inventory: `packing/devtools/site_urls.py`, `packing/site-urls.yaml`, and
    `docs/project/site-urls.md` (`site_urls --write` and
    `--check --history-ref origin/main`).
  - Cross-links: bottom `.site-action-row` of `frontier.html` and `results.html`, plus
    `tutorials.html` and `resources.html` (preserving canonical GitHub URLs in
    `render_changelog._target()` per `test_changelog.py`).
  - Deployment triggers: keep `render_overview.inputs()` and both `push` and
    `pull_request` path filters in `.github/workflows/pages.yml` synchronized (enforced
    by `test_the_pages_filter_covers_every_overview_input`).

### 5. Research Survey Revisions

Revise four survey surfaces so the dual-frontier framing is consistent everywhere:

1. **`frontier.html`
   ([`packing/devtools/templates/frontier-article.md`](../../../../packing/devtools/templates/frontier-article.md)):**
   Update the opening paragraph to identify `frontier.html` as the **finite-count
   frontier** ($n = 1\ldots\text{COUNT}$) and add a concise companion banner/callout
   summarizing the standing asymptotic orders ($W(k + \tfrac{1}{2}) = \Theta(k^{3/5})$,
   $c^*(k) = \Theta(k^{3/8})$, and $\delta_k$ bracket) with a direct link to
   `asymptotics.html` for the asymptotic and general-theorem frontier.
2. **[`packing/frontier/README.md`](../../../../packing/frontier/README.md):** Reframe
   the opening and `## Source Datasets and Their Schemas` to explain that the frontier
   directory houses both the finite-count case corpus (`cases/`) and the asymptotic,
   general-theorem, and open-question registers (`asymptotic-waste-bounds.yaml`,
   `general-theorems.yaml`, `open-questions.yaml`), updating `## Cross-References` to
   point to `asymptotics.html`.
3. **Historical `SYNOPSIS.md` (retired in `#1426` into
   [`research-2026-10-01-s-n-program-chronicle.md`](../../research/research-2026-10-01-s-n-program-chronicle.md)):**
   Originally planned for dual-frontier survey updates; after `#1426` archived the
   frozen chronicle and relocated live contracts into `operating-rules.md` and
   `conventions.md`, Phase 3 routes live dual-frontier survey prose to `README.md`,
   `packing/frontier/README.md`, and `frontier.html`.
4. **[`docs/project/research/research-2026-08-22-packing-11-unit-squares.md`](../../research/research-2026-08-22-packing-11-unit-squares.md):**
   Preserve the historical 2026-08-25 / 2026-10-05 prose under `### Asymptotic theory,
   and why it does not help` per [`conventions.md`](../../../../conventions.md) §7, and
   prepend a short dated addendum note directing readers to `asymptotics.html` and the
   current registers for the November–December 2026 breakthroughs.

### 6. Tutorials and Learning Documentation Updates

Update the learning path so newcomers and technical readers encounter asymptotics,
general theorems, and open questions cleanly:

| Document | Current gap | Planned update |
| --- | --- | --- |
| [`TUTORIAL.md`](../../../../TUTORIAL.md) | Zero coverage of $W(x)$, $c^*(k)$, large-$n$ limits, or effective vs. ineffective constants; §5 example still cites $n = 17$ as open (`T-153`/`T-154` at `V0/C1`, stale after `T-417` `V3/C3`) | Add a short plain-language section **“What Happens as $n$ Grows”** introducing $W(x)$, $c^*(k)$, and $s(n)$ across one integer cycle (plus why “proved asymptotically” differs from “explicit constant” and why finite patterns eventually break); refresh the §5 example to reflect the current record; link to `asymptotics.html` in §7 Further Reading |
| [`TUTORIAL-ADVANCED.md`](../../../../TUTORIAL-ADVANCED.md) | Mentions Erdős–Graham once (line 2116); no explanation of asymptotic proof methods, deficiency bounds, or open-problem taxonomy | Add a new section **Asymptotic and Infinite-Family Proof Methods** covering tilted strips and trapezoid chaining (Erdős–Graham through Bui/McClenagan), good-squares reduction, Fourier mixed-mode rigidity and compactness vs. quantitative smooth kernels (Karakuş vs. Bian), signed tile bounds and slit-immune Sobolev stability (Daniel `#1245`), periodic covers for $s(k^2 - c) = k$ (`T-064`/`T-081`/`T-298`), and effective vs. ineffective constants; update **§8 Results and Open Questions** to split finite and asymptotic/general frontiers (citing Evan Daniel’s open-problems catalogue); expand **§9 Vocabulary** and **§10 Notation** ($W(x)$, $N(x)$, $M(x)$, $c^*(k)$, $\delta_k$, $\lVert x\rVert$, plateau-optimality, ineffective constant) and **§11–§12 Further Reading** |
| [`tutorials-article.md`](../../../../packing/devtools/templates/tutorials-article.md) | Describes tutorials solely in terms of finite $n$, search, and certificates | Update summaries of both tutorials to note coverage of large-$n$ asymptotics, deficiency, and open questions, and cross-link `asymptotics.html` |
| [`papers-article.md`](../../../../packing/devtools/templates/papers-article.md) and [`resources-article.md`](../../../../packing/devtools/templates/resources-article.md) | Asymptotic archive papers lack a curated guide linking classical papers to 2025–2026 developments; Evan Daniel’s Open Problems page is not highlighted alongside his Atlas | Add a short Asymptotics reading trail on `papers.html` linking to `asymptotics.html`, and cite Evan Daniel’s `problems.html` and `Conjectures.lean` on `resources.html` |
| [`packing-methods-article.md`](../../../../packing/devtools/templates/packing-methods-article.md) | Focuses only on finite-$n$ optimization and certificate methods | Add a concise pointer subsection connecting classical fixed-angle families (Göbel, Friedman) to their asymptotic transience (`X-049`) and asymptotic upper/lower proof methods on `asymptotics.html` |
| [`overview-article.md`](../../../../packing/devtools/templates/overview-article.md), [`about-article.md`](../../../../packing/devtools/templates/about-article.md), and [`README.md`](../../../../README.md) | Introduce the project almost exclusively through the finite-$n$ table and visual atlas | Add one concise paragraph/link on each surface presenting the two halves of the knowledge frontier (finite $n$ and asymptotics/general theorems) and linking to `asymptotics.html` |

## Implementation Plan

Phases are ordered so structured data and intake triage land before site rendering,
followed by prose/tutorial updates and optional register unification.

### Phase 1: Structured Registers, Schema Contracts, and Pending Intake Triage

- [x] Triage and record pending asymptotic items and recent registrations in the
  structured registers (`asymptotic-waste-bounds.yaml`, `general-theorems.yaml`,
  `open-questions.yaml`), including `T-424`–`T-529`, pending intake rows
  (`A-032`–`A-034`, `A-043`–`A-046`), and Erdős Problem #106 (`A-027`, `Q-025`, kept
  distinct from verified register rungs without a retained witness).
- [x] Extend `packing/frontier/asymptotic-waste-bounds.schema.yaml` and
  `packing/frontier/asymptotic-waste-bounds.yaml` with structured fields (`id`, `actor`,
  `regime`, `exponent`, `effectiveness`, `standing`, `table_bound`, `review_artifact`,
  `issue`, `lean_ref`, `result_ids`, `alternate_result_ids`, `contributors`,
  `contributor_roles`), `above_integer_bounds`, and `fixed_deficit_families` (deriving
  `V/C/S` rungs from `results.yaml` rather than hand-typing `rungs`), while preserving
  every `deficiency_family.py` exact-string and no-`constant` invariant.
- [x] Create schema-enforced `packing/frontier/general-theorems.yaml` +
  `general-theorems.schema.yaml` and `packing/frontier/open-questions.yaml` +
  `open-questions.schema.yaml`, populating all verified general theorems, historical
  errata, and open questions (including attributed entries from Evan Daniel’s
  `problems.html` and `Conjectures.lean`).
- [x] Add schema and cross-reference checks to `devtools` validation (`--records` and
  `--fast`) asserting that every `result_ids` / `alternate_result_ids` target exists in
  `results.yaml`, every `review_artifact` path resolves, rigidity claims match case
  records, no hand-typed `rungs` appear, and `deficiency_family.py` stays strictly
  green.

### Phase 2: `asymptotics.html`, Inline SVG Figures, and Dual-Frontier Site Integration

- [x] Add any required plot semantic colour tokens to
  `packing/devtools/templates/paper-design.md` and both light and dark `:root` blocks of
  `packing/devtools/templates/site.css` (or reuse declared tokens there).
- [x] Implement `packing/devtools/render_asymptotics.py` and
  `packing/devtools/templates/asymptotics-article.md`:
  - Build the Executive 3-Card Frontier Strip and Sections 1–5 directly from
    `asymptotic-waste-bounds.yaml`, `general-theorems.yaml`, `open-questions.yaml`,
    `results.yaml`, and `frontier/` (with zero prose scraping, dynamic computation of
    the small-$k$ $c^*(k)$ staircase table and first open non-integer plateau, and
    pure-stdlib curve helpers parity-tested against `deficiency_family.py` so
    `render_overview` does not pull `cases.asymptotic` into change-scoped import
    closures).
  - Build the four deterministic inline `<svg>` figures: One-Cycle Phase Diagram,
    51-Year $W(x)$ Exponent Squeeze, Log-Log $c^*(k)$ Crossover Map (parity-verified
    against `deficiency_family.py`), and Row Anatomy $s(k^2 + d) - k$.
  - Reuse `table.js` (native `<select data-filter>` controls), `popover.js`, and
    `rating-tooltips.js` with zero new JavaScript.
- [x] Wire `asymptotics.html` into `site_navigation.py`
  (`Results → Asymptotic Frontier`), `render_overview.py` (including
  `render_overview.inputs()` / `RENDER_INPUTS`), `site_urls.py`
  (`packing/site-urls.yaml` and `docs/project/site-urls.md`),
  `.github/workflows/pages.yml` (both `push` and `pull_request` paths), and cross-links
  on `frontier.html`, `results.html`, `tutorials.html`, and `resources.html`.
- [x] Update `packing/devtools/templates/frontier-article.md` (`frontier.html`) to frame
  finite vs. asymptotic frontiers and surface the standing asymptotic summary callout.

### Phase 3: Research Survey, Tutorials, and Learning Documentation Updates

- [x] Revise the research survey surfaces:
  - [`packing/frontier/README.md`](../../../../packing/frontier/README.md)
    (dual-frontier framing and new schema inventory).
  - `SYNOPSIS.md` (retired in `#1426`; dual-frontier updates carried on `README.md` and
    `packing/frontier/README.md`).
  - [`docs/project/research/research-2026-08-22-packing-11-unit-squares.md`](../../research/research-2026-08-22-packing-11-unit-squares.md)
    (dated pointer addendum above `### Asymptotic theory, and why it does not help`,
    preserving historical text verbatim).
- [x] Revise tutorials and learning pages:
  - [`TUTORIAL.md`](../../../../TUTORIAL.md) (add “What Happens as $n$ Grows”, refresh
    stale §5 $n = 17$ example, add §8 Further Reading links).
  - [`TUTORIAL-ADVANCED.md`](../../../../TUTORIAL-ADVANCED.md) (add Asymptotic and
    Infinite-Family Proof Methods section, split §8 Results and Open Questions into
    finite and asymptotic/general frontiers citing Evan Daniel’s open-problems page,
    update §9–§12).
  - Site templates and front door: `tutorials-article.md`, `resources-article.md`, and
    `README.md` (leaving versioned `packing-methods-article.md` untouched for its own
    release). `overview-article.md` and `about-article.md` gained only the renamed
    Results Table link and the shared navigation entry.
- [ ] Deferred to `think-dbxe`: the two-halves paragraphs on `overview-article.md` and
  `about-article.md`, and the asymptotics reading trail on `papers-article.md` (§6).
- [x] Run `devtools.check_math_markup`, `make format`, and `pprose-de-slop` /
  `pprose-common-edit` passes over every modified durable Markdown file.

### Phase 4: Contributor Profile Credit and `think-kqi1` Non-Finite Register Unification

- [x] Add an “Asymptotic and General Theorems” section to generated Contributor Profiles
  (`profiles/<person>.html`) linking directly to `asymptotics.html#<id>` so authors,
  formalizers, verifiers, and erratum correctors of pure asymptotic theorems receive
  role-labeled credit alongside finite-$n$ entries.
- [x] Record the permanent two-register cross-index contract (`think-kqi1` remains open
  solely for universal evidence-entry design inside `packing/frontier/evidence.yaml`).

## Testing Strategy

- **Schema and contract verification:** Run `packing-validate --records` and pytest
  coverage for `asymptotic-waste-bounds.yaml`, `general-theorems.yaml`,
  `open-questions.yaml`, and `cases/asymptotic/deficiency_family.py` (confirming exact
  crossover numbers, string equality contracts, and no `constant` key on
  `upper_bounds`).
- **Renderer and dynamic-metric tests:** Add unit tests for `render_asymptotics.py`
  verifying deterministic HTML and inline SVG output, exact data-driven plot coordinates
  parity-verified against `deficiency_family.py`, live small-$k$ $c^*(k)$ staircase
  table computation, live first-open-plateau computation, no broken `T-NNN` or review
  links, and zero raw unrendered LaTeX or unescaped table bars.
- **Site, accessibility, and browser floor:** Run `site_urls --check --history-ref
  origin/main`, `devtools.check_colour_tokens`, `devtools.check_no_embedded_js`,
  `test_site_navigation.py` (including 35em prose measure and 320px mobile viewport),
  and `check_site_rendering` (Playwright checks with JS on and off, light and dark
  themes, `CLS <= 0.1`, `LCP <= 4000ms`, zero console errors, and
  `HTML < HARD_HTML_LIMIT`).
- **Documentation and math gates:** Run `make format`, `devtools.check_table_cells`,
  `devtools.check_documentation`, `devtools.check_math_markup`, and
  `packing-validate --fast` (checking wall budgets per `OR-14` and `OR-17`).

## Rollout Plan

1. Merge this plan specification PR (`S1`, planning documentation only) and open the
   phased `tbd` tracking beads linked to this spec.
2. Execute Phase 1 as a self-contained data and intake PR so schemas, pending reviews,
   and cross-reference tests stabilize before rendering code depends on them.
3. Execute Phase 2 to launch `asymptotics.html`, its four inline SVGs, site navigation,
   and the updated `frontier.html` dual-frontier framing; verify live deployment on
   `squaremath.org/asymptotics.html` after Pages build completes.
4. Execute Phase 3 to bring the research survey (`packing/frontier/README.md`,
   `SYNOPSIS.md`, historical research report) and all tutorials and learning docs into
   alignment with the live page.
5. Execute Phase 4 to wire asymptotic theorem credit into Contributor Profiles and close
   `think-kqi1`.

## Open Questions

1. **Page scope — unified `asymptotics.html` vs.
   split `theorems.html`:** Should Section 4 (compactness, algebraicity/Galois groups,
   rigidity/moduli, continuous LP duality, piercing/adjacent theorems) live on
   `asymptotics.html` (titled *Asymptotics and General Theorems*, nav label
   `Asymptotics`), or split into a second top-level `theorems.html` page later?
   *(Recommended: unified `asymptotics.html` for v1 so visitors see the complete
   non-finite theorem frontier in one place without diluting the `Results` menu.)*
2. **Pending intake claims on launch (Karakuş `#1245` comment `8be3389` and
   `79e7a2e`):** Should Phase 2 wait for Stage 4 review of Karakuş’s claimed
   $\delta_k \asymp k^{-2/5}$ and uniform $W(k - \delta) \ge c\,k^{3/8}$, or launch
   `asymptotics.html` with a clearly badged `Pending Intake / Unreviewed` status pill
   for unreviewed items?
   *(Recommended: run the fast W1/W2 triage in Phase 1 first, and still support a
   `pending_intake` badge in the schema so future breakthroughs never force the page to
   go silent or overstate review status.)*
3. **Register identity (`think-kqi1`):** Should pure asymptotic theorems keep stable
   `A-NNN` / `G-NNN` identifiers in their dedicated registers with profile and
   cross-page links, or migrate into `results.yaml` with `T-NNN` IDs and a new
   non-finite `scope` field in Phase 4? *(Recommended: ship Phases 1–3 on
   `A-NNN`/`G-NNN` for zero finite-register churn, then decide in Phase 4 whether
   `T-NNN` unification pays for its schema surface.)*
4. **Initial SVG set for v1:** Ship all four inline SVG figures in Phase 2 (One-Cycle
   Phase Diagram, 51-Year $W(x)$ Exponent Squeeze, Log-Log $c^*(k)$ Crossover Map, and
   Row Anatomy $s(k^2 + d) - k$), or start with Figures 1–3 and add Figure 4 in a fast
   follow-up? *(Recommended: all four in Phase 2; every figure is small, deterministic
   inline SVG computed from existing data, and Figure 4 anchors Actor 3 visually.)*
5. **Erdős Problem #106 verification:** Evan Daniel’s `problems.html` reports that
   Erdős’s conjecture $f(k^2 + 1) = k$ was disproved in 2026 via Lean-checked
   $f(17) > 4$, contradicting row 3 of `related_results` in our current
   `asymptotic-waste-bounds.yaml`. Confirm primary source and Lean artifact during Phase
   1 before revising the register row.

## References

- [`packing/frontier/asymptotic-waste-bounds.yaml`](../../../../packing/frontier/asymptotic-waste-bounds.yaml)
  and
  [`asymptotic-waste-bounds.schema.yaml`](../../../../packing/frontier/asymptotic-waste-bounds.schema.yaml)
- [`packing/cases/asymptotic/deficiency_family.py`](../../../../packing/cases/asymptotic/deficiency_family.py)
- [`packing/frontier/results.yaml`](../../../../packing/frontier/results.yaml) and
  [`packing/frontier/STATUS.md`](../../../../packing/frontier/STATUS.md)
- [`packing/campaign/explorations/X-049-families-shading-and-the-large-n-limit.md`](../../../../packing/campaign/explorations/X-049-families-shading-and-the-large-n-limit.md)
- [`docs/project/research/research-2026-09-10-x027-fractional-duality.md`](../../research/research-2026-09-10-x027-fractional-duality.md)
- [`docs/project/research/research-2026-08-22-packing-11-unit-squares.md`](../../research/research-2026-08-22-packing-11-unit-squares.md)
- Asymptotic reviews:
  [`review-2026-12-02-karakus-1117-asymptotic.md`](../../reviews/review-2026-12-02-karakus-1117-asymptotic.md),
  [`review-2026-12-07-arabese-1143-five-ninths.md`](../../reviews/review-2026-12-07-arabese-1143-five-ninths.md),
  [`review-2026-12-13-karakus-1228-half-integer.md`](../../reviews/review-2026-12-13-karakus-1228-half-integer.md),
  [`review-2026-12-14-evand-1245-above-integer-lean.md`](../../reviews/review-2026-12-14-evand-1245-above-integer-lean.md),
  [`review-2026-12-14-wand125-1249-deficiency-upper.md`](../../reviews/review-2026-12-14-wand125-1249-deficiency-upper.md),
  [`review-2026-10-11-final-asymptotic-and-grading.md`](../../reviews/review-2026-10-11-final-asymptotic-and-grading.md),
  [`review-2026-11-02-ryu-quarter-cube-strongest-tier.md`](../../reviews/review-2026-11-02-ryu-quarter-cube-strongest-tier.md),
  [`review-2026-10-25-fang-theorem-a.md`](../../reviews/review-2026-10-25-fang-theorem-a.md),
  [`review-2026-10-14-fang-excess-theorem-and-direct-certificates.md`](../../reviews/review-2026-10-14-fang-excess-theorem-and-direct-certificates.md),
  [`review-2026-10-02-green-ds7-theorem9.md`](../../reviews/review-2026-10-02-green-ds7-theorem9.md),
  [`review-2026-10-05-evand-square-packing-atlas.md`](../../reviews/review-2026-10-05-evand-square-packing-atlas.md)
- Evan Daniel’s Square Packing Atlas — Open Problems and Conjectures:
  [`evand.github.io/square-packing/problems.html`](https://evand.github.io/square-packing/problems.html)
  (revised 2026-10-07 / 2026-10-10) and
  [`evand/square-packing/lean/Sqpack/Conjectures.lean`](https://github.com/evand/square-packing/blob/main/lean/Sqpack/Conjectures.lean)
- Site and documentation architecture:
  [`packing/devtools/site_navigation.py`](../../../../packing/devtools/site_navigation.py),
  [`packing/devtools/render_overview.py`](../../../../packing/devtools/render_overview.py),
  [`packing/devtools/templates/frontier-article.md`](../../../../packing/devtools/templates/frontier-article.md),
  [`packing/frontier/README.md`](../../../../packing/frontier/README.md),
  [`TUTORIAL.md`](../../../../TUTORIAL.md),
  [`TUTORIAL-ADVANCED.md`](../../../../TUTORIAL-ADVANCED.md),
  [`plan-2026-10-14-basic-and-advanced-tutorials.md`](plan-2026-10-14-basic-and-advanced-tutorials.md),
  [`plan-2026-10-22-site-navigation.md`](plan-2026-10-22-site-navigation.md)
- Plan tracking beads: epic `think-1yn9` (Phase 1 `think-kpvh`, Phase 2 `think-7nv2`,
  Phase 3 `think-fb7m`, Phase 4 `think-zxxr`).
- Related tracking beads: `think-kqi1` (infinite theorem families in result schemas),
  `think-s786` (Karakuş `79e7a2e` uniform below-integer waste), `think-unl7` (Karakuş
  `8be3389` above-integer comment), `think-pf37` (Daniel `13da782` $k^{2/5}$ Lean
  bound), `think-8n5b` (intake pass 2026-12-06), `think-t4at` and `think-iie2`
  (`T-395`), `think-hwpr` (`T-081`), `think-0h7r` (`T-298`), `think-6ojx` (`T-421`),
  `think-gyoy` (`T-428` Lean replay), `think-ubio` (Daniel `ExplicitCoarse.lean`),
  `think-0fa1` (Fang `wedge/`), and `think-fqp6` (`RyuLayers`).

<!-- This document follows common-doc-guidelines.md.
See github.com/jlevy/practical-prose and review guidelines before editing.
-->
