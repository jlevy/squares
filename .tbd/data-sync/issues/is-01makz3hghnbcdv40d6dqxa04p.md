---
type: is
id: is-01makz3hghnbcdv40d6dqxa04p
title: "Review the asymptotic mathematics of stack #1339 at 0ef19a91a4"
kind: task
status: closed
priority: 2
version: 4
spec_path: docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md
definition:
  text: |
    # Mathematical Correctness Review of Stack #1339

    I would hold publication until the false statements, missing hypotheses, and evidence
    labels below are corrected.
    The headline orders for half-integer waste and deficiency and the global and mid-row
    side-length estimates agree with the cited results at their recorded evidence levels.

    The review compares stack head 0ef19a91a4 against 301806fcfb and checks relevant changes
    on local origin/main at 466a11a5d3. Three Astra Max reviewers independently covered
    waste, deficiency, and side length.
    The coordinator checked the general-theorem register, cross-register consistency,
    changes on main, and the Erdős #106 witness.
    The review is tracked in think-10om. The stack contains
    [#1274](https://github.com/jlevy/squares/pull/1274),
    [#1335](https://github.com/jlevy/squares/pull/1335),
    [#1336](https://github.com/jlevy/squares/pull/1336),
    [#1337](https://github.com/jlevy/squares/pull/1337),
    [#1338](https://github.com/jlevy/squares/pull/1338).

    ## Wasted Space and Covering

    - **Q-008 has a counterexample as written.** Set $x=k+k^{-2}$ and $d=x^2-k^2=2/k+k^{-4}$
      for $k\ge3$. The grid and area bound force $N(x)=k^2$, so $W(x)=d\to0$. The integer
      covering count is at least $k^2+1$, so $C(x)\ge1-d$. Thus unrestricted
      $C(x)=\Theta(W(x))$ is false.
      Keep the separate $O(x^{3/5})$ covering question and specify a domain, such as
      half-integers, for a comparison of orders.
      [Q-008](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L162),
      [G-021](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L343),
      [Table summary](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L896).
    - **The Roth–Vaughan and Bian lower bounds lose their domains.** Roth–Vaughan require
      $a(a-\lfloor a\rfloor)>1/6$. On the same sequence $a=k+k^{-2}$,
      $W(a)=o((a\lVert a\rVert)^{1/2})$. Bian requires a fixed $0<\delta\le1/2$,
      $\delta\le\{L\}\le1-\delta$, and a large enough $L$ depending on $\delta$. The integer
      sequence would otherwise refute the bound.
      Restore these hypotheses in the tutorial summaries and Q-001. Describe Roth–Vaughan’s
      geometric chain argument in place of the trigonometric-sum attribution.
      [Advanced tutorial](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/TUTORIAL-ADVANCED.md#L1747),
      [Reading notes](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/TUTORIAL-ADVANCED.md#L2219),
      [Q-001](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L45),
      [Roth–Vaughan source](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/resources/papers/roth-vaughan-1978-inefficiency-packing-squares.md#L49).
    - **Q-007 reverses Bui’s trapezoid conjecture.** Bui conjectures that waste
      $o(x^{1-\gamma/2})$ is impossible for right trapezoids of height $x$ with base
      difference $\Theta(x^{1-\gamma})$ and $0<\gamma<1$. The register and compact formula
      give an $O(x^{1-\gamma/2})$ upper-bound question.
      [Q-007](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L147),
      [Table summary](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L892),
      [Bui, Conjecture 6.21](https://arxiv.org/html/2508.04603v2#S6.SS3).
    - **Figure 1 depicts half-integer samples as peaks.** At any $x_0>0$, $N(x)$ remains
      constant immediately to its right until the next packing threshold, so $W(x)$ strictly
      increases there. Label the half-integers as samples attaining the worst-case order and
      the drawn curve as schematic.
      The order $\Theta(k^{3/5})$ also holds at every fixed $k+r$ with $0<r<1$, with
      constants allowed to depend on $r$.
      [Article](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/templates/asymptotics-article.md#L26),
      [Figure 1 label](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L1948),
      [Caption](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2009),
      [A-013](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L544).
    - **Q-021’s one-angle baseline fails for a freely chosen common angle.** Take
      $\beta=0.9$ and infinitely many $k$ with $\{\sqrt2k\}\in[3/4,7/8]$. With
      $m=\lceil\sqrt2k\rceil$, place unit diamonds at $(i/\sqrt2,j/\sqrt2)$ for
      $1\le i,j\le m$ and $i+j$ even.
      The outer coordinate is $(m+1)/\sqrt2<k+0.9$. Each pair has $\ell_1$ distance at least
      $\sqrt2$. The count is at least $m^2/2\ge k^2+\sqrt2k/8$, so
      $W_1(k+0.9)\le(1.8-\sqrt2/8)k+O(1)$ on this subsequence.
      The upright grid gives $2\beta k+\beta^2$ as an upper bound.
      Limit the claim about linear waste for fixed-angle constructions to the named
      nonintegral classical constructions.
      For example, an upright packing of $k^2-1$ squares at side $k$ wastes 1 and attains
      the optimum.
      [Q-021](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L397),
      [Tutorial](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/TUTORIAL.md#L379),
      [Article](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/templates/asymptotics-article.md#L109).
    - **New author results already in intake affect Q-005 and Q-021.** Karakuş’s Lean source
      reports $W_2(L)\le36L^{2/3}$ for $L\ge4{,}000{,}000^3$ and $W_3(L)\le1800L^{3/5}$ for
      $L\ge2000^5$. It also exports the unrestricted $1800L^{3/5}$ bound.
      Successful verification would refute linear growth for two angles and give an explicit
      constant at the sharp unrestricted exponent.
      Add these as pending and qualify the strongest-explicit-bound claims.
      [Q-005](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L119),
      [Intake watch](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/campaign/intake-watch.yaml#L4323),
      [Pinned Lean declarations](https://github.com/Hakkush-07/square-packing/blob/6e51f3b4fa4dfd233ae5b3d99cdba45ed1c8ac5a/SquarePacking/WastedSpace/Orientations.lean#L115-L146).
    - **Correct the chronology and historical statements.** McClenagan’s February 2026
      preprint comes from his 2024 thesis.
      Figure 2 can retain the arXiv date if it states the dating convention.
      Correct the tutorial’s chronology and A-029’s joint 2025 attribution.
      Retain Montgomery’s $+\varepsilon$ on Figure 2. Q-002 needs “for some fixed $c>0$” for
      Challenges 2 and 3. At $c=0$, the second statement changes disposition.
      E-003 should describe Göbel as the earliest printed source identified for $10^{-100}$.
      E-008 should cite D-304 for the sign error in addition to the transcription defects.
      [Figure 2](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2336),
      [Advanced tutorial](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/TUTORIAL-ADVANCED.md#L1742),
      [A-029](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1477),
      [Q-002](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L60),
      [E-003](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L405),
      [E-008](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L455),
      [McClenagan’s thesis note](https://arxiv.org/abs/2602.01484),
      [Bui’s independent-discovery note](https://arxiv.org/html/2508.04603v2#S1.SS1).

    ## Deficiency and Figure 3

    - **Q-012 is false at $k=1$.** Since $s(1)=1$ and $s(2)=2$, $c^*(1)=0$ and $c^*(2)=2$.
      The literal inequality gives $2\le1$. Restrict the question to $k\ge2$ and flag the
      same boundary in the linked Lean proposition.
      State $k\ge2$ for the three-term equality involving Ryu’s $M(k)$ and define $M$ using
      closed-set disjointness.
      At $k=1$, $M(1)=1$ while $W(1^-)=c^*(1)+1=1$.
      [Q-012](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L223),
      [Table summary](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L903),
      [Article](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/templates/asymptotics-article.md#L53),
      [Plan](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/docs/project/specs/active/plan-2026-12-15-asymptotics-and-theorem-frontier.md#L255).
    - **Figure 3 labels individual bounds as exact deficiency values.** Its $1$ at $10^8$
      and $3$ at $10^{27}$ are projected values of separate Ryu bounds.
      A-042 gives $c^*(k)\ge7$ throughout that range, and A-011 itself gives a much larger
      lower bound at $10^{27}$. The displayed lower curve omits the fixed-deficit floor.
      Its upper curve gives $15,15,16$ at $k=10,11,18$ where verified packings yield
      ceilings $9,10,15$ from $n=90,110,308$. Include the finite winners and fixed-deficit
      floor or label the curves as selected bounds and identify interpolated segments.
      [Upper curve](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2508),
      [Caption](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2789),
      [A-042](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1614).
    - **Ryu’s coefficient needs the integer projection and threshold.** The strict
      $k^2-M(k)>0.06285k^{1/3}$ at $k\ge10^{24}$ implies
      $c^*(k)\ge\lfloor0.06285k^{1/3}\rfloor$. The card drops both the floor and the
      threshold. The article and Q-010 should identify the exact target and distinguish the
      finite threshold checked in the project review from the paper’s liminf statement.
      The A-023 display pairs tier A5’s $40.62k^{3/8}+1.4\times10^{-5}$ with the first
      tier’s $2.48\times10^{12}$ cutoff.
      A5 begins at $3.4\times10^{26}$.
      [Card](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2969),
      [Article](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/templates/asymptotics-article.md#L66),
      [Q-010](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L192),
      [A-023 compact formula](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L832),
      [A-023 tiers](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1315),
      [Ryu constant review](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/docs/project/reviews/review-2026-11-02-ryu-quarter-cube-strongest-tier.md#L454).
    - **The 143,652 crossover is against Daniel alone.** At that $k$, Daniel, Fang A, and
      Hosono give $2147,2145,2146$. Against the minimum, Hosono first ties at 143,917, first
      leads at 144,454, and leads permanently from 145,265. Label Fang’s last strict win and
      last tie as endpoints, since the comparison switches more than once.
      [Figure 3 caption](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2795),
      [Fang comparison](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1053).
    - **The staircase can promote a reported witness to verified exactness.** It takes the
      minimum of reported and verified upper bounds before setting the exact flag.
      In a reproduction using current rows, setting only the reported upper bound for
      $s(43)$ to $6.99999999999999$ makes the page call $c^*(7)=5$ verified.
      The verified interval remains $[5,7]$. Compute a verified-only ceiling for exactness
      and retain the combined ceiling for best-known packings.
      The current exact rows at $k=2,3,5$ have verified witnesses.
      [Staircase](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L1593),
      [Verified label](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L3714).
    - **Fixed-deficit summaries lag their own rows.** The register introduction still defers
      $c=7$ and starts $c=5$ at $k\ge7$. A-040 and A-042 give verified ranges $k\ge5$ and
      $k\ge11$. Q-014 can distinguish the $k=6,c=6$ exact claim T-464 at V3/C2 from the
      other C3-open cases.
      Q-013 gives an older $s(110)$ packing as an approximate optimum.
      T-460 supplies a verified upper bound below $10.994567$, and the optimum is open.
      [Register overview](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L69),
      [A-040](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1580),
      [A-042](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1614),
      [Q-013](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L245),
      [Q-014](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L255),
      [Case 110](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/n-110.md#L34).

    ## Side Length and General Theorems

    - **G-002 understates T-180’s verification.** T-180 stands at V3/C3/S4 on the pinned
      stack. T-456 records the fast alternate replay across all 34 families.
      G-002 and the contributor profiles give the old reported/V0/C1 standing.
      The article, plan, and Q-024 list the original 4,294-hour route as a pending
      verification requirement.
      Give T-180 its current standing and retain the expensive route as an alternate proof
      path. The promotion raised zero standing verified floors within $n\le324$.
      [G-002](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L55),
      [Replay list](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/templates/asymptotics-article.md#L172),
      [Q-024](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L460),
      [T-456 review](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/docs/project/reviews/review-2026-12-20-de-winter-1350-t180-fast-verification.md#L404).
    - **A-030 can state its exact bound.** T-083 gives
      $\delta_k\ge2/(\sqrt{(2k-1)^2+4}+2k-1)$ for $k\ge3$. The unspecified $O(k^{-3})$
      remainder makes the displayed expansion unusable as an explicit numerical floor.
      The elementary area difference is $\sqrt{k^2+1}-k<1/(2k)$. T-180 already gives a
      stronger closed-form floor at $k=7$, and T-395 gives $\delta_7>7/16$. Credit the
      radical as a simple universal bound.
      Define $\Theta$ in the basic tutorial by two-sided constant factors.
      For example, $k^a$ and $k^a\log k$ can share an exponent without having the same
      order.
      [A-030](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1488),
      [Basic tutorial](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/TUTORIAL.md#L337),
      [G-003](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L69).
    - **Q-016 can tighten the upper endpoint of the $n_2$ bracket to 42.** Kearney–Shiu’s
      published endpoint is 43. The retained Couzo #763 rational certificate at
      $n=1765=42^2+1$ replayed on both exact routes and gave side $<42.5$, rounded upward to
      $42.487684364192$. The replay checked 4,173 candidate pairs out of 1,556,730 with zero
      failures. Distinguish the beyond-horizon certificate from the published result and give
      its registration status.
      [Q-016](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L310),
      [Frontier card](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L2984),
      [Couzo review packet](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/resources/web/couzo-issue763-2026-10-23/README.md#L23).
    - **A-032 loses the small-$\epsilon$ condition and conflates revisions.** At
      $\epsilon=1$, the $(k+1)^2$ grid beats $k^2$ with zero waste, refuting the
      unrestricted claimed $\epsilon^{-3/2}$ floor.
      At the pinned 8be3389 revision the lower bound and shelf are unconditional, and the
      matching upper bound assumes the $3/5$ waste estimate.
      Later source proves an unconditional matching upper at a different pin.
      Keep the claims and evidence of the two revisions distinct.
      A-028 can identify Kearney–Shiu’s published explicit bound while acknowledging
      Daniel’s pending improvement.
      [A-032](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/asymptotic-waste-bounds.yaml#L1633),
      [Intake watch](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/campaign/intake-watch.yaml#L3518),
      [Earlier Lean source](https://github.com/Hakkush-07/square-packing/blob/8be3389/SquarePacking/WastedSpace/GridThreshold.lean#L509-L516),
      [Later Lean source](https://github.com/Hakkush-07/square-packing/blob/6e51f3b4fa4dfd233ae5b3d99cdba45ed1c8ac5a/SquarePacking/WastedSpace/OrientationThreshold.lean#L163-L185).
    - **Compact formulas lose hypotheses and change conclusions.** G-004 omits
      $s(n)<\lceil\sqrt n\rceil$. At $n=8$ it would assert $3\ge\min(4,24\sqrt2/11)>3$.
      G-006 displays strict area inequality with an all-integers scope.
      G-011 loses its parameter range, so $a=1,b=8$ would give
      $s(71)\le2.5+4\sqrt2<\sqrt{71}$. G-013 changes finitely many local-minimum *side
      values* into finitely many local minima, contradicted by the six-ball of optima at
      $n=17$. For the G-013 proof note, connected-component minima account for only some
      local minima. Finiteness follows from semialgebraic selection on any proposed interval
      of local-minimum values, since a continuous selection would put points of smaller side
      arbitrarily close to the local minimum.
      G-017 drops genericity.
      A $3\times3$ equal-square grid has 20 pair contacts, above $2n-2$. G-020 needs fixed
      separating-axis choices as well as fixed angles for one LP. G-024 needs both sides
      strictly smaller than the target integers, since an inclusive $a\times b$ rectangle
      packs $ab$ squares. Q-020 needs the restriction to noninteger optima, since $s(k^2)=k$
      has degree one. Keep each hypothesis visible in the same cell.
      [Formula overrides](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L839),
      [Q-020 summary](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/devtools/render_asymptotics.py#L923),
      [G-024 statement](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L84),
      [Dewar’s source](https://arxiv.org/abs/2210.10422).
    - **G-009 needs the source’s rectangle conditions.** Equation (2) assumes integer
      dimensions and $\delta<1$. Equation (3) uses the paper’s specific four-rectangle
      arrangement, its two integer blocks, and its two squeezable blocks.
      [G-009](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L161),
      [Arslanov, Mustafin, and Shangitbayev, Section 2](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/resources/papers/arslanov-improved-packings-n-n-1.md#L65).
    - **G-023 conflates two results.** The 64-rectangle example has packing number 16 and
      hitting number at least 32, refuting Wegner’s conjecture for rectangles.
      Its clique-LP integrality gap is 2. A separate family approaches $5/2$. Clarify this
      in G-023, Q-027, and the compact formula.
      G-014 should identify the splitting field of the minimal polynomial as the field with
      Galois group $S_{18}$.
      [G-023](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L368),
      [Q-027](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L517),
      [G-014](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/general-theorems.yaml#L226),
      [Wegner counterexamples, Sections 3–4](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/resources/papers/wegner-counterexamples-rectangles.md#L115).

    ## Erdős Problem #106

    I reconstructed the published rational $n=17$ layout from $a=96363407/219038480$,
    $u=211886647/1095192400$, and rotation cosine and sine $255/257,32/257$. Using rational
    vertex coordinates, I checked 68 vertices inside the unit square and a separating axis
    for all 136 unordered pairs.
    The axes were the two coordinate axes and the two rotated axes.
    Touching is valid, so equality on a projection boundary passes.
    The 17 positive lengths sum to $2190452873/547596200=4+68073/547596200$, confirming the
    counterexample at $k=4$.

    For the implication at larger $k$, embed the side-$k$ rescaled packing in a side-$(k+1)$
    square and fill the border with $2k+1$ unit squares.
    Rescaling to side 1 preserves the lower bound on $k(f(k^2+1)-k)$ as $k$ increases.
    Update Q-025’s evidence with the witness and the geometry check, and keep the plateau
    question open.
    [Q-025](https://github.com/jlevy/squares/blob/0ef19a91a4bc4a0f30e440c8d9a43ec8c2e24e1c/packing/frontier/open-questions.yaml#L479),
    [Primary construction](https://github.com/Sprite143/erdos-106-counterexample),
    [Exact coordinates](https://raw.githubusercontent.com/Sprite143/erdos-106-counterexample/main/construct.py),
    [Axis-parallel theorem](https://arxiv.org/abs/2411.07274).

    ## Rebase Against Main

    - **Add the new $c=8$ exact evidence.** At 466a11a5d3, #1399’s addendum records replay
      of all 54 native Lean evaluations for $k\ge24$. It retains compiler trust and assigns
      no new result rung. #1416 gives a complete checker replay for $k=22$, and #1405 reports
      $k=23$ with the witness unavailable to that review.
      Link these exact claims alongside the registered V3/C2 shrinkage results T-458 and
      T-462.
      [#1399 replay](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/docs/project/reviews/review-2026-12-23-asa-1399-k2-minus-8-exact-lean.md#L908),
      [#1416 review](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/docs/project/reviews/review-2026-12-24-de-winter-1416-s476-exact.md),
      [#1405 review](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/docs/project/reviews/review-2026-12-24-tessera-1405-s521-exact.md).
    - **Fold in relevant historical records.** T-471 supplies Bentz’s published $k=5,6$
      anchors for A-038. T-470 and T-472 give G-010 direct Göbel references.
      T-476 gives G-011 exact Friedman references and the 1997 construction date.
      T-470 records the Stromquist gap and repair and should accompany E-005, which can
      specify that the Steps 3–4 repair concerns $s(10)$. T-469 and T-473–T-475 are finite
      case evidence. The backfill supplies no new asymptotic exponent.
      [#1400](https://github.com/jlevy/squares/pull/1400),
      [T-469–T-476](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/packing/frontier/results.yaml#L68482).
    - **Refresh generated references and the data pin.** Main still has 121 proved and 203
      open cases within $n\le324$. Main and the stack changed the same DATA_REVISION line,
      to 3a6320fde6ee8 and 92a6b7911fc4 respectively.
      Recompute the pin and regenerate references after rebase.
      [Main case statuses](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/packing/frontier/STATUS.md),
      [Main data pin](https://github.com/jlevy/squares/blob/466a11a5d380fd8e2b171c256fd753d41f9084fd/packing/src/sqpack/release.py#L811).

    ## Verification

    - All 31 tests in test_asymptotic_registers.py and test_asymptotics_page.py passed under
      Python 3.14.7. Schema validation passed for 414 Markdown artifacts and 980 YAML
      datasets.
    - The deficiency reviewer passed 108 maintained constant checks, 15,020 independent
      A-011 projection checks, and 9,009 A-010 checks, and enumerated the upper-bound
      comparison through $k=220{,}000$. The strict Ryu projection uses the floor, the weak
      projection uses the ceiling minus one, and Hosono’s strict witness uses the ceiling
      minus two.
      [Hosono’s pinned manuscript](https://github.com/wand125/square-packing/blob/b4ed315701592dab2b5013aa07f6d749369dcd5d/problems/square-deficiency/PAPER.md).
    - The side-length reviewer matched Figure 4 against all 36 case records for
      $289\le n\le324$. The dashed curve correctly stops at $d=34$. The first C3-unresolved
      plateau is at $n=29$, and the only record-table candidate is $n=290$. Verified
      thresholds for deficits 0 through 7 are $1,2,2,3,5,5,9,11$. T-382/T-459 and
      T-458/T-462 agree with the source grades and ranges.
    - The side-length estimates follow by inverting the waste bounds.
      A uniform $W(x)=O(x^{3/5})$ gives $s(n)=\sqrt n+O(n^{-1/5})$ by testing a side
      $\sqrt n+C n^{-1/5}$. At $n=k^2+\lceil ck\rceil$, the area term $\sqrt n-k$ tends to
      $c/2$. At $n=k^2+k$, a side near the area bound has fractional part bounded away from
      both integers. The uniform Karakuş lower bound there forces
      $s(n)^2-n\ge W(s(n))=\Omega(k^{3/5})$, giving the matching $\Omega(k^{-2/5})$ additive
      excess. Figure 1 uses the correct grid shelf and integer left limits.
    - This audit covers the mathematics, evidence grades, provenance, and the mathematical
      content of the generated tables and figures.
      It uses existing proof and verification records for the large Lean and geometric
      certificates. The remaining verification limits are full kernel and geometry replays
      and browser layout and release checks.
      The reviewed worktree is clean.
      The findings are delivered in this report and the tracker.

    <!-- This document follows common-doc-guidelines.md.
    See github.com/jlevy/practical-prose and review guidelines before editing.
    -->
  source: inline
delegate: codex-math-review-1339
labels: []
dependencies: []
parent_id: is-01m9y19c16eympgsh56cdyhc3q
hold: null
hold_until: null
review: null
created_at: 2026-12-24T12:06:09.680Z
updated_at: 2026-12-24T12:16:12.343Z
started_at: 2026-12-24T12:06:23.589Z
closed_at: 2026-12-24T12:16:12.343Z
close_reason: Completed the pinned read-only mathematical review with three Astra Max reviewers. Findings, counterexamples, source references, upstream drift, and verification are in the bead definition. Remediation remains open under the parent epic.
resolution: null
duplicate_of: null
---
Verify the three asymptotic regimes, associated theorems and questions, figures and projections, and relevant upstream changes.
